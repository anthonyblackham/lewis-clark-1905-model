r"""Basic massing model: the plan 6 trial terrain with the 1905 buildings extruded on it, as glTF.

    python scripts/build_block_model.py [--dem PATH] [--step N] [--range LO HI] [--base]

--base (2026-11-27): the buildings come from the common base (../portland-base/base.gpkg, fair rows, dated);
the usual route is portland-base/scripts/build_scene.py fair_model.

Reads qgis/terrain/p6_trial_dem.tif (+ .tfw) from build_trial_surface.py, or --dem (e.g.
combined_dem.tif from build_combined_surface.py; outputs are then named combined_block_*), and
the buildings layer of qgis/expo-model.gpkg, and writes:
- qgis/terrain/p6_block_model.glb: terrain (resampled to STEP cells, elevation colours) and one
  flat-roofed prism per building whose footprint is on the terrain. Metres, y up, north = -z,
  origin at the DEM centre at elevation 0; true vertical scale.
- qgis/terrain/p6_block_heights.csv: the height and ground level used for each building, in mesh
  order, with its triangle count in the buildings primitive (for picking a building in a viewer).
- qgis/terrain/p6_block_info.json: for a viewer: the basemap images and credits.

When qgis/terrain/basemap_extent.json exists (fetch_basemaps.py), the terrain gets texture
coordinates on those images, and a third primitive is added: a flat map table over the whole
basemap extent, just under the lowest ground, so the surroundings show around the terrain.

Heights, roofs, towers and domes come from data/building_parts.csv (Sanborn printed heights and storeys,
photo estimates; 2026-11-03) where a building has a row; otherwise PLACEHOLDERS: a height_ft value in the
layer wins, then by feature type, and for buildings by footprint area. Each prism stands
from 1 ft below the lowest ground under its footprint to the height above the median ground.

Needs numpy, opencv, pyogrio and shapely (not standard library).
"""
import argparse
import csv
import json
import struct
from pathlib import Path

import cv2
import numpy as np
from pyogrio.raw import read
from shapely import constrained_delaunay_triangles, from_wkb, orient_polygons

OUT = Path(__file__).resolve().parent.parent  # project root (this script lives in scripts/)
DEM = OUT / "qgis" / "terrain" / "p6_trial_dem.tif"
GPKG = OUT / "qgis" / "expo-model.gpkg"
GLB = OUT / "qgis" / "terrain" / "p6_block_model.glb"
CSV = OUT / "qgis" / "terrain" / "p6_block_heights.csv"
INFO = OUT / "qgis" / "terrain" / "p6_block_info.json"
BASEMAP = OUT / "qgis" / "terrain" / "basemap_extent.json"
TABLE_DROP = 1.0      # ft the map table sits below the lowest ground
NODATA = -9999.0
STEP = 3              # terrain mesh every STEP DEM cells (2 ft cells -> 6 ft)
FT = 0.3048           # glTF units are metres
TYPE_HEIGHT = {"booth": 12, "toilet": 10, "entrance": 18, "pergola": 12, "colonnade": 16, "bandstand": 16,
               "seating": 10, "stage": 14, "landing": 6, "tank": 25}
AREA_HEIGHT = [(1500, 16), (6000, 28), (20000, 36), (60000, 45), (np.inf, 55)]  # buildings: (area under, ft)
RAMP_AT = np.array([0, 0.3, 0.45, 0.6, 0.75, 1.0])  # soft elevation colours, low to high (RGB, as render_3d_view)
RAMP = np.array([(160, 160, 215), (120, 200, 220), (150, 215, 160), (215, 215, 140), (225, 175, 120), (215, 140, 130)], float) / 255
WALL, ROOF = (0.93, 0.90, 0.84), (0.72, 0.66, 0.60)


PARTS = OUT / "data" / "building_parts.csv"
STRUCTURES = OUT / "data" / "model_structures.csv"
FLUMES = OUT / "data" / "model_flumes_1907.csv"   # build_flumes_1907.py; hills model only
FLUMES_PARK = OUT / "data" / "model_flumes_1906_park.csv"   # build_flumes_1906_park.py; hills model only


def load_fills():
    """(polygon, level ft) for each kind=fill row: a ring 'e n; e n; ...' or a line e0..n1 with width_ft."""
    from shapely.geometry import LineString, Polygon
    out = []
    if STRUCTURES.exists():
        for r in csv.DictReader(open(STRUCTURES, encoding="utf-8-sig")):
            if r["kind"] != "fill":
                continue
            if r.get("ring"):
                poly = Polygon([tuple(map(float, q.split())) for q in r["ring"].split(";")])
            else:
                poly = LineString([(float(r["e0"]), float(r["n0"])), (float(r["e1"]), float(r["n1"]))]).buffer(
                    float(r["width_ft"]) / 2, cap_style="flat")
            out.append((poly.buffer(0), float(r["deck_ft"]), r["name"]))
    return out


def slab(acc, p0, p1, w, za0, za1, zb0, zb1, side_colour, top_colour):
    """A box along p0-p1 whose bottom runs za0->za1 and top zb0->zb1 (a ramp when they differ)."""
    u = (p1 - p0) / np.linalg.norm(p1 - p0); v = np.array([-u[1], u[0]]) * w / 2
    c = [p0 - v, p1 - v, p1 + v, p0 + v]
    lo_ = [za0, za1, za1, za0]; hi_ = [zb0, zb1, zb1, zb0]
    m = (p0 + p1) / 2; zm = (za0 + za1 + zb0 + zb1) / 4
    sides = []
    for j in range(4):
        a, b = c[j], c[(j + 1) % 4]
        A, B = (a[0], a[1], lo_[j]), (b[0], b[1], lo_[(j + 1) % 4])
        C, D = (b[0], b[1], hi_[(j + 1) % 4]), (a[0], a[1], hi_[j])
        sides += [[A, B, C], [A, C, D]]
    acc.add(sides, side_colour, (m[0], m[1], zm))
    T = [(q[0], q[1], h) for q, h in zip(c, hi_)]
    acc.add([[T[0], T[1], T[2]], [T[0], T[2], T[3]]], top_colour, (m[0], m[1], zm - 1e4))


def box(acc, p0, p1, w, z0, z1, side_colour, top_colour):
    """A box of width w along the line p0-p1 (plan, ft) from z0 up to z1."""
    u = (p1 - p0) / np.linalg.norm(p1 - p0); v = np.array([-u[1], u[0]]) * w / 2
    ring = np.array([p0 - v, p1 - v, p1 + v, p0 + v, p0 - v])
    walls(acc, ring, z0, z1)
    a, b, c, d = ((q[0], q[1], z1) for q in ring[:4])
    m = (p0 + p1) / 2
    acc.add([[a, b, c], [a, c, d]], top_colour, (m[0], m[1], z1 - 1e4))
PITCH_FILL = 0.7      # pitched roof only when the footprint fills this much of its minimum rectangle


def load_parts():
    """data/building_parts.csv grouped by feature_id: main = eaves/top/roof for the whole footprint;
    tower and dome rows sit at Sanborn panel pixels (px_x, px_y) with a size in panel pixels."""
    out = {}
    if PARTS.exists():
        for r in csv.DictReader(open(PARTS, encoding="utf-8-sig")):
            out.setdefault(int(r["feature_id"]), []).append(r)
    return out


def _panel_transforms():
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from extract_sanborn_footprints import PANELS, helmert_from_points
    return {name: helmert_from_points(pts) for name, _r, pts, _b in PANELS}


PANEL_TX = _panel_transforms()


class Mesh:
    """Flat-shaded triangles in (east, north, elevation ft), each with a colour; converted at the end."""
    def __init__(self):
        self.t, self.c = [], []

    @property
    def ntri(self):
        return sum(len(t) for t in self.t)

    def add(self, tris, colour, centre):
        tris = np.asarray(tris, float).reshape(-1, 3, 3)
        if not len(tris):
            return
        nrm = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        away = tris.mean(1) - np.asarray(centre)  # face the outside / the sky
        flip = (nrm * away).sum(1) < 0
        tris[flip] = tris[flip][:, ::-1]
        self.t.append(tris)
        self.c.append(np.tile(colour, (len(tris), 1)))

    def arrays(self, to_xyz):
        t = np.vstack(self.t) if self.t else np.zeros((0, 3, 3))
        pts = t.reshape(-1, 3)
        pos = to_xyz(pts[:, 0], pts[:, 1], pts[:, 2])
        v = pos.reshape(-1, 3, 3)
        nr = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0])
        nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-12)
        col = np.repeat(np.vstack(self.c), 3, 0) if self.c else np.zeros((0, 3))
        return pos, np.repeat(nr, 3, 0), col, np.arange(len(pos)).reshape(-1, 3)


def walls(acc, ring, z0, z1):
    p0, p1 = ring[:-1], ring[1:]
    a, b = np.c_[p0, np.full(len(p0), z0)], np.c_[p1, np.full(len(p0), z0)]
    c, d = np.c_[p1, np.full(len(p0), z1)], np.c_[p0, np.full(len(p0), z1)]
    cx, cy = ring[:-1].mean(0)
    acc.add(np.r_[np.stack([a, b, c], 1), np.stack([a, c, d], 1)], WALL, (cx, cy, (z0 + z1) / 2))


def flat(acc, poly, z):
    tris = constrained_delaunay_triangles(poly).geoms
    pts = np.array([q for tg in tris for q in tg.exterior.coords[:3]])
    c = poly.centroid
    acc.add(np.c_[pts, np.full(len(pts), z)].reshape(-1, 3, 3), ROOF, (c.x, c.y, z - 1e4))


def pitched(acc, rect, ze, zt, kind):
    """Hip or gable roof over a rectangle (4 corners), ridge along the long axis."""
    r = rect if np.linalg.norm(rect[1] - rect[0]) >= np.linalg.norm(rect[2] - rect[1]) else np.roll(rect, -1, 0)
    a, b, c, d = r  # a-b and c-d are the long sides
    w, L = np.linalg.norm(d - a), np.linalg.norm(b - a)
    u = (b - a) / L
    m0, m1 = (a + d) / 2, (b + c) / 2  # ridge on the end mid-points
    if kind == "hip":
        inset = min(w / 2, L / 2 - 0.01)
        m0, m1 = m0 + u * inset, m1 - u * inset
    A, B, C, D = ((p[0], p[1], ze) for p in (a, b, c, d))
    R0, R1 = (m0[0], m0[1], zt), (m1[0], m1[1], zt)
    cx, cy = r.mean(0)
    acc.add([[A, B, R1], [A, R1, R0], [C, D, R0], [C, R0, R1]], ROOF, (cx, cy, ze - 1e4))  # long slopes
    if kind == "hip":
        acc.add([[D, A, R0], [B, C, R1]], ROOF, (cx, cy, ze - 1e4))
    else:
        acc.add([[D, A, R0], [B, C, R1]], WALL, (cx, cy, (ze + zt) / 2))  # gable ends


def tower(acc, e, n, size, ang, z0, ztop, cap):
    h = size * 0.6 if cap == "pyramid" else size / 2
    zc = max(z0 + 1, ztop - h)
    ca, sa = np.cos(ang), np.sin(ang)
    sq = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]]) * size / 2
    ring = np.c_[e + sq[:, 0] * ca - sq[:, 1] * sa, n + sq[:, 0] * sa + sq[:, 1] * ca]
    walls(acc, ring, z0, zc)
    if cap == "pyramid":
        apex = (e, n, ztop)
        acc.add([[(*ring[j], zc), (*ring[j + 1], zc), apex] for j in range(4)], ROOF, (e, n, zc - 1e4))
    else:
        dome(acc, e, n, size / 2, zc, ztop)


def dome(acc, e, n, r, zb, zt, seg=16, rings=5):
    """Hemispherical (or squashed) dome of radius r from zb up to zt."""
    hz = max(zt - zb, 0.1)
    th = np.linspace(0, 2 * np.pi, seg + 1)
    ph = np.linspace(0, np.pi / 2, rings + 1)
    P = [[(e + r * np.cos(p) * np.cos(t), n + r * np.cos(p) * np.sin(t), zb + hz * np.sin(p)) for t in th] for p in ph]
    tris = []
    for a in range(rings):
        for b in range(seg):
            tris += [[P[a][b], P[a][b + 1], P[a + 1][b + 1]], [P[a][b], P[a + 1][b + 1], P[a + 1][b]]]
    acc.add(tris, ROOF, (e, n, zb - 1e-3))


def placeholder_height(kind, area, given):
    try:
        return float(given)
    except (TypeError, ValueError):
        pass
    if kind in TYPE_HEIGHT:
        return TYPE_HEIGHT[kind]
    return next(h for a, h in AREA_HEIGHT if area < a)


BASE_GPKG = OUT / "layers" / "base.gpkg"
BASE_DAY = 1905   # the fair model shows what stood in summer 1905


def base_buildings(fid0, fld0):
    """The fair rows of the common base (f<feature_id>, standing in BASE_DAY), as the arrays main() expects.
    Footprints, names, types and dates come from the base; the buildings layer still supplies the gpkg fid,
    panel (for tower and dome positions in building_parts.csv) and gp_no, joined on feature_id."""
    from shapely import to_wkb
    meta, _, g, d = read(BASE_GPKG, layer="structures")
    B = {name: d[k] for k, name in enumerate(meta["fields"])}
    by_id = {int(v): k for k, v in enumerate(fld0["feature_id"])}
    fid, geom, out = [], [], {k: [] for k in ("feature_id", "feature_type", "height_ft", "display_name", "panel", "gp_no")}
    for k, (w, i) in enumerate(zip(g, B["id"])):
        if not str(i).startswith("f") or B["source"][k] != "buildings":   # the buildings rows (not the partial Sanborn redraw)
            continue
        y0, y1 = B["year_from"][k], B["year_to"][k]
        if (y0 >= 0 and y0 > BASE_DAY) or (y1 >= 0 and y1 < BASE_DAY):
            continue
        fe = int(str(i)[1:]); j = by_id.get(fe)
        q = from_wkb(w)
        if q.geom_type == "MultiPolygon" and len(q.geoms) == 1:
            q = q.geoms[0]
        fid.append(fid0[j] if j is not None else -1); geom.append(to_wkb(q))
        out["feature_id"].append(fe); out["feature_type"].append(B["kind"][k])
        top = B["top_ft"][k]
        out["height_ft"].append(None if top != top else top); out["display_name"].append(B["name"][k])
        out["panel"].append(fld0["panel"][j] if j is not None else None)
        out["gp_no"].append(fld0["gp_no"][j] if j is not None else None)
    print(f"base: {len(fid)} fair buildings standing in {BASE_DAY} from {BASE_GPKG}")
    return np.array(fid), np.array(geom, dtype=object), {k: np.array(v, dtype=object) for k, v in out.items()}


def main():
    global GLB, CSV, INFO
    ap = argparse.ArgumentParser()
    ap.add_argument("--dem", type=Path, default=DEM, help="terrain grid (.tif + .tfw)")
    ap.add_argument("--step", type=int, default=STEP, help="terrain mesh every N grid cells")
    ap.add_argument("--range", type=float, nargs=2, metavar=("LO", "HI"), help="elevation colour range (ft), to match another model")
    ap.add_argument("--base", action="store_true", help="take the fair buildings from the common base "
                    "(../portland-base/base.gpkg structures, ids f<feature_id>, standing on 1905-08-01) instead of the buildings layer")
    a = ap.parse_args()
    a_base = a.base
    dem_name = a.dem.stem   # (a is reused later)
    if a.dem.resolve() != DEM.resolve():
        stem = a.dem.stem.removesuffix("_dem")
        GLB, CSV, INFO = (p.with_name(p.name.replace("p6_", f"{stem}_")) for p in (GLB, CSV, INFO))
    step = a.step
    dem = cv2.imread(str(a.dem), cv2.IMREAD_UNCHANGED).astype(np.float32)
    tfw = [float(v) for v in a.dem.with_suffix(".tfw").read_text().split()]
    cell, ex0, ny0 = tfw[0], tfw[4] - tfw[0] / 2, tfw[5] - tfw[3] / 2  # corner of the top-left cell
    ok = dem > NODATA / 2
    if dem_name == "combined_dem":   # the fair-time ground: sunken detail models (the Sunken Gardens) cut into it
        from terrain_cuts import apply_cuts
        dm = np.where(ok, dem, np.inf)
        print(f"terrain cuts: {apply_cuts(dm, ex0, ny0, cell, spacing=cell * step)} cells lowered")
        dem = np.where(ok, dm, dem).astype(np.float32)
    H, W = dem.shape
    E0, N0 = ex0 + W * cell / 2, ny0 - H * cell / 2
    to_xyz = lambda e, n, z: np.c_[(e - E0) * FT, z * FT, -(n - N0) * FT]

    # terrain grid
    rr, cc = np.arange(0, H, step), np.arange(0, W, step)
    sub, sok = dem[np.ix_(rr, cc)], ok[np.ix_(rr, cc)]
    if dem_name == "combined_dem":
        # under the site's grass and paths (walks.glb draws them on the same ground, on a finer mesh) the coarse terrain
        # goes down to its lowest neighbour and a little more, so no facet of it can show through them
        import shapely
        import build_ground_cover as GC
        site, other = GC.walk_areas()
        cover = site.difference(shapely.union_all(other)).buffer(-1.5 * step * cell)
        reach = [shapely.Polygon(r) for r in json.loads((Path(__file__).resolve().parents[1] / 'terraces-model' / 'out' / 'placement.json').read_text())['lawn_reach_2913']]
        cover = cover.union(site.buffer(-2.0).intersection(shapely.union_all(reach).buffer(60)))   # right up to the fence behind the terraces
        import fair_rest
        cover = cover.union(fair_rest.rest()[0].union(site).buffer(-10.0).difference(shapely.union_all(other).buffer(12.0)))   # and under the grass of the rest of the grounds
        Es, Ns = np.meshgrid(ex0 + (cc + 0.5) * cell, ny0 - (rr + 0.5) * cell)
        under = shapely.contains_xy(cover, Es, Ns) & sok
        low = cv2.erode(np.where(ok, dem, 1e6).astype(np.float32), np.ones((2 * step + 1,) * 2, np.uint8))[np.ix_(rr, cc)] - 0.6   # lowest of the full-resolution ground a facet spans
        # by the survey's edge the grass follows today's lidar, which can lie some feet lower: stay under that too
        import build_walks
        turf = np.full(sub.shape, np.inf)
        turf[under] = np.nan_to_num(fair_rest.Ground(build_walks.ground())(np.c_[Es[under], Ns[under]]), nan=np.inf) - 1.0
        low = np.minimum(low, turf)
        sub = np.where(under, low, sub)
        deck = shapely.contains_xy(fair_rest.under().buffer(6.0), Es, Ns) & sok       # lower still under the lake front's plaza and deck
        from terrain_cuts import water_rings
        bank = shapely.union_all([shapely.Polygon(r).buffer(28.0) for r in water_rings()])      # and under the steep banks of added water
        deck |= shapely.contains_xy(bank, Es, Ns) & sok
        sub = np.where(deck, low - 1.4, sub)
        print(f"terrain under the ground cover: {int(under.sum()):,} points lowered")
    lo, hi = dem[ok].min(), dem[ok].max()
    clo, chi = a.range if a.range else (lo, hi)
    from scipy.ndimage import distance_transform_edt        # the slope at the survey's rim needs ground beyond it: the nearest there is (it had no normal and drew black)
    near = distance_transform_edt(~sok, return_distances=False, return_indices=True)
    gy, gx = np.gradient(sub[near[0], near[1]], step * cell)
    nrm = np.dstack([-gx, np.ones_like(gx), -gy])  # x east, y up, z south (gy is per row, rows run south)
    nrm = np.nan_to_num(nrm / np.linalg.norm(nrm, axis=2, keepdims=True), nan=0.0)
    t = np.clip((np.where(sok, sub, clo) - clo) / (chi - clo), 0, 1)
    col = np.dstack([np.interp(t, RAMP_AT, RAMP[:, k]) for k in range(3)])
    E, N = np.meshgrid(ex0 + (cc + 0.5) * cell, ny0 - (rr + 0.5) * cell)
    idx = -np.ones(sub.shape, np.int64); idx[sok] = np.arange(sok.sum())
    tpos = to_xyz(E[sok], N[sok], sub[sok]); tnrm = nrm[sok]; tcol = col[sok]
    a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, :-1], idx[1:, 1:]
    quad = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0)
    tri = np.r_[np.c_[a[quad], c[quad], b[quad]], np.c_[b[quad], c[quad], d[quad]]]
    bm = json.loads(BASEMAP.read_text()) if BASEMAP.exists() else None
    uv = lambda e, n: np.c_[(e - bm["x0"]) / (bm["x1"] - bm["x0"]), (bm["y1"] - n) / (bm["y1"] - bm["y0"])]  # glTF: v down

    # fills (data/model_structures.csv kind=fill): ground built up for the fair. Raise the grid under
    # them (after the terrain mesh, which stays 1902) so buildings and piers stand on the fill.
    fills = load_fills()
    for poly, lvl, _nm in fills:
        fr = np.array(poly.exterior.coords)
        fm = np.zeros((H, W), np.uint8)
        cv2.fillPoly(fm, [np.c_[(fr[:, 0] - ex0) / cell, (ny0 - fr[:, 1]) / cell].round().astype(np.int32)], 1)
        sel = (fm > 0) & ok
        dem[sel] = np.maximum(dem[sel], lvl)
    # buildings
    meta, fid, geom, f = read(GPKG, layer="buildings", return_fids=True)
    fld = {name: f[i] for i, name in enumerate(meta["fields"])}
    if a_base:
        fid, geom, fld = base_buildings(fid, fld)
    parts = load_parts()
    acc = Mesh()
    rows, flat_fallback = [], []
    for i in range(len(fid)):
        poly = orient_polygons(from_wkb(geom[i]).buffer(0))  # exterior anticlockwise
        if poly.geom_type != "Polygon" or poly.area < 4:
            continue
        ring = np.array(poly.exterior.coords)
        m = np.zeros((H, W), np.uint8)
        cv2.fillPoly(m, [np.c_[(ring[:, 0] - ex0) / cell, (ny0 - ring[:, 1]) / cell].round().astype(np.int32)], 1)
        under = dem[(m > 0) & ok]
        if under.size < max(2, 0.5 * (m > 0).sum()):
            continue  # mostly off the terrain
        g_lo, g_med = float(under.min()), float(np.median(under))
        own = parts.get(int(fld["feature_id"][i]), [])
        main = next((p for p in own if p["part"] == "main"), None)
        if main:
            eave, top, roof, hsrc = float(main["eave_ft"]), float(main["top_ft"]), main["roof"], main["basis"]
        else:
            eave = top = placeholder_height(fld["feature_type"][i], poly.area, fld["height_ft"][i])
            roof, hsrc = "flat", "placeholder"
        n0 = acc.ntri
        z0 = g_lo - 1
        c = poly.centroid
        rect = poly.minimum_rotated_rectangle
        pitch_ok = roof in ("hip", "gable") and poly.area / rect.area >= PITCH_FILL and top > eave
        walls(acc, ring, z0, g_med + (eave if pitch_ok or roof not in ("hip", "gable") else (eave + top) / 2))
        if roof in ("hip", "gable"):
            if poly.area / rect.area >= PITCH_FILL and top > eave:
                pitched(acc, np.array(rect.exterior.coords)[:4], g_med + eave, g_med + top, roof)
            else:
                flat(acc, poly, g_med + (eave + top) / 2)  # same volume as a pitched roof, roughly
                flat_fallback.append(fld["display_name"][i])
                roof = "flat at mid-roof (shape)"
        elif roof == "dome":
            flat(acc, poly, g_med + eave)
            dome(acc, c.x, c.y, (poly.area / np.pi) ** 0.5, g_med + eave, g_med + top)
        else:
            flat(acc, poly, g_med + max(eave, top))
        rc = np.array(rect.exterior.coords)[:2]
        ang = np.arctan2(*(rc[1] - rc[0])[::-1])
        for p in own:
            if p["part"] == "main" or not p["px_x"]:
                continue
            fwd, k = PANEL_TX[fld["panel"][i]]
            e, n = fwd(float(p["px_x"]), float(p["px_y"]))
            size = float(p["size_px"]) * k
            if p["part"] == "tower":
                tower(acc, e, n, size, ang, z0, g_med + float(p["top_ft"]), p["roof"])
            elif p["part"] == "dome":
                dome(acc, e, n, size / 2, g_med + float(p["eave_ft"]), g_med + float(p["top_ft"]))
        cen = to_xyz(np.array([c.x]), np.array([c.y]), np.array([g_med + top]))[0].round(1)
        rows.append([int(fid[i]), fld["display_name"][i], fld["feature_type"][i], round(poly.area), top,
                     round(g_lo, 1), round(g_med, 1), acc.ntri - n0, hsrc, roof, len(own) - (1 if main else 0),
                     int(fld["feature_id"][i]), fld["gp_no"][i] or "", *cen.tolist()])
    # structures that are not buildings (data/model_structures.csv): bridges as a deck on piers
    if STRUCTURES.exists():
        def ground(e, n):
            c_, r_ = int((e - ex0) / cell), int((ny0 - n) / cell)
            return float(dem[r_, c_]) if 0 <= r_ < H and 0 <= c_ < W and ok[r_, c_] else float(lo)
        inside = lambda e, n: ex0 <= e <= ex0 + W * cell and ny0 - H * cell <= n <= ny0  # within the terrain grid
        for poly, lvl, nm in fills:  # solid fill blocks, 1902 ground up to the fill level
            if not any(inside(e, n) for e, n in poly.exterior.coords):
                continue
            n0 = acc.ntri
            ring_ = np.array(orient_polygons(poly).exterior.coords)
            walls(acc, ring_, float(lo) - 1, lvl)
            flat(acc, poly, lvl)
            rows.append([0, nm, "fill", round(poly.area), lvl, 0, lvl, acc.ntri - n0, "sanborn", "flat", 0])
        srcs = [(STRUCTURES, 0.0)]
        if dem_name == "hills_1906_dem":
            import sys
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from compare_m1698_lidar import OFFSET
            if FLUMES.exists():                               # Pence's 1906-07 spoil flumes, on the hills model's datum
                srcs.append((FLUMES, OFFSET))
            if FLUMES_PARK.exists():                          # the 1906 park flume, pipe and first spoil line (author's trace)
                srcs.append((FLUMES_PARK, OFFSET))
            # off the hills patch (Macleay Park, the canyon wall) the ground is today's: lidar on the hills model's datum,
            # so piers there reach the ground instead of dropping to `lo`
            _lb = cv2.imread(str(OUT / "qgis" / "terrain" / "balch_hills_dem.tif"), cv2.IMREAD_UNCHANGED).astype(np.float32)
            _lw = [float(t) for t in (OUT / "qgis" / "terrain" / "balch_hills_dem.tfw").read_text().split()]
            _ground_patch = ground

            def ground(e, n):
                c_, r_ = int((e - ex0) / cell), int((ny0 - n) / cell)
                if 0 <= r_ < H and 0 <= c_ < W and ok[r_, c_]:
                    return _ground_patch(e, n)
                lc, lr = int(round((e - _lw[4]) / _lw[0])), int(round((_lw[5] - n) / -_lw[3]))
                if 0 <= lr < _lb.shape[0] and 0 <= lc < _lb.shape[1] and _lb[lr, lc] > -9000:
                    return float(_lb[lr, lc]) - 2.10 + OFFSET
                return float(lo)
        if dem_name == "combined_dem" and FLUMES.exists():     # ... and their run north of Thurman to the Trail (author, 2026-11-13)
            srcs.append((FLUMES, 0.0))
        for s, dz, path in ((r, dz, path) for path, dz in srcs for r in csv.DictReader(open(path, encoding="utf-8-sig"))):
            free = path == FLUMES_PARK                        # placed even outside the hills grid (the intake end)
            if s["kind"] == "fill" or not (free or inside(float(s["e0"]), float(s["n0"])) or inside(float(s["e1"]), float(s["n1"]))):
                continue
            if dz:
                s = dict(s, deck_ft=str(float(s["deck_ft"]) + dz),
                         deck_end_ft=str(float(s["deck_end_ft"]) + dz) if s.get("deck_end_ft") else "")
            n0 = acc.ntri
            p0, p1 = np.array([float(s["e0"]), float(s["n0"])]), np.array([float(s["e1"]), float(s["n1"])])
            L = np.linalg.norm(p1 - p0); u = (p1 - p0) / L; v = np.array([-u[1], u[0]])
            w, top, th = float(s["width_ft"]), float(s["deck_ft"]), float(s["deck_thick_ft"])
            top1 = float(s["deck_end_ft"]) if s.get("deck_end_ft") else top    # sloped deck (ramp) when given
            slab(acc, p0, p1, w, top - th, top1 - th, top, top1, WALL, ROOF)       # deck
            rail = float(s["rail_ft"])
            for side in (-1, 1):                                                 # parapets
                q = side * v * (w / 2 - 0.5)
                slab(acc, p0 + q, p1 + q, 1.0, top, top1, top + rail, top1 + rail, WALL, ROOF)
            k, pw = max(2, int(L // float(s["pier_every_ft"])) + 1), float(s["pier_ft"])
            for t in np.linspace(0, L, k):                                       # piers down to the ground / lake bed
                c0 = p0 + u * t
                g, zt = ground(*c0), top + (top1 - top) * t / L - th
                if g < zt - 0.5:
                    box(acc, c0 - u * pw / 2, c0 + u * pw / 2, w, g - 1, zt, WALL, WALL)
            top = max(top, top1)
            rows.append([0, s["name"], s["kind"], round(L * w), top, round(ground(*p0), 1), round(ground(*p1), 1),
                         acc.ntri - n0, "sanborn", "deck", 0])
    bpos, bnrm, bcol, btri = acc.arrays(to_xyz)
    prims = [(tpos, tnrm, tcol, tri), (bpos, bnrm, bcol, btri)]
    info = {"basemaps": bm["images"] if bm else {}}
    if bm:
        prims[0] += (uv(E[sok], N[sok]),)
        prims[1] += (np.zeros((len(prims[1][0]), 2)),)
        ce, cn = np.array([bm["x0"], bm["x1"], bm["x1"], bm["x0"]]), np.array([bm["y1"], bm["y1"], bm["y0"], bm["y0"]])
        prims.append((to_xyz(ce, cn, np.full(4, lo - TABLE_DROP)), np.tile((0, 1, 0), (4, 1)), np.ones((4, 3)),
                      np.array([[0, 3, 1], [1, 3, 2]]), uv(ce, cn)))
    write_glb([p for p in prims if len(p[0])])  # no buildings primitive when none stand on this terrain
    INFO.write_text(json.dumps(info, indent=1))
    with open(CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["fid", "display_name", "feature_type", "area_sqft", "height_ft", "ground_min", "ground_median", "mesh_triangles",
                    "height_basis", "roof", "extra_parts", "feature_id", "gp_no", "cx", "cy", "cz"])
        w.writerows(rows)
    print(f"{GLB.name}: terrain {len(tpos):,} vertices / {len(tri):,} triangles ({lo:.0f}-{hi:.0f} ft), "
          f"{len(rows)} buildings ({sum(r[8] != 'placeholder' for r in rows)} with heights from data/building_parts.csv); "
          f"{GLB.stat().st_size / 1e6:.1f} MB")
    if flat_fallback:
        print("pitched roof skipped (footprint not close to a rectangle), flat at mid-roof height:", ", ".join(flat_fallback))


def write_glb(prims):
    """Minimal glTF 2.0 binary: one mesh, one primitive per (positions, normals, colours, triangles[, uv])."""
    blob, views, accs, gprims = bytearray(), [], [], []

    def add(arr, ctype, typ, target, minmax=False):
        while len(blob) % 4:
            blob.append(0)
        data = arr.astype(np.float32 if ctype == 5126 else np.uint32).tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
        blob.extend(data)
        acc = {"bufferView": len(views) - 1, "componentType": ctype, "count": len(arr) if typ != "SCALAR" else arr.size, "type": typ}
        if minmax:
            acc["min"], acc["max"] = arr.min(0).tolist(), arr.max(0).tolist()
        accs.append(acc)
        return len(accs) - 1

    for pos, nrm, col, tri, *uv in prims:
        attr = {"POSITION": add(pos, 5126, "VEC3", 34962, True), "NORMAL": add(nrm, 5126, "VEC3", 34962),
                "COLOR_0": add(col, 5126, "VEC3", 34962)}
        if uv:
            attr["TEXCOORD_0"] = add(uv[0], 5126, "VEC2", 34962)
        gprims.append({"attributes": attr, "indices": add(tri.ravel(), 5125, "SCALAR", 34963), "material": 0})
    gltf = {"asset": {"version": "2.0", "generator": "build_block_model.py"}, "scene": 0, "scenes": [{"nodes": [0]}],
            "nodes": [{"mesh": 0, "name": "lewis_clark_1905_block_model"}], "meshes": [{"primitives": gprims}],
            "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [1, 1, 1, 1], "metallicFactor": 0, "roughnessFactor": 1}, "doubleSided": True}],
            "buffers": [{"byteLength": len(blob)}], "bufferViews": views, "accessors": accs}
    js = json.dumps(gltf).encode()
    js += b" " * (-len(js) % 4)
    while len(blob) % 4:
        blob.append(0)
    with open(GLB, "wb") as fh:
        fh.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        fh.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        fh.write(struct.pack("<II", len(blob), 0x004E4942) + bytes(blob))


if __name__ == "__main__":
    main()

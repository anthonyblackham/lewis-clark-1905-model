r"""Combined 1902-03 terrain: plan 6 where it was surveyed, the Huber sheet everywhere else.

    python scripts/build_combined_surface.py

Seam = option B (agreed 2026-10-29): plan 6 wins wherever it was surveyed; Huber fills
the rest. Plan 6 coverage is the draft layer p6_survey_extent cut to ground within
COVER ft of a plan 6 line (holes filled). Inside that edge the two surfaces are blended
over BLEND ft (Huber at the edge, plan 6 BLEND ft in), so a leftover step fades out.

Sources (read only, nothing in the GeoPackage is changed):
  p6_contours_joined   every line with an elev
  huber_contours_hand  every line with an elev (topo plus the 25/30 high-water lines),
                       moved by HUBER_SHIFT, the offset that best fits plan 6 in the overlap
  huber_spot_heights   ground figures as heights; lake figures are DEPTHS below the shore
                       (agreed 2026-10-29), so bed = SHORE - value; figures deeper than
                       MAX_DEPTH are skipped (the 27-29 ones printed without a dot)
  huber_1902_lakebed_refit  the author's traced lake outline = the shore, SHORE ft all round
All Huber-georeferenced inputs are moved by HUBER_SHIFT.

Roads (huber_contours_hand kind 'road'; the Bridge deck and the 1902 Proposed Road are left
out): a line drawn in a pair with another ~60 ft away is a right-of-way edge and the road
runs midway between them; a single line is taken as the centre line. Each road becomes a
ROAD_W ft level roadbed whose grade is the surface along it (averaged across the roadbed,
smoothed over ROAD_SMOOTH ft), with BANK ft banks blending back into the ground. Roads
fade out where plan 6 wins: its contours already show the road cuts.

Balch Gulch north of Thurman (added 2026-11-12): where neither survey reached (the gulch's west wall and the floor up
to the Thurman bridge, ~7 ac), the ground comes from job5174_1910_dem.tif (build_job5174_surface.py, the author's trace of
Olmsted #5174 plan 1, May 1910). That sheet matches plan 6 to ~1 ft where they overlap and nothing was filled in the
gulch before 1911, so it stands in for 1902-05. Inside the author's gulch boundary (job5174_gulch_boundary, which the 1910 DEM is clipped to) it also replaces Huber-only ground where they differ by more than DISAGREE:
Huber's lines on the steep west wall sit ~25 ft below the lidar there, the 1910 sheet within ~1 ft. Plan 6 keeps
priority; the 1910 surface fades out over FEATHER ft.

Each source is triangulated on its own (Delaunay TIN, linear in each triangle; triangles
longer than its MAX_EDGE left empty). Writes into qgis/terrain/:
  combined_dem.tif (+ .tfw, .prj)        elevation, 2 ft cells, float32, EPSG:2913, nodata -9999
  combined_hillshade.tif (+ .tfw, .prj)  hillshade for a quick look
  combined_source.png                    which source each cell came from (review image)
and prints the plan 6 minus Huber difference across the blend band.

Needs numpy, scipy, opencv, pyogrio and shapely (not standard library).
"""
from pathlib import Path

import cv2
import numpy as np
from pyogrio.raw import read
from scipy.spatial import Delaunay
from shapely import from_wkb, unary_union
from shapely.geometry import Polygon

OUT = Path(__file__).resolve().parent.parent  # project root (this script lives in scripts/)
GPKG = OUT / "qgis" / "expo-model.gpkg"
DIR = OUT / "qgis" / "terrain"
CELL = 2.0
SAMPLE = 2.0
NODATA = -9999.0
HUBER_SHIFT = (20.0, -10.0)  # ft east, north; fitted 2026-10-29 (mean |dz| 2.07 -> 1.45 ft)
COVER = 60.0                 # plan 6 coverage = within this of a plan 6 line
BLEND = 75.0                 # blend band inside the plan 6 edge
SHORE = 8.0                  # lake shore elevation (the lowest land contour)
MAX_DEPTH = 6.0
ROAD_W = 30.0                # level roadbed width
BANK = 20.0                  # bank width each side, back to the natural ground
ROAD_SMOOTH = 120.0          # grade smoothing along the road
PAIR_GAP = 120.0             # two road lines closer than this are the edges of one road
MAX_EDGE_P6 = 400.0
MAX_EDGE_HUBER = 600.0       # the lake bed has only spot heights, a few hundred ft apart
FEATHER = 40.0               # job5174: blend band round its priority area
DISAGREE = 5.0               # job5174 replaces Huber-only ground where they differ by more than this (+30 ft round it)


def layer(name):
    meta, _, geoms, data = read(GPKG, layer=name)
    return [dict(zip(meta["fields"], [c[i] for c in data]), geom=from_wkb(geoms[i])) for i in range(len(geoms))]


def elev(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def line_points(rows, shift=(0.0, 0.0)):
    pts = []
    for r in rows:
        z = elev(r["elev"])
        if z is None or np.isnan(z):
            continue
        xy = np.array(r["geom"].segmentize(SAMPLE).coords)[:, :2] + shift
        pts.append(np.c_[xy, np.full(len(xy), z)])
    return pts


def tin_grid(P, max_edge, gx, gy):
    """Linear TIN of points P (x, y, z) sampled on the grid; NaN outside / in long triangles."""
    P = np.unique(P.round(2), axis=0)
    tri = Delaunay(P[:, :2])
    s = P[tri.simplices]
    edge = np.max([np.hypot(*(s[:, i, :2] - s[:, (i + 1) % 3, :2]).T) for i in range(3)], axis=0)
    q = np.c_[gx.ravel(), gy.ravel()]
    z = np.full(len(q), np.nan, np.float32)
    for a in range(0, len(q), 2_000_000):  # in chunks to keep memory down
        qq = q[a:a + 2_000_000]
        simp = tri.find_simplex(qq)
        ok = simp >= 0
        ok[ok] = edge[simp[ok]] <= max_edge
        T = tri.transform[simp[ok]]
        b = np.einsum("nij,nj->ni", T[:, :2], qq[ok] - T[:, 2])
        zz = np.full(len(qq), np.nan, np.float32)
        zz[ok] = (np.c_[b, 1 - b.sum(1)] * P[tri.simplices[simp[ok]], 2]).sum(1)
        z[a:a + 2_000_000] = zz
    return z.reshape(gx.shape)


def road_centrelines(rows):
    """Centre lines (shift applied): midway between paired edge lines, else the line itself."""
    from shapely.geometry import LineString
    roads = [r["geom"] for r in rows if r["kind"] == "road"]
    used, out = set(), []
    for i, a in enumerate(roads):
        if i in used:
            continue
        mate = None
        for j, b in enumerate(roads):
            if j != i and j not in used:
                s = [a.interpolate(t, normalized=True) for t in np.linspace(0, 1, 40)]
                if np.mean([p.distance(b) < PAIR_GAP for p in s]) > 0.6:
                    mate = j
                    break
        if mate is None:
            out.append(a)
        else:  # walk the shorter edge, step to the middle of the gap
            short, other = sorted((a, roads[mate]), key=lambda g: g.length)
            mid = []
            for t in np.arange(0, short.length, SAMPLE * 5):
                p = short.interpolate(t)
                q = other.interpolate(other.project(p))
                if p.distance(q) < PAIR_GAP:
                    mid.append(((p.x + q.x) / 2, (p.y + q.y) / 2))
            if len(mid) > 1:
                out.append(LineString(mid))
            used.add(mate)
        used.add(i)
    return [np.array(g.coords)[:, :2] + HUBER_SHIFT for g in out]


def add_roads(dem, lines, keep, x0, y1):
    """Level roadbeds with banks on dem (NaN = no ground); keep = 0..1 share of plan 6 to protect."""
    H, W = dem.shape
    val = np.zeros((H, W), np.float32)
    bed = np.zeros((H, W), np.uint8)
    zi = lambda x, y: dem[np.clip(((y1 - y) / CELL).astype(int), 0, H - 1), np.clip(((x - x0) / CELL).astype(int), 0, W - 1)]
    for xy in lines:
        seg = np.hypot(*np.diff(xy, axis=0).T)
        t = np.r_[0, np.cumsum(seg)]
        st = np.arange(0, t[-1], CELL)
        px, py = np.interp(st, t, xy[:, 0]), np.interp(st, t, xy[:, 1])
        dx, dy = np.gradient(px), np.gradient(py)
        n = np.hypot(dx, dy) + 1e-9
        nx, ny = -dy / n, dx / n
        prof = np.array([zi(px + o * nx, py + o * ny) for o in np.linspace(-ROAD_W / 2, ROAD_W / 2, 7)])
        n_ok = (~np.isnan(prof)).sum(0)
        cross = np.where(n_ok > 0, np.nansum(prof, 0) / np.maximum(n_ok, 1), np.nan)  # NaN off the ground
        k = max(1, int(ROAD_SMOOTH / CELL))
        okz = ~np.isnan(cross)
        if okz.sum() < 2:
            continue
        cross = np.interp(st, st[okz], cross[okz])
        grade = np.convolve(np.pad(cross, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="same")[k:-k]
        c = np.c_[(px - x0) / CELL, (y1 - py) / CELL]
        thick = max(1, int(ROAD_W / CELL))
        for a in range(len(c) - 1):
            p, q = tuple(np.round(c[a]).astype(int)), tuple(np.round(c[a + 1]).astype(int))
            cv2.line(val, p, q, float(grade[a]), thick)
            cv2.line(bed, p, q, 1, thick)
    if not bed.any():
        return dem, 0
    dist, lab = cv2.distanceTransformWithLabels(1 - bed, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys, xs = np.nonzero(bed)
    lut = np.zeros(lab.max() + 1, np.float32)
    lut[lab[ys, xs]] = val[ys, xs]
    road_z = lut[lab]
    wr = np.clip(1 - dist * CELL / BANK, 0, 1)
    wr = wr * wr * (3 - 2 * wr) * (1 - keep)
    wr[np.isnan(dem)] = 0
    return np.where(wr > 0, wr * road_z + (1 - wr) * dem, dem), int(bed.sum())


def add_job5174(dem, gx, gy, p6w):
    """The 1910 gulch surface: fills cells with no 1902-03 ground, and (inside the author's gulch boundary) replaces
    Huber-only ground where they differ by more than DISAGREE (Huber's west-wall lines sit ~25 ft low there against the lidar; the 1910 sheet matches it).
    Plan 6 keeps priority (p6w = its weight). Fades out over FEATHER ft. Returns dem, weight."""
    j = cv2.imread(str(DIR / "job5174_1910_dem.tif"), cv2.IMREAD_UNCHANGED)
    if j is None:
        return dem, np.zeros(dem.shape, np.float32)
    jw = [float(t) for t in (DIR / "job5174_1910_dem.tfw").read_text().split()]
    mc, mr = ((gx - jw[4]) / jw[0]).astype(np.float32), ((gy - jw[5]) / jw[3]).astype(np.float32)
    zj = cv2.remap(j, mc, mr, cv2.INTER_LINEAR, borderValue=NODATA)
    ok = cv2.remap((j < -1000).astype(np.float32), mc, mr, cv2.INTER_LINEAR, borderValue=1) == 0
    has = ~np.isnan(dem)
    off = ok & has & (np.abs(np.nan_to_num(dem) - zj) > DISAGREE)
    off = cv2.dilate(off.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) > 0   # +30 ft
    pri = ok & (~has | off)
    out = cv2.distanceTransform((~pri).astype(np.uint8), cv2.DIST_L2, 5) * CELL   # ft outside the priority area
    w = np.clip(1 - out / FEATHER, 0, 1)
    w = w * w * (3 - 2 * w)
    w = np.where(ok, w, 0) * np.where(has, 1 - p6w, 1)
    w = w.astype(np.float32)
    return np.where(w > 0, w * zj + (1 - w) * np.nan_to_num(dem), dem), w


def write_raster(path, arr, x0, y1, cell, prj):
    cv2.imwrite(str(path), arr)
    path.with_suffix(".tfw").write_text(f"{cell}\n0\n0\n{-cell}\n{x0 + cell / 2}\n{y1 - cell / 2}\n")
    path.with_suffix(".prj").write_text(prj)


def main():
    p6 = layer("p6_contours_joined")
    hub = layer("huber_contours_hand")
    spots = layer("huber_spot_heights")
    extent = from_wkb(read(GPKG, layer="p6_survey_extent")[2][0])
    lake = from_wkb(read(GPKG, layer="huber_1902_lakebed_refit")[2][0])

    bed = [s for s in spots if s["kind"] == "bed"]
    skipped = [s for s in bed if s["value"] > MAX_DEPTH]
    spot_z = [(s, SHORE - s["value"]) for s in bed if s["value"] <= MAX_DEPTH] + [(s, s["value"]) for s in spots if s["kind"] != "bed"]
    shore = [{"elev": SHORE, "geom": ring} for g in getattr(lake, "geoms", [lake]) for ring in [g.exterior, *g.interiors]]

    P6 = np.vstack(line_points(p6))
    PH = np.vstack(line_points(hub + shore, HUBER_SHIFT)
                   + [np.array([[s["geom"].x + HUBER_SHIFT[0], s["geom"].y + HUBER_SHIFT[1], z] for s, z in spot_z])])

    # plan 6 coverage: the draft extent, cut to ground near a plan 6 line, holes filled
    near = unary_union([r["geom"] for r in p6 if elev(r["elev"]) is not None]).buffer(COVER)
    cover = near.intersection(extent)
    cover = unary_union([Polygon(g.exterior) for g in getattr(cover, "geoms", [cover]) if g.area > 10_000])

    x0, y0 = min(P6[:, 0].min(), PH[:, 0].min()), min(P6[:, 1].min(), PH[:, 1].min())
    x1, y1 = max(P6[:, 0].max(), PH[:, 0].max()), max(P6[:, 1].max(), PH[:, 1].max())
    W, H = int((x1 - x0) / CELL) + 1, int((y1 - y0) / CELL) + 1
    gx, gy = np.meshgrid(x0 + (np.arange(W) + 0.5) * CELL, y1 - (np.arange(H) + 0.5) * CELL)

    z6 = tin_grid(P6, MAX_EDGE_P6, gx, gy)
    zh = tin_grid(PH, MAX_EDGE_HUBER, gx, gy)

    mask = np.zeros((H, W), np.uint8)
    for g in getattr(cover, "geoms", [cover]):
        px = lambda cs: np.array([[(x - x0) / CELL, (y1 - y) / CELL] for x, y, *_ in cs], np.int32)
        cv2.fillPoly(mask, [px(g.exterior.coords)], 1)
    inside = cv2.distanceTransform(mask, cv2.DIST_L2, 5) * CELL   # ft from the plan 6 edge, inward
    w = np.clip(inside / BLEND, 0, 1)
    w = w * w * (3 - 2 * w)  # smoothstep: no slope kink at either side of the band
    w[np.isnan(z6)] = 0
    w[np.isnan(zh) & (mask == 1) & ~np.isnan(z6)] = 1           # no Huber there: plan 6 alone
    dem = np.where(w > 0, w * np.nan_to_num(z6) + (1 - w) * np.nan_to_num(zh), zh)
    before = dem.copy()
    dem, road_cells = add_roads(dem, road_centrelines(hub), w, x0, y1)
    moved = np.abs(dem - before)[np.abs(dem - before) > 0.01]
    had = ~np.isnan(dem)
    dem, wj = add_job5174(dem, gx, gy, w)
    dem = np.where(np.isnan(dem), NODATA, dem).astype(np.float32)

    band = (mask == 1) & (inside <= BLEND) & ~np.isnan(z6) & ~np.isnan(zh)
    d = (z6 - zh)[band]

    DIR.mkdir(exist_ok=True)
    prj = (OUT / "qgis" / "georeference" / "sanborn07439_005_sheet1.tif.points").read_text(encoding="utf-8").splitlines()[0][len("#CRS: "):]
    write_raster(DIR / "combined_dem.tif", dem, x0, y1, CELL, prj)
    # hillshade (sun from the north-west, 45 deg up), vertical exaggeration 2 for visibility
    dd = np.where(dem == NODATA, np.nan, dem) * 2.0
    dzdy, dzdx = np.gradient(dd, -CELL, CELL)
    slope = np.arctan(np.hypot(dzdx, dzdy)); aspect = np.arctan2(dzdy, -dzdx)
    az, alt = np.radians(315), np.radians(45)
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - (np.pi / 2 - aspect))
    hs = np.nan_to_num(np.clip(hs, 0, 1) * 255, nan=0).astype(np.uint8)
    write_raster(DIR / "combined_hillshade.tif", hs, x0, y1, CELL, prj)
    # review image: hillshade tinted by source (green Huber, orange blend, blue plan 6, purple job5174 1910)
    src = np.zeros((H, W, 3), np.uint8)
    tint = np.select([dem == NODATA, wj > 0, w >= 1, w > 0], [0, 4, 1, 2], 3)
    colours = {0: (255, 255, 255), 1: (230, 170, 110), 2: (60, 160, 240), 3: (120, 200, 120), 4: (200, 90, 170)}
    for k, c in colours.items():
        src[tint == k] = c
    shade = (hs.astype(np.float32) / 255 * 0.6 + 0.4)[..., None]
    img = np.where((dem == NODATA)[..., None], 255, src * shade).astype(np.uint8)
    scale = 1600 / W
    cv2.imwrite(str(DIR / "combined_source.png"), cv2.resize(img, (1600, int(H * scale)), interpolation=cv2.INTER_AREA))

    print(f"{len(P6):,} plan 6 + {len(PH):,} Huber points; {W} x {H} cells at {CELL} ft; "
          f"{(dem != NODATA).mean() * 100:.0f}% of the box covered; elevation {dem[dem != NODATA].min():.1f}-{dem.max():.0f} ft")
    print(f"plan 6 cover {cover.area / 43560:.0f} acres; blend band {band.sum() * CELL * CELL / 43560:.1f} acres: "
          f"plan 6 minus Huber median {np.median(d):+.2f} ft, 10-90% {np.percentile(d, 10):+.1f}..{np.percentile(d, 90):+.1f}, "
          f"max |d| {np.abs(d).max():.1f}")
    print(f"roads: {road_cells * CELL * CELL / 43560:.1f} acres of roadbed; ground moved up to {moved.max() if moved.size else 0:.1f} ft "
          f"(median {np.median(moved) if moved.size else 0:.1f}) on {moved.size * CELL * CELL / 43560:.1f} acres")
    new = (wj >= 1) & ~had
    print(f"job5174 1910 gulch: {new.sum() * CELL * CELL / 43560:.1f} acres added where 1902-03 had no ground, "
          f"{((wj >= 0.99) & had).sum() * CELL * CELL / 43560:.1f} acres replacing Huber, "
          f"{((wj > 0) & (wj < 0.99) & had).sum() * CELL * CELL / 43560:.1f} acres blended")
    print(f"lake bed {SHORE} - depth: {len(bed) - len(skipped)} figures; skipped {len(skipped)} deeper than {MAX_DEPTH} ft "
          f"(values {sorted(s['value'] for s in skipped)})")


if __name__ == "__main__":
    main()

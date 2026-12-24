"""The fair's walkways as one GLB for the viewers: walks-model/out/walks.glb + placement.json.

Lines: the author's own trace (qgis/walks.gpkg walk_lines; never written) and the hillside walks round the Grand
Stairway (lakefront-model/scripts/hillside.py: the DRAFT redraw of the author's 00870 lines until they correct it).
Each is a ribbon draped on the fair-time ground the viewers draw (combined_dem with terrain_cuts applied, so the
graded court, the stair's hillside and each walk's own grading), lifted LIFT ft. The author's walk_areas are drawn by
the Sunken Gardens and lake front models, so they are not repeated here. Widths where the trace has none: WIDTHS.
    python scripts/build_walks.py
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from pyogrio.raw import read
from shapely import from_wkb
from shapely.geometry import LineString, Point
from shapely.ops import transform

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'building-kit'))
sys.path.insert(0, str(ROOT / 'lakefront-model' / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
from terrain_cuts import apply_cuts  # noqa: E402

OUT = ROOT / 'walks-model' / 'out'
LIFT = 1.0                                   # ft over the graded ground (the viewer's terrain mesh is 8 ft cells)
WIDTHS = {'boulevard': 40.0, 'road': 24.0, 'walk': 16.0, 'path': 8.0}   # guesses where the trace gives no width
MATS = {'walk': ([0.80, 0.75, 0.64, 1], 1.0), 'walk_draft': ([0.80, 0.68, 0.52, 1], 1.0),
        'grass': ([0.40, 0.52, 0.30, 1], 1.0)}
COVER_LIFT = 0.6                             # ground cover (grass / path) over the terrain, under the walk ribbons
CELL = 8.0                                   # ft: the cover is cut into cells this size to follow the ground


class Lawns:
    """The site's turf as one surface with the ground plan (terraces-model lawn_field): inside the field's weight, grass
    starts at its own outline on the walk beside it and climbs at the field's slope to the field's level, so a bank's
    foot is always the lawn's edge. Paths listed as high_paths_2913 lie at the field's level instead of the graded ground."""

    def __init__(self, gy):
        import shapely
        from shapely.geometry import Polygon
        sys.path.insert(0, str(ROOT / 'oriental-model' / 'scripts'))
        import plan as OP
        f = np.load(ROOT / 'terraces-model' / 'out' / 'lawn_field.npz')
        self.f = {k: f[k] for k in f.files}; self.gy = gy; self.OP = OP
        hi, st = [], []
        for p in sorted(ROOT.glob('*-model/out/placement.json')):
            d = json.load(open(p)); hi += d.get('high_paths_2913', []); st += d.get('stair_polygons_2913', [])
        self.high = shapely.union_all([Polygon(r).buffer(0) for r in hi]); self.stairs = shapely.union_all([Polygon(r).buffer(0) for r in st])
        self.reach = shapely.union_all([Polygon(r).buffer(0) for r in
                                        json.load(open(ROOT / 'terraces-model' / 'out' / 'placement.json'))['lawn_reach_2913']])
        self.toe = None

    def field(self, p):
        from scipy.ndimage import map_coordinates
        a = np.radians(self.OP.ROT); de, dn = p[:, 0] - self.OP.ORIGIN[0], p[:, 1] - self.OP.ORIGIN[1]
        x, z = de * np.cos(a) + dn * np.sin(a), de * np.sin(a) - dn * np.cos(a)
        c = [(z - float(self.f['z0'])) / float(self.f['step']), (x - float(self.f['x0'])) / float(self.f['step'])]
        return [map_coordinates(self.f[k].astype(float), c, order=1, mode='nearest') for k in ('level', 'slope', 'weight')]

    def ground(self, p):
        """The graded ground as drawn, with the forecourt at the grand stair's head brought to the lawns' level and eased
        out along the walks that meet it (no step where they join)."""
        a = np.radians(self.OP.ROT); de, dn = p[:, 0] - self.OP.ORIGIN[0], p[:, 1] - self.OP.ORIGIN[1]
        x, z = de * np.cos(a) + dn * np.sin(a), de * np.sin(a) - dn * np.cos(a)
        st = lambda lo, hi, t: (lambda q: q * q * (3 - 2 * q))(np.clip((t - lo) / (hi - lo), 0, 1))
        s = st(88, 118, z) * st(15, 58, x) * (1 - st(104, 150, x)) * (1 - st(160, 172, z))
        g = self.gy.many(p) + COVER_LIFT
        return g + s * (107.6 - g)

    def path(self, p):
        """A path's drawn height: the graded ground, or the field's level on the high paths."""
        import shapely
        g = self.ground(p)
        L, _, w = self.field(p)
        on = shapely.contains_xy(self.high.buffer(0.7), p[:, 0], p[:, 1])
        a = np.radians(self.OP.ROT); z = (p[:, 0] - self.OP.ORIGIN[0]) * np.sin(a) - (p[:, 1] - self.OP.ORIGIN[1]) * np.cos(a)
        x = (p[:, 0] - self.OP.ORIGIN[0]) * np.cos(a) + (p[:, 1] - self.OP.ORIGIN[1]) * np.sin(a)
        on &= ~((x > 40) & (z > 88))                            # the forecourt's level is in ground()
        return np.where(on, w * L + (1 - w) * g, g)

    def set_toe(self, grass, path):
        import shapely
        edge = shapely.union_all([g.boundary for g in shapely.get_parts(grass)])
        edge = shapely.intersection(edge, path.buffer(0.4)).difference(self.stairs.buffer(0.35))
        edge = shapely.line_merge(shapely.union_all([g for g in shapely.get_parts(edge) if g.geom_type == 'LineString']))
        edge = shapely.union_all([g for g in shapely.get_parts(edge) if g.length > 2.0])      # not a scrap at a stair's corner
        self.toe = edge
        T = shapely.get_coordinates(shapely.segmentize(edge, 2.0)); self.T, self.TH = T, self.path(T)
        ok = np.isfinite(self.TH); self.T, self.TH = self.T[ok], self.TH[ok]

    def turf(self, p):
        import shapely
        from scipy.spatial import cKDTree
        L, S, w = self.field(p)
        g = self.ground(p)
        near = shapely.get_coordinates(shapely.shortest_line(shapely.points(p), self.toe)).reshape(-1, 2, 2)[:, 1]
        d = np.linalg.norm(near - p, axis=1); hb = self.path(near)
        up = np.where(np.isfinite(hb), hb, 1e3) + S * d
        tree = cKDTree(self.T)                                  # and no toe within reach may be out-climbed: a continuous bank
        for i, idx in enumerate(tree.query_ball_point(p, 32.0)):
            if idx:
                k = np.asarray(idx); up[i] = min(up[i], np.min(self.TH[k] + S[i] * np.linalg.norm(self.T[k] - p[i], axis=1)))
        r = 0.7                                                 # the brow softened
        q = np.clip(0.5 + 0.5 * (up - L) / r, 0, 1); H = up * (1 - q) + L * q - r * q * (1 - q)
        H = np.maximum(H, np.where(np.isfinite(hb), hb, -1e3) - 0.3 * d) if len(d) else H
        H = np.where(d < 0.05, np.where(np.isfinite(hb), hb, H), H)
        H = np.where(np.isfinite(g), np.maximum(H, g), H)       # never under the graded ground
        return w * H + (1 - w) * g

    def draw(self, m, grass, site, e0, n0):
        import shapely
        n = 0
        steps = [0, 1.5, 3, 5, 7, 9, 11, 13, 15, 17.5, 20, 23, 27, 32]
        tris = []
        for part in shapely.get_parts(grass):
            if part.geom_type != 'Polygon' or part.area < 0.5:
                continue
            rings = [part] + [part.buffer(-d, join_style='mitre') for d in steps[1:]]
            bands = [a.difference(b) for a, b in zip(rings, rings[1:])]
            x0, y0, x1, y1 = part.bounds
            if not rings[-1].is_empty:
                X, Y = np.meshgrid(np.arange(x0, x1, 8.0), np.arange(y0, y1, 8.0))
                bands += list(shapely.intersection(shapely.box(X.ravel(), Y.ravel(), X.ravel() + 8, Y.ravel() + 8), rings[-1]))
            q = shapely.get_parts(np.array(bands, dtype=object)); q = q[(shapely.get_type_id(q) == 3) & (shapely.area(q) > 1e-3)]
            # one noded net of edges, split once: neighbours share every vertex, so no crack opens between them
            net = shapely.line_merge(shapely.union_all(shapely.boundary(q), grid_size=0.001))
            net = shapely.node(shapely.segmentize(net, 4.0))
            cells = shapely.get_parts(shapely.polygonize(shapely.get_parts(net)))
            cells = cells[shapely.contains(part.buffer(0.01), shapely.point_on_surface(cells))]
            if abs(shapely.area(cells).sum() - part.area) > 0.002 * part.area + 1:
                raise SystemExit(f'turf net lost area: {shapely.area(cells).sum():.0f} of {part.area:.0f} sq ft')
            tris.append(shapely.get_parts(shapely.constrained_delaunay_triangles(cells)))
        T = np.concatenate(tris); T = T[shapely.get_num_coordinates(T) == 4]
        c = shapely.get_coordinates(T).reshape(-1, 4, 2)[:, :3]
        uq, inv = np.unique(np.round(c.reshape(-1, 2), 3), axis=0, return_inverse=True); inv = inv.ravel()
        y = self.turf(uq); e = 0.6
        dx = (self.turf(uq + [e, 0]) - self.turf(uq - [e, 0])) / (2 * e); dn = (self.turf(uq + [0, e]) - self.turf(uq - [0, e])) / (2 * e)
        P = np.c_[uq[:, 0] - e0, y, -(uq[:, 1] - n0)]; N = np.c_[-dx, np.ones(len(uq)), dn]; N /= np.linalg.norm(N, axis=1, keepdims=True)
        I = inv.reshape(-1, 3)
        fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); fl = fn[:, 1] < 0
        I[fl] = I[fl][:, [0, 2, 1]]; I = I[np.isfinite(P[I]).all(axis=(1, 2)) & (np.linalg.norm(fn, axis=1) > 1e-9)]
        ed = np.sort(np.r_[I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]], axis=1); u_, k_ = np.unique(ed, axis=0, return_counts=True)
        lone = shapely.points((uq[u_[k_ == 1][:, 0]] + uq[u_[k_ == 1][:, 1]]) / 2)
        print('lawns: open edges inside the turf (cracks):', int((shapely.distance(lone, shapely.union_all([g.boundary for g in shapely.get_parts(grass)])) > 0.05).sum()))
        m.add('grass', P, N, I.ravel())
        # a grass skirt under every outline, so no crack can show between the turf and the walk, building or fence
        sk = []
        fence = site.boundary.buffer(0.6)
        for part in shapely.get_parts(grass):
            for r in [part.exterior, *part.interiors]:
                k = shapely.get_coordinates(shapely.segmentize(r, 4.0)); h = self.turf(k)
                deep = np.where(shapely.contains_xy(fence, k[:, 0], k[:, 1]) | shapely.contains_xy(self.stairs.buffer(1.0), k[:, 0], k[:, 1]), 12.0, 1.5)
                for a in range(len(k) - 1):
                    if not np.isfinite(h[a:a + 2]).all():
                        continue
                    v = [np.array((q[0] - e0, yy, -(q[1] - n0))) for q, yy in ((k[a], h[a]), (k[a + 1], h[a + 1]),
                         (k[a + 1], h[a + 1] - deep[a + 1]), (k[a], h[a] - deep[a]))]
                    no = np.cross(v[1] - v[0], v[3] - v[0]); no /= np.linalg.norm(no) + 1e-9
                    sk.append((v, no))
        for s_ in (1, -1):
            m.add('grass', [q for v, _ in sk for q in v], [s_ * no for _, no in sk for _ in range(4)],
                  [4 * i + o for i in range(len(sk)) for o in ((0, 1, 2, 0, 2, 3) if s_ > 0 else (0, 2, 1, 0, 3, 2))])
        return len(I) + 4 * len(sk)


def drape(m, mat, polygon, gy, e0, n0, mask, height=None):
    """Drape a (multi)polygon: cut on a CELL grid, each piece triangulated, every vertex on the ground."""
    import shapely
    tris = 0; area = 0.0
    for g in getattr(polygon, 'geoms', [polygon]):
        poly = g.difference(mask)
        if poly.is_empty:
            continue
        area += poly.area
        x0, y0, x1, y1 = poly.bounds
        xs = np.arange(np.floor(x0 / CELL) * CELL, x1, CELL); ys = np.arange(np.floor(y0 / CELL) * CELL, y1, CELL)
        cells = shapely.box(*[a.ravel() for a in np.meshgrid(xs, ys)], *[(a + CELL).ravel() for a in np.meshgrid(xs, ys)])
        cells = cells[shapely.intersects(cells, poly)]
        parts = shapely.get_parts(shapely.intersection(cells, poly))
        parts = parts[(shapely.get_type_id(parts) == 3) & (shapely.area(parts) >= 0.05)]
        T = shapely.get_parts(shapely.constrained_delaunay_triangles(parts))
        T = T[shapely.get_num_coordinates(T) == 4]
        if not len(T):
            continue
        c = shapely.get_coordinates(T).reshape(-1, 4, 2)[:, :3]
        y = (height or (lambda p: gy.many(p) + COVER_LIFT))(c.reshape(-1, 2)).reshape(-1, 3)
        q = np.stack([c[..., 0] - e0, y, -(c[..., 1] - n0)], axis=-1)
        no = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
        good = np.isfinite(q).all(axis=(1, 2)) & (np.linalg.norm(no, axis=1) >= 1e-9)
        q, no = q[good], no[good]
        if not len(q):
            continue
        down = no[:, 1] < 0
        q[down] = q[down][:, [0, 2, 1]]; no[down] *= -1
        no /= np.linalg.norm(no, axis=1, keepdims=True)
        m.add(mat, list(q.reshape(-1, 3)), list(np.repeat(no, 3, axis=0)), list(range(3 * len(q)))); tris += len(q)
    return tris, area


def load_mounds():
    """The turf mounds models stand their lawns on (placement mounds_2913; terraces-model/scripts/build_terraces.py)."""
    out = []
    for p in sorted(ROOT.glob('*-model/out/placement.json')):
        out += json.load(open(p)).get('mounds_2913', [])
    return out


def mound_top(md):
    """The mound's top plane: heights at an (n, 2) array."""
    if 'profile' in md:                                      # heights along an axis (feet from its first point)
        a, b = np.array(md['axis'], float); u = (b - a) / np.linalg.norm(b - a); pr = np.array(md['profile'], float)
        return lambda q: np.interp((np.asarray(q, float) - a) @ u, pr[:, 0], pr[:, 1])
    P = np.array(md['plane'], float)
    c = np.linalg.solve(np.c_[P[:, :2] - P[0, :2], np.ones(3)], P[:, 2])
    return lambda q: (np.asarray(q, float) - P[0, :2]) @ c[:2] + c[2]


def draw_mound(m, md, site, e0, n0):
    """One mound as solid turf: its top (with the paths on it), then banks at one slope from the crest until depth_ft
    down, below the walks: their foot is wherever they meet the graded ground."""
    import shapely
    from shapely.geometry import Polygon
    ring = Polygon(md['ring']); top = mound_top(md)
    holes = shapely.union_all([Polygon(h) for h in md['holes']]) if md['holes'] else Polygon()
    paths = shapely.union_all([Polygon(h) for h in md['paths']]) if md['paths'] else Polygon()
    brow, sl = md['brow_ft'], md['slope']
    drop = lambda d: np.where(d < brow, sl * d * d / (2 * brow) if brow else 0.0, sl * (d - brow / 2))
    run = md['depth_ft'] / sl + brow / 2
    steps = ([0.0] + ([brow / 2, brow] if brow else []) + [run / 2, run])
    n = 0

    def put(mat, g):
        nonlocal n
        for part in [q for bd in bands for h in [g if bd is None else g.intersection(bd)] for q in getattr(h, 'geoms', [h])]:
            if part.geom_type != 'Polygon' or part.area < 0.02:
                continue
            for t in shapely.constrained_delaunay_triangles(shapely.segmentize(part, 12.0)).geoms:
                c = np.array(t.exterior.coords)[:3, :2]
                y = top(c) - drop(shapely.distance(ring, shapely.points(c))) + COVER_LIFT
                a, b, cc = [np.array((q[0] - e0, yy, -(q[1] - n0))) for q, yy in zip(c, y)]
                no = np.cross(b - a, cc - a)
                if np.linalg.norm(no) < 1e-9:
                    continue
                if no[1] < 0:
                    b, cc = cc, b; no = -no
                m.add(mat, [a, b, cc], [no / np.linalg.norm(no)] * 3, [0, 1, 2]); n += 1
    clip = site.difference(holes)
    bands = [None]
    if 'profile' in md:                                      # cut the turf across the axis at each break of the profile
        a, b = np.array(md['axis'], float); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]) * 1000
        ds = [-1000.0] + [d for d, _ in md['profile']][1:-1] + [1000.0]
        bands = [Polygon([a + u * d0 - v, a + u * d1 - v, a + u * d1 + v, a + u * d0 + v]) for d0, d1 in zip(ds, ds[1:])]
    put('grass', ring.intersection(clip).difference(paths)); put('walk', ring.intersection(clip).intersection(paths))
    for d0, d1 in zip(steps, steps[1:]):
        outer = ring.buffer(d1, quad_segs=6); inner = ring.buffer(d0, quad_segs=6) if d0 else ring
        put('grass', outer.difference(inner).intersection(clip))
    return n


def width(name, kind, w):
    if w and np.isfinite(w):
        return float(w)
    if name and 'boulevard' in name.lower():
        return WIDTHS['boulevard']
    return WIDTHS.get(kind or 'walk', WIDTHS['walk'])


def replaced(part):
    """A traced walk that a model redraws elsewhere: placement replaced_walks_2913 gives its two ends (within 3 ft)."""
    ends = [part.coords[0][:2], part.coords[-1][:2]]
    near = lambda a, b: np.hypot(a[0] - b[0], a[1] - b[1]) < 3.0      # noqa: E731
    for p in sorted(ROOT.glob('*-model/out/placement.json')):
        for a, b in json.load(open(p)).get('replaced_walks_2913', []):
            if (near(ends[0], a) and near(ends[1], b)) or (near(ends[0], b) and near(ends[1], a)):
                return True
    return False


def lines():
    """[(name, kind, width ft, LineString EPSG:2913, material, source)]"""
    out = []
    # WALKS_SRC: read a copy while QGIS still holds the author's edits in walks.gpkg-wal (never open theirs for writing)
    src = os.environ.get('WALKS_SRC') or str(ROOT / 'qgis' / 'walks.gpkg')
    meta, _, geom, f = read(src, layer='walk_lines')
    nm = list(meta['fields'])
    import hillside, frame as F
    road = {t[0] for t in hillside.traced() if t[1] == 'cross road'}; wide = {t[0]: t[3] for t in hillside.traced()}; own = hillside.own_names()      # the hillside's traced walks, at the slide's widths
    for i, g in enumerate(geom):
        r = {n: f[k][i] for k, n in enumerate(nm)}
        if r['name'] == 'Gray Boulevard':
            w = 36.0                         # the Sanborn's edges, ~38 ft apart at the stair
        else:
            w = wide.get(i) or width(r['name'], r['kind'], r.get('width_ft'))
        g = from_wkb(g)
        if r['name'] == 'Gray Boulevard':       # west of the stair only a path on its lake edge, then grass (lakefront-model promenade.py)
            import promenade as PR
            W = lambda q: LineString([F.to_world(*c) for c in q.coords])      # noqa: E731
            out += [(r['name'], r['kind'] or 'walk', w, W(q), 'walk', "author's trace") for q in PR.wide()]
            out.append((r['name'] + ', path on the terrace edge', 'path', PR.PATH[1] - PR.PATH[0], W(PR.path_line()), 'walk', "author's trace, set by A2004-002.781")); continue
        for part in getattr(g, 'geoms', [g]):
            if i in road: part = LineString([F.to_world(*c) for c in hillside.road_true(LineString([F.to_local(*c[:2]) for c in part.coords])).coords])      # drawn where the photos have it
            if replaced(part):
                continue                     # a model draws it where a photo has it (gardens-model); the trace itself is not touched
            out.append((r['name'] or '', r['kind'] or 'walk', w, LineString([c[:2] for c in part.coords]), 'walk', "author's trace"))
    for name, kind, w, P in hillside.walks():
        if name in own:
            continue                         # already above, from the author's trace
        out.append((name, kind, w, LineString([F.to_world(x, z) for x, y, z in P]), 'walk_draft',
                    'DRAFT: hillside walks round the Grand Stairway (lakefront-model)'))
    return out


def ground():
    dem = cv2.imread(str(ROOT / 'qgis' / 'terrain' / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32)
    t = [float(v) for v in (ROOT / 'qgis' / 'terrain' / 'combined_dem.tfw').read_text().split()]
    cell, ex0, ny0 = t[0], t[4] - t[0] / 2, t[5] - t[3] / 2
    ok = dem > -9000
    dm = np.where(ok, dem, np.inf)
    apply_cuts(dm, ex0, ny0, cell, spacing=cell * 4)
    dem = np.where(ok, dm, np.nan)

    def y(e, n):
        c, r = (e - ex0) / cell - 0.5, (ny0 - n) / cell - 0.5
        if not (np.isfinite(c) and np.isfinite(r)):
            return float('nan')
        c0, r0 = int(np.floor(c)), int(np.floor(r)); fc, fr = c - c0, r - r0
        if not (0 <= r0 < dem.shape[0] - 1 and 0 <= c0 < dem.shape[1] - 1):
            return float('nan')                  # off the terrain grid (or a NaN corner)
        q = dem[r0:r0 + 2, c0:c0 + 2]
        return float((q[0, 0] * (1 - fc) + q[0, 1] * fc) * (1 - fr) + (q[1, 0] * (1 - fc) + q[1, 1] * fc) * fr)

    def many(p):
        """y for an (n, 2) array."""
        c, r = (p[:, 0] - ex0) / cell - 0.5, (ny0 - p[:, 1]) / cell - 0.5
        c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int); fc, fr = c - c0, r - r0
        ok = (r0 >= 0) & (r0 < dem.shape[0] - 1) & (c0 >= 0) & (c0 < dem.shape[1] - 1)
        r0, c0 = np.where(ok, r0, 0), np.where(ok, c0, 0)
        v = (dem[r0, c0] * (1 - fc) + dem[r0, c0 + 1] * fc) * (1 - fr) + (dem[r0 + 1, c0] * (1 - fc) + dem[r0 + 1, c0 + 1] * fc) * fr
        return np.where(ok, v, np.nan)
    y.many = many
    return y


def main():
    import hillside, frame as F
    mask_local = hillside.stair_mask()
    mask = transform(lambda x, z, *a: F.to_world(x, z), mask_local)   # the stair draws its own surfaces
    import build_ground_cover as GC0
    site0, _ = GC0.walk_areas()
    L = [l for l in lines() if l[4] != 'walk' or l[3].intersection(site0).length < 0.5 * l[3].length]   # the site's own path covers these
    e0 = np.mean([l[3].centroid.x for l in L]); n0 = np.mean([l[3].centroid.y for l in L])
    gy = ground()
    m = Mesh(MATS)
    rows = []
    import fair_rest as FR
    zone, r_grass, r_path, r_draft, r_bld = FR.rest()
    outside = zone.union(site0).buffer(1.0)              # inside the fence the cover below draws the walks too
    L = [(a, k, w, q, mt, sr) for a, k, w, l, mt, sr in L for q in getattr(l.difference(outside), 'geoms', [l.difference(outside)]) if q.length > 8]
    for name, kind, w, line, mat, src in L:
        n = max(2, int(line.length / 4.0) + 1)
        P = np.array([line.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)])
        d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        nv = np.c_[-d[:, 1], d[:, 0]] * (w / 2)
        A, B = P + nv, P - nv
        Y = lambda p: gy(*p)
        drawn = 0
        for i in range(n - 1):
            mid = (P[i] + P[i + 1]) / 2
            if mask.contains(Point(mid)):
                continue
            quad = [A[i], B[i], B[i + 1], A[i + 1]]
            ys = [Y(p) for p in quad]
            if not np.all(np.isfinite(ys)):
                continue
            # model frame (ft): x east, y city datum, z south; the GLB's +Z is plan down
            q = [np.array((p[0] - e0, yy + LIFT, -(p[1] - n0))) for p, yy in zip(quad, ys)]
            for a, b, c in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                no = np.cross(b - a, c - a)
                if no[1] < 0:
                    b, c = c, b; no = -no
                m.add(mat, [a, b, c], [no / np.linalg.norm(no)] * 3, [0, 1, 2]); drawn += 1
        rows.append({'name': name, 'kind': kind, 'width_ft': w, 'length_ft': round(line.length), 'source': src, 'triangles': drawn})
    import build_ground_cover as GC
    site, other = GC.walk_areas()
    gsrc, grows = GC.grass_source()
    g_poly, p_poly = GC.cover(site, other, grows)
    import shapely
    from shapely.geometry import Polygon
    mounds = load_mounds()
    tops = shapely.union_all([Polygon(md['ring']).buffer(-0.5) for md in mounds] or [Polygon()])
    tops = tops.difference(shapely.union_all([Polygon(h) for md in mounds for h in md['holes']] or [Polygon()]))
    g_poly, p_poly = g_poly.difference(tops), p_poly.difference(tops)      # a mound covers the ground under its top
    for md in mounds:
        if md.get('own_lawn'):
            near = Polygon(md['ring']).buffer(md['depth_ft'] / md['slope'] + 6)
            p_poly = p_poly.union(g_poly.intersection(near)); g_poly = g_poly.difference(near)
        print(f"mound {md['name']}: {draw_mound(m, md, site, e0, n0):,} triangles")
    lawns = Lawns(gy)
    lawns.set_toe(g_poly.intersection(lawns.reach.buffer(40)), p_poly)
    # the turf runs on under the buildings, so no gap can open along their walls
    import shapely
    walls = GC.all_buildings(site).intersection(lawns.reach)
    whole = [q for q in shapely.get_parts(g_poly.union(walls.buffer(0.6)).buffer(0)) if q.intersects(lawns.reach)]   # each lawn drawn whole, no seam
    whole = shapely.union_all(whole)
    turf = whole.intersection(site).difference(p_poly.difference(walls.buffer(0.6))).difference(lawns.stairs)
    g_poly = g_poly.difference(whole)
    print(f"lawns on the terraces: {lawns.draw(m, turf, site, e0, n0):,} triangles, {turf.area:,.0f} sq ft")
    # under a stair the walk lies on the bare graded ground, below its treads
    under, p_poly = p_poly.intersection(lawns.stairs), p_poly.difference(lawns.stairs)
    drape(m, 'walk', under, gy, e0, n0, mask, height=lambda p: gy.many(p) + COVER_LIFT)
    high, p_poly = p_poly.intersection(lawns.high), p_poly.difference(lawns.high)
    drape(m, 'walk', high, gy, e0, n0, mask, height=lawns.path)
    gt, ga = drape(m, 'grass', g_poly, gy, e0, n0, mask, height=lawns.ground)
    # slivers of path between a lawn and the wall it belongs to are lawn
    bld_all = GC.all_buildings(site)
    thin = p_poly.difference(p_poly.buffer(-1.3).buffer(1.5)).intersection(bld_all.buffer(6.0))
    thin = GC.polys(shapely.union_all([q for q in shapely.get_parts(thin) if q.distance(g_poly) < 0.1]))
    p_poly = GC.polys(p_poly.difference(thin)); drape(m, 'grass', thin, gy, e0, n0, mask, height=lawns.ground)
    g_all, p_all = shapely.union_all([g_poly, thin, turf]), p_poly
    rg, rp = FR.rims(bld_all, g_all, p_all, turf)
    for mt, q in (('grass', rg), ('walk', rp)):
        drape(m, mt, q, gy, e0, n0, Polygon(), height=lawns.ground)
    pt, pa = drape(m, 'walk', p_poly, gy, e0, n0, mask, height=lawns.ground)
    print(f'ground cover ({gsrc.name}): grass {gt:,} triangles / {ga:,.0f} sq ft, path {pt:,} / {pa:,.0f} sq ft')
    # the rest of the fenced grounds
    import joins, terrain_cuts as TC      # noqa: E401
    J = [(j['edge'], j['level_ft'], j['reach_ft']) for j in TC.placed('joins_2913')]      # flush with the landings and the bridge's deck (author, 2026-12-24)
    H = FR.Ground(gy); over = lambda p: joins.meet(p, H(p) + COVER_LIFT, J)
    decks = shapely.union_all([Polygon(r) for r in TC.placed('covered_2913')]); r_grass, r_draft = r_grass.difference(decks), r_draft.difference(decks)
    # open underneath (the pergola f237, the Swiss Chalet's deck f322): turf right across, 2026-12-22
    opened = shapely.union_all([q for q in shapely.get_parts(r_bld) if q.intersects(shapely.points([(7635521, 689613), (7635128, 690097)])).any()])
    r_grass, r_bld = r_grass.union(opened), r_bld.difference(opened)
    r_bld = r_bld.difference(site.buffer(2.0))
    g2, p2 = FR.rims(r_bld, r_grass, r_path, site)
    n_rest = [FR.drape(m, mt, q, over, e0, n0) for mt, q in (('grass', r_grass), ('walk', r_path), ('walk_draft', r_draft), ('grass', g2), ('walk', p2)) if not q.is_empty]
    n_rest.append(FR.drape(m, 'grass', FR.under(), lambda p: over(p) - 1.2, e0, n0))
    FR.foundations(m, over, e0, n0)
    seam = zone.buffer(3.0).difference(zone).intersection(site)
    gravel = seam.intersection(r_path.buffer(3.2)).intersection(p_all)              # gravel meets gravel: gravel under it too
    for mt, q in (('grass', seam.difference(gravel)), ('walk', gravel)):
        if not q.is_empty: n_rest.append(FR.drape(m, mt, q, lambda p: over(p) - 0.35, e0, n0))      # laps under the site's cover: no hairline
    # the survey's grid ends up to 6 ft short of the back fence behind Machinery: the path there on the fallback ground
    n_rest.append(FR.drape(m, 'walk', p_all.intersection(shapely.box(7638040, 690150, 7638070, 690560)), lambda p: over(p) - 0.5, e0, n0))
    print(f'rest of the grounds: grass {r_grass.area:,.0f} sq ft, path {r_path.area + r_draft.area:,.0f} sq ft, {sum(n_rest):,} triangles')
    OUT.mkdir(parents=True, exist_ok=True)
    tris, nbytes = write_glb(m, OUT / 'walks.glb', 0.0, 'Walks1905', 'lewis-clark-1905/scripts/build_walks.py')
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(e0, 2), 'origin_n': round(n0, 2),
          'rotation_ccw_deg': 0.0, 'grade_ft': 0.0,
          'glb_axes': 'GLB +X = east, +Y up (city datum, ft*0.3048), +Z = south. Metres.',
          'ground_cover': {'site': GC.SITE, 'grass_source': str(gsrc.relative_to(ROOT)), 'grass_sqft': round(ga),
                           'path_sqft': round(pa), 'triangles': gt + pt},
          'note': 'walkways draped on the fair-time ground; no grading of their own here (the hillside walks are graded '
                  'by lakefront-model/out/placement.json)', 'walks': rows}
    json.dump(pl, open(OUT / 'placement.json', 'w'), indent=1)
    for r in rows:
        print(f"{r['name']:<36}{r['kind']:<7}{r['width_ft']:5.0f} ft {r['length_ft']:6d} ft  {r['triangles']:5d} tris  {r['source'][:30]}")
    print(f'walks.glb {tris:,} triangles {nbytes / 1e6:.2f} MB')


if __name__ == '__main__':
    main()

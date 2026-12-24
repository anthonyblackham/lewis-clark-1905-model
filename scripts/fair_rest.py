"""The rest of the fenced grounds: inside the 1905 fence, whatever is not lake, walk, road, building or the Main Fair Site
(which has its own cover) is grass, the Government Island peninsula and the north shore with it (author, 2026-12-21).

    zone, grass, path, draft = rest(site)      # EPSG:2913 polygons
Fence: portland-base grounds 'Exposition fence' (the author's perimeter line, closed). Lake: exactly the water the viewer
draws (every cell under 18 ft joined to the author's lake outline; build_viewer.py), so grass meets it without a gap.
Walks: the author's trace and the DRAFT hillside walks; west of the trace, the Sanborn's own road. Where the 1902-03
surveys stop, `Ground` falls back to the ground the viewer draws there (today's lidar, context_terrain.bin).
"""
import json
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
import shapely
from pyogrio.raw import read
from shapely import from_wkb
from shapely.geometry import Polygon
from shapely.ops import transform, unary_union

ROOT = Path(__file__).resolve().parent.parent
T = ROOT / 'qgis' / 'terrain'
BASE = ROOT / 'layers' / 'base.gpkg'
FAIR_WATER = 18.0
INTO_LAKE = 8.0          # ft the grass runs on under the water's edge


def drawn_lake():
    """The water polygon as build_viewer.py draws it, in world feet."""
    from build_block_model import load_fills
    from build_combined_surface import HUBER_SHIFT
    dem = cv2.imread(str(T / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32)
    w = [float(v) for v in (T / 'combined_dem.tfw').read_text().split()]; cell = w[0]
    x0, y0 = w[4] - cell / 2, w[5] + cell / 2
    px = lambda r: [np.c_[(r[:, 0] - x0) / cell, (y0 - r[:, 1]) / cell].round().astype(np.int32)]
    lake = from_wkb(read(ROOT / 'qgis' / 'expo-model.gpkg', layer='huber_1902_lakebed_refit')[2][0])
    inlake = np.zeros(dem.shape, np.uint8); cv2.fillPoly(inlake, px(np.array(lake.exterior.coords)[:, :2] + HUBER_SHIFT), 1)
    low = (((dem > -9000) & (dem < FAIR_WATER)) | (inlake > 0)).astype(np.uint8)
    _, lab = cv2.connectedComponents(low, connectivity=4)
    keep = np.unique(lab[inlake > 0]); water = np.isin(lab, keep[keep > 0]).astype(np.uint8)
    for poly, _l, _n in load_fills():
        cv2.fillPoly(water, px(np.array(poly.exterior.coords)), 0)
    from terrain_cuts import water_rings, land_rings       # the inlet between the shore and the Esplanade; the peninsula's south end
    for r in land_rings():
        cv2.fillPoly(water, px(np.array(r)), 0)
    for r in water_rings():
        cv2.fillPoly(water, px(np.array(Polygon(r).buffer(4.0).exterior.coords)), 1)
    cs, hi = cv2.findContours(water, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    W = lambda c: np.c_[x0 + (c[:, 0] + 0.5) * cell, y0 - (c[:, 1] + 0.5) * cell]
    ring = lambda c: W(cv2.approxPolyDP(c, 1.0, True)[:, 0, :].astype(float))
    out = []
    for i, c in enumerate(cs):
        if hi[0][i][3] == -1 and cv2.contourArea(c) >= 50:
            out.append(Polygon(ring(c), [ring(cs[j]) for j in range(len(cs)) if hi[0][j][3] == i and cv2.contourArea(cs[j]) >= 50]).buffer(0))
    return unary_union(out)


def unsurveyed(fence):
    """Where the combined 1902-03 terrain has no ground inside the fence."""
    dem = cv2.imread(str(T / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED); w = [float(v) for v in (T / 'combined_dem.tfw').read_text().split()]
    k = 3; bad = (~(dem > -9000)).astype(np.uint8)
    cs, _ = cv2.findContours(cv2.copyMakeBorder(bad, 400, 400, 400, 400, cv2.BORDER_CONSTANT, value=1), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    P = [Polygon(np.c_[w[4] + (c[:, 0, 0] - 400) * w[0], w[5] - (c[:, 0, 1] - 400) * w[0]]).buffer(0) for c in cs if len(c) > 3 and cv2.contourArea(c) > 60]
    P.sort(key=lambda q: -q.area)
    g = Polygon()
    for q in P:                       # outer rings and their holes, largest first
        g = g.symmetric_difference(q)
    return g.intersection(fence)


@lru_cache(maxsize=1)
def _rest():
    import build_ground_cover as GC
    import build_walks as BW
    import frame as F
    import hillside
    from build_block_model import load_fills
    site, other = GC.walk_areas()
    fence = next(g for g, r in GC.read_layer(BASE, 'grounds') if r['kind'] == 'fence')
    stair = transform(lambda x, z, *a: F.to_world(x, z), hillside.stair_mask())
    own = unary_union([*other, *[p for p, _, _ in load_fills()], stair]).buffer(-1.0)       # the lake front model's own surfaces
    from terrain_cuts import placed
    own = own.difference(unary_union([Polygon(r[0], r[1:]).buffer(0) for r in placed('gravel_on_fill_2913')]))      # but its earth fill past the deck is gravel (the bay at the stair's foot)
    lake = drawn_lake()
    # beside unsurveyed ground the viewer draws today's lidar in 12 ft cells, ragged at the lake: the grass covers their edge
    zone = fence.difference(lake.buffer(-INTO_LAKE)).union(unsurveyed(fence).difference(lake).buffer(-1).buffer(33.0).intersection(fence))
    import terraces
    zone = zone.difference(site).difference(own)
    steps = transform(lambda x, z, *a: F.to_world(x, z), terraces.mask())      # its turf steps draw themselves, over a layer of grass (under())
    rows = BW.lines()
    rib = lambda want: unary_union([l.buffer(w / 2, cap_style='flat') for _, _, w, l, mat, _ in rows if (mat == 'walk') == want])
    traced, draft = rib(True), rib(False)
    draft = unary_union([draft, *[Polygon(r[0], r[1:]).buffer(0) for r in placed('draft_walks_2913')]])      # walks a model drafts (the peninsula)
    road = next(g for g, r in GC.read_layer(BASE, 'fair_ways') if r['kind'] == 'road')
    big = unary_union([l.buffer(w / 2 + 70) for _, _, w, l, mat, _ in rows if mat == 'walk' and w >= 20] + [shapely.LineString([F.to_world(x, z) for x, _, z in hillside.gray()[3]]).buffer(88)])
    big = big.difference(shapely.box(7634600, 690100, 7635330, 690460))      # the drive from the airship entrance to the American Inn runs through beside St. Helens Road (JWpic-000168)
    road = road.intersection(fence).difference(big).buffer(-3).buffer(3)                     # only where the trace has no road
    bld = GC.all_buildings(fence)
    for p in ROOT.glob('*-model/out/placement.json'):        # decks on posts: the Sanborn block covers them, but the ground runs on beneath
        for r in json.loads(p.read_text(encoding='utf-8')).get('open_below_2913', []):
            bld = bld.difference(Polygon(r))
    road = unary_union([q for q in shapely.get_parts(road) if q.area > 3000])
    # a junction where the trace's ribbons stop short of each other: the road surface a model gives (trail-stairway-model)
    joined = unary_union([Polygon(r[0], r[1:]).buffer(0) for r in placed('roads_2913')])
    path = traced.union(road.buffer(0.1)).union(joined).intersection(zone).difference(bld).difference(steps)
    dr = draft.intersection(zone).difference(bld).difference(path).difference(steps)
    grass = zone.difference(bld).difference(path).difference(dr).difference(steps)
    _rest.under = GC.polys(own.buffer(4.0).union(steps.buffer(3.0)).difference(site.buffer(1.0)).intersection(fence).difference(lake.buffer(-INTO_LAKE)))
    return zone.buffer(0), GC.polys(grass), GC.polys(path), GC.polys(dr), bld


def rest():
    return _rest()


def under():
    """Beneath the lake front model's plaza, deck and stair: grass a little below them, so the map never shows at their edges."""
    _rest()
    return _rest.under


def rims(bld, grass, path, skip):
    """Ground from each building's Sanborn outline in to the modelled wall, which often stands a foot or more inside it
    (author, 2026-12-21: the gap by the Foreign palace). Grass or path as the ground beside it; kept off porch floors."""
    import build_ground_cover as GC
    low = []
    for m in GC.DETAIL:
        a, _, _ = GC.model_low_parts(m)
        if a is not None:
            low.append(a.buffer(0.6))
    r = bld.difference(unary_union([q.buffer(-9.0) for q in shapely.get_parts(bld)])).difference(unary_union(low)).difference(skip)
    cells = []
    for q in shapely.get_parts(r):
        if q.geom_type != 'Polygon' or q.area < 0.5:
            continue
        x0, y0, x1, y1 = q.bounds
        X, Y = np.meshgrid(np.arange(x0, x1, 2.0), np.arange(y0, y1, 2.0))
        b = shapely.box(X.ravel(), Y.ravel(), X.ravel() + 2, Y.ravel() + 2); shapely.prepare(q)
        cells += list(shapely.intersection(b[shapely.intersects(q, b)], q))
    cells = np.array(cells, dtype=object); c = shapely.centroid(cells)
    tg, tp = shapely.STRtree(shapely.get_parts(grass)), shapely.STRtree(shapely.get_parts(path))
    near = lambda t: (lambda o: (lambda d: np.where(np.isfinite(d), d, 1e9))(o))(_near(t, c))
    g = near(tg) <= near(tp)
    return GC.polys(unary_union(cells[g])), GC.polys(unary_union(cells[~g]))


def _near(tree, pts):
    d = np.full(len(pts), np.inf)
    (i, _), dist = tree.query_nearest(pts, max_distance=60.0, return_distance=True, all_matches=False)
    d[i] = dist
    return d


EASE = 120.0


def _step(m, h):
    """1902 ground less today's in the survey's cells (large where there is none)."""
    c = m['cell_ft']; n = m['W'] * m['H']; old = np.frombuffer((T / 'context_terrain.bin').read_bytes(), 'u1')[2 * n:3 * n].reshape(h.shape) == 3
    D = cv2.imread(str(T / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED); w = [float(v) for v in (T / 'combined_dem.tfw').read_text().split()]
    X, Y = np.meshgrid(m['x0'] + np.arange(m['W']) * c, m['y0'] - np.arange(m['H']) * c)
    a, b = np.round((X - w[4]) / w[0]).astype(int), np.round((Y - w[5]) / w[3]).astype(int); ok = old & (a >= 0) & (b >= 0) & (a < D.shape[1]) & (b < D.shape[0])
    d = np.full(h.shape, 999.0); d[ok] = D[b[ok], a[ok]] - h[ok]; return d


def _ease(m, h):
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    c = m['cell_ft']; n = m['W'] * m['H']; old = np.frombuffer((T / 'context_terrain.bin').read_bytes(), 'u1')[2 * n:3 * n].reshape(h.shape) == 3
    d = _step(m, h); ok = old & (np.abs(d) < 900)
    far, (i, j) = distance_transform_edt(~ok, return_indices=True); d = d[i, j]; s = gaussian_filter(d, 1.5)
    d = np.where(far > 1.5, s * np.clip((far - 1.5) / 3, 0, 1) + d * (1 - np.clip((far - 1.5) / 3, 0, 1)), d)      # exact at the edge, smoothed along it farther out
    k = np.clip(1 - (far - 1) * c / EASE, 0, 1); k = k * k * (3 - 2 * k)
    e = np.where(far * c < EASE + 2 * c, d * k * np.clip((20 - np.abs(d)) / 6, 0, 1), 0.0)
    inn = distance_transform_edt(old); e[old] -= np.where(inn < 1.5, 0.4, 2.5)[old]      # under the survey's own edge, where the page lets the two overlap
    return np.where(old & (inn > 2.9), 0.0, e)


def lapped(m, h):
    """The cell classes for the page, today's ground running one more cell in under the survey's edge where the two nearly meet: no slivers between the two grids."""
    from scipy.ndimage import distance_transform_edt
    n = m['W'] * m['H']; k = np.frombuffer((T / 'context_terrain.bin').read_bytes(), 'u1')[2 * n:3 * n].reshape(h.shape).copy(); old = k == 3
    dist, (i, j) = distance_transform_edt(old, return_indices=True); lap = old & (dist < 1.5) & (np.abs(_step(m, h)) < 14)
    k[lap] = k[i, j][lap]; return k


def graded_context():
    """(metadata, today's lidar, the same with the fair's grading) as the viewer's surrounding cells, city datum. The
    1902-03 survey stops partway across some graded sites (the Utah Building's bench); beyond it the viewer draws these.
    Where the two grounds differ at the survey's edge, today's is eased to meet it over EASE ft (it stood as a ragged dark
    step along St. Helens Road and Upshur St.). Steps over 20 ft (later fills and cuts) stay as they are."""
    from terrain_cuts import apply_cuts
    m = json.loads((T / 'context_terrain.json').read_text()); c = m['cell_ft']
    h = np.frombuffer((T / 'context_terrain.bin').read_bytes(), '<u2', m['W'] * m['H']).reshape(m['H'], m['W']).astype(float) / 10 - 100
    g = h + _ease(m, h); apply_cuts(g, m['x0'] - c / 2, m['y0'] + c / 2, c)
    return m, h, g


class Ground:
    """gy.many with the viewer's own ground (today's lidar, graded for the fair) where the 1902-03 surveys have none."""

    def __init__(self, gy):
        self.gy = gy
        self.m, _, self.h = graded_context()

    def __call__(self, p):
        from scipy.ndimage import map_coordinates
        z = self.gy.many(p); bad = ~np.isfinite(z)
        for a in np.arange(0, 2 * np.pi, np.pi / 4):          # and just past its edge, over the ragged cells
            bad |= ~np.isfinite(self.gy.many(p + 25.0 * np.array([np.cos(a), np.sin(a)])))
        if bad.any():
            m = self.m; q = p[bad]
            z[bad] = map_coordinates(self.h, [(m['y0'] - q[:, 1]) / m['cell_ft'], (q[:, 0] - m['x0']) / m['cell_ft']], order=1, mode="nearest") + 0.6
        return z


def drape(m, mat, poly, height, e0, n0, cell=8.0):
    """Drape a large polygon with shared vertices and smooth normals; cut in tiles first, for speed. Returns triangles."""
    tris = []
    x0, y0, x1, y1 = poly.bounds; big = cell * 32
    ox, oy = np.floor(x0 / big) * big, np.floor(y0 / big) * big
    X, Y = np.meshgrid(np.arange(ox, x1, big), np.arange(oy, y1, big))
    for t in shapely.box(X.ravel(), Y.ravel(), X.ravel() + big, Y.ravel() + big):
        g = shapely.intersection(t, poly)
        if g.is_empty:
            continue
        a, b, _, _ = t.bounds; U, V = np.meshgrid(a + np.arange(32) * cell, b + np.arange(32) * cell)
        cs = shapely.box(U.ravel(), V.ravel(), U.ravel() + cell, V.ravel() + cell); shapely.prepare(g)
        inn = shapely.contains(g, cs); edge = shapely.intersects(g, cs) & ~inn
        q = np.r_[cs[inn], shapely.get_parts(shapely.intersection(cs[edge], g))]
        q = q[(shapely.get_type_id(q) == 3)]; q = q[shapely.area(q) > 0.01]
        if len(q):
            tris.append(shapely.get_parts(shapely.constrained_delaunay_triangles(q)))
    T3 = np.concatenate(tris); T3 = T3[shapely.get_num_coordinates(T3) == 4]
    c = shapely.get_coordinates(T3).reshape(-1, 4, 2)[:, :3]
    uq, inv = np.unique(np.round(c.reshape(-1, 2), 2), axis=0, return_inverse=True); I = inv.ravel().reshape(-1, 3)
    y = height(uq); e = 3.0
    dx = (height(uq + [e, 0]) - height(uq - [e, 0])) / (2 * e); dn = (height(uq + [0, e]) - height(uq - [0, e])) / (2 * e)
    P = np.c_[uq[:, 0] - e0, y, -(uq[:, 1] - n0)]; N = np.c_[-dx, np.ones(len(uq)), dn]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    N = np.where(np.isfinite(N), N, [0, 1, 0])
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); fl = fn[:, 1] < 0
    I[fl] = I[fl][:, [0, 2, 1]]; I = I[np.isfinite(P[I]).all(axis=(1, 2)) & (np.linalg.norm(fn, axis=1) > 1e-9)]
    P = np.nan_to_num(P)
    m.add(mat, P, N, I.ravel())
    return len(I)


def foundations(m, height, e0, n0):
    """Carry each finished model's walls, piers and steps straight down to the ground where it falls away below the
    level the model stands on (author, 2026-12-21: the gap under the Foreign palace by the Sunken Gardens). Every upright
    face that ends at the model's own ground level is continued, in its own colour, to 1.5 ft under the drawn ground."""
    import math
    import struct
    import build_ground_cover as GC
    out = {}
    for name in GC.DETAIL:
        d = ROOT / f'{name}-model' / 'out'
        pl = json.loads((d / 'placement.json').read_text())
        b = sorted(g for g in d.glob('*.glb') if 'review' not in g.name)[0].read_bytes()
        n = struct.unpack_from('<I', b, 12)[0]; js = json.loads(b[20:20 + n]); B = b[28 + n:]
        th = math.radians(pl['rotation_ccw_deg']); c, s = math.cos(th), math.sin(th); count = 0; worst = 0.0
        for me in js['meshes']:
            for pr in me['primitives']:
                mt = js['materials'][pr['material']]; nm = mt.get('name', '').lower()
                if nm.startswith('ground') or nm in ('grass', 'walk', 'approach', 'glass', 'dark'):
                    continue
                def arr(i, t, k):
                    a = js['accessors'][i]; v = js['bufferViews'][a['bufferView']]
                    return np.frombuffer(B, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
                V = arr(pr['attributes']['POSITION'], np.float32, 3).astype(float) / 0.3048
                dt = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[js['accessors'][pr['indices']]['componentType']]
                T3 = V[arr(pr['indices'], dt, 1).ravel().reshape(-1, 3)]
                nr = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0]); L = np.linalg.norm(nr, axis=1) + 1e-12
                foot = np.abs(T3[:, :, 1]) < 0.3
                for t, nv, f in zip(T3, nr / L[:, None], foot):
                    if f.sum() != 2 or abs(nv[1]) > 0.2 or t[:, 1].max() < 0.4:
                        continue
                    i = 2 if f[0] and f[1] else 0 if f[1] and f[2] else 1
                    P, Q = t[(i + 1) % 3], t[(i + 2) % 3]          # keeps the triangle's winding
                    if np.linalg.norm(P - Q) < 0.2:
                        continue
                    k = P + (Q - P) * np.linspace(0, 1, max(2, int(np.linalg.norm(P - Q) / 6) + 2))[:, None]
                    w = np.c_[pl['origin_e'] + k[:, 0] * c + k[:, 2] * s, pl['origin_n'] + k[:, 0] * s - k[:, 2] * c]
                    g = height(w); top = pl['grade_ft'] + min(P[1], Q[1])
                    if not np.isfinite(g).all() or g.min() > top - 0.1:
                        continue
                    count += 1; worst = max(worst, top - g.min())
                    rgba = tuple(round(v, 3) for v in mt['pbrMetallicRoughness'].get('baseColorFactor', [.7, .7, .7, 1]))
                    a_, b_ = [np.array((p[0] - e0, pl['grade_ft'] + y, -(p[1] - n0))) for p, y in ((w[0], P[1]), (w[-1], Q[1]))]
                    lo = g.min() - 1.5; a2, b2 = a_.copy(), b_.copy(); a2[1] = b2[1] = lo
                    no = np.cross(a_ - b_, a2 - b_); no /= np.linalg.norm(no) + 1e-9
                    out.setdefault(rgba, []).append(((a_, a2, b2, b_), np.array((nv[0] * c + nv[2] * s, 0, -(nv[0] * s - nv[2] * c)))))
        if count:
            print(f'  {name}: {count} wall faces carried down, up to {worst:.1f} ft')
    for i, (rgba, qs) in enumerate(out.items()):
        mat = f'foundation{i}'; m.mats[mat] = (list(rgba), 0.9); m.parts.setdefault(mat, ([], [], []))
        P = np.array([q for q, _ in qs]).reshape(-1, 3); N = np.repeat([n_ for _, n_ in qs], 4, axis=0)
        I = []
        for k, (q, nv) in enumerate(qs):
            up = np.dot(np.cross(q[1] - q[0], q[2] - q[0]), nv) > 0
            I += [4 * k + o for o in ((0, 1, 2, 0, 2, 3) if up else (0, 2, 1, 0, 3, 2))]
        m.add(mat, P, N, I)

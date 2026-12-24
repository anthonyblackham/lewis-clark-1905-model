"""The free-standing lamps (promenade, park, roads) as one GLB: lamps-model/out/lamps.glb + placement.json.
    python lamps-model/scripts/build_lamps.py
Reads qgis/lamps_draft.gpkg (the author's layer, read only; points with built_by 'lamps-model'); without it, data/placed_lamps.csv.
Post: bollard base, thin staff, six small globes on a ring round one ball, centre of the ball 8.2 ft up (measured 7.8-8.5 in four photos)."""
import csv, json, math, sys  # noqa: E401
from pathlib import Path
LC = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(LC / 'building-kit'), str(LC / 'trees-model/scripts'), str(LC / 'small-buildings-model/scripts')]
from mesh import Mesh, write_glb  # noqa: E402
import plant  # noqa: E402
import hang  # noqa: E402
O = (7636000., 690300., 0.); FT = .3048
MATS = {'post': ([.92, .92, .90, 1], .7), 'globe': ([.97, .96, .90, 1], .4), 'wire': ([.18, .18, .18, 1], .8)}


def off_road(e, n, clear=12.):
    """WS4 and WS5 stood on the grass 12 ft past the uphill edge of the road above the promenade (A2004-002.781). The road is drawn where the photographs
    have it, so a post the layer puts in it goes back to that place; the layer itself is not touched."""
    global _road
    import numpy as np
    from shapely.geometry import LineString, Point
    if _road is None:
        sys.path.append(str(LC / 'lakefront-model/scripts')); import hillside, frame      # noqa: E401
        _road = hillside.road_line(), hillside.ROAD_W / 2, frame
    if n > 692300:      # G3, by the Fisheries Building: in the peninsula's drive, so to its outer edge
        import importlib.util
        q = importlib.util.spec_from_file_location('pen_layout', LC / 'peninsula-model/scripts/layout.py'); K = importlib.util.module_from_spec(q); q.loader.exec_module(K)
        p = Point(e - 7630000, n - 690000); d = K.drive()
        if not d.contains(p): return e, n
        edge = LineString(K._smooth(K.DRIVE)); b = edge.interpolate(edge.project(p)); k = 1 + 3. / max(p.distance(b), .1); return 7630000 + p.x + (b.x - p.x) * k, 690000 + p.y + (b.y - p.y) * k
    P, h, F = _road; x, z = F.to_local(e, n); l = LineString(P)
    if l.distance(Point(x, z)) > h + 2: return e, n
    k = int(np.argmin(np.hypot(P[:, 0] - x, P[:, 1] - z))); t = P[min(k + 2, len(P) - 1)] - P[max(k - 2, 0)]; v = np.array([-t[1], t[0]]) / np.hypot(*t); v = v if v[1] > 0 else -v
    return tuple(float(c) for c in F.to_world(*(P[k] + v * (h + clear))))


_road = None


def lamps():
    from pyogrio.raw import read
    from shapely import from_wkb
    out = []
    for lay, tab in (('lamps_draft', 'placed_lamps'), ('lamps_draft_night', 'placed_night')):
        p = LC / f'qgis/{lay}.gpkg'
        if p.exists():
            m, _, g, f = read(str(p), layer='lamps'); by, ty = (f[list(m['fields']).index(k)] for k in ('built_by', 'type')); out += [(q.x, q.y, str(t)) for q, b, t in zip(map(from_wkb, g), by, ty) if b == 'lamps-model' and q is not None]
        else: out += [(float(r['e']), float(r['n']), r.get('type', '')) for r in csv.DictReader(open(LC / f'lamps-model/data/{tab}.csv', encoding='utf8'))]
    return [(*off_road(e, n), t) for e, n, t in out]


def hung(m, g, tree):
    """one bare globe among a tree's leaves, on a short cord from a thin branch (hang.py says where)"""
    X = lambda q: (q[0] - O[0], q[2] - O[2], -(q[1] - O[1])); x, y, z = X(g); (c, R, H, _) = tree      # noqa: E731
    for a, b, q in ((-.42, -.21, .75), (-.21, .21, 1.), (.21, .42, .75)): m.cyl('globe', (x, y + a, z), (x, y + b, z), .42 * q, seg=8, cap='globe')
    m.cyl('wire', (x, y + .4, z), (x, y + 1.3, z), .03, seg=4, cap=None); m.cyl('wire', (x, y + 1.3, z), X((c[0], c[1], g[2] + .6)), .05, seg=4, cap=None)


def lamp(m, x, y, z, s=1.):
    P = lambda dx, dy, dz: (x + dx * s, y + dy * s, z + dz * s)      # noqa: E731
    m.cyl('post', P(0, -1, 0), P(0, .8, 0), .7, seg=8, cap='post'); m.cyl('post', P(0, .8, 0), P(0, 2.8, 0), .42, seg=8, cap='post'); m.cyl('post', P(0, 2.8, 0), P(0, 7.7, 0), .15, seg=6, cap=None)
    def globe(c, r):
        r *= s
        for a, b, q in ((-r, -r * .5, .75), (-r * .5, r * .5, 1.), (r * .5, r, .75)): m.cyl('globe', (c[0], c[1] + a, c[2]), (c[0], c[1] + b, c[2]), r * q, seg=7, cap='globe')
    globe(P(0, 8.2, 0), .5)
    for k in range(6): t = k * math.pi / 3; e = P(1.25 * math.cos(t), 7.2, 1.25 * math.sin(t)); m.cyl('post', P(0, 7.5, 0), e, .06, seg=4, cap=None); globe((e[0], e[1] + .1 * s, e[2]), .28)


if __name__ == '__main__':
    m = Mesh(MATS); L = lamps(); H = []
    slope = [(e, n) for e, n, t in L if 'hung' in t]; at = hang.hang(slope, plant.z, hang.crowns()); lost = [p for p, a in zip(slope, at) if a is None]
    assert not lost, f'no tree in reach of the globes at {lost}: add young trees there to trees-model/data/park_scatter.csv'
    for g in at: hung(m, *g[:2])
    for e, n, t in L:
        y = plant.z(e, n); H.append(y)
        if 'hung' not in t: lamp(m, e - O[0], y, -(n - O[1]), 9.7 / 8.2 if 'court' in t else 1.)      # the court's ball is 9.8-10.5 ft up in JWpic-000170
    out = LC / 'lamps-model/out'; write_glb(m, str(out / 'lamps.glb'), 0., 'lamps', 'build_lamps.py')
    json.dump(dict(origin_e=O[0], origin_n=O[1], rotation_ccw_deg=0., grade_ft=O[2], lamps=len(L)), open(out / 'placement.json', 'w'), indent=1); print(len(L), 'lamps, ground', round(min(H), 1), 'to', round(max(H), 1), 'ft')

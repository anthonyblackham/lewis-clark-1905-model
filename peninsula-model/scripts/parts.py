"""Shared pieces for the peninsula: walls with openings, tiled roof planes, tapered columns, big trees, placing a part in the world frame."""
import math, sys  # noqa: E401
from pathlib import Path
import numpy as np, shapely  # noqa: E401
from shapely.geometry import LineString, Polygon, box
LC = Path(__file__).resolve().parents[2]; sys.path[:0] = [p for p in (str(LC / 'building-kit'), str(LC / 'scripts')) if p not in sys.path]
from mesh import Mesh, write_glb  # noqa: E402,F401
from detail import Wall, slope, text  # noqa: E402,F401
from furniture import cluster_lamp, sphere, spray_lamp, tube  # noqa: E402,F401
E0, N0 = 5000., 2300.                      # GLB origin: E 7635000, N 692300
MATS = {'plaster': ([.90, .86, .77, 1], .95), 'plaster2': ([.80, .76, .67, 1], .95), 'trim': ([.95, .93, .87, 1], .85), 'tile': ([.62, .27, .16, 1], .85), 'tile2': ([.48, .20, .12, 1], .9), 'timber': ([.29, .21, .14, 1], 1.), 'door': ([.55, .42, .28, 1], .9), 'dark': ([.08, .075, .07, 1], 1.), 'glass': ([.13, .16, .17, 1], .25), 'iron': ([.16, .15, .14, 1], .7),
        'cream': ([.93, .91, .85, 1], .9), 'white': ([.95, .94, .90, 1], .85), 'floor': ([.52, .43, .32, 1], .95), 'wood': ([.50, .40, .29, 1], 1.), 'plank': ([.60, .52, .41, 1], 1.), 'signred': ([.45, .14, .12, 1], .9), 'signgrey': ([.42, .45, .43, 1], .9), 'letter': ([.95, .93, .86, 1], .9), 'red': ([.68, .16, .15, 1], .9), 'blue': ([.13, .18, .38, 1], .9), 'bulb': ([1., .95, .75, 1], .4), 'roof': ([.34, .32, .30, 1], 1.), 'shake': ([.27, .24, .21, 1], 1.), 'canvas': ([.88, .85, .77, 1], 1.),
        'trunk': ([.30, .24, .18, 1], 1.), 'leaf': ([.24, .35, .17, 1], 1.), 'leaf2': ([.36, .45, .23, 1], 1.), 'cedar': ([.45, .38, .30, 1], 1.), 'cedar2': ([.33, .27, .21, 1], 1.), 'tred': ([.50, .18, .13, 1], 1.), 'tblue': ([.18, .34, .36, 1], 1.), 'lamp': ([.90, .89, .84, 1], .8), 'globe': ([.97, .95, .88, 1], .4), 'staff': ([.93, .91, .86, 1], .9), 'stone': ([.70, .67, .60, 1], 1.),
        'lawn': ([.34, .44, .22, 1], 1.), 'gravel': ([.66, .59, .48, 1], 1.), 'bank': ([.38, .40, .24, 1], 1.), 'water': ([.25, .33, .33, 1], .12), 'gov': ([.90, .89, .85, 1], .9), 'govroof': ([.62, .25, .15, 1], .85), 'govdark': ([.20, .19, .18, 1], .9)}


def rect(a, b, c, d): return [(a, c), (b, c), (b, d), (a, d)]
def tri(g):      # noqa: E302
    for q in shapely.get_parts(g):
        if q.geom_type == 'Polygon' and q.area > 1e-4:
            yield from (list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms)
def wall(m, w, mat, outline, holes, deep=.8, back='dark'):      # noqa: E302
    """A plastered wall with real openings: holes = polygons (s, y) or (polygon, back material); reveals run `deep` in."""
    H = [(h if isinstance(h, tuple) and isinstance(h[1], str) else (h, back)) for h in holes]; g = Polygon(outline).difference(shapely.unary_union([Polygon(h) for h, _ in H]) if H else Polygon())
    for t in tri(g): w.face(mat, t)
    for h, b in H:
        for p, q in zip(h, h[1:] + h[:1]): m.poly(mat, [w.P(*p, 0), w.P(*q, 0), w.P(*q, -deep), w.P(*p, -deep)], two_sided=True)
        if b != 'open': w.face(b, h, -deep)
def arch(c, r, y0, ys, n=10): return [(c - r, y0), (c + r, y0)] + [(c + r * math.cos(math.pi * i / n), ys + r * math.sin(math.pi * i / n)) for i in range(n + 1)]      # noqa: E302


def tiles(m, pts, t=.3, rib=1.05, mats=('tile', 'tile2')):
    """A roof plane with pantile ribs running up the slope; pts[0], pts[1] = the eave."""
    p = np.array(pts, float); slope(m, mats[0], pts, t); a = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0]); n = np.cross(a, p[2] - p[0]); n /= np.linalg.norm(n); n = n if n[1] > 0 else -n; b = np.cross(n, a); b = b if b[1] > 0 else -b
    g = Polygon([((q - p[0]) @ a, (q - p[0]) @ b) for q in p]).buffer(0); x0, y0, x1, y1 = g.bounds
    for s in np.arange(x0 + rib / 2, x1, rib):
        for l in shapely.get_parts(LineString([(s, y0 - 1), (s, y1 + 1)]).intersection(g)):
            if l.length < .4: continue
            (s0, h0), (s1, h1) = l.coords; P = lambda ds, h, o: p[0] + a * (s + ds) + b * h + n * o      # noqa: E731
            m.poly(mats[1], [P(-.16, h0, .02), P(-.16, h1, .02), P(-.05, h1, .16), P(-.05, h0, .16)], two_sided=True); m.poly(mats[0], [P(-.05, h0, .16), P(-.05, h1, .16), P(.2, h1, .02), P(.2, h0, .02)], two_sided=True)


def column(m, mat, x, z, y0, y1, r=.72, seg=14):
    m.box(mat, x - r * 1.3, x + r * 1.3, y0, y0 + .35, z - r * 1.3, z + r * 1.3); m.box(mat, x - r * 1.25, x + r * 1.25, y1 - .4, y1, z - r * 1.25, z + r * 1.25); m.cyl(mat, (x, y0 + .35, z), (x, y0 + .7, z), r * 1.15, seg=seg, cap=mat); m.cyl(mat, (x, y1 - .75, z), (x, y1 - .4, z), r * 1.05, seg=seg, cap=mat)
    A = [2 * math.pi * i / seg for i in range(seg + 1)]
    for a, b in zip(A, A[1:]): m.poly(mat, [(x + k * math.cos(c), y, z + k * math.sin(c)) for c, y, k in ((a, y0 + .7, r), (a, y1 - .75, r * .82), (b, y1 - .75, r * .82), (b, y0 + .7, r))], two_sided=True)


def big_tree(m, x, y, z, h, r, seed, n=620):
    rng = np.random.default_rng(seed); c = np.array([x, y + h * .6, z])
    for k in range(3): d = rng.normal(size=2) * r * .3; m.cyl('trunk', (x + d[0] * .15, y, z + d[1] * .15), (x + d[0], y + h * .72, z + d[1]), h * .011 + .12, seg=6, cap=None)
    lob = [c + np.array([rng.normal() * r * .42, rng.uniform(-.26, .24) * h, rng.normal() * r * .42]) for _ in range(9)]
    for i in range(n):
        v = rng.normal(size=3); v /= np.linalg.norm(v); p = lob[i % 9] + v * rng.uniform(.5, 1) ** .5 * np.array([r * .52, h * .17, r * .52]); a, b = rng.normal(size=3), rng.normal(size=3); a /= np.linalg.norm(a); b -= a * (a @ b); b /= np.linalg.norm(b); s = rng.uniform(.03, .055) * h
        m.poly('leaf' if i % 3 else 'leaf2', [p - a * s, p - b * s * .7, p + a * s, p + b * s * .7], two_sided=True)


def flag(m, x, y, z, w=5.5, h=3.2, d=(1, 0)):
    for i in range(7): a, b = y - h * i / 7, y - h * (i + 1) / 7; m.poly('red' if i % 2 == 0 else 'white', [(x, a, z), (x + d[0] * w, a - .5, z + d[1] * w), (x + d[0] * w, b - .5, z + d[1] * w), (x, b, z)], two_sided=True)
    o = .03; k = .4
    for s in (-o, o): m.poly('blue', [(x - d[1] * s, y, z + d[0] * s), (x + d[0] * w * k - d[1] * s, y - .5 * k, z + d[1] * w * k + d[0] * s), (x + d[0] * w * k - d[1] * s, y - .5 * k - h * .55, z + d[1] * w * k + d[0] * s), (x - d[1] * s, y - h * .55, z + d[0] * s)], two_sided=True)


def place(world, part, o, xdir, y0):
    """Add a part built in its own frame (x right, y up, z toward the viewer of its front) to the world mesh. o = world (E, N), xdir = its x axis (E, N) unit."""
    o = (o[0] - 7630000, o[1] - 690000) if o[0] > 1e6 else o; X = np.array([xdir[0], 0, -xdir[1]]); Z = np.cross(X, [0, 1, 0]); R = np.array([X, [0, 1, 0], Z]); T = np.array([o[0] - E0, y0, -(o[1] - N0)])
    for k, (P, N, I) in part.parts.items():
        if P: world.add(k, np.vstack(P) @ R + T, np.vstack(N) @ R, np.concatenate(I))

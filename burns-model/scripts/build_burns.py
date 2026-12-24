"""Robert Burns' Cottage, 1905 (feature 299): the Burns Cottage Association's copy of the poet's birthplace, at its June site by St. Helens Road,
with the ginseng lattice (297) beside it. Feet: x west along the front from the chimney gable, z north (toward the front), y up from the ground
at the door. Plan: June 1905 Sanborn. Front, roof, chimneys, flagstaffs: Multnomah County Library JWpic-000151 through its solved camera. Back
wall: Library of Congress stereoview 2022653989, taken from the Water Chutes after the cottage had been moved east of the Trail.
out/burns.glb, out/burns_review.glb (with garden, tents), out/placement.json. --fast skips the review file."""
import sys, json, math; from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT.parent / 'building-kit'), str(ROOT.parent / 'scripts')]
import numpy as np, plan as P, shapely
from shapely.geometry import Polygon, LineString, MultiPoint, box as SB
from mesh import Mesh, write_glb
from detail import text, review_ground
from furniture import sphere
MATS = {'plaster': ([.84, .80, .69, 1], 1.), 'gable': ([.79, .75, .65, 1], 1.), 'joint': ([.50, .45, .36, 1], 1.), 'light': ([.92, .89, .80, 1], 1.), 'coping': ([.88, .85, .76, 1], 1.), 'dark': ([.05, .05, .045, 1], 1.), 'reveal': ([.60, .56, .47, 1], 1.), 'frame': ([.44, .41, .34, 1], .9), 'glass': ([.10, .11, .11, 1], .3),
        'thatch': ([.50, .42, .27, 1], 1.), 'straw': ([.64, .55, .36, 1], 1.), 'straw2': ([.38, .31, .20, 1], 1.), 'pole': ([.82, .78, .68, 1], .9), 'sign': ([.05, .05, .05, 1], .7), 'letter': ([.94, .92, .86, 1], .9), 'bench': ([.45, .37, .27, 1], 1.), 'iron': ([.10, .10, .10, 1], .8), 'floor': ([.50, .45, .37, 1], 1.),
        'red': ([.68, .14, .16, 1], .9), 'white': ([.95, .95, .93, 1], .9), 'blue': ([.13, .18, .42, 1], .9), 'gold': ([.84, .69, .28, 1], .9), 'gravel': ([.66, .61, .52, 1], 1.), 'soil': ([.36, .29, .21, 1], 1.), 'leaf': ([.18, .30, .12, 1], 1.), 'leaf2': ([.27, .40, .17, 1], 1.), 'bloom': ([.86, .62, .60, 1], 1.),
        'wood': ([.52, .44, .32, 1], 1.), 'wood2': ([.40, .33, .24, 1], 1.), 'canvas': ([.93, .92, .87, 1], 1.), 'wires': ([.75, .73, .66, 1], 1.)}
D = json.load(open(ROOT / 'data/cam.json'))['dims']; RNG = np.random.default_rng(1759)
B, W, LX, ZC = D['B'], 15.7, D['L'], D['zC']; F = [np.array(p, float) for p in ((0, 0), (B, 0), (LX, ZC))]; R = [np.array(p, float) for p in ((0, -W), (47.9, -W - .15), (70.0, -20.8))]      # front and back wall lines (x, z)
RIDGE = [14.9, 14.65, 14.75]; EAVE = 6.95; H = 7.15


def tris(poly):
    for g in getattr(poly, 'geoms', [poly]):
        if g.geom_type == 'Polygon' and g.area > 1e-4: yield from (list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(g).geoms)


class Face:
    """An upright plane from a to b (x, z), seen from outside with a on the left; s runs a -> b, o outward."""
    def __init__(s, m, a, b): s.m, s.a = m, np.array(a, float); d = np.array(b, float) - s.a; s.L = float(np.linalg.norm(d)); s.t = d / s.L; s.n = np.array([-s.t[1], s.t[0]])
    def P(s, u, y, o=0.): q = s.a + s.t * u + s.n * o; return (q[0], y, q[1])
    def face(s, mat, pts, o=0.):
        p = [s.P(u, y, o) for u, y in pts]; N = sum(np.cross(np.subtract(p[i], p[0]), np.subtract(p[i + 1], p[0])) for i in range(1, len(p) - 1)); s.m.poly(mat, p if N @ np.array([s.n[0], 0, s.n[1]]) > 0 else p[::-1])
    def box(s, mat, u0, u1, y0, y1, o0, o1):
        s.face(mat, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], o1); q = [(u0, y0), (u1, y0), (u1, y1), (u0, y1)]
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]): s.m.poly(mat, [s.P(a, b, o0), s.P(c, d, o0), s.P(c, d, o1), s.P(a, b, o1)], two_sided=True)


def stones(f, shape, cw, ch, mat='joint', seed=1):
    """The 'stonework': irregular joints scored in the plaster (cells cw x ch ft), each with a lit upper lip."""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = shape.bounds; nx, ny = max(2, int((x1 - x0) / cw)), max(2, int((y1 - y0) / ch)); pts = [((x0 + (i + .5 + (j % 2) * .5 + r.uniform(-.42, .42)) * (x1 - x0) / nx) / cw, (y0 + (j + .5 + r.uniform(-.38, .38)) * (y1 - y0) / ny) / ch) for i in range(-1, nx + 1) for j in range(-1, ny + 1)]
    inner = shape.buffer(-.05); seen = set()
    for c in shapely.voronoi_polygons(MultiPoint(pts)).geoms:
        q = [(x * cw, y * ch) for x, y in c.exterior.coords]
        for a, b in zip(q, q[1:]):
            k = tuple(sorted(((round(a[0], 2), round(a[1], 2)), (round(b[0], 2), round(b[1], 2)))))
            if k in seen or r.random() < .13: continue
            seen.add(k); g = LineString([a, b]).intersection(inner)
            for l in getattr(g, 'geoms', [g]):
                if l.geom_type != 'LineString' or l.length < .12: continue
                (ax, ay), (bx, by) = l.coords[0], l.coords[-1]; d = np.array([bx - ax, by - ay]); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]]) * (1 if d[0] >= 0 else -1); w0, w1 = r.uniform(.02, .05), r.uniform(.02, .05)
                f.face(mat, [(ax - n[0] * w0, ay - n[1] * w0), (bx - n[0] * w1, by - n[1] * w1), (bx + n[0] * w1, by + n[1] * w1), (ax + n[0] * w0, ay + n[1] * w0)], .012); e = n * .075
                f.face('light', [(ax - e[0] - n[0] * .03, ay - e[1] - n[1] * .03), (bx - e[0] - n[0] * .03, by - e[1] - n[1] * .03), (bx - e[0] * .5, by - e[1] * .5), (ax - e[0] * .5, ay - e[1] * .5)], .01)


def wall(m, a, b, top, holes, seed, cw=1.35, ch=.72):
    f = Face(m, a, b); g = Polygon([(0, -1.5), (f.L, -1.5), (f.L, top), (0, top)]); cut = shapely.union_all([SB(u0, y0, u1, y1) for u0, u1, y0, y1, _ in holes]) if holes else Polygon()
    for t in tris(g.difference(cut)): f.face('plaster', t)
    stones(f, SB(.05, 0, f.L - .05, top - .5).difference(cut.buffer(.12)), cw, ch, seed=seed)
    for u0, u1, y0, y1, kind in holes:
        dp = 1.0 if kind == 'w' else 1.3
        for p, q in (((u0, y0), (u0, y1)), ((u1, y0), (u1, y1)), ((u0, y1), (u1, y1)), ((u0, y0), (u1, y0))): m.poly('reveal', [f.P(*p, 0), f.P(*q, 0), f.P(*q, -dp), f.P(*p, -dp)], two_sided=True)
        if kind == 'w':
            f.face('glass', [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], -.32); w = .13
            for s0, s1, t0, t1 in ((u0, u0 + w, y0, y1), (u1 - w, u1, y0, y1), (u0, u1, y1 - w, y1), (u0, u1, y0, y0 + w)): f.box('frame', s0, s1, t0, t1, -.3, .03)
            f.box('coping', u0 - .15, u1 + .15, y0 - .16, y0, 0, .2)
        else:
            m.poly('floor', [f.P(u0, .02, .1), f.P(u1, .02, .1), f.P(u1, .02, -7), f.P(u0, .02, -7)], two_sided=True); f.face('dark', [(u0 - 1.5, 0), (u1 + 1.5, 0), (u1 + 1.5, y1), (u0 - 1.5, y1)], -7)
            for u in (u0 - .02, u1 + .02): m.poly('dark', [f.P(u, 0, -1.3), f.P(u, y1, -1.3), f.P(u, y1, -7), f.P(u, 0, -7)], two_sided=True)
            m.poly('dark', [f.P(u0, y1, -1.3), f.P(u1, y1, -1.3), f.P(u1, y1, -7), f.P(u0, y1, -7)], two_sided=True); f.box('coping', u0 - .1, u1 + .1, -.12, .06, -.5, .35)
            f.box('wood2', u0, u0 + .12, .06, y1, -3.9, -1.25)                                # the door, opened inward
    return f


def S(i, t, y):                                                    # a point across the house at station i (0 east gable, 1 the bend, 2 west gable): t 0 front wall, 1 back wall
    q = F[i] + (R[i] - F[i]) * t; return np.array([q[0], y, q[1]])


def thatch(m):
    T0, T1 = -.055, .5; up = np.array([0, 1., 0])
    def surf(k, side, u, v):                                       # segment k, u along 0..1, v eave 0 .. ridge 1, with a slight belly
        t = (T0 + (T1 - T0) * v); t = t if side == 0 else 1 - t; y = EAVE + .55 + (RIDGE[k] + (RIDGE[k + 1] - RIDGE[k]) * u - EAVE - .55) * v + .28 * math.sin(math.pi * v); return S(k, t, y) * (1 - u) + S(k + 1, t, y) * u + up * (.10 * math.sin(u * 23 + k * 2 + v * 5) * (1 - abs(2 * v - 1)))
    for k, (u0, u1, n) in enumerate(((.022, 1, 26), (0, .955, 12))):
        for side in (0, 1):
            sg = 1 if side == 0 else -1; V = np.linspace(0, 1, 9); U = np.linspace(u0, u1, n + 1); p = np.array([[surf(k, side, u, v) for v in V] for u in U])
            for i in range(n):
                for j in range(8):
                    q = [p[i, j], p[i + 1, j], p[i + 1, j + 1], p[i, j + 1]]; N = np.cross(q[1] - q[0], q[3] - q[0]); m.poly('thatch', q if N[1] > 0 else q[::-1])
                a, b = p[i, 0], p[i + 1, 0]; inn = S(k, .02 if side == 0 else .98, EAVE - .15) - S(k, T0 if side == 0 else 1 - T0, EAVE - .15); m.poly('straw2', [a, b, b - up * .72 + inn * .12, a - up * .72 + inn * .12], two_sided=True); m.poly('straw2', [a - up * .72 + inn * .12, b - up * .72 + inn * .12, b - up * .5 + inn, a - up * .5 + inn], two_sided=True)
            L = np.linalg.norm(p[-1, 0] - p[0, 0])
            for _ in range(int(L * (62 if side == 0 else 40))):          # loose straw, mostly down the slope
                u, v = RNG.uniform(u0 + .003, u1 - .003), RNG.uniform(.0, .99) ** 1.0; a = surf(k, side, u, v); dl = RNG.uniform(.6, 1.7); du = RNG.normal(0, .35) * dl / L; b = surf(k, side, float(np.clip(u + du, u0, u1)), max(-.05, v - dl / 10.5)); N = np.cross(surf(k, side, min(u + .01, 1), v) - a, surf(k, side, u, v + .01) - a); N /= np.linalg.norm(N); N = N if N[1] > 0 else -N
                a, b = a + N * RNG.uniform(.02, .07), b + N * RNG.uniform(.03, .12); d = (b - a) / np.linalg.norm(b - a); w = np.cross(N, d) * RNG.uniform(.018, .04); q = [a - w, a + w, b + w, b - w]; c = np.cross(q[1] - q[0], q[3] - q[0]); m.poly('straw' if RNG.random() < .62 else 'straw2', q if c @ N > 0 else q[::-1])
            for _ in range(int(L * 9)):                                    # the ragged eave
                u = RNG.uniform(u0, u1); a = surf(k, side, u, .02); e = surf(k, side, min(u + .01, 1), .02) - a; e /= np.linalg.norm(e); b = a - up * RNG.uniform(.6, 1.15) + e * RNG.normal(0, .22); w = e * RNG.uniform(.03, .06); m.poly('straw' if RNG.random() < .4 else 'straw2', [a - w, a + w, b + w * .4, b - w * .4], two_sided=True)
        a, b = S(k, .5, RIDGE[k] + .1), S(k + 1, .5, RIDGE[k + 1] + .1); a, b = a + (b - a) * u0, a + (b - a) * u1; n = 16 if k == 0 else 7      # turf ridge roll
        for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m.cyl('straw2', p + up * RNG.uniform(-.05, .05), q + up * RNG.uniform(-.05, .05), .30, seg=7, cap='straw2')


def gables(m):
    def one(a, b, prof, th, cop, seed, sgn):
        f = Face(m, a, b); g = Polygon([(0, -1.5)] + prof + [(f.L, -1.5)]); q = list(g.exterior.coords)[:-1]
        for t in tris(g): f.face('gable', t)
        stones(f, g.buffer(-.1).intersection(SB(-1, 0, 99, 99)), 2.0, 1.5, seed=seed)
        for (u0, y0), (u1, y1) in zip(prof, prof[1:]):             # coping up the skews, standing over the thatch
            m.poly('coping', [f.P(u0, y0, 0), f.P(u1, y1, 0), f.P(u1, y1, -th), f.P(u0, y0, -th)], two_sided=True); m.poly('coping', [f.P(u0, y0, -th), f.P(u1, y1, -th), f.P(u1, y1 - cop, -th), f.P(u0, y0 - cop, -th)], two_sided=True)
        for u in (0, f.L): m.poly('plaster', [f.P(u, -1.5, 0), f.P(u, prof[0][1], 0), f.P(u, prof[0][1], -th), f.P(u, -1.5, -th)], two_sided=True)
        for u0, u1 in ((-.14, 1.3), (f.L - 1.3, f.L + .14)): pass
        return f
    # the chimney gable (east): seen from outside, back wall on the left
    K = D['K']; one(R[0], F[0], [(0, K), (5.4, 14.35), (W - 6.6, 14.35), (W, K)], 1.35, 1.7, 7, 1)
    d = float(np.linalg.norm(R[2] - F[2])); one(F[2], R[2], [(0, D['K2'] + .25), (d * .5 - .35, 15.25), (d * .5 + .35, 15.25), (d, D['K2'] + .25)], .7, .8, 9, 1)
    for x0, x1, z0, z1, y0, y1, seed in ((0, 2.25, -10.3, -6.6, 12.5, 17.2, 3), (24., 26., -9.8, -5.9, 11.2, 16.7, 4)):
        c = [(x0, z0), (x0, z1), (x1, z1), (x1, z0)]
        for i in range(4):
            f = Face(m, c[i], c[(i + 1) % 4]); f.face('gable' if i == 0 else 'plaster', [(0, y0), (f.L, y0), (f.L, y1), (0, y1)]); stones(f, SB(.03, max(y0, 13.4 if x0 < 1 else 12.5), f.L - .03, y1), 1.1, .95, seed=seed * 10 + i)
        m.box('coping', x0 - .28, x1 + .28, y1, y1 + .5, z0 - .28, z1 + .28); m.box('dark', x0 + .6, x1 - .6, y1 + .5, y1 + .53, z0 + 1, z1 - 1)
    m.cyl('iron', (24.6, 17.1, -8.9), (24.6, 18.3, -8.9), .05, seg=5, cap='iron')


def banner(m, x, z, top, hoist, fly, col, drop, seed):
    """A flag hanging in light air, blown toward the east gable; col(f, h) gives its colors."""
    n, k = 16, 13; r = np.random.default_rng(seed); a = r.uniform(0, 6)
    def Q(f, h): return (x - .18 - fly * .52 * f * (1 - .12 * h), top - h * hoist * (1 - .1 * f) - drop * f ** 1.15, z + .38 * math.sin(f * 9 + a + h) * f ** .5 + .15 * math.sin(h * 5 + f * 5))
    for i in range(n):
        for j in range(k): f0, f1, h0, h1 = i / n, (i + 1) / n, j / k, (j + 1) / k; m.poly(col((f0 + f1) / 2, (h0 + h1) / 2), [Q(f0, h1), Q(f1, h1), Q(f1, h0), Q(f0, h0)], two_sided=True)


def flags(m):
    e = S(2, .5, 0); e = e + (S(1, .5, 0) - e) * .02
    for x, z, y0, y1 in ((14.75, -W / 2, 14.6, 25.4), (48.5, -W / 2 - .1, 14.4, 24.7), (e[0], e[2], 15., 24.8)):
        m.box('pole', x - .22, x + .22, y0 - .3, y0 + 1.25, z - .22, z + .22); m.cyl('pole', (x, y0 + 1.2, z), (x, y1, z), .16, seg=10, cap='pole'); m.cyl('pole', (x, y1 - .12, z), (x, y1, z), .24, seg=10, cap='pole'); sphere(m, 'pole', (x, y1 + .25, z), .27, 12, 8)
        g = (x + 6.5, 7.2, 1.0); m.cyl('wires', (x, y1 - .4, z), g, .018, seg=3, cap=None)                        # halyard down to the eave
    us = lambda f, h: 'blue' if f < .4 and h < 7 / 13 else ('red' if int(h * 13) % 2 == 0 else 'white')      # noqa: E731
    def lion(f, h): b = min(f, 1 - f, h, 1 - h); return 'red' if .07 < b < .12 or .16 < b < .2 or (abs(f - .5) < .14 and .3 < h < .72) else 'gold'
    st = lambda f, h: 'white' if abs(f - h) < .1 or abs(f + h - 1) < .1 else 'blue'      # noqa: E731
    banner(m, 14.75, -W / 2, 24.4, 5.2, 7.5, lion, 5.0, 2); banner(m, 48.5, -W / 2 - .1, 23.9, 5.2, 8., us, 4.6, 3); banner(m, e[0], e[2], 22.8, 4.2, 4., st, 4.5, 4)


def bench(m, f, u, o, w=3.3):
    """Folding slat bench facing out from wall f."""
    B_ = lambda mat, u0, u1, y0, y1, o0, o1: f.box(mat, u0, u1, y0, y1, o0, o1)      # noqa: E731
    for k in range(4): B_('bench', u - w / 2, u + w / 2, 1.42, 1.5, o + .1 + k * .34, o + .38 + k * .34)
    for y, d in ((1.95, .0), (2.42, -.1), (2.88, -.2)): B_('bench', u - w / 2, u + w / 2, y, y + .24, o + d, o + d + .07)
    from build_hospital_bar import bar
    for s in (u - w / 2 + .35, u + w / 2 - .35): bar(m, 'iron', f.P(s, 0, o + 1.45), f.P(s, 3.1, o - .28), .08); bar(m, 'iron', f.P(s, 0, o - .1), f.P(s, 1.42, o + 1.35), .08)


def cottage(m):
    f1 = wall(m, F[0], F[1], H, [(4.87, 6.93, 3.27, 6.29, 'w'), (10.16, 13.2, 0, 6.41, 'd'), (18.83, 20.77, 3.16, 6.21, 'w'), (31.78, 33.55, 3.2, 5.57, 'w'), (35.88, 38.69, 0, 6.41, 'd'), (41.52, 42.72, 3.26, 6.21, 'w'), (47.22, 49.95, 0, 6.38, 'd')], 1)
    k = float(np.linalg.norm(F[2] - F[1])) / (LX - B); wall(m, F[1], F[2], H, [((60.9 - B) * k, (62. - B) * k, 3.53, 6.03, 'w')], 2)
    # back wall: openings by distance from the chimney end, off the stereoview
    rb = lambda a, b, y0, y1, q='w': (a, b, y0, y1, q)      # noqa: E731
    LR = float(np.linalg.norm(R[1] - R[0])); X = [rb(6.4, 7.7, 2.95, 5.3), rb(22., 23.8, 3.4, 6.2), rb(30.5, 31.8, 3.4, 6.2), rb(36.1, 37.9, 3.4, 6.2), rb(44.4, 47.4, 0, 6.4, 'd')]; b1 = wall(m, R[1], R[0], H, [(LR - b, LR - a, y0, y1, q) for a, b, y0, y1, q in X], 5)
    L2 = float(np.linalg.norm(R[2] - R[1])); wall(m, R[2], R[1], H, [(L2 - (b - LR), L2 - (a - LR), y0, y1, 'w') for a, b, y0, y1 in ((55.2, 57.3, 3.4, 6.2), (60., 61.1, 3.3, 5.7))], 6)
    gables(m); thatch(m); flags(m)
    f1.box('sign', 8.99, 10.1, 4.33, 5.13, .0, .1); text(f1, 'Admission', 9.54, 4.93, .19, .11, 'letter', wide=.92, dirn=1); text(f1, '10¢', 9.6, 4.57, .26, .11, 'letter', wide=.5, dirn=1)
    f1.box('sign', 24.16, 27.59, 4.48, 6.17, 0, .12); c = (24.16 + 27.59) / 2
    for w_, y, h, wd in (('Robert Burns the Ayrshire Poet', 5.79, .42, 3.2), ('WAS BORN UNDER THIS ROOF', 5.27, .24, 2.9), ('25th JANUARY 1759 - DIED 21st JULY 1796', 4.82, .24, 3.2)): text(f1, w_, c, y, h, .13, 'letter', wide=wd, dirn=1)
    m.cyl('iron', f1.P(12.2, 6.75, .1), f1.P(12.2, 6.75, 1.3), .03, seg=5, cap=None); m.cyl('white', f1.P(12.2, 6.35, 1.3), f1.P(12.2, 6.7, 1.3), .2, seg=10, cap='white'); sphere(m, 'white', f1.P(12.2, 6.3, 1.3), .13, 8, 6)      # the lamp over the door (UW AWC2783)
    for u in (2.6, 19.4, 33.1, 44.6): bench(m, f1, u, 1.2)
    for u in (17., 42.): bench(m, b1, u, 1.2)


def lattice(m):
    """Ginseng lattice: only the Sanborn's outline (one story, open lattice) and the braced poles at the edge of UW AWC2784. Everything else is a guess at an ordinary ginseng shade."""
    from build_hospital_bar import bar
    c = [np.array(P.to_plan(*p)) for p in ((7635393.46, 689761.4), (7635388.8, 689775.5), (7635358.3, 689765.4), (7635362.3, 689752.25))]; Q = lambda s, t: (c[0] * (1 - s) + c[3] * s) * (1 - t) + (c[1] * (1 - s) + c[2] * s) * t      # noqa: E731
    V = lambda s, t, y: (Q(s, t)[0], y, Q(s, t)[1]); N, T = 5, 3; HT = 7.8      # noqa: E731
    for i in range(N):
        for j in range(T): m.cyl('wood', V(i / (N - 1), j / (T - 1), -1), V(i / (N - 1), j / (T - 1), HT), .16, seg=7, cap='wood')
        bar(m, 'wood', V(i / (N - 1), 0, HT), V(i / (N - 1), 1, HT), .18, .3)
    for j in range(T): bar(m, 'wood', V(0, j / 2, HT + .15), V(1, j / 2, HT + .15), .18, .3)
    for a, b in ((0, .125), (.875, 1.)):
        for t in (0, 1): bar(m, 'wood', V(a, t, 0 if a == 0 else HT), V(b, t, HT if a == 0 else 0), .16)
    for s in (0, 1):
        for t0, t1 in ((0, .25), (1, .75)): bar(m, 'wood', V(s, t0, HT), V(s, t1, 3.6), .16); bar(m, 'wood', V(s, t0, .2), V(s, t1, 3.6), .16)
    for k in range(96): s = k / 95; bar(m, 'wood2', V(s, -.03, HT + .36), V(s, 1.03, HT + .36), .17, .05)                    # laths, half open
    for t in (0, 1):
        for k in range(9): y = .6 + k * .85; bar(m, 'wood2', V(0, t, y), V(1, t, y), .05, .14)
    for t in (.14, .38, .62, .86):
        a, b, w = V(.03, t, 0), V(.97, t, 0), .055; m.poly('soil', [V(.03, t - w, .35), V(.97, t - w, .35), V(.97, t + w, .35), V(.03, t + w, .35)], two_sided=True)
        for u in (t - w, t + w): m.poly('wood2', [V(.03, u, -.4), V(.97, u, -.4), V(.97, u, .4), V(.03, u, .4)], two_sided=True)
        for k in range(38): leaves(m, V(.05 + .9 * k / 37, t + RNG.uniform(-.03, .03), .95), (.42, .16, .42), 9, (.1, .2))


def leaves(m, c, r, n, s=(.18, .34), bloom=0):
    for i in range(n):
        v = RNG.normal(size=3); v /= np.linalg.norm(v); p = np.array(c) + v * np.array(r) * RNG.uniform(.4, 1.05); a = RNG.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, RNG.normal(size=3)); b /= np.linalg.norm(b); k = RNG.uniform(*s)
        m.poly('bloom' if RNG.random() < bloom else ('leaf' if i % 3 else 'leaf2'), [p - a * k, p - b * k * .6, p + a * k, p + b * k * .6], two_sided=True)


def site(m, U, V, Z):
    """Review page only: gravel walk, the experimental garden's rose rows, the lumber pile, barrels, the camp and the pergola."""
    from build_hospital_bar import bar
    from scipy.interpolate import RegularGridInterpolator as RG
    G = RG((V[:, 0], U[0]), Z, bounds_error=False, fill_value=None); h = lambda x, z: float(G((z, x)))      # noqa: E731
    ring = Polygon([(-6, 1), (B, .3), (LX + 5, ZC - .8), (LX + 6, ZC + 7), (B, 8.5), (-6, 9)])
    for x in range(-10, 85, 5):
        for z in range(-15, 15, 5):
            for t in tris(ring.intersection(SB(x, z, x + 5, z + 5))): m.poly('gravel', [(a, h(a, b) + .07, b) for a, b in t], two_sided=True)
    for z in (15, 21.5, 28, 34.5, 41):
        for x in np.arange(-12, 74, 2.6):
            if abs(x + 25) < 6 or RNG.random() < .1: continue
            leaves(m, (x + RNG.uniform(-.5, .5), h(x, z) + 1.35, z + RNG.uniform(-.6, .6)), (1.1, 1.2, .9), 34, (.13, .27), .05)
    for _ in range(46): x, z, a = LX + RNG.uniform(6, 17), ZC - RNG.uniform(3, 11), RNG.uniform(0, 6.3); y, l = h(x, z) + RNG.uniform(.1, 2.3), RNG.uniform(3, 8); bar(m, 'wood' if RNG.random() < .6 else 'wood2', (x - l / 2 * math.cos(a), y, z - l / 2 * math.sin(a)), (x + l / 2 * math.cos(a), y + RNG.uniform(-.9, .9), z + l / 2 * math.sin(a)), .55, .1)
    for x, z in ((-4, -24), (-1.5, -25.5)): y = h(x, z); m.cyl('wood', (x, y, z), (x, y + 2.9, z), .95, seg=12, cap='wood2')
    camp(m, h)


def camp(m, h):
    """The Exposition Guards' camp and the pergola (237), off LoC stereoview 2022654047 through the Trail model's camera for it, moved about 50 ft
    north so that the pergola falls on its Sanborn outline. Ends of the three tent rows are read; tent size and count per row are by eye."""
    def frame(e, n, br):
        x, z = P.to_plan(e, n); ax = np.array(P.to_plan(e + math.sin(br), n + math.cos(br))) - (x, z); ay = np.array([-ax[1], ax[0]]); y = h(x, z); return lambda s, t, v: (x + ax[0] * s + ay[0] * t, y + v, z + ax[1] * s + ay[1] * t)
    def tent(e, n, br, hs, ht, eave, ridge):                       # ridge runs along t
        Q = frame(e, n, br)
        for s in (-1, 1): m.poly('canvas', [Q(hs * s, -ht, eave), Q(hs * s, ht, eave), Q(0, ht, ridge), Q(0, -ht, ridge)], two_sided=True); m.poly('canvas', [Q(hs * s, -ht, 0), Q(hs * s, ht, 0), Q(hs * s, ht, eave), Q(hs * s, -ht, eave)], two_sided=True)
        for t in (-ht, ht): m.poly('canvas', [Q(-hs, t, 0), Q(-hs, t, eave), Q(0, t, ridge), Q(hs, t, eave), Q(hs, t, 0)], two_sided=True)
    rows = (((7635512, 689520), (7635457, 689645)), ((7635484, 689541), (7635435, 689645)), ((7635471, 689557), (7635427, 689644))); N = (12, 10, 8)
    for ((e0, n0), (e1, n1)), k in zip(rows, N):
        br = math.atan2(e1 - e0, n1 - n0)
        for i in range(k): tent(e0 + (e1 - e0) * i / (k - 1), n0 + (n1 - n0) * i / (k - 1), br, 3.9, 4.6, 2.4, 7.6)
    br = math.radians(-24); tent(7635444, 689668, br + math.pi / 2, 5, 5, 2.2, 8.5); tent(7635502, 689488, br, 8, 11, 5.5, 11.5); tent(7635474, 689478, br, 15, 17, 5.5, 17)
    c = [np.array(P.to_plan(*p)) for p in ((7635509, 689550), (7635514, 689679), (7635534, 689678), (7635528, 689548))]; Q = lambda s, t: (c[0] * (1 - s) + c[1] * s) * (1 - t) + (c[3] * (1 - s) + c[2] * s) * t      # noqa: E731
    g = lambda s, t: h(*Q(s, t)); top = max(g(s, t) for s in (0, 1) for t in (0, 1)) + 11; V = lambda s, t, y: (Q(s, t)[0], y, Q(s, t)[1])      # noqa: E731
    from build_hospital_bar import bar
    for i in range(9):
        for t in (.06, .94): m.cyl('white', V(.02 + .96 * i / 8, t, g(i / 8, t) - .3), V(.02 + .96 * i / 8, t, top), .62, seg=12, cap='white')
    for t in (.06, .94): bar(m, 'white', V(-.01, t, top + .4), V(1.01, t, top + .4), .7, .8)
    for i in range(44): bar(m, 'white', V(i / 43, -.09, top + 1.1), V(i / 43, 1.09, top + 1.1), .3, .7)
    for t in np.linspace(.0, 1., 9): bar(m, 'white', V(-.01, t, top + 1.55), V(1.01, t, top + 1.55), .22, .22)


SPOTS = [(x, z, P.GRADE) for x in (-6, 12, 30, 48, 66) for z in (3, -26)] + [(-6, -8, P.GRADE), (78, -8, P.GRADE), (78, -28, P.GRADE), (0, 8, P.GRADE - .1), (30, 8, P.GRADE - .1), (62, 6, P.GRADE - .1), (100, -8, P.GRADE - .2), (100, 8, P.GRADE - .4), (72, 16, P.GRADE - .4)]


def main():
    m = Mesh(dict(MATS)); cottage(m); lattice(m); print('triangles, bytes', write_glb(m, ROOT / 'out/burns.glb', 0., 'burns-cottage', 'burns-model/build_burns.py')); w = lambda *p: [round(c, 2) for c in P.to_world(*p)]      # noqa: E731
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': P.O[0], 'origin_n': P.O[1], 'origin_note': 'GLB origin = north-east corner of the cottage (chimney gable, front), at the ground', 'rotation_ccw_deg': P.ROT, 'glb_axes': 'GLB +X = plan x (west along the front), +Y up, +Z = plan z (north). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y', 'spot_surfaces_2913': [{'ring': [w(*p) for p in ((-8, 10), (108, 14), (108, -14), (80, -30), (-8, -28))], 'spots': [w(u, v) + [round(z, 2)] for u, v, z in SPOTS], 'pins': [], 'feather_ft': 12}], 'grade_order': 4, 'grade_ft': P.GRADE, 'grade_note': '1902 survey at the June site, city datum',
               'later_site': {'note': 'Later in the season the cottage stood east of the Trail by the roofing kiosk (LoC stereoview 2022653989, camera on the Water Chutes). Read with the camera solved on the Agricultural Building; about 20 ft uncertain.', 'chimney_end_back_corner_2913': [7635997, 690323], 'far_end_back_corner_2913': [7636060, 690355]},
               'heights_ft_above_grade': {'ridge': 14.9, 'chimney': 17.7, 'flagstaffs': 25.9}, 'plan_source': 'Sanborn June 1905 sheet 2 (scripts/plan.py); features 299 and 297'}, open(ROOT / 'out/placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        class PL: O = P.O; to_world = staticmethod(P.to_world)
        U, V, Z = review_ground(m, PL, P.GRADE, ROOT / 'out/placement.json', (-160, 190), (-330, 130), step=3.5); site(m, U, V, Z); print('review', write_glb(m, ROOT / 'out/burns_review.glb', 0., 'burns-cottage', 'burns-model/build_burns.py'))


if __name__ == '__main__': main()

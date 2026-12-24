"""Parametric model of the Lincoln Homestead (expo feature 93) and the Maine State Building, fair-time, in one GLB.

The Lincoln Homestead was the Illinois commission's copy of Abraham Lincoln's Springfield house; the Maine State Building copied Longfellow's
birthplace. Two buildings: the June 1905 Sanborn draws only the first. Heights, details and Maine's position: scripts/camera_match.py.

Assumed (no photo): the backs of both, Maine's south side, the homestead's porch floor, posts and rear wall, colours.
Left out: people, the Rest Pavilion next door (feature 94), poles and wires.

Frame (feet): x = plan u (along the homestead's front, north), y up from the homestead's floor line (top of the brick foundation), z = plan v (back).
    python scripts/build_homestead.py [--fast]     (--fast skips the review ground)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT.parent / 'scripts')]
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere  # noqa: E402
import plan  # noqa: E402

d = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
FLOOR = round(d['F'], 1)
W, V1, V2, UE = d['W'], d['V1'], d['V2'], d['UE']
OE, ET, RT, E2, AW, UT, UB, GT, GB = (d[k] for k in ('OE', 'ET', 'RT', 'E2', 'AW', 'UT', 'UB', 'GT', 'GB'))
A = [d[f'A{i}'] for i in range(1, 6)]
US = 9.0                                    # the ell's south wall, behind the porch (Sanborn)
FV, FN, FS = d['FV'], d['FN'], -57.0        # the fence: line, north corner, south end
G0, G1 = 18.1, 22.7                         # the gate

MATS = {
    'wall': ([0.66, 0.56, 0.42, 1], .95), 'lap': ([0.62, 0.52, 0.39, 1], .95), 'trim': ([0.60, 0.50, 0.37, 1], .9), 'shutter': ([0.07, 0.12, 0.09, 1], .85),
    'white': ([0.95, 0.94, 0.90, 1], .9), 'lapw': ([0.93, 0.92, 0.88, 1], .95), 'skirt': ([0.50, 0.48, 0.44, 1], .95), 'sash': ([0.92, 0.90, 0.84, 1], .8), 'glass': ([0.13, 0.15, 0.17, 1], .25),
    'curtain': ([0.86, 0.84, 0.77, 1], .95), 'dark': ([0.08, 0.07, 0.06, 1], .9), 'door': ([0.30, 0.20, 0.13, 1], .7), 'shingle': ([0.30, 0.27, 0.24, 1], .95), 'shingle2': ([0.17, 0.16, 0.16, 1], .95),
    'brick': ([0.55, 0.30, 0.23, 1], .95), 'joint': ([0.80, 0.76, 0.68, 1], .95), 'fence': ([0.60, 0.52, 0.40, 1], .9), 'step': ([0.88, 0.86, 0.80, 1], .9), 'deck': ([0.52, 0.47, 0.39, 1], .95),
    'sign': ([0.42, 0.40, 0.34, 1], .9), 'pole': ([0.95, 0.94, 0.90, 1], .6), 'flagw': ([0.93, 0.92, 0.88, 1], .9), 'flag': ([0.70, 0.16, 0.18, 1], .9), 'flagb': ([0.18, 0.22, 0.45, 1], .9),
    'trunk': ([0.30, 0.22, 0.15, 1], 1.), 'leaf': ([0.22, 0.34, 0.16, 1], 1.), 'leaf2': ([0.31, 0.43, 0.21, 1], 1.), 'iron': ([0.14, 0.14, 0.14, 1], .7),
}


class Wall:
    """A wall plane: axis 'z' faces -z (sign -1) or +z at z = c; axis 'x' faces -x or +x at x = c. s runs along it."""
    def __init__(self, m, axis, c, sign):
        self.m, self.axis, self.c, self.sign = m, axis, c, sign
        self.n = np.array([0, 0, sign]) if axis == 'z' else np.array([sign, 0, 0])

    def P(self, s, y, o):
        return (s, y, self.c + self.sign * o) if self.axis == 'z' else (self.c + self.sign * o, y, s)

    def quad(self, mat, pts):
        """pts = [(s, y, o)], turned to face outward."""
        p = [self.P(*q) for q in pts]; n = sum(np.cross(np.subtract(p[i], p[0]), np.subtract(p[i + 1], p[0])) for i in range(1, len(p) - 1))
        self.m.poly(mat, p if n @ self.n > 0 else p[::-1])

    def face(self, mat, pts, o=0.0): self.quad(mat, [(s, y, o) for s, y in pts])

    def box(self, mat, s0, s1, y0, y1, o0, o1):
        a, b = sorted((self.c + self.sign * o0, self.c + self.sign * o1))
        self.m.box(mat, s0, s1, y0, y1, a, b) if self.axis == 'z' else self.m.box(mat, a, b, y0, y1, s0, s1)

    def solid(self, mat, pts, o0, o1):
        self.face(mat, pts, o1)
        for (a, b), (c, e) in zip(pts, pts[1:] + pts[:1]):
            self.m.poly(mat, [self.P(a, b, o0), self.P(c, e, o0), self.P(c, e, o1), self.P(a, b, o1)], two_sided=True)


def siding(w, s0, s1, y0, top, pitch, mats=('wall', 'lap')):
    """Lapped clapboards from y0 up; top = a height or a function s-range(y) -> (s0, s1) for a gable, with its peak."""
    peak, rng = (top, lambda y: (s0, s1)) if not isinstance(top, tuple) else top
    n = int(math.ceil((peak - y0) / pitch))
    for k in range(n):
        a, b = y0 + k * pitch, min(peak, y0 + (k + 1) * pitch); (p, q), (r, t) = rng(a), rng(b)
        w.quad(mats[0], [(p, a, .07), (q, a, .07), (t, b, .015), (r, b, .015)] if t - r > .02 else [(p, a, .07), (q, a, .07), ((r + t) / 2, b, .015)])
        w.quad(mats[1], [(p, a, .0), (q, a, .0), (q, a + .035, .075), (p, a + .035, .075)])


def shutter(w, a, b, y0, y1, o=.12, louvres=True):
    w.box('shutter', a, b, y0, y1, 0, o)
    if louvres:
        ym = (y0 + y1) / 2
        for p, q in ((y0 + .22, ym - .1), (ym + .1, y1 - .22)):
            n = max(3, int((q - p) / .24))
            for k in range(n):
                y = p + (q - p) * k / n; w.quad('shutter', [(a + .16, y, o + .055), (b - .16, y, o + .055), (b - .16, y + (q - p) / n, o + .005), (a + .16, y + (q - p) / n, o + .005)])


def window(w, c, y0, y1, half, sh=1.42, state='open', cap='ears', trim='trim', curtain=.45, nx=3, ny=4):
    """Six over six sash, casing, sill, shutters open or closed. cap: 'ears' (the homestead's shouldered casing), 'cornice' (Maine), None."""
    a, b = c - half, c + half
    w.box(trim, a - .3, b + .3, y0 - .05, y1 + .3, 0, .13); w.box(trim, a - .5, b + .5, y0 - .26, y0 - .02, 0, .32)
    if cap == 'ears':
        w.box(trim, a - .55, b + .55, y1 + .22, y1 + .5, 0, .2)
        for s in (a - .42, b + .42):
            w.box(trim, s - .13, s + .13, y1 - .05, y1 + .62, 0, .22); w.box('dark', s - .05, s + .05, y1 + .1, y1 + .2, 0, .235)
    elif cap == 'cornice':
        w.solid(trim, [(a - .6, y1 + .5), (b + .6, y1 + .5), (b + .75, y1 + .85), (a - .75, y1 + .85)], 0, .48); w.box(trim, a - .45, b + .45, y1 + .3, y1 + .52, 0, .2)
    if state == 'closed':
        shutter(w, a, c - .01, y0, y1, .2); shutter(w, c + .01, b, y0, y1, .2); return
    w.box('glass', a, b, y0, y1, 0, .145); ym = (y0 + y1) / 2
    if curtain:
        w.box('curtain', a + .12, b - .12, y0 + .1, y0 + (y1 - y0) * curtain, 0, .15)
    for p, q in ((a, a + .16), (b - .16, b)):
        w.box('sash', p, q, y0, y1, 0, .19)
    for y, h in ((y0 + .1, .1), (ym, .09), (y1 - .08, .08)):
        w.box('sash', a, b, y - h, y + h, 0, .19)
    for k in range(1, nx):
        s = a + (b - a) * k / nx; w.box('sash', s - .035, s + .035, y0, y1, 0, .175)
    for k in range(1, ny):
        y = y0 + (y1 - y0) * k / ny; w.box('sash', a, b, y - .03, y + .03, 0, .175)
    if state != 'none':
        shutter(w, a - .1 - sh, a - .1, y0, y1); shutter(w, b + .1, b + .1 + sh, y0, y1)


def bricks(m, x0, x1, y0, y1, z0, z1, course=.24, faces=True):
    """Brickwork: a mortar core with proud courses."""
    m.box('joint', x0, x1, y0, y1, z0, z1); n = max(1, int(round((y1 - y0) / course))); h = (y1 - y0) / n
    for k in range(n):
        m.box('brick', x0 - .02, x1 + .02, y0 + k * h + .025, y0 + (k + 1) * h - .025, z0 - .02, z1 + .02)
        if faces:                                                             # upright joints on the four faces
            for a, b, ax in ((x0, x1, 'x'), (z0, z1, 'z')):
                s = a + (.33 if k % 2 else .66)
                while s < b - .1:
                    ya, yb = y0 + k * h + .02, y0 + (k + 1) * h - .02
                    for e in ((z0, z1) if ax == 'x' else (x0, x1)):
                        o = .026 * (1 if e in (z1, x1) else -1)
                        q = [(s - .02, ya, e + o), (s + .02, ya, e + o), (s + .02, yb, e + o), (s - .02, yb, e + o)]
                        m.poly('joint', q if ax == 'x' else [(z, y, x) for x, y, z in q], two_sided=True)
                    s += .7


def chimney(m, x, z, hx, hz, foot, top, cap=.16):
    bricks(m, x - hx, x + hx, foot, top - 1.25, z - hz, z + hz)
    bricks(m, x - hx - cap, x + hx + cap, top - 1.25, top - .75, z - hz - cap, z + hz + cap); bricks(m, x - hx - .04, x + hx + .04, top - .75, top, z - hz - .04, z + hz + .04)
    m.box('dark', x - hx * .55, x + hx * .55, top, top + .03, z - hz * .55, z + hz * .55)


def slope(m, mat, pts, t=.32, courses=0):
    """A roof plane with thickness; pts run eave a, eave b, then up to the ridge. courses = shingle lines."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); p = p if n[1] > 0 else p[::-1]
    m.poly(mat, p); q = p - [0, t, 0]; m.poly(mat, q[::-1])
    for i in range(len(p)):
        j = (i + 1) % len(p); m.poly(mat, [p[i], p[j], q[j], q[i]], two_sided=True)
    if courses:
        e0, e1, r1 = (np.array(v, float) for v in pts[:3]); r0 = np.array(pts[3], float) if len(pts) > 3 else r1; L = np.linalg.norm((r1 + r0) / 2 - (e0 + e1) / 2); N = int(L / courses); up = np.array([0, .035, 0])
        for k in range(1, N):
            a, b = e0 + (r0 - e0) * k / N, e1 + (r1 - e1) * k / N; a2, b2 = e0 + (r0 - e0) * (k - .16) / N, e1 + (r1 - e1) * (k - .16) / N
            m.poly('dark' if mat == 'shingle2' else 'trim', [a2 + up, b2 + up, b + up * .3, a + up * .3], two_sided=True)


def bracket(w, s, y, drop=.95, out=.85, wd=.17):
    """One scrolled eave bracket under a soffit at y."""
    pr = [(0, y), (out, y), (out, y - .2), (out * .72, y - .36), (out * .42, y - .5), (.3, y - drop), (0, y - drop)]
    for a, b in zip(pr, pr[1:]):
        w.m.poly('trim', [w.P(s - wd, a[1], a[0]), w.P(s + wd, a[1], a[0]), w.P(s + wd, b[1], b[0]), w.P(s - wd, b[1], b[0])], two_sided=True)
    for e in (-wd, wd):
        w.m.poly('trim', [w.P(s + e, y_, o) for o, y_ in pr], two_sided=True)


def text(w, words, s, y, h, o, mat, wide=None, face='serif', depth=.04, dirn=-1):
    """Flat raised capitals centred at s; dirn = the way they read along s."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    import shapely
    g = Polygon()
    for r in sorted((Polygon(p).buffer(0) for p in TextPath((0, 0), words, size=100, prop=FontProperties(family=face, weight='bold')).to_polygons() if len(p) > 3), key=lambda r: -r.area):
        g = g.symmetric_difference(r)
    x0, y0, x1, y1 = g.bounds; k = h / (y1 - y0); kx = wide / (x1 - x0) if wide else k
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        w.face(mat, [(s + dirn * (x - (x0 + x1) / 2) * kx, y - h / 2 + (q - y0) * k) for x, q in list(t.exterior.coords)[:3]], o + depth)


def tree(m, x, y, z, h, r, seed):
    """A young street tree: bare stem and a ragged crown of leaves."""
    rng = np.random.default_rng(seed); m.cyl('trunk', (x, y, z), (x, y + h * .8, z), .13, seg=6, cap=None); c = np.array([x, y + h * .66, z])
    for i in range(420):
        v = rng.normal(size=3); v /= np.linalg.norm(v); p = c + v * rng.uniform(.35, 1) ** .6 * np.array([r, h * .36, r]) * rng.uniform(.75, 1.1)
        a, b = rng.normal(size=3), rng.normal(size=3); a /= np.linalg.norm(a); b -= a * (a @ b); b /= np.linalg.norm(b); s = rng.uniform(.2, .38)
        m.poly('leaf' if i % 3 else 'leaf2', [p - a * s, p - b * s * .6, p + a * s, p + b * s * .6], two_sided=True)


# ---------------------------------------------------------------- the Lincoln Homestead
def corner_boards(w, s0, s1, y1):
    for a, b in ((s0, s0 + .4), (s1 - .4, s1)):
        w.box('trim', a, b, 0, y1, 0, .12)
    for a, b in ((s0 + .4, s0 + 1.6), (s1 - 1.6, s1 - .4)):
        w.box('trim', a, b, 0, y1, 0, .2); w.box('trim', a - .06, b + .06, 0, .7, 0, .27); w.box('trim', a - .08, b + .08, y1 - .4, y1, 0, .3)


def homestead(m):
    pitch, c = .5, V1 / 2; sl = (RT - ET) / (c + OE); FR = 19.05                # frieze board's foot; the soffit at 20.1
    f, b = Wall(m, 'z', 0, -1), Wall(m, 'z', V1, 1); n, s = Wall(m, 'x', W, 1), Wall(m, 'x', 0, -1)
    en, es, eb = Wall(m, 'x', UE, 1), Wall(m, 'x', US, -1), Wall(m, 'z', V2, 1)
    bricks(m, .12, W - .12, -5, 0, .12, V1 - .12, faces=False); bricks(m, .12, UE - .12, -5, 0, V1 - .3, V2 - .12, faces=False)
    gable = (RT - .35, lambda y: (0, V1) if y < 20 else (max(0, c - (RT - .35 - y) / sl), min(V1, c + (RT - .35 - y) / sl)))
    siding(f, 0, W, 0, 20.1, pitch); siding(b, 0, W, 0, 20.1, pitch)
    for w in (n, s):
        siding(w, 0, V1, 0, gable, pitch)
    siding(en, V1, V2, 0, 19.0, pitch); siding(es, V1, V2, 0, 19.0, pitch); siding(eb, US, UE, 0, 19.0, pitch)
    for w, a, e in ((f, 0, W), (n, 0, V1), (s, 0, V1)):
        corner_boards(w, a, e, FR)
    f.box('trim', 0, W, FR - .45, 20.1, 0, .14); b.box('trim', 0, W, FR - .45, 20.1, 0, .14); f.box('trim', 0, W, FR - .5, FR - .38, 0, .2)
    en.box('trim', V2 - .5, V2, 0, 19, 0, .12); en.box('trim', V1, V1 + .5, 0, 19, 0, .1); eb.box('trim', US, US + .5, 0, 19, 0, .12); eb.box('trim', UE - .5, UE, 0, 19, 0, .12)
    en.box('trim', V1, V2, 18.0, 19.1, 0, .13); eb.box('trim', US, UE, 18.0, 19.1, 0, .13); es.box('trim', V1, V2, 18.0, 19.1, 0, .13)
    for k in range(16):
        u = 1.0 + (W - 2) * k / 15; bracket(f, u, 20.1); bracket(b, u, 20.1)
    # eaves, returns, rakes
    for z0, z1 in ((-OE, .1), (V1 - .1, V1 + OE)):
        m.box('trim', -OE, W + OE, 20.1, 20.2, z0, z1)
    for z, sg in ((-OE, -1), (V1 + OE, 1)):
        m.box('trim', -OE, W + OE, 20.1, ET - .32, z, z - sg * .16); m.box('trim', -OE - .08, W + OE + .08, ET - .38, ET - .1, z + sg * .2, z - sg * .1)
    for w in (n, s):
        for a, e in ((-OE, 3.9), (V1 - 3.9, V1 + OE)):
            w.box('trim', a, e, 20.1, 20.95, 0, OE); w.box('trim', a - .05, e + .05, 20.72, 20.95, 0, OE + .1)
            w.box('trim', max(a, 0), min(e, V1), FR - .45, 20.1, 0, .2)
        for q in (.75, 2.9, V1 - 2.9, V1 - .75):
            bracket(w, q, 20.1)
        for sg in (-1, 1):                                                   # raking board and its brackets
            e, top = c + sg * (c + OE), ET
            w.solid('trim', [(e, top - 1.05), (c, RT - 1.05), (c, RT - .28), (e, top - .28)], OE - .16, OE); w.solid('trim', [(e, top - 1.0), (c, RT - 1.0), (c, RT - .9), (e, top - .9)], 0, OE)
            for k in range(1, 5):
                q = c + sg * (.9 + k * 1.65 - 1.0); bracket(w, q, RT - 1.0 - abs(q - c) * sl, .8, .75, .15)
    slope(m, 'shingle', [(-OE - .05, ET, -OE), (W + OE + .05, ET, -OE), (W + OE + .05, RT, c), (-OE - .05, RT, c)], .3, 1.1)
    slope(m, 'shingle', [(-OE - .05, ET, V1 + OE), (W + OE + .05, ET, V1 + OE), (W + OE + .05, RT, c), (-OE - .05, RT, c)], .3, 1.1)
    m.box('shingle', -OE, W + OE, RT - .06, RT + .08, c - .16, c + .16)
    # the ell: low roof behind (its shape assumed), bracketed eaves
    x0, x1, zb, yr = US - OE, UE + OE, V2 + OE, E2 + 1.9; xm = (x0 + x1) / 2
    m.box('trim', x0, x1, 19.05, 19.15, V1, zb)
    for p, q, r, t in ((x0, x0 + .16, V1, zb), (x1 - .16, x1, V1, zb), (x0, x1, zb - .16, zb)):
        m.box('trim', p, q, 19.05, E2 - .25, r, t)
    slope(m, 'shingle', [(x0, E2, V1 - .5), (x0, E2, zb), (xm, yr, zb - 9), (xm, yr, V1 - .5)], .28, 1.1); slope(m, 'shingle', [(x1, E2, V1 - .5), (x1, E2, zb), (xm, yr, zb - 9), (xm, yr, V1 - .5)], .28, 1.1)
    slope(m, 'shingle', [(x0, E2, zb), (x1, E2, zb), (xm, yr, zb - 9)], .28, 1.1)
    for k in range(10):
        q = V1 + 1.6 + (V2 - V1 - 2.4) * k / 9; bracket(en, q, 19.05); bracket(es, q, 19.05)
    for k in range(12):
        bracket(eb, US + .8 + (UE - US - 1.6) * k / 11, 19.05)
    # windows
    for i, u in enumerate(A):
        window(f, u, UB, UT, AW, state='open', cap='ears', curtain=.5)
        if i != 2:
            window(f, u, GB, GT, AW, curtain=.5)
    for w, shut in ((n, 'closed'), (s, 'open')):
        for v in (d['S1'], d['S2']):
            window(w, v, UB, UT, 1.35, sh=1.3); window(w, v, GB, GT, 1.35, sh=1.3, state=shut)
    for v in (25.7, 35.1):
        window(en, v, 11.4, 17.3, 1.35, sh=1.25); window(en, v, 2.7, 8.7, 1.35, sh=1.25)
    window(es, 36.0, 11.4, 17.3, 1.35, sh=1.25)
    window(es, 27.0, 2.3, 6.9, 1.3, state='none', cap=None)
    es.box('trim', 36.6, 40.2, 0, 7.3, 0, .16); es.box('door', 36.95, 39.85, 0, 6.95, 0, .2); es.box('trim', 38.33, 38.47, .4, 6.6, 0, .24)
    for u in (16.0, 24.0, 32.5):
        window(eb, u, 11.4, 17.3, 1.35, sh=1.25)
    for u in (16.0, 32.5):
        window(eb, u, 2.7, 8.7, 1.35, sh=1.25)
    eb.box('trim', 22.2, 25.8, -.1, 7.4, 0, .16); eb.box('door', 22.6, 25.4, 0, 7.0, 0, .2); m.box('step', 22, 26, -1.2, -.15, V2, V2 + 2.4)
    # the front door: a recess with sidelights and a transom
    u0, u1 = 16.85, 23.55; f.box('trim', u0 - .45, u1 + .45, 0, 8.5, 0, .22); f.box('trim', u0 - .7, u1 + .7, 8.4, 8.95, 0, .42); f.box('dark', u0, u1, .4, 8.0, 0, .235)
    f.box('door', 18.65, 21.75, .4, 6.95, 0, .3)
    for a, e, y0, y1 in ((18.95, 20.05, 3.7, 6.6), (20.35, 21.45, 3.7, 6.6), (18.95, 20.05, .8, 3.2), (20.35, 21.45, .8, 3.2)):
        f.box('trim', a, e, y0, y1, 0, .34)
    for a, e in ((u0 + .25, 18.3), (22.1, u1 - .25)):
        f.box('sash', a, e, 2.4, 6.9, 0, .3); f.box('trim', a, e, .4, 2.3, 0, .3)
        for k in range(3):
            f.box('glass', a + .14, e - .14, 2.55 + k * 1.45, 3.88 + k * 1.45, 0, .32)
    f.box('sash', u0 + .25, u1 - .25, 7.1, 7.9, 0, .3)
    for k in range(5):
        a = u0 + .4 + k * 1.23; f.box('glass', a, a + 1.05, 7.2, 7.8, 0, .32)
    sphere(m, 'iron', (18.95, 3.45, -.42), .11, seg=6, rings=4)
    m.box('step', u0 - .5, u1 + .5, -5, 0, -4.2, 0); m.box('step', u0 - .5, u1 + .5, -5, -.75, -5.3, -4.2); m.box('step', u0 - .5, u1 + .5, -5, -1.5, -6.4, -5.3)
    bunting(f)
    # the south porch, one storey, beside the ell
    m.box('deck', 0, US, -.35, -.05, V1, V2); bricks(m, .15, US - .1, -5, -.35, V1, V2 - .15, faces=False)
    m.box('trim', -.45, US, 7.35, 8.25, V1, V2 + .4); slope(m, 'shingle', [(-.6, 8.3, V1), (-.6, 8.3, V2 + .6), (US, 8.95, V2 + .6), (US, 8.95, V1)], .12)
    for v in (V1 + .35, V1 + (V2 - V1) / 3, V1 + 2 * (V2 - V1) / 3, V2 - .4):
        m.box('trim', .1, .75, -.05, 7.35, v - .32, v + .32); m.box('trim', 0, .85, 6.9, 7.35, v - .42, v + .42)
    for k in range(-14, 19):                                                 # lattice closing its east end
        for sg in (-1, 1):
            p = [(.8 + k * .48, -.05), (.8 + k * .48 + sg * 7.4, 7.35)]; p = clip(p, .8, US); (a, ya), (e, yb) = p or ((0, 0), (0, 0))
            if p:
                m.poly('trim', [(a - .06, ya, V2 - .3 - sg * .03), (a + .06, ya, V2 - .3 - sg * .03), (e + .06, yb, V2 - .3 - sg * .03), (e - .06, yb, V2 - .3 - sg * .03)], two_sided=True)
    chimney(m, d['KN'] - .1, c, d['KW'], d['KD'], RT - 1.2, d['KT']); chimney(m, d['KS'] + .1, c, d['KW'], d['KD'], RT - 1.2, d['KT']); chimney(m, d['KEU'], d['KEV'], .8, 1.0, E2 - .3, d['KET'])
    # rain pipe at the north front corner
    m.cyl('trim', (W - .15, 19.2, -.35), (W - .15, -2, -.35), .13, seg=8, cap=None); m.cyl('trim', (W - .15, 19.2, -.35), (W - 1.3, 20.2, -1.2), .13, seg=8, cap=None)


def clip(p, lo, hi):
    (a, ya), (b, yb) = p
    if max(a, b) <= lo or min(a, b) >= hi:
        return None
    t = sorted((max(0, min(1, (lo - a) / (b - a))), max(0, min(1, (hi - a) / (b - a))))); g = lambda q: (a + (b - a) * q, ya + (yb - ya) * q)   # noqa: E731
    return [g(t[0]), g(t[1])] if t[1] - t[0] > .01 else None


def bunting(f):
    """The flag bunting over the door, in both photos: two swags from a middle knot."""
    for s0, s1, star in ((20.4, 26.3, True), (20.4, 14.7, False)):
        n = 16
        for i in range(n):
            q0, q1 = i / n, (i + 1) / n; st = 9
            Y = lambda q, t: 11.2 - .55 * q - (1.0 + 2.6 * t) * 4 * q * (1 - q) * .55 - t * (.35 + 1.15 * math.sin(math.pi * min(1, q * 1.0)))   # noqa: E731
            S = lambda q, t: s0 + (s1 - s0) * q; O = lambda q, t: .3 + .35 * t * math.sin(math.pi * q) + .06 * math.sin(q * 25 + t * 9)   # noqa: E731
            for j in range(st):
                t0, t1 = j / st, (j + 1) / st; mat = 'flagb' if star and t1 < .5 else ('flag' if j % 2 else 'flagw')
                f.m.poly(mat, [f.P(S(q0, t0), Y(q0, t0), O(q0, t0)), f.P(S(q1, t0), Y(q1, t0), O(q1, t0)), f.P(S(q1, t1), Y(q1, t1), O(q1, t1)), f.P(S(q0, t1), Y(q0, t1), O(q0, t1))], two_sided=True)


def fence(m):
    """The white fence on its low brick wall, the gate and its steps, the sign, the call box and the flagstaff."""
    T, B = 0.06, d['FB']                                                     # post tops, top of the brick

    def post(x, z, top, r=.42):
        m.box('fence', x - r, x + r, B - .1, top - .35, z - r, z + r); m.box('fence', x - r - .1, x + r + .1, B - .1, B + .45, z - r - .1, z + r + .1)
        for o, a, b in ((.1, .35, .22), (.2, .22, .1), (.28, .1, 0)):
            m.box('fence', x - r - o, x + r + o, top - a, top - b, z - r - o, z + r + o)

    def run(p, q):
        (x0, z0), (x1, z1) = p, q; L = math.hypot(x1 - x0, z1 - z0); ax = abs(x1 - x0) > abs(z1 - z0)

        def bar(s0, s1, y0, y1, t):
            a, b = (p[0] if ax else p[1]) + (1 if (x1 + z1 > x0 + z0) else -1) * np.array([s0, s1])
            m.box('fence', a, b, y0, y1, z0 - t, z0 + t) if ax else m.box('fence', x0 - t, x0 + t, y0, y1, a, b)
        for y in (B + .22, B + .98, B + 1.9):
            bar(.3, L - .3, y - .09, y + .09, .13)
        k = int((L - 1) / .42)
        for i in range(k + 1):
            s = .5 + (L - 1) * i / k; bar(s - .075, s + .075, B + .12, (T - .42) if i % 2 == 0 else B + 1.25, .06)
    bricks(m, G1, FN + .3, -6.5, B - .22, FV - .35, FV + .35); bricks(m, FS, G0, -6.5, B - .22, FV - .35, FV + .35); bricks(m, FN - .35, FN + .35, -6.5, B - .22, FV + .35, 2.6)
    m.box('fence', FS, G0, B - .22, B, FV - .5, FV + .5); m.box('fence', G1, FN + .5, B - .22, B, FV - .5, FV + .5); m.box('fence', FN - .5, FN + .5, B - .22, B, FV, 2.75)
    m.box('fence', G0, G1, B - .4, B - .02, FV - .6, FV + .8)
    N = [G1, d['FQ'], FN]; S = [G0, 4.9, -8.1, -21.8, -34.0, -45.8, FS]
    for a in N[1:] + S[1:]:
        post(a, FV, T)
    post(G1, FV, d['FH'] + .25, .5); post(G0, FV, d['FH'] + .25, .5)
    for a, b in zip(N, N[1:]):
        run((a, FV), (b, FV))
    for a, b in zip(S, S[1:]):
        run((b, FV), (a, FV))
    for a, b in ((FV, -4.4), (-4.4, 2.3)):
        post(FN, b, T); run((FN, a), (FN, b))
    for k in range(7):                                                       # the steps down to the road
        m.box('step', G0 - .25, G1 + .25, -8.5, B - .15 - .59 * k, FV - .35 - 1.05 * (k + 1), FV - .35 - 1.05 * k)
    m.box('sign', G0 + .25, G1 - .25, -6.35, -5.55, -18.35, -18.2); text(Wall(m, 'z', -18.35, -1), 'LINCOLN HOMESTEAD', 20.4, -5.95, .42, 0, 'white', wide=3.7, face='sans-serif', depth=.02)
    # the call box on its post
    m.box('trim', 49.3, 49.9, -11.5, -5.9, -18.5, -17.9); m.box('iron', 49.05, 50.15, -6.0, -4.75, -18.75, -17.65)
    m.poly('iron', [(48.95, -4.75, -18.85), (50.25, -4.75, -18.85), (49.6, -4.3, -18.2)], two_sided=True); m.poly('iron', [(50.25, -4.75, -18.85), (50.25, -4.75, -17.55), (49.6, -4.3, -18.2)], two_sided=True)
    m.poly('iron', [(50.25, -4.75, -17.55), (48.95, -4.75, -17.55), (49.6, -4.3, -18.2)], two_sided=True); m.poly('iron', [(48.95, -4.75, -17.55), (48.95, -4.75, -18.85), (49.6, -4.3, -18.2)], two_sided=True)
    # flagstaff on its white base: square, flared at the foot, a garlanded slab on top, a leafy collar (JWpic-000113, Sights and Scenes p. 51)
    x, z = -7.9, -7.6
    A_ = np.linspace(0, 2 * math.pi, 21)

    def rings(prof, pts):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            for (a, b), (c, e) in zip(pts, pts[1:] + pts[:1]):
                m.poly('pole', [(x + r0 * a, h0, z + r0 * b), (x + r1 * a, h1, z + r1 * b), (x + r1 * c, h1, z + r1 * e), (x + r0 * c, h0, z + r0 * e)], two_sided=True)
    sq = [(1, -1), (1, 1), (-1, 1), (-1, -1)]
    rings([(2.9, -4), (2.75, -2.2), (2.35, -1.0), (1.92, -.1), (1.55, .6), (1.28, 1.15), (1.13, 1.7), (1.14, 2.1), (1.3, 2.45), (1.42, 2.62), (1.42, 2.86), (.0, 2.9)], sq)
    rings([(1.0, 2.88), (.95, 3.05), (.7, 3.25), (.6, 3.5), (.68, 3.6), (.72, 3.72), (.62, 3.76), (.74, 3.95), (.72, 4.2), (.6, 4.45), (.64, 4.6), (.62, 4.72), (.3, 4.74)], [(math.cos(a), math.sin(a)) for a in A_[:-1]])
    F4 = [Wall(m, 'x', x + 1.3, 1), Wall(m, 'x', x - 1.3, -1), Wall(m, 'z', z - 1.3, -1), Wall(m, 'z', z + 1.3, 1)]
    for w, c in zip(F4, (z, z, x, x)):
        w.solid('pole', [(c - .2, 1.15), (c + .2, 1.15), (c + .2, 2.3), (c - .2, 2.3)], -.3, .0)
        for s0 in (-1.35, 0):                                                # two garlands to a face
            q = [(c + s0 + 1.35 * k / 8, 2.62 - .34 * math.sin(math.pi * k / 8)) for k in range(9)]
            for (a, b), (e, f_) in zip(q, q[1:]):
                m.cyl('pole', w.P(a, b, .06), w.P(e, f_, .06), .09, seg=6, cap=None)
    for a in A_[:-1:2]:                                                      # leaves round the collar
        m.poly('step', [(x + .73 * math.cos(a - .13), 3.8, z + .73 * math.sin(a - .13)), (x + .73 * math.cos(a + .13), 3.8, z + .73 * math.sin(a + .13)), (x + .8 * math.cos(a), 4.4, z + .8 * math.sin(a))], two_sided=True)
    n_ = Wall(m, 'x', x, 1)                                                  # painted on the flared north face, toward the photographer
    for words, yy, wide, h, r in (('ILLINOIS', .82, 1.75, .3, 1.47), ('BUILDINGS.', .4, 2.35, .3, 1.68)):
        for tri in letters(words, wide, h):
            m.poly('iron', [n_.P(z - a, yy + b, r + .06 - .55 * b) for a, b in tri], two_sided=True)
    m.cyl('pole', (x, 4.6, z), (x, 30, z), .36, seg=10, cap=None); m.cyl('pole', (x, 30, z), (x, 53.2, z), .24, seg=10, cap=None); sphere(m, 'pole', (x, 53.6, z), .38, seg=8, rings=6)
    n = 14; F = lambda q, t: (x - .3 - 14 * q, 51.5 - 2.6 * q - t * (6.6 - 3.0 * q) - .6 * math.sin(q * 5), z + .45 * math.sin(q * 8) * q)   # noqa: E731
    for i in range(n):
        for t0, t1, mat in ((0, .16, 'flagb'), (.16, .84, 'flagw'), (.84, 1, 'flagb')):
            a, b = i / n, (i + 1) / n; m.poly(mat, [F(a, t0), F(b, t0), F(b, t1), F(a, t1)], two_sided=True)
    flag_text(m, F, 'ILLINOIS')
    tree(m, 31.7, -2.8, -6.6, 15.5, 2.9, 3); tree(m, 8.0, -2.8, -6.6, 14.5, 3.0, 5)


def letters(words, wide, h):
    """Triangles of block capitals centred on 0, 0."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    import shapely
    g = Polygon()
    for r in sorted((Polygon(p).buffer(0) for p in TextPath((0, 0), words, size=100, prop=FontProperties(family='sans-serif', weight='bold')).to_polygons() if len(p) > 3), key=lambda r: -r.area):
        g = g.symmetric_difference(r)
    x0, y0, x1, y1 = g.bounds
    return [[(((x - x0) / (x1 - x0) - .5) * wide, ((y - y0) / (y1 - y0) - .5) * h) for x, y in list(t.exterior.coords)[:3]] for t in shapely.constrained_delaunay_triangles(g).geoms]


def flag_text(m, F, words):
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    import shapely
    g = Polygon()
    for r in sorted((Polygon(p).buffer(0) for p in TextPath((0, 0), words, size=100, prop=FontProperties(family='sans-serif', weight='bold')).to_polygons() if len(p) > 3), key=lambda r: -r.area):
        g = g.symmetric_difference(r)
    x0, y0, x1, y1 = g.bounds
    for side in (-1, 1):
        for t in shapely.constrained_delaunay_triangles(g.segmentize(12)).geoms:
            c = [((x - x0) / (x1 - x0), (y - y0) / (y1 - y0)) for x, y in list(t.exterior.coords)[:3]]
            p = [np.add(F(.08 + .8 * (a if side < 0 else 1 - a), .72 - .44 * b), (0, 0, side * .05)) for a, b in c]; m.poly('flagb', p, two_sided=True)


# ---------------------------------------------------------------- the Maine State Building, in its own frame
def maine_building(m):
    w0, dp, o, et, rt, bw = d['MW'], d['MD'], d['MO'], d['ME'], d['MR'], d['BW']; so = et - .55; pitch = .45; L = ('white', 'lapw')
    f, b = Wall(m, 'z', 0, -1), Wall(m, 'z', dp, 1); n, s = Wall(m, 'x', w0, 1), Wall(m, 'x', 0, -1); B = [d[f'B{i}'] for i in range(1, 6)]
    rows = {3: (d['L3'], d['T3'], None), 2: (d['L2'], d['T2'], 'cornice'), 1: (d['L1'], d['T1'], 'cornice')}
    m.box('skirt', .1, w0 - .1, -8, 0, .1, dp - .1)
    for k in range(int(w0 / .8)):                                            # the skirt's upright boards
        for z in (.09, dp - .09):
            m.box('dark', .5 + k * .8, .53 + k * .8, -8, -.05, z - .01, z + .01)
    for k in range(int(dp / .8)):
        for x in (.09, w0 - .09):
            m.box('dark', x - .01, x + .01, -8, -.05, .5 + k * .8, .53 + k * .8)
    for w, a in ((f, w0), (b, w0), (n, dp), (s, dp)):
        siding(w, 0, a, 0, so, pitch, L); w.box('white', 0, .45, 0, so, 0, .11); w.box('white', a - .45, a, 0, so, 0, .11); w.box('white', 0, a, so - .3, so, 0, .1)
    for r, (y0, y1, cap) in rows.items():
        for i, u in enumerate(B):
            shut = 'closed' if r == 3 and i != 2 else 'open'
            if not (r == 1 and i == 2):
                window(f, u, y0, y1, bw, state=shut, cap=cap, trim='white', curtain=.38 if r < 3 else 0)
                window(b, w0 - u, y0, y1, bw, state=shut, cap=cap, trim='white', curtain=.38 if r < 3 else 0)
        for w in (n, s):
            for v in (d['D1'] + .15, d['D2'] + .1, d['D3'])[:2 if r == 1 else 3]:
                window(w, v, y0, y1, 1.4, sh=1.3, cap=cap, trim='white', curtain=.38 if r < 3 else 0)
    # roof: hipped, the ridge's ends as measured
    x0, x1, z1 = -o, w0 + o, dp + o; a, e, zc = d['MRS'], d['MRN'], dp / 2
    m.box('white', x0, x1, so, so + .08, x0, z1)
    for p, q, r, t in ((x0, x1, -o, -o + .12), (x0, x1, z1 - .12, z1), (x0, x0 + .12, -o, z1), (x1 - .12, x1, -o, z1)):
        m.box('white', p, q, so, et - .08, r, t)
    y = et
    slope(m, 'shingle2', [(x0, y, -o), (x1, y, -o), (e, rt, zc), (a, rt, zc)], .1, .9); slope(m, 'shingle2', [(x0, y, z1), (x1, y, z1), (e, rt, zc), (a, rt, zc)], .1, .9)
    slope(m, 'shingle2', [(x1, y, -o), (x1, y, z1), (e, rt, zc)], .1, .9); slope(m, 'shingle2', [(x0, y, -o), (x0, y, z1), (a, rt, zc)], .1, .9)
    for u in (d['QN'], 1.0):
        for v in (d['QF'], d['QB']):
            chimney(m, u, v, d['QW'], d['QD'], et - .3, d['QT'], .22)
    # the door, its hood on scrolled consoles, the sign, the steps
    c = 21.45; f.box('white', c - 1.95, c + 1.95, 0, 7.6, 0, .16); f.box('dark', c - 1.45, c + 1.45, 0, 7.1, 0, .18); f.box('door', c - 1.4, c + .1, .1, 7.0, 0, .2)
    f.box('white', c - 2.45, c + 2.45, 9.45, 9.62, 0, 1.55); f.box('white', c - 2.65, c + 2.65, 9.62, 9.85, 0, 1.75); f.box('white', c - 2.8, c + 2.8, 9.85, 10.02, 0, 1.92)
    for sg in (-1, 1):
        u = c + sg * 1.95; pr = [(0, 9.45), (1.35, 9.45), (1.3, 9.1), (.95, 8.75), (.62, 8.35), (.5, 7.9), (.62, 7.5), (.5, 7.15), (.3, 6.95), (0, 6.9)]
        for p, q in zip(pr, pr[1:]):
            m.poly('white', [f.P(u - .24, p[1], p[0]), f.P(u + .24, p[1], p[0]), f.P(u + .24, q[1], q[0]), f.P(u - .24, q[1], q[0])], two_sided=True)
        for z in (-.24, .24):
            m.poly('white', [f.P(u + z, y_, o_) for o_, y_ in pr], two_sided=True)
    f.box('dark', 17.55, 25.15, 10.2, 13.6, .05, .16); f.box('sign', 17.7, 25.0, 10.35, 13.45, .05, .2)
    for t, y_, h, wd, fc in (('MAINE', 13.0, .62, 5.6, 'serif'), ('STATE BUILDING.', 12.3, .52, 6.7, 'sans-serif'), ('BIRTHPLACE OF LONGFELLOW', 11.72, .36, 6.7, 'sans-serif'),
                             ("AMERICA'S GREATEST POET.", 11.25, .3, 6.0, 'sans-serif'), ('BORN PORTLAND MAINE FEB.27.1807.', 10.73, .36, 6.9, 'sans-serif')):
        text(f, t, 21.35, y_, h, .2, 'white', wide=wd, face=fc, depth=.02)
    for k in range(5):
        m.box('step', c - 2.3, c + 2.3, -5.5, -.1 - .55 * k, -1.0 * (k + 1), -1.0 * k)
    q = w0 - B[2]; b.box('white', q - 1.95, q + 1.95, 0, 7.6, 0, .16); b.box('door', q - 1.45, q + 1.45, .05, 7.1, 0, .2)      # a back door (assumed)
    for k in range(4):
        m.box('step', q - 2, q + 2, -6, -.1 - .6 * k, dp + k, dp + k + 1.0)
    # the picket fence along the north half of the front
    for x in np.arange(24.4, w0 + .1, .5):
        m.box('white', x - .13, x + .13, -5.0, .0, -2.06, -1.98)
    for y_ in (-3.4, -.6):
        m.box('white', 24.2, w0 + .2, y_ - .12, y_ + .12, -1.98, -1.86)
    for x in (24.2, 33.4, w0 + .1):
        m.box('white', x - .2, x + .2, -5.4, .15, -2.0, -1.65)
    rng = np.random.default_rng(8)                                           # the shrub at the south corner
    for i in range(240):
        p = np.array([-.8, 1.5, -1.6]) + rng.normal(size=3) * [1.3, .75, .7]; a_, b_ = rng.normal(size=3), rng.normal(size=3); a_ /= np.linalg.norm(a_); b_ -= a_ * (a_ @ b_); b_ /= np.linalg.norm(b_); q = rng.uniform(.2, .36)
        m.poly('leaf' if i % 3 else 'leaf2', [p - a_ * q, p - b_ * q * .6, p + a_ * q, p + b_ * q * .6], two_sided=True)


def row_path():
    """The gravel path along the front of the row, from the lake road past the homestead, the Rest Pavilion, the tent and the Y.W.C.A. to the avenue (author).
    Beside the homestead both edges are measured: JWpic-000113, UW PH Coll 105.20 and the Illinois Day view agree within about 5 ft. From the pavilion
    south it is open gravel to the buildings (UW 2820); its west edge there is assumed."""
    from shapely.geometry import Polygon
    N = lambda *p: [plan.to_world(u, v) for u, v in p]                                                   # noqa: E731
    p = N((58, -18), (52, -20), (42, -22), (31, -20.5), (20, -19), (-22, -18), (-33, -18.5)) + [(7636936, 690566), (7636950, 690566), (7636954, 690547), (7636966, 690464.5),
        (7636965.5, 690452), (7636977, 690370), (7636935, 690367), (7636944, 690388), (7636941, 690420), (7636938, 690460), (7636933, 690500), (7636924, 690545)] + \
        N((-30, -31), (2, -28.5), (27, -34), (41, -39.5), (50, -45.5), (58, -52))
    return [[round(c, 1) for c in q] for q in Polygon(p).buffer(3).buffer(-6).buffer(3).exterior.coords]


def build():
    m = Mesh(MATS); homestead(m); fence(m); k = Mesh(MATS); maine_building(k); a = math.radians(d['MA']); c, s = math.cos(a), math.sin(a)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); T = np.array([d['MX'], d['MY'], d['MZ']])      # row vectors: (u, y, v) R + T
    for mat, (P, N, I) in k.parts.items():
        base = 0
        for p, n, i in zip(P, N, I):
            m.add(mat, p @ R + T, n @ R, np.asarray(i) - base); base += len(p)
    m.parts = {q: v for q, v in m.parts.items() if v[0]}
    return m


# ---------------------------------------------------------------- the ground
def ground():
    """spot_surfaces_2913 (city datum), read off the photos: the yard behind the fence, the bank and road in front (JWpic-000113, PH Coll 105.12), the slope
    down to Maine and the rise to the gate (JWpic-000111). The raw 1902 survey agrees at the house and on the drive; it has no data under Maine."""
    P = lambda pts: [[round(c, 2) for c in plan.to_world(*p[:2])] + [round(FLOOR + h, 2) for h in p[2:]] for p in pts]   # noqa: E731
    M = lambda u, v, h: (lambda q: (q[0], q[2], q[1]))(plan.maine((u, h, v), d))   # noqa: E731
    yard = [(46.8, -9.4, -2.9), (24, -9.4, -2.9), (17, -9.4, -2.9), (-20, -9.4, -2.9), (-50, -9.4, -2.9), (41, -1, -1.9), (30, -1, -1.8), (12, -1, -1.6), (0, -1, -1.4), (-15, 2, -1.2), (-50, 2, -1.2), (43, 8, -2.0), (43, 20, -1.9), (41, 30, -1.4), (41, 46, -1.0), (47.5, 1, -2.9),
            (0, 12, -1.1), (0, 30, -.9), (0, 48, -.9), (20, 48, -.9), (-25, 30, -.8), (-25, 48, -.8)]
    bank = [(49.2, -11.6, -4.6), (36, -11.6, -4.5), (24.5, -11.6, -4.4), (16, -11.6, -4.2), (5, -11.6, -3.9), (-10, -11.6, -3.3), (-32, -11.6, -3.2), (-55, -11.6, -3.9), (-75, -13, -3.8), (-98, -13, -3.8), (-75, -2, -1.8), (-98, -2, -2.0), (-70, 6, -1.0), (-98, 6, -1.2), (49.8, 2, -3.7), (50, 14, -3.6), (50, 32, -3.2), (48, 50, -2.6), (44, 66, -1.8),
            (49.6, -18.2, -9.3), (36, -18, -8.1), (25, -18.2, -7.1), (20.4, -19, -6.75), (16, -18.6, -6.5), (3, -18, -5.8), (-12, -18, -5.2), (-35, -18, -4.7), (58, -10, -8.8), (60, 5, -8.3), (60, 25, -7.6), (58, 45, -6.6), (56, 62, -5.4), (54, 76, -4.0)]
    road = [(50, -32, -10.8), (35, -32, -9.4), (18, -32, -7.8), (0, -30, -6.4), (-20, -30, -5.4), (-50, -30, -4.6), (-75, -31, -4.4), (-98, -31, -4.4), (72, -30, -11.2), (75, 0, -9.8), (78, 30, -8.6), (80, 55, -7.3), (80, 75, -5.9), (95, 75, -5.9), (95, 45, -8.0), (95, 10, -9.4), (100, 100, -4.4), (98, 124, -3.0), (88, 131, -2.6), (66, 134, -2.3)]
    house = [M(43.5, -.8, -4.3), M(33, -.8, -4.1), M(33, -4, -4.3), M(24, -6, -3.4), M(19, -1, -2.4), M(12, -1, -.5), M(12, -6, -.8), M(4, -1, .1), M(-1, -1, .25), M(-4, 10, .3), M(-4, 30, .1), M(44, 14, -3.6), M(44, 30.6, -2.7), M(30, 31.5, -2.2), M(12, 31.5, -1.2), M(48, -3, -4.7)]
    return [{'ring': P([(-100, -34), (100, -34), (102, 134), (-28, 142), (-28, 50), (-56, 50), (-56, 8), (-100, 8)]), 'spots': P(yard + bank + road + house), 'pins': [], 'feather_ft': 24}]


def add_ground(m):
    """The 1902 survey round the two buildings with this model's own grading, for the review page."""
    import cv2
    import terrain_cuts as T
    from scipy.interpolate import griddata
    q = ROOT.parent / 'qgis' / 'terrain'; t = [float(v) for v in (q / 'combined_dem.tfw').read_text().split()]
    dem = cv2.imread(str(q / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32); cell, ex0, ny0 = t[0], t[4] - t[0] / 2, t[5] - t[3] / 2
    r0, r1 = int((ny0 - plan.O[1] - 400) / cell), int((ny0 - plan.O[1] + 400) / cell); c0, c1 = int((plan.O[0] - 400 - ex0) / cell), int((plan.O[0] + 400 - ex0) / cell)
    dem = dem[r0:r1, c0:c1].copy(); ex0 += c0 * cell; ny0 -= r0 * cell; bad = dem < -9000
    if bad.any():                                                            # past the survey: carry its edge outward
        i, j = np.nonzero(~bad); k, l = np.nonzero(bad); dem[bad] = griddata((i, j), dem[~bad], (k, l), method='nearest')
    T.apply_cuts(dem, ex0, ny0, cell, cuts=T.load_cuts(), spacing=cell * 4)
    U, V = np.meshgrid(np.arange(-190, 171, 3.0), np.arange(-120, 201, 3.0)); P = np.array([plan.to_world(u, v) for u, v in zip(U.ravel(), V.ravel())])
    r, c = ((ny0 - P[:, 1]) / cell).astype(int), ((P[:, 0] - ex0) / cell).astype(int); z = (dem[r, c] - FLOOR).reshape(U.shape)
    e = np.gradient(z, 3.0); N = np.dstack([-e[1], np.ones_like(z), -e[0]]); n, k = U.shape; I = []
    for i in range(n - 1):
        for j in range(k - 1):
            a = i * k + j; I += [a, a + k, a + 1, a + 1, a + k, a + k + 1]
    m.mats['grass'] = ([0.36, 0.44, 0.23, 1], 1.0); m.parts['grass'] = ([], [], []); m.add('grass', np.c_[U.ravel(), z.ravel(), V.ravel()], N.reshape(-1, 3), I)
    return U, V, z


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out' / 'homestead.glb', 0.0, 'homestead', 'homestead-model/build_homestead.py'))
    ring = [plan.to_world(q[0], q[2]) for q in (plan.maine(p, d) for p in ((0, 0, 0), (d['MW'], 0, 0), (d['MW'], 0, d['MD']), (0, 0, d['MD'])))]
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
               'origin_note': "GLB origin = plan (u 0, v 0): the homestead's south-west corner, at its floor line (top of the brick foundation)", 'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2),
               'glb_axes': 'GLB +X = plan u (along the front, north), +Y up, +Z = plan v (toward the back, east). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'spot_surfaces_2913': ground(), 'roads_2913': [[row_path()]], 'grade_order': 1, 'grade_ft': FLOOR, 'grade_note': "the homestead's floor line (city datum), solved from the Idaho Building's ridge in UW PH Coll 105.20",
               'maine_footprint_2913': [[round(v, 1) for v in p] for p in ring], 'maine_note': 'not on the Sanborn: placed from photos, about 4 ft either way',
               'heights_ft_above_grade': {'homestead_eave': round(ET, 2), 'homestead_ridge': round(RT, 2), 'maine_eave': round(d['ME'], 2), 'maine_ridge': round(d['MR'], 2), 'maine_chimneys': round(d['QT'], 2), 'flagstaff': 53.7},
               'plan_source': 'Sanborn June 1905 sheet 1 (feature 93); Maine from photos'}, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        add_ground(m); write_glb(m, ROOT / 'out' / 'homestead_review.glb', 0.0, 'homestead', 'homestead-model/build_homestead.py')


if __name__ == '__main__':
    main()

"""Reusable details for the building models: wall planes, siding, brick, chimneys, roof planes, raised lettering, trees, review ground.
Copied from homestead-model/scripts/build_homestead.py, 2026-12-22 (that script keeps its own)."""
import json
import math

import numpy as np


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


def review_ground(m, plan, floor, placement, ur, vr, step=2.5, reach=420, holes=None):
    """The 1902 survey with every model's grading and this one's own (even while it is on hold), as a grass sheet for the review page."""
    import cv2
    import terrain_cuts as T
    from pathlib import Path
    from scipy.interpolate import griddata
    q = Path(__file__).resolve().parents[1] / 'qgis' / 'terrain'; t = [float(v) for v in (q / 'combined_dem.tfw').read_text().split()]
    dem = cv2.imread(str(q / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32); cell, ex0, ny0 = t[0], t[4] - t[0] / 2, t[5] - t[3] / 2
    r0, r1 = int((ny0 - plan.O[1] - reach) / cell), int((ny0 - plan.O[1] + reach) / cell); c0, c1 = int((plan.O[0] - reach - ex0) / cell), int((plan.O[0] + reach - ex0) / cell)
    dem = dem[r0:r1, c0:c1].copy(); ex0 += c0 * cell; ny0 -= r0 * cell; bad = dem < -9000
    if bad.any():                                                            # past the survey: carry its edge outward
        i, j = np.nonzero(~bad); k, l = np.nonzero(bad); dem[bad] = griddata((i, j), dem[~bad], (k, l), method='nearest')
    P0 = json.load(open(placement)); held = P0.pop('grade_hold', None)
    if held:
        json.dump(P0, open(placement, 'w'), indent=1)
    try:
        T.apply_cuts(dem, ex0, ny0, cell, cuts=T.load_cuts(), spacing=cell * 4)
    finally:
        if held:
            json.dump({**P0, 'grade_hold': True}, open(placement, 'w'), indent=1)
    U, V = np.meshgrid(np.arange(*ur, step), np.arange(*vr, step)); P = np.array([plan.to_world(u, v) for u, v in zip(U.ravel(), V.ravel())])
    r, c = ((ny0 - P[:, 1]) / cell).astype(int), ((P[:, 0] - ex0) / cell).astype(int); z = (dem[r, c] - floor).reshape(U.shape)
    e = np.gradient(z, step); N = np.dstack([-e[1], np.ones_like(z), -e[0]]); n, k = U.shape; I = []
    for i in range(n - 1):
        for j in range(k - 1):
            a = i * k + j; I += [a, a + k, a + 1, a + 1, a + k, a + k + 1]
    m.mats['grass'] = ([0.36, 0.44, 0.23, 1], 1.0); m.parts['grass'] = ([], [], []); m.add('grass', np.c_[U.ravel(), z.ravel(), V.ravel()], N.reshape(-1, 3), I)
    return U, V, z

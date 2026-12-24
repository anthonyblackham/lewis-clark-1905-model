"""Parametric model of the Idaho Building (expo feature 92, ground plan no. 19), fair-time.

Plan: the June 1905 Sanborn (scripts/plan.py). Heights and details: three camera-matched photos (scripts/camera_match.py ->
data/fitted_dims.json, heights above the porch floor):
  MCL JWpic-000118            the front and the south end (UO PH037 b228-00048 and UW AWC2808 are the same moment)
  Official Photographic 0022  the same side with the lawn fenced (Sights & Scenes p. 52 is close to it)
  LoC stereo 2022654038       from the New York Building's garden: the ridge letters, the middle eyebrow, the north side of the roof

Assumed (no photo): the north end (the south's mirror), the back wall and its windows, the one-storey room behind, colours.
Left out: the striped awnings and their poles, the electric lamps and the lawn's wire fence (later in the season), the people.
The doorway's two carved corner squares are drawn as plain squares.

Frame (feet): x = plan u (along the front, north), y up from the lawn at the front steps, z = plan v (to the back).
Writes ../out/idaho.glb, ../out/idaho_review.glb (with the surveyed ground, for the review page) and ../out/placement.json.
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
FLOOR = 60.6                       # porch floor, city datum: the 1902 survey's ground at the front steps, the south-west corner and the
FL = 3.9                           # back each give it within half a foot (the lawn is 3.7-4 ft below the floor in JWpic-000118)
GRADE = FLOOR - FL
LOW = -5.0                         # walls run down to here, under the falling ground at the north
W, D, CB0, CB1, RD, HV, PLAT = plan.W, plan.D, plan.CB0, plan.CB1, plan.RD, plan.HV, plan.PLAT
CM = (CB0 + CB1) / 2
Y = lambda h: FL + h               # noqa: E731
VB, HB, VE, GO = d['VB'], d['HB'], d['VE'], d['GO']
RY, RV, KY, KV, PE, PO, BE, BO = (d[k] for k in ('RY', 'RV', 'KY', 'KV', 'PE', 'PO', 'BE', 'BO'))
CE, CO, PY, PV = d['CE'], d['CO'], d['PY'], d['PV']
PS, PN = CM - d['PH'], CM + d['PH']
SP, SM, SB, SC = (KY - PE) / (KV + PO), (RY - KY) / (RV - KV), (RY - BE) / (D + BO - RV), (PY - CE) / (PV + CO)
HM, F0, F1 = 22.6, 45.1, 58.3      # the front slope between the two peaks: its top, and the inner hips' feet

MATS = {
    'siding': ([0.225, 0.155, 0.11, 1], 0.95), 'board': ([0.35, 0.26, 0.175, 1], 0.95), 'batten': ([0.29, 0.21, 0.14, 1], 0.95),
    'trim': ([0.93, 0.92, 0.87, 1], 0.8), 'sash': ([0.17, 0.115, 0.08, 1], 0.8), 'glass': ([0.13, 0.15, 0.17, 1], 0.25),
    'lead': ([0.55, 0.53, 0.47, 1], 0.6), 'curtain': ([0.78, 0.75, 0.66, 1], 0.95), 'dark': ([0.08, 0.07, 0.06, 1], 0.9),
    'shingle': ([0.42, 0.37, 0.31, 1], 0.95), 'course': ([0.33, 0.285, 0.235, 1], 0.95), 'soffit': ([0.52, 0.42, 0.30, 1], 0.95),
    'plaster': ([0.90, 0.88, 0.81, 1], 0.9), 'brick': ([0.50, 0.29, 0.22, 1], 0.95), 'step': ([0.66, 0.60, 0.50, 1], 0.9),
    'leaf': ([0.24, 0.37, 0.17, 1], 1.0), 'leaf2': ([0.33, 0.45, 0.22, 1], 1.0), 'bloom': ([0.86, 0.42, 0.42, 1], 0.9),
    'pole': ([0.94, 0.94, 0.91, 1], 0.6), 'bulb': ([0.99, 0.97, 0.88, 1], 0.3),
    'flag': ([0.70, 0.16, 0.18, 1], 0.9), 'flagw': ([0.93, 0.92, 0.88, 1], 0.9), 'flagb': ([0.18, 0.22, 0.45, 1], 0.9),
}


def roof_y(v):
    """Top of the main roof over the front half and the back, above the floor."""
    return PE + SP * (v + PO) if v < KV else RY - SM * (RV - v) if v < RV else RY - SB * (v - RV)


def roof_v(y):
    """Where the front slope reaches a height."""
    return KV + (y - KY) / SM if y > KY else -PO + (y - PE) / SP


class Wall:
    """A wall plane: axis 'z' faces -z (sign -1) or +z at z = c; axis 'x' faces -x or +x at x = c. s runs along it."""
    def __init__(self, m, axis, c, sign):
        self.m, self.axis, self.c, self.sign = m, axis, c, sign
        self.n = np.array([0, 0, sign]) if axis == 'z' else np.array([sign, 0, 0])

    def P(self, s, y, o):
        return (s, y, self.c + self.sign * o) if self.axis == 'z' else (self.c + self.sign * o, y, s)

    def face(self, mat, pts, o=0.0):
        """A flat polygon of (s, y) points facing out, o off the wall."""
        p = [self.P(s, y, o) for s, y in pts]
        n = sum(np.cross(np.subtract(p[i], p[0]), np.subtract(p[i + 1], p[0])) for i in range(1, len(p) - 1))
        self.m.poly(mat, p if n @ self.n > 0 else p[::-1])

    def box(self, mat, s0, s1, y0, y1, o0, o1):
        a, b = sorted((self.c + self.sign * o0, self.c + self.sign * o1))
        self.m.box(mat, s0, s1, y0, y1, a, b) if self.axis == 'z' else self.m.box(mat, a, b, y0, y1, s0, s1)

    def bar(self, mat, p, q, w, o):
        p, q = np.array(p, float), np.array(q, float); t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]) * w / 2
        self.face(mat, [p - n, q - n, q + n, p + n], o)


def siding(w, s0, s1, y0, y1, pitch=.86):
    """Lapped boards, each leaning out to a shadow line at its foot (118)."""
    n = max(1, round((y1 - y0) / pitch)); h = (y1 - y0) / n
    for i in range(n):
        a, b = y0 + i * h, y0 + (i + 1) * h
        p = [w.P(s0, a, .1), w.P(s1, a, .1), w.P(s1, b, .01), w.P(s0, b, .01)]
        up = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])) @ w.n > 0
        w.m.poly('siding', p if up else p[::-1])
        q = [w.P(s0, a, 0), w.P(s1, a, 0), w.P(s1, a, .1), w.P(s0, a, .1)]
        w.m.poly('dark', q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] < 0 else q[::-1])


def boards(w, s0, s1, foot, top, o=.0, drops=True, pitch=.84):
    """Boards and battens under a roof line top(s); each board ends in a drilled round drop (118)."""
    cuts = sorted({s0, s1, *[c for c in (KV, RV) if s0 < c < s1 and w.axis == 'x']})
    w.face('board', [(s0, foot), (s1, foot)] + [(c, top(c)) for c in cuts[::-1]], o + .02)
    n = max(1, round((s1 - s0) / pitch)); h = (s1 - s0) / n
    for i in range(n + 1):
        s = s0 + i * h; t = min(top(max(s0, s - .07)), top(min(s1, s + .07)))
        if t > foot + .1:
            w.box('batten', max(s0, s - .07), min(s1, s + .07), foot, t, o, o + .11)
        if drops and i < n:
            c = s + h / 2; w.m.cyl('board', w.P(c, foot - .02, o + .0), w.P(c, foot - .02, o + .12), .24, seg=8, cap='board')
            w.m.cyl('dark', w.P(c, foot - .04, o + .1), w.P(c, foot - .04, o + .135), .09, seg=6, cap='dark')


def lattice(w, s0, s1, y0, y1, o, n):
    """Diamond panes: n diamonds across (118)."""
    g = (s1 - s0) / n; k = max(1, round((y1 - y0) / (g * 1.25))); h = (y1 - y0) / k
    for i in range(n):
        for j in range(k):
            a, b, c, e = s0 + i * g, s0 + (i + 1) * g, y0 + j * h, y0 + (j + 1) * h; mx, my = (a + b) / 2, (c + e) / 2
            for p, q in (((a, my), (mx, e)), ((mx, e), (b, my)), ((b, my), (mx, c)), ((mx, c), (a, my))):
                w.bar('lead', p, q, .05, o)


def casing(w, s0, s1, y0, y1, t=.3, o=.2, sill=True):
    w.box('trim', s0, s0 + t, y0, y1, 0, o); w.box('trim', s1 - t, s1, y0, y1, 0, o); w.box('trim', s0, s1, y1 - t, y1, 0, o)
    if sill:
        w.box('trim', s0 - .15, s1 + .15, y0 - .1, y0 + t - .05, 0, o + .12)


def window(w, s0, s1, y0, y1, n=3, split=None, t=.26):
    """One white-cased window with diamond panes; split = height of a meeting rail with clear glass under it."""
    casing(w, s0, s1, y0, y1, t)
    a, b, c, e = s0 + t, s1 - t, y0 + t, y1 - t
    w.box('sash', a, b, c, e, 0, .12); w.box('glass', a + .17, b - .17, c + .17, e - .17, 0, .14)
    lo = c + .17
    if split:
        w.box('sash', a, b, split - .1, split + .1, 0, .17); lo = split + .1
    lattice(w, a + .17, b - .17, lo, e - .17, .155, n)


def relief(w, c, y, wd, h, o, seed):
    """Plaster ornament in low relief: a middle boss with scrolls and leaves running out of it (118)."""
    rng = np.random.default_rng(seed)
    P = lambda s, q, r: sphere(w.m, 'plaster', w.P(c + s, y + q, o - r * .35), r, seg=6, rings=4)
    P(0, 0, h * .2)
    for k in range(8):
        a = math.pi * k / 4; P(h * .27 * math.cos(a), h * .27 * math.sin(a), h * .1)
    for sg in (-1, 1):
        for k in range(26):                                              # a stem winding out from the boss, leaves either side
            t = (k + 1) / 26; q = h * .2 * math.sin(t * 9.5); P(sg * (h * .3 + (wd - h * .3) * t), q, h * .055)
            if k % 2:
                P(sg * (h * .3 + (wd - h * .3) * t), q + (h * .15 if k % 4 == 1 else -h * .15), h * rng.uniform(.07, .1))


def big_window(m, w, sg):
    """The front rooms' triple windows under a plaster panel, the bracketed flower shelf and the upper window (118, stereo)."""
    a, b = sorted((CM + sg * d['NA'], CM + sg * d['NB'])); y0, y1 = Y(d['WB']), Y(d['WT']); yp = y1 - 1.95
    w.box('trim', a, b, yp, y1, 0, .2); w.box('plaster', a + .2, b - .2, yp + .2, y1 - .2, 0, .24); relief(w, (a + b) / 2, (yp + y1) / 2, 3.2, 1.3, .24, 3)
    w.box('trim', a, a + .3, y0, yp, 0, .22); w.box('trim', b - .3, b, y0, yp, 0, .22); w.box('trim', a, b, yp - .12, yp + .1, 0, .28)
    w.box('trim', a - .15, b + .15, y0 - .12, y0 + .16, 0, .4)
    w.box('sash', a + .3, b - .3, y0 + .16, yp - .12, 0, .12)
    L = b - a - .6; e = a + .3; tr = y0 + (yp - y0) * .55
    for p, q, n in ((.02, .25, 3), (.29, .71, 5), (.75, .98, 3)):
        s0, s1 = e + L * p + .1, e + L * q - .1
        w.box('glass', s0, s1, y0 + .45, yp - .35, 0, .15); lattice(w, s0, s1, tr + .1, yp - .35, .165, n)
        w.box('sash', s0 - .1, s1 + .1, tr - .1, tr + .1, 0, .2)
        w.box('curtain', s0 + .12, (s0 + s1) / 2 - .1, y0 + .5, tr - .1, 0, .165); w.box('curtain', (s0 + s1) / 2 + .1, s1 - .12, y0 + .5, tr - .1, 0, .165)
    for x in (e, e + L * .27, e + L * .73, e + L):
        w.box('sash', x - .14, x + .14, y0 + .16, yp - .12, 0, .24)
    # shelf
    a, b = sorted((CM + sg * 10.9, CM + sg * 19.9)); ys = Y(15.05)
    w.box('trim', a, b, ys - .2, ys, 0, 1.7); w.box('siding', a + .25, b - .25, ys - 1.05, ys - .2, 0, 1.45)
    for k in range(14):
        s = a + 2.2 + (b - a - 4.4) * k / 13; w.box('trim', s - .1, s + .1, ys - .75, ys - .35, 1.45, 1.52)
    for k in range(4):
        s = a + .8 + (b - a - 1.6) * k / 3; w.box('trim', s - .26, s + .26, ys - 1.4, ys - 1.05, 0, 1.6); w.box('trim', s - .26, s + .26, ys - 1.75, ys - 1.4, 0, 1.0)
    a, b = sorted((CM + sg * 13.4, CM + sg * 18.0)); upper(w, a, b, 2)
    # the bench under the window (stereo)
    a, b = sorted((CM + sg * 11.2, CM + sg * 20.2))
    w.box('sash', a, b, Y(1.35), Y(1.5), .3, 1.9); w.box('sash', a, b, Y(1.7), Y(2.6), .25, .4)
    for s in (a, b - .15):
        w.box('sash', s, s + .15, FL, Y(2.3), .3, 1.8)


def upper(w, a, b, n):
    """Upper windows run up behind the eave."""
    y0, y1 = Y(15.25), Y(CE - .2)
    w.box('trim', a, a + .22, y0, y1, 0, .55); w.box('trim', b - .22, b, y0, y1, 0, .55); w.box('sash', a + .22, b - .22, y0, y1, 0, .46)
    L = (b - a - .6) / n
    for k in range(n):
        s = a + .3 + k * L; w.box('glass', s + .15, s + L - .15, y0 + .25, y1 - .2, 0, .48); lattice(w, s + .15, s + L - .15, y0 + .25, y1 - .2, .495, 2)


def door(m, w):
    """The carved doorway: posts, the IDAHO lintel, a crown moulding and the plaster tablet of fruit and scrolls (118)."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    import shapely
    w.box('dark', CM - 4.8, CM + 4.8, FL, Y(9.6), 0, .14)
    for sg in (-1, 1):
        a, b = sorted((CM + sg * 4.8, CM + sg * 6.6)); w.box('sash', a, b, FL, Y(11.1), 0, .75)
        w.box('siding', a + .3, b - .3, Y(1.2), Y(9.0), .75, .8); w.box('siding', a + .28, b - .28, Y(9.85), Y(10.85), .75, .84)   # plain squares, see the note above
        w.box('lead', a + .55, b - .55, Y(6.0), Y(7.0), .75, 1.25)                                   # lamp brackets (stereo)
        a, b = sorted((CM + sg * 4.75, CM + sg * .1)); w.box('sash', a, b, FL, Y(8.2), -.2, .16) if sg > 9 else None
    w.box('sash', CM - 4.8, CM + 4.8, Y(9.6), Y(11.1), 0, .7)
    w.box('sash', CM - 7.0, CM + 7.0, Y(11.1), Y(11.4), 0, 1.05); w.box('sash', CM - 7.3, CM + 7.3, Y(11.4), Y(11.65), 0, 1.35)
    for k in range(4):
        sphere(m, 'bulb', (CM - 3 + 2 * k, Y(9.0), -.6), .3, seg=8, rings=5)
    word(m, w, 'IDAHO', CM + 2.9, 1.16, Y(10.35), .85, .71, 'lead')
    # tablet
    y0, y1 = Y(11.75), Y(15.35)
    w.face('plaster', [(CM - 6.1, y0), (CM + 6.1, y0), (CM + 5.6, y0 + 1.3), (CM + 4.9, y0 + 1.5), (CM + 4.9, y1), (CM - 4.9, y1), (CM - 4.9, y0 + 1.5), (CM - 5.6, y0 + 1.3)], .5)
    w.box('plaster', CM - 4.9, CM + 4.9, y0, y1, 0, .48); w.box('plaster', CM - 5.1, CM + 5.1, y1 - .25, y1, 0, .75)
    relief(w, CM, (y0 + y1) / 2 + .2, 4.0, 2.4, .5, 5)
    rng = np.random.default_rng(8)
    for sg in (-1, 1):
        m.cyl('plaster', w.P(CM + sg * 5.55, y0 + .65, 0), w.P(CM + sg * 5.55, y0 + .65, .8), .62, seg=14, cap='plaster')
        for k in range(16):
            sphere(m, 'plaster', w.P(CM + sg * (3.7 + rng.uniform(-.6, .6)), y0 + .9 + rng.uniform(-.5, .7), .6), .2, seg=6, rings=4)


def word(m, w, text, s, pitch, yc, h, o, mat, depth=0.0):
    """Capitals set out one by one along a front wall, reading from high u to low."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    import shapely
    for i, ch in enumerate(text):
        g = Polygon()
        for r in sorted((Polygon(p).buffer(0) for p in TextPath((0, 0), ch, size=100, prop=FontProperties(family='Arial', weight='bold')).to_polygons() if len(p) > 3), key=lambda r: -r.area):
            g = g.symmetric_difference(r)
        x0, _, x1, _ = g.bounds; k = h / 72.0; c = s - i * pitch
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            w.face(mat, [(c - (x - (x0 + x1) / 2) * k, yc - h / 2 + y * k) for x, y in list(t.exterior.coords)[:3]], o)


def post_group(m, u, sg, corner):
    """Two square posts tied by a block, a third behind at the corners (118)."""
    a = .52; z = .55; u = u + (0 if corner else sg * .14)
    for k in ((0, 0), (2.2, 0)) + (((0, 2.1),) if corner else ()):
        x, zz = u + sg * (a + k[0]), z + k[1]; m.box('trim', x - a, x + a, FL, Y(VB), zz - a, zz + a)
    y0, y1 = Y(8.5), Y(9.35)
    x0, x1 = sorted((u + sg * 1.0, u + sg * 2.3)); m.box('trim', x0, x1, y0, y1, z - a + .05, z + a - .05)
    if corner:
        x0, x1 = sorted((u + sg * .05, u + sg * 1.0)); m.box('trim', x0, x1, y0, y1, z + a, z + 2.1 - a)


def recess(m, sg):
    """A porch's back wall: door and window, then a second window; and its ceiling."""
    X = lambda s: s if sg < 0 else W - s
    w = Wall(m, 'z', RD, -1); e0, e1 = sorted((X(0), X(CB0))); siding(w, e0, e1, FL, Y(VB + .3))
    for a, b, k in ((21.3, 25.2, 'door'), (16.2, 20.9, 'win'), (5.1, 9.9, 'win')):
        a, b = sorted((X(a), X(b)))
        if k == 'door':
            casing(w, a, b, FL, Y(9.95), .26, sill=False); w.box('sash', a + .26, b - .26, FL, Y(9.7), 0, .12)
            w.box('glass', a + .7, b - .7, Y(2.6), Y(9.2), 0, .14); lattice(w, a + .7, b - .7, Y(5.2), Y(9.2), .155, 3)
        else:
            window(w, a, b, Y(5.9), Y(9.9), 6)
    m.poly('soffit', [(e0, Y(VB + .3), 0), (e1, Y(VB + .3), 0), (e1, Y(VB + .3), RD), (e0, Y(VB + .3), RD)], two_sided=True)


def end_wall(m, x, sgn):
    """An end of the building: the porch's boards hanging past the wall, the hall's gable, its windows and the hooded door (118)."""
    w = Wall(m, 'x', x, sgn); top = lambda v: Y(roof_y(v) - .3)
    siding(w, RD, VE, LOW, Y(VB + .4)); siding(w, VE, D, LOW, Y(HB))
    v = Wall(m, 'x', x, sgn); boards(v, -.35, VE, Y(VB), top, o=.35)
    v.box('board', VE - .1, VE, Y(VB), top(VE), 0, .4); boards(w, VE, D, Y(HB), top, o=.06, drops=False)
    # the gable's boards behind the windows are covered by them; two small windows, one above in the boards
    window(w, 13.4, 16.8, Y(2.7), Y(9.7), 3, Y(6.6)); window(w, 26.4, 29.2, Y(3.6), Y(9.6), 2, Y(7.0))
    ww = Wall(m, 'x', x + sgn * .42, sgn); window(ww, 28.7, 32.9, Y(15.0), Y(19.0), 3)
    # the tall window: three lights by five, a transom above
    a, b, y0, y1, yt = 56.9, 69.0, Y(11.7), Y(25.8), Y(22.75)
    casing(w, a, b, y0, y1, .4, .32); w.box('sash', a + .4, b - .4, y0 + .3, y1 - .4, 0, .2)
    L = (b - a - .8) / 3
    for k in range(3):
        s = a + .4 + k * L; w.box('glass', s + .3, s + L - .3, y0 + .6, yt - .3, 0, .22); w.box('glass', s + .3, s + L - .3, yt + .3, y1 - .75, 0, .22)
        for j in range(1, 6):
            yy = y0 + .6 + (yt - .9 - y0) * j / 6; w.box('lead', s + .3, s + L - .3, yy - .04, yy + .04, 0, .25)
        w.box('lead', s + L / 2 - .04, s + L / 2 + .04, y0 + .6, y1 - .75, 0, .25)
    # the door's hood on brackets, a dark screen beside it
    v0, v1, pr = plan.ENTRY[0], plan.ENTRY[1], 4.6
    P = lambda o, y, v: (x + sgn * o, y, v)
    for t in (0, .28):
        m.poly('shingle', [P(0, Y(11.4) - t, v0), P(0, Y(11.4) - t, v1), P(pr, Y(7.7) - t, v1), P(pr, Y(7.7) - t, v0)], two_sided=True)
    for vv in (v0, v1):
        m.poly('trim', [P(0, Y(11.4), vv), P(pr, Y(7.7), vv), P(pr, Y(7.42), vv), P(0, Y(11.12), vv)], two_sided=True)
        bracket(m, (x, Y(5.2), vv + (.5 if vv == v0 else -.5)), (x + sgn * 3.6, Y(8.0), vv + (.5 if vv == v0 else -.5)), .32)
        a, b = sorted((x, x + sgn * 4.2)); q = vv + (.5 if vv == v0 else -.5); m.box('trim', a, b, Y(7.75), Y(8.15), q - .2, q + .2)
    for k in range(9):
        q = v0 + .5 + (v1 - v0 - 1) * k / 8; a, b = sorted((x + sgn * (pr - .9), x + sgn * (pr + .1))); m.box('trim', a, b, Y(7.35), Y(7.6), q - .1, q + .1)
    w.box('sash', 59.6, 67.4, LOW, Y(7.2), 0, .15); w.box('dark', 60.0, 63.4, FL, Y(6.9), 0, .18); w.box('dark', 63.6, 67.0, FL, Y(6.9), 0, .18)
    a, b = sorted((x, x + sgn * 3.2)); m.box('siding', a, b, LOW, Y(7.3), v1 - .75, v1 - .45)
    a, b = sorted((x, x + sgn * 3.6)); m.box('step', a, b, LOW, FL - .05, 59.0, v1 - .8)                # stoop
    if sgn > 0:                                                                                     # the ground is lower here
        for k in range(5):
            a, b = x + 3.6 + k * 1.0, x + 4.6 + k * 1.0; m.box('step', a, b, LOW, FL - .05 - (k + 1) * .65, 59.0, v1 - .8)
    # purlin ends and braces under the rake; the louvred peak
    for vv in (.9, 18.4, 33.9, 76.6, D - .6):
        y = Y(roof_y(vv)) - .5
        a, b = sorted((x - sgn * .2, x + sgn * (GO + .1))); m.box('trim', a, b - (.35 if sgn > 0 else 0), y - .95, y, vv - .42, vv + .42)
        c = x + sgn * (GO - .25); m.cyl('trim', (c, y - .475, vv - .42), (c, y - .475, vv + .42), .475, seg=12, cap='trim')
        bracket(m, (x + sgn * .1, y - 5.4, vv), (x + sgn * (GO - 1.0), y - .9, vv), .42)
    lo, hi = 48.4, 76.4; g = x + sgn * (GO - .12); yb = Y(roof_y(lo)) - .55
    a, b = sorted((g - sgn * .35, g)); m.box('trim', a, b, yb - .75, yb, lo - .2, hi + .2)
    n = 14
    for k in range(1, n):
        vv = lo + (hi - lo) * k / n; t = Y(roof_y(vv)) - .5
        a, b = sorted((g - sgn * .3, g - sgn * .06)); m.box('trim', a, b, yb, t, vv - .28, vv + .28)
    m.poly('dark', [(g - sgn * .4, yb, lo + .4), (g - sgn * .4, yb, hi - .4), (g - sgn * .4, Y(RY) - .8, RV)], two_sided=True)


def bracket(m, p, q, t):
    """A square timber from p to q in a plane of constant z (or x)."""
    p, q = np.array(p, float), np.array(q, float); a = (q - p) / np.linalg.norm(q - p); s = np.array([0, 0, 1.0]); n = np.cross(a, s) * t / 2; s = s * t / 2
    A, B = [p - n - s, p + n - s, p + n + s, p - n + s], [q - n - s, q + n - s, q + n + s, q - n + s]
    for i in range(4):
        j = (i + 1) % 4; m.poly('trim', [A[i], A[j], B[j], B[i]], two_sided=True)
    m.poly('trim', A, two_sided=True); m.poly('trim', B, two_sided=True)


def plate(m, pts, t=.3, courses=0):
    """A roof plane with a boarded underside; courses = spacing (ft of height) of the doubled shingle rows seen in every photo."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); p = p if n[1] > 0 else p[::-1]
    m.poly('shingle', p); m.poly('soffit', (p - [0, t, 0])[::-1])
    if courses:
        y0, y1 = p[:, 1].min(), p[:, 1].max(); y = y0 + courses
        while y < y1 - .3:
            c = []
            for i in range(len(p)):
                a, b = p[i], p[(i + 1) % len(p)]
                if (a[1] - y) * (b[1] - y) < 0:
                    c.append(a + (b - a) * (y - a[1]) / (b[1] - a[1]))
            if len(c) == 2:
                a, b = c; nn = np.cross(p[1] - p[0], p[2] - p[0]); nn = nn / np.linalg.norm(nn); up = np.cross(nn, (b - a) / np.linalg.norm(b - a)); up = up * (1 if up[1] > 0 else -1)
                q = [a + nn * .03, b + nn * .03, b + nn * .03 + up * .14, a + nn * .03 + up * .14]
                m.poly('course', q if np.cross(q[1] - q[0], q[2] - q[0]) @ nn > 0 else q[::-1])
            y += courses


def eave(m, u0, u1, y, z, slope, axis='z', sgn=-1, pitch=2.0):
    """White fascia and gutter strip over a row of white rafter ends (118)."""
    def bx(mat, a, b, y0, y1, o0, o1):
        o0, o1 = sorted((z - sgn * o0, z - sgn * o1)); m.box(mat, a, b, y0, y1, o0, o1) if axis == 'z' else m.box(mat, o0, o1, y0, y1, a, b)
    bx('trim', u0, u1, y - .32, y + .06, -.12, .06); n = max(1, round((u1 - u0) / pitch))
    for k in range(n + 1):
        u = min(max(u0 + (u1 - u0) * k / n, u0 + .14), u1 - .14); bx('trim', u - .13, u + .13, y - .75 + slope * .1, y - .3, -.05, 1.6)


def rail3(m, mat, p, q, r):
    m.cyl(mat, p, q, r, seg=6, cap=mat)


def roofs(m):
    x0, x1 = -GO, W + GO; T = lambda u, v: (u, Y(roof_y(v)), v)
    plate(m, [T(x0, KV), T(x1, KV), (x1, Y(RY), RV), (x0, Y(RY), RV)], courses=1.55)
    plate(m, [(x1, Y(BE), D + BO), (x0, Y(BE), D + BO), (x0, Y(RY), RV), (x1, Y(RY), RV)], courses=1.55)
    eave(m, x0, x1, Y(BE), D + BO, SB, sgn=1)
    in0, in1 = 30.8, 71.6                                                # the porch eaves lap the centre's front this far
    for a, b, e in ((x0, CB0, in0), (CB1, x1, in1)):
        plate(m, [T(a, 0), T(b, 0), T(b, KV), T(a, KV)], courses=0)
        c, f = sorted((x0 if a == x0 else x1, e)); plate(m, [T(c, -PO), T(f, -PO), T(f, 0), T(c, 0)]); eave(m, c, f, Y(PE), -PO, SP)
    for x, s in ((x0, -1), (x1, 1)):                                     # rake boards
        prof = [(-PO, PE), (KV, KY), (RV, RY), (D + BO, BE)]
        for (a, ya), (b, yb) in zip(prof, prof[1:]):
            for xx in (x, x - s * .22):
                m.poly('trim', [(xx, Y(ya) + .08, a), (xx, Y(yb) + .08, b), (xx, Y(yb) - .62, b), (xx, Y(ya) - .62, a)], two_sided=True)
            m.poly('trim', [(x, Y(ya) + .08, a), (x, Y(yb) + .08, b), (x - s * .22, Y(yb) + .08, b), (x - s * .22, Y(ya) + .08, a)], two_sided=True)
            m.poly('trim', [(x, Y(ya) - .62, a), (x, Y(yb) - .62, b), (x - s * .22, Y(yb) - .62, b), (x - s * .22, Y(ya) - .62, a)], two_sided=True)
        u = x - s * 4.6                                                  # the little finial astride the ridge
        m.poly('trim', [(u - .9, Y(RY) - .3, RV - .2), (u + .9, Y(RY) - .3, RV - .2), (u + .4, Y(RY) + .7, RV), (u + .1, Y(RY) + 1.5, RV), (u - .5, Y(RY) + .8, RV)], two_sided=True)
    m.box('trim', x0, x1, Y(RY) - .05, Y(RY) + .13, RV - .22, RV + .22)
    # ---- the centre's roof: two hipped peaks over one front slope
    a, b = CB0 - CO, CB1 + CO; ce, pk, hm = Y(CE), Y(PY), Y(HM); vh = -CO + (HM - CE) / SC; vp, vf = roof_v(PY), roof_v(HM)
    plate(m, [(a, ce, -CO), (b, ce, -CO), (F1 + (b - F1) * 0 + (PN - F1) * 0, hm, vh), (F0, hm, vh)], courses=.0)
    plate(m, [(b, ce, -CO), (PN, pk, PV), (F1, hm, vh)]); plate(m, [(a, ce, -CO), (F0, hm, vh), (PS, pk, PV)])
    plate(m, [(F0, hm, vh), (F1, hm, vh), (F1, hm, vf), (F0, hm, vf)])
    plate(m, [(PN, pk, PV), (PN, pk, vp), (F1, hm, vf), (F1, hm, vh)], courses=1.55); plate(m, [(PS, pk, PV), (F0, hm, vh), (F0, hm, vf), (PS, pk, vp)], courses=1.55)
    for e, p in ((a, PS), (b, PN)):
        ve = roof_v(CE); ek = e + (p - e) * (KY - CE) / (PY - CE)
        plate(m, [(e, ce, -CO), (p, pk, PV), (p, pk, vp), (ek, Y(KY), KV), (e, ce, ve)], courses=1.55)
        s = -1 if e == a else 1; eave(m, -CO, ve - 1.0, ce, e, .6, axis='x', sgn=s)
        rail3(m, 'trim', (p, pk + .08, PV), (p, pk + .08, vp), .13); rail3(m, 'trim', (e, ce + .08, -CO), (p, pk + .08, PV), .13)
        rail3(m, 'trim', (p, pk + .08, PV), ((F0 if e == a else F1), hm + .08, vh), .13); flagstaff(m, p, pk, PV)
    eave(m, a, b, ce, -CO, SC)
    m.poly('course', [(a + 1.6, Y(CE + .7) + .06, -CO + .7 / SC), (b - 1.6, Y(CE + .7) + .06, -CO + .7 / SC), (b - 1.9, Y(CE + .85) + .06, -CO + .85 / SC), (a + 1.9, Y(CE + .85) + .06, -CO + .85 / SC)], two_sided=True)


def flagstaff(m, x, y, z):
    top = Y(45.1); m.box('trim', x - .3, x + .3, y - .3, y + .5, z - .3, z + .3)
    m.cyl('pole', (x, y, z), (x, top, z), .12, seg=8, cap='pole'); sphere(m, 'pole', (x, top + .2, z), .24, seg=8, rings=5)
    f0, drop, wide = top - .8, 8.6, 1.5                                  # hanging nearly limp (118)
    for k in range(7):
        a, b = wide * k / 7, wide * (k + 1) / 7; zz = lambda q: z - .15 - .25 * math.sin(q * 6)
        m.poly('flag' if k % 2 == 0 else 'flagw', [(x - .15 - a * .5, f0 - a * 1.1, zz(a)), (x - .15 - b * .5, f0 - b * 1.1, zz(b)),
               (x - .15 - b, f0 - drop - b * .4, zz(b) - .3), (x - .15 - a, f0 - drop - a * .4, zz(a) - .3)], two_sided=True)
    m.poly('flagb', [(x - .16, f0, z - .5), (x - .9, f0 - 1.5, z - .5), (x - 1.1, f0 - 4.4, z - .6), (x - .16, f0 - 3.4, z - .6)], two_sided=True)


def dormer(m, uc, vf, foot, side, crown, half=7.25, jamb=3.65, glazed=True):
    """An eyebrow-roofed dormer: arched in the middle, flaring level at its ends; the roof runs straight back into the slope."""
    n = 20; f = lambda t: side + (crown - side) * (.5 + .5 * math.cos(math.pi * t)) ** .82   # noqa: E731  t = -1..1
    T = [-1 + 2 * i / n for i in range(n + 1)]; o = vf - 1.1
    for t0, t1 in zip(T, T[1:]):
        a, b = uc + half * t0, uc + half * t1; ya, yb = f(t0), f(t1)
        for lift, mat in ((0, 'shingle'), (-.32, 'soffit')):
            m.poly(mat, [(a, Y(ya) + lift, o), (b, Y(yb) + lift, o), (b, Y(yb) + lift, roof_v(yb) + .4), (a, Y(ya) + lift, roof_v(ya) + .4)], two_sided=True)
        m.poly('trim', [(a, Y(ya) + .05, o), (b, Y(yb) + .05, o), (b, Y(yb) - .5, o), (a, Y(ya) - .5, o)], two_sided=True)
        if abs(t0 + t1) / 2 * half < jamb or not glazed:
            m.poly('sash', [(a, Y(ya) - .3, vf), (b, Y(yb) - .3, vf), (b, Y(max(foot, roof_y(vf) - .2)), vf), (a, Y(max(foot, roof_y(vf) - .2)), vf)], two_sided=True)
    if not glazed:
        return
    w = Wall(m, 'z', vf, -1); y0 = Y(foot + .9); yt = Y(foot + 6.3)
    w.box('trim', uc - jamb - .2, uc + jamb + .2, y0 - .25, y0, 0, .25)
    for k in range(3):
        L = 2 * (jamb - .7) / 3; s = uc - jamb + .7 + k * L; w.box('glass', s + .15, s + L - .15, y0 + .2, yt - .15, 0, .06)
        top = min(f((s + .2 - uc) / half), f((s + L - .2 - uc) / half)); w.box('glass', s + .15, s + L - .15, yt + .15, Y(top) - .75, 0, .06)
        w.box('lead', s + .15, s + L - .15, (y0 + yt) / 2 - .04, (y0 + yt) / 2 + .04, 0, .08)
        for q in (1 / 3, 2 / 3):
            w.box('lead', s + L * q - .03, s + L * q + .03, y0 + .2, Y(top) - .75, 0, .08)
    for sg in (-1, 1):                                                   # shingled cheeks
        u = uc + sg * jamb; y1 = f(jamb / half) - .3
        m.poly('shingle', [(u, Y(foot), vf), (u, Y(y1), vf), (u, Y(y1), roof_v(y1)), (u, Y(KY) - .1, KV)], two_sided=True)


def letters(m):
    """IDAHO in lamp-studded letters on the main ridge (stereo: the I and D measured, the rest set to the same pitch)."""
    w = Wall(m, 'z', RV, -1)
    word(m, w, 'IDAHO', 57.0, 4.55, Y(RY + .3) + 2.05, 4.1, .1, 'trim')
    for i in range(5):
        for s in (0,):
            m.cyl('sash', (57.0 - i * 4.55 + s, Y(RY) + 2.6, RV), (57.0 - i * 4.55 + s, Y(RY) - 1.9, RV + 2.8), .05, seg=4, cap=None)
    m.box('trim', 57.0 - 4 * 4.55 - 2, 58.2, Y(RY) + .1, Y(RY) + .32, RV - .12, RV + .12)


def planter(m, u, v, seed, wd=2.3, tall=1.85, shrub=1.75):
    """A battered planting box on the parapet with a clipped round shrub (118)."""
    lo, hi = wd + .7, wd; y1 = Y(tall); n = 8
    for i in range(n):
        a, b = LOW + (y1 - LOW) * i / n, LOW + (y1 - LOW) * (i + 1) / n; r0, r1 = lo + (hi - lo) * i / n + .1, lo + (hi - lo) * (i + 1) / n
        P = lambda r, y: [(u - r, y, v - r * .8), (u + r, y, v - r * .8), (u + r, y, v + r * .8), (u - r, y, v + r * .8)]
        A, B = P(r0, a), P(r1, b)
        for k in range(4):
            j = (k + 1) % 4; m.poly('siding', [A[k], B[k], B[j], A[j]], two_sided=True)
    m.box('siding', u - hi - .1, u + hi + .1, y1 - .25, y1, v - hi * .8 - .1, v + hi * .8 + .1); m.box('leaf', u - hi, u + hi, y1, y1 + .5, v - hi * .7, v + hi * .7)
    m.cyl('sash', (u, y1, v), (u, y1 + 1.6, v), .12, seg=5, cap=None); rng = np.random.default_rng(seed); c = y1 + .55 + shrub
    sphere(m, 'leaf', (u, c, v), shrub * .86, seg=12, rings=8)
    for k in range(34):
        q = rng.normal(size=3); q /= np.linalg.norm(q); sphere(m, 'leaf' if k % 3 else 'leaf2', (u + q[0] * shrub * .78, c + q[1] * shrub * .78, v + q[2] * shrub * .78), shrub * .27, seg=5, rings=4)


def parapet(m, w, s0, s1, seed):
    """Lapped-board terrace wall with a deep cap, a row of blocks under it and flowers along the top (118)."""
    top = Y(1.25); siding(w, s0, s1, LOW, top - .9); w.box('siding', s0, s1, top - .95, top, -1.6, .22); w.box('sash', s0, s1, top - .06, top + .04, -1.65, .28)
    n = max(1, round((s1 - s0) / 2.6))
    for k in range(n):
        s = s0 + (s1 - s0) * (k + .5) / n; w.box('siding', s - .28, s + .28, top - 1.35, top - .95, 0, .3)
    rng = np.random.default_rng(seed)
    for k in range(int((s1 - s0) * 1.5)):
        s = rng.uniform(s0, s1); p = w.P(s, top + rng.uniform(.05, .4), rng.uniform(-1.4, .25)); sphere(m, 'leaf' if k % 2 else 'leaf2', p, rng.uniform(.25, .48), seg=5, rings=3)
        if k % 2 == 0:
            sphere(m, 'bloom', (p[0], p[1] + .38, p[2] - .1), .14, seg=5, rings=3)
    for k in range(int((s1 - s0) / 3)):                                  # trailing stems
        s = rng.uniform(s0, s1)
        for j in range(4):
            sphere(m, 'leaf2', w.P(s + rng.uniform(-.3, .3), top - .25 - j * .4, .32), .16, seg=5, rings=3)


def terrace(m):
    s0, s1 = 48.4, 55.3
    m.poly('brick', [(-.2, FL, -PLAT + 1.5), (-.2, FL, RD), (W + .2, FL, RD), (W + .2, FL, -PLAT + 1.5)], two_sided=True)
    m.poly('brick', [(s0, FL, -PLAT), (s0, FL, -PLAT + 1.5), (s1, FL, -PLAT + 1.5), (s1, FL, -PLAT)], two_sided=True)
    f = Wall(m, 'z', -PLAT, -1); parapet(m, f, 0, s0, 1); parapet(m, f, s1, W, 2)
    parapet(m, Wall(m, 'x', 0, -1), -PLAT, -1.2, 3); parapet(m, Wall(m, 'x', W, 1), -PLAT, -1.2, 4)
    for x, s in ((0, -1), (W, 1)):
        siding(Wall(m, 'x', x, s), -1.2, RD, LOW, FL)
    for k, u in enumerate((.6, 27.4, s0 - 3.4, s1 + 3.4, 2 * CM - 27.4, W - .6)):
        planter(m, u, -PLAT + .7, 30 + k)
    n = 6
    for i in range(n):                                                   # the steps, and the plank walk to the lower flight
        y = FL * (n - i) / n; m.box('step', s0 + .3, s1 - .3, LOW, y - .02, -PLAT - 1.0 * i - 1.0, -PLAT - 1.0 * i)
        m.box('trim', s0 + .2, s1 - .2, y - .16, y, -PLAT - 1.0 * i - 1.08, -PLAT - 1.0 * i)
    m.box('step', s0 - .5, s1 + .5, -.6, .08, -41.5, -PLAT - n); m.box('step', CM - 5.7, CM + 5.7, -.6, .08, -44.0, -41.5)
    for i in range(1, 5):
        m.box('step', CM - 5.7, CM + 5.7, -4.5, .08 - .65 * i, -44.0 - 1.1 * i, -44.0 - 1.1 * (i - 1))
    rng = np.random.default_rng(12)                                      # the border along the terrace wall
    for u in np.arange(1.0, W, .42):
        if not s0 - 1 < u < s1 + 1:
            tall = .9 + .55 * math.sin(u * .9) + .35 * math.sin(u * 2.3 + 1); y = 1.2 * (1 - u / W) - 1.2 * u / W
            for k in range(3):
                q = (u + rng.uniform(-.4, .4), y + max(.1, tall) * rng.uniform(.1, 1.5), -PLAT - rng.uniform(.5, 2.4))
                sphere(m, 'leaf' if rng.random() < .6 else 'leaf2', q, rng.uniform(.28, .55), seg=5, rings=3)
                if k == 0 and rng.random() < .5:
                    sphere(m, 'bloom', (q[0], q[1] + .42, q[2] - .25), .13, seg=5, rings=3)


def urn(m, u, v, y0):
    """The big white plaster urn on the lawn, garlanded and planted (118)."""
    for h0, h1, r in ((-.8, .65, 2.05), (.65, 1.4, 1.57), (1.4, 2.1, 1.35)):
        m.box('plaster', u - r, u + r, y0 + h0, y0 + h1, v - r, v + r)
    pr = [(1.6, 2.1), (1.6, 2.4), (1.35, 2.65), (1.05, 3.0), (1.15, 3.4), (1.75, 4.1), (2.3, 4.6), (2.42, 4.75), (2.3, 4.95), (1.9, 5.25), (1.65, 5.8), (1.52, 7.0), (1.6, 8.0),
          (2.1, 8.5), (3.0, 8.85), (3.2, 9.1), (3.15, 9.45), (2.7, 9.55)]
    n = 24; A = [2 * math.pi * k / n for k in range(n)]
    for (r0, h0), (r1, h1) in zip(pr, pr[1:]):
        for a, b in zip(A, A[1:] + A[:1]):
            m.poly('plaster', [(u + r0 * math.cos(a), y0 + h0, v + r0 * math.sin(a)), (u + r1 * math.cos(a), y0 + h1, v + r1 * math.sin(a)),
                               (u + r1 * math.cos(b), y0 + h1, v + r1 * math.sin(b)), (u + r0 * math.cos(b), y0 + h0, v + r0 * math.sin(b))], two_sided=True)
    for k in range(8):                                                   # shells round the foot of the bowl
        a = 2 * math.pi * k / 8
        for j in range(4):
            sphere(m, 'plaster', (u + (1.2 + .33 * j) * math.cos(a), y0 + 3.45 + .33 * j, v + (1.2 + .33 * j) * math.sin(a)), .24 + .07 * j, seg=6, rings=4)
    rng = np.random.default_rng(4)
    for k in range(4):                                                   # fruit hanging at the corners, swags between
        a = math.pi / 4 + k * math.pi / 2
        for j in range(22):
            t = j / 21; r = 1.75 + .75 * math.sin(math.pi * (.25 + .6 * t)) + rng.uniform(-.15, .2); b = a + rng.uniform(-.2, .2)
            sphere(m, 'plaster', (u + r * math.cos(b), y0 + 8.5 - 2.9 * t, v + r * math.sin(b)), rng.uniform(.24, .38), seg=6, rings=4)
        for j in range(1, 14):
            b = a + math.pi / 2 * j / 14; q = 4 * (j / 14) * (1 - j / 14); sphere(m, 'plaster', (u + 1.75 * math.cos(b), y0 + 7.3 - 1.4 * q, v + 1.75 * math.sin(b)), .16 + .12 * q, seg=6, rings=4)
    for k in range(150):
        a = rng.uniform(0, 2 * math.pi); r = rng.uniform(.2, 3.1); drop = rng.uniform(0, 2.9) if r > 2.6 and math.sin(a * 2 + .6) > .1 else 0; r += .3 if drop else 0
        sphere(m, 'leaf' if k % 2 else 'leaf2', (u + r * math.cos(a), y0 + 9.65 + (rng.uniform(0, .9) if r < 2.4 else .1) - drop, v + r * math.sin(a)), rng.uniform(.16, .34), seg=5, rings=3)


def back(m):
    """The back wall and the one-storey room behind: Sanborn outlines; heights and openings assumed."""
    w = Wall(m, 'z', D, 1); siding(w, 0, W, LOW, Y(11.0)); boards(w, 0, W, Y(11.0), lambda s: Y(roof_y(D) - .3), drops=False)
    for u in (12, 27, 42, 57, 72):
        window(w, u - 1.9, u + 1.9, Y(4.2), Y(9.6), 3, Y(7.0))
    a, b, z = plan.ANNEX; h0, h1 = 10.6, 8.4
    for x, s in ((a, -1), (b, 1)):
        q = Wall(m, 'x', x, s); siding(q, D, z, LOW, Y(h1)); q.face('siding', [(D, Y(h1)), (z, Y(h1)), (D, Y(h0))], .02)
    q = Wall(m, 'z', z, 1); siding(q, a, b, LOW, Y(h1)); window(q, a + 2.5, a + 5.5, Y(3), Y(7), 2); window(q, b - 5.5, b - 2.5, Y(3), Y(7), 2)
    k = (h0 - h1) / (z - D); plate(m, [(a - 1.2, Y(h1 - 1.4 * k), z + 1.4), (b + 1.2, Y(h1 - 1.4 * k), z + 1.4), (b + 1.2, Y(h0), D), (a - 1.2, Y(h0), D)])
    q = Wall(m, 'x', a, -1); casing(q, D + 5, D + 8.4, FL, Y(7.2), .25, sill=False); q.box('sash', D + 5.25, D + 8.15, FL, Y(6.95), 0, .14)


def build():
    m = Mesh(MATS); top = lambda s: Y(CE + .1)                            # noqa: E731
    f = Wall(m, 'z', 0, -1); siding(f, CB0, CB1, LOW, Y(15.3)); boards(f, CB0 - .1, CB1 + .1, Y(15.3), top, o=.3)
    for x, s in ((CB0, -1), (CB1, 1)):
        q = Wall(m, 'x', x, s); siding(q, 0, RD, FL, Y(VB + .4)); r = Wall(m, 'x', x, s)
        r.face('board', [(0, Y(roof_y(0))), (roof_v(CE + .1), Y(CE + .1)), (0, Y(CE + .1))], .25)
        for k in range(1, 26):
            v = k * .84
            if roof_y(v) < CE:
                r.box('batten', v - .07, v + .07, Y(roof_y(v)), Y(CE + .1), .2, .34)
    for sg in (-1, 1):
        big_window(m, f, sg); recess(m, sg)
        a, b = ((-.35, CB0) if sg < 0 else (CB1, W + .35)); boards(Wall(m, 'z', 0, -1), a, b, Y(VB), lambda s: Y(roof_y(0) - .3), o=.12)
        post_group(m, 0 if sg < 0 else W, -sg, True); post_group(m, CB0 if sg < 0 else CB1, sg, False)
    upper(f, CM - 3.6, CM + 3.6, 3); door(m, f)
    end_wall(m, 0, -1); end_wall(m, W, 1); roofs(m); back(m); letters(m)
    dormer(m, 11.1, 30.4, 21.65, 28.15, 31.6, half=7.4); dormer(m, W - 11.1, 30.4, 21.65, 28.15, 31.6, half=7.4)
    dormer(m, CM, 48.4, 31.4, 31.6, 34.4, half=7.4, glazed=False)
    terrace(m); urn(m, 24.0, -44.0, -.75)
    return m


def ground():
    """spot_surfaces_2913 (city datum): the lawn, drive and yard, from sightlines in JWpic-000118 where it shows the ground (parapet foot,
    urn, steps, drive, south wall), else the 1902 survey's level carried on under and behind the hall."""
    P = lambda pts: [[round(c, 2) for c in plan.to_world(*p[:2])] + list(p[2:]) for p in pts]   # noqa: E731
    spots = [(-4, -31, 58.8), (24, -31, 57.6), (44, -31, 56.5), (52, -35, 55.7), (60, -31, 56.4), (75, -31, 56.4), (104, -31, 56.0), (24, -44, 56.0), (52, -43, 55.7), (43, -40, 56.0), (61, -40, 55.9),
             (30, -52, 55.0), (52, -49.5, 54.1), (52, -56, 54.0), (75, -51, 53.8), (0, -52, 56.6), (-6, 0, 59.1), (-6, 30, 59.8), (-6, 60, 60.3), (-6, 93, 60.4),
             (0, 112, 60.4), (50, 112, 60.0), (104, 116, 58.2), (108, 0, 56.0), (108, 30, 56.4), (108, 64, 56.8), (108, 95, 57.4), (50, 40, 58.8), (50, 80, 59.4)]
    return [{'ring': P([(-22, -62), (112, -62), (112, 118), (-22, 118)]), 'spots': P(spots), 'pins': [P([(-22, 60), (-22, -62), (80, -62)])], 'feather_ft': 26}]


def add_ground(m):
    """The 1902 survey round the building as the fair model grades it; where the survey stops (behind), its edge carried on."""
    import build_walks as BW
    from fair_rest import Ground
    from scipy.interpolate import griddata
    gy = Ground(BW.ground()); U, V = np.meshgrid(np.arange(-70, 171, 5.0), np.arange(-90, 141, 5.0)); P = np.array([plan.to_world(u, v) for u, v in zip(U.ravel(), V.ravel())])
    z = np.array([float(np.ravel(gy(p[None]))[0]) for p in P]); ok = np.isfinite(z); q = np.c_[U.ravel(), V.ravel()]; z[~ok] = griddata(q[ok], z[ok], q[~ok], method='nearest'); z = (z - GRADE).reshape(U.shape)
    e = np.gradient(z, 5.0); N = np.dstack([-e[1], np.ones_like(z), -e[0]]); n, k = U.shape; I = []
    for i in range(n - 1):
        for j in range(k - 1):
            a = i * k + j; I += [a, a + k, a + 1, a + 1, a + k, a + k + 1]
    m.mats['grass'] = ([0.36, 0.44, 0.23, 1], 1.0); m.parts['grass'] = ([], [], []); m.add('grass', np.c_[U.ravel(), z.ravel(), V.ravel()], N.reshape(-1, 3), I)


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out' / 'idaho.glb', 0.0, 'idaho', 'idaho-model/build_idaho.py'))
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
               'origin_note': "GLB origin = plan (u 0, v 0): the south end wall at the porch front, at GRADE", 'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2),
               'glb_axes': 'GLB +X = plan u (along the front, north), +Y up, +Z = plan v (toward the back, east). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'spot_surfaces_2913': ground(), 'grade_ft': GRADE, 'grade_note': 'the lawn at the front steps: 1902 survey ground, floor 3.9 ft above it (city datum)',
               'heights_ft_above_grade': {'porch_floor': FL, 'main_ridge': round(Y(RY), 2), 'centre_peaks': round(Y(PY), 2), 'flagstaffs': round(Y(45.1), 2)},
               'plan_source': 'Sanborn June 1905 sheet 1 (scripts/plan.py); feature 92'}, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    add_ground(m); write_glb(m, ROOT / 'out' / 'idaho_review.glb', 0.0, 'idaho', 'idaho-model/build_idaho.py')


if __name__ == '__main__':
    main()

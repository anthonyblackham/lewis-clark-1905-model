"""Parametric model of the Y.W.C.A. Building (expo feature 80, ground plan no. 153), fair-time.

Two storeys, half-timbered upstairs under a ribbed metal roof with three front gables, and a log veranda with a dining room all round.
Plan: June 1905 Sanborn; heights and details: scripts/camera_match.py (three photos).

Assumed (no photo): the back, the north end (made like the south), the kitchen and yard, the ground-floor doors and most of its windows, all colours.
Left out: people, the hydrant, the "Majestic Ranges" building behind.

Frame (feet): x = plan u (along the west front, north), y up from the porch floor, z = plan v (back, east).
    python scripts/build_ywca.py [--fast]     (--fast skips the review ground)
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT.parent / 'scripts')]
import plan  # noqa: E402
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere  # noqa: E402
from detail import Wall, bricks, review_ground, text  # noqa: E402

d = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
FLOOR = 83.0                                # porch floor, city datum: the 1902 survey round the porch against the ground seen in JWpic-000109
W, D, GO, GS, EY, RY, GY, PT, PE, PX = (d[k] for k in ('W', 'D', 'GO', 'GS', 'EY', 'RY', 'GY', 'PT', 'PE', 'PX'))
G = [d['G1'], d['G2'], d['G3']]
C = D / 2
KM = (RY - EY) / (C + GO)                   # the main roof's pitch
VJ, JY = d['VJ'], EY + KM * (d['VJ'] + GO)
KC = [(GY - EY) / (G[0] + GS), None, (GY - EY) / (W + GS - G[2])]
V12, V23 = (G[0] + G[1]) / 2, (G[1] + G[2]) / 2          # the valleys between the front gables
TOP = [(-GS, EY), (G[0], GY), (V12, GY - KC[0] * (V12 - G[0])), (G[1], GY), (V23, GY - KC[2] * (G[2] - V23)), (G[2], GY), (W + GS, EY)]
PL, CH = 11.75, 5.3                         # the post line out from the walls; where the chamfers start past the corners
Z1 = D + PL                                 # the back post line
PR = (PT - PE) / PX
BAND0, BAND1, SILL = 18.75, 20.15, 20.35    # the cut-out band, and the foot of the gable studs

MATS = {
    'plaster': ([0.90, 0.86, 0.75, 1], .95), 'timber': ([0.34, 0.23, 0.15, 1], .9), 'barge': ([0.47, 0.34, 0.23, 1], .9), 'roof': ([0.40, 0.37, 0.33, 1], .7), 'seam': ([0.29, 0.27, 0.24, 1], .7),
    'soffit': ([0.26, 0.19, 0.13, 1], .95), 'bark': ([0.35, 0.27, 0.20, 1], 1.), 'bark2': ([0.28, 0.21, 0.15, 1], 1.), 'log': ([0.66, 0.55, 0.40, 1], .95), 'logend': ([0.80, 0.70, 0.52, 1], .9),
    'slab': ([0.27, 0.20, 0.14, 1], 1.), 'glass': ([0.12, 0.15, 0.16, 1], .25), 'lead': ([0.85, 0.82, 0.72, 1], .8), 'door': ([0.30, 0.19, 0.12, 1], .7), 'deck': ([0.55, 0.47, 0.36, 1], .95), 'step': ([0.72, 0.62, 0.47, 1], .95),
    'sign': ([0.16, 0.13, 0.10, 1], .8), 'letter': ([0.95, 0.93, 0.86, 1], .8), 'blind': ([0.42, 0.35, 0.22, 1], .95), 'chair': ([0.58, 0.42, 0.25, 1], .8), 'cloth': ([0.94, 0.93, 0.89, 1], .95),
    'pole': ([0.86, 0.83, 0.74, 1], .6), 'gold': ([0.80, 0.65, 0.28, 1], .5), 'brick': ([0.55, 0.30, 0.23, 1], .95), 'joint': ([0.78, 0.73, 0.64, 1], .95), 'dark': ([0.08, 0.07, 0.06, 1], .9), 'board': ([0.60, 0.51, 0.39, 1], .95),
}


# ---------------------------------------------------------------- pieces
def roof(m, pts, along, seams=2.0, t=.22, mat='roof', start=0.0):
    """A metal roof plane with standing seams running down its slope; along = the level direction (x, z)."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); p, n = (p, n) if n[1] > 0 else (p[::-1], -n)
    m.poly(mat, p); m.poly('soffit', (p - [0, t, 0])[::-1])
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]; m.poly(mat, [a, b, b - [0, t, 0], a - [0, t, 0]], two_sided=True)
    a = np.array(along, float); a /= np.hypot(*a); q = np.array([-a[1], a[0]]); S = p[:, [0, 2]]; pg = Polygon(np.c_[S @ a, S @ q]).buffer(0); s0, t0, s1, t1 = pg.bounds
    Y = lambda x, z: p[0][1] - (n[0] * (x - p[0][0]) + n[2] * (z - p[0][2])) / n[1]      # noqa: E731
    s = math.ceil((s0 + .1 - start) / seams) * seams + start
    while s < s1 - .1:
        g = pg.intersection(LineString([(s, t0 - 1), (s, t1 + 1)]))
        for L in getattr(g, 'geoms', [g]):
            if L.geom_type == 'LineString' and L.length > .3:
                c = [(a * (s + e) + q * r) for r in (L.coords[0][1], L.coords[-1][1]) for e in (-.07, .07)]
                lo = [np.array([v[0], Y(*v), v[1]]) for v in c]; hi = [v + n * .14 for v in lo]
                m.poly('seam', [hi[0], hi[1], hi[3], hi[2]], two_sided=True)
                for i, j in ((0, 2), (1, 3), (0, 1), (2, 3)):
                    m.poly('seam', [lo[i], lo[j], hi[j], hi[i]], two_sided=True)
        s += seams


def limb(m, mat, p0, p1, r0, r1=None, seg=9, rough=.06, seed=0, caps=True):
    """A log: a slightly crooked, knobbly tapered cylinder."""
    p0, p1 = np.array(p0, float), np.array(p1, float); r1 = r0 if r1 is None else r1; ax = p1 - p0; L = np.linalg.norm(ax); ax /= L
    u = np.cross(ax, [0, 1, 0] if abs(ax[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u); rng = np.random.default_rng(seed); n = max(2, int(L / 1.4) + 1); R = []
    for k in range(n):
        f = k / (n - 1); c = p0 + ax * L * f + (u * rng.normal() + v * rng.normal()) * r0 * rough * (0 < k < n - 1); r = (r0 + (r1 - r0) * f) * (1 + rng.normal(size=seg) * rough)
        R.append([c + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r[i] for i in range(seg)])
    c0 = np.mean(R, axis=1); pos = np.array(R).reshape(-1, 3); nr = pos - np.repeat(c0, seg, axis=0); nr /= np.linalg.norm(nr, axis=1)[:, None]; I = []
    for k in range(n - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg; I += [a, b + seg, a + seg, a, b, b + seg]
    m.add(mat, pos, nr, I)
    if caps:
        m.poly('logend', R[-1]); m.poly('logend', R[0][::-1])


def barge(w, line, o, depth=1.05, lobe=1.55):
    """A bargeboard along a rake [(s, y), ...], its lower edge cut into round drops."""
    solid = w.solid

    class Both:                                                              # seen from behind under the eaves too
        @staticmethod
        def solid(mat, pts, o0, o1): solid(mat, pts, o0, o1); keep.m.poly(mat, [keep.P(s, y, o0) for s, y in pts], two_sided=True)
    keep, w = w, Both
    for (a, b) in zip(line, line[1:]):
        a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); dn = np.array([0, -1.0])
        w.solid('barge', [tuple(a + dn * depth), tuple(b + dn * depth), tuple(b), tuple(a)], o - .14, o)
        w.solid('timber', [tuple(a + dn * .02), tuple(b + dn * .02), tuple(b + [0, .16]), tuple(a + [0, .16])], o - .1, o + .1)
        n = max(2, int(round(L / lobe)))
        for k in range(n):
            c = a + (b - a) * (k + .5) / n + dn * (depth + .12); h = .3
            w.solid('barge', [(c[0] + h * .8 * math.cos(t), c[1] + h * .8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 9)[:-1]], o - .14, o)
            c = a + (b - a) * (k + 1) / n + dn * (depth + .02)
            if k < n - 1:
                w.solid('barge', [(c[0] - .3, c[1] + .1), (c[0] + .3, c[1] + .1), (c[0] + .12, c[1] - .12), (c[0] - .12, c[1] - .12)], o - .14, o)


def fleur(w, s, y, h=1.45, o=.17):
    half = [(.10, 0), (.26, .10), (.10, .18), (.12, .30), (.30, .28), (.36, .40), (.26, .52), (.14, .46), (.10, .60), (.19, .74), (.0, 1.0)]
    w.solid('timber', [(s + a * h * .9, y + b * h) for a, b in half] + [(s - a * h * .9, y + b * h) for a, b in half[-2::-1]], 0, o)


def diamond(w, s, y, a=.98, b=.36, o=.2):
    p = [(a, 0), (.55 * a, .3 * b), (.42 * a, .75 * b), (.2 * a, .62 * b), (0, b)]
    q = p + [(-x, z) for x, z in p[-2::-1]]; q = q + [(x, -z) for x, z in q[-2:0:-1]]; w.face('plaster', [(s + x, y + z) for x, z in q], o)


def panel_head(w, a, b, y0, y1, o=.12):
    """The cut timber head of a plaster panel between two studs: a scalloped arch."""
    c, h = (a + b) / 2, (b - a) / 2; H = y1 - y0
    for sg in (-1, 1):
        q = [(h, 1), (h, 0), (.78 * h, .02), (.72 * h, .30), (.5 * h, .34), (.46 * h, .62), (.2 * h, .66), (0, .92), (0, 1)]
        w.solid('timber', [(c + sg * x, y0 + z * H) for x, z in q], 0, o)


def casement(w, a, b, y0, y1, n=3, op=()):
    """A group of diamond-paned casements; op = the open ones, dark."""
    w.box('barge', a - .3, b + .3, y0 - .3, y1 + .35, 0, .16); w.box('barge', a - .4, b + .4, y0 - .32, y0 - .1, 0, .34); k = (b - a) / n
    for i in range(n):
        p, q = a + i * k + .12, a + (i + 1) * k - .12; w.box('dark' if i in op else 'glass', p, q, y0, y1, 0, .19)
        if i in op:
            continue
        for s0, s1, t0, t1 in ((p, p + .16, y0, y1), (q - .16, q, y0, y1), (p, q, y0, y0 + .16), (p, q, y1 - .16, y1)):
            w.box('barge', s0, s1, t0, t1, 0, .24)
        bx = Polygon([(p + .15, y0 + .15), (q - .15, y0 + .15), (q - .15, y1 - .15), (p + .15, y1 - .15)]); sl = 1.5
        for sg in (-1, 1):
            for j in range(-12, 24):
                x = p + j * .52; L = bx.intersection(LineString([(x, y0), (x + sg * (y1 - y0) / sl, y1)]))
                if L.geom_type == 'LineString' and L.length > .1:
                    (u0, v0), (u1, v1) = L.coords; w.quad('lead', [(u0 - .035, v0, .205), (u0 + .035, v0, .205), (u1 + .035, v1, .205), (u1 - .035, v1, .205)])


# ---------------------------------------------------------------- the two-storey block
def topline(u):
    """The wall head on the fronts with gables."""
    return float(np.interp(u, *zip(*TOP))) - .3


def gable_front(m):
    f = Wall(m, 'z', 0, -1); v12, v23 = (G[0] + G[1]) / 2, (G[1] + G[2]) / 2; pk = GY - .25
    KS = [0, G[0], v12, G[1], v23, G[2], W]; f.face('plaster', [(0, PT - .6), (W, PT - .6)] + [(u, topline(u)) for u in KS[::-1]], 0)
    WH, y0, y1 = d['WH'], d['WB'] + .25, d['WT']
    f.box('timber', 0, W, BAND0, BAND1, 0, .15); f.box('timber', 0, W, BAND1, SILL, 0, .26); f.box('timber', 0, W, PT - .6, PT + .35, 0, .12)
    for i, g in enumerate(G):                                                  # windows, studs and heads in each bay
        casement(f, g - WH + .25, g + WH - .25, y0, y1, 3, op={0: (2,), 1: (1,), 2: (1,)}[i])
        lo, hi = [0, v12, v23][i], [v12, v23, W][i]; st = {lo, hi}
        for a, b in ((g + WH, hi), (lo, g - WH)):
            n = max(1, int(round((b - a) / 2.95))); xs = [a + (b - a) * k / n for k in range(n + 1)]
            for s in xs:
                f.box('timber', max(0, s - .3), min(W, s + .3), PT, BAND0, 0, .15); st.add(s)
            for p, q in zip(xs, xs[1:]):
                panel_head(f, p + .3, q - .3, 17.55, BAND0)
        for k in range(-3, 4):
            if 0 < g + k * 2.9 < W:
                diamond(f, g + k * 2.9, (BAND0 + BAND1) / 2)
        for k in (-2.5, -1.5, -.5, .5, 1.5, 2.5):                              # gable studs, fleurs between
            s = g + k * 2.9; t = topline(s) - .2
            if t > SILL + .4:
                f.box('timber', s - .27, s + .27, SILL, t, 0, .15)
        if i != 1:
            for k in (-1, 0, 1):
                fleur(f, g + k * 2.9, SILL)
    for s in (0, W):
        f.box('timber', s - .02 if s else 0, s if s else .4, PT, EY + 1.6, 0, .17)
    f.box('timber', G[1] - 8.75, G[1] + 8.75, 19.15, 21.15, .1, .5); f.box('sign', G[1] - 8.55, G[1] + 8.55, 19.35, 20.95, .1, .56)
    text(f, "Young Women's Christian Association.", G[1], 20.12, 1.15, .56, 'letter', wide=16.3, face='sans-serif', depth=.03)
    barge(f, TOP, GO)
    for a, b in ((.2, -GS + .4), (W - .2, W + GS - .4)):                        # corner braces under the eaves
        limb(m, 'timber', (a, EY - 1.4, -.3), (b, EY - .2, -GO + .5), .2, rough=.02, caps=False)


def end_wall(m, x, sg):
    w = Wall(m, 'x', x, sg); top = lambda v: min(JY, EY + KM * (min(v, D - v) + GO)) - .25      # noqa: E731
    w.face('plaster', [(0, PT - .6), (D, PT - .6), (D, top(D)), (D - VJ, top(VJ)), (VJ, top(VJ)), (0, top(0))], 0)
    w.box('timber', 0, D, BAND0, BAND1, 0, .15); w.box('timber', 0, D, BAND1, SILL, 0, .26); w.box('timber', 0, D, PT - .6, PT + .35, 0, .12)
    casement(w, 9.95, D - 9.95, 14.1, 18.2, 4, op=(2,))
    for a, b in ((.15, 9.6), (D - 9.6, D - .15)):
        xs = [a + (b - a) * k / 3 for k in range(4)]
        for s in xs:
            w.box('timber', max(0, s - .3), min(D, s + .3), PT, BAND0, 0, .15)
        for p, q in zip(xs, xs[1:]):
            panel_head(w, p + .3, q - .3, 17.55, BAND0)
    for k in range(-4, 5):
        diamond(w, C + k * 3.15, (BAND0 + BAND1) / 2)
    for s in (3.5, 7.2, 10.1, 13.75, D - 13.75, D - 10.1, D - 7.2, D - 3.5):
        w.box('timber', s - .24, s + .24, SILL, top(s) - .1, 0, .15)
    for s in (11.95, C, D - 11.95):
        fleur(w, s, SILL)
    w.box('timber', 13.6, D - 13.6, 22.3, 26.0, 0, .2)
    for k in range(9):
        y = 22.5 + k * .39; w.quad('barge', [(13.95, y, .30), (D - 13.95, y, .30), (D - 13.95, y + .3, .22), (13.95, y + .3, .22)])
    barge(w, [(-GO, EY), (VJ, JY), (D - VJ, JY), (D + GO, EY)], GS)


def block(m):
    gable_front(m); end_wall(m, 0, -1); end_wall(m, W, 1); b = Wall(m, 'z', D, 1)
    yb = EY + KM * GO - .25; b.face('plaster', [(0, PT - .6), (W, PT - .6), (W, yb), (0, yb)]); b.box('timber', 0, W, BAND0, yb, 0, .15); b.box('timber', 0, W, PT - .6, PT + .35, 0, .12)
    for g in G:
        casement(b, g - 4, g + 4, 14.1, 18.2, 3)
    for k in range(22):
        s = .3 + (W - .6) * k / 21
        if all(abs(s - g) > 4.4 for g in G):
            b.box('timber', s - .28, s + .28, PT, BAND0, 0, .15)
    # roof: the main hip-gable, cut back where the front gables cross it
    v12, v23 = (G[0] + G[1]) / 2, (G[1] + G[2]) / 2; zp = (GY - EY) / KM - GO; Y = lambda z: EY + KM * (z + GO)       # noqa: E731
    yv = [GY - KC[0] * (v12 - G[0]), GY - KC[2] * (G[2] - v23)]; zv = [(q - EY) / KM - GO for q in yv]; rs, rn = d['RS'], d['RN']
    roof(m, [(-GS, EY, -GO), (G[0], GY, zp), (v12, Y(zv[0]), zv[0]), (G[1], GY, zp), (v23, Y(zv[1]), zv[1]), (G[2], GY, zp), (W + GS, EY, -GO), (W + GS, JY, VJ), (rn, RY, C), (rs, RY, C), (-GS, JY, VJ)], (1, 0))
    roof(m, [(-GS, EY, D + GO), (W + GS, EY, D + GO), (W + GS, JY, D - VJ), (rn, RY, C), (rs, RY, C), (-GS, JY, D - VJ)], (1, 0))
    roof(m, [(-GS, JY, VJ), (-GS, JY, D - VJ), (rs, RY, C)], (0, 1)); roof(m, [(W + GS, JY, VJ), (W + GS, JY, D - VJ), (rn, RY, C)], (0, 1))
    E = [(-GS, EY, -GO), (v12, yv[0], zv[0]), (v23, yv[1], zv[1]), (W + GS, EY, -GO)]
    for i, g in enumerate(G):
        for e in (E[i], E[i + 1]):
            pts = [(e[0], e[1], -GO), (g, GY, -GO), (g, GY, zp)] + ([e] if e[2] > -GO + .1 else [])
            roof(m, pts, (0, 1), start=-GO + .5)
        m.box('seam', g - .12, g + .12, GY - .05, GY + .16, -GO, zp)
    m.box('seam', rs, rn, RY - .05, RY + .16, C - .13, C + .13)
    for a, c in (((-GS, JY, VJ), (rs, RY, C)), ((-GS, JY, D - VJ), (rs, RY, C)), ((W + GS, JY, VJ), (rn, RY, C)), ((W + GS, JY, D - VJ), (rn, RY, C))):
        m.cyl('seam', a, c, .12, seg=6, cap=None)
    # chimney by the north end, flagpole behind the middle gable's peak
    cx, cz = 59.9, d['CV']; bricks(m, cx - .95, cx + .95, EY + 5, 30.3, cz - .95, cz + .95); bricks(m, cx - 1.05, cx + 1.05, 30.3, 31.0, cz - 1.05, cz + 1.05)
    x, z = d['FU'], d['FVV']; m.cyl('pole', (x, GY - 3, z), (x, GY + 8, z), .3, seg=10, cap=None); m.cyl('pole', (x, GY + 8, z), (x, 45.4, z), .19, seg=8, cap=None); sphere(m, 'gold', (x, 45.7, z), .3, seg=8, rings=6)


# ---------------------------------------------------------------- the veranda
def porch(m):
    X0, X1, ZF, ZB, c = -PX, W + PX, -PX, D + PX, CH; q = PX - (PL - CH) - .6      # q: where the eave's chamfers meet the sides, past the walls
    e = [(-q, ZF), (X0, -q), (X0, D + q), (-q, ZB), (X1, ZB), (X1, -q), (W + q, ZF)]; P = lambda p: (p[0], PE, p[1])      # noqa: E731
    w = [(0, PT, 0), (0, PT, D), (W, PT, D), (W, PT, 0)]
    roof(m, [P(e[6]), P(e[0]), w[0], w[3]], (1, 0), 1.92, start=.4); roof(m, [P(e[0]), P(e[1]), w[0]], (1, -1), 1.92); roof(m, [P(e[1]), P(e[2]), w[1], w[0]], (0, 1), 1.92)
    roof(m, [P(e[2]), P(e[3]), w[1]], (1, 1), 1.92); roof(m, [P(e[3]), P(e[4]), w[2], w[1]], (1, 0), 1.92); roof(m, [P(e[4]), P(e[5]), w[3], w[2]], (0, 1), 1.92); roof(m, [P(e[5]), P(e[6]), w[3]], (1, 1), 1.92)
    for p, k in ((e[0], 0), (e[1], 0), (e[2], 1), (e[3], 1), (e[4], 2), (e[5], 3), (e[6], 3)):
        m.cyl('seam', P(p), w[k], .1, seg=6, cap=None)
    # floor and the bark-log base, which follows the slope down to the north
    edge = [(-c, -PL), (-PL, -c), (-PL, D + c - .4), (-c, Z1), (W + PL, Z1), (W + PL, -c), (W + c, -PL)]; o = .55; cen = np.array([W / 2, D / 2]); ed = [tuple(np.array(p) + np.sign(np.array(p) - cen) * o * .8) for p in edge]
    m.poly('deck', [(a, 0, b) for a, b in ed][::-1], two_sided=True)
    for i, (a, b) in enumerate(zip(ed, ed[1:] + ed[:1])):
        n = 7
        for k in range(n):
            y = -.42 - k * .82; L = math.dist(a, b); ax = (np.array(b) - a) / L
            if y < gy(*[(s + t) / 2 for s, t in zip(a, b)]) - 2.6:
                break
            limb(m, 'log' if k % 3 else 'bark', (*[a[0], y, a[1]],), (b[0], y, b[1]), .43, seg=8, rough=.05, seed=i * 9 + k)
    # posts with their forked braces, rails, plates, rafters, blinds
    seq = []
    def side(p, r, n): seq.extend([(np.array(p) + (np.array(r) - p) * k / n) for k in range(n)])
    side(edge[6], edge[0], 7); side(edge[0], edge[1], 1); side(edge[1], edge[2], 4); side(edge[2], edge[3], 1); i_se = len(seq); side(edge[3], (16.0, Z1), 2); i_k = len(seq); side((16.0, Z1), (54.0, Z1), 1); i_n = len(seq); side((54.0, Z1), edge[4], 2); side(edge[4], edge[5], 5); side(edge[5], edge[6], 1)
    CORNER = (0, 6, 7, 8, 11, 12, 13, 17, 18, 22, 23)
    yp = PT - PR * PL - .22                                                    # the plate's top
    for i, p in enumerate(seq):
        r = seq[(i + 1) % len(seq)]; L = np.linalg.norm(r - p); ax = (r - p) / L; bk = seq[i - 1]; ab = (bk - p) / np.linalg.norm(bk - p); kitchen = i == i_k
        limb(m, 'bark', (p[0], gy(*p) - .5, p[1]), (p[0], yp - .3, p[1]), .66, .54, seg=11, rough=.05, seed=100 + i); limb(m, 'bark2', (p[0], yp - .3, p[1]), (r[0], yp - .3, r[1]), .33, seg=8, seed=200 + i)
        for a in (ax, ab):
            limb(m, 'bark', (p[0], 5.0, p[1]), (p[0] + a[0] * 1.95, yp - .45, p[1] + a[1] * 1.95), .3, .26, seg=8, seed=300 + i)
        if kitchen:
            continue
        S = 23.4 <= r[0] < p[0] <= 33.6 and p[1] < 0                              # the bay with the steps
        two = not (i < 4 or i >= i_n)                                            # two rails round the dining side, one north of the steps
        if not S:
            Q = lambda s, y: (p[0] + ax[0] * s, y, p[1] + ax[1] * s)                 # noqa: E731
            limb(m, 'log', Q(.5, 2.95), Q(L - .5, 2.95), .21, seg=8, seed=400 + i)
            if two:
                limb(m, 'log', Q(.5, 2.2), Q(L - .5, 2.2), .2, seg=8, seed=500 + i)
            n = 6
            for k in range(1, n):
                limb(m, 'log', Q(L * k / n, 0), Q(L * k / n, 2.15 if two else 2.85), .14, seg=7, seed=600 + i * 9 + k)
        nr = np.array([-ax[1], ax[0]]); nr = nr if nr @ ((p + r) / 2 - cen) > 0 else -nr
        for s in (0, .5):                                                      # rafters: log ends show under the eave
            b = p + ax * L * s; ch = abs(ax[0]) > .1 and abs(ax[1]) > .1; k0 = 1.6 if ch or i in CORNER else 9.5; q0, q1 = b - nr * k0, b + nr * (.7 if ch else 1.55); Y = lambda t: PT - PR * (PL + t) - .5 - .25 * ch      # noqa: E731
            limb(m, 'bark2', (q0[0], Y(-k0), q0[1]), (q1[0], Y(1.55), q1[1]), .2, seg=7, seed=700 + i)
        if two and not i >= i_se:                                               # roll-up blinds in front of the dining tables
            b0, b1 = p + ax * .9 - nr * .55, r - ax * .9 - nr * .55; m.poly('blind', [(b0[0], 5.7, b0[1]), (b1[0], 5.7, b1[1]), (b1[0], 7.7, b1[1]), (b0[0], 7.7, b0[1])], two_sided=True); m.cyl('blind', (b0[0], 5.65, b0[1]), (b1[0], 5.65, b1[1]), .13, seg=8, cap=None)
    # steps with their log newels
    u0, u1 = 23.7, 33.0; zf = -PL - .5
    for k in range(5):
        y = -.62 * (k + 1); m.box('step', u0 - .3, u1 + .3, y - .13, y, zf - .95 * (k + 1) - .1, zf - .95 * k); m.box('board', u0 - .2, u1 + .2, y - .62, y - .13, zf - .95 * (k + 1) + .02, zf - .95 * k)
    for u in (u0, u1):
        limb(m, 'log', (u, -4.6, -15.5), (u, 1.25, -15.5), .36, seg=10, seed=int(u)); limb(m, 'log', (u, .9, -15.4), (u + (.1 if u < 30 else .15), 2.9, -PL), .2, seg=8, seed=int(u) + 1); limb(m, 'log', (u, -1.2, -13.8), (u, 1.7, -13.8), .14, seg=7, seed=int(u) + 2)
    # the dining room board
    s = Wall(m, 'z', -8.7, -1); s.box('sign', -9.9, -6.9, 5.9, 8.1, 0, .12); s.box('letter', -9.95, -6.85, 5.85, 5.95, 0, .14); s.box('letter', -9.95, -6.85, 8.05, 8.15, 0, .14)
    for t, y, h, wd in (('Y.W.C.A.', 7.65, .42, 1.7), ('DOMESTIC SCIENCE', 7.05, .34, 2.6), ('DINING ROOM.', 6.35, .42, 2.5)):
        text(s, t, -8.4, y, h, .12, 'letter', wide=wd, face='sans-serif', depth=.02)


def ground_floor(m):
    """Walls of upright-edged bark slabs behind the veranda; tall windows and doors (only those left of the steps are seen)."""
    F = {'f': Wall(m, 'z', 0, -1), 's': Wall(m, 'x', 0, -1), 'n': Wall(m, 'x', W, 1), 'b': Wall(m, 'z', D, 1)}
    for k, w in F.items():
        L = W if k in 'fb' else D; w.face('slab', [(0, 0), (L, 0), (L, PT - .6), (0, PT - .6)])
        for j in range(12):
            y = .02 + j * 1.08; w.quad('bark2', [(0, y, .02), (L, y, .02), (L, y + .5, .2), (0, y + .5, .2)]); w.quad('slab', [(0, y + .5, .2), (L, y + .5, .2), (L, y + 1.0, .02), (0, y + 1.0, .02)])

    def win(w, c, hw=1.6, y0=2.2, y1=7.4):
        w.box('barge', c - hw - .3, c + hw + .3, y0 - .3, y1 + .3, 0, .3); w.box('glass', c - hw, c + hw, y0, y1, 0, .33); w.box('barge', c - .1, c + .1, y0, y1, 0, .37)
        for k in (1, 2):
            y = y0 + (y1 - y0) * k / 3; w.box('barge', c - hw, c + hw, y - .06, y + .06, 0, .36)

    def door(w, c, hw=2.0):
        w.box('barge', c - hw - .35, c + hw + .35, 0, 7.7, 0, .3); w.box('door', c - hw, c + hw, 0, 7.3, 0, .34); w.box('barge', c - .06, c + .06, 0, 7.3, 0, .38)
        for a, b in ((c - hw + .3, c - .3), (c + .3, c + hw - .3)):
            w.box('glass', a, b, 3.1, 6.7, 0, .37)
    win(F['f'], 52.0, 2.6, 1.7, 7.5); door(F['f'], 43.0); win(F['f'], 35.4); win(F['f'], 22, 2.6); win(F['f'], 10, 2.6); door(F['s'], C); win(F['s'], 6.5); win(F['s'], D - 6.5); door(F['n'], C); win(F['n'], 6.5); win(F['n'], D - 6.5); win(F['b'], 8, 2.6)
    # kitchen under the back slope (Sanborn outline; openings assumed)
    for u0, u1, z1 in ((33.0, 54.0, 40.2), (16.0, 33.0, 46.2)):
        t = PT - PR * (min(z1, D + PX) - D) - .3
        for ax, c, sg, a, b in (('z', z1, 1, u0, u1), ('x', u0, -1, D, z1), ('x', u1, 1, D, z1)):
            w = Wall(m, ax, c, sg); w.face('board', [(a, -4.5), (b, -4.5), (b, t), (a, t if ax == 'z' else PT - .4)])
            if ax == 'z':
                win(w, (a + b) / 2, 1.6, 2.6, 6.4)
    # the yard's low board wall ("to be canvas roofed" on the Sanborn)
    for a, b in (((0, 45.6), (0, 74)), ((0, 74), (73, 74)), ((73, 74), (73, 45.6))):
        (x0, z0), (x1, z1) = a, b; m.box('board', min(x0, x1) - .1, max(x0, x1) + .1, -5, 3.3, min(z0, z1) - .1, max(z0, z1) + .1); m.box('barge', min(x0, x1) - .22, max(x0, x1) + .22, 3.3, 3.5, min(z0, z1) - .22, max(z0, z1) + .22)


def tables(m):
    rng = np.random.default_rng(5)

    def chair(x, z, a, rocker=False):
        ca, sa = math.cos(a), math.sin(a); T = lambda u, y, v: (x + u * ca - v * sa, y, z + u * sa + v * ca)      # noqa: E731
        for u in (-.7, .7):
            for v, h in ((-.65, 1.5), (.7, 3.5)):
                m.cyl('chair', T(u, 0, v), T(u, h, v * 1.08), .07, seg=5, cap=None)
        m.poly('chair', [T(-.75, 1.5, -.7), T(.75, 1.5, -.7), T(.75, 1.5, .75), T(-.75, 1.5, .75)], two_sided=True)
        for y in (2.1, 2.65, 3.2):
            m.poly('chair', [T(-.7, y, .74), T(.7, y, .74), T(.7, y + .28, .76), T(-.7, y + .28, .76)], two_sided=True)
    spots = [(u, -6.0) for u in (17.5, 9.0, .5)] + [(-6.3, v) for v in (4.5, 13, 21.5, 30)]
    for x, z in spots:
        m.box('cloth', x - 1.7, x + 1.7, 2.35, 2.45, z - 1.7, z + 1.7)
        for a in range(4):
            c, s = [(1, 0), (0, 1), (-1, 0), (0, -1)][a]; p = [(x + c * 1.7 - s * 1.7, z + s * 1.7 + c * 1.7), (x + c * 1.7 + s * 1.7, z + s * 1.7 - c * 1.7)]
            m.poly('cloth', [(p[0][0], 1.75, p[0][1]), (p[1][0], 1.75, p[1][1]), (p[1][0], 2.4, p[1][1]), (p[0][0], 2.4, p[0][1])], two_sided=True); m.cyl('chair', (x + (c - s) * 1.4, 0, z + (s + c) * 1.4), (x + (c - s) * 1.4, 2.35, z + (s + c) * 1.4), .09, seg=5, cap=None)
            chair(x + c * 2.7, z + s * 2.7, math.atan2(s, c) - math.pi / 2 + rng.normal() * .12)
    for u, z, a in ((38, -3.5, .2), (40.5, -3.2, -.2), (46.5, -4, .3), (50, -6, -.4), (55, -5, .5), (58, -7, .1)):
        chair(u, z, a)


# ---------------------------------------------------------------- the ground
SPOTS = [(-12.5, -14, -1.1), (-6, -13.4, -1.05), (3, -13.4, -1.25), (13, -13.4, -1.8), (23, -13.4, -2.7), (33, -14, -3.3), (43, -13.4, -4.2), (52, -13.4, -4.8), (61, -13.4, -5.2), (74, -12, -5.7), (74, 5, -5.6), (74, 25, -5.2), (74, 46, -4.8), (74, 75, -4.6),
         (-13, -6, -1.15), (-13, 14, -1.1), (-13, 33, -.95), (-12, 45, -1.0), (-2, 60, -1.2), (-2, 75, -1.2), (10, 5, -1.6), (10, 30, -1.6), (30, 5, -3.0), (30, 40, -2.6), (52, 5, -4.4), (52, 40, -4.0), (20, 60, -1.8), (45, 60, -3.2), (45, 75, -3.4), (15, 76, -1.7), (28, -19, -3.6), (0, -19, -1.4), (55, -19, -5.2)]


def gy(u, v):
    """Ground beside the porch, nearest spots."""
    q = np.array(SPOTS); k = 1 / ((q[:, 0] - u) ** 2 + (q[:, 1] - v) ** 2 + 1) ** 1.5; return float((q[:, 2] * k).sum() / k.sum())


def ground():
    P = lambda pts: [[round(c, 2) for c in plan.to_world(*p[:2])] + [round(FLOOR + h, 2) for h in p[2:]] for p in pts]      # noqa: E731
    return [{'ring': P([(-15, -21), (62, -21), (77, -14), (77, 77), (-5, 77), (-15, 48)]), 'spots': P(SPOTS), 'pins': [], 'feather_ft': 22}]


def build():
    m = Mesh(MATS); block(m); porch(m); ground_floor(m); tables(m); m.parts = {k: v for k, v in m.parts.items() if v[0]}; return m


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out' / 'ywca.glb', 0.0, 'ywca', 'ywca-model/build_ywca.py'))
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1], 'origin_note': "GLB origin = plan (u 0, v 0): the two-storey block's south-west corner, at the porch floor",
               'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2), 'glb_axes': 'GLB +X = plan u (along the west front, north), +Y up, +Z = plan v (toward the back, east). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y', 'spot_surfaces_2913': ground(), 'grade_ft': FLOOR,
               'grade_note': 'porch floor (city datum): 1902 survey round the porch against the ground seen in JWpic-000109, about 0.5 ft either way', 'heights_ft_above_grade': {'veranda_eave': round(PE, 2), 'gable_peaks': round(GY, 2), 'ridge': round(RY, 2), 'chimney': 31.0, 'flagpole': 46.0},
               'open_below_2913': [[plan.to_world(*q) for q in ((-1, 45), (74, 45), (74, 75), (-1, 75))]], 'roads_2913': [[[plan.to_world(*q) for q in ((0, 45.6), (73, 45.6), (73, 74), (0, 74))]]],      # the yard inside the low wall has ground (gravel assumed), not the Sanborn block
               'plan_source': 'Sanborn June 1905 sheet 1 (Y.W.C.A. Bldg)'}, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        review_ground(m, plan, FLOOR, ROOT / 'out' / 'placement.json', (-130, 170), (-130, 150)); write_glb(m, ROOT / 'out' / 'ywca_review.glb', 0.0, 'ywca', 'ywca-model/build_ywca.py')


if __name__ == '__main__':
    main()

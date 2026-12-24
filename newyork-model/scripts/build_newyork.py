"""Parametric model of the New York Building (expo feature 98, ground plan no. 17), fair-time.

Plan: the June 1905 Sanborn (scripts/plan.py). Heights and details: four camera-matched photos (scripts/camera_match.py ->
data/fitted_dims.json, heights above the main floor):
  MCL JWpic-000112               the west front and the terrace
  OHS ba020846 (Kiser)           the front and the south portico, from the south-west
  Portland Archives A2004-002.789  the north portico and the grand stair, from the north
  LoC stereo 2022654010          the north and east sides, from the Idaho Building's terrace

Assumed (no photo): the wing's south and east sides, the back wall south of it, everything indoors, colours.
Left out: the striped window awnings, the canopies over the terrace and the south garden, vines, people.
Ornament (the arms, the figures on the attic, the eagle) is simplified relief.

Frame (feet): x = plan u (along the front, north), y up from the main floor, z = plan v (to the back).
Writes ../out/newyork.glb, ../out/newyork_review.glb (with the ground, for the review page) and ../out/placement.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT.parent / 'scripts')]
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere, tube  # noqa: E402
import plan  # noqa: E402

d = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
FLOOR = round(d['F'], 1)                       # main floor, city datum: UO H00524 (corner-study/ny_fit.py); JWpic-000112 fits it as well
W, D, CM = plan.W, plan.D, plan.W / 2
CT, CO, AB, BL, RY, RH, TC = (d[k] for k in ('CT', 'CO', 'AB', 'BL', 'RY', 'RH', 'TC'))
TV, TE, T0, SU = -9.98, plan.TE, plan.T0, 97.2   # terrace: outer (west) and east faces, south end, north end of the upper level
TN, LF, LC = 110.0, -4.3, -1.46                # the lower walk and its landings: north face, floor, parapet cap
BG = -11.1                                     # the basement porch's floor
LOW = -24.0
AX, PR = 18.2, 11.9                            # the porticos' axis and half width (outer face of the entablature)
SC, NR, NC, NB = -1.5, 80.98, 81.8, 9.7        # south bow's centre; north square part's end, bow centre and radius
WV0, WV1 = 48.0, 68.8                          # the east wing

MATS = {
    'stucco': ([0.985, 0.965, 0.905, 1], 0.95), 'trim': ([1.0, 0.99, 0.955, 1], 0.8), 'relief': ([0.99, 0.975, 0.925, 1], 0.9),
    'panel': ([0.955, 0.935, 0.875, 1], 0.95), 'shade': ([0.70, 0.68, 0.62, 1], 0.95), 'sash': ([0.97, 0.96, 0.92, 1], 0.8), 'glass': ([0.13, 0.15, 0.17, 1], 0.25),
    'door': ([0.33, 0.30, 0.25, 1], 0.7), 'dark': ([0.09, 0.08, 0.07, 1], 0.9), 'curtain': ([0.80, 0.77, 0.69, 1], 0.95),
    'shingle': ([0.235, 0.22, 0.205, 1], 0.95), 'course': ([0.18, 0.17, 0.16, 1], 0.95), 'deck': ([0.55, 0.53, 0.48, 1], 0.95), 'brick': ([0.46, 0.25, 0.19, 1], 0.95),
    'paving': ([0.72, 0.68, 0.60, 1], 0.95), 'step': ([0.82, 0.79, 0.72, 1], 0.9), 'leaf': ([0.22, 0.34, 0.16, 1], 1.0), 'leaf2': ([0.31, 0.43, 0.21, 1], 1.0),
    'fir': ([0.13, 0.21, 0.13, 1], 1.0), 'fir2': ([0.17, 0.27, 0.16, 1], 1.0), 'trunk': ([0.28, 0.20, 0.14, 1], 1.0),
    'pole': ([0.94, 0.94, 0.91, 1], 0.6), 'staff': ([0.93, 0.92, 0.87, 1], 0.8), 'lamp': ([0.88, 0.88, 0.84, 1], 0.6), 'globe': ([0.99, 0.98, 0.92, 1], 0.3),
    'flag': ([0.70, 0.16, 0.18, 1], 0.9), 'flagw': ([0.93, 0.92, 0.88, 1], 0.9), 'flagb': ([0.18, 0.22, 0.45, 1], 0.9),
}


# ---------------------------------------------------------------- shapes
def arc(cx, cz, r, a0, a1, n):
    """Points on a circle; angle 0 = +x, 90 = +z."""
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def offset(path, o, closed):
    """The path moved o to its outside (outside = the right of travel for a path running +u along the front), mitred."""
    P = np.array(path, float); n = len(P); out = []
    for i in range(n):
        T = []
        for a, b in ((i - 1, i), (i, i + 1)):
            if closed or (0 <= a and b < n):
                t = P[b % n] - P[a % n]; t = t / np.linalg.norm(t); T.append(np.array([t[1], -t[0]]))
        N = sum(T); N = N / np.linalg.norm(N); out.append(P[i] + N * o / max(.35, float(N @ T[0])))
    return np.array(out)


def sweep(m, mat, path, prof, closed=False, ends=False):
    """Run a moulding profile [(out, y), ...] along a plan path."""
    R = [(offset(path, o, closed), y) for o, y in prof]; n = len(path)
    for (A, ya), (B, yb) in zip(R, R[1:]):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            q = [(A[i][0], ya, A[i][1]), (B[i][0], yb, B[i][1]), (B[j][0], yb, B[j][1]), (A[j][0], ya, A[j][1])]
            m.poly(mat, q, two_sided=True)
    if ends and not closed:
        for i in (0, -1):
            m.poly(mat, [(A[i][0], y, A[i][1]) for A, y in R], two_sided=True)


def slab(m, mat, ring, y, two=True):
    m.poly(mat, [(a, y, b) for a, b in ring], two_sided=two)


def lathe(m, mat, c, prof, seg=20):
    """A turned shape round the vertical through c = (x, y, z); prof [(radius, height)], smooth round, crisp up."""
    A = np.linspace(0, 2 * math.pi, seg, endpoint=False); C, S = np.cos(A), np.sin(A)
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        L = math.hypot(r1 - r0, h1 - h0) or 1; nr, ny = (h1 - h0) / L, (r0 - r1) / L
        pos = np.vstack([np.c_[c[0] + r * C, np.full(seg, c[1] + h), c[2] + r * S] for r, h in ((r0, h0), (r1, h1))])
        nrm = np.tile(np.c_[nr * C, np.full(seg, ny), nr * S], (2, 1)); I = []
        for i in range(seg):
            j = (i + 1) % seg; I += [i, seg + i, j, j, seg + i, seg + j]
        m.add(mat, pos, nrm, I)


def column(m, x, z, y0, y1, r, face=(0, -1), seg=20):
    """An Ionic column: base, swelling shaft, capital with its scrolls set square to `face`."""
    s = r / .75; f = np.array(face, float); f = f / np.linalg.norm(f); t = np.array([-f[1], f[0]])
    lathe(m, 'trim', (x, y0, z), [(0, .5 * s), (1.28 * r, .5 * s), (1.28 * r, 0)][::-1], seg)
    lathe(m, 'trim', (x, y0 + .3 * s, z), [(1.32 * r, 0), (1.38 * r, .14 * s), (1.32 * r, .28 * s), (1.13 * r, .32 * s), (1.10 * r, .46 * s), (1.2 * r, .52 * s), (1.22 * r, .62 * s), (1.15 * r, .72 * s), (r, .8 * s)], seg)
    h0, h1 = y0 + 1.1 * s, y1 - .95 * s; H = h1 - h0
    lathe(m, 'trim', (x, h0, z), [(r, 0), (r, H * .33), (r * .95, H * .66), (r * .84, H)], seg)
    lathe(m, 'trim', (x, h1, z), [(r * .84, 0), (r * .92, .08 * s), (r * .84, .16 * s), (r * .84, .3 * s), (r * 1.12, .55 * s), (0, .55 * s)], seg)
    c = np.array([x, z]); yv = y1 - .5 * s
    for a in (-1, 1):
        q = c + t * a * r * 1.02
        for b in (-1, 1):                                                    # scrolls front and back, joined by their bolster
            e = q + f * b * r * .98; m.cyl('trim', (q[0], yv, q[1]), (e[0], yv, e[1]), .34 * s, seg=10, cap='trim')
            e2 = e + f * b * .05; m.cyl('relief', (e[0], yv, e[1]), (e2[0], yv, e2[1]), .16 * s, seg=8, cap='relief')
    k = [c + t * a * r * 1.3 + f * b * r * 1.02 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    prism(m, 'trim', k, y1 - .28 * s, y1)


def prism(m, mat, ring, y0, y1, top=None):
    """A flat-topped solid on a plan ring."""
    ring = [tuple(p) for p in ring]
    m.poly(top or mat, [(a, y1, b) for a, b in ring], two_sided=True); m.poly(mat, [(a, y0, b) for a, b in ring], two_sided=True)
    for (a, b), (c, e) in zip(ring, ring[1:] + ring[:1]):
        m.poly(mat, [(a, y0, b), (a, y1, b), (c, y1, e), (c, y0, e)], two_sided=True)


class Wall:
    """A wall plane: axis 'z' faces -z (sign -1) or +z at z = c; axis 'x' faces -x or +x at x = c. s runs along it."""
    def __init__(self, m, axis, c, sign):
        self.m, self.axis, self.c, self.sign = m, axis, c, sign
        self.n = np.array([0, 0, sign]) if axis == 'z' else np.array([sign, 0, 0])

    def P(self, s, y, o):
        return (s, y, self.c + self.sign * o) if self.axis == 'z' else (self.c + self.sign * o, y, s)

    def face(self, mat, pts, o=0.0):
        p = [self.P(s, y, o) for s, y in pts]
        n = sum(np.cross(np.subtract(p[i], p[0]), np.subtract(p[i + 1], p[0])) for i in range(1, len(p) - 1))
        self.m.poly(mat, p if n @ self.n > 0 else p[::-1])

    def box(self, mat, s0, s1, y0, y1, o0, o1):
        a, b = sorted((self.c + self.sign * o0, self.c + self.sign * o1))
        self.m.box(mat, s0, s1, y0, y1, a, b) if self.axis == 'z' else self.m.box(mat, a, b, y0, y1, s0, s1)

    def solid(self, mat, pts, o0, o1):
        """A polygon of (s, y) standing out from o0 to o1."""
        self.face(mat, pts, o1)
        for (a, b), (c, e) in zip(pts, pts[1:] + pts[:1]):
            self.m.poly(mat, [self.P(a, b, o0), self.P(c, e, o0), self.P(c, e, o1), self.P(a, b, o1)], two_sided=True)

    def col(self, s, y0, y1, r, o):
        x, _, z = self.P(s, 0, o); column(self.m, x, z, y0, y1, r, (self.n[0], self.n[2]), seg=14)


def panel(w, a, b, y0, y1, t=.16):
    """A sunk panel's raised moulding (JWpic-000112, ba020846)."""
    w.box('panel', a, b, y0, y1, 0, .03)
    w.box('stucco', a, b, y0, y0 + t, 0, .12); w.box('stucco', a, b, y1 - t, y1, 0, .12); w.box('stucco', a, a + t, y0, y1, 0, .12); w.box('stucco', b - t, b, y0, y1, 0, .12)


def sash(w, a, b, y0, y1, nx=4, ny=6, frame=.22, mid=True, mat='sash', o=0.0, blind=True):
    """A window with glazing bars; mid = a meeting rail."""
    w.box(mat, a, b, y0, y1, o, o + .08); w.box('glass', a + frame, b - frame, y0 + frame, y1 - frame, o, o + .11)
    if blind:
        w.box('curtain', a + frame + .05, b - frame - .05, y1 - frame - (y1 - y0) * .22, y1 - frame, o, o + .125)
    L, H = b - a - 2 * frame, y1 - y0 - 2 * frame
    for k in range(1, nx):
        s = a + frame + L * k / nx; w.box(mat, s - .03, s + .03, y0 + frame, y1 - frame, o, o + .15)
    for k in range(1, ny):
        y = y0 + frame + H * k / ny; h = .09 if mid and k * 2 == ny else .03; w.box(mat, a + frame, b - frame, y - h, y + h, o, o + .15)


def blob(w, s, y, r, o=.05, mat='relief', seg=8):
    sphere(w.m, mat, w.P(s, y, o), r, seg=seg, rings=5)


def arms(w, s, y, h, seed=1):
    """The state arms in low relief: a shield between two standing supporters, an eagle over, a ribbon under."""
    k = h / 3.4
    w.solid('relief', [(s - .55 * k, y + .75 * k), (s + .55 * k, y + .75 * k), (s + .55 * k, y - .1 * k), (s, y - .75 * k), (s - .55 * k, y - .1 * k)], 0, .22)
    blob(w, s, y + .1 * k, .3 * k, .16); blob(w, s, y + 1.05 * k, .26 * k); blob(w, s, y + 1.35 * k, .14 * k)
    for g in (-1, 1):
        w.solid('relief', [(s + g * .15 * k, y + 1.0 * k), (s + g * .95 * k, y + 1.5 * k), (s + g * .75 * k, y + 1.05 * k), (s + g * .2 * k, y + .85 * k)], 0, .16)
        x = s + g * 1.0 * k
        for q, r in ((.95, .17), (.6, .24), (.25, .23), (-.15, .22), (-.55, .2), (-.9, .16)):
            blob(w, x + g * .05 * k * (1 - q), y + q * k, r * k, .1)
        blob(w, x + g * .3 * k, y + .45 * k, .13 * k, .1); blob(w, x + g * .36 * k, y + .15 * k, .1 * k, .1)
        for j in range(5):
            blob(w, s + g * (.2 + .32 * j) * k, y - (1.2 + .12 * math.sin(j * 1.7)) * k, .14 * k, .04)


def word(w, text, s, y, h, o, mat='trim', depth=.12, dirn=-1, face='serif'):
    """Raised capitals centred at s; dirn = the way they read along the wall's s."""
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    from shapely.geometry import Polygon
    import shapely
    g = Polygon()
    for r in sorted((Polygon(p).buffer(0) for p in TextPath((0, 0), text, size=100, prop=FontProperties(family=face, weight='bold')).to_polygons() if len(p) > 3), key=lambda r: -r.area):
        g = g.symmetric_difference(r)
    x0, y0, x1, y1 = g.bounds; k = h / (y1 - y0); M = lambda x, q: (s + dirn * (x - (x0 + x1) / 2) * k, y - h / 2 + (q - y0) * k)   # noqa: E731
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        w.face(mat, [M(*p) for p in list(t.exterior.coords)[:3]], o + depth)
    for p in getattr(g, 'geoms', [g]):
        for r in [p.exterior, *p.interiors]:
            c = [M(*q) for q in r.coords]
            for a, b in zip(c, c[1:]):
                w.m.poly(mat, [w.P(*a, o), w.P(*b, o), w.P(*b, o + depth), w.P(*a, o + depth)], two_sided=True)


class Bow(Wall):
    """A cylinder's face as a wall: s runs round it in feet from the axis point facing `ang` (deg; 0 = +x, 90 = +z)."""
    def __init__(self, m, cx, cz, r, ang):
        self.m, self.cx, self.cz, self.r, self.a = m, cx, cz, r, math.radians(ang); self.n = np.array([math.cos(self.a), 0, math.sin(self.a)])

    def P(self, s, y, o):
        a = self.a + s / self.r; return (self.cx + (self.r + o) * math.cos(a), y, self.cz + (self.r + o) * math.sin(a))


# ---------------------------------------------------------------- outlines (all run +u along the front, then round)
def s_bow(r, n=26):
    """The south portico's edge from the back wall round to the front, half width r."""
    return [(0, AX + r)] + arc(SC, AX, r, 90, 270, n) + [(0, AX - r)]


def n_bow(o=0.0, n=20):
    """The north portico's edge from the front round to the back; o = how far outside the entablature's face."""
    p = [(W, AX - PR), (NR, AX - PR), (NR, AX - NB + 1.1)]; a = math.degrees(math.acos((NR - NC) / NB)) if abs(NR - NC) < NB else 90
    q = arc(NC, AX, NB, -a, a, n); p = p[:2] + q + [(NR, AX + PR), (W, AX + PR)]
    return p if not o else [tuple(c) for c in offset(p, o, False)]


BAY = [(44.0, D), (44.0, 48.0), (28.5, 48.0), (28.5, D)]              # the two-storey bay toward the wing (the stereo)
OUTLINE = [(0, 0), (W, 0)] + n_bow() + [(W, D)] + BAY + [(0, D)] + s_bow(PR)


def wing(o=0.0, n=16):
    """The east wing with its rounded ends."""
    r = (WV1 - WV0) / 2 + o; c = (WV0 + WV1) / 2; k = .62                        # the ends are flatter than a half circle (Sanborn)
    N = [(52.6 + (6.9 + o) * math.cos(math.radians(a)), c + r * math.sin(math.radians(a))) for a in np.linspace(-90, 90, n)]
    S = [(20.4 - (6.9 + o) * math.cos(math.radians(a)), c + r * math.sin(math.radians(a))) for a in np.linspace(90, -90, n)]
    return N + S


# ---------------------------------------------------------------- parts
def cornice(m, path, closed, top=CT, foot=AB, out=CO, dent=True, frieze='stucco'):
    """The main entablature: architrave, plain frieze, dentils, a deep corona and gutter mould."""
    h = top - foot; Y = lambda t: foot + h * t                                # noqa: E731
    sweep(m, 'trim', path, [(0, Y(0)), (.14, Y(0)), (.14, Y(.13)), (.2, Y(.15)), (.2, Y(.22)), (.03, Y(.24))], closed)
    sweep(m, frieze, path, [(.03, Y(.24)), (.03, Y(.60))], closed)
    sweep(m, 'trim', path, [(.03, Y(.60)), (.22, Y(.63)), (.22, Y(.74)), (.42, Y(.76)), (out * .8, Y(.78)), (out * .8, Y(.88)), (out * .88, Y(.9)), (out, Y(.98)), (out, Y(1)), (-.6, Y(1))], closed)
    if dent:
        P = offset(path, .22, closed); n = len(P); pitch = .62
        for i in range(n if closed else n - 1):
            a, b = P[i], P[(i + 1) % n]; L = np.linalg.norm(b - a); t = (b - a) / L; q = np.array([t[1], -t[0]])
            for k in range(max(1, round(L / pitch))):
                c = a + t * (k + .5) * L / max(1, round(L / pitch)); w2 = .17
                prism4(m, 'trim', c - t * w2, c + t * w2, q * .26, Y(.64), Y(.75))


def prism4(m, mat, a, b, o, y0, y1):
    """A small block against a face: front, underside and cheeks."""
    c, e = a + o, b + o; P = lambda p, y: (p[0], y, p[1])                      # noqa: E731
    m.poly(mat, [P(c, y0), P(c, y1), P(e, y1), P(e, y0)], two_sided=True); m.poly(mat, [P(a, y0), P(c, y0), P(e, y0), P(b, y0)], two_sided=True)
    m.poly(mat, [P(a, y0), P(a, y1), P(c, y1), P(c, y0)], two_sided=True); m.poly(mat, [P(b, y0), P(b, y1), P(e, y1), P(e, y0)], two_sided=True)


def french(w, c, half, y0, y1, seed=0, leaf='door'):
    """A French window between engaged Ionic columns under a broken pediment with the arms in it (112, ba020846)."""
    w.box(leaf, c - half, c + half, y0, y1, 0, .1)
    for g in (-1, 1):
        a, b = sorted((c + g * .06, c + g * (half - .12))); sash(w, a, b, y0 + .1, y1 - .1, 2, 7, .2, mid=False, mat=leaf, o=.04, blind=False)
    w.box('trim', c - half - 1.5, c + half + 1.5, y0 - .3, y0, 0, .75)
    for g in (-1, 1):
        a, b = sorted((c + g * half, c + g * (half + .35))); w.box('trim', a, b, y0, y1 + .35, 0, .3)
        w.col(c + g * (half + .85), y0, y1 + .5, .42, .28)
        a, b = sorted((c + g * (half + .3), c + g * (half + 1.45))); w.box('trim', a, b, y1 + .5, y1 + 1.25, 0, .85)
        w.box('trim', *sorted((c + g * (half + .15), c + g * (half + 1.8))), y1 + 1.25, y1 + 1.5, 0, 1.15)
        e = y1 + 1.5; ap = y1 + 3.35; s0, s1 = c + g * (half + 1.95), c + g * .55; t = .34            # the raking pieces stop short of the middle
        w.solid('trim', [(s0, e), (s1, ap - .4), (s1, ap - .4 + t), (s0, e + t)], 0, 1.15)
    w.box('trim', c - half - .3, c + half + .3, y1, y1 + .5, 0, .25)
    w.solid('stucco', [(c - half - 1.6, y1 + 1.5), (c + half + 1.6, y1 + 1.5), (c, y1 + 3.2)], 0, .25)
    arms(w, c, y1 + 1.85, 2.9, seed)


def entrance(m, w):
    """The Palladian doorway: an arch over the middle between two screens of paired columns, the eagle on its keystone (112, ba020846)."""
    R, ys, ye = 3.1, 8.95, 7.25
    ring = [(CM + R * math.cos(math.radians(a)), ys + R * math.sin(math.radians(a))) for a in range(0, 181, 9)]
    w.face('dark', [(CM - R, 0)] + [(CM + R, 0)] + ring, .06)
    w.box('door', CM - R, CM + R, 8.2, 8.5, 0, .2)
    for g in (-1, 1):                                                         # the inner doors standing back in the arch
        a, b = sorted((CM + g * .1, CM + g * 2.7)); sash(w, a, b, .1, 8.2, 2, 6, .3, mid=False, mat='door', o=.04, blind=False)
    for k in range(1, 6):
        a = math.radians(180 * k / 6); w.solid('door', [(CM + .05, ys), (CM - .05, ys), (CM + R * math.cos(a) - .05, ys + R * math.sin(a)), (CM + R * math.cos(a) + .05, ys + R * math.sin(a))], .06, .12)
    for (a, b), (c, e) in zip(ring, ring[1:]):
        f = lambda x, y, r: (CM + (x - CM) * r / R, ys + (y - ys) * r / R)     # noqa: E731
        w.solid('trim', [(a, b), (c, e), f(c, e, R + .62), f(a, b, R + .62)], 0, .35)
        w.solid('trim', [f(a, b, R + .45), f(c, e, R + .45), f(c, e, R + .7), f(a, b, R + .7)], 0, .5)
    w.solid('trim', [(CM - .35, ys + R - .1), (CM + .35, ys + R - .1), (CM + .5, ys + R + 1.0), (CM - .5, ys + R + 1.0)], 0, .7)
    for q, r in ((1.25, .3), (1.65, .2)):
        blob(w, CM, ys + R + q, r, .55)
    for g in (-1, 1):
        w.solid('relief', [(CM + g * .15, ys + R + 1.2), (CM + g * 1.35, ys + R + 1.85), (CM + g * 1.2, ys + R + 1.35), (CM + g * .3, ys + R + .85)], .1, .6)
        s0, s1 = CM + g * R, CM + g * 10.4; a, b = sorted((s0, s1))
        w.box('dark', a + .3, b - .3, 0, ye, 0, .06); p, q = sorted((CM + g * 6.0, CM + g * 9.0)); sash(w, p, q, .1, ye - .1, 3, 6, .3, mid=False, mat='door', o=.02, blind=False)
        w.box('trim', a, b, ye, ye + .55, 0, .95); w.box('stucco', a, b, ye + .55, ye + 1.15, 0, .9); w.box('trim', a - .15, b + .15, ye + 1.15, ye + 1.35, 0, 1.2); w.box('trim', a - .3, b + .3, ye + 1.35, ye + 1.62, 0, 1.5)
        for k in range(int((b - a) / .5)):
            w.box('trim', a + .1 + k * .5, a + .35 + k * .5, ye + .95, ye + 1.15, .9, 1.1)
        for e in (3.75, 5.15, 8.7, 9.9):
            w.col(CM + g * e, 0, ye, .42, .42)
        arms(w, CM + g * 6.35, 11.5, 3.3, 3); a, b = sorted((CM + g * 4.7, CM + g * 8.0))
        for y in (9.5, 13.5):
            w.box('stucco', a, b, y, y + .12, 0, .1)
        a, b = sorted((CM + g * 11.05, CM + g * 12.35)); w.box('trim', a - .15, b + .15, 3.0, 7.2, 0, .1); sash(w, a, b, 3.2, 7.0, 2, 4, .15)


def front(m):
    w = Wall(m, 'z', 0, -1); UT, UB, GT, GB = d['UT'], d['UB'], d['GT'], d['GB']
    w.box('stucco', 0, W, LOW + 12, CT - .5, -.5, 0)
    for g in (-1, 1):
        for n in '123':
            a, b = sorted((CM + g * d[f'U{n}A'], CM + g * d[f'U{n}B'])); w.box('trim', a - .14, b + .14, UB - .1, UT + .14, 0, .07); sash(w, a, b, UB, UT, 4, 6)
        for a, b, arm in ((9.75, 14.95, 1), (20.0, 25.5, 0), (30.7, 35.3, 0)):
            a, b = sorted((CM + g * a, CM + g * b)); panel(w, a, b, 15.75, 20.4)
            if arm:
                arms(w, (a + b) / 2, 18.0, 3.3, 5)
        for n in '12':
            c = CM + g * (d[f'G{n}A'] + d[f'G{n}B']) / 2; french(w, c, (d[f'G{n}B'] - d[f'G{n}A']) / 2, GB, GT, int(n))
    # the loggia over the door: three lights behind four small columns
    w.box('dark', CM - 3.9, CM + 3.9, 15.3, 20.9, 0, .05)
    for k in range(3):
        s = CM - 3.45 + k * 2.4; sash(w, s, s + 2.1, 15.4, 20.6, 2, 4, .2, o=.03)
    for k in range(4):
        w.col(CM - 3.75 + 2.5 * k, 15.35, 21.0, .32, .3)
    entrance(m, w)
    # attic: a panel wall with the state's name between figures, the arms group and the staff on top
    a, b, y0, y1, o = CM - d['AH'], CM + d['AH'], CT - .1, d['AT'], .2
    w.box('stucco', a, b, y0, y1, -3.0, o - .15); w.box('trim', a - .15, b + .15, y1 - .3, y1, -3.1, o + .1); w.box('trim', a - .1, b + .1, y0, y0 + .4, -3.1, o + .05)
    for g in (-1, 1):
        p, q = sorted((CM + g * 9.0, CM + g * 14.2)); panel(w := Wall(m, 'z', -.05, -1), p, q, y0 + .75, y1 - .6)
        w.box('trim', *sorted((CM + g * 8.4, CM + g * 9.0)), y0, y1 + .1, 0, .45)
    word(w, 'NEW YORK', CM, y0 + 1.75, 1.45, .05, 'trim', .22)
    w.box('stucco', CM - 8.4, CM + 8.4, y0, y1 - .3, -.5, .03)
    for g in (-1, 1):                                                        # reclining figures at either end of the name
        for t in range(16):
            blob(w, CM + g * (5.35 + t * .17), y0 + .85 + 1.6 * (1 - t / 16) + .2 * math.sin(t * 1.3), .36 - .008 * t, -.02)
        blob(w, CM + g * 5.25, y0 + 2.95, .28, .05)
    statue_group(m, CM, y1, -1.0)


def draped(m, x, y, z, h, lean=0.0):
    """A standing draped figure, simplified."""
    k = h / 4.0
    lathe(m, 'relief', (x, y, z), [(.62 * k, 0), (.55 * k, .5 * k), (.46 * k, 1.5 * k), (.44 * k, 2.1 * k), (.36 * k, 2.45 * k), (.45 * k, 2.95 * k), (.40 * k, 3.2 * k), (.13 * k, 3.35 * k), (.12 * k, 3.5 * k)], 12)
    sphere(m, 'relief', (x + lean * .1, y + 3.72 * k, z), .25 * k, seg=10, rings=7)
    tube(m, 'relief', [(x, y + 3.0 * k, z - .1), (x + lean * .55 * k, y + 2.7 * k, z - .3 * k), (x + lean * .95 * k, y + 3.1 * k, z - .25 * k)], .13 * k, seg=6)


def statue_group(m, x, y, z):
    """On the attic: the arms on an oval shield between Liberty and Justice, an eagle with spread wings above (112, UO b228 Z00398)."""
    m.box('trim', x - 2.6, x + 2.6, y, y + .35, z - .8, z + .8); y += .35; n = 24
    for r0, dz in ((1.0, .32), (.8, .42)):
        E = [(x + r0 * .95 * math.cos(2 * math.pi * k / n), y + 1.45 + r0 * 1.35 * math.sin(2 * math.pi * k / n)) for k in range(n)]
        m.prism('relief', E, 'z', z - dz, z + dz)
    draped(m, x - 1.75, y, z, 3.6, 1); draped(m, x + 1.75, y, z, 3.6, -1)
    sphere(m, 'relief', (x, y + 3.15, z), .42, seg=10, rings=7); sphere(m, 'relief', (x + .12, y + 3.7, z - .1), .2, seg=8, rings=5)
    for g in (-1, 1):
        for t in (0, 1, 2):
            W2 = [(x + g * .2, y + 2.9 - .1 * t), (x + g * (1.0 - .15 * t), y + 3.75 - .3 * t), (x + g * (1.75 - .3 * t), y + 3.95 - .45 * t), (x + g * (1.35 - .25 * t), y + 3.3 - .3 * t), (x + g * .3, y + 2.65 - .1 * t)]
            m.prism('relief', W2, 'z', z - .1 - .07 * t, z + .1 + .07 * t)


def end_wall(m, x, s):
    """An end of the block behind its portico: a pedimented door, a door to the balcony over it, a window either side (ba020846)."""
    w = Wall(m, 'x', x, s); w.box('stucco', 0, D, LOW + 12, CT - .5, -.5, 0)
    for a, b in ((.7, AX - PR - .6), (AX + PR + .6, D - .7)):
        panel(w, a, b, 15.75, 20.6)
    french(w, AX, 2.7, .3, 8.1, 7, 'sash')
    w.box('trim', AX - 2.0, AX + 2.0, 12.0, 20.6, 0, .18); sash(w, AX - 1.7, AX + 1.7, 12.05, 20.3, 2, 6, .25, mid=False, mat='door', o=.1, blind=False)
    for c in (AX - 8.0, AX + 8.0):
        w.box('trim', c - 1.6, c + 1.6, 14.5, 20.3, 0, .07); sash(w, c - 1.45, c + 1.45, 14.7, 20.1, 4, 6)
        w.box('trim', c - 1.6, c + 1.6, 1.9, 8.2, 0, .07); sash(w, c - 1.45, c + 1.45, 2.1, 8.0, 4, 6)




def portico(m, north):
    """A two-storey bowed portico: Ionic columns in pairs, a balcony hung between them, the name on the frieze."""
    top = AB
    if north:
        ring = n_bow(); inner = n_bow(-1.5); pts = [(80.15, AX - 11.1, (0, -1)), (79.2, AX - 8.5, (0, -1))]
        pts += [(NC + 8.85 * math.cos(math.radians(a)), AX + 8.85 * math.sin(math.radians(a)), None) for a in (-74, -42, -23)]
        half = (W + .1, AX - 11.1); c0 = (NC, AX); foot = 0.0
    else:
        ring = s_bow(PR); inner = s_bow(PR - 1.5); c0 = (SC, AX); foot = .55; half = (-.1, AX - 11.1)
        pts = [(SC + 11.1 * math.cos(math.radians(a)), AX + 11.1 * math.sin(math.radians(a)), None) for a in (268, 253, 212, 198)]
    for x, z, f in pts + [(*half, (0, -1))]:
        for zz, g in ((z, 1), (2 * AX - z, -1)):
            fc = (f[0], f[1] * g) if f else (x - c0[0], (zz - c0[1])); column(m, x, zz, foot, top, .75, fc)
    # floor and roof, soffit
    solid = [(W if north else 0, AX - PR), *ring[1:-1], (W if north else 0, AX + PR)] if north else ring
    slab(m, 'panel', solid, AB + .02); slab(m, 'deck', solid, CT - .25)
    sweep(m, 'trim', inner, [(0, AB), (0, AB + .6)], False)
    # balcony: slab with a dentilled edge, picket rail, passing behind the columns
    bal = n_bow(-1.55) if north else s_bow(PR - 1.55)
    slab(m, 'panel', bal, 10.9); slab(m, 'deck', bal, 12.0)
    sweep(m, 'trim', bal, [(-.4, 10.9), (.05, 10.9), (.05, 11.4), (.2, 11.45), (.2, 11.65), (.45, 11.72), (.5, 12.0), (-.3, 12.02)], False)
    pickets(m, bal, 12.0, 15.2, .1)
    word(Bow(m, c0[0], AX, (NB if north else PR) + .03, 0 if north else 180), 'NEW YORK', 0, AB + (CT - AB) * .42, .95, 0, 'relief', .14)
    b = Bow(m, c0[0], AX, (NB if north else PR) + .03, 0 if north else 180)
    for y in (AB + (CT - AB) * .20, AB + (CT - AB) * .60):
        for k in range(12):
            s0 = -3.9 + k * .65; b.solid('trim', [(s0, y), (s0 + .65, y), (s0 + .65, y + .1), (s0, y + .1)], 0, .16)


def pickets(m, path, y0, y1, o=0.0, pitch=.42, mat='trim'):
    """A square-picket balustrade along a path."""
    P = offset(path, o, False)
    for lo, hi, w in ((y1 - .22, y1, .16), (y0 + .22, y0 + .4, .1)):
        sweep(m, mat, path, [(o - w, lo), (o + w, lo), (o + w, hi), (o - w, hi), (o - w, lo)], False)
    for a, b in zip(P, P[1:]):
        L = np.linalg.norm(b - a); n = max(1, round(L / pitch)); t = (b - a) / L; q = np.array([t[1], -t[0]]) * .1
        for k in range(n):
            c = a + (b - a) * (k + .5) / n; prism4(m, mat, c - t * .075 - q / 2, c + t * .075 - q / 2, q, y0 + .4, y1 - .22)


def south_steps(m):
    """The south portico's floor and its five curved steps down to the lawn; plinths under the column pairs (ba020846)."""
    slab(m, 'paving', s_bow(PR + .35), .3); sweep(m, 'step', s_bow(PR + .35), [(0, -.55), (0, .3)], False)
    for k in range(5):
        r0, r1, y = PR + .35 + 1.15 * k, PR + .35 + 1.15 * (k + 1), .3 - .85 * (k + 1)
        A, B = arc(SC, AX, r0, 90, 270, 36), arc(SC, AX, r1, 90, 270, 36); A, B = [(0, A[0][1])] + A + [(0, A[-1][1])], [(0, B[0][1])] + B + [(0, B[-1][1])]
        for i in range(len(A) - 1):
            m.poly('step', [(A[i][0], y, A[i][1]), (A[i + 1][0], y, A[i + 1][1]), (B[i + 1][0], y, B[i + 1][1]), (B[i][0], y, B[i][1])], two_sided=True)
        sweep(m, 'step', B, [(0, y - (.87 if k < 4 else 2.5)), (0, y - .2), (.08, y - .2), (.08, y), (0, y)], False)
    for g in (-1, 1):
        for a0, a1 in ((192, 218), (247, 272)):
            q = arc(SC, AX, PR + .3, a0, a1, 5) + arc(SC, AX, PR - 2.0, a1, a0, 5); prism(m, 'trim', [(x, z if g > 0 else 2 * AX - z) for x, z in q], .3, .57)


def roofs(m):
    """The hipped roof with its beaded hips, the little gabled roofs over the portico doors, the chimney and two vents."""
    c = CO - .25; y0 = CT - .05; e = [(-c, -c), (W + c, -c), (W + c, D + c), (-c, D + c)]; r = [(CM - RH, D / 2), (CM + RH, D / 2)]
    P = lambda p, y: (p[0], y, p[1])                                          # noqa: E731
    for q in ([P(e[0], y0), P(r[0], RY), P(r[1], RY), P(e[1], y0)], [P(e[2], y0), P(r[1], RY), P(r[0], RY), P(e[3], y0)], [P(e[1], y0), P(r[1], RY), P(e[2], y0)], [P(e[3], y0), P(r[0], RY), P(e[0], y0)]):
        m.poly('shingle', q, two_sided=True); q = np.array(q); up = q[:, 1] > y0 + 1
        A, B = q[~up], q[up]; B = B if len(B) == 2 else np.array([B[0], B[0]]); n = np.cross(q[1] - q[0], q[2] - q[0]); n = n / np.linalg.norm(n); n = n if n[1] > 0 else -n
        if np.linalg.norm(A[0] - B[0]) > np.linalg.norm(A[0] - B[1]):
            B = B[::-1]
        for k in range(1, 16):
            a, b = (A[0] + (B[0] - A[0]) * t for t in (k / 16, k / 16 + .012)); f, g = (A[1] + (B[1] - A[1]) * t for t in (k / 16, k / 16 + .012)); m.poly('course', [a + n * .04, f + n * .04, g + n * .04, b + n * .04], two_sided=True)
    for a, b in ((e[0], r[0]), (e[1], r[1]), (e[2], r[1]), (e[3], r[0])):      # white beads up the hips
        a, b = np.array(P(a, y0)), np.array(P(b, RY)); m.cyl('trim', a, b, .16, seg=6, cap='trim')
        for k in range(1, 30):
            sphere(m, 'trim', a + (b - a) * k / 30 + [0, .22, 0], .2, seg=6, rings=4)
    m.cyl('trim', P(r[0], RY + .05), P(r[1], RY + .05), .16, seg=6, cap='trim')
    slope = (RY - y0) / (CM + c - RH)
    for s, x in ((-1, 0.0), (1, W)):                                         # the gabled hoods
        y1, y2, h = 27.1, 28.75, 2.2; back = lambda y: x - s * ((y - y0) / slope - c)       # noqa: E731
        for g in (-1, 1):
            m.poly('shingle', [(x + s * .5, y2, AX), (back(y2), y2, AX), (back(y1), y1, AX + g * h), (x + s * .5, y1, AX + g * h)], two_sided=True)
            m.poly('trim', [(x + s * .5, y2, AX), (x + s * .5, y1, AX + g * h), (x + s * .5, y1 - .4, AX + g * h), (x + s * .5, y2 - .5, AX)], two_sided=True)
            m.poly('stucco', [(x, CT - .3, AX + g * (h - .4)), (x, y1 + .1, AX + g * (h - .4)), (back(y1), y1 + .1, AX + g * (h - .4)), (back(y1), CT - .3, AX + g * (h - .4))], two_sided=True)
        m.poly('stucco', [(x, CT - .3, AX - h + .4), (x, CT - .3, AX + h - .4), (x, y1, AX + h - .4), (x, y2 - .3, AX), (x, y1, AX - h + .4)], two_sided=True)
        m.box('trim', *sorted((x, x + s * .5)), y1 - .4, y1 - .1, AX - h, AX + h)
    m.box('brick', 57.8, 61.0, 24.0, 34.0, 32.4, 34.8); m.box('brick', 57.6, 61.2, 32.8, 33.4, 32.2, 35.0)      # behind the attic in 112
    for x in (58.7, 60.1):
        m.cyl('brick', (x, 34, 33.6), (x, 34.9, 33.6), .42, seg=10, cap='dark')
    for x in (37.6, 39.4):
        m.cyl('trim', (x, 31, 20.0), (x, 35.5, 20.0), .28, seg=8, cap='trim'); m.cyl('trim', (x, 35.6, 20.0), (x, 35.9, 20.0), .5, seg=8, cap='trim')
    slab(m, 'deck', [(28.0, D - 2), (44.5, D - 2), (44.5, 48.5), (28.0, 48.5)], CT - .06)


def back(m):
    """The east side: upper windows, the bay and the rounded one-storey wing with its picketed roof (the stereo; its far side assumed)."""
    w = Wall(m, 'z', D, 1); w.box('stucco', 0, W, LOW + 12, CT - .5, -.5, 0)
    for a in (48.9, 60.9, 24.0 - 5.8, 12.0 - 5.8):                            # the two north of the bay measured, the south ones mirrored
        w.box('trim', a - .1, a + 4.0, 14.9, 20.7, 0, .07); sash(w, a, a + 3.9, 15.0, 20.5, 4, 6)
    for a, b in ((65.8, W - .6), (.6, 5.6)):
        panel(w, a, b, 15.75, 20.6)
    for a in (48.5, 61.5, 14.5, 4.0):
        w.box('trim', a - .15, a + 4.15, 1.2, 8.35, 0, .07); sash(w, a, a + 4.0, 1.4, 8.2, 4, 6)
    w = Wall(m, 'x', 44.0, 1); w.box('stucco', D, WV0 + .5, LOW + 12, CT - .5, -.5, 0); sash(w, 41.6, 44.4, 15.0, 20.0, 3, 6)
    w = Wall(m, 'x', 28.5, -1); w.box('stucco', D, WV0 + .5, LOW + 12, CT - .5, -.5, 0); sash(w, 41.6, 44.4, 15.0, 20.0, 3, 6)
    w = Wall(m, 'z', 48.0, 1); w.box('stucco', 28.5, 44, LOW + 12, CT - .5, -.5, 0)
    for a in (30.5, 38.6):
        sash(w, a, a + 3.4, 15.0, 20.2, 4, 6)
    P = wing(); sweep(m, 'stucco', P, [(0, LOW + 12), (0, 11.4)], True); slab(m, 'deck', P, 13.6)
    cornice(m, P, True, 13.75, 11.2, 1.1, dent=False); sweep(m, 'trim', P, [(0, .2), (.12, .2), (.12, .7), (0, .75)], True)
    pickets(m, P + P[:1], 13.75, 17.2, -.5)
    c = (WV0 + WV1) / 2
    for a in (22.0, 29.0, 36.2, 43.4, 50.0):                                  # east windows, assumed
        w = Wall(m, 'z', WV1, 1); sash(w, a - 1.6, a + 1.6, 2.4, 8.6, 4, 6)
    for x, s in ((52.6 + 6.75, 1), (20.4 - 6.75, -1)):                        # the framed tablet on the round end (the stereo)
        w = Wall(m, 'x', x + s * .1, s); panel(w, c - 1.3, c + 1.3, 6.0, 8.8, .3)


def planter(m, u, v, y, seed, r=1.45, h=2.3, shrub=1.25):
    """A white tapered bowl with a loose shrub."""
    lathe(m, 'trim', (u, y, v), [(0, 0), (r * .52, 0), (r * .56, h * .12), (r * .80, h * .55), (r * .97, h * .86), (r * 1.04, h * .9), (r * 1.04, h), (r * .9, h), (r * .86, h * .86), (0, h * .86)], 18)
    rng = np.random.default_rng(seed)
    for k in range(34):
        q = rng.normal(size=3); q = q / np.linalg.norm(q) * shrub * rng.uniform(.5, 1.15); sphere(m, 'leaf' if k % 3 else 'leaf2', (u + q[0], y + h + .55 + abs(q[1]) * .95, v + q[2]), rng.uniform(.2, .42), seg=5, rings=3)


def standard(m, u, v, y, seed, tall=4.2, r=1.7):
    """A clipped bay on a stem in a tub, as set by the door (112, ba020846)."""
    lathe(m, 'trim', (u, y, v), [(0, 0), (.7, 0), (.95, 1.5), (0, 1.5)], 14); m.cyl('trunk', (u, y + 1.4, v), (u, y + tall, v), .1, seg=6, cap=None)
    rng = np.random.default_rng(seed); sphere(m, 'leaf', (u, y + tall + r * .7, v), r * .85, seg=10, rings=7)
    for k in range(40):
        q = rng.normal(size=3); q = q / np.linalg.norm(q) * r * .8; sphere(m, 'leaf' if k % 3 else 'leaf2', (u + q[0], y + tall + r * .7 + q[1], v + q[2]), .42, seg=5, rings=3)


def fir(m, u, v, y, h, seed):
    """One of the young firs along the foot of the terrace."""
    rng = np.random.default_rng(seed); m.cyl('trunk', (u, y - .5, v), (u, y + h * .95, v), .11, seg=5, cap=None); n = int(h * 2.4)
    for k in range(n):
        t = k / n; r = h * .235 * (1 - t) ** .9 * rng.uniform(.82, 1.1) + .1; y0 = y + h * (.08 + .88 * t); b = 9
        for j in range(b):
            a = 2 * math.pi * j / b + rng.uniform(-.25, .25) + k * .7; R = r * rng.uniform(.8, 1.15); w = R * .34 + .06; c, s = math.cos(a), math.sin(a)
            m.poly('fir' if (j + k) % 3 else 'fir2', [(u, y0 + .28 * R + .1, v), (u + c * R * .55 - s * w, y0 + .1 * R, v + s * R * .55 + c * w), (u + c * R, y0 - .06 * R, v + s * R), (u + c * R * .55 + s * w, y0 + .1 * R, v + s * R * .55 - c * w)], two_sided=True)


def coping(m, x0, x1, z0, z1, y):
    m.box('trim', x0 - .12, x1 + .12, y - .3, y, z0 - .12, z1 + .12)


def wall_run(m, axis, c, th, a, b, y0, y1, cap=True):
    """A stuccoed wall with its cap; axis 'z' runs along u at v = c..c+th, 'x' along v at u = c..c+th."""
    q = (a, b, y0, y1, *sorted((c, c + th))) if axis == 'z' else (*sorted((c, c + th)), y0, y1, a, b)
    m.box('stucco', *q)
    if cap:
        coping(m, q[0], q[1], q[4], q[5], y1)


def raking(m, axis, c, th, a, b, ya, yb, foot):
    """A wall falling from ya at a to yb at b, with a sloped cap."""
    c0, c1 = sorted((c, c + th)); P = (lambda s, y, q: (s, y, q)) if axis == 'z' else (lambda s, y, q: (q, y, s))   # noqa: E731
    for q in (c0, c1):
        m.poly('stucco', [P(a, foot, q), P(b, foot, q), P(b, yb, q), P(a, ya, q)], two_sided=True)
    for s, y in ((a, ya), (b, yb)):
        m.poly('stucco', [P(s, foot, c0), P(s, foot, c1), P(s, y, c1), P(s, y, c0)], two_sided=True)
    for t in (0, -.3):
        m.poly('trim', [P(a, ya + t, c0 - .12), P(b, yb + t, c0 - .12), P(b, yb + t, c1 + .12), P(a, ya + t, c1 + .12)], two_sided=True)
    for q in (c0 - .12, c1 + .12):
        m.poly('trim', [P(a, ya, q), P(b, yb, q), P(b, yb - .3, q), P(a, ya - .3, q)], two_sided=True)


def flight(m, axis, a, b, ya, yb, c0, c1, n, foot, mat='step'):
    """n risers from (a, ya) to (b, yb); each tread a solid down to foot."""
    for i in range(n):
        s0, s1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; y = ya + (yb - ya) * (i + 1) / n
        q = (*sorted((s0, s1)), foot, y, c0, c1) if axis == 'z' else (c0, c1, foot, y, *sorted((s0, s1)))
        m.box(mat, *q)


def terrace(m):
    """The upper terrace, the front steps, the lower walk with its stairs, and the open porch under it."""
    t = .9; F = -11.9
    e = SU - 3.0                                                              # the upper level, notched for the corner steps
    slab(m, 'paving', [(T0, TV + .1), (e, TV + .1), (e, -2.6), (SU, -2.6), (SU, 41.0), (e, 41.0), (e, TE - .1), (44, TE - .1), (44, D - .3), (W - .1, D - .3), (W - .1, .1), (0, .1), (0, -.9), (T0, -.9)], 0.0)
    # front wall: high parapet north of the steps, the low one beside them
    wall_run(m, 'z', TV, t, T0, SU, F, TC); wall_run(m, 'z', TV, t, 17.2, T0, F, .3); wall_run(m, 'x', T0 - .4, .4, TV, TV + 1.0, F, TC, cap=False)
    w = Wall(m, 'z', TV, -1)
    for a, b in ((52.8, 56.4), (63.4, 67.1), (74.1, 77.9), (84.9, 88.6)):
        w.box('stucco', a - .3, b + .3, -6.35, -6.0, 0, .25); sash(w, a, b, -6.0, -2.1, 4, 4)
    m.box('stucco', 17.2, 19.0, F, .3, TV - .25, TV + 1.3); coping(m, 17.2, 19.0, TV - .25, TV + 1.3, .55)
    flight(m, 'z', T0, 18.0, 0, -5.4, TV + t, -1.0, 9, F)
    m.box('stucco', 14.6, 18.2, F, -3.7, -4.0, -.9); coping(m, 14.6, 18.2, -4.0, -.9, -3.5); m.box('stucco', 17.9, T0, F, 0, -1.0, 0)
    m.box('stucco', .6, 3.6, F, -3.4, -3.4, -.4); coping(m, .6, 3.6, -3.4, -.4, -3.2)
    # east wall over the kitchen, its low windows, the hooded cellar steps (the stereo)
    wall_run(m, 'z', TE - t, t, 59.5, SU, LOW + 8, 2.0); w = Wall(m, 'z', TE, 1)
    for a in (86.0, 93.6):
        w.box('stucco', a - .2, a + 3.8, -5.3, -5.0, 0, .25); sash(w, a, a + 3.6, -5.0, -1.4, 4, 4)
    for v in (TE + .1, TE + 4.0):
        m.poly('stucco', [(66.0, F, v), (85.5, F, v), (85.5, -3.6, v), (66.0, 4.4, v)], two_sided=True)
    for q in (0, -.35):
        m.poly('trim', [(66.0, 4.9 + q, TE), (86.3, -3.4 + q, TE), (86.3, -3.4 + q, TE + 4.4), (66.0, 4.9 + q, TE + 4.4)], two_sided=True)
    m.box('dark', 85.4, 85.55, F, -4.3, TE + .5, TE + 3.6)
    # end of the upper level, broken for the steps at either side
    v0, v1 = -2.6, 41.0
    wall_run(m, 'x', SU - t, t, v0, v1, BG - 6, TC)
    for sg, a, b in ((-1, TV, v0), (1, v1, TE)):
        m.box('stucco', e - .1, e, LOW + 6, -.02, *((a, b) if sg < 0 else (a, b))); flight(m, 'z', e, 102.6, 0, LF, a + t if sg < 0 else a, b if sg < 0 else b - t, 7, LOW + 6)
        c = a if sg < 0 else b - t; raking(m, 'z', c, t, SU, 102.6, TC, LC, LOW + 6); wall_run(m, 'z', c, t, 102.6, TN, LOW + 6, LC)
        k = a if sg < 0 else b; wall_run(m, 'x', TN - t, t, *sorted((k, k + (7.0 if sg < 0 else -7.0))), LOW + 6, LC)
        # the landing and the flight along the lower walk's face, down to the garden
        p, q = (TV + t, -3.0) if sg < 0 else (TE - 7.0, TE - t); m.box('stucco', 102.6, TN - t, LOW + 6, LF - .02, p, q); slab(m, 'paving', [(102.6, p), (TN - t, p), (TN - t, q), (102.6, q)], LF)
        s0, s1 = (-3.0, 8.4) if sg < 0 else (TE - 7.0, 28.8); flight(m, 'x', s0, s1, LF, BG, 104.9, TN - t, 12, LOW + 6)
        raking(m, 'x', TN - t, t, s0, s1, LC, BG + 2.4, LOW + 6)
    m.box('stucco', SU, 104.7, LF - .3, LF - .02, TV + 7, TE - 7); slab(m, 'paving', [(SU, -3), (104.7, -3), (104.7, TE - 7), (SU, TE - 7)], LF)
    wall_run(m, 'x', 104.1, .7, -3.0 + 1, TE - 8.0, LF - .3, LC + .4)
    for sg, a, b in ((-1, -3.0, 8.4), (1, 28.8, TE - 7.0)):
        m.box('stucco', SU, 104.9, LOW + 6, LF - .5, a, b)
    slab(m, 'paving', [(SU - .5, 8.4), (TN - .8, 8.4), (TN - .8, 28.8), (SU - .5, 28.8)], BG)
    for v in (9.6, 15.1, 16.5, 21.6, 23.0, 28.4):                             # posts in pairs between three openings (UO H00524)
        column(m, 104.4, v, BG, LF - .3, .5, (1, 0), seg=14)
    w = Wall(m, 'x', SU, 1); french_plain(w, 19.1, 2.1, BG, -5.0)
    for c in (12.4, 25.6):
        sash(w, c - 1.9, c + 1.9, BG + 1.2, -5.0, 4, 4)
    for u in (103.3, 95.6, 82.6, 69.3, 56.0, 42.2, 29.6):
        planter(m, u, TV + .45, LC if u > 100 else TC, int(u))
    planter(m, 108.4, TV + .8, LC, 4); planter(m, 108.4, TE - .8, LC, 5); planter(m, 103.4, TE - .5, LC, 6)
    for v in (1.0, 12.0, 24.0, 36.0):
        planter(m, SU - .45, v, TC, 40 + int(v), r=1.25, h=2.0)
    planter(m, 18.1, TV + .5, .55, 9); planter(m, 16.4, -2.4, -3.5, 10, r=1.6, h=2.6, shrub=1.6); planter(m, 2.1, -1.9, -3.2, 11, r=1.5, h=2.4)
    for u in (CM + 13.6, CM - 13.6):
        standard(m, u, -2.6, 0, int(u))


def french_plain(w, c, half, y0, y1):
    w.box('trim', c - half - .4, c + half + .4, y0, y1 + .5, 0, .25); sash(w, c - half, c + half, y0 + .1, y1, 4, 6, .25, mid=False, mat='door', o=.2, blind=False)


def flower_lamp(m, x, z, y):
    """A spray of globes on a slim staff in a tapered pot, about 10 ft tall (A2004-002.789)."""
    lathe(m, 'trim', (x, y, z), [(.52, 0), (.62, 1.2), (.7, 1.25), (.7, 1.45), (0, 1.45)], 16); lathe(m, 'staff', (x, y, z), [(.2, 1.4), (.17, 3.0), (.13, 5.8), (.09, 6.4), (0, 6.4)], 10)
    for ring, (n, rch, up, drop, off) in enumerate(((8, 2.15, 2.6, 1.9, 0), (8, 1.55, 3.4, 1.1, .4), (5, .8, 3.9, .3, .2))):
        for k in range(n):
            a = 2 * math.pi * k / n + off; c, s = math.cos(a), math.sin(a)
            pts = [(x + c * rch * (1 - (1 - t) ** 1.6), y + 5.9 + up * math.sin(min(1.0, t * 1.45) * math.pi / 2) - (drop * ((t - .5) / .5) ** 2 if t > .5 else 0), z + s * rch * (1 - (1 - t) ** 1.6)) for t in np.linspace(0, 1, 9)]
            tube(m, 'lamp', pts, .028, seg=4); sphere(m, 'globe', np.array(pts[-1]) - [0, .17, 0], .2, seg=8, rings=6)


def grand_stair(m):
    """The wide stair up from the lake road to the basement porch: stepped side walls with bowls, a spray lamp at each foot
    (UO H00524 and A2004-002.789 solved together, ../corner-study/ny_fit.py: 25 ft wide, 19 risers)."""
    u0, y0, u1, n = 136.9, -20.95, 109.0, 19; v0, v1 = 7.0, 32.2
    flight(m, 'z', u1, u0, BG, y0, v0, v1, n, LOW)
    lv = [(138.9, 131.2, -16.1), (131.2, 123.4, -14.1), (123.4, 116.4, -11.6), (116.4, 109.3, -9.1)]
    for a, b in ((v0 - 2.6, v0), (v1, v1 + 2.6)):
        for i, (p, q, y) in enumerate(lv):
            m.box('stucco', q, p + .2, LOW, y, a, b); coping(m, q, p + .2, a, b, y)
            if i:
                planter(m, p - 1.7, (a + b) / 2, y, 60 + i + int(a), r=1.55, h=2.4, shrub=1.2)
        flower_lamp(m, 137.3, (a + b) / 2, -16.1)
    m.box('step', 108.6, 109.1, LOW, BG - .02, v0, v1)
    slab(m, 'paving', [(108.6, v0), (109.1, v0), (109.1, v1), (108.6, v1)], BG)


def flagstaff(m, x, y, z, top, us):
    m.cyl('pole', (x, y, z), (x, top - .5, z), .16, seg=8, cap='pole'); sphere(m, 'pole', (x, top - .3, z), .36, seg=8, rings=6)
    f0, H, L = top - 1.6, (5.4 if us else 4.0), (9.0 if us else 6.6); n = 10; dx = -1                     # flying toward the south, half fallen
    Z = lambda q: z - .1 - .45 * math.sin(q * 7) * q; X = lambda q: x + dx * L * q * .82; dY = lambda q: -3.6 * q ** 1.3   # noqa: E731
    for i in range(n):
        a, b = i / n, (i + 1) / n
        for j in range(13 if us else 1):
            t0, t1 = (j / 13, (j + 1) / 13) if us else (0, 1); mat = 'flagb' if (not us or (a < .4 and j < 7)) else ('flag' if j % 2 == 0 else 'flagw')
            m.poly(mat, [(X(a), f0 + dY(a) - H * t0, Z(a)), (X(b), f0 + dY(b) - H * t0, Z(b)), (X(b), f0 + dY(b) - H * t1, Z(b)), (X(a), f0 + dY(a) - H * t1, Z(a))], two_sided=True)


def build():
    m = Mesh(MATS); front(m); end_wall(m, 0, -1); end_wall(m, W, 1); back(m)
    cornice(m, OUTLINE, True)
    for a, b, p in ((0, 0, [(0, AX - PR), (0, 0), (W, 0), (W, AX - PR)]), (0, 0, [(W, AX + PR), (W, D), (44, D), (44, 47.9)]), (0, 0, [(28.5, 47.9), (28.5, D), (0, D), (0, AX + PR)])):
        sweep(m, 'stucco', p, [(0, BL - .55), (.18, BL - .5), (.18, BL - .1), (.32, BL), (.32, BL + .16), (0, BL + .22)], False)
    portico(m, True); portico(m, False); south_steps(m); roofs(m); terrace(m); grand_stair(m)
    flagstaff(m, CM, CT, d['QV'], d['QC'], True); flagstaff(m, d['QN'], CT - .3, AX, d['QE'], False); flagstaff(m, W - d['QN'], CT - .3, AX, d['QE'], False)
    for k, (u, y, h) in enumerate(((101.4, -12.2, 11), (90.4, -11.2, 9.5), (70.1, -9.8, 10.5), (60.0, -9.5, 11), (45.3, -8.9, 9.5), (29.8, -7.9, 13.5), (18.5, -7.2, 10))):
        fir(m, u, -14.2, y, h, k)
    for k, (u, v, y, h) in enumerate(((118, 1, -13.4, 15), (122, -8, -15, 14), (112, -14, -13.5, 14), (118, 38, -13.4, 15), (105, 54, -12.6, 13), (4.5, -6, -5.0, 6.5))):
        fir(m, u, v, y, h, 20 + k)
    return m


# ---------------------------------------------------------------- ground
def ground():
    """spot_surfaces_2913 (city datum), read off the photos: the lawn along the terrace wall (JWpic-000112), round the front steps and the
    south portico (ba020846), the grand stair (A2004-002.789). The east side is assumed. The 1902 survey stands up to 9 ft higher close round it: the hill was cut
    for the building."""
    P = lambda pts: [[round(c, 2) for c in plan.to_world(*p[:2])] + [round(FLOOR + h, 2) for h in p[2:]] for p in pts]   # noqa: E731
    spots = [(109, -11, -13.2), (97, -11, -11.6), (72, -11, -10.0), (46, -11, -9.0), (20, -11, -6.9), (13, -5, -5.7), (2, -5, -5.2), (-6, 0, -4.8), (-14, 3, -4.5), (-20.5, 18, -3.9), (-15, 32, -2.9), (-2, 42, -3.6),
             (20, -30, -8.5), (55, -30, -11.1), (97, -30, -13.5), (20, -55, -10.5), (55, -55, -13.5), (97, -55, -16.3), (0, -36, -5.4), (-25, -20, -1.6), (-40, -5, .8), (-40, 25, 1.4), (108, 18, -12.6), (101, 18, -12.6), (112.5, 0, -12.8), (112.5, 40, -12.8), (125, 0, -16.4), (125, 40, -16.4),
             *[(u, v, h) for v in (8, 19.5, 31) for u, h in ((139.5, -21.35), (135, -22.4), (130, -20.8), (124, -18.7), (117, -16.4))], (138.5, 2, -20.9), (138.5, 37, -20.9), (103, 52, -12.6), (86, 54, -11.0), (66, 60, -8.6), (62, 72, -7.5), (36, 74, -5.4), (10, 72, -4.6), (8, 50, -4.6), (50, 18, -11.0), (50, 40, -11.0),
             # west: eased onto the lake front model's slope (the lantern slide's); beyond v -120 not used
             (0, -95, -11.1), (30, -95, -13.8), (60, -95, -16.7), (95, -95, -20.2), (125, -95, -22.7), (0, -130, -11.8), (30, -130, -14.2), (60, -130, -16.0), (95, -130, -19.0), (125, -130, -21.6),
             (0, -164, -13.4), (30, -164, -15.6), (54, -164, -16.8), (95, -164, -20.5), (125, -164, -24.0), (0, -200, -14.5), (30, -200, -16.0), (60, -200, -17.5), (95, -200, -20.0), (125, -200, -23.0)]
    # the boulevard at the stair's foot, at the lake front model's levels (53.6-55.3)
    road = [(155, -64, -22.9), (155, 0, -20.6), (155, 18, -20.6), (155, 36, -20.2), (155, 78, -19.2), (178, -64, -23.2), (178, 0, -20.3), (178, 18, -20.1), (178, 36, -19.9), (178, 78, -19.9)]
    return [{'ring': P([(-44, -42), (0, -64), (8, -112), (130, -112), (146, -64), (146, 78), (-44, 78)]), 'spots': P([q for q in spots if q[1] > -120] + road), 'pins': [], 'feather_ft': 40}]


def add_ground(m):
    """The 1902 survey round the building with this model's own grading only. (The fair model's draft hillside walks raise the slope west of
    here by up to 15 ft, above the eye height of JWpic-000112's camera, so they are left out of the review page.)"""
    import cv2
    import terrain_cuts as T
    from scipy.interpolate import griddata
    q = ROOT.parent / 'qgis' / 'terrain'; t = [float(v) for v in (q / 'combined_dem.tfw').read_text().split()]
    dem = cv2.imread(str(q / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32); cell, ex0, ny0 = t[0], t[4] - t[0] / 2, t[5] - t[3] / 2
    dem = np.where(dem > -9000, dem, np.inf); T.apply_cuts(dem, ex0, ny0, cell, cuts=[c for c in T.load_cuts() if c.get('src') == 'newyork-model'], spacing=cell * 4)
    U, V = np.meshgrid(np.arange(-110, 211, 4.0), np.arange(-190, 131, 4.0)); P = np.array([plan.to_world(u, v) for u, v in zip(U.ravel(), V.ravel())])
    r, c = ((ny0 - P[:, 1]) / cell).astype(int), ((P[:, 0] - ex0) / cell).astype(int); ok = (r >= 0) & (r < dem.shape[0]) & (c >= 0) & (c < dem.shape[1])
    z = np.full(len(P), np.nan); z[ok] = dem[r[ok], c[ok]]; ok = np.isfinite(z); q = np.c_[U.ravel(), V.ravel()]; z[~ok] = griddata(q[ok], z[ok], q[~ok], method='nearest'); z = (z - FLOOR).reshape(U.shape)
    e = np.gradient(z, 4.0); N = np.dstack([-e[1], np.ones_like(z), -e[0]]); n, k = U.shape; I = []
    for i in range(n - 1):
        for j in range(k - 1):
            a = i * k + j; I += [a, a + k, a + 1, a + 1, a + k, a + k + 1]
    m.mats['grass'] = ([0.36, 0.44, 0.23, 1], 1.0); m.parts['grass'] = ([], [], []); m.add('grass', np.c_[U.ravel(), z.ravel(), V.ravel()], N.reshape(-1, 3), I)


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out' / 'newyork.glb', 0.0, 'newyork', 'newyork-model/build_newyork.py'))
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
               'origin_note': "GLB origin = plan (u 0, v 0): the main block's south-west corner, at the main floor", 'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2),
               'glb_axes': 'GLB +X = plan u (along the front, north), +Y up, +Z = plan v (toward the back, east). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'grade_order': 1, 'spot_surfaces_2913': ground(), 'grade_ft': FLOOR, 'grade_note': 'the MAIN FLOOR (city datum), solved from UO PH037 b144_H00524, +-1 ft, and allowed by the Idaho Building seen behind it in JWpic-000112; the lawn is 4 to 14 ft lower',
               'heights_ft_above_grade': {'cornice': round(CT, 2), 'ridge': round(RY, 2), 'front_flagstaff': round(d['QC'], 2)},
               'plan_source': 'Sanborn June 1905 sheet 1 (scripts/plan.py); feature 98'}, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        add_ground(m); write_glb(m, ROOT / 'out' / 'newyork_review.glb', 0.0, 'newyork', 'newyork-model/build_newyork.py')


if __name__ == '__main__':
    main()

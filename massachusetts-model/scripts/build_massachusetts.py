"""Parametric model of the Massachusetts State Building (expo feature 120, ground plan no. 15), fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.97): a two-storey block with a central pavilion and a
two-storey portico on the front, one-storey wings at each end and a one-storey piece behind. Heights: a camera match
of the Official Photographic Co. no. 24 and UO PH037 b228_00096 (both from the boulevard), data/fitted_dims.json,
measured up from the porch floor; checked against the people on the porch in OSU slide 49-8 (a man is about a third
of the lower storey). The cornice comes out 21 ft above the floor, well under the Sanborn's 44 ft, which must count
the bank and the roof.

The building stands on a terrace above the boulevard. The fair model's ground is flat here, so the terrace (TER) and
its grassed bank are built up from it, with the balustrade, the stair and its pedestals and urns (photos: about
fifteen risers). No photo shows the sides or the back: their windows are assumed.

Frame (feet): x = plan u (along the front, north-east), y up from the ground, z = plan v (toward the back, south-east).
Seen from the front, +u is on the viewer's left. Writes ../out/massachusetts.glb and ../out/placement.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere, tube  # noqa: E402
import plan  # noqa: E402

D = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
GRADE = 107.0                # the walk at its stair: its porch stands ~4 ft over the Oregon's floor (UO PH037 b228 00096;
                             # was the fair model's block ground, 111.0, which put it ~9 ft over)
TER = 8.5                    # the terrace above the boulevard (the stair: about 15 risers; opc 24 overlay)
PATIO = 0.9                  # the patio's and the end decks' floor above the terrace
BANK = 12.0                  # how far the grassed bank runs out from the terrace edge
STAIR_W = 24.0
HEAD = -22.0                 # the stair's head, plan v: at the brow of the lawn's bank, ~14 ft out from the balustrade (b228 00131)
CU = plan.CU
CB, CC, CM, PB, PA = D['CB'], D['CC'], D['CM'], D['PB'], D['PA']   # above the terrace
CO, CI = D['CO'], D['CI']    # columns' offsets from the centre line
STOREY = 11.5                # the upper floor (the balcony): scaled with the refit (a man on the porch, OSU 49-8)
WING = 11.5                  # the decks' roof terraces, level with the upper floor (opc 24)

MATS = {
    'wall':   ([0.88, 0.86, 0.80, 1], 0.9),    # plaster
    'trim':   ([0.95, 0.94, 0.90, 1], 0.8),
    'band':   ([0.62, 0.60, 0.55, 1], 0.9),
    'roof':   ([0.45, 0.44, 0.42, 1], 0.9),
    'glass':  ([0.13, 0.14, 0.15, 1], 0.3),
    'door':   ([0.20, 0.19, 0.18, 1], 0.6),
    'step':   ([0.80, 0.78, 0.72, 1], 0.9),
    'grass':  ([0.36, 0.45, 0.27, 1], 1.0),
    'stripe': ([0.55, 0.42, 0.33, 1], 0.9),    # the awnings' dark stripe (colour a guess)
    'pole':   ([0.95, 0.95, 0.93, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
    'flagb':  ([0.20, 0.25, 0.55, 1], 0.9),
    'text':   ([0.45, 0.44, 0.40, 1], 0.9),
}


# ---------------------------------------------------------------- helpers (as auditorium-model)
def ring_of(g):
    return list(orient(g, -1.0).exterior.coords)[:-1]


def walls(m, mat, ring, y0, y1):
    n = len(ring)
    for i in range(n):
        (a, b), (c, d) = ring[i], ring[(i + 1) % n]
        m.poly(mat, [(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)])


def flat(m, mat, ring, y, down=False):
    pts = [(u, y, v) for u, v in ring]
    m.poly(mat, pts[::-1] if down else pts)


def slab(m, mat, g, y0, y1, bottom=False):
    r = ring_of(g)
    walls(m, mat, r, y0, y1); flat(m, mat, r, y1)
    if bottom:
        flat(m, mat, r, y0, down=True)


def grow(g, d):
    return g.buffer(d, join_style=2)


class Face:
    """An axis-aligned wall face from a to b (plan), outward normal for a clockwise ring."""
    def __init__(self, a, b):
        a, b = np.array(a, float), np.array(b, float)
        self.o, self.L = a, float(np.linalg.norm(b - a))
        self.s = (b - a) / self.L
        self.n = np.array([self.s[1], -self.s[0]])

    def at(self, s, y, off=0.0):
        p = self.o + self.s * s + self.n * off
        return (p[0], y, p[1])

    def box(self, m, mat, s0, s1, y0, y1, off0, off1):
        a = self.o + self.s * s0 + self.n * off0; b = self.o + self.s * s1 + self.n * off1
        m.box(mat, min(a[0], b[0]), max(a[0], b[0]), y0, y1, min(a[1], b[1]), max(a[1], b[1]))

    def quad(self, m, mat, s0, s1, y0, y1, off):
        p = [self.at(s0, y0, off), self.at(s1, y0, off), self.at(s1, y1, off), self.at(s0, y1, off)]
        n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
        if n[0] * self.n[0] + n[2] * self.n[1] < 0:
            p = p[::-1]
        m.poly(mat, p)

    def arch_poly(self, m, mat, s, w, y0, yspring, off):
        r = w / 2
        pts = [self.at(s - r, y0, off), self.at(s + r, y0, off)]
        pts += [self.at(s + r * math.cos(math.pi * k / 16), yspring + r * math.sin(math.pi * k / 16), off) for k in range(17)]
        n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[3], pts[0]))
        if n[0] * self.n[0] + n[2] * self.n[1] < 0:
            pts = pts[::-1]
        m.poly(mat, pts)

    def arched_window(self, m, s, w, y0, yspring):
        self.arch_poly(m, 'trim', s, w + 1.2, y0 - 0.5, yspring, 0.12)
        self.arch_poly(m, 'glass', s, w, y0, yspring, 0.2)
        self.box(m, 'trim', s - w / 2 - 0.8, s + w / 2 + 0.8, y0 - 0.9, y0 - 0.4, 0.0, 0.5)
        for k in (-1, 0, 1):                                             # glazing bars
            self.box(m, 'trim', s + k * w / 4 - 0.07, s + k * w / 4 + 0.07, y0, yspring + (w / 2) * math.cos(math.asin(min(1, abs(k) / 2))), 0.2, 0.28)

    def window(self, m, s, w, y0, y1, mat='glass'):
        self.quad(m, mat, s - w / 2, s + w / 2, y0, y1, 0.08)
        self.box(m, 'trim', s - w / 2 - 0.4, s + w / 2 + 0.4, y0 - 0.5, y0, 0.0, 0.4)
        self.box(m, 'trim', s - w / 2 - 0.4, s + w / 2 + 0.4, y1, y1 + 0.4, 0.0, 0.3)


GLYPHS = {   # stroke font in a unit box (x right, y up), straight Roman capitals
    'F': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((0, .52), (.75, .52))],
    'E': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((0, .52), (.75, .52)), ((0, 0), (1, 0))],
    'S': [((1, 1), (0, 1)), ((0, 1), (0, .52)), ((0, .52), (1, .52)), ((1, .52), (1, 0)), ((1, 0), (0, 0))],
    'T': [((0, 1), (1, 1)), ((.5, 1), (.5, 0))],
    'I': [((.5, 0), (.5, 1))],
    'V': [((0, 1), (.5, 0)), ((.5, 0), (1, 1))],
    'A': [((0, 0), (.5, 1)), ((.5, 1), (1, 0)), ((.24, .42), (.76, .42))],
    'L': [((0, 1), (0, 0)), ((0, 0), (1, 0))],
    'H': [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, .52), (1, .52))],
}


def lettering(m, face, mid, text, y0, y1, pitch=3.0, width=1.9, stroke=0.32, off=0.34):
    """Raised letters on a wall face, read by someone facing it (so left to right runs toward -s)."""
    h = y1 - y0
    n = len(text)
    left = mid + (n - 1) * pitch / 2 + width / 2                     # the first letter's left edge, in s
    for i, ch in enumerate(text):
        x0 = left - i * pitch
        for (ax, ay), (bx, by) in GLYPHS.get(ch, []):
            a = np.array([x0 - ax * width, y0 + ay * h]); b = np.array([x0 - bx * width, y0 + by * h])
            d = b - a; L = np.linalg.norm(d); d = d / L; nn = np.array([-d[1], d[0]]) * stroke / 2
            a, b = a - d * stroke / 2, b + d * stroke / 2
            corners = [a - nn, b - nn, b + nn, a + nn]
            for o0, o1 in ((0.2, off),):
                top = [face.at(c[0], c[1], o1) for c in corners]
                nrm = np.cross(np.subtract(top[1], top[0]), np.subtract(top[2], top[0]))
                if nrm[0] * face.n[0] + nrm[2] * face.n[1] < 0:
                    top = top[::-1]
                m.poly('text', top)
                for k in range(4):                                       # the letter's sides
                    c0, c1 = corners[k], corners[(k + 1) % 4]
                    m.poly('text', [face.at(c0[0], c0[1], o0), face.at(c1[0], c1[1], o0), face.at(c1[0], c1[1], o1), face.at(c0[0], c0[1], o1)], two_sided=True)



GLYPHS.update({
    'M': [((0, 0), (0, 1)), ((0, 1), (.5, .35)), ((.5, .35), (1, 1)), ((1, 1), (1, 0))],
    'C': [((1, 1), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (1, 0))],
    'U': [((0, 1), (0, 0)), ((0, 0), (1, 0)), ((1, 0), (1, 1))],
    'N': [((0, 0), (0, 1)), ((0, 1), (1, 0)), ((1, 0), (1, 1))],
    'P': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, .5)), ((1, .5), (0, .5))],
    'R': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, .5)), ((1, .5), (0, .5)), ((.4, .5), (1, 0))],
    'B': [((0, 0), (0, 1)), ((0, 1), (.85, 1)), ((.85, 1), (.85, .5)), ((0, .5), (1, .5)), ((1, .5), (1, 0)), ((1, 0), (0, 0))],
    'D': [((0, 0), (0, 1)), ((0, 1), (.7, 1)), ((.7, 1), (1, .7)), ((1, .7), (1, .3)), ((1, .3), (.7, 0)), ((.7, 0), (0, 0))],
    'Q': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0)), ((.6, .3), (1.1, -.1))],
})


def railing(m, pts, y0, h, mat='trim', xpanel=False, pitch=0.7):
    """A balustrade (or, with xpanel, the roof's lattice rail) along a polyline in plan at base height y0."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b); n = max(1, int(L / pitch))
        tube_line(m, mat, (a, y0 + h, b), (c, y0 + h, d), 0.18)
        tube_line(m, mat, (a, y0 + 0.25, b), (c, y0 + 0.25, d), 0.18)
        if xpanel:
            k = max(1, int(L / 3.5))
            for i in range(k):
                p0 = (a + (c - a) * i / k, b + (d - b) * i / k); p1 = (a + (c - a) * (i + 1) / k, b + (d - b) * (i + 1) / k)
                tube_line(m, mat, (p0[0], y0 + 0.25, p0[1]), (p1[0], y0 + h, p1[1]), 0.07)
                tube_line(m, mat, (p0[0], y0 + h, p0[1]), (p1[0], y0 + 0.25, p1[1]), 0.07)
                m.cyl(mat, (p0[0], y0, p0[1]), (p0[0], y0 + h + 0.2, p0[1]), 0.12, seg=4, cap=mat)
        else:
            for i in range(n + 1):
                x, z = a + (c - a) * i / n, b + (d - b) * i / n
                m.cyl(mat, (x, y0 + 0.25, z), (x, y0 + h, z), 0.16, seg=6, cap=None)


def balustrade(m, a, b, y0, h=2.7, ped=(True, True), mid=0):
    """The patio's balustrade between two plan points: a base, turned balusters, a broad rail, pedestals (both photos)."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = float(np.hypot(*d)); t = d / L
    def bar(s0, s1, w, ya, yb):
        p, q = a + t * s0, a + t * s1; o = np.abs([t[1], t[0]]) * w / 2
        m.box('trim', min(p[0], q[0]) - o[0], max(p[0], q[0]) + o[0], ya, yb, min(p[1], q[1]) - o[1], max(p[1], q[1]) + o[1])
    bar(0, L, 0.9, y0, y0 + 0.35); bar(0, L, 0.8, y0 + h - 0.4, y0 + h - 0.12); bar(0, L, 1.05, y0 + h - 0.12, y0 + h)
    stops = [0.0] + [L * (k + 1) / (mid + 1) for k in range(mid)] + [L]
    for i, s in enumerate(stops):
        if (i == 0 and not ped[0]) or (i == len(stops) - 1 and not ped[1]):
            continue
        bar(s - 0.65, s + 0.65, 1.3, y0, y0 + h + 0.05); bar(s - 0.8, s + 0.8, 1.6, y0 + h + 0.05, y0 + h + 0.3)
    for s0, s1 in zip(stops, stops[1:]):
        n = max(1, round((s1 - s0 - 1.3) / 1.0))
        for k in range(n):
            x, z = a + t * (s0 + 0.65 + (s1 - s0 - 1.3) * (k + 0.5) / n)
            m.cyl('trim', (x, y0 + 0.35, z), (x, y0 + h - 0.4, z), 0.13, seg=6, cap=None)
            sphere(m, 'trim', (x, y0 + 0.95, z), 0.3, seg=8, rings=5)


def lattice(m, a, b, ya, yb, out):
    """A lattice skirt under the patio's edge from plan point a to b, on a dark ground (UO photo of the front)."""
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); t = (b - a) / L; o = np.array(out, float)
    P = lambda s, y, k: (*(a + t * s + o * k),)[:1] + (y,) + (*(a + t * s + o * k),)[1:]
    def q(mat, s0, s1, y0, y1, k):
        m.poly(mat, [P(s0, y0, k), P(s1, y0, k), P(s1, y1, k), P(s0, y1, k)], two_sided=True)
    q('band', 0, L, ya, yb, 0.0)
    n = int(L / 0.75)
    for i in range(n + 1):
        q('trim', max(0, L * i / n - 0.13), min(L, L * i / n + 0.13), ya, yb, 0.06)
    for y in np.arange(yb - 0.75, ya, -0.75):
        q('trim', 0, L, y - 0.13, y + 0.13, 0.09)


def tube_line(m, mat, p, q, r):
    m.cyl(mat, p, q, r, seg=4, cap=mat)


def urn(m, x, y, z):
    m.cyl('trim', (x, y, z), (x, y + 0.6, z), 0.45, seg=10, cap='trim')
    m.cyl('trim', (x, y + 0.6, z), (x, y + 1.6, z), 0.75, seg=10, cap='trim')
    sphere(m, 'trim', (x, y + 1.9, z), 0.3, seg=8, rings=5)


def fair_site_plan():
    """The fair site (its boundary is the fence line) in this model's plan frame (u, v)."""
    sys.path.insert(0, str(ROOT.parent / 'scripts'))
    import build_ground_cover as GC
    from shapely.ops import transform
    site, _ = GC.walk_areas()
    return transform(lambda x, y, z=None: plan.to_plan(x, y), site)


def review_lawn(m):
    """The lawn round the building for the review page only (the fair viewer draws it with the ground plan): the
    terraces-model field's level, with the bank rising from the walk."""
    f = np.load(ROOT.parent / 'terraces-model' / 'out' / 'lawn_field.npz')
    sys.path.insert(0, str(ROOT.parent / 'building-kit'))
    ns = {}; exec((ROOT.parent / 'oriental-model' / 'scripts' / 'plan.py').read_text(encoding='utf-8').split("if __name__")[0], ns)
    a = math.radians(ns['ROT']); E0, N0 = ns['ORIGIN']
    def y(u, v):
        e, n = plan.to_world(u, v); e -= E0; n -= N0
        x, z = e * math.cos(a) + n * math.sin(a), e * math.sin(a) - n * math.cos(a)
        i = int(round((z - float(f['z0'])) / float(f['step']))); j = int(round((x - float(f['x0'])) / float(f['step'])))
        L = f['level']; i = min(max(i, 0), L.shape[0] - 1); j = min(max(j, 0), L.shape[1] - 1)
        return max(0.0, min(float(L[i, j]) - GRADE, 0.45 * (v - (HEAD - 15.75))))
    d = 2.75
    for i in range(50):
        for j in range(39):
            u0, v0 = -20.0 + i * d, HEAD - 15.75 + j * d
            if v0 < 0 and u0 + d > CU - STAIR_W / 2 - 1 and u0 < CU + STAIR_W / 2 + 1:
                continue
            m.poly('grass', [(p, y(p, q), q) for p, q in ((u0, v0), (u0, v0 + d), (u0 + d, v0 + d), (u0 + d, v0))], two_sided=True)


def build(review=False):
    m = Mesh(MATS)
    if review:
        review_lawn(m)
    main = Polygon(plan.MAIN)
    centre = Polygon(plan.CENTRE)
    block = main.union(centre)
    T = TER

    # ---- the raised terrace the building stands on, its grassed bank and the balustrade along its front
    top = Polygon([(-8.0, -8.0), (plan.W + 8.0, -8.0), (plan.W + 8.0, 73.0), (-8.0, 73.0)])
    foot = grow(top, BANK)
    rt, rf = ring_of(top), ring_of(foot)
    # the fair's boundary fence crosses the back of the terrace at an angle: the terrace and its bank stop at the
    # fence line (author, 2026-12-19), closed there by a grassed face along the fence
    site = fair_site_plan()
    def h(u, v):                                                         # the mitred frustum: level top, banks out
        out = max(-8.0 - v, u - (plan.W + 8.0), v - 73.0, -8.0 - u)
        return T * min(max(1.0 - out / BANK, 0.0), 1.0)
    def put(g, ref):                                                     # a clipped piece, wound as its original
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type != 'Polygon' or q.area < 0.01:
                continue
            q = orient(q, 1.0 if ref.exterior.is_ccw else -1.0)
            m.poly('grass', [(u, h(u, v), v) for u, v in list(q.exterior.coords)[:-1]])
    # the terrace's turf is the fair's lawn, one surface with the ground plan (terraces-model; author, 2026-12-21)
    sx0, sx1 = CU - STAIR_W / 2, CU + STAIR_W / 2
    # the patio along the front, level with the end decks, and its balustrade: in line with the portico, turning back at
    # each end to the decks' corner posts (author, 2026-12-21; two front photos triangulated: scripts/patio_match.py)
    pv, pt, dn = 1.5, T + PATIO, T - 5.0
    hall = block.union(Polygon(plan.PORTICO).buffer(0.6, join_style=2))
    for u0, u1, v1 in ((0.0, plan.PORTICO[0][0] - 0.6, plan.WING_SW[0][1]), (plan.PORTICO[1][0] + 0.6, plan.W, plan.WING_NE[0][1])):
        for g in getattr(Polygon([(u0, pv), (u1, pv), (u1, v1), (u0, v1)]).difference(hall), 'geoms',
                         [Polygon([(u0, pv), (u1, pv), (u1, v1), (u0, v1)]).difference(hall)]):
            slab(m, 'step', g, dn, pt)
        m.box('trim', u0 - 0.25, u1, pt - 0.7, pt, pv - 0.3, pv)                # the floor's edge board
    c0, c1 = plan.PORTICO[0][0] - 1.4, plan.PORTICO[1][0] + 1.4
    balustrade(m, (0.4, pv + 0.4), (c0, pv + 0.4), pt, mid=1)
    balustrade(m, (c1, pv + 0.4), (plan.W - 0.4, pv + 0.4), pt, mid=1)
    balustrade(m, (0.4, pv + 0.4), (0.4, plan.WING_SW[0][1] - 0.5), pt, ped=(False, False))
    balustrade(m, (plan.W - 0.4, pv + 0.4), (plan.W - 0.4, plan.WING_NE[0][1] - 0.5), pt, ped=(False, False))
    lattice(m, (c1 - 0.8, pv), (plan.W, pv), dn, pt - 0.7, (0, -1))              # where the lawn falls away toward the Oregon
    lattice(m, (plan.W, pv), (plan.W, plan.WING_NE[2][1]), dn, pt - 0.7, (1, 0))
    for g in (main, centre):                                                       # walls down to the lower lawn
        walls(m, 'wall', ring_of(g), dn, T)
    # landing in front of the portico, the stair down the bank, its pedestals with urns and shields
    m.box('step', sx0, sx1, 0.0, T, HEAD, 0.0)            # the paved landing out to the lawn's brow (UO PH037 b228 00131)
    for j in range(3):                                                   # three steps from the landing up to the porch
        m.box('step', sx0, sx1, T, T + CB * (3 - j) / 3, -0.6 - (j + 1) * 1.1, 0.0)
    nst = 15
    for j in range(nst):
        y = T * (nst - 1 - j) / nst
        if y > 0:
            m.box('step', sx0, sx1, -2.0, y, HEAD - (j + 1) * 1.05, HEAD - j * 1.05)
    zb = HEAD - nst * 1.05
    for x in (sx0 - 1.0, sx1 + 1.0):
        m.box('trim', x - 1.0, x + 1.0, 0.0, T + 2.0, HEAD, HEAD + 2.4)  # top pedestals
        urn(m, x, T + 2.0, HEAD + 1.2)
        m.box('trim', x - 1.1, x + 1.1, -2.0, 5.6, zb - 1.1, zb + 1.1)  # tall foot pedestals, a cluster of globe lamps
        m.box('trim', x - 1.4, x + 1.4, 5.6, 6.0, zb - 1.4, zb + 1.4)
        m.cyl('trim', (x, 6.0, zb), (x, 7.6, zb), 0.25, seg=8, cap='trim')
        sphere(m, 'trim', (x, 8.1, zb), 0.55, seg=10, rings=6)
        for k in range(5):
            a = 2 * math.pi * k / 5
            sphere(m, 'trim', (x + 0.95 * math.cos(a), 6.9, zb + 0.95 * math.sin(a)), 0.4, seg=8, rings=5)
        for k in range(nst):                                             # cheek wall stepping down
            z0, z1 = HEAD - (k + 1) * 1.05, HEAD - k * 1.05
            m.box('trim', x - 0.5, x + 0.5, -2.0, T * (nst - k) / nst + 0.8, z0, z1)

    # ---- the main block and the central pavilion: two storeys to the cornice, the lattice rail round the roof
    for g in (main, centre):
        r = ring_of(g)
        walls(m, 'wall', r, T, T + CM)
        walls(m, 'trim', ring_of(grow(g, 0.3)), T, T + 1.2)              # base
        walls(m, 'trim', ring_of(grow(g, 0.25)), T + STOREY - 0.6, T + STOREY)   # string course at the upper floor
    rb = ring_of(block)
    slab(m, 'trim', grow(block, 1.0), T + CM - 1.0, T + CM, bottom=True)  # cornice
    flat(m, 'roof', ring_of(grow(block, 0.95)), T + CM + 0.02)
    # low hip roof inside the rail (Sanborn: hip), deck on top
    x0, x1, z0, z1 = plan.CORE[0][0] + 3, plan.CORE[1][0] - 3, plan.CORE[0][1] + 3, plan.CORE[2][1] - 3
    rh = T + CM + 3.5
    a, b, c, d = (x0, T + CM, z0), (x1, T + CM, z0), (x1, T + CM, z1), (x0, T + CM, z1)
    a2, b2, c2, d2 = (x0 + 8, rh, z0 + 8), (x1 - 8, rh, z0 + 8), (x1 - 8, rh, z1 - 8), (x0 + 8, rh, z1 - 8)
    for p, q, r2, s in ((a, b, b2, a2), (b, c, c2, b2), (c, d, d2, c2), (d, a, a2, d2)):
        m.poly('roof', [p, q, r2, s])
    m.poly('roof', [a2, b2, c2, d2])
    edge = [(u, v) for u, v in ring_of(grow(main, -0.3))]
    railing(m, edge + edge[:1], T + CM, 2.6, xpanel=True)
    for u in (plan.MAIN[0][0] + 0.6, plan.MAIN[1][0] - 0.6):           # pedestals at the front corners
        m.box('trim', u - 0.8, u + 0.8, T + CM, T + CM + 3.4, plan.MAIN[0][1] - 0.4, plan.MAIN[0][1] + 1.2)
    # flags: at the main block's front corners and the pavilion's (photos)
    for u, z in ((plan.MAIN[0][0] + 0.6, plan.MAIN[0][1] + 0.4), (plan.MAIN[1][0] - 0.6, plan.MAIN[0][1] + 0.4),
                 (plan.CENTRE[0][0] + 1.0, 7.0), (plan.CENTRE[1][0] - 1.0, 7.0)):
        y0 = T + CM + 3.4
        m.cyl('pole', (u, y0, z), (u, y0 + 16, z), 0.13, seg=6, cap='pole')
        sphere(m, 'pole', (u, y0 + 16.2, z), 0.25, seg=8, rings=4)
        m.poly('flag', [(u, y0 + 15.6, z), (u, y0 + 11.5, z), (u + 1.2, y0 + 12.5, z - 3.5), (u + 1.2, y0 + 15.6, z - 3.8)], two_sided=True)

    # ---- the portico: four two-storey columns, the balcony, entablature with the motto, the lettered pediment
    PF = T + CB                                                          # portico floor
    slab(m, 'step', Polygon(plan.PORTICO).buffer(0.6, join_style=2), 0.0, PF)
    cols = [CU + CO, CU + CI, CU - CI, CU - CO]
    for u in cols:
        m.box('trim', u - 1.2, u + 1.2, PF, PF + 1.0, 0.0, 2.4)
        m.cyl('wall', (u, PF + 1.0, 1.2), (u, T + CC - 1.6, 1.2), 0.95, seg=20, cap=None)
        m.cyl('trim', (u, T + CC - 1.6, 1.2), (u, T + CC - 0.4, 1.2), 1.25, seg=16, cap='trim')    # capital
        m.box('trim', u - 1.4, u + 1.4, T + CC - 0.4, T + CC, -0.2, 2.6)
    for u in (plan.PORTICO[0][0] + 0.8, plan.PORTICO[1][0] - 0.8):     # antae at the pavilion
        m.box('wall', u - 0.8, u + 0.8, PF, T + CC, 5.2, 6.0)
    pw0, pw1 = plan.PORTICO[0][0], plan.PORTICO[1][0]
    # balcony: floor slab and balustrade between the columns at the upper floor
    m.box('trim', pw0, pw1, T + STOREY - 0.7, T + STOREY, 0.6, 6.0)
    railing(m, [(pw1 - 0.5, 0.4), (pw0 + 0.5, 0.4)], T + STOREY, 3.0)
    for u, cl, lb in ((CU + 8.4, 'flagb', 0), (CU - 8.4, 'flag', 1)):  # bunting and shields hung on the balcony
        m.poly(cl, [(u - 3.5, T + STOREY + 2.6, 0.2), (u + 3.5, T + STOREY + 2.6, 0.2), (u + 3.0, T + STOREY + 0.5, 0.2), (u - 3.0, T + STOREY + 0.5, 0.2)], two_sided=True)
    # entablature: architrave, the motto frieze, cornice; then the pediment
    front = Face((pw0 - 0.6, -0.3), (pw1 + 0.6, -0.3))                  # runs south-west to north-east: normal north-west
    m.box('wall', pw0 - 0.6, pw1 + 0.6, T + CC, T + PB - 0.9, -0.3, 6.0)
    m.box('trim', pw0 - 0.6, pw1 + 0.6, T + CC, T + CC + 0.6, -0.4, 6.0)
    m.box('trim', pw0 - 1.4, pw1 + 1.4, T + PB - 0.9, T + PB, -1.2, 6.0)
    lettering(m, front, front.L / 2, 'ENSE PETIT PLACIDAM SUB LIBERTATE QUIETEM', T + CC + 1.0, T + CC + 2.1,
              pitch=0.74, width=0.5, stroke=0.12, off=0.12)
    ph = (pw1 - pw0) / 2 + 1.4
    apex = (CU, T + PA, -1.2)
    l, r_ = (CU - ph, T + PB, -1.2), (CU + ph, T + PB, -1.2)
    m.poly('wall', [l, r_, apex], two_sided=True)                       # tympanum
    for p, q in ((l, apex), (apex, r_)):                                # raking cornices
        m.cyl('trim', p, q, 0.45, seg=4, cap='trim')
    back = (CU, T + PA, plan.MAIN[0][1])
    m.poly('roof', [(CU - ph, T + PB, -1.2), apex, back, (CU - ph, T + PB, plan.MAIN[0][1])], two_sided=True)
    m.poly('roof', [(CU + ph, T + PB, -1.2), (CU + ph, T + PB, plan.MAIN[0][1]), back, apex], two_sided=True)
    tf = Face((CU - ph, -1.25), (CU + ph, -1.25))
    lettering(m, tf, tf.L / 2, 'MASSACHUSETTS', T + PB + 0.5, T + PB + 1.6, pitch=0.95, width=0.65, stroke=0.16, off=0.12)
    # the state arms in a cartouche with a garland either side
    m.cyl('band', (CU, T + PB + 3.6, -1.3), (CU, T + PB + 3.6, -1.6), 1.3, seg=12, cap='band')
    m.box('trim', CU - 0.8, CU + 0.8, T + PB + 2.4, T + PB + 5.0, -1.7, -1.3)
    for sgn in (-1, 1):
        pts = [(CU + sgn * (1.5 + 0.9 * k), T + PB + 3.9 - 0.9 * math.sin(math.pi * k / 6), -1.4) for k in range(7)]
        tube(m, 'trim', pts, 0.3, seg=6)

    # ---- doors and windows: a central door and two windows behind the portico; one window a floor in each flank
    pav = Face((plan.CENTRE[0][0], plan.CENTRE[0][1]), (plan.CENTRE[1][0], plan.CENTRE[0][1]))
    L = pav.L; mid = L / 2
    pav.quad(m, 'door', mid - 2.8, mid + 2.8, PF, PF + 9.0, 0.06)
    pav.arch_poly(m, 'trim', mid, 7.2, PF + 9.0, PF + 9.5, 0.04)
    for s in (mid - 9.0, mid + 9.0):
        pav.window(m, s, 4.4, PF + 0.6, PF + 8.6, mat='door')
        pav.window(m, s, 3.6, T + STOREY + 0.6, T + STOREY + 7.4)
        pav.window(m, mid, 4.0, T + STOREY + 0.6, T + STOREY + 7.4, mat='door')
    for u0, u1 in ((plan.MAIN[0][0], plan.CENTRE[0][0]), (plan.CENTRE[1][0], plan.MAIN[1][0])):
        f = Face((u0, plan.MAIN[0][1]), (u1, plan.MAIN[0][1]))
        s = f.L / 2
        f.window(m, s, min(4.6, f.L - 1.6), T + 1.6, T + 8.6)
        f.window(m, s, min(3.4, f.L - 2.0), T + STOREY + 1.2, T + STOREY + 7.0)
        a0, a1 = f.at(s - 2.2, T + STOREY + 7.6, 0.2), f.at(s + 2.2, T + STOREY + 7.6, 0.2)
        b0, b1 = f.at(s - 2.2, T + STOREY + 5.2, 2.6), f.at(s + 2.2, T + STOREY + 5.2, 2.6)
        m.poly('stripe', [a0, a1, b1, b0], two_sided=True)              # window awnings (photos)
    # the sides and back of the main block: windows in two storeys (assumed: no photo shows them)
    for (a, b) in zip(ring_of(main), ring_of(main)[1:] + ring_of(main)[:1]):
        f = Face(a, b)
        if f.n[1] < -0.9 or f.L < 20:
            continue
        for s in np.arange(6.0, f.L - 4.0, 9.0):
            f.window(m, s, 3.4, T + 1.6, T + 8.6)
            f.window(m, s, 3.0, T + STOREY + 1.2, T + STOREY + 7.0)

    # ---- the one-storey wings and the back: open decks (author, from the photos) - a floor, posts, and a railed
    #      roof terrace on top; striped awnings over the wings' fronts
    def deck(ring, open_sides):
        g = Polygon(ring)
        u0, v0 = ring[0]; u1, v1 = ring[2]
        slab(m, 'trim', g, T - 5.0, T + PATIO)                                     # the deck floor
        slab(m, 'trim', grow(g, 0.7), T + WING - 0.9, T + WING, bottom=True)
        flat(m, 'roof', ring_of(grow(g, 0.65)), T + WING + 0.02)
        corners = {'f': ((u0, v0), (u1, v0)), 'b': ((u0, v1), (u1, v1)), 'l': ((u0, v0), (u0, v1)), 'r': ((u1, v0), (u1, v1))}
        posts = set()
        for k in open_sides:
            (a0, b0), (a1, b1) = corners[k]
            L = math.hypot(a1 - a0, b1 - b0); n = max(1, round(L / 8.0))
            for i in range(n + 1):
                posts.add((round(a0 + (a1 - a0) * i / n, 2), round(b0 + (b1 - b0) * i / n, 2)))
            railing(m, [(a0, b0), (a1, b1)], T + 0.9, 2.6)                 # the deck rail
            cu, cv = (u0 + u1) / 2, (v0 + v1) / 2                            # the roof balustrade, 0.4 ft in
            pull = lambda x, c: x + 0.4 * (1 if c > x else -1 if c < x else 0)
            railing(m, [(pull(a0, cu), pull(b0, cv)), (pull(a1, cu), pull(b1, cv))], T + WING, 2.8)
        for (pu, pv) in posts:
            m.box('trim', pu - 0.45, pu + 0.45, T + 0.9, T + WING - 0.9, pv - 0.45, pv + 0.45)

    for ring in (plan.WING_SW, plan.WING_NE):
        u0, u1 = ring[0][0], ring[1][0]; v0 = ring[0][1]
        outer = 'l' if u0 < plan.MAIN[0][0] else 'r'
        deck(ring, ('f', outer, 'b'))
        # the awning: a sloping striped canvas over the wing's front, on light posts
        ya, yb = T + WING - 1.0, T + 7.0
        for k in range(6):
            ua, ub = u0 + (u1 - u0) * k / 6, u0 + (u1 - u0) * (k + 1) / 6
            m.poly('stripe' if k % 2 else 'trim', [(ua, ya, v0), (ub, ya, v0), (ub, yb, v0 - 6.0), (ua, yb, v0 - 6.0)], two_sided=True)
        for u in (u0 + 0.3, u1 - 0.3):
            m.cyl('pole', (u, T + PATIO, v0 - 5.8), (u, yb, v0 - 5.8), 0.12, seg=6, cap='pole')
    deck(plan.BACK, ('l', 'b', 'r'))

    if review:
        write_glb(m, ROOT / 'out' / 'massachusetts_review.glb', 0.0, 'massachusetts', 'massachusetts-model/build_massachusetts.py')
        return
    tris, nbytes = write_glb(m, ROOT / 'out' / 'massachusetts.glb', 0.0, 'massachusetts', 'massachusetts-model/build_massachusetts.py')
    print('triangles', tris, 'bytes', nbytes)
    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    STAIRS = [[[round(c, 2) for c in plan.to_world(u, v)] for u, v in ((CU - STAIR_W / 2 - 2.2, 0.0), (CU + STAIR_W / 2 + 2.2, 0.0),
              (CU + STAIR_W / 2 + 2.2, HEAD - 21.0), (CU - STAIR_W / 2 - 2.2, HEAD - 21.0))]]
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the outline box's west corner, on the ground at the foot of the terrace",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (along the front, north-east), +Y up, +Z = plan v (toward the back, south-east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'stair_polygons_2913': STAIRS, 'path_polygons_2913': STAIRS,
            'grade_ft': GRADE, 'grade_note': 'the walk at the foot of its stair, set by the Oregon beside it (UO PH037 b228 00096)',
            'heights_ft_above_ground': {'terrace': TER, 'upper_floor': TER + STOREY, 'cornice': round(TER + CM, 2),
                                        'pediment_apex': round(TER + PA, 2), 'wings': TER + WING},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 120 (June 1905 Sanborn sheet 1), fitted in scripts/plan.py (IoU 0.97)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    build()
    build(review=True)                   # the same with its lawn, for the review page

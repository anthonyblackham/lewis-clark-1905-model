"""Parametric model of the Masonic Building (expo feature 129; not on the ground plan), fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.96): a two-storey plastered block, 42 x 25.5 ft, with a
one-storey porch on its north-west front and a balcony on the porch roof. Heights: a camera match of MCL
JWpic-000108 (UW AWC2789 is the same moment), data/fitted_dims.json; the porch's place along the front is solved
too (it agrees with the Sanborn) and the people on the porch confirm the scale. "A.F.&A.M. & O.E.S." on the frieze;
the square and compasses on the balcony's right-hand corner pedestal and the Eastern Star on its left corner.

The photo shows four steps from the porch down to the walk while the porch floor is barely above the ground at the
walls, so the house stands on a low earth pad (PAD) built up from the fair model's flat ground. Only the front and
the south-west side are photographed: the side and back windows are assumed, and the star's colours are a guess.

Frame (feet): x = plan u (along the front, north-east), y up from the ground, z = plan v (toward the back, south-east).
Seen from the front, +u is on the viewer's left. Writes ../out/masonic.glb and ../out/placement.json.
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

D_ = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
GRADE = 114.7                # fair model ground at the block (portland-base fair_model model_info.json)
PAD = 2.0                    # the earth pad: porch floor to the walk is four or five risers (photo)
EH, EO, SB, PF, PT = D_['EH'], D_['EO'], D_['SB'], D_['PF'], D_['PT']     # above the pad top
PU0, PU1, PD, CO, CS = D_['PU0'], D_['PU1'], D_['PD'], D_['CO'], D_['CS']
_ph = (PU1 - PU0) / 2                                                  # the porch is centred on the front (author;
PU0, PU1 = plan.W / 2 - _ph, plan.W / 2 + _ph                          #  the fit gives 20.85 of 21): snap it
RH, RE = D_['RH'], D_['RE']
EW = EH + 1.4                # the wall top, where the sloping soffit meets it (the upper windows reach ~17.8)

MATS = {
    'wall':   ([0.88, 0.86, 0.80, 1], 0.9),    # plaster
    'trim':   ([0.95, 0.94, 0.90, 1], 0.8),
    'column': ([0.95, 0.94, 0.90, 1], 0.7),
    'soffit': ([0.80, 0.78, 0.72, 1], 0.9),
    'roof':   ([0.58, 0.58, 0.56, 1], 0.5),    # standing-seam metal
    'seam':   ([0.66, 0.66, 0.64, 1], 0.5),
    'glass':  ([0.13, 0.14, 0.15, 1], 0.3),
    'door':   ([0.20, 0.19, 0.18, 1], 0.6),
    'step':   ([0.80, 0.78, 0.72, 1], 0.9),
    'dirt':   ([0.62, 0.56, 0.45, 1], 1.0),
    'pole':   ([0.95, 0.95, 0.93, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
    'flagw':  ([0.93, 0.92, 0.90, 1], 0.9),
    'flagb':  ([0.20, 0.25, 0.55, 1], 0.9),
    'text':   ([0.45, 0.44, 0.40, 1], 0.9),
    'emblem': ([0.97, 0.96, 0.92, 1], 0.6),
    'emblem_bg': ([0.16, 0.17, 0.20, 1], 0.8),
    'star_w': ([0.95, 0.95, 0.93, 1], 0.7),
    'star_g': ([0.20, 0.50, 0.25, 1], 0.7),
    'star_r': ([0.72, 0.14, 0.15, 1], 0.7),
    'star_b': ([0.20, 0.32, 0.68, 1], 0.7),
    'star_y': ([0.92, 0.78, 0.20, 1], 0.7),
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


def tube_line(m, mat, p, q, r):
    m.cyl(mat, p, q, r, seg=4, cap=mat)


def urn(m, x, y, z):
    m.cyl('trim', (x, y, z), (x, y + 0.6, z), 0.45, seg=10, cap='trim')
    m.cyl('trim', (x, y + 0.6, z), (x, y + 1.6, z), 0.75, seg=10, cap='trim')
    sphere(m, 'trim', (x, y + 1.9, z), 0.3, seg=8, rings=5)



GLYPHS.update({
    'O': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0))],
    'G': [((1, 1), (0, 1)), ((0, 1), (0, 0)), ((0, 0), (1, 0)), ((1, 0), (1, .5)), ((1, .5), (.5, .5))],
    '&': [((1, 0), (.15, .78)), ((.15, .78), (.35, 1)), ((.35, 1), (.6, .82)), ((.6, .82), (0, .32)),
          ((0, .32), (.2, 0)), ((.2, 0), (.6, 0)), ((.6, 0), (1, .45))],
    '.': [((0, .03), (.15, .03)), ((0, .1), (.15, .1))],
})
ADVANCE = {'.': 0.45, ' ': 0.7}


def strokes(m, face, s0, y0, segs, sx, sy, stroke, off, mat):
    """Raised strokes on a face: unit-box segments placed with their origin at (s0, y0), x running toward -s
    (left to right for someone facing the face), scaled sx, sy."""
    for (ax, ay), (bx, by) in segs:
        a = np.array([s0 - ax * sx, y0 + ay * sy]); b = np.array([s0 - bx * sx, y0 + by * sy])
        d = b - a; L = np.linalg.norm(d)
        if L < 1e-6:
            continue
        d = d / L; nn = np.array([-d[1], d[0]]) * stroke / 2
        a, b = a - d * stroke / 2, b + d * stroke / 2
        corners = [a - nn, b - nn, b + nn, a + nn]
        top = [face.at(c[0], c[1], off) for c in corners]
        nrm = np.cross(np.subtract(top[1], top[0]), np.subtract(top[2], top[0]))
        if nrm[0] * face.n[0] + nrm[2] * face.n[1] < 0:
            top = top[::-1]
        m.poly(mat, top)
        for k in range(4):
            c0, c1 = corners[k], corners[(k + 1) % 4]
            m.poly(mat, [face.at(c0[0], c0[1], off - 0.06), face.at(c1[0], c1[1], off - 0.06),
                         face.at(c1[0], c1[1], off), face.at(c0[0], c0[1], off)], two_sided=True)


def text_on(m, face, mid, text, y0, h, pitch, width, stroke, off, fit=None):
    """Lettering with narrow stops and spaces, centred on s = mid; with fit, its letter spacing is scaled so the
    lettering spans exactly fit."""
    if fit:
        xs = text_ink(text, pitch, width)
        k = fit / (max(xs) - min(xs) + stroke)
        pitch, width = pitch * k, width * min(k, 1.15)
    placed = text_place(text, pitch, width)
    xs = [s0 - x * w for ch, s0, w in placed for seg in GLYPHS.get(ch, []) for x, _ in seg]
    shift = mid - (max(xs) + min(xs)) / 2                                 # centre the ink, not the advances (author)
    for ch, s0, w in placed:
        strokes(m, face, s0 + shift, y0, GLYPHS.get(ch, []), w, h, stroke, off, 'text')


def text_ink(text, pitch, width):
    return [s0 - x * w for ch, s0, w in text_place(text, pitch, width) for seg in GLYPHS.get(ch, []) for x, _ in seg]


def text_place(text, pitch, width):
    adv = [ADVANCE.get(ch, 1.0) * pitch for ch in text]
    left, placed, bear = 0.0, [], (pitch - width) / 2
    for ch, a in zip(text, adv):
        if ch == '.':                                                     # stops sit tight against the letter before
            s0 = left + bear - 0.13                                       # (author: no gap between the F and the .)
            placed.append((ch, s0, width))
            left = s0 - 0.15 * width - 0.24 + bear
            continue
        w = width if ch not in ADVANCE else a * 0.8
        placed.append((ch, left - (a - w) / 2, w))
        left -= a
    return placed


def square_and_compasses(m, face, s, yc, size, off):
    """The Masonic square and compasses with the G, on a dark diamond: compasses' hinge up, the square's corner down."""
    r = size / 2
    dia = [face.at(s, yc + r, off - 0.05), face.at(s - r, yc, off - 0.05), face.at(s, yc - r, off - 0.05), face.at(s + r, yc, off - 0.05)]
    nrm = np.cross(np.subtract(dia[1], dia[0]), np.subtract(dia[2], dia[0]))
    if nrm[0] * face.n[0] + nrm[2] * face.n[1] < 0:
        dia = dia[::-1]
    m.poly('emblem_bg', dia)
    k = size * 0.42
    comp = [((0, .95), (-.62, -.75)), ((0, .95), (.62, -.75))]                       # compasses
    sq = [((0, -.9), (-.8, -.1)), ((0, -.9), (.8, -.1)), ((-.08, -.82), (-.72, -.18)), ((.08, -.82), (.72, -.18))]   # square
    segs = [((x0, y0), (x1, y1)) for (x0, y0), (x1, y1) in comp + sq]
    strokes(m, face, s, yc, [((-a, b), (-c, d)) for (a, b), (c, d) in segs], k, k, size * 0.055, off, 'emblem')
    strokes(m, face, s + k * 0.2, yc - k * 0.2, GLYPHS['G'], k * 0.4, k * 0.4, size * 0.045, off, 'emblem')
    sphere(m, 'emblem', face.at(s, yc + k * 0.95, off), size * 0.05, seg=8, rings=4)


def eastern_star(m, face, s, yc, size, off):
    """The Order of the Eastern Star: a five-pointed star, one point down, its points in the order's five colours."""
    R, r = size / 2, size / 2 * 0.42
    cols = ['star_w', 'star_g', 'star_r', 'star_b', 'star_y']           # from the bottom point, round (a guess)
    inner = [(s + r * math.sin(math.radians(36 + 72 * i)), yc - r * math.cos(math.radians(36 + 72 * i))) for i in range(5)]
    for i in range(5):
        a = math.radians(72 * i)
        tip = (s + R * math.sin(a), yc - R * math.cos(a))
        p = [face.at(inner[i - 1][0], inner[i - 1][1], off), face.at(tip[0], tip[1], off), face.at(inner[i][0], inner[i][1], off)]
        m.poly(cols[i], p, two_sided=True)
    m.poly('emblem_bg', [face.at(x, y, off + 0.01) for x, y in inner], two_sided=True)


def build():
    m = Mesh(MATS)
    W, D = plan.W, plan.D
    P = PAD                                                               # every height below is above the pad top
    main = Polygon(plan.MAIN)

    # ---- the low earth pad the house stands on (the photo: four steps down from the porch to the walk)
    top = Polygon([(-5.0, -PD), (W + 5.0, -PD), (W + 5.0, D + 5.0), (-5.0, D + 5.0)])
    foot = grow(top, 4.0)
    rt, rf = ring_of(top), ring_of(foot)
    for i in range(4):
        a, b = rt[i], rt[(i + 1) % 4]; c, d = rf[i], rf[(i + 1) % 4]
        m.poly('dirt', [(c[0], 0.0, c[1]), (d[0], 0.0, d[1]), (b[0], P, b[1]), (a[0], P, a[1])])
    flat(m, 'dirt', rt, P)

    # ---- the walls, base course, string course, the eaves with a soffit sloping up to the wall, the hip roof
    r = ring_of(main)
    walls(m, 'wall', r, P, P + EW)
    walls(m, 'trim', ring_of(grow(main, 0.25)), P, P + 0.9)
    walls(m, 'trim', ring_of(grow(main, 0.22)), P + SB - 0.5, P + SB)
    e = [(-EO, -EO), (W + EO, -EO), (W + EO, D + EO), (-EO, D + EO)]
    ring_e = ring_of(Polygon(e))
    walls(m, 'trim', ring_e, P + EH, P + EH + 0.6)                       # fascia
    wall_r = ring_of(main)
    for i in range(4):                                                    # soffit: fascia bottom up to the wall top
        a, b = ring_e[i], ring_e[(i + 1) % 4]; c, d = wall_r[i], wall_r[(i + 1) % 4]
        m.poly('soffit', [(a[0], P + EH, a[1]), (b[0], P + EH, b[1]), (d[0], P + EW, d[1]), (c[0], P + EW, c[1])], two_sided=True)
    ya, yr = P + EH + 0.6, P + RH
    r0, r1 = (RE, yr, D / 2), (W - RE, yr, D / 2)
    E = {'fl': (-EO, ya, -EO), 'fr': (W + EO, ya, -EO), 'br': (W + EO, ya, D + EO), 'bl': (-EO, ya, D + EO)}
    m.poly('roof', [E['fl'], E['fr'], r1, r0], two_sided=True)            # front slope
    m.poly('roof', [E['br'], E['bl'], r0, r1], two_sided=True)            # back slope
    m.poly('roof', [E['fr'], E['br'], r1], two_sided=True)                # hip ends
    m.poly('roof', [E['bl'], E['fl'], r0], two_sided=True)
    for k in np.arange(-EO + 1.0, W + EO - 0.5, 1.6):                    # standing seams on the long slopes
        if k < RE:
            t = (k + EO) / (RE + EO)
        elif k > W - RE:
            t = (W + EO - k) / (RE + EO)
        else:
            t = 1.0
        for v_e, sgn in ((-EO, 1), (D + EO, -1)):
            vt = v_e + sgn * (D / 2 + EO) * t
            m.cyl('seam', (k, ya + 0.06, v_e), (k, ya + (yr - ya) * t + 0.06, vt), 0.05, seg=4, cap=None)
    m.cyl('trim', r0, r1, 0.25, seg=6, cap='trim')                       # ridge cap
    # the skylight on the front slope (photo) and the two flagpoles
    def slope_y(v):
        return ya + (yr - ya) * (v + EO) / (D / 2 + EO)
    for (u0, u1, v0, v1) in ((17.0, 21.5, 3.0, 5.0),):
        m.poly('glass', [(u0, slope_y(v0) + 0.25, v0), (u1, slope_y(v0) + 0.25, v0), (u1, slope_y(v1) + 0.25, v1), (u0, slope_y(v1) + 0.25, v1)], two_sided=True)
        m.box('trim', u0 - 0.3, u1 + 0.3, slope_y(v0) - 0.2, slope_y(v0) + 0.35, v0 - 0.3, v0)
    for u, v, wave in ((30.0, 6.0, 0.4), (15.0, 6.0, 1.0)):            # poles about 12 ft (photo)
        y0 = slope_y(v)
        y0 -= 4.0                                                          # (flag offsets below were set for a 16 ft pole)
        m.cyl('pole', (u, y0 + 4.0, v), (u, y0 + 16.0, v), 0.13, seg=6, cap='pole')
        sphere(m, 'pole', (u, y0 + 16.2, v), 0.25, seg=8, rings=4)
        fl = 5.5 * wave
        for j, mat in enumerate(['flag', 'flagw'] * 3 + ['flag']):         # stars and stripes, simplified
            ya_, yb_ = y0 + 15.6 - j * 0.5, y0 + 15.6 - (j + 1) * 0.5
            m.poly(mat, [(u, ya_, v), (u, yb_, v), (u + 0.4 * wave, yb_ - 0.6 * (1 - wave) - 0.0, v - fl), (u + 0.4 * wave, ya_ - 0.6 * (1 - wave), v - fl)], two_sided=True)
        m.poly('flagb', [(u + 0.02, y0 + 15.6, v), (u + 0.02, y0 + 13.6, v), (u + 0.18 * wave + 0.02, y0 + 13.6 - 0.3 * (1 - wave), v - fl * 0.45),
                         (u + 0.18 * wave + 0.02, y0 + 15.6 - 0.3 * (1 - wave), v - fl * 0.45)], two_sided=True)

    # ---- doors and windows on the front (camera-match probes), the sides and back assumed
    front = Face((0.0, 0.0), (W, 0.0))
    # symmetric about the centre (the straight-on view, "The Masonic Building", author's copy in sources/user/)
    C = W / 2
    for du, w in ((14.6, 3.8),):                                           # one window a floor each side of the porch
        for c in (C - du, C + du):
            front.window(m, c, w, P + 2.6, P + 8.4)
            front.window(m, c, w, P + 13.8, P + 17.6)
    for c in (C - 3.7, C + 3.7):                                          # two small windows over the balcony
        front.window(m, c, 2.6, P + 14.0, P + 17.6)
    front.window(m, C, 3.4, P + PF, P + 8.6, mat='door')                   # the entrance: glazed doors across the porch
    for c in (C - 3.4, C + 3.4):
        front.window(m, c, 2.2, P + PF, P + 8.6, mat='glass')
    for f in (Face((0.0, D), (0.0, 0.0)), Face((W, 0.0), (W, D))):        # the sides: two bays (from the side photo, approx.)
        for s in (8.0, 17.5):
            f.window(m, s, 3.0, P + 2.6, P + 8.4)
            f.window(m, s, 3.0, P + 13.6, P + 17.6)
    back = Face((W, D), (0.0, D))
    for s in (8.0, 21.0, 34.0):
        back.window(m, s, 3.0, P + 2.6, P + 8.4)
        back.window(m, s, 3.0, P + 13.6, P + 17.6)

    # ---- the porch: floor, steps between cheek blocks, paired Tuscan columns, the lettered entablature, the balcony
    u0, u1 = PU0, PU1
    porch = Polygon([(u0, -PD), (u1, -PD), (u1, 0.0), (u0, 0.0)])
    slab(m, 'step', porch, P - 0.3, P + PF)
    ns = 4; rise = (P + PF) / ns                                          # four steps (straight-on view)
    BW = 3.4                                                              # the blocks under the column pairs
    for j in range(ns):                                                   # steps down to the walk
        y = (P + PF) - (j + 1) * rise
        if y > 1e-3:
            m.box('step', u0 + BW, u1 - BW, 0.0, y, -PD - (j + 1) * 1.0, -PD - j * 1.0)   # centred between the blocks
    for a, b in ((u0, u0 + BW), (u1 - BW, u1)):                           # blocks in line with the column pairs, their
        m.box('trim', a, b, 0.0, P + PF, -PD - ns * 1.0, -PD + 0.2)         # tops level with the porch floor (author)
        m.box('trim', a - 0.1, b + 0.1, P + PF - 0.25, P + PF, -PD - ns * 1.0 - 0.1, -PD)
        urn(m, (a + b) / 2, P + PF, -PD - ns * 1.0 + 1.3)                 # the planters on them (photos)
    cv = -PD + 0.8
    for u in (u1 - CO, u1 - CO - CS, u0 + CO + CS, u0 + CO):
        m.box('trim', u - 0.55, u + 0.55, P + PF, P + PF + 0.4, cv - 0.55, cv + 0.55)          # base
        m.cyl('column', (u, P + PF + 0.4, cv), (u, P + PT - 0.5, cv), 0.42, seg=14, cap=None)
        m.box('trim', u - 0.6, u + 0.6, P + PT - 0.5, P + PT, cv - 0.6, cv + 0.6)              # capital
        m.box('trim', u - 0.55, u + 0.55, P + PF, P + PT - 0.5, -0.32, 0.0)                     # pilaster on the wall (photo)
        m.box('trim', u - 0.7, u + 0.7, P + PF, P + PF + 0.45, -0.45, 0.0)                        # its base
        m.box('trim', u - 0.7, u + 0.7, P + PT - 0.5, P + PT, -0.45, 0.0)                         # its capital
    ent = Polygon([(u0 - 0.3, -PD - 0.3), (u1 + 0.3, -PD - 0.3), (u1 + 0.3, 0.0), (u0 - 0.3, 0.0)])
    slab(m, 'trim', ent, P + PT, P + PT + 1.8, bottom=True)              # architrave and frieze
    slab(m, 'trim', grow(ent, 0.5).intersection(Polygon([(-9, -30), (60, -30), (60, 0), (-9, 0)])), P + PT + 1.8, P + PT + 2.4, bottom=True)
    fr = Face((u0 - 0.3, -PD - 0.3), (u1 + 0.3, -PD - 0.3))
    span = (u1 - CO - CS) - (u0 + CO + CS) - 2 * 0.42 - 2 * 0.3           # between the inner columns (author)
    text_on(m, fr, fr.L / 2, 'A.F. & A.M.  &  O.E.S.', P + PT + 0.6, 0.75, 0.78, 0.55, 0.11, 0.1, fit=span)
    # balcony on the porch roof: balustrade round the front and sides, corner pedestals with the two emblems
    yb = P + PT + 2.4
    bp = [(u0 - 0.3, -0.2), (u0 - 0.3, -PD - 0.3), (u1 + 0.3, -PD - 0.3), (u1 + 0.3, -0.2)]
    rail = [(u0 + 0.2, -0.2), (u0 + 0.2, -PD + 0.2), (u1 - 0.2, -PD + 0.2), (u1 - 0.2, -0.2)]
    railing(m, rail, yb, 2.8, pitch=0.55)
    for a, b in zip(rail, rail[1:]):
        m.box('trim', min(a[0], b[0]) - 0.25, max(a[0], b[0]) + 0.25, yb + 2.8, yb + 3.05, min(a[1], b[1]) - 0.25, max(a[1], b[1]) + 0.25)
    for (pu, pv, wdt) in ((u1 - 0.2, -PD + 0.2, 1.4), (u0 + 0.2, -PD + 0.2, 2.6), (u0 + 0.2, -0.6, 1.2), (u1 - 0.2, -0.6, 1.2)):
        m.box('trim', pu - wdt / 2, pu + wdt / 2, yb, yb + 3.3, pv - 0.7, pv + 0.7)
        m.box('trim', pu - wdt / 2 - 0.15, pu + wdt / 2 + 0.15, yb + 3.3, yb + 3.55, pv - 0.85, pv + 0.85)
    # the square and compasses on the right-hand corner pedestal, facing the walk (photo)
    pf = Face((u0 + 0.2 - 1.3, -PD + 0.2 - 0.7), (u0 + 0.2 + 1.3, -PD + 0.2 - 0.7))
    square_and_compasses(m, pf, pf.L / 2, yb + 1.75, 2.3, 0.12)
    # the Eastern Star on the left-hand corner, standing out from the rail (photo)
    sf = Face((u1 - 1.5, -PD + 0.2 - 0.9), (u1 + 1.1, -PD + 0.2 - 0.9))
    eastern_star(m, sf, sf.L / 2 + 0.2, yb + 2.4, 2.6, 0.15)

    tris, nbytes = write_glb(m, ROOT / 'out' / 'masonic.glb', 0.0, 'masonic', 'masonic-model/build_masonic.py')
    print('triangles', tris, 'bytes', nbytes)
    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the main block's west corner, at the fair ground (the pad is built up from it)",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (along the front, north-east), +Y up, +Z = plan v (toward the back, south-east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'fair model ground at the block (portland-base fair_model model_info.json, 114.7)',
            'heights_ft_above_ground': {'pad': PAD, 'porch_floor': round(PAD + PF, 2), 'string_course': round(PAD + SB, 2),
                                        'eave': round(PAD + EH, 2), 'ridge': round(PAD + RH, 2)},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 129 (June 1905 Sanborn sheet 1), fitted in scripts/plan.py (IoU 0.96)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    build()

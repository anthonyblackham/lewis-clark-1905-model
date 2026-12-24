"""Parametric model of the roast beef sandwich stand on the Trail (expo feature 221; ground plan no. 67), fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.98): a one-storey frame stand fronting east on the
Trail, the Land of the Midnight Sun against its south side and the Carnival of Venice entrance against its north,
with a brick fireplace (the spit roaster) near the front and a narrower back part.
Front: a camera match of UO PH037 00653 (00652 is the same front), data/fitted_dims.json: three open arched bays
between square posts, a plain entablature, a lattice-railed roof deck and a big "HOT ROAST BEEF SANDWICH 10c" sign
on two flagpoles. The centre bay holds the white glazed-brick roaster wall with its spit roaster (00651); the side
bays are open dining rooms with a hanging sign in each. The sides, the back and the inside depths are assumed.

Frame (feet): x = plan u (along the front, south), y up from the ground, z = plan v (toward the back, west).
Seen from the Trail, +u is on the viewer's left. Writes ../out/roast_beef.glb and ../out/placement.json.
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
GRADE = 82.0 if plan.SITE == 48 else 16.8     # the fair model's ground at the front (qgis/terrain/combined_dem.tif, city datum)
FL, OT, CT, RT = D_['FL'], D_['OT'], D_['CT'], D_['RT']
PA, PB = D_['PA'], D_['PB']
SL, SR, ST, SB_, SV = D_['SL'], D_['SR'], D_['ST'], D_['SBt'], D_['SV']
W, D = plan.W, plan.D
if plan.SITE == 48:                  # the same front scaled to the 40 ft stand: three equal bays, the sign centred
    k = W / 50.8
    PA, PB = W - 0.55 - (W - 1.1) / 3, 0.55 + (W - 1.1) / 3
    SL, SR = W / 2 + (SL - SR) / 2 * k, W / 2 - (SL - SR) / 2 * k
POSTS = [0.55, PB, PA, W - 0.55]     # post centres (u)
PW = 1.1                             # post width
DECK = CT - 0.9                      # the roof deck (behind the cornice; the rail stands on it)
BACK_H = 11.0                        # the back part's eaves (assumed)
INNER = 40.0 if plan.SITE == 48 else 28.0     # the dining rooms' back wall (assumed)

MATS = {
    'wall':   ([0.90, 0.89, 0.84, 1], 0.9),    # white-painted boards
    'trim':   ([0.95, 0.94, 0.90, 1], 0.8),
    'post':   ([0.95, 0.94, 0.90, 1], 0.7),
    'inside': ([0.55, 0.52, 0.46, 1], 0.9),    # the dining rooms' shaded walls
    'ceil':   ([0.42, 0.40, 0.36, 1], 0.9),
    'floor':  ([0.58, 0.52, 0.42, 1], 1.0),
    'tile':   ([0.93, 0.93, 0.90, 1], 0.4),    # white glazed brick (00651)
    'iron':   ([0.14, 0.13, 0.12, 1], 0.5),
    'fire':   ([0.55, 0.30, 0.15, 1], 0.6),
    'meat':   ([0.40, 0.24, 0.16, 1], 0.8),
    'brass':  ([0.72, 0.60, 0.32, 1], 0.4),
    'roof':   ([0.40, 0.40, 0.39, 1], 0.9),    # tar and gravel
    'sign':   ([0.16, 0.17, 0.19, 1], 0.8),    # dark boards, white letters
    'text':   ([0.95, 0.94, 0.90, 1], 0.8),
    'paper':  ([0.95, 0.94, 0.88, 1], 0.9),
    'pole':   ([0.93, 0.93, 0.90, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
    'flagw':  ([0.93, 0.92, 0.90, 1], 0.9),
    'flagb':  ([0.20, 0.25, 0.55, 1], 0.9),
    'chair':  ([0.25, 0.20, 0.16, 1], 0.8),
    'cloth':  ([0.92, 0.92, 0.88, 1], 0.9),
    'awn_a':  ([0.62, 0.20, 0.17, 1], 0.9),    # the striped awnings (colours guessed: the photo is sepia)
    'awn_b':  ([0.93, 0.91, 0.85, 1], 0.9),
    'glass':  ([0.15, 0.16, 0.17, 1], 0.3),
    'door':   ([0.22, 0.20, 0.18, 1], 0.7),
    'skirt':  ([0.86, 0.85, 0.80, 1], 0.9),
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



GLYPHS.update({
    'W': [((0, 1), (.25, 0)), ((.25, 0), (.5, .6)), ((.5, .6), (.75, 0)), ((.75, 0), (1, 1))],
    '1': [((.2, .8), (.55, 1)), ((.55, 1), (.55, 0)), ((.2, 0), (.9, 0))],
    '0': [((0, 0), (0, 1)), ((0, 1), (1, 1)), ((1, 1), (1, 0)), ((1, 0), (0, 0))],
    '5': [((1, 1), (0, 1)), ((0, 1), (0, .55)), ((0, .55), (1, .55)), ((1, .55), (1, 0)), ((1, 0), (0, 0))],
    'K': [((0, 0), (0, 1)), ((1, 1), (0, .45)), ((.3, .6), (1, 0))],
    'Y': [((0, 1), (.5, .5)), ((1, 1), (.5, .5)), ((.5, .5), (.5, 0))],
    '¢': [((.9, .7), (.1, .7)), ((.1, .7), (.1, .05)), ((.1, .05), (.9, .05)), ((.5, .9), (.5, -.15))],
})


def text_mat(m, face, mid, text, y0, h, fit, mat, off=0.08, stroke=None):
    """Lettering of one colour fitted to a span: text_on's layout with a chosen material."""
    pitch, width = 1.0, 0.72
    xs = text_ink(text, pitch, width)
    stroke = stroke or h * 0.16
    k = fit / (max(xs) - min(xs) + stroke)
    pitch, width = pitch * k, min(width * k, h * 0.9)
    placed = text_place(text, pitch, width)
    xs = [s0 - x * w for ch, s0, w in placed for seg in GLYPHS.get(ch, []) for x, _ in seg]
    shift = mid - (max(xs) + min(xs)) / 2
    for ch, s0, w in placed:
        strokes(m, face, s0 + shift, y0, GLYPHS.get(ch, []), w, h, stroke, off, mat)


def lattice(m, pts, y0, h, panel=5.8, mat='trim'):
    """The roof deck's rail: posts about every 6 ft, top and bottom rails and an X in each panel (00653)."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b); k = max(1, round(L / panel))
        tube_line(m, mat, (a, y0 + h, b), (c, y0 + h, d), 0.16)
        tube_line(m, mat, (a, y0 + 0.3, b), (c, y0 + 0.3, d), 0.12)
        for i in range(k + 1):
            p = (a + (c - a) * i / k, b + (d - b) * i / k)
            m.box(mat, p[0] - 0.22, p[0] + 0.22, y0, y0 + h + 0.1, p[1] - 0.22, p[1] + 0.22)
            if i < k:
                q = (a + (c - a) * (i + 1) / k, b + (d - b) * (i + 1) / k)
                tube_line(m, mat, (p[0], y0 + 0.3, p[1]), (q[0], y0 + h, q[1]), 0.08)
                tube_line(m, mat, (p[0], y0 + h, p[1]), (q[0], y0 + 0.3, q[1]), 0.08)


def flag(m, x, ytop, z, w=3.0, h=5.0):
    """A flag hanging from the pole top, facing the Trail: thirteen stripes and a blue canton."""
    for i in range(13):
        y1 = ytop - h * i / 13; y0 = ytop - h * (i + 1) / 13
        m.poly('flag' if i % 2 == 0 else 'flagw', [(x, y0, z), (x - w, y0, z), (x - w, y1, z), (x, y1, z)], two_sided=True)
    m.poly('flagb', [(x, ytop - h * 7 / 13, z - 0.02), (x - w * 0.42, ytop - h * 7 / 13, z - 0.02),
                     (x - w * 0.42, ytop, z - 0.02), (x, ytop, z - 0.02)], two_sided=True)


def table(m, u, v):
    m.cyl('chair', (u, FL, v), (u, FL + 2.4, v), 0.1, seg=6, cap=None)
    m.cyl('cloth', (u, FL + 2.4, v), (u, FL + 2.5, v), 1.2, seg=12, cap='cloth')
    for du, dv in ((1.6, 0), (-1.6, 0), (0, 1.6)):
        cu, cv = u + du, v + dv
        m.box('chair', cu - 0.6, cu + 0.6, FL + 1.4, FL + 1.55, cv - 0.6, cv + 0.6)
        m.box('chair', cu - 0.6, cu + 0.6, FL, FL + 3.0, cv - 0.05, cv + 0.05) if dv else \
            m.box('chair', cu - 0.05, cu + 0.05, FL, FL + 3.0, cv - 0.6, cv + 0.6)


def build():
    m = Mesh(MATS)
    main = Polygon(plan.MAIN); back = Polygon(plan.BACK) if plan.BACK else None
    # floor: the stand stands a step up from the Trail's planks
    slab(m, 'floor', main, -1.0, FL)
    if plan.BACK:
        slab(m, 'floor', back, -1.0, FL)
    m.box('trim', -0.3, W + 0.3, FL - 0.15, FL + 0.05, -0.35, 0.0)                    # sill
    # shell: side and back walls to the deck; the back part lower
    r = ring_of(main)
    for (a, b), (c, d) in zip(r, r[1:] + r[:1]):
        if abs(b) < 0.01 and abs(d) < 0.01:
            continue                                                       # the front is open bays + entablature
        m.poly('wall', [(a, FL, b), (c, FL, d), (c, DECK + 0.4, d), (a, DECK + 0.4, b)], two_sided=True)
    flat(m, 'roof', r, DECK)
    if back:
        slab(m, 'wall', back, FL, BACK_H)
        slab(m, 'roof', grow(back, 0.6).difference(main), BACK_H, BACK_H + 0.3, bottom=True)
        for k in range(4):                                                 # the back stairs (Sanborn)
            m.box('trim', 40.0, 45.0, -1.0, FL - k * (FL + 1.0) / 4 + 0.0, 60.4, 60.4 + 1.0 * (4 - k))
    # ---- the front: four posts, arched openings, entablature
    fr = Face((0.0, 0.0), (W, 0.0))
    for u in POSTS:
        m.box('post', u - PW / 2, u + PW / 2, FL, OT, -0.15, 0.6)
        m.box('trim', u - PW / 2 - 0.12, u + PW / 2 + 0.12, FL, FL + 0.6, -0.27, 0.7)   # base
        m.box('trim', u - PW / 2 - 0.15, u + PW / 2 + 0.15, OT - 1.6, OT - 1.3, -0.3, 0.7)  # cap at the spring
    for a, b in zip(POSTS, POSTS[1:]):                                    # quarter-round spandrels at each opening's top
        s0, s1, R = a + PW / 2, b - PW / 2, 1.5
        for sc, sg in ((s0, 1), (s1, -1)):
            pts = [fr.at(sc, OT, 0.02)] + [fr.at(sc + sg * R * (1 - math.sin(t)), OT - R * (1 - math.cos(t)), 0.02) for t in np.linspace(0, math.pi / 2, 9)]
            nrm = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            if nrm[2] > 0:
                pts = pts[::-1]
            m.poly('trim', pts, two_sided=True)
            m.box('trim', min(sc, sc + sg * 0.3), max(sc, sc + sg * 0.3), OT - R, OT, 0.0, 0.6)
    m.box('trim', -0.2, W + 0.2, OT, OT + 0.35, -0.2, 0.6)                 # architrave
    m.box('wall', -0.1, W + 0.1, OT + 0.35, CT - 1.5, -0.08, 0.6)          # frieze
    m.box('trim', -0.25, W + 0.25, CT - 1.5, CT - 0.75, -0.2, 0.6)         # fascia
    m.box('trim', -0.6, W + 0.6, CT - 0.75, CT, -0.85, 0.8)                # cornice
    for u0, u1 in ((-0.6, 0.0), (W, W + 0.6)):                             # the cornice returns along the sides
        m.box('trim', u0, u1, CT - 0.75, CT, -0.85, 2.0)
    m.box('ceil', 0.0, W, OT - 0.02, OT, 0.0, INNER)                       # ceiling over the bays
    # ---- inside: the dining rooms either side, the roaster in the centre
    for u0, u1 in ((POSTS[2] + PW / 2, POSTS[3] - PW / 2), (POSTS[0] + PW / 2, POSTS[1] - PW / 2)):
        m.poly('inside', [(u0, FL, INNER), (u1, FL, INNER), (u1, OT, INNER), (u0, OT, INNER)], two_sided=True)
        mid = (u0 + u1) / 2
        sf = Face((u0 + 0.3, 4.0), (u1 - 0.3, 4.0))
        m.box('sign', u0 + 0.3, u1 - 0.3, 12.6, 14.2, 4.0, 4.15)          # the hanging sign (00653)
        text_mat(m, sf, sf.L / 2, 'HOT ROAST BEEF SANDWICH 10¢', 12.9, 1.0, sf.L - 1.0, 'text', off=0.06)
        cu = mid + 1.5 if u0 > 25 else mid - 1.5                           # "SPECIAL TO DAY COFFEE 5c" card
        cf = Face((cu - 2.0, 4.3), (cu + 2.0, 4.3))
        m.box('paper', cu - 2.0, cu + 2.0, 10.4, 12.0, 4.3, 4.4)
        text_mat(m, cf, cf.L / 2, 'COFFEE 5¢', 10.6, 0.75, 3.2, 'sign', off=0.04)
        for k, v in enumerate((6.0, 12.0, 19.0)):
            for du in ((-4.5, 0.0, 4.5) if u1 - u0 > 14 else (-2.7, 2.7)):
                table(m, mid + du + (1.2 if k % 2 else 0), v)
    for u in (POSTS[1] - PW / 2, POSTS[2] + PW / 2, POSTS[1] + PW / 2, POSTS[2] - PW / 2):
        m.poly('inside', [(u, FL, 0.6), (u, FL, INNER), (u, OT, INNER), (u, OT, 0.6)], two_sided=True)
    c = (POSTS[1] + POSTS[2]) / 2
    TV = 6.0                                                               # the glazed-brick roaster wall
    m.box('tile', c - 4.25, c + 4.25, FL, OT, TV, TV + 4.0)
    for y in np.arange(FL + 0.5, OT, 0.5):                                 # brick joints, faint
        m.box('trim', c - 4.26, c + 4.26, y, y + 0.03, TV - 0.01, TV)
    m.box('iron', c - 2.5, c + 2.5, FL, FL + 7.0, TV - 0.5, TV)            # the roaster's iron front
    m.box('fire', c - 2.2, c + 2.2, FL + 3.4, FL + 6.6, TV - 0.55, TV - 0.4)
    for k in range(11):
        u = c - 2.1 + k * 0.42
        m.box('iron', u - 0.04, u + 0.04, FL + 3.4, FL + 6.6, TV - 0.65, TV - 0.55)
    m.box('sign', c - 2.4, c + 2.4, FL + 0.4, FL + 3.0, TV - 0.6, TV - 0.5)
    lf = Face((c - 2.4, TV - 0.6), (c + 2.4, TV - 0.6))
    text_mat(m, lf, lf.L / 2, 'SANDWICH', FL + 1.6, 0.6, 3.6, 'text', off=0.04)
    text_mat(m, lf, lf.L / 2, '10¢', FL + 0.6, 0.8, 1.6, 'text', off=0.04)
    yb = FL + 11.3                                                         # the hoist bar, chains and roasts (00651)
    m.box('iron', c - 3.0, c + 3.0, yb - 0.15, yb + 0.15, TV - 1.4, TV - 1.1)
    tube_line(m, 'iron', (c - 3.2, FL + 4.4, TV - 1.3), (c + 3.2, FL + 4.4, TV - 1.3), 0.06)   # the spit
    for k, du in enumerate((-1.9, -0.65, 0.65, 1.9)):
        u = c + du
        tube_line(m, 'iron', (u, FL + 5.9, TV - 1.3), (u, yb, TV - 1.25), 0.035)
        m.cyl('meat', (u, FL + 4.2, TV - 1.3), (u, FL + 5.9, TV - 1.3), 0.33, seg=8, cap='meat')
        m.cyl('brass', (u, FL + 3.7, TV - 1.3), (u, FL + 3.85, TV - 1.3), 0.45, seg=10, cap='brass')     # drip pans
    for du in (-3.0, 3.0):                                                 # counterweight chains to the floor
        tube_line(m, 'iron', (c + du, FL + 3.0, TV - 1.25), (c + du, yb, TV - 1.25), 0.035)
    ov = [(c + 2.4 * math.cos(t), FL + 9.6 + 0.9 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
    m.poly('sign', [(u, y, TV - 0.05) for u, y in ov], two_sided=True)     # the oval sign on the tiles
    of = Face((c - 2.4, TV - 0.05), (c + 2.4, TV - 0.05))
    text_mat(m, of, of.L / 2, 'ROAST BEEF', FL + 9.8, 0.45, 3.4, 'text', off=0.03)
    text_mat(m, of, of.L / 2, '10¢', FL + 9.0, 0.55, 1.2, 'text', off=0.03)
    for u in (POSTS[1] + 1.6, POSTS[2] - 1.6):                             # the brass guard rail in front
        m.cyl('brass', (u, FL, 1.0), (u, FL + 3.0, 1.0), 0.12, seg=8, cap='brass')
        sphere(m, 'brass', (u, FL + 3.15, 1.0), 0.18, seg=8, rings=5)
    tube_line(m, 'brass', (POSTS[1] + 1.6, FL + 2.8, 1.0), (POSTS[2] - 1.6, FL + 2.8, 1.0), 0.06)
    # ---- the roof deck: lattice rail round the edge, the big sign on two flagpoles
    lattice(m, [(0.4, D - 0.4), (0.4, 0.3), (W - 0.4, 0.3), (W - 0.4, D - 0.4)], DECK, RT - DECK)
    sg = Face((SR, SV), (SL, SV))
    m.box('sign', SR, SL, SB_, ST, SV, SV + 0.3)
    m.box('trim', SR - 0.15, SL + 0.15, ST - 0.2, ST, SV - 0.06, SV + 0.36)
    m.box('trim', SR - 0.15, SL + 0.15, SB_, SB_ + 0.2, SV - 0.06, SV + 0.36)
    H = ST - SB_
    text_mat(m, sg, sg.L / 2, 'HOT ROAST BEEF', SB_ + H * 0.70, H * 0.20, sg.L * 0.62, 'text')
    text_mat(m, sg, sg.L / 2, 'SANDWICH', SB_ + H * 0.36, H * 0.27, sg.L * 0.82, 'text')
    text_mat(m, sg, sg.L / 2, '10¢', SB_ + H * 0.06, H * 0.24, sg.L * 0.16, 'text')
    for u in (SL + 0.25, SR - 0.25):
        m.cyl('pole', (u, DECK, SV + 0.5), (u, 31.5, SV + 0.5), 0.17, seg=8, cap='pole')
        sphere(m, 'brass', (u, 31.7, SV + 0.5), 0.25, seg=8, rings=5)
        flag(m, u - 0.2 if u > c else u + 3.2, 31.2, SV + 0.4)
    for u in (SL - 3.0, SR + 3.0):                                         # back braces
        tube_line(m, 'trim', (u, DECK, SV + 4.0), (u, ST - 0.5, SV + 0.35), 0.12)
    return m


def roaster(m, c, TV, fl):
    """The glazed-brick roaster wall face and the spit roaster at u = c, its face at v = TV (as in 00651)."""
    m.box('tile', c - 4.25, c + 4.25, fl, OT, TV, TV + 1.0)
    for y in np.arange(fl + 0.5, OT, 0.5):
        m.box('trim', c - 4.26, c + 4.26, y, y + 0.03, TV - 0.01, TV)
    m.box('iron', c - 2.5, c + 2.5, fl, fl + 7.0, TV - 0.5, TV)
    m.box('fire', c - 2.2, c + 2.2, fl + 3.4, fl + 6.6, TV - 0.55, TV - 0.4)
    for k in range(11):
        u = c - 2.1 + k * 0.42
        m.box('iron', u - 0.04, u + 0.04, fl + 3.4, fl + 6.6, TV - 0.65, TV - 0.55)
    m.box('sign', c - 2.4, c + 2.4, fl + 0.4, fl + 3.0, TV - 0.6, TV - 0.5)
    lf = Face((c - 2.4, TV - 0.6), (c + 2.4, TV - 0.6))
    text_mat(m, lf, lf.L / 2, 'SANDWICH', fl + 1.6, 0.6, 3.6, 'text', off=0.04)
    text_mat(m, lf, lf.L / 2, '10¢', fl + 0.6, 0.8, 1.6, 'text', off=0.04)
    yb = fl + 11.0
    m.box('iron', c - 3.0, c + 3.0, yb - 0.15, yb + 0.15, TV - 1.4, TV - 1.1)
    tube_line(m, 'iron', (c - 3.2, fl + 4.4, TV - 1.3), (c + 3.2, fl + 4.4, TV - 1.3), 0.06)
    for du in (-1.9, -0.65, 0.65, 1.9):
        u = c + du
        tube_line(m, 'iron', (u, fl + 5.9, TV - 1.3), (u, yb, TV - 1.25), 0.035)
        m.cyl('meat', (u, fl + 4.2, TV - 1.3), (u, fl + 5.9, TV - 1.3), 0.33, seg=8, cap='meat')
        m.cyl('brass', (u, fl + 3.7, TV - 1.3), (u, fl + 3.85, TV - 1.3), 0.45, seg=10, cap='brass')


def awning(m, a, b, y, out, drop, n=None):
    """A striped awning along the porch front from plan a to b (the porch front line), hung at height y and
    flaring out by `out` while it falls `drop`, with a short scalloped valance (JWpic-000114)."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); s = (b - a) / L; nrm = np.array([s[1], -s[0]])   # outward for a clockwise ring
    n = n or max(4, int(L / 0.8))
    prof = [(0.0, 0.0), (0.45 * out, 0.25 * drop), (0.8 * out, 0.6 * drop), (out, drop)]   # a curved (bell) fall
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        mat = 'awn_a' if i % 2 == 0 else 'awn_b'
        for (o0, d0), (o1, d1) in zip(prof, prof[1:]):
            P = lambda t, o, d: (*(a + s * L * t + nrm * o),)
            p00, p10 = a + s * L * t0 + nrm * o0, a + s * L * t1 + nrm * o0
            p01, p11 = a + s * L * t0 + nrm * o1, a + s * L * t1 + nrm * o1
            m.poly(mat, [(p00[0], y - d0, p00[1]), (p10[0], y - d0, p10[1]), (p11[0], y - d1, p11[1]), (p01[0], y - d1, p01[1])], two_sided=True)
        q0, q1 = a + s * L * t0 + nrm * out, a + s * L * t1 + nrm * out
        m.poly(mat, [(q0[0], y - drop, q0[1]), (q1[0], y - drop, q1[1]), (q1[0], y - drop - 0.7, q1[1]), (q0[0], y - drop - 0.45, q0[1])], two_sided=True)


def siding(m, ring, y0, y1, step=0.75):
    """Weatherboard lines on the walls of a ring (thin trim strips)."""
    for (a, b), (c, d) in zip(ring, ring[1:] + ring[:1]):
        f = Face((a, b), (c, d))
        for y in np.arange(y0 + step, y1, step):
            f.box(m, 'trim', 0.0, f.L, y, y + 0.06, 0.0, 0.05)


def build48():
    """Stand 48, standalone beside the Missouri Building: the Trail stand's deck, sign and roaster on a one-storey
    stand whose north-west front and north-east side are open verandas (dashed on the Sanborn), with round columns,
    a baluster rail, striped awnings and a raised floor (JWpic-000114, the author's crop); the south-west side, toward
    the Missouri Building, is plastered (Sanborn) with windows; the back part is the kitchen."""
    m = Mesh(MATS)
    F = 2.0                                  # the floor: about 2 ft up on a skirt (crop)
    PV, PU = 8.0, 9.0                        # veranda depths: across the front, along the north-east side
    main = Polygon(plan.MAIN)
    slab(m, 'skirt', main, -1.0, F)
    room = [(0.0, PV), (W - PU, PV), (W - PU, D), (0.0, D)]
    rr = ring_of(Polygon(room))
    walls(m, 'wall', rr, F, DECK + 0.4)
    siding(m, rr, F, DECK)
    flat(m, 'ceil', [(0.0, 0.0), (W, 0.0), (W, D), (0.0, D)], OT, down=True)            # veranda ceiling
    for (a0, a1, b0, b1) in ((0.0, W, -0.25, 0.25), (W - 0.25, W + 0.25, 0.0, D)):      # entablature round the verandas
        m.box('trim', a0 - 0.2, a1 + 0.2, OT, OT + 0.35, b0 - 0.2, b1 + 0.2)
        m.box('wall', a0 - 0.1, a1 + 0.1, OT + 0.35, CT - 1.5, b0 - 0.08, b1 + 0.08)
        m.box('trim', a0 - 0.25, a1 + 0.25, CT - 1.5, CT - 0.75, b0 - 0.2, b1 + 0.2)
        m.box('trim', a0 - 0.6, a1 + 0.6, CT - 0.75, CT, b0 - 0.85, b1 + 0.85)
    for (a0, a1, b0, b1) in ((-0.6, 0.0, -0.85, D), (0.0, W, D - 0.2, D + 0.85)):       # cornice along the closed sides
        m.box('trim', a0, a1, CT - 0.75, CT, b0, b1)
    for (a0, a1, b0, b1) in ((-0.1, 0.0, 0.0, D), (0.0, W, D, D + 0.1)):
        m.box('wall', a0, a1, OT, CT - 0.75, b0, b1)
    flat(m, 'roof', [(0.0, 0.0), (W, 0.0), (W, D), (0.0, D)], DECK)
    # columns: round, along the front and the north-east side
    # six front columns, so a bay (not a column) is over the steps
    cols = [(u, 0.6) for u in np.linspace(0.6, W - 0.6, 6)] + [(W - 0.6, v) for v in np.linspace(0.6, D - 0.6, 7)[1:]]
    for u, v in cols:
        m.cyl('post', (u, F, v), (u, OT, v), 0.5, seg=12, cap=None)
        m.cyl('trim', (u, F, v), (u, F + 0.5, v), 0.68, seg=12, cap='trim')
        m.cyl('trim', (u, OT - 0.6, v), (u, OT, v), 0.7, seg=12, cap='trim')
    # baluster rail between the columns, open at the steps in the middle of the front
    cf = [c for c in cols if c[1] < 1]; cs = sorted([c for c in cols if c[0] > W - 1], key=lambda c: c[1])
    mid = W / 2
    for (u0, v0), (u1, v1) in zip(cf, cf[1:]):
        if u0 < mid < u1:
            continue
        railing(m, [(u0 + 0.6, v0), (u1 - 0.6, v1)], F, 3.0, pitch=0.45)
    for (u0, v0), (u1, v1) in zip(cs, cs[1:]):
        railing(m, [(u0, v0 + 0.6), (u1, v1 - 0.6)], F, 3.0, pitch=0.45)
    sb = next((u0, u1) for (u0, _), (u1, _) in zip(cf, cf[1:]) if u0 < mid < u1)
    for k in range(4):                                                     # steps down to the walk, the bay's full width
        m.box('trim', sb[0] + 0.5, sb[1] - 0.5, -1.0, F - (k + 1) * F / 4, -0.9 * (k + 1), 0.6)
    railing(m, [(0.6, 1.2), (0.6, PV)], F, 3.0, pitch=0.45)                # the veranda ends: rails close the drops
    railing(m, [(W - 1.2, D - 0.6), (W - PU, D - 0.6)], F, 3.0, pitch=0.45)
    # striped awnings between the front columns and along the side (crop)
    for (u0, v0), (u1, v1) in zip(cf, cf[1:]):
        awning(m, (u0 + 0.5, 0.0), (u1 - 0.5, 0.0), OT - 0.8, 3.2, 3.0)    # a -> b along +u: flares out (-v), over the walk
    for (u0, v0), (u1, v1) in zip(cs, cs[1:]):
        awning(m, (W, v0 + 0.5), (W, v1 - 0.5), OT - 0.8, 3.2, 3.0)
    # the front wall behind the veranda: the roaster in the middle, doors and notice boards either side
    fr = Face((0.0, PV), (W - PU, PV))
    c = (W - PU) / 2
    roaster(m, c, PV - 0.05, F)
    for s0 in (c - 9.0, c + 9.0):
        fr.quad(m, 'door', s0 - 1.6, s0 + 1.6, F, F + 8.0, 0.06)
        fr.box(m, 'trim', s0 - 2.0, s0 + 2.0, F + 8.0, F + 8.5, 0.0, 0.25)
        fr.quad(m, 'glass', s0 - 1.3, s0 + 1.3, F + 5.0, F + 7.6, 0.1)
    for s0 in (2.5, W - PU - 2.5):
        fr.box(m, 'sign', s0 - 1.3, s0 + 1.3, F + 4.0, F + 7.0, 0.0, 0.12)                # notice boards (crop)
    # hanging signs in the veranda
    for s0 in (c - 9.0, c + 9.0):
        sf = Face((s0 - 5.0, 1.5), (s0 + 5.0, 1.5))
        m.box('sign', s0 - 5.0, s0 + 5.0, OT - 2.4, OT - 1.2, 1.5, 1.62)
        text_mat(m, sf, sf.L / 2, 'HOT ROAST BEEF 10¢', OT - 2.15, 0.75, 9.0, 'text', off=0.06)
    # the side verandas' wall: doors into the dining room, windows between
    sd = Face((W - PU, PV), (W - PU, D))
    for k, s0 in enumerate(np.arange(5.0, sd.L - 3.0, 9.0)):
        if k % 2 == 0:
            sd.quad(m, 'door', s0 - 1.6, s0 + 1.6, F, F + 8.0, 0.06)
        else:
            sd.window(m, s0, 3.0, F + 3.0, F + 9.0)
    # the plastered south-west side and the back: sash windows; a door and a stovepipe at the kitchen
    sw = Face((0.0, D), (0.0, PV))
    for s0 in np.arange(6.0, sw.L - 2.0, 10.0):
        sw.window(m, s0, 3.0, F + 3.0, F + 9.0)
    bk = Face((W - PU, D), (0.0, D))
    bk.quad(m, 'door', 6.0, 9.2, F, F + 7.5, 0.06)
    bk.window(m, 18.0, 3.0, F + 3.5, F + 8.5)
    for k in range(3):
        m.box('trim', 5.5, 9.7, -1.0, F - (k + 1) * F / 3, D, D + 1.0 * (3 - k))
    m.cyl('iron', (8.0, DECK, D - 6.0), (8.0, DECK + 7.0, D - 6.0), 0.4, seg=8, cap='iron')
    # the roof deck: lattice rail all round with ball finials at the corners (crop), the big sign and flags
    lattice(m, [(0.4, D - 0.4), (0.4, 0.3), (W - 0.4, 0.3), (W - 0.4, D - 0.4), (0.4, D - 0.4)], DECK, RT - DECK)
    for u, v in ((0.4, 0.3), (W - 0.4, 0.3), (W - 0.4, D - 0.4), (0.4, D - 0.4)):
        m.box('trim', u - 0.4, u + 0.4, DECK, RT + 0.3, v - 0.4, v + 0.4)
        sphere(m, 'trim', (u, RT + 0.65, v), 0.38, seg=10, rings=6)
    sg = Face((SR, SV), (SL, SV))
    m.box('sign', SR, SL, SB_, ST, SV, SV + 0.3)
    m.box('trim', SR - 0.15, SL + 0.15, ST - 0.2, ST, SV - 0.06, SV + 0.36)
    m.box('trim', SR - 0.15, SL + 0.15, SB_, SB_ + 0.2, SV - 0.06, SV + 0.36)
    H = ST - SB_
    text_mat(m, sg, sg.L / 2, 'HOT ROAST BEEF', SB_ + H * 0.70, H * 0.20, sg.L * 0.62, 'text')
    text_mat(m, sg, sg.L / 2, 'SANDWICH', SB_ + H * 0.36, H * 0.27, sg.L * 0.82, 'text')
    text_mat(m, sg, sg.L / 2, '10¢', SB_ + H * 0.06, H * 0.24, sg.L * 0.16, 'text')
    for u in (SL + 0.25, SR - 0.25):
        m.cyl('pole', (u, DECK, SV + 0.5), (u, 31.5, SV + 0.5), 0.17, seg=8, cap='pole')
        sphere(m, 'brass', (u, 31.7, SV + 0.5), 0.25, seg=8, rings=5)
        flag(m, u - 0.2 if u > W / 2 else u + 3.2, 31.2, SV + 0.4)
    for u in (SL - 3.0, SR + 3.0):
        tube_line(m, 'trim', (u, DECK, SV + 4.0), (u, ST - 0.5, SV + 0.35), 0.12)
    return m


def main():
    m = build48() if plan.SITE == 48 else build()
    tag = '_48' if plan.SITE == 48 else ''
    od = ROOT / 'f48' / 'out' if tag else ROOT / 'out'     # stand 48 in its own out folder, so the viewers find its placement.json
    od.mkdir(parents=True, exist_ok=True)
    tris, nbytes = write_glb(m, od / f'roast_beef{tag}.glb', 0.0, f'roast_beef{tag or "_trail"}', 'roast-beef-model/build_roast_beef.py')
    print('triangles', tris, 'bytes', nbytes)
    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the front's north corner, at GRADE",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (along the front, south), +Y up, +Z = plan v (toward the back, west). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': "the fair model's ground at the front (qgis/terrain/combined_dem.tif, city datum)",
            'heights_ft_above_grade': {'floor': FL, 'opening_top': round(OT, 2), 'cornice_top': round(CT, 2),
                                       'rail_top': round(RT, 2), 'sign_top': round(ST, 2)},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 221 (June 1905 Sanborn sheet 2, Trail panel), fitted in scripts/plan.py (IoU 0.98)'}
    if plan.SITE == 48:
        info['origin_note'] = "GLB origin = plan (u 0, v 0): the front's south-west corner, at GRADE"
        info['glb_axes'] = 'GLB +X = plan u (along the front, north-east), +Y up, +Z = plan v (toward the back, south-east). Metres.'
        info['grade_note'] = "the fair model's ground at the front (qgis/terrain/combined_dem.tif, city datum; next to the Missouri Building's 81.7)"
        info['plan_source'] = 'qgis/expo-model.gpkg buildings feature 48 (June 1905 Sanborn sheet 1); the Trail stand (feature 221) copied onto it'
    json.dump(info, open(od / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

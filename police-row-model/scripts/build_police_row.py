"""Parametric model of the row of the Ambulance, Armory and Police Station (expo features 66, 64, 366): one long,
low building at the north end of the entrance row, east of the main entrance plaza.

Plan: the three June 1905 Sanborn outlines joined, 144.6 x 16.2 ft (scripts/plan.py, IoU 0.98). Heights: a camera
match of UO PH037 00865 (the women's drill team on the entrance plaza), data/fitted_dims.json: wall top 17.9 ft,
ridge 26.8 ft. The roof is red like the fire station's (author). The west front, from that photo: eleven bays between plain pilasters, each with a glazed half-round
lunette under a bracketed eave and a small plaque below it; doors in the 2nd, 4th, 6th and 8th bays from the south and
windows in bays 1, 3 and 5 from the north; bay 2 from the north is a door behind a statue, between two windows (author); a wide doorway in the south end. A hip roof.
The east side and the north end are not photographed: lunettes repeat round the back, with plain walls below.

Frame (feet): x = plan u (north), y up from GRADE, z = plan v (east). Writes ../out/police_row.glb + placement.json.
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
import plan  # noqa: E402

D_ = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
EH, RH = D_['EH'], D_['RH']
W, D = plan.W, plan.D
GRADE = 85.0                 # the fair DEM along the front (84.4-85.9)
NB = 11                      # bays along the long sides (photo: eleven lunettes)
BAY = W / NB
PIL = 2.6                    # pilaster width (photo: the lunettes fill ~9.4 ft of each 12 ft bay)
LR = 0.38 * (plan.W / NB)    # lunette radius: ~3/4 of the bay (photo)
SPRING = 17.4 - LR           # the springing line: the crown just under the wall top (photo)
BASE = 1.0
OVER = 2.0                   # eave overhang

MATS = {
    'wall':   ([0.90, 0.89, 0.85, 1], 0.9),     # staff, white
    'trim':   ([0.95, 0.94, 0.91, 1], 0.8),
    'roof':   ([0.62, 0.22, 0.15, 1], 0.7),     # red, as the fire station next door (entrance-model 'roofred'; author)
    'glass':  ([0.15, 0.16, 0.17, 1], 0.3),
    'sash':   ([0.93, 0.92, 0.88, 1], 0.7),
    'door':   ([0.33, 0.30, 0.26, 1], 0.8),
    'plaque': ([0.80, 0.78, 0.72, 1], 0.9),
    'awning': ([0.78, 0.74, 0.64, 1], 0.9),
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
        """A box aligned with the face (the octagon's diagonals too), faces wound outward."""
        P = {(i, j, k): self.at((s0, s1)[i], (y0, y1)[j], (off0, off1)[k]) for i in (0, 1) for j in (0, 1) for k in (0, 1)}
        c = np.mean(list(P.values()), axis=0)
        for q in ([(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [(0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)],
                  [(0, 0, 0), (0, 0, 1), (0, 1, 1), (0, 1, 0)], [(1, 0, 0), (1, 0, 1), (1, 1, 1), (1, 1, 0)],
                  [(0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)], [(0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)]):
            pts = [P[k] for k in q]
            n = np.cross(np.subtract(pts[1], pts[0]), np.subtract(pts[2], pts[0]))
            if np.dot(n, np.mean(pts, axis=0) - c) < 0:
                pts = pts[::-1]
            m.poly(mat, pts)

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



GLYPHS.update({
    'X': [((0, 0), (1, 1)), ((0, 1), (1, 0))],
    'K': [((0, 0), (0, 1)), ((1, 1), (0, .45)), ((.3, .6), (1, 0))],
})



def lunette(m, f, s):
    """A glazed half-round window: frame ring, glass, a sill bar and radiating muntins (photo)."""
    f.arch_poly(m, 'trim', s, 2 * LR, SPRING - 0.3, SPRING, 0.06)
    f.arch_poly(m, 'glass', s, 2 * LR - 0.8, SPRING, SPRING, 0.12)
    f.box(m, 'trim', s - LR - 0.2, s + LR + 0.2, SPRING - 0.45, SPRING, 0.0, 0.35)
    r = LR - 0.4
    for k in range(1, 6):
        a = math.pi * k / 6
        tube_line(m, 'sash', f.at(s, SPRING, 0.16), f.at(s + r * math.cos(a), SPRING + r * math.sin(a), 0.16), 0.06)
    for k in (-1, 1):                                                       # mullions under the arch
        f.box(m, 'sash', s + k * r / 2 - 0.06, s + k * r / 2 + 0.06, SPRING, SPRING + r * 0.85, 0.12, 0.2)
    f.box(m, 'sash', s - r, s + r, SPRING + r * 0.45 - 0.06, SPRING + r * 0.45 + 0.06, 0.12, 0.2)


def door(m, f, s, w=4.0, h=9.0, glazed=False):
    f.box(m, 'trim', s - w / 2 - 0.45, s + w / 2 + 0.45, BASE, h + 0.5, 0.0, 0.2)
    f.quad(m, 'glass' if glazed else 'door', s - w / 2, s + w / 2, BASE, h, 0.22)
    f.box(m, 'trim', s - 0.05, s + 0.05, BASE, h, 0.22, 0.3)


def window(m, f, s, y0, y1, w=3.4, awning=False):
    f.box(m, 'trim', s - w / 2 - 0.35, s + w / 2 + 0.35, y0 - 0.4, y1 + 0.35, 0.0, 0.2)
    f.quad(m, 'glass', s - w / 2, s + w / 2, y0, y1, 0.22)
    f.box(m, 'sash', s - w / 2, s + w / 2, (y0 + y1) / 2 - 0.06, (y0 + y1) / 2 + 0.06, 0.22, 0.3)
    if awning:
        a, b = f.at(s - w / 2 - 0.6, y1 + 0.9, 0.2), f.at(s + w / 2 + 0.6, y1 + 0.9, 0.2)
        c, d = f.at(s + w / 2 + 0.6, y1 - 1.3, 2.6), f.at(s - w / 2 - 0.6, y1 - 1.3, 2.6)
        m.poly('awning', [a, b, c, d], two_sided=True)


def build():
    m = Mesh(MATS)
    rect = Polygon([(0, 0), (W, 0), (W, D), (0, D)])
    slab(m, 'trim', grow(rect, 0.3), -1.0, BASE)
    walls(m, 'wall', ring_of(rect), BASE, EH)
    front = Face((0.0, 0.0), (W, 0.0))        # west, s = u, normal -v
    back = Face((W, D), (0.0, D))             # east
    south = Face((0.0, D), (0.0, 0.0))        # normal -u
    north = Face((W, 0.0), (W, D))
    assert front.n[1] < 0 and back.n[1] > 0 and south.n[0] < 0 and north.n[0] > 0
    for f in (front, back):
        for k in range(NB + 1):                                             # pilasters with caps and bases
            s = k * BAY
            s0, s1 = max(0.0, s - PIL / 2), min(f.L, s + PIL / 2)
            f.box(m, 'wall', s0, s1, BASE, EH - 0.5, 0.0, 0.3)
            f.box(m, 'trim', s0 - 0.15, s1 + 0.15, EH - 0.5, EH, 0.0, 0.45)
            f.box(m, 'trim', s0 - 0.1, s1 + 0.1, BASE, BASE + 0.8, 0.0, 0.4)
        for k in range(NB):
            lunette(m, f, (k + 0.5) * BAY)
            f.box(m, 'plaque', (k + 0.5) * BAY - 1.6, (k + 0.5) * BAY + 1.6, 9.7, 11.0, 0.0, 0.12)   # plaques (photo)
    for f in (south, north):
        f.box(m, 'wall', 0.0, PIL / 2, BASE, EH - 0.5, 0.0, 0.3); f.box(m, 'wall', f.L - PIL / 2, f.L, BASE, EH - 0.5, 0.0, 0.3)
    # the west front's openings, by bay from the north (photo)
    bc = lambda k: W - (k - 0.5) * BAY
    window(m, front, bc(1), 5.9, 9.4)
    window(m, front, bc(3), 5.9, 9.4, awning=True)
    window(m, front, bc(5), 3.7, 8.3)
    for k, g in ((2, False), (4, False), (6, False), (8, True), (10, False)):   # every other bay from the south's second; bay 2's is behind the statue (author)
        door(m, front, bc(k), glazed=g)
    # the south end: a wide doorway (photo); the north end and the back: one door each (assumed)
    door(m, south, D / 2, w=7.0, h=9.6)
    door(m, north, D / 2)
    door(m, back, W / 2)
    # frieze band and bracketed eave
    for f in (front, back, south, north):
        f.box(m, 'trim', -0.2, f.L + 0.2, EH, EH + 0.25, 0.0, 0.5)               # bed moulding at the wall top
        n = int(f.L / 2.0)
        for k in range(n + 1):
            s = f.L * k / n
            f.box(m, 'trim', s - 0.15, s + 0.15, EH, EH + 0.7, 0.25, OVER - 0.2)     # eave brackets (photo)
    # hip roof
    e = [(-OVER, -OVER), (W + OVER, -OVER), (W + OVER, D + OVER), (-OVER, D + OVER)]
    r0, r1 = (D / 2, D / 2), (W - D / 2, D / 2)
    y0 = EH + 0.8; yr = RH
    P = lambda p, y: (p[0], y, p[1])
    m.poly('roof', [P(e[0], y0), P(e[1], y0), P(r1, yr), P(r0, yr)], two_sided=True)       # west slope
    m.poly('roof', [P(e[2], y0), P(e[3], y0), P(r0, yr), P(r1, yr)], two_sided=True)       # east
    m.poly('roof', [P(e[3], y0), P(e[0], y0), P(r0, yr)], two_sided=True)                  # south hip
    m.poly('roof', [P(e[1], y0), P(e[2], y0), P(r1, yr)], two_sided=True)                  # north hip
    for a in e:
        tube_line(m, 'trim', P(a, y0 + 0.1), P(r0 if a[0] < 0 else r1, yr + 0.1), 0.12)
    tube_line(m, 'trim', P(r0, yr + 0.1), P(r1, yr + 0.1), 0.15)
    for a, b in zip(e, e[1:] + e[:1]):                                       # fascia
        m.poly('trim', [P(a, y0 - 0.5), P(b, y0 - 0.5), P(b, y0), P(a, y0)], two_sided=True)
        m.poly('trim', [P(a, y0 - 0.5), P(b, y0 - 0.5), (b[0] - np.sign(b[0] - W / 2) * OVER, y0 - 0.5, b[1] - np.sign(b[1] - D / 2) * OVER),
                        (a[0] - np.sign(a[0] - W / 2) * OVER, y0 - 0.5, a[1] - np.sign(a[1] - D / 2) * OVER)], two_sided=True)
    return m


def main():
    m = build()
    tris, nbytes = write_glb(m, ROOT / 'out' / 'police_row.glb', 0.0, 'police_row', 'police-row-model/build_police_row.py')
    print('triangles', tris, 'bytes', nbytes)
    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the west front's south corner, at GRADE",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (north), +Y up, +Z = plan v (east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'the fair DEM along the front (qgis/terrain/combined_dem.tif, city datum)',
            'heights_ft_above_grade': {'wall_top': EH, 'ridge': RH, 'lunette_springing': SPRING},
            'plan_source': 'qgis/expo-model.gpkg buildings features 66, 64, 366 (June 1905 Sanborn sheet 1), joined in scripts/plan.py (IoU 0.98)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

"""Parametric model of the Colorado Building ("Colorado Agricultural Exhibit"; expo feature 46; ground plan no. 23).

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.96): a one-storey plastered octagon about 42 x 41 ft,
made symmetric about its west front. Heights: a camera match of MCL JWpic-000115 (UO PH037 00483 and UW AWC2806 are
the same moment; Sights & Scenes p. 54 is the other front corner), data/fitted_dims.json.

The octagon is whole; a pedimented portico is added onto its west face: square piers at the octagon's front corners,
two Ionic columns in antis, a "COLORADO" frieze, two steps; the double door and X-barred transom are in the
octagon's own wall. The portico's projection (PD) is read from the piers' sides in Sights & Scenes p. 54. The diagonal faces either side carry
"COLORADO / AGRICULTURAL EXHIBIT" on a tall attic band over a cornice, and a triple window with X-barred upper sashes
in a dark frame. A low octagonal hip roof of standing-seam metal rises to a flagpole. The north, south and back faces
are not photographed: their windows repeat the diagonals', the back door is assumed.

Frame (feet): x = plan u (along the front, north), y up from the ground, z = plan v (toward the back, east).
Seen from the front, +u is on the viewer's left. Writes ../out/colorado.glb and ../out/placement.json.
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
GRADE = 80.6                 # the fair model's ground at the front (qgis/terrain/combined_dem.tif, city datum)
PC, CB, AT, PE, PA = D_['PC'], D_['CB'], D_['AT'], D_['PE'], D_['PA']
F, CU, CV, D, FC = plan.F, plan.CU, plan.CV, plan.D, plan.FC
FL = 1.6                     # the floor: two steps up (photo)
BASE = 1.2                   # the plinth
RISE = 6.5                   # the hip roof's rise from the attic top to the apex (photo, about 3.5 in 12)
PIER = 3.5                   # the front piers' width (photo)
PD = 3.5                     # the portico's projection from the octagon (Sights & Scenes p. 54 shows the piers' sides at ~2-3 ft)

MATS = {
    'wall':   ([0.90, 0.89, 0.84, 1], 0.9),    # staff (plaster), white
    'trim':   ([0.95, 0.94, 0.90, 1], 0.8),
    'dark':   ([0.30, 0.27, 0.23, 1], 0.8),    # the dark-painted cornices, bands and window frames
    'column': ([0.95, 0.94, 0.90, 1], 0.7),
    'roof':   ([0.42, 0.42, 0.41, 1], 0.5),    # standing-seam metal
    'seam':   ([0.52, 0.52, 0.50, 1], 0.5),
    'glass':  ([0.14, 0.15, 0.16, 1], 0.3),
    'curtain': ([0.86, 0.84, 0.78, 1], 0.9),
    'door':   ([0.20, 0.18, 0.16, 1], 0.7),
    'text':   ([0.22, 0.21, 0.20, 1], 0.9),
    'pole':   ([0.93, 0.93, 0.90, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
    'flagw':  ([0.93, 0.92, 0.90, 1], 0.9),
    'flagb':  ([0.20, 0.25, 0.55, 1], 0.9),
    'step':   ([0.80, 0.78, 0.72, 1], 0.9),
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


def ring():
    return [tuple(p) for p in plan.OCT]


def faces(inset=0.0):
    """Each wall face as (Face, name); clockwise in plan so the normals point out."""
    r = [tuple(p) for p in plan.OCT]                                       # OCT's own order puts Face.n outward
    return [Face(r[i], r[(i + 1) % len(r)]) for i in range(len(r))]


def which(f):
    """front / nw / sw / north / south / back / ne / se from a face's outward normal."""
    nu, nv = f.n
    if nv < -0.9: return 'front'
    if nv > 0.9: return 'back'
    if nu > 0.9: return 'north'
    if nu < -0.9: return 'south'
    if nv < 0: return 'nw' if nu > 0 else 'sw'
    return 'ne' if nu > 0 else 'se'


def triple_window(m, f, s, y0, y1, w=10.6):
    """Three sashes in one dark frame, the upper sashes X-barred, curtains behind (photo)."""
    f.box(m, 'dark', s - w / 2 - 0.4, s + w / 2 + 0.4, y0 - 0.35, y1 + 0.35, 0.0, 0.18)
    f.box(m, 'dark', s - w / 2 - 0.7, s + w / 2 + 0.7, y0 - 0.55, y0 - 0.3, 0.0, 0.45)    # sill
    sw = w / 3
    for k in range(3):
        a = s - w / 2 + k * sw
        f.quad(m, 'curtain', a + 0.25, a + sw - 0.25, y0 + 0.15, y1 - 0.15, 0.2)
        f.box(m, 'trim', a + 0.15, a + sw - 0.15, y0 + 0.1, y0 + 0.25, 0.18, 0.26)
        f.box(m, 'trim', a + 0.15, a + sw - 0.15, y1 - 0.25, y1 - 0.1, 0.18, 0.26)
        f.box(m, 'trim', a + 0.15, a + 0.3, y0 + 0.1, y1 - 0.1, 0.18, 0.26)
        f.box(m, 'trim', a + sw - 0.3, a + sw - 0.15, y0 + 0.1, y1 - 0.1, 0.18, 0.26)
        ym = y0 + (y1 - y0) * 0.45
        f.box(m, 'trim', a + 0.15, a + sw - 0.15, ym - 0.08, ym + 0.08, 0.18, 0.26)        # meeting rail
        for (s0, t0), (s1, t1) in (((a + 0.3, ym), (a + sw - 0.3, y1 - 0.25)), ((a + 0.3, y1 - 0.25), (a + sw - 0.3, ym))):
            p, q = np.array(f.at(s0, t0, 0.24)), np.array(f.at(s1, t1, 0.24))
            tube_line(m, 'trim', tuple(p), tuple(q), 0.05)                                 # the X bars
        tube_line(m, 'trim', f.at(a + sw / 2, y0 + 0.25, 0.24), f.at(a + sw / 2, ym, 0.24), 0.04)


def ionic(m, u, v, y0, y1, r=0.8):
    m.cyl('column', (u, y0, v), (u, y0 + 0.5, v), r + 0.25, seg=16, cap='column')
    m.cyl('column', (u, y0 + 0.5, v), (u, y1 - 0.7, v), r, seg=16, cap=None)
    m.box('column', u - r - 0.1, u + r + 0.1, y1 - 0.7, y1 - 0.2, v - r - 0.1, v + r + 0.1)
    for su in (-1, 1):                                                     # volutes
        m.cyl('column', (u + su * (r + 0.05), y1 - 0.45, v - r - 0.15), (u + su * (r + 0.05), y1 - 0.45, v + r + 0.15), 0.3, seg=10, cap='column')
    m.box('column', u - r - 0.35, u + r + 0.35, y1 - 0.2, y1, v - r - 0.3, v + r + 0.3)   # abacus


def build():
    m = Mesh(MATS)
    oct_ = Polygon(plan.OCT)
    # the octagon: plinth and walls all round; the portico is added onto its west face
    slab(m, 'trim', grow(oct_, 0.3), -1.0, BASE)
    walls(m, 'wall', ring_of(oct_), BASE, CB)
    q = -PD                                                                # the portico's front
    m.box('step', 0.0, F, -1.0, FL, q, 0.0)                                # the portico floor
    for k in range(2):                                                     # two steps between the piers (photo)
        m.box('step', PIER, F - PIER, -1.0, FL - (k + 1) * FL / 2, q - 1.0 * (k + 1), q)
    m.box('wall', PIER, F - PIER, PC - 0.5, PC, q, 0.0)                    # the portico ceiling beam
    m.box('trim', PIER, F - PIER, PC - 0.55, PC - 0.5, q, 0.0)             # its soffit
    # the doorway in the octagon's own front wall: double door with a glazed, X-barred transom (photo)
    fv = Face((0.0, 0.0), (F, 0.0))                                        # normal out of the front (-v)
    dw = 8.3
    fv.box(m, 'dark', FC - dw / 2 - 0.5, FC + dw / 2 + 0.5, FL, 14.3, 0.0, 0.25)
    fv.quad(m, 'glass', FC - dw / 2, FC + dw / 2, FL, 10.0, 0.3)
    fv.quad(m, 'curtain', FC - dw / 2 + 0.2, FC - 0.2, 10.4, 13.9, 0.3)
    fv.quad(m, 'curtain', FC + 0.2, FC + dw / 2 - 0.2, 10.4, 13.9, 0.3)
    for s0, s1 in ((FC - dw / 2 + 0.3, FC - 0.3), (FC + 0.3, FC + dw / 2 - 0.3)):
        tube_line(m, 'trim', fv.at(s0, 10.5, 0.35), fv.at(s1, 13.8, 0.35), 0.05)
        tube_line(m, 'trim', fv.at(s0, 13.8, 0.35), fv.at(s1, 10.5, 0.35), 0.05)
    fv.box(m, 'dark', FC - dw / 2, FC + dw / 2, 10.0, 10.35, 0.0, 0.45)   # transom bar
    # the portico: square piers at the octagon's front corners, two Ionic columns in antis, the frieze, the pediment
    for u0, u1 in ((0.0, PIER), (F - PIER, F)):
        m.box('wall', u0, u1, BASE, PC - 0.5, q, 0.0)
        m.box('dark', u0 - 0.15, u1 + 0.15, PC - 0.5, PC, q - 0.15, 0.0)   # pier cap
        m.box('trim', u0 - 0.2, u1 + 0.2, 0.0, BASE + 0.3, q - 0.2, 0.0)   # pier base
    for u in (PIER + 1.3, F - PIER - 1.3):
        ionic(m, u, q + 1.0, FL, PC)
    m.box('trim', -0.2, F + 0.2, PC, PE - 0.35, q - 0.3, 0.0)              # entablature: the frieze
    ff = Face((-0.2, q - 0.3), (F + 0.2, q - 0.3))
    m.box('trim', PIER + 0.4, F - PIER - 0.4, PC + 0.45, PE - 0.75, q - 0.42, q - 0.3)   # the name board
    text_mat(m, ff, ff.L / 2, 'COLORADO', PC + 0.55, 1.05, F - 2 * PIER - 2.2, 'text', off=0.18, stroke=0.24)
    for su0, su1 in ((-0.7, F + 0.7),):
        m.box('dark', su0, su1, PE - 0.35, PE, q - 0.9, 0.0)               # pediment cornice, returning to the wall
    m.box('dark', -0.5, F + 0.5, PE - 0.8, PE - 0.35, q - 0.55, 0.0)       # bed moulding
    for k in range(int(F / 1.2)):                                          # dentils (photo)
        u = 0.3 + k * 1.2
        m.box('dark', u, u + 0.45, PE - 1.05, PE - 0.8, q - 0.5, q - 0.2)
    # pediment: tympanum and raking cornices; its gable roof runs back to the octagon and dies into the hip
    vf = q - 0.6
    tym = [(-0.2, PE, vf + 0.3), (F + 0.2, PE, vf + 0.3), (FC, PA - 0.6, vf + 0.3)]
    m.poly('wall', tym, two_sided=True)
    for su in (-1, 1):                                                     # the gable's ends close against the octagon
        m.poly('wall', [(FC + su * (F / 2 + 0.2), PE, vf + 0.3), (FC + su * (F / 2 + 0.2), PE, 0.0), (FC, PA - 0.6, 0.0), (FC, PA - 0.6, vf + 0.3)], two_sided=True)
    def hip_v(y):                                                          # v where the front hip facet reaches height y
        return -1.0 + max(0.0, y - AT) / RISE * (D / 2 + 1.0)
    for su in (-1, 1):
        a = (FC + su * (F / 2 + 0.9), PE - 0.1); b = (FC, PA + 0.2)
        tube_line(m, 'dark', (a[0], a[1], vf), (b[0], b[1], vf), 0.3)
        m.poly('roof', [(a[0], a[1] + 0.25, vf - 0.3), (b[0], b[1] + 0.25, vf - 0.3), (b[0], b[1] + 0.25, hip_v(b[1] + 0.25) + 0.3),
                        (a[0], a[1] + 0.25, 0.3)], two_sided=True)
    # the side faces: belt, cornice, the attic band with the signs, coping; windows
    for f in faces():
        nm = which(f)
        if nm != 'front':
            f.box(m, 'dark', 0.0, f.L, 13.9, 14.8, 0.0, 0.25)              # belt (the front's is behind the portico)
        f.box(m, 'dark', -0.6, f.L + 0.6, CB, CB + 0.9, -0.0, 1.2)          # cornice
        f.box(m, 'wall', 0.0, f.L, CB + 0.9, AT - 0.4, 0.0, 0.15)          # attic band
        f.box(m, 'dark', -0.35, f.L + 0.35, AT - 0.4, AT, 0.0, 0.6)        # coping
        if nm in ('nw', 'sw'):
            text_mat(m, f, f.L / 2, 'COLORADO', CB + 3.95, 1.05, f.L * 0.46, 'text', off=0.17, stroke=0.18)
            text_mat(m, f, f.L / 2, 'AGRICULTURAL EXHIBIT', CB + 2.55, 1.05, f.L * 0.84, 'text', off=0.17, stroke=0.18)
        if nm == 'front':
            continue
        if nm == 'back':
            f.box(m, 'dark', f.L / 2 - 2.2, f.L / 2 + 2.2, BASE, 10.0, 0.0, 0.2)
            f.quad(m, 'door', f.L / 2 - 1.8, f.L / 2 + 1.8, BASE, 9.6, 0.22)
            triple_window(m, f, f.L / 2 - 7.5, 8.1, 13.4, w=5.0) if f.L > 20 else None
        else:
            triple_window(m, f, f.L / 2, 8.1, 13.4, w=min(10.6, f.L - 3.0))
    # the roof: an octagonal hip on the attic, its eaves following the octagon with an overhang and a dark fascia
    walls(m, 'wall', ring_of(oct_), CB, AT)                                # the attic behind the pediment too
    EAVE = 1.0
    ro = [tuple(p) for p in Polygon(plan.OCT).buffer(EAVE, join_style=2).exterior.coords[:-1]]
    ro = ro if Polygon(ro).exterior.is_ccw == Polygon(plan.OCT).exterior.is_ccw else ro[::-1]
    for a, b in zip(ro, ro[1:] + ro[:1]):                                  # fascia
        m.poly('dark', [(a[0], AT - 0.45, a[1]), (b[0], AT - 0.45, b[1]), (b[0], AT, b[1]), (a[0], AT, a[1])], two_sided=True)
    ri = [tuple(p) for p in plan.OCT]
    for a, b, c, d in zip(ro, ro[1:] + ro[:1], ri, ri[1:] + ri[:1]):       # soffit
        m.poly('trim', [(a[0], AT - 0.45, a[1]), (b[0], AT - 0.45, b[1]), (d[0], AT - 0.45, d[1]), (c[0], AT - 0.45, c[1])], two_sided=True)
    cx, cz = FC, D / 2
    apex = (cx, AT + RISE, cz)
    for a, b in zip(ro, ro[1:] + ro[:1]):
        m.poly('roof', [(a[0], AT, a[1]), (b[0], AT, b[1]), apex], two_sided=True)
        for t in np.linspace(0.1, 0.9, 8):                                 # standing seams
            p = (a[0] + (b[0] - a[0]) * t, AT + 0.05, a[1] + (b[1] - a[1]) * t)
            tube_line(m, 'seam', p, (apex[0] + (p[0] - apex[0]) * 0.03, apex[1], apex[2] + (p[2] - apex[2]) * 0.03), 0.05)
        tube_line(m, 'dark', (a[0], AT + 0.05, a[1]), apex, 0.12)          # hip rolls
    m.cyl('dark', (cx, AT + RISE - 0.5, cz), (cx, AT + RISE + 0.8, cz), 0.7, seg=10, cap='dark')
    m.cyl('pole', (cx, AT + RISE, cz), (cx, AT + RISE + 24.0, cz), 0.18, seg=8, cap='pole')
    sphere(m, 'pole', (cx, AT + RISE + 24.3, cz), 0.3, seg=8, rings=5)
    fy = AT + RISE + 13.0                                                  # the flag at half staff, hanging limp (photos)
    hang, wide = 7.5, 4.0
    for i in range(13):                                                    # stripes run down the drop
        a0, a1 = wide * i / 13, wide * (i + 1) / 13
        q = [(cx - 0.25 - a0 * 0.15, fy - a0 * 0.25, cz), (cx - 0.25 - a1 * 0.15, fy - a1 * 0.25, cz),
             (cx - 2.2 - a1 * 0.15, fy - hang - a1 * 0.25, cz + 0.4), (cx - 2.2 - a0 * 0.15, fy - hang - a0 * 0.25, cz + 0.4)]
        m.poly('flag' if i % 2 == 0 else 'flagw', q, two_sided=True)
    m.poly('flagb', [(cx - 0.2, fy + 0.05, cz - 0.02), (cx - 0.2 - 0.3, fy - 1.9, cz - 0.02), (cx - 1.2 - 0.3, fy - 3.4, cz + 0.2), (cx - 1.0, fy - 1.4, cz + 0.2)], two_sided=True)
    # downpipes at the front corners (photo)
    for u in (-0.3, F + 0.3):
        m.cyl('dark', (u, 0.0, 0.3), (u, CB, 0.3), 0.18, seg=6, cap=None)
    return m


def main():
    m = build()
    tris, nbytes = write_glb(m, ROOT / 'out' / 'colorado.glb', 0.0, 'colorado', 'colorado-model/build_colorado.py')
    print('triangles', tris, 'bytes', nbytes)
    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the front face's south corner, at GRADE",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (along the front, north), +Y up, +Z = plan v (toward the back, east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': "the fair model's ground at the front (qgis/terrain/combined_dem.tif, city datum)",
            'heights_ft_above_grade': {'floor': FL, 'pier_caps': PC, 'cornice': CB, 'attic_top': AT,
                                       'pediment_apex': PA, 'roof_apex': round(AT + RISE, 2)},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 46 (June 1905 Sanborn sheet 1), made symmetric in scripts/plan.py (IoU 0.96)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

"""Parametric model of the 1905 Oregon State Building (expo feature 114, ground plan no. 9), fair-time state:
a white staff block of two storeys with a dentilled cornice and parapet; tall six-column Ionic porticoes front and back
across its centre, the front one's frieze lettered OREGON, a plain attic over each and a stepped centre with the
flagpole; striped awnings over the windows; the mound it stands on: a railed terrace level with the floor, its front railing
in line with the portico columns and steps across the portico down to the walk that runs round it (author, 2026-12-19), short
flights down through the railing at the ends and back, and the main stair from the walk down the front bank to bollards.

Plan: scripts/plan.py (the June 1905 Sanborn, feature 114). Heights: a joint camera match of MCL JWpic-000120 (the front,
square on) and OHS ba020847 (the front and the west end): scripts/camera_match.py; see README.md.
Writes ../out/oregon.glb, ../out/placement.json and ../out/oregon_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the front toward the Oriental, Z out of the front, Y up from grade. GLB in metres.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, newell, signed_area, write_glb  # noqa: E402
import plan  # noqa: E402

FL = 5.6             # the terrace and the floor (photos 5.2-5.6)
CAP = 24.4           # the columns, base to the top of the capitals (photos 24.3-24.4)
UF = 15.0            # the upper floor's string course above FL
WC = 34.8            # the walls up to the cornice (photos 34.2-34.8)
WP = 42.5            # the parapet's top (photos 41.9-42.5)
AT = 42.7            # the attic over the porticoes (photos 42.7; its front about 5 ft behind the columns' line)
TX, TZF, TZB = 64.0, 52.0, 50.0   # the mound's level top: half-length, front and back edges
MT = 3.2             # the walk on top of the mound, a short flight below the terrace (author; photos)
TXI, TZBI = 56.0, 46.0   # the railed terrace round the building, level with the floor: half-length, back edge
TZFI = plan.PZ + 0.6    # its front edge: the railing in line with the portico columns, a walk in front (author; OHS photo)
ST = 14.0            # the front stair's half-width (JW120)
REC = 8.0            # how far the portico's back wall is set into the block (author; no photo of the depth)
BANK = 12.0          # the mound's banks: their run out from the top edge (b228 00015)
GRADE = 105.3        # fair model ground on the Sanborn block (portland-base fair_model model_info.json, key 9)

MATS = {
    'stucco':  ([0.99, 0.99, 0.98, 1], 0.9),     # white staff, all of it (author, 2026-12-19)
    'plinth':  ([0.96, 0.96, 0.95, 1], 0.9),
    'trim':    ([1.00, 1.00, 1.00, 1], 0.8),
    'shade':   ([0.86, 0.86, 0.85, 1], 0.9),
    'leads':   ([0.93, 0.93, 0.92, 1], 0.9),
    'letter':  ([0.55, 0.55, 0.53, 1], 0.9),     # the OREGON lettering, read against the white frieze
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'awnred':  ([0.66, 0.18, 0.16, 1], 0.9),     # striped canvas awnings
    'awnwhite': ([0.94, 0.92, 0.86, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'grass':   ([0.33, 0.42, 0.24, 1], 1.0),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
    'bronze':  ([0.36, 0.29, 0.17, 1], 0.5),
    'dark':    ([0.16, 0.15, 0.14, 1], 1.0),
}


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    q = []
    for p in pts:                                   # drop repeated corners (a square hip's ridge is one point)
        if not q or max(abs(a - b) for a, b in zip(p, q[-1])) > 1e-6:
            q.append(p)
    if len(q) > 1 and max(abs(a - b) for a, b in zip(q[0], q[-1])) <= 1e-6:
        q.pop()
    if len(q) < 3:
        return
    pts = q
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts, two_sided=two)


class Wall:
    """A vertical wall face from a to b (plan x, z) with outward normal n."""
    def __init__(self, a, b, n):
        self.a = np.array(a, float); self.b = np.array(b, float)
        self.len = float(np.linalg.norm(self.b - self.a)); self.t = (self.b - self.a) / self.len
        self.n = np.array(n, float) / np.linalg.norm(n)

    def P(self, s, y, d=0.0):
        p = self.a + self.t * s + self.n * d
        return (p[0], y, p[1])

    def out3(self):
        return np.array([self.n[0], 0, self.n[1]])

    def panel(self, m, mat, sy, d=0.06):
        face(m, mat, [self.P(s, y, d) for s, y in sy], self.out3())

    def block(self, m, mat, s0, s1, y0, y1, d0, d1):
        c = np.array([self.P(s0, y0, d0), self.P(s1, y0, d0), self.P(s1, y0, d1), self.P(s0, y0, d1),
                      self.P(s0, y1, d0), self.P(s1, y1, d0), self.P(s1, y1, d1), self.P(s0, y1, d1)])
        ctr = c.mean(0)
        for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            q = c[list(f)]
            face(m, mat, q, q.mean(0) - ctr)


def rect(m, wall, sc, y0, y1, w, mat='glass', d=0.06):
    wall.panel(m, mat, [(sc - w / 2, y0), (sc + w / 2, y0), (sc + w / 2, y1), (sc - w / 2, y1)], d)


def arch_pts(sc, half, spring, n=12):
    return [(sc + half * math.cos(t), spring + half * math.sin(t)) for t in np.linspace(0, math.pi, n)]


def arched(m, wall, sc, sill, spring, w, mat='glass', d=0.06):
    h = w / 2
    wall.panel(m, mat, [(sc - h, sill), (sc + h, sill)] + arch_pts(sc, h, spring)[1:-1], d)


def bell(m, wall, s, y):
    """A bell hanging in a belfry opening, at its spring."""
    p0 = wall.P(s, y - 0.4, -0.6); p1 = wall.P(s, y - 2.4, -0.6)
    m.cyl('bronze', p0, p1, 0.9, seg=10, cap='bronze')
    m.cyl('bronze', p1, wall.P(s, y - 2.9, -0.6), 1.25, seg=10, cap='bronze')


def dedupe(pts, tol=0.01):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


_GLYPHS = {}


def lettering(m, wall, sc, y0, height, text='CALIFORNIA', mat='plinth', d=0.06, depth=0.25, cols=None):
    """Raised capitals on a wall: the text rasterised with a bold serif face, each pixel row merged into runs."""
    from PIL import Image, ImageDraw, ImageFont
    key = (text, 24)
    if key not in _GLYPHS:
        f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / 'building-kit' / 'fonts' / 'STIXGeneralBol.ttf'), 24)
        l, t, r, b = f.getbbox(text)
        im = Image.new('L', (r - l + 2, b - t + 2), 0)
        ImageDraw.Draw(im).text((1 - l, 1 - t), text, font=f, fill=255)
        _GLYPHS[key] = np.array(im) > 110
    a = _GLYPHS[key]
    h, w = a.shape
    px = height / h
    s0 = sc - w * px / 2
    for r in range(h):
        row = a[r]; c = 0
        while c < w:
            if row[c]:
                e = c
                while e < w and row[e]:
                    e += 1
                y = y0 + (h - 1 - r) * px
                wall.block(m, mat, s0 + c * px, s0 + e * px, y, y + px, d, d + depth)
                c = e
            else:
                c += 1


def dome(m, mat, cx, cz, r, y0, top, n=16, rings=7):
    hgt = top - y0
    az = np.linspace(0, 2 * math.pi, n + 1)
    el = np.linspace(0, math.pi / 2, rings + 1)
    for i in range(n):
        for j in range(rings):
            q = []
            for a, e in ((az[i], el[j]), (az[i + 1], el[j]), (az[i + 1], el[j + 1]), (az[i], el[j + 1])):
                q.append((cx + r * math.cos(e) * math.cos(a), y0 + hgt * math.sin(e), cz + r * math.cos(e) * math.sin(a)))
            if j == rings - 1:
                q = q[:3]
            face(m, mat, q, np.mean(np.array(q), 0) - np.array([cx, y0, cz]))


# ---------------------------------------------------------------- the Oregon Building

def awning(m, w, s, y, wd):
    """A striped canvas awning over a window: a sloping hood and a valance, red and white."""
    n = 9
    for k in range(n):
        s0 = s - wd / 2 + k * wd / n; s1 = s0 + wd / n
        mat = 'awnred' if k % 2 == 0 else 'awnwhite'
        w.panel(m, mat, [(s0, y + 2.0), (s1, y + 2.0), (s1, y - 1.0), (s0, y - 1.0)], 0.1) if False else None
        face(m, mat, [w.P(s0, y + 2.0, 0.1), w.P(s1, y + 2.0, 0.1), w.P(s1, y - 0.6, 3.2), w.P(s0, y - 0.6, 3.2)],
             w.out3() + np.array([0, 1.0, 0]))
        face(m, mat, [w.P(s0, y - 0.6, 3.2), w.P(s1, y - 0.6, 3.2), w.P(s1, y - 1.6, 3.2), w.P(s0, y - 1.6, 3.2)], w.out3())
    for s0 in (s - wd / 2, s + wd / 2):
        face(m, 'awnred', [w.P(s0, y + 2.0, 0.1), w.P(s0, y - 0.6, 3.2), w.P(s0, y - 1.6, 3.2)], np.array([w.t[0], 0, w.t[1]]) * (1 if s0 > s else -1))


def window(m, w, s, y0, y1, wd=4.4, aw=True, hood=False):
    rect(m, w, s, y0 - 0.6, y1 + 0.6, wd + 1.4, 'trim', 0.06)
    rect(m, w, s, y0, y1, wd, 'glass', 0.12)
    rect(m, w, s, (y0 + y1) / 2 - 0.12, (y0 + y1) / 2 + 0.12, wd, 'trim', 0.16)
    rect(m, w, s, y0, y1, 0.25, 'trim', 0.16)
    w.block(m, 'trim', s - wd / 2 - 1.0, s + wd / 2 + 1.0, y0 - 1.1, y0 - 0.5, 0, 0.5)
    if hood:
        w.block(m, 'trim', s - wd / 2 - 1.3, s + wd / 2 + 1.3, y1 + 0.9, y1 + 1.7, 0, 0.9)
    if aw:
        awning(m, w, s, y1 + 0.4, wd + 1.6)


def block_walls(m):
    """The enclosed block: walls, a base course, the cornice with dentils, the parapet and its coping, the windows."""
    sides = [Wall((-plan.HX, plan.HZ), (plan.HX, plan.HZ), (0, 1)), Wall((plan.HX, -plan.HZ), (-plan.HX, -plan.HZ), (0, -1)),
             Wall((plan.HX, plan.HZ), (plan.HX, -plan.HZ), (1, 0)), Wall((-plan.HX, -plan.HZ), (-plan.HX, plan.HZ), (-1, 0))]
    for w in sides:
        if abs(w.n[0]) > 0.5:
            face(m, 'stucco', [w.P(0, FL), w.P(w.len, FL), w.P(w.len, WP), w.P(0, WP)], w.out3())
            runs = [(-0.3, w.len + 0.3)]
        else:                                  # the front and back open into the portico's recess across the centre
            c0, c1 = plan.HX - plan.CX, plan.HX + plan.CX
            for a0, a1, y0 in ((0, c0, FL), (c1, w.len, FL), (c0, c1, FL + CAP)):
                face(m, 'stucco', [w.P(a0, y0), w.P(a1, y0), w.P(a1, WP), w.P(a0, WP)], w.out3())
            runs = [(-0.3, c0), (c1, w.len + 0.3)]
        for r0, r1 in runs:
            w.block(m, 'trim', r0, r1, FL, FL + 1.2, 0, 0.4)
            w.block(m, 'trim', r0, r1, FL + UF - 0.5, FL + UF + 0.3, 0, 0.3)       # string course at the upper floor
        w.block(m, 'trim', -0.3, w.len + 0.3, WC - 1.4, WC, 0, 0.5)                  # frieze band
        w.block(m, 'trim', -1.6, w.len + 1.6, WC, WC + 0.7, 0, 1.2)                   # dentil course
        for s in np.arange(0.4, w.len, 1.1):
            w.block(m, 'shade', s - 0.25, s + 0.25, WC + 0.05, WC + 0.6, 1.2, 1.4)
        w.block(m, 'trim', -2.2, w.len + 2.2, WC + 0.7, WC + 2.4, 0, 2.0)             # cornice
        w.block(m, 'trim', -0.5, w.len + 0.5, WP - 0.6, WP, -0.4, 0.4)                # coping
        if abs(w.n[0]) > 0.5:                                                          # the ends: two windows a floor
            for s in (w.len / 2 - 14, w.len / 2, w.len / 2 + 14):     # the ends: five windows and a door (author)
                window(m, w, s, FL + 17.9, FL + 25.4)
                if s == w.len / 2:
                    rect(m, w, s, FL, FL + 11.0, 6.0, 'trim', 0.06)
                    rect(m, w, s, FL, FL + 10.2, 4.6, 'door', 0.12)
                    w.block(m, 'trim', s - 4.0, s + 4.0, FL + 11.4, FL + 12.2, 0, 0.9)
                else:
                    window(m, w, s, FL + 3.0, FL + 12.9, hood=True)
        else:
            for xw in (-36.5, 36.5):                                                   # the wings' fronts
                s = abs(xw - w.a[0])
                window(m, w, s, FL + 3.0, FL + 12.9, wd=5.0, hood=True)
                window(m, w, s, FL + 17.9, FL + 25.4, wd=5.0)
            sz = 1 if w.n[1] > 0 else -1                                               # the recess behind the columns
            zr = sz * (plan.HZ - REC)
            r = Wall((-sz * plan.CX, zr), (sz * plan.CX, zr), (0, sz))
            face(m, 'stucco', [r.P(0, FL), r.P(r.len, FL), r.P(r.len, FL + CAP), r.P(0, FL + CAP)], r.out3())
            r.block(m, 'trim', 0, r.len, FL, FL + 1.0, 0, 0.3)
            for sx in (-1, 1):                                                         # the recess's own side walls
                q = Wall((sx * plan.CX, sz * plan.HZ), (sx * plan.CX, zr), (-sx, 0)) if sx * sz > 0 else \
                    Wall((sx * plan.CX, zr), (sx * plan.CX, sz * plan.HZ), (-sx, 0))
                face(m, 'stucco', [q.P(0, FL), q.P(q.len, FL), q.P(q.len, FL + CAP), q.P(0, FL + CAP)], q.out3())
            for xo in (-21, -10, 0, 10, 21):
                s_ = abs(xo - r.a[0])
                if xo == 0:
                    rect(m, r, s_, FL, FL + 11.0, 6.0, 'trim', 0.06)
                    rect(m, r, s_, FL, FL + 10.2, 4.8, 'door', 0.12)
                    rect(m, r, s_, FL + 10.6, FL + 12.6, 4.8, 'glass', 0.12)
                else:
                    rect(m, r, s_, FL, FL + 11.0, 5.6, 'trim', 0.06)
                    rect(m, r, s_, FL, FL + 10.2, 4.4, 'glass', 0.12)
                    rect(m, r, s_, FL + 4.5, FL + 4.8, 4.4, 'trim', 0.16)
                    window(m, r, s_, FL + 17.5, FL + 23.2, wd=5.0, aw=False)
            s_ = abs(0 - r.a[0])                                                       # the state seal over the door
            r.block(m, 'trim', s_ - 3.2, s_ + 3.2, FL + 13.6, FL + 18.2, 0, 0.5)
            m.cyl('trim', r.P(s_, FL + 15.9, 0.5), r.P(s_, FL + 15.9, 0.9), 1.7, seg=16, cap='trim')
            for sx in (-1, 1):
                r.block(m, 'trim', s_ + sx * 3.3 - 0.9, s_ + sx * 3.3 + 0.9, FL + 14.2, FL + 17.4, 0, 0.3)
    face(m, 'leads', [(-plan.HX, WP - 0.8, -plan.HZ), (plan.HX, WP - 0.8, -plan.HZ), (plan.HX, WP - 0.8, plan.HZ),
                      (-plan.HX, WP - 0.8, plan.HZ)], (0, 1, 0))


def ionic(m, x, z, sz):
    """An Ionic column: plinth, torus base, a slightly tapering shaft, the capital's echinus, volutes and abacus."""
    top = FL + CAP
    m.box('trim', x - 2.1, x + 2.1, FL, FL + 0.7, z - 2.1, z + 2.1)
    m.cyl('trim', (x, FL + 0.7, z), (x, FL + 1.4, z), 2.0, seg=16, cap='trim')
    sh = top - 2.0 - (FL + 1.4)
    for k in range(4):                                                             # entasis in four drums
        y0 = FL + 1.4 + sh * k / 4; y1 = FL + 1.4 + sh * (k + 1) / 4
        face_r0 = 1.75 - 0.25 * (k / 4) ** 1.5; face_r1 = 1.75 - 0.25 * ((k + 1) / 4) ** 1.5
        n = 18; a = np.linspace(0, 2 * math.pi, n + 1)
        for i in range(n):
            q = [(x + r * math.cos(t), y, z + r * math.sin(t)) for r, y, t in
                 ((face_r0, y0, a[i]), (face_r0, y0, a[i + 1]), (face_r1, y1, a[i + 1]), (face_r1, y1, a[i]))]
            am = (a[i] + a[i + 1]) / 2
            face(m, 'stucco', q, (math.cos(am), 0, math.sin(am)))
    m.cyl('trim', (x, top - 2.0, z), (x, top - 1.1, z), 1.9, seg=16, cap='trim')
    for sx in (-1, 1):                                                             # volutes, their eyes facing out
        m.cyl('trim', (x + sx * 1.9, top - 1.4, z - 1.6 * sz), (x + sx * 1.9, top - 1.4, z + 1.6 * sz), 0.95, seg=12, cap='trim')
    m.box('trim', x - 2.4, x + 2.4, top - 0.6, top, z - 2.4, z + 2.4)


def portico(m, sz):
    """A portico on the front (sz 1) or back (sz -1): six Ionic columns, pilasters on the wall behind, the entablature
    with OREGON in the frieze on the front, a coffered ceiling, and the plain attic over it."""
    top = FL + CAP
    zc = sz * plan.COLZ
    for x in plan.COLS:
        ionic(m, x, zc, sz)
        m.box('trim', x - 1.3, x + 1.3, FL + 1.2, top, *sorted((sz * (plan.HZ - REC), sz * (plan.HZ - REC + 0.6))))   # pilaster
    z0, z1 = sorted((sz * (plan.HZ - REC), sz * (plan.PZ + 0.3)))
    m.box('trim', -plan.CX, plan.CX, FL - 0.01, FL + 0.02, z0, z1)                  # portico floor, into the recess
    m.box('trim', -plan.CX + 0.5, plan.CX - 0.5, top, top + 1.2, *sorted((sz * (plan.HZ), sz * (plan.PZ - 0.3))))  # architrave
    m.box('stucco', -plan.CX, plan.CX, top + 1.2, top + 4.0, z0, z1)                 # frieze
    m.box('trim', -plan.CX - 1.5, plan.CX + 1.5, top + 4.0, top + 4.6, *sorted((sz * plan.HZ, sz * (plan.PZ + 1.2))))
    m.box('trim', -plan.CX - 2.2, plan.CX + 2.2, top + 4.6, top + 6.8, *sorted((sz * plan.HZ, sz * (plan.PZ + 2.0))))   # cornice
    for xx in np.arange(-plan.CX - 1.2, plan.CX + 1.4, 1.1):                          # dentils
        m.box('shade', xx - 0.25, xx + 0.25, top + 4.05, top + 4.55, *sorted((sz * (plan.PZ + 1.2), sz * (plan.PZ + 1.4))))
    face(m, 'trim', [(-plan.CX, top - 0.02, z0), (plan.CX, top - 0.02, z0), (plan.CX, top - 0.02, z1), (-plan.CX, top - 0.02, z1)], (0, -1, 0))
    w = Wall((-sz * plan.CX, sz * (plan.PZ + 0.3)), (sz * plan.CX, sz * (plan.PZ + 0.3)), (0, sz))
    if sz > 0:
        lettering(m, w, plan.CX, top + 1.75, 1.9, text='O R E G O N', mat='letter', d=0.05, depth=0.2)
        for s in (plan.CX - 15.5, plan.CX + 15.5):                                   # rosettes
            m.cyl('trim', w.P(s, top + 2.6, 0.05), w.P(s, top + 2.6, 0.35), 0.6, seg=10, cap='trim')
    rect(m, w, plan.CX, top + 1.4, top + 3.8, 36.0, 'trim', 0.02) if sz > 0 else None
    za, zb = sorted((sz * plan.HZ, sz * (plan.PZ - 0.5)))
    m.box('stucco', -plan.CX + 0.5, plan.CX - 0.5, top + 6.8, AT, za, zb)          # the attic over the portico
    m.box('trim', -plan.CX + 0.2, plan.CX - 0.2, AT - 0.6, AT, za - 0.3, zb + 0.3)


def centre_tiers(m):
    """The stepped centre over the attic (JW120): two low tiers and the flagpole, on the front portico's attic only
    (author, 2026-12-19: not running back over the main roof)."""
    m.box('stucco', -16.5, 16.5, AT - 0.6, AT + 0.9, plan.HZ + 0.5, plan.PZ - 1.5)
    m.box('trim', -16.8, 16.8, AT + 0.6, AT + 1.0, plan.HZ + 0.2, plan.PZ - 1.2)
    m.box('stucco', -6.0, 6.0, AT + 1.0, AT + 2.4, plan.HZ + 3.0, plan.PZ - 2.5)
    m.box('trim', -6.3, 6.3, AT + 2.1, AT + 2.5, plan.HZ + 2.7, plan.PZ - 2.2)
    m.cyl('pole', (0, AT + 2.5, plan.PZ - 6.0), (0, AT + 30.0, plan.PZ - 6.0), 0.25, seg=6, cap='pole')
    for x in (-40.0, 40.0):
        m.cyl('pole', (x, WP, 0), (x, WP + 14.0, 0), 0.15, seg=6, cap='pole')


def rail(m, pa, pb, y):
    """A run of the X-braced white railing (OHS photos): posts about 4 ft apart, a top cap and a bottom rail."""
    (xa, za), (xb, zb) = pa, pb
    L = math.hypot(xb - xa, zb - za); n = max(1, round(L / 4.0))
    for k in range(n + 1):
        px, pz = xa + (xb - xa) * k / n, za + (zb - za) * k / n
        m.box('trim', px - 0.35, px + 0.35, y, y + 3.2, pz - 0.35, pz + 0.35)
    m.cyl('trim', (xa, y + 0.4, za), (xb, y + 0.4, zb), 0.15, seg=4, cap=None)
    xs, zs = sorted((xa, xb)), sorted((za, zb))
    m.box('trim', xs[0] - 0.4, xs[1] + 0.4, y + 2.9, y + 3.4, zs[0] - 0.4, zs[1] + 0.4)
    for k in range(n):
        pa_ = (xa + (xb - xa) * k / n, za + (zb - za) * k / n); pb_ = (xa + (xb - xa) * (k + 1) / n, za + (zb - za) * (k + 1) / n)
        m.cyl('trim', (pa_[0], y + 0.4, pa_[1]), (pb_[0], y + 2.9, pb_[1]), 0.1, seg=4, cap=None)
        m.cyl('trim', (pa_[0], y + 2.9, pa_[1]), (pb_[0], y + 0.4, pb_[1]), 0.1, seg=4, cap=None)


def terrace(m):
    """The mound the building stands on (author; OHS photos): a railed terrace level with the floor all round the building,
    so every door opens at grade; openings in the railing at each end and at the back with short flights down to the
    walk on the mound's top; grassed banks from there to the ground; the main stair runs from the terrace at the front
    down the bank between cheek walls to the bollards."""
    x0, x1, z0, z1 = -TX, TX, -TZB, TZF
    B = BANK
    face(m, 'grass', [(x0, MT, z0), (x1, MT, z0), (x1, MT, z1), (x0, MT, z1)], (0, 1, 0))
    top = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    foot = [(x0 - B, z0 - B), (x1 + B, z0 - B), (x1 + B, z1 + B), (x0 - B, z1 + B)]
    for i in (3,):                       # only the Coos County side: the rest is the fair's lawn (terraces-model), one surface
        j = (i + 1) % 4
        q = [(top[i][0], MT, top[i][1]), (top[j][0], MT, top[j][1]), (foot[j][0], 0.02, foot[j][1]), (foot[i][0], 0.02, foot[i][1])]
        face(m, 'grass', q, ((top[i][0] + top[j][0]) / 2, 6.0, (top[i][1] + top[j][1]) / 2))
    za, zb = 28.0, z1                    # Coos County's west steps land on this end's bank: a gravel ramp up to the walk (author)
    face(m, 'plinth', [(x0, MT + 0.04, zb), (x0, MT + 0.04, za), (x0 - B, 0.06, za), (x0 - B, 0.06, zb + B)], (-1, 6.0, 0))
    face(m, 'plinth', [(x0 + 1, MT + 0.03, z0 + 1), (x1 - 1, MT + 0.03, z0 + 1), (x1 - 1, MT + 0.03, z1), (x0 + 1, MT + 0.03, z1)], (0, 1, 0))
    tx, tb, zf = TXI, TZBI, TZFI                                                   # the terrace, level with the floor
    m.box('plinth', -tx, tx, MT, FL, -tb, zf)
    m.box('trim', -tx - 0.3, tx + 0.3, MT, MT + 0.5, -tb - 0.3, zf + 0.3)          # its plinth course
    g = 5.0                                                                        # half-width of the side openings
    for pa, pb in (((-tx, zf), (-plan.CX, zf)), ((plan.CX, zf), (tx, zf)),         # front: in line with the columns
                   ((tx, zf), (tx, g)), ((tx, -g), (tx, -tb)), ((tx, -tb), (g, -tb)), ((-g, -tb), (-tx, -tb)),
                   ((-tx, -tb), (-tx, -g)), ((-tx, g), (-tx, zf))):
        rail(m, pa, pb, FL)
    for i in range(3):                                          # steps across the portico, porch down to the walk
        m.box('plinth', -plan.CX, plan.CX, MT, FL - i * (FL - MT) / 3, zf, zf + (i + 1) * 1.2)
    k = 3; r = (FL - MT) / k
    for i in range(k):                                                             # short flights down to the walk
        y = FL - (i + 1) * r; d = (i + 1) * 1.2
        for sx in (1, -1):
            xa, xb = sorted((sx * tx, sx * (tx + d)))
            m.box('plinth', xa, xb, MT, y + r, -g, g)
        m.box('plinth', -g, g, MT, y + r, -tb - d, -tb)
    n = 10
    run = B / n
    for i in range(n):                                                             # the main stair, the walk down the bank
        m.box('plinth', -ST, ST, 0, MT * (n - i) / n, z1 - 0.5, z1 + (i + 1) * run)
    for sx in (-1, 1):                                                             # cheek walls along the bank
        xa, xb = sorted((sx * ST, sx * (ST + 1.2)))
        m.prism('trim', [(z1 - 1.0, 0), (z1 + B + 0.6, 0), (z1 + B + 0.6, 1.4), (z1 - 1.0, MT + 1.0)], 'x', xa, xb)
        for k2 in (0, 1):
            bx = sx * (ST + 3.0 + k2 * 7.0); bz = z1 + B + 3.0
            m.cyl('trim', (bx, 0, bz), (bx, 2.4, bz), 0.9, seg=10, cap=None)
            dome(m, 'trim', bx, bz, 0.9, 2.4, 3.2, n=10, rings=3)


def build():
    m = Mesh(MATS)
    face(m, 'ground', [(-90, -0.05, -80), (90, -0.05, -80), (90, -0.05, 90), (-90, -0.05, 90)], (0, 1, 0))
    terrace(m)
    block_walls(m)
    for sz in (1, -1):
        portico(m, sz)
    centre_tiers(m)
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'oregon.glb', 0.0, 'OregonBuilding1905', 'oregon-model/build_oregon.py')
    print(f'oregon.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    fid, name, san = place.sanborn(114)
    g = Polygon([plan.to_world(x, z) for x, z in plan.outline()])
    oe, on = plan.ORIGIN
    STAIRS = [[[round(c, 2) for c in plan.to_world(x, z)] for x, z in ((-ST - 1.4, TZF - 0.5), (ST + 1.4, TZF - 0.5),
              (ST + 1.4, TZF + BANK + 34.0), (-ST - 1.4, TZF + BANK + 34.0))]]
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(oe, 3), 'origin_n': round(on, 3),
          'origin_note': 'GLB origin = model (x 0, z 0) at grade (the Sanborn footprint centroid)',
          'rotation_ccw_deg': plan.ROT, 'plan_top_bearing_deg': round((90 - (plan.ROT + 90)) % 360, 1),
          'glb_axes': 'GLB +X = model X (along the front toward the Oriental), +Y up, +Z = out of the front. Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                  'iou': round(g.intersection(san).area / g.union(san).area, 4),
                  'hausdorff_ft': round(g.exterior.hausdorff_distance(san.exterior), 1),
                  'note': "read from the Sanborn in the building's own axes and made symmetric, not fitted",
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(g.area)},
          'stair_polygons_2913': STAIRS, 'path_polygons_2913': STAIRS,
          'grade_ft': GRADE, 'grade_note': 'the fair model ground on the Sanborn block (portland-base fair_model model_info.json)'}
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_id': 114},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}}]},
              open(out / 'oregon_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

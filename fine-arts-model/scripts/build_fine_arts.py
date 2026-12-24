"""Parametric model of the Fine Arts Building (ground plan no. 16; the Sanborn's 'Museum of Art', expo feature 146),
fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.99): an L of top-lit galleries in hollow artificial
stone, 16 ft to the eaves (Sanborn). A long wing runs north-south on the east with the entrance front at its north
end; a shorter wing runs along the south; the inside corner is cut on the diagonal behind a small frame colonnade.
A frame entrance (feature 381) stands against the south wing's west end, with two small frame pieces beyond it
(features 148 and 372).

Heights: a camera match of MCL JWpic-000164b (= Sights & Scenes p. 32), the entrance front from the north
(data/fitted_dims.json): the wall 16.5 ft at the front, its portal read off the photo. The bird's-eye stereo view
(LoC 2022653974) shows the low hip roofs rising just above the walls, the long south wall with its pilasters and
the frame entrance. The galleries are top-lit (MCL JWpic-000156): skylights along the ridges.

The ground slopes: the fair model's ground (qgis/terrain/combined_dem.tif) is 118.1 ft at the entrance front,
about 120 in the courtyard and about 114 at the south wing's west end. The floor is level, a step up from the front;
the eaves are level; the walls run down to the ground on the low side. GRADE is the ground at the front.

Frame (feet): x = plan u (east), y up from GRADE, z = plan v (south). Writes ../out/fine_arts.glb (the building,
for the fair viewer), ../out/fine_arts_review.glb (the building on its ground, for the review page) and
../out/placement.json.
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from shapely.geometry import Polygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
import plan  # noqa: E402

D_ = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
GRADE = 118.1                # the fair model's ground at the entrance front (city datum)
EH = round(D_['EH'], 2)      # the wall top at the front (photo); the Sanborn's '16 ft to eaves'
FL = 1.4                     # the gallery floor: a step up from the front (the courtyard ground is ~2 ft higher)
EAVE = EH - 0.9              # the roofs start behind the coping
PITCH = 3.0 / 12             # low hips (bird's-eye view: they just show above the walls)
PAV = 12.0                   # the entrance pavilion at the north end, flat-roofed behind its coping
PT = 12.0                    # the colonnade's top above its floor
YB = -7.0                    # the walls' foot, below the lowest ground

MATS = {
    'stone':  ([0.78, 0.76, 0.71, 1], 0.95),   # hollow artificial stone, light buff-grey (photo)
    'joint':  ([0.62, 0.60, 0.56, 1], 0.95),
    'trim':   ([0.93, 0.92, 0.88, 1], 0.8),    # the portal's cornice and frieze, painted white
    'frame':  ([0.93, 0.92, 0.88, 1], 0.8),    # the frame pieces
    'column': ([0.95, 0.94, 0.90, 1], 0.7),
    'roof':   ([0.52, 0.52, 0.50, 1], 0.6),
    'glass':  ([0.55, 0.62, 0.66, 1], 0.2),
    'door':   ([0.16, 0.15, 0.14, 1], 0.7),
    'floor':  ([0.70, 0.66, 0.58, 1], 0.9),
    'ground': ([0.55, 0.53, 0.42, 1], 1.0),
    'roofred': ([0.62, 0.22, 0.17, 1], 0.7),  # the entrance booths' red roofs (entrance-model)
    'iron':   ([0.12, 0.12, 0.12, 1], 0.5),
}

_dem = cv2.imread(str(ROOT.parent / 'qgis' / 'terrain' / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(float)
_tfw = [float(v) for v in (ROOT.parent / 'qgis' / 'terrain' / 'combined_dem.tfw').read_text().split()]


_PB = ROOT.parent / 'layers'
_old = cv2.imread(str(_PB / 'c1902_05_navd88.tif'), cv2.IMREAD_UNCHANGED).astype(float)
_otfw = [float(v) for v in (_PB / 'c1902_05_navd88.tfw').read_text().split()]
CITY_DATUM = 2.10            # NAVD88 = city datum + 2.10 ft (portland-base/scripts/export_engine.py)


def _sample(a, t, x, y):
    j = int(np.clip(round((x - t[4]) / t[0]), 0, a.shape[1] - 1))
    i = int(np.clip(round((y - t[5]) / t[3]), 0, a.shape[0] - 1))
    return float(a[i, j])


def ground(u, v):
    """The fair model's ground at plan (u, v), ft above GRADE; past its south edge (no data), the 1902-05 surface
    (portland-base terrain/c1902_05_navd88.tif, 12 ft grid, brought to the city datum)."""
    x, y = plan.to_world(u, v)
    z = _sample(_dem, _tfw, x, y)
    if z < -100:
        z = _sample(_old, _otfw, x, y) - CITY_DATUM
    return z - GRADE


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


# ---------------------------------------------------------------- parts
def face_out(a, b, poly):
    """A Face along a-b whose normal points out of poly."""
    f = Face(a, b)
    mid = (np.array(a) + np.array(b)) / 2 + f.n * 0.5
    if poly.contains(Polygon([tuple(mid + d) for d in ((0.01, 0), (0, 0.01), (-0.01, 0))])):
        f = Face(b, a)
    return f


def hip(m, x0, x1, z0, z1, ye, pitch, skylight=True):
    """A hip roof over an axis-aligned rectangle, ridge along its long side, with a glazed strip each side of it."""
    w, d = x1 - x0, z1 - z0
    h = min(w, d) / 2; yr = ye + h * pitch
    if d >= w:
        xc = (x0 + x1) / 2; r0, r1 = (xc, yr, z0 + h), (xc, yr, z1 - h)
    else:
        zc = (z0 + z1) / 2; r0, r1 = (x0 + h, yr, zc), (x1 - h, yr, zc)
    c = [(x0, ye, z0), (x1, ye, z0), (x1, ye, z1), (x0, ye, z1)]
    if d >= w:
        m.poly('roof', [c[3], c[0], r0, r1], two_sided=True); m.poly('roof', [c[1], c[2], r1, r0], two_sided=True)
        m.poly('roof', [c[0], c[1], r0], two_sided=True); m.poly('roof', [c[2], c[3], r1], two_sided=True)
    else:
        m.poly('roof', [c[0], c[1], r1, r0], two_sided=True); m.poly('roof', [c[2], c[3], r0, r1], two_sided=True)
        m.poly('roof', [c[3], c[0], r0], two_sided=True); m.poly('roof', [c[1], c[2], r1], two_sided=True)
    if not skylight:
        return yr
    L0, L1 = (r0[2] + 2, r1[2] - 2) if d >= w else (r0[0] + 2, r1[0] - 2)
    for side in (-1, 1):                                              # the skylights: glazed strips by the ridge
        t0, t1 = 0.35, 0.92
        def at(t, s):
            if d >= w:
                xe = x0 if side < 0 else x1
                return (xe + t * ((x0 + x1) / 2 - xe), ye + t * h * pitch + 0.06, s)
            ze = z0 if side < 0 else z1
            return (s, ye + t * h * pitch + 0.06, ze + t * ((z0 + z1) / 2 - ze))
        m.poly('glass', [at(t0, L0), at(t0, L1), at(t1, L1), at(t1, L0)], two_sided=True)
    return yr


def frame_roof(m, ring, y0, y1, posts, post_mat='column'):
    g = Polygon(ring)
    slab(m, 'frame', g, y0, y1, bottom=True)
    for u, v, yb in posts:
        m.box(post_mat, u - 0.3, u + 0.3, yb, y0, v - 0.3, v + 0.3)


def hiproof(m, c, ud, hl, hw, y, pitch, ov=1.5, mat='roofred'):
    """A hip roof over a rectangle centred on c (plan), long axis ud, half-sizes hl x hw, eaves at y, overhang ov:
    the entrance booths' form (entrance-model)."""
    ud = np.array(ud, float) / np.linalg.norm(ud)
    if hw > hl:                                                           # the ridge runs along the longer side
        ud, hl, hw = np.array([-ud[1], ud[0]]), hw, hl
    vd = np.array([-ud[1], ud[0]])
    L, Wd = hl + ov, hw + ov
    yr = y + Wd * pitch
    P = lambda s, t, yy: (*(np.array(c) + ud * s + vd * t),)[:2]
    q = lambda s, t, yy: (P(s, t, yy)[0], yy, P(s, t, yy)[1])
    e = [q(-L, -Wd, y), q(L, -Wd, y), q(L, Wd, y), q(-L, Wd, y)]
    r0, r1 = q(-L + Wd, 0, yr), q(L - Wd, 0, yr)
    m.poly(mat, [e[0], e[1], r1, r0], two_sided=True); m.poly(mat, [e[2], e[3], r0, r1], two_sided=True)
    m.poly(mat, [e[1], e[2], r1], two_sided=True); m.poly(mat, [e[3], e[0], r0], two_sided=True)
    m.poly('frame', [e[0], e[1], e[2], e[3]], two_sided=True)            # soffit


def white_box(m, ring, y0, y1, openings=()):
    """Frame walls (white) round a ring, with (edge index, s fraction, width, y0, y1, mat) openings drawn on them."""
    walls(m, 'frame', ring, y0, y1)
    poly = Polygon(ring)
    for i, t, w, oy0, oy1, mat in openings:
        f = face_out(ring[i], ring[(i + 1) % len(ring)], poly)
        f.quad(m, mat, f.L * t - w / 2, f.L * t + w / 2, oy0, oy1, 0.05)


def entrance_pieces(m):
    """The west entrance (author's crop of the LoC bird's-eye, 2022653974): the frame entrance building (381) against
    the south wing, an iron carriage gate, and the porch building (148) and ticket booth (372) on one stone
    foundation built into the falling hillside. The two small buildings have the entrance booths' hip roofs."""
    # 381: enclosed white walls with doors and windows (crop), a low hip roof over each leg of its L
    er = ring_of(Polygon(plan.ENT)); ge = min(ground(*p) for p in er)
    slab(m, 'stone', Polygon(plan.ENT), ge - 0.5, FL)
    ops = []
    for i in range(len(er)):
        a, b = er[i], er[(i + 1) % len(er)]
        L = math.dist(a, b)
        if abs(a[1] - plan.SV) < 0.5 and abs(b[1] - plan.SV) < 0.5:
            continue
        n = max(1, int(L // 7))
        for k in range(n):
            ops.append((i, (k + 0.5) / n, 2.6 if k % 2 else 2.2, FL + (0 if k % 2 else 3.0), FL + 7.0, 'door' if k % 2 else 'glass'))
    white_box(m, er, FL, FL + 9.5, ops)
    hiproof(m, (4.95, 149.25), (0, 1), 21.25, 4.25, FL + 9.5, 0.45, ov=1.0, mat='roof')
    hiproof(m, (-2.0, 132.75), (1, 0), 4.0, 4.75, FL + 9.5, 0.45, ov=1.0, mat='roof')
    # 148 and 372 on one foundation stepped into the slope; its top level with the gate's ground
    w148 = [(7636176.1, 689076.8), (7636201.1, 689094.5), (7636205.7, 689086.4), (7636181.5, 689069.3)]
    w372 = [(7636190.0, 689059.2), (7636195.1, 689051.7), (7636203.0, 689057.1), (7636197.9, 689064.6)]
    p148 = [plan.to_plan(*p) for p in w148]; p372 = [plan.to_plan(*p) for p in w372]
    FT = max(ground(*p) for p in p148) + 0.6                                # the foundation top
    found = unary_union([Polygon(p148).buffer(0.8, join_style=2), Polygon(p372).buffer(0.8, join_style=2)]).convex_hull
    lo = min(ground(*p) for p in list(found.exterior.coords)) - 0.5
    slab(m, 'stone', found, lo, FT)
    for y in np.arange(FT - 1.5, lo, -1.5):
        walls(m, 'joint', ring_of(grow(found, 0.02)), y, y + 0.07)
    # 148: a white frame building, enclosed at its east end, an open railed porch at its west end (crop)
    a, b, c_, d = [np.array(p) for p in p148]                             # a-b and d-c are the long sides (west -> east)
    ud = (b - a) / np.linalg.norm(b - a); hw = np.linalg.norm(d - a) / 2; ctr = (a + b + c_ + d) / 4
    hl = np.linalg.norm(b - a) / 2
    cut = 0.42                                                            # the porch's share of the length
    body = [tuple(a + (b - a) * cut), tuple(b), tuple(c_), tuple(d + (c_ - d) * cut)]
    white_box(m, ring_of(Polygon(body)), FT, FT + 9.0,
              [(k, 0.5, 2.2, FT + 3.0, FT + 7.0, 'glass') for k in range(4)])
    for t in (0.0, cut / 2, cut):                                         # porch posts and railing
        for p in (a + (b - a) * t, d + (c_ - d) * t):
            p = p + (ctr - p) * 0.06
            m.box('column', p[0] - 0.3, p[0] + 0.3, FT, FT + 9.0, p[1] - 0.3, p[1] + 0.3)
    for p0, p1 in ((a, a + (b - a) * cut), (d, d + (c_ - d) * cut), (a, d)):
        q0, q1 = p0 + (ctr - p0) * 0.06, p1 + (ctr - p1) * 0.06
        for y in (FT + 1.4, FT + 3.0):
            n = np.array([-(q1 - q0)[1], (q1 - q0)[0]]); n = n / np.linalg.norm(n) * 0.12
            m.poly('frame', [(q0[0] - n[0], y, q0[1] - n[1]), (q1[0] - n[0], y, q1[1] - n[1]),
                             (q1[0] + n[0], y + 0.25, q1[1] + n[1]), (q0[0] + n[0], y + 0.25, q0[1] + n[1])], two_sided=True)
    hiproof(m, ctr, ud, hl, hw, FT + 9.0, 0.5)
    # 372: the ticket booth
    r372 = ring_of(Polygon(p372)); c372 = np.mean(r372, 0)
    white_box(m, r372, FT, FT + 8.5, [(k, 0.5, 2.4 if k else 2.6, FT + (3.5 if k else 0.0), FT + 7.0, 'glass' if k else 'door') for k in range(4)])
    ud2 = np.array(p372[1]) - np.array(p372[0])
    hiproof(m, c372, ud2, np.linalg.norm(ud2) / 2, math.dist(p372[0], p372[3]) / 2, FT + 8.5, 0.55)
    # the iron carriage gate between 148's east end and 381 (author): stone piers, a pair of iron leaves
    g0 = (b + c_) / 2 + ((b + c_) / 2 - ctr) / np.linalg.norm((b + c_) / 2 - ctr) * 1.6
    g1 = np.array((-6.8 - 1.5, 132.75))
    gy = ground(*((g0 + g1) / 2))
    for p in (g0, g1):
        m.box('stone', p[0] - 1.1, p[0] + 1.1, min(gy, ground(*p)) - 0.5, gy + 9.5, p[1] - 1.1, p[1] + 1.1)
        m.box('stone', p[0] - 1.35, p[0] + 1.35, gy + 9.5, gy + 10.0, p[1] - 1.35, p[1] + 1.35)
    d_ = (g1 - g0) / np.linalg.norm(g1 - g0); L = np.linalg.norm(g1 - g0) - 2.2
    s0 = g0 + d_ * 1.1
    for k in range(int(L / 0.45) + 1):                                    # the bars
        p = s0 + d_ * k * L / int(L / 0.45)
        top = gy + 7.2 + 0.8 * math.sin(math.pi * ((k * L / int(L / 0.45)) % (L / 2)) / (L / 2))
        m.box('iron', p[0] - 0.05, p[0] + 0.05, gy + 0.3, top, p[1] - 0.05, p[1] + 0.05)
    for y in (gy + 0.5, gy + 3.8, gy + 6.9):                              # the rails
        q0, q1 = s0, s0 + d_ * L
        m.box('iron', min(q0[0], q1[0]) - 0.04, max(q0[0], q1[0]) + 0.04, y, y + 0.15, min(q0[1], q1[1]) - 0.04, max(q0[1], q1[1]) + 0.04)
    m.box('iron', *(lambda p: (p[0] - 0.1, p[0] + 0.1))(s0 + d_ * L / 2), gy + 0.3, gy + 8.0,
          *(lambda p: (p[1] - 0.1, p[1] + 0.1))(s0 + d_ * L / 2))        # where the two leaves meet


def build():
    m = Mesh(MATS)
    W_ = plan.U1 - plan.U0
    # the porch's diagonal (Sanborn) and the stone wall behind it, set 8 ft back
    A, B = np.array((95.1, 138.1)), np.array((72.0, 159.4))
    dn = (B - A) / np.linalg.norm(B - A); nin = np.array([-dn[1], dn[0]])
    if nin[0] < 0:
        nin = -nin                                                    # into the building (south-east)
    A2, B2 = A + nin * 8, B + nin * 8
    corner_in = Polygon([(B2[0], plan.SV), tuple(B2), tuple(A2), (plan.U0, A2[1] - (A2[0] - plan.U0) * 0), (plan.U0, plan.SV)])
    out = unary_union([Polygon(plan.NWING), Polygon(plan.SWING), corner_in]).buffer(0.01).buffer(-0.01)
    out = out.simplify(0.05)
    porch = Polygon(plan.CORNER).difference(corner_in).buffer(0.01).buffer(-0.01)

    # ---- the stone walls: down to the sloping ground, coursed, with a coping; pilasters along the long walls
    r = ring_of(out)
    walls(m, 'stone', r, YB, EH)
    for y in np.arange(1.5, EH - 0.6, 1.5):                               # the coursing (photos)
        walls(m, 'joint', ring_of(grow(out, 0.02)), y, y + 0.07)
    for y in np.arange(-1.5, YB, -1.5):
        walls(m, 'joint', ring_of(grow(out, 0.02)), y, y + 0.07)
    walls(m, 'stone', ring_of(grow(out, 0.3)), EH - 0.55, EH)            # coping
    inner = out.buffer(-0.9, join_style=2)
    walls(m, 'stone', ring_of(inner)[::-1], EAVE, EH)
    ro, ri = ring_of(grow(out, 0.3)), ring_of(inner)
    if len(ro) == len(ri):
        k = min(range(len(ri)), key=lambda j: math.dist(ri[j], ro[0])); ri = ri[k:] + ri[:k]
        for i in range(len(ro)):
            a, b, c, d = ro[i], ro[(i + 1) % len(ro)], ri[(i + 1) % len(ri)], ri[i]
            m.poly('stone', [(a[0], EH, a[1]), (b[0], EH, b[1]), (c[0], EH, c[1]), (d[0], EH, d[1])], two_sided=True)
    for i in range(len(r)):                                               # pilasters
        a, b = r[i], r[(i + 1) % len(r)]
        L = math.dist(a, b)
        if L < 20 or (abs(a[1]) < 0.1 and abs(b[1]) < 0.1) or abs((b[0] - a[0]) * (b[1] - a[1])) > 1:
            continue                                                      # not the entrance front, not the diagonal
        f = face_out(a, b, out)
        n = max(1, round(L / 12.5)); s0 = 0.0
        for k in range(n + 1):
            s = s0 + L * k / n
            s = min(max(s, 0.8), L - 0.8)
            f.box(m, 'stone', s - 0.8, s + 0.8, YB, EH - 0.55, 0.0, 0.3)
    # ---- the roofs: the pavilion flat behind its coping, low hips with skylights over the two wings
    flat(m, 'roof', [(plan.U0 + 0.9, 0.9), (plan.U1 - 0.9, 0.9), (plan.U1 - 0.9, PAV), (plan.U0 + 0.9, PAV)], EAVE + 0.3)
    hip(m, plan.U0 + 0.9, plan.U1 - 0.9, PAV, plan.LEN - 0.9, EAVE, PITCH)
    hip(m, plan.UW + 0.9, plan.U1 - 0.9, plan.SV + 0.9, plan.LEN - 0.9, EAVE, PITCH)
    ci = ring_of(corner_in.buffer(-0.9, join_style=2))
    flat(m, 'roof', ci, EAVE + 0.2)
    # ---- the entrance front (photo): stepped piers, a door in a white casing, a white frieze and a deep cornice
    c = (plan.U0 + plan.U1) / 2
    m.box('door', c - 5.5, c + 5.5, FL, 8.7, -0.05, 0.02)
    m.box('trim', c - 6.1, c + 6.1, 8.7, 9.9, -0.45, 0.0)
    for s in (-1, 1):
        m.box('trim', *sorted((c + s * 5.5, c + s * 6.1)), FL, 8.7, -0.45, 0.0)
        m.box('stone', *sorted((c + s * 6.1, c + s * 8.7)), 0.0, 10.4, -0.7, 0.0)
        m.box('trim', *sorted((c + s * 6.0, c + s * 8.9)), 10.2, 10.6, -0.9, 0.0)
    m.box('trim', c - 7.2, c + 7.2, 9.9, 10.4, -0.55, 0.0)
    m.box('trim', c - 8.4, c + 8.4, 10.4, 13.4, -0.75, 0.0)               # frieze
    m.box('trim', c - 11.7, c + 11.7, 13.4, 15.0, -1.6, 0.0)              # cornice
    m.box('trim', c - 11.9, c + 11.9, 15.0, 15.25, -1.8, 0.0)
    for j, y in enumerate((0.7, 1.4)):                                    # two steps up to the floor
        m.box('stone', c - 7.0, c + 7.0, ground(c, -3) - 0.3, y, -3.0 + j * 1.2, 0.0)
    # ---- the colonnade in the cut corner (photo): a white frame porch, six columns
    pr = ring_of(porch)
    slab(m, 'floor', porch, min(ground(*p) for p in pr) - 0.5, FL)
    for k in range(6):
        p = A + (B - A) * (0.06 + 0.88 * k / 5) + nin * 0.9
        m.cyl('column', (p[0], FL, p[1]), (p[0], FL + PT - 1.6, p[1]), 0.45, seg=12, cap=None)
        m.box('frame', p[0] - 0.6, p[0] + 0.6, FL + PT - 1.75, FL + PT - 1.6, p[1] - 0.6, p[1] + 0.6)
    slab(m, 'frame', porch, FL + PT - 1.6, FL + PT, bottom=True)
    entrance_pieces(m)
    return m


def ground_mesh(m):
    """The fair model's ground around the building, for the review page only."""
    us = np.arange(-75, 171, 5.0); vs = np.arange(-50, 241, 5.0)
    G = np.array([[ground(u, v) for u in us] for v in vs])
    for i in range(len(vs) - 1):
        for j in range(len(us) - 1):
            m.poly('ground', [(us[j], G[i + 1, j], vs[i + 1]), (us[j + 1], G[i + 1, j + 1], vs[i + 1]),
                              (us[j + 1], G[i, j + 1], vs[i]), (us[j], G[i, j], vs[i])], two_sided=True)


def main():
    m = build()
    tris, nbytes = write_glb(m, ROOT / 'out' / 'fine_arts.glb', 0.0, 'fine_arts', 'fine-arts-model/build_fine_arts.py')
    print('triangles', tris, 'bytes', nbytes)
    ground_mesh(m)
    write_glb(m, ROOT / 'out' / 'fine_arts_review.glb', 0.0, 'fine_arts', 'fine-arts-model/build_fine_arts.py')
    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the north-west corner of the L's bounding box, at GRADE",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (east), +Y up, +Z = plan v (south). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': "the fair model's ground at the entrance front (qgis/terrain/combined_dem.tif, city datum); "
                                             'the walls run down to the sloping ground (to y -7)',
            'heights_ft_above_grade': {'floor': FL, 'wall_top': EH, 'ridge': round(EAVE + 13.9 * PITCH, 2), 'colonnade_top': round(FL + PT, 2)},
            'plan_source': 'qgis/expo-model.gpkg buildings features 146 and 381 (+148, 372) (June 1905 Sanborn sheet 1), fitted in scripts/plan.py (IoU 0.99)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

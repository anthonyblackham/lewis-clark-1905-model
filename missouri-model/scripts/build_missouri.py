"""Parametric model of the Missouri State Building (expo feature 365, ground plan no. 12), fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.99): a block 75.9 x 59.2 ft with corner pavilions 4 ft
proud of the front and a bay at the back of each side, a semicircular Corinthian portico on the front, and two
one-storey annexes behind (the St Louis Artists' Guild annex and the reception room, Missouri Commission report).
Heights: a camera match of UO PH037 b228_00110 (from the north-east; MCL JWpic-000114, from the west, fitted to it),
data/fitted_dims.json, measured up from the ground at the wall foot. Checks: the pavilion attics top out at 34 ft,
the Sanborn's height. Six columns at 0, 36, 72, 108, 144 and 180 degrees round the portico.
Seen from the front, +u (north-east) is on the viewer's left.

Frame (feet): x = plan u (along the front, north-east), y up from the ground, z = plan v (toward the back, south-east).
Writes ../out/missouri.glb and ../out/placement.json. GLB in metres, origin = plan (0, 0) on the ground.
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
GRADE = 86.0                 # city datum: its near corner stands level with the Cash Register's foot (85.8) in UO b216 00597
WT = 2.5                     # top of the plinth (water table)
CT = D['CT']                 # main cornice top
FB = CT - 4.0                # frieze bottom: top of the banded wall
AT = CT + 3.3                # parapet / attic top over the block
RF = AT - 0.5                # roof inside the parapet
PAV_AT = 34.0                # pavilion attic with its segmental pediment (Sanborn height 34 ft)
FLOOR = 4.0                  # porch floor (probe in 00110; five steps)
CB, CC = D['CB'], D['CC']    # column base (top of the plinth block), capital top
EN = 30.5                    # portico entablature top (probe)
BAL = 35.0                   # balustrade rail top
PCX, PCZ, PR = plan.PC[0], plan.PC[1], plan.PR
RC = PR - 1.5                # column circle
COLS = [0, 36, 72, 108, 144, 180]
STEPS = [(36, 72), (72, 108), (108, 144)]       # flights of steps in front of the three middle bays (00110, 000114, author)
DU, VC = D['DU'], D['VC']    # dome axis
DRUM_R, DRUM0, DRUM1 = 15.0, RF, 43.0          # arcaded drum: radius, foot, cornice foot
DRUM_TOP = 45.0
DOME_R, DOME0 = 12.3, 46.5   # dome foot radius and height (probes)
DC, LT = D['DC'], D['LT']    # dome crown (lantern foot), lantern top
POLE = 71.8
ANNEX_H = 16.0               # the one-storey annexes (a guess: none of the photos shows them)

MATS = {
    'wall':   ([0.84, 0.81, 0.72, 1], 0.9),     # painted staff, buff
    'band':   ([0.70, 0.67, 0.59, 1], 0.9),     # shadow lines of the banded (rusticated) walls
    'trim':   ([0.94, 0.93, 0.89, 1], 0.8),
    'roof':   ([0.40, 0.40, 0.38, 1], 0.9),
    'dome':   ([0.30, 0.33, 0.36, 1], 0.4),     # the glazed dome between the ribs (00110 'glass dome')
    'glass':  ([0.12, 0.13, 0.14, 1], 0.3),
    'dark':   ([0.10, 0.10, 0.10, 1], 0.6),
    'door':   ([0.45, 0.40, 0.33, 1], 0.7),
    'floor':  ([0.60, 0.56, 0.48, 1], 0.9),
    'statue': ([0.90, 0.89, 0.86, 1], 0.7),
    'pole':   ([0.95, 0.95, 0.93, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
    'flagb':  ([0.20, 0.25, 0.55, 1], 0.9),
}


# ---------------------------------------------------------------- helpers (as ncr-model)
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


def tris_out(m, mat, P, T, hint):
    P = np.asarray(P, float); idx = []
    nrm = np.zeros_like(P)
    for a, b, c in T:
        n = np.cross(P[b] - P[a], P[c] - P[a])
        if n @ hint((P[a] + P[b] + P[c]) / 3) < 0:
            b, c = c, b; n = -n
        idx += [a, b, c]; nrm[a] += n; nrm[b] += n; nrm[c] += n
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1)[:, None], 1e-9)
    m.add(mat, P, nrm, idx)


def revolve(m, mat, cx, cz, prof, seg=48, a0=0.0, a1=2 * math.pi):
    full = abs(a1 - a0 - 2 * math.pi) < 1e-9
    n = seg if full else seg + 1
    P, T = [], []
    for r, y in prof:
        for j in range(n):
            a = a0 + (a1 - a0) * j / seg
            P.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    for k in range(len(prof) - 1):
        for j in range(seg):
            a, b = k * n + j, k * n + (j + 1) % n
            T += [(a, b, b + n), (a, b + n, a + n)]
    tris_out(m, mat, P, T, lambda c: np.array([c[0] - cx, 0.3, c[2] - cz]))


def arcpt(t, r):
    """Point on a circle round the portico centre; t deg from +u (0 = by the east pavilion), toward the front."""
    a = math.radians(t)
    return (PCX + r * math.cos(a), PCZ - r * math.sin(a))


def disc_sector(r0, r1, t0=0.0, t1=180.0, n=36):
    out = [arcpt(t0 + (t1 - t0) * k / n, r1) for k in range(n + 1)]
    inn = [(PCX, PCZ)] if r0 is None else [arcpt(t0 + (t1 - t0) * k / n, r0) for k in range(n + 1)][::-1]
    return Polygon(out + inn)


def portico_shape(r):
    """The portico at radius r: the half disc plus its straight sides back to the front wall."""
    arc = [arcpt(180 * k / 48, r) for k in range(49)]
    return Polygon([(PCX + r, plan.FRONT + 0.2)] + arc + [(PCX - r, plan.FRONT + 0.2)])


def beam(m, mat, p0, p1, r=0.12, seg=4):
    m.cyl(mat, p0, p1, r, seg=seg, cap=mat)


def statue(m, x, y, z, h=6.5, seated=False):
    """A draped figure, block-out: plinth, body, head, one raised arm."""
    m.box('statue', x - 1.0, x + 1.0, y, y + 1.2, z - 1.0, z + 1.0)
    y += 1.2
    if seated:
        m.box('statue', x - 1.6, x + 1.6, y, y + 2.2, z - 1.3, z + 1.6)
        m.cyl('statue', (x, y + 2.2, z + 0.4), (x, y + 4.6, z + 0.4), 0.8, seg=10, cap='statue')
        sphere(m, 'statue', (x, y + 5.1, z + 0.4), 0.5, seg=10, rings=6)
        return
    m.cyl('statue', (x, y, z), (x, y + h * 0.72, z), 0.65, seg=10, cap='statue')
    m.cyl('statue', (x, y, z), (x, y + h * 0.35, z), 0.9, seg=10, cap='statue')
    sphere(m, 'statue', (x, y + h * 0.82, z), 0.42, seg=10, rings=6)
    tube(m, 'statue', [(x + 0.5, y + h * 0.62, z), (x + 0.9, y + h * 0.75, z - 0.2), (x + 1.0, y + h * 0.95, z - 0.3)], 0.15, seg=6)


class Face:
    """An axis-aligned wall face: origin (u, v) at s = 0, unit step along s, outward normal; all in plan."""
    def __init__(self, a, b):
        a, b = np.array(a, float), np.array(b, float)
        self.o, self.L = a, float(np.linalg.norm(b - a))
        self.s = (b - a) / self.L
        self.n = np.array([self.s[1], -self.s[0]])      # outward for a clockwise ring (ring_of)

    def at(self, s, y, off=0.0):
        p = self.o + self.s * s + self.n * off
        return (p[0], y, p[1])

    def box(self, m, mat, s0, s1, y0, y1, off0, off1):
        a = self.o + self.s * s0 + self.n * off0; b = self.o + self.s * s1 + self.n * off1
        m.box(mat, a[0], b[0], y0, y1, a[1], b[1])

    def quad(self, m, mat, s0, s1, y0, y1, off):
        p = [self.at(s0, y0, off), self.at(s1, y0, off), self.at(s1, y1, off), self.at(s0, y1, off)]
        n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
        if n[0] * self.n[0] + n[2] * self.n[1] < 0:
            p = p[::-1]
        m.poly(mat, p)

    def window(self, m, s, w=4.0, y0=7.5, y1=17.5):
        """A tall window with an architrave, sill and a round-arched hood with a medallion (00110, 000114)."""
        self.quad(m, 'glass', s - w / 2, s + w / 2, y0, y1, 0.05)
        for a, b, c, d in [(s - w / 2 - 0.6, s - w / 2, y0 - 0.3, y1 + 0.6), (s + w / 2, s + w / 2 + 0.6, y0 - 0.3, y1 + 0.6),
                           (s - w / 2 - 0.9, s + w / 2 + 0.9, y0 - 0.8, y0 - 0.3), (s - w / 2 - 0.9, s + w / 2 + 0.9, y1 + 0.6, y1 + 1.1)]:
            self.box(m, 'trim', a, b, c, d, 0.0, 0.35)
        r = w / 2 + 0.9; cy = y1 + 1.1
        pts = [self.at(s + r * math.cos(math.pi * k / 16), cy + r * math.sin(math.pi * k / 16), 0.4) for k in range(17)]
        m.poly('trim', [self.at(s - r, cy, 0.4)] + pts[::-1] + [self.at(s + r, cy, 0.4)], two_sided=True)
        m.cyl('trim', self.at(s, cy + 1.2, 0.4), self.at(s, cy + 1.2, 0.6), 0.9, seg=14, cap='trim')


def banded(m, ring, y0, y1, step=1.45):
    """The banded walls: a shallow shadow line every course."""
    y = y0 + step
    while y < y1 - 0.3:
        walls(m, 'band', ring_of(Polygon(ring).buffer(0.06, join_style=2)), y, y + 0.16)
        y += step


# ---------------------------------------------------------------- build
def build():
    m = Mesh(MATS)
    main = Polygon(plan.MAIN)
    r_main = ring_of(main)

    # ---- the block: plinth, banded walls, frieze, cornice, parapet, roof
    slab(m, 'trim', main.buffer(0.5, join_style=2), 0.0, WT)
    walls(m, 'wall', r_main, WT, AT)
    banded(m, plan.MAIN, WT, FB)
    walls(m, 'trim', ring_of(main.buffer(0.25, join_style=2)), FB, FB + 0.5)
    walls(m, 'trim', ring_of(main.buffer(0.35, join_style=2)), CT - 1.4, CT - 0.9)
    walls(m, 'trim', ring_of(main.buffer(1.6, join_style=2)), CT - 0.6, CT)
    flat(m, 'trim', ring_of(main.buffer(1.6, join_style=2)), CT - 0.6, down=True)
    flat(m, 'trim', ring_of(main.buffer(1.6, join_style=2)), CT)
    m.poly  # (the soffit between the frieze and the crown reads as the wall)
    walls(m, 'trim', ring_of(main.buffer(0.3, join_style=2)), AT - 0.4, AT)
    flat(m, 'trim', ring_of(main.buffer(0.3, join_style=2)), AT)
    walls(m, 'wall', ring_of(main.buffer(-0.8, join_style=2))[::-1], RF, AT)
    flat(m, 'roof', ring_of(main.buffer(-0.8, join_style=2)), RF)

    # ---- corner pavilions: raised attic with a segmental pediment on the front and a statue (00110, 000114)
    for u0, u1 in [(0.0, plan.PAV_W), (60.6, 75.5)]:
        pv = Polygon([(u0, plan.PAV_V), (u1, plan.PAV_V), (u1, 37.4), (u0, 37.4)])
        slab(m, 'wall', pv.buffer(-0.2, join_style=2), AT, AT + 1.6)
        slab(m, 'trim', pv.buffer(0.1, join_style=2), AT + 1.6, AT + 2.0)
        c = (u0 + u1) / 2; z = plan.PAV_V - 0.1
        r = 5.0; ys = AT + 2.0
        k = (PAV_AT - ys) / r
        pts = [(c + r * math.cos(math.pi * i / 16), ys + k * r * math.sin(math.pi * i / 16), z) for i in range(17)]
        m.poly('trim', pts, two_sided=True)
        m.poly('wall', [(p[0], p[1], z + 4.0) for p in pts], two_sided=True)
        for i in range(16):
            a, b = pts[i], pts[i + 1]
            m.poly('trim', [a, b, (b[0], b[1], z + 4.0), (a[0], a[1], z + 4.0)], two_sided=True)
        m.cyl('trim', (c, ys + 1.3, z), (c, ys + 1.3, z - 0.2), 1.0, seg=14, cap='trim')
        m.box('trim', c - 1.3, c + 1.3, AT + 2.0, PAV_AT + 0.6, z + 4.5, z + 7.0)
        statue(m, c, PAV_AT + 0.6, z + 5.8)
        for x in (u0 + 0.8, u1 - 0.8):                                   # quoined corners
            m.box('trim', x - 0.9, x + 0.9, WT, FB, plan.PAV_V - 0.25, plan.PAV_V + 0.9)
    # statues at the back corners of the side bays (000114)
    for x in (1.1 + 1.0, 75.9 - 1.0):
        m.box('trim', x - 1.0, x + 1.0, AT, AT + 1.5, plan.BACK - 2.0, plan.BACK)
        statue(m, x, AT + 1.5, plan.BACK - 1.0, h=5.5)

    # ---- windows: one per pavilion front and side, two in each recessed side, one per rear bay
    W = []
    for (a, b) in zip(r_main, r_main[1:] + r_main[:1]):
        f = Face(a, b)
        if f.L < 10:
            continue
        mid = f.o + f.s * f.L / 2
        if abs(f.s[1]) < 1e-6 and f.n[1] < 0 and abs(mid[1] - plan.FRONT) < 0.5:
            continue                                                     # the wall behind the portico
        if f.L > 20:
            W += [(f, f.L / 3), (f, 2 * f.L / 3)]
        else:
            W.append((f, f.L / 2))
    for f, s in W:
        f.window(m, s)

    # ---- the portico: deck, steps, plinths, six Corinthian columns, curved entablature, balustrade, statues
    deck = portico_shape(PR + 0.3)
    slab(m, 'trim', deck, 0.0, FLOOR)
    flat(m, 'floor', ring_of(portico_shape(PR - 0.4)), FLOOR + 0.02)
    for t0, t1 in STEPS:
        for k in range(1, 6):
            y = FLOOR * (5 - k) / 5
            g = disc_sector(PR + 0.3 + (k - 1) * 1.1, PR + 0.3 + k * 1.1, t0 + 4, t1 - 4, n=10)
            slab(m, 'floor', g, 0.0, y + 0.01) if y > 0 else None
        for t in (t0 + 3, t1 - 3):                                       # cheek walls
            for j in range(6):
                r0 = PR + 0.3 + j * 1.1
                p0, p1 = arcpt(t - 1.2, r0), arcpt(t + 1.2, r0 + 1.1)
                m.box('trim', min(p0[0], p1[0]), max(p0[0], p1[0]), 0.0, FLOOR * (1 - j / 6) + 0.3, min(p0[1], p1[1]), max(p0[1], p1[1]))
    for t in COLS:
        u, v = arcpt(t, RC)
        m.box('trim', u - 1.4, u + 1.4, FLOOR, CB - 0.3, v - 1.4, v + 1.4)
        m.cyl('trim', (u, CB - 0.3, v), (u, CB + 0.4, v), 1.25, seg=16, cap='trim')
        m.cyl('wall', (u, CB + 0.4, v), (u, CC - 2.2, v), 1.0, seg=20, cap=None)
        m.cyl('trim', (u, CC - 2.2, v), (u, CC - 0.5, v), 1.05, seg=16, cap=None)       # capital bell
        m.cyl('trim', (u, CC - 1.2, v), (u, CC - 0.5, v), 1.45, seg=16, cap='trim')     # leaves and volutes
        m.box('trim', u - 1.55, u + 1.55, CC - 0.5, CC, v - 1.55, v + 1.55)
    # entablature (outer face, inner face, soffit), cornice crown, the porch ceiling
    outer, inner = RC + 1.4, RC - 1.4
    revolve(m, 'wall', PCX, PCZ, [(outer, CC), (outer, EN - 1.2)], seg=48, a0=-math.pi, a1=0.0)
    revolve(m, 'trim', PCX, PCZ, [(outer + 0.3, EN - 2.6), (outer + 0.3, EN - 2.2)], seg=48, a0=-math.pi, a1=0.0)
    revolve(m, 'trim', PCX, PCZ, [(outer + 1.2, EN - 1.2), (outer + 1.2, EN)], seg=48, a0=-math.pi, a1=0.0)
    slab(m, 'trim', portico_shape(outer + 1.2), EN - 1.25, EN, bottom=True)
    flat(m, 'trim', ring_of(portico_shape(inner)), CC, down=True)
    slab(m, 'trim', portico_shape(outer).difference(portico_shape(inner)), CC - 0.05, CC)
    walls(m, 'wall', ring_of(portico_shape(inner))[::-1], CC, EN - 1.25)
    # the roof terrace balustrade with pedestals; statues on four of them
    rb = outer + 0.4
    revolve(m, 'trim', PCX, PCZ, [(rb, EN), (rb, EN + 0.7)], seg=48, a0=-math.pi, a1=0.0)
    revolve(m, 'trim', PCX, PCZ, [(rb, BAL - 0.5), (rb, BAL)], seg=48, a0=-math.pi, a1=0.0)
    revolve(m, 'trim', PCX, PCZ, [(rb - 0.8, BAL - 0.5), (rb - 0.8, BAL)], seg=48, a0=-math.pi, a1=0.0)
    for k in range(91):
        t = 180 * k / 90
        if any(abs(t - c) < 2.5 for c in COLS):
            continue
        u, v = arcpt(t, rb - 0.4)
        m.cyl('trim', (u, EN + 0.7, v), (u, BAL - 0.5, v), 0.22, seg=6, cap=None)
    for t in COLS:
        u, v = arcpt(t, rb - 0.4)
        m.box('trim', u - 0.9, u + 0.9, EN, BAL + 0.4, v - 0.9, v + 0.9)
        if t in (36, 72, 108, 144):
            statue(m, u, BAL + 0.4, v, h=6.5)

    # ---- the front door behind the portico
    fd = Face((PCX + 3.5, plan.FRONT), (PCX - 3.5, plan.FRONT))
    fd.quad(m, 'door', 0, 7.0, FLOOR, FLOOR + 11.0, 0.05)
    fd.box(m, 'trim', -0.8, 7.8, FLOOR + 11.0, FLOOR + 12.0, 0.0, 0.4)
    for s in (-0.8, 7.0):
        fd.box(m, 'trim', s, s + 0.8, FLOOR, FLOOR + 11.0, 0.0, 0.4)

    # ---- the arcaded drum, the glazed ribbed dome, lantern and flagpole
    n_arch = 12
    revolve(m, 'wall', DU, VC, [(DRUM_R, DRUM0), (DRUM_R, DRUM1)], seg=48)
    revolve(m, 'trim', DU, VC, [(DRUM_R + 0.6, DRUM1), (DRUM_R + 0.6, DRUM_TOP), (DOME_R + 1.0, DRUM_TOP)], seg=48)
    revolve(m, 'trim', DU, VC, [(DOME_R + 1.0, DRUM_TOP), (DOME_R + 1.0, DOME0), (DOME_R, DOME0)], seg=48)
    for k in range(n_arch):
        a = 2 * math.pi * (k + 0.5) / n_arch
        c, s_ = math.cos(a), math.sin(a)
        tx, tz = -s_, c                                                  # tangent
        P = lambda dt, y, off=0.0: (DU + (DRUM_R + off) * c + dt * tx, y, VC + (DRUM_R + off) * s_ + dt * tz)
        w = 1.6; y0, y1 = DRUM0 + 3.0, DRUM1 - 3.2
        arc = [P(w * math.cos(math.pi * i / 10), y1 + w * math.sin(math.pi * i / 10), 0.05) for i in range(11)]
        m.poly('glass', [P(w, y0, 0.05)] + arc + [P(-w, y0, 0.05)], two_sided=True)
        tube(m, 'trim', [P(w * math.cos(math.pi * i / 10), y1 + w * math.sin(math.pi * i / 10), 0.15) for i in range(11)], 0.25, seg=5)
        a2 = 2 * math.pi * k / n_arch                                    # pilaster with a cartouche between arches
        c2, s2 = math.cos(a2), math.sin(a2)
        m.cyl('trim', (DU + (DRUM_R + 0.2) * c2, DRUM0, VC + (DRUM_R + 0.2) * s2),
              (DU + (DRUM_R + 0.2) * c2, DRUM1, VC + (DRUM_R + 0.2) * s2), 0.55, seg=6, cap='trim')
        m.cyl('trim', (DU + (DRUM_R + 0.3) * c2, DRUM1 - 3.0, VC + (DRUM_R + 0.3) * s2),
              (DU + (DRUM_R + 0.9) * c2, DRUM1 - 3.0, VC + (DRUM_R + 0.9) * s2), 1.0, seg=10, cap='trim')
        if k % 3 == 0:                                                   # flags round the dome (000114, opc 0023)
            x, z = DU + (DRUM_R + 0.3) * c2, VC + (DRUM_R + 0.3) * s2
            m.cyl('pole', (x, DRUM_TOP, z), (x, DRUM_TOP + 11.0, z), 0.1, seg=6, cap='pole')
            m.poly('flag' if k % 2 else 'flagb', [(x, DRUM_TOP + 10.8, z), (x, DRUM_TOP + 7.5, z), (x + 2.6 * -s2, DRUM_TOP + 9.2, z + 2.6 * c2)], two_sided=True)
        if k % 3 == 1:                                                   # statues on the drum (00110)
            statue(m, DU + (DRUM_R - 0.6) * math.cos(a), DRUM_TOP, VC + (DRUM_R - 0.6) * math.sin(a), h=5.5)
    b = (DC - DOME0) / math.sqrt(1 - (1.8 / DOME_R) ** 2)
    prof = []
    for k in range(25):
        r = DOME_R - (DOME_R - 1.8) * k / 24
        prof.append((r, DOME0 + b * math.sqrt(max(0.0, 1 - (r / DOME_R) ** 2))))
    revolve(m, 'dome', DU, VC, prof, seg=72)
    for k in range(12):                                                  # ribs
        a = 2 * math.pi * k / 12
        tube(m, 'trim', [(DU + (r + 0.15) * math.cos(a), y, VC + (r + 0.15) * math.sin(a)) for r, y in prof], 0.38, seg=6)
    revolve(m, 'trim', DU, VC, [(DOME_R + 0.2, DOME0), (DOME_R + 0.2, DOME0 + 0.8)], seg=48)
    m.cyl('trim', (DU, DC, VC), (DU, LT - 0.8, VC), 1.6, seg=12, cap='trim')
    m.cyl('trim', (DU, LT - 0.8, VC), (DU, LT, VC), 2.0, seg=12, cap='trim')
    sphere(m, 'trim', (DU, LT + 0.6, VC), 0.8, seg=10, rings=6)
    m.cyl('pole', (DU, LT, VC), (DU, POLE, VC), 0.15, seg=8, cap='pole')
    m.poly('flag', [(DU, POLE - 0.3, VC), (DU, POLE - 4.0, VC), (DU + 7.0, POLE - 2.0, VC - 1.0)], two_sided=True)

    # ---- the annexes behind: plain one-storey wings
    for ring in (plan.ANNEX_A, plan.ANNEX_B):
        g = Polygon(ring)
        slab(m, 'trim', g.buffer(0.3, join_style=2), 0.0, WT)
        walls(m, 'wall', ring_of(g), WT, ANNEX_H)
        slab(m, 'trim', g.buffer(0.6, join_style=2), ANNEX_H, ANNEX_H + 0.6, bottom=True)
        flat(m, 'roof', ring_of(g.buffer(0.55, join_style=2)), ANNEX_H + 0.62)
        for a, bb in zip(ring_of(g), ring_of(g)[1:] + ring_of(g)[:1]):
            f = Face(a, bb)
            if f.L < 10 or abs(((f.o + f.s * f.L / 2)[1]) - plan.BACK) < 0.5:
                continue
            for s in np.arange(5.0, f.L - 3.0, 9.0):
                f.window(m, s, w=3.4, y0=5.0, y1=11.5)

    # ---- the seated 'Missouri' on her plinth, in front of the west pavilion (000114, opc 0023; not yet in 00110)
    sx, sz = 9.0, 11.0
    m.box('trim', sx - 3.2, sx + 3.2, 0.0, 4.2, sz - 2.4, sz + 2.4)
    m.box('trim', sx - 3.6, sx + 3.6, 0.0, 0.6, sz - 2.8, sz + 2.8)
    statue(m, sx, 4.2, sz, seated=True)

    tris, nbytes = write_glb(m, ROOT / 'out' / 'missouri.glb', 0.0, 'missouri', 'missouri-model/build_missouri.py')
    print('triangles', tris, 'bytes', nbytes)

    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': 'GLB origin = plan (u 0, v 0): the corner of the outline\'s box at the portico\'s front, on the ground',
            'rotation_ccw_deg': round(rot, 2), 'plan_top_bearing_deg': round((90 - rot + 270) % 360, 1),
            'glb_axes': 'GLB +X = plan u (along the front, north-east), +Y up, +Z = plan v (toward the back, south-east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'near corner level with the National Cash Register foot (85.8) in UO b216 00597; graded by manufactures-model/scripts/manuf_ground.py',
            'heights_ft_above_ground': {'porch_floor': FLOOR, 'cornice': round(CT, 2), 'parapet': round(AT, 2),
                                        'pavilion_attics': PAV_AT, 'column_capitals': round(CC, 2), 'portico_entablature': EN,
                                        'balustrade': BAL, 'drum_top': DRUM_TOP, 'dome_crown': round(DC, 2),
                                        'lantern_top': round(LT, 2), 'flagpole': POLE},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 365 (June 1905 Sanborn sheet 1), fitted in scripts/plan.py (IoU 0.99)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    build()

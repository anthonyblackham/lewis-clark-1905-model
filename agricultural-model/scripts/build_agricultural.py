"""Parametric model of the 1905 Agricultural & Horticultural Building, fair-time state.

Plan: scripts/plan.py (the June 1905 Sanborn footprint, symmetrised; the catalogue plan n94 agrees). Heights:
data/fitted_dims.json and the probes in scripts/camera_match.py (JWpic-000130 and UO b225 00761).
Colours: red roof, gold dome with white ribs (a coloured view of the fair; author, 2026-12-14).
Writes ../out/agricultural.glb, ../out/placement.json and ../out/agricultural_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the building from its middle (north-west +), Z across from the south-west
(garden) side, Y up from grade. GLB in metres, centred on (0, W/2) at grade, -Z = south-west.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, newell, write_glb  # noqa: E402
import plan  # noqa: E402

FD = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
L, W, X0 = plan.L, plan.W, plan.X0
EAVE = FD['EAVE']              # 49.6 lower edge of the roof (Sanborn: 52 to the eaves)
OV = 6.0                       # roof overhang past the walls (fit 8.5 ft; the bracket ends, kept a little shorter)
DECK = 84.0                    # flat roof deck behind the slopes (Sanborn: 84 to the top; U761 probe: 83-84)
PITCH = 32.2                   # roof slope: the deck's corners at (-169.5, 84, 65.7), solved from JW130 and the night stereograph LoC 2022654032 together (each alone within 1.5 ft across; 25.0 before 2026-12-22)
CBC = FD['CBC']                # 50.5 corner blocks: top of the cornice
CB_PAR = CBC + 4.0             # their parapet (JW130: urn pedestals at the corners, about 4 ft up)
GAB = FD['GAB']                # 64.3 arched gables on the corner-block bays
PCOR = FD['PCOR']              # 60.6 centre pavilions: corner-pier cornice
PGAB = FD['PGAB']              # 76.5 their curved centre gable
CUP_BASE, CUP_TOP = 82.4, 96.5 # pavilion cupolas (U761 probes on the piers' front: dome foot, finial)
TEMP_TOP = 112.6               # the small temple on the pavilion gable (U761 probe at the set-back wall)
PIER, RECESS = 21.3, 8.8       # the pavilion's two piers stand 8.8 ft in front of the entrance wall (JW130 8.8-9.8, S6 9.4-10.4; 2026-12-22)
DOME_R = 40.0                  # U761 probe: 82.5 ft across at the base (silhouette)
DOME_BASE = 96.0               # U761 probe 95-96
DC, LT = FD['DC'], FD['LT']    # 133.3 crown, 153.8 lantern tip (Sanborn: up to 150)
SILL = FD['SILL']              # 5.0 door sills
WIN_SILL, WIN_TOP, WIN_W = 13.5, 29.0, 6.5     # main-wall windows (U761 probes)
QUAT_Y, QUAT_R = 40.5, 3.5     # quatrefoil openings in the frieze
BAY = 24.85                    # window bay (U761 probes, garden side)
GRADE = 86.9                   # Y = 0: the ground at the garden side's wall = the Grand Court's there (sunken-gardens-model/scripts/court.py); floor 89.9 (Sanborn: 88 at the east corner)
# second camera match (scripts/match_bases.py, data/bases.json; 1-3 px): these replace the first fit's values
EAVE, OV, CBC, GAB = 47.5, 6.0, 52.1, 62.5
CB_PAR = CBC + 5.0
PCOR, DC, LT, SILL = 61.6, 134.2, 154.8, 3.0
WIN_SILL, WIN_TOP, WIN_W, QUAT_Y = 14.8, 30.9, 7.0, 41.6
PITCH_LONG, PITCH_END = 24.9, 24.5
SE_GROUND, NW_GROUND = 2.5, 1.5                # ground above Y = 0 at the end walls: U1556 (fair time); Sanborn's 87 at both north-west corners
WALL_T = 1.2
RIB_PH = 0.5                   # turn of the first rib, in rib spacings (JW130 and 2022654032 both read 10-14 deg; 15 taken, even about the axes)
LANT = ((9.0, 0.0), (7.2, 3.2), (6.6, 4.2), (5.0, 8.0), (5.6, 9.6), (5.2, 11.0), (2.6, 13.6), (3.2, 15.0), (2.8, 16.2), (1.3, 17.4))      # lantern profile over DC - 1 (radius, height), read off 2022654032
RIB_N = 12                     # night stereographs LoC 2022654031 and 2022654032: ribs 31 deg apart (16 before 2026-12-22)

MATS = {
    'stucco':  ([0.88, 0.86, 0.80, 1], 0.9),
    'plinth':  ([0.74, 0.72, 0.67, 1], 0.9),
    'trim':    ([0.95, 0.94, 0.90, 1], 0.8),
    'roof':    ([0.62, 0.20, 0.15, 1], 0.85),   # red (coloured view)
    'deck':    ([0.45, 0.42, 0.40, 1], 0.95),
    'gold':    ([0.80, 0.60, 0.22, 1], 0.45),   # dome glazing, gold (coloured view)
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'canopy':  ([0.55, 0.22, 0.17, 1], 0.8),
    'step':    ([0.70, 0.69, 0.66, 1], 0.95),
    'floor':   ([0.58, 0.48, 0.36, 1], 0.9),
    'vine':    ([0.16, 0.24, 0.10, 1], 1.0),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


def X(u):
    return u - X0


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts, two_sided=two)


def hexa(m, mat, c):
    c = np.asarray(c, float); ctr = c.mean(0)
    for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        q = c[list(f)]
        face(m, mat, q, q.mean(0) - ctr)


def prism_uw(m, mat, poly_uw, y0, y1, cap=None):
    """Vertical prism over a plan polygon given in (u, w)."""
    pts = [(X(u), w) for u, w in poly_uw]
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    if a < 0:
        pts = pts[::-1]
    n = len(pts)
    for i in range(n):
        (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
        out = np.array([z1 - z0, 0, -(x1 - x0)])            # outward: the polygon is counter-clockwise in (x, z)
        face(m, mat, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], out)
    face(m, cap or mat, [(x, y1, z) for x, z in pts], (0, 1, 0))
    face(m, cap or mat, [(x, y0, z) for x, z in pts], (0, -1, 0))


class Wall:
    """A straight wall face: from (u0, w0) to (u1, w1), outward normal n (in u, w)."""
    def __init__(self, a, b, n):
        self.a = np.array([X(a[0]), a[1]], float); self.b = np.array([X(b[0]), b[1]], float)
        self.t = (self.b - self.a) / np.linalg.norm(self.b - self.a); self.n = np.array(n, float)
        self.len = float(np.linalg.norm(self.b - self.a))

    def P(self, s, y, d=0.0):
        p = self.a + self.t * s + self.n * d
        return (p[0], y, p[1])

    def out3(self):
        return np.array([self.n[0], 0, self.n[1]])

    def panel(self, m, mat, sy, d=0.06):
        face(m, mat, [self.P(s, y, d) for s, y in sy], self.out3())

    def block(self, m, mat, s0, s1, y0, y1, d0, d1):
        hexa(m, mat, [self.P(s0, y0, d0), self.P(s1, y0, d0), self.P(s1, y0, d1), self.P(s0, y0, d1),
                      self.P(s0, y1, d0), self.P(s1, y1, d0), self.P(s1, y1, d1), self.P(s0, y1, d1)])


def arc_ring(m, mat, wall, sc, yc, r0, r1, d0, d1, n=12):
    """Half-round moulding: from radius r0 to r1, standing from d0 out to d1."""
    o = wall.out3(); P = lambda r, t, d: wall.P(sc + r * math.cos(t), yc + r * math.sin(t), d)      # noqa: E731
    for t, v in zip(np.linspace(0, math.pi, n + 1), np.linspace(0, math.pi, n + 1)[1:]):
        c = np.array([wall.t[0] * math.cos((t + v) / 2), math.sin((t + v) / 2), wall.t[1] * math.cos((t + v) / 2)])
        face(m, mat, [P(r0, t, d1), P(r1, t, d1), P(r1, v, d1), P(r0, v, d1)], o); face(m, mat, [P(r1, t, d0), P(r1, t, d1), P(r1, v, d1), P(r1, v, d0)], c)
        face(m, mat, [P(r0, t, d0), P(r0, t, d1), P(r0, v, d1), P(r0, v, d0)], -c); face(m, mat, [P(r0, t, d0), P(r1, t, d0), P(r1, v, d0), P(r0, v, d0)], -o)


def arch_slab(m, mat, wall, s0, s1, y0, y1, sc, hw, spring, d0, d1, n=8):
    """A wall panel with an open round-headed arch through it."""
    wall.block(m, mat, s0, sc - hw, y0, y1, d0, d1); wall.block(m, mat, sc + hw, s1, y0, y1, d0, d1); o = wall.out3(); T = np.linspace(0, math.pi, n + 1)
    for t, v in zip(T, T[1:]):
        a, b = (sc + hw * math.cos(t), spring + hw * math.sin(t)), (sc + hw * math.cos(v), spring + hw * math.sin(v))
        for d, e in ((d1, 1), (d0, -1)): face(m, mat, [wall.P(*a, d), wall.P(a[0], y1, d), wall.P(b[0], y1, d), wall.P(*b, d)], o * e)
        face(m, mat, [wall.P(*a, d0), wall.P(*a, d1), wall.P(*b, d1), wall.P(*b, d0)], -np.array([wall.t[0] * math.cos((t + v) / 2), math.sin((t + v) / 2), wall.t[1] * math.cos((t + v) / 2)]))


def obelisk(m, x, y, z, h, r):
    """Obelisk finial on a small vase."""
    cone(m, 'trim', (x, y, z), (x, y + h * .22, z), r * 1.1, r * .5, 8); cone(m, 'trim', (x, y + h * .22, z), (x, y + h * .34, z), r * .5, r * 1.25, 8); cone(m, 'trim', (x, y + h * .34, z), (x, y + h * .93, z), r * 1.15, r * .5, 4); cone(m, 'trim', (x, y + h * .93, z), (x, y + h, z), r * .5, .03, 4)


def ball(m, x, y, z, r):
    cone(m, 'trim', (x, y, z), (x, y + r, z), r * .8, r * .55, 8); c = y + r * 1.7
    for a, b in ((-1, -.5), (-.5, .3), (.3, .8), (.8, 1)): cone(m, 'trim', (x, c + r * a, z), (x, c + r * b, z), r * math.sqrt(1 - a * a) + .01, r * math.sqrt(1 - b * b) + .01, 8)


def vase(m, x, y, z, h, r):
    """The urn-shaped foot of a flagpole."""
    for (a, u), (b, v) in zip(((r * .75, 0), (r * .95, .25), (r * .4, .5), (r * .85, .72), (r * .5, .9), (r * .55, 1)), ((r * .95, .25), (r * .4, .5), (r * .85, .72), (r * .5, .9), (r * .55, 1), (.15, 1.02))): cone(m, 'trim', (x, y + h * u, z), (x, y + h * v, z), a, b, 8)


def star(m, wall, sc, y, r, d=.1):
    """Six-pointed star moulding round a small lobed window."""
    for k, (R, mat) in enumerate(((r, 'trim'), (r * .84, 'stucco'), (r * .74, 'trim'))):
        wall.panel(m, mat, [(sc + (R if i % 2 == 0 else R * .62) * math.sin(math.pi * i / 6), y + (R if i % 2 == 0 else R * .62) * math.cos(math.pi * i / 6)) for i in range(12)], d + .12 * k)
    wall.panel(m, 'glass', [(sc + r * .42 * (1 + .13 * math.cos(6 * t)) * math.cos(t), y + r * .42 * (1 + .13 * math.cos(6 * t)) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], d + .36)


def scroll(m, wall, sc, w, y0, y1, d):
    """Scroll bracket: deep at the top, stepping in to the wall (y1 top, y0 foot)."""
    h = y1 - y0
    for a, b, k in ((.62, 1, 1.), (.34, .62, .62), (.1, .34, .4), (0, .1, .55)): wall.block(m, 'trim', sc - w / 2, sc + w / 2, y0 + h * a, y0 + h * b, 0, d * k)


def ogee_window(m, wall, sc, sill, top, w):
    """Tall window with a pointed (ogee) head, carved colonnettes with urns, and a bracketed sill (U1556 close up)."""
    h2 = w / 2; spring = top - w * 0.55; big = w > 5
    prof = lambda g: [(sc - h2 - g, spring), (sc - h2 * .82 - g, spring + w * .22), (sc - h2 * .38 - g * .7, spring + w * .38), (sc, top + g * 1.4), (sc + h2 * .38 + g * .7, spring + w * .38), (sc + h2 * .82 + g, spring + w * .22), (sc + h2 + g, spring)]      # noqa: E731
    e = .9 if big else .6; wall.panel(m, 'trim', [(sc - h2 - e, sill), (sc + h2 + e, sill)] + prof(e)[::-1], .3); wall.panel(m, 'glass', [(sc - h2, sill), (sc + h2, sill)] + prof(0)[::-1], .36)
    if big:
        for t in (-1, 0, 1): wall.panel(m, 'plinth', [(sc + t * w / 4 - .07, sill), (sc + t * w / 4 + .07, sill), (sc + t * w / 4 + .07, spring + 1), (sc + t * w / 4 - .07, spring + 1)], .4)
        for k in (-1, 1):
            c = sc + k * (h2 + 1.75); p = wall.P(c, 0, .55); m.cyl('trim', (p[0], sill, p[2]), (p[0], spring, p[2]), .62, seg=8, cap=None)
            for a, b, q in ((sill, sill + .9, 1.0), (sill + 3.4, sill + 4.2, .85), (spring, spring + 1.0, 1.1), (spring + 2.4, spring + 3.0, 1.35)): wall.block(m, 'trim', c - q, c + q, a, b, 0, 1.2)
            wall.block(m, 'trim', c - .8, c + .8, spring + 1.0, spring + 2.4, 0, .9); wall.block(m, 'trim', c - .95, c + .95, spring + 3.0, spring + 4.3, 0, .9); wall.block(m, 'trim', c - .5, c + .5, spring + 4.3, spring + 6.0, 0, .7)
            scroll(m, wall, c, 1.4, sill - 2.6, sill - .8, 1.2)
        wall.block(m, 'trim', sc - 7.0, sc + 7.0, sill - .8, sill, 0, 1.7); wall.block(m, 'trim', sc - .9, sc + .9, top + .8, top + 3.0, 0, .7); wall.block(m, 'trim', sc - .5, sc + .5, top + 3.0, top + 4.4, 0, .6)
    else:
        for k in (-1, 1): wall.block(m, 'trim', sc + k * (h2 + 1.) - .4, sc + k * (h2 + 1.) + .4, sill, top + .6, 0, .5)
        wall.block(m, 'trim', sc - h2 - 1.8, sc + h2 + 1.8, sill - .6, sill, 0, .8); wall.block(m, 'trim', sc - h2 - 1.6, sc + h2 + 1.6, top + .6, top + 1.3, 0, .8); wall.block(m, 'trim', sc - .8, sc + .8, top + 1.3, top + 3., 0, .5)


def quatrefoil(m, wall, sc, y, r):
    """Four-lobed window in a broad moulded frame, 11.4 ft wide and 9.5 high (U1556)."""
    for mat, a, q, d in (('trim', .62 * r, .92 * r, .3), ('glass', .5 * r, .52 * r, .4)):
        for k in range(4):
            c = (sc + math.cos(math.pi / 2 * k) * a, y + math.sin(math.pi / 2 * k) * a * .85)
            wall.panel(m, mat, [(c[0] + q * math.cos(t), c[1] + q * .82 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], d + .005 * k)


def cone(m, mat, p0, p1, r0, r1, seg):
    a = np.linspace(0, 2 * math.pi, seg + 1); P = lambda p, r, t: (p[0] + r * math.cos(t), p[1], p[2] + r * math.sin(t))      # noqa: E731
    for t, v in zip(a, a[1:]): face(m, mat, [P(p0, r0, t), P(p0, r0, v), P(p1, r1, v), P(p1, r1, t)], np.array([math.cos((t + v) / 2), .3, math.sin((t + v) / 2)]))


def steps(m, wall, sc, hw, top, ground, landing=1.5, tread=1.15):
    """Steps on three sides, down to the ground (heights above Y = 0); they run on below it so no gap shows."""
    n = max(1, int(round((top - ground) / 0.6)))
    for i in range(n):
        wall.block(m, 'step', sc - hw - tread * i, sc + hw + tread * i, -2.5, top - (top - ground) / n * i, 0, landing + tread * i)


def hood(m, wall, sc, hw, y, depth, rise):
    """Tiled hood: a hipped lean-to on brackets."""
    a, b, c, d = wall.P(sc - hw, y, depth), wall.P(sc + hw, y, depth), wall.P(sc + hw, y, 0), wall.P(sc - hw, y, 0)
    r0, r1 = wall.P(sc - hw + depth * .8, y + rise, 0), wall.P(sc + hw - depth * .8, y + rise, 0); o = wall.out3(); t = np.array([wall.t[0], 0, wall.t[1]]); up = np.array([0, 1, 0])
    face(m, 'canopy', [a, b, r1, r0], up + o); face(m, 'canopy', [b, c, r1], up + t); face(m, 'canopy', [d, a, r0], up - t); face(m, 'trim', [a, b, c, d], -up)
    wall.block(m, 'trim', sc - hw, sc + hw, y - .7, y, depth - .5, depth)
    if rise < 4: wall.block(m, 'trim', sc - 1.3, sc + 1.3, y - 3.4, y - .7, 0, 2.5)      # bracket over the arch (U1556)
    for e in (-1, 1): wall.block(m, 'trim', sc + e * hw - .25, sc + e * hw + .25, y - .7, y, 0, depth)


def column(m, wall, sc, y0, ped, top):
    """Carved engaged column on a pedestal."""
    wall.block(m, 'stucco', sc - 2.0, sc + 2.0, y0, ped - .6, 0, 2.6); wall.block(m, 'trim', sc - 2.4, sc + 2.4, ped - .6, ped, 0, 3.0)
    p = wall.P(sc, 0, 1.5); m.cyl('trim', (p[0], ped, p[2]), (p[0], top - 2, p[2]), 1.15, seg=10, cap=None)
    for y in (ped + 2.5, ped + 9.0): m.cyl('trim', (p[0], y, p[2]), (p[0], y + .8, p[2]), 1.45, seg=10, cap='trim')
    wall.block(m, 'trim', sc - 1.7, sc + 1.7, top - 2, top, 0, 3.2)


def fan(m, wall, sc, y, r, mat='glass', d=.12):
    wall.panel(m, mat, [(sc + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, math.pi, 13)], d)


def door(m, wall, sc, ground):
    """End-wall door (U1556): 10.2 ft wide, 15.8 ft head, a carved panel and fanlight over it, columns and a hood."""
    hw = 5.1
    wall.panel(m, 'door', [(sc - hw, SILL), (sc + hw, SILL), (sc + hw, 15.8), (sc - hw, 15.8)], .1)
    wall.block(m, 'trim', sc - hw - .7, sc + hw + .7, 15.8, 16.6, 0, .6); wall.block(m, 'trim', sc - hw + .6, sc + hw - .6, 17.3, 23.4, 0, .3)
    fan(m, wall, sc, 24.6, 6.3, 'trim', .15); fan(m, wall, sc, 24.8, 4.8, 'glass', .22); wall.block(m, 'trim', sc - hw - .7, sc + hw + .7, 23.8, 24.7, 0, .7)
    for t in np.linspace(0, math.pi, 6)[1:-1]:
        wall.panel(m, 'trim', [(sc + a * math.cos(t + b), 24.8 + a * math.sin(t + b)) for a, b in ((1., -.12), (4.8, -.025), (4.8, .025), (1., .12))], .28)
    for e in (-1, 1):
        wall.block(m, 'trim', sc + e * (hw + .5) - .5, sc + e * (hw + .5) + .5, SILL, 24.7, 0, .5); column(m, wall, sc + e * 9.2, -2.5, 12.1, 33.4)
    hood(m, wall, sc, 15.8, 34.0, 8.7, 3.8); steps(m, wall, sc, 7.0, SILL, ground)


def small_door(m, wall, sc):
    """Under the middle window of each half of the long sides, with five steps (U761, S6, U743)."""
    wall.panel(m, 'trim', [(sc - 4.6, SILL), (sc + 4.6, SILL), (sc + 4.6, WIN_SILL - 1), (sc - 4.6, WIN_SILL - 1)], .4)
    wall.panel(m, 'plinth', [(sc - 3.7, SILL), (sc + 3.7, SILL), (sc + 3.7, 10.8), (sc - 3.7, 10.8)], .46); wall.panel(m, 'door', [(sc - .08, SILL), (sc + .08, SILL), (sc + .08, 10.8), (sc - .08, 10.8)], .5)
    wall.block(m, 'trim', sc - 5.2, sc + 5.2, 11.6, 12.5, 0, 1.1); steps(m, wall, sc, 6.5, SILL, 0.0, 2.5)


def arched_gable(m, wall, sc, half, base, apex, d):
    """Half-round gable on the cornice: a bold hood moulding over a flush face with a star window, and an open belfry on top (U1556, JW130)."""
    r = min(half, apex - base); yc = apex - r
    for dd in (d, d - 9.0): face(m, 'stucco', [wall.P(sc + r * math.cos(t), yc + r * math.sin(t), dd) for t in np.linspace(0, math.pi, 15)], wall.out3() * (1 if dd == d else -1))
    arc_ring(m, 'trim', wall, sc, yc, r - 1.7, r + .5, d - 9.0, 3.3, 14); arc_ring(m, 'trim', wall, sc, yc, r - 2.6, r - 1.7, 0, 1.6, 14); star(m, wall, sc, 48.7, 5.7)
    D0, D1 = d - 4.3, d - 1.5; arch_slab(m, 'trim', wall, sc - 3.9, sc + 3.9, apex - .6, 69.4, sc, 1.55, 65.6, D0, D1)
    for e in (-1, 1):
        wall.block(m, 'trim', sc + e * 4.9 - 1.1, sc + e * 4.9 + 1.1, apex - 1.4, 64.6, D0 + .4, D1 - .4); wall.block(m, 'trim', sc + e * 3.1 - .6, sc + e * 3.1 + .6, 63, 69.4, D0 - .4, D1 + .4)
        p = wall.P(sc + e * 3.5, 0, (D0 + D1) / 2); ball(m, p[0], 70.4, p[2], .85)
    wall.block(m, 'trim', sc - 4.8, sc + 4.8, 69.4, 70.4, D0 - .9, D1 + .9); wall.block(m, 'trim', sc - 1.7, sc + 1.7, 70.4, 72.0, D0 + .3, D1 - .3); p = wall.P(sc, 0, (D0 + D1) / 2); obelisk(m, p[0], 72., p[2], 7.2, 1.0)


# ---------------------------------------------------------------- the masses

def corner_poly(cu, cw):
    """Corner block: a plain box, faces 9.3 ft inside the Sanborn's outer line (S6, U1556, JW130). The Sanborn's outer strips are the tiled hoods."""
    f = plan.CB_FACE
    q = [(plan.CB_U, f), (f, f), (f, plan.CB_W), (plan.CB_U, plan.CB_W)]
    return [(u if cu == 0 else L - u, w if cw == 0 else W - w) for u, w in q]


def shell(m):
    lw, ew = plan.LONG_WALL, plan.END_WALL
    main = [(ew, lw), (L - ew, lw), (L - ew, W - lw), (ew, W - lw)]
    prism_uw(m, 'stucco', main, -2.5, EAVE, cap='deck')
    for cu in (0, L):
        for cw in (0, W):
            poly = corner_poly(cu, cw)
            prism_uw(m, 'stucco', poly, -2.5, CBC, cap='deck'); c_ = np.mean(np.array(poly), 0)
            prism_uw(m, 'plinth', [tuple(c_ + (np.array(p) - c_) * 1.014) for p in poly], -2.5, 5.7)
            prism_uw(m, 'trim', poly, CBC, CBC + 1.2)
            # parapet: a ring just inside the outline, up to CB_PAR
            ctr = np.mean(np.array(poly), 0)
            prism_uw(m, 'stucco', [tuple(ctr + (np.array(p) - ctr) * 0.97) for p in poly], CBC + 1.2, CB_PAR, cap='deck')
    for w0, w1 in ((plan.PAV_OUT, lw + 1), (W - plan.PAV_OUT, W - lw - 1)):      # two piers, the entrance wall set back between them
        g = 1 if w1 > w0 else -1; h = plan.PAV_HALF
        for a, b in ((-h, -h + PIER), (h - PIER, h)): prism_uw(m, 'stucco', [(X0 + a, w0), (X0 + b, w0), (X0 + b, w1 + 24 * g), (X0 + a, w1 + 24 * g)], -2.5, PCOR - 1.5, cap='deck')
        prism_uw(m, 'stucco', [(X0 - h + PIER, w0 + RECESS * g), (X0 + h - PIER, w0 + RECESS * g), (X0 + h - PIER, w1), (X0 - h + PIER, w1)], -2.5, PCOR - 1.5, cap='deck')
    # plinth and the bracketed frieze under the eave, all round the main walls
    for wall in main_walls():
        wall.block(m, 'plinth', 0, wall.len, -2.5, 5.5, -0.3, 0.35)
        wall.block(m, 'trim', 0, wall.len, EAVE - .7, EAVE + .25, OV - .7, OV)                    # gutter board
        for s in np.arange(2.0, wall.len - 1, 4.15): wall.block(m, 'trim', s - .55, s + .55, EAVE + .25, EAVE + 1.4, OV - .5, OV - .1)      # shell antefixes
        for c in bays(wall)[1]:                                                                    # paired scroll brackets between the bays, a garland across each pair
            for e in (-1, 1): scroll(m, wall, c + e * 2.05, 1.5, 36.6, EAVE - .1, OV - .7)
            wall.block(m, 'trim', c - 1.4, c + 1.4, 43.4, 44.3, 1.6, 3.0)


def main_walls():
    """The four main wall faces between the corner blocks (and either side of the long-side pavilions)."""
    lw, ew = plan.LONG_WALL, plan.END_WALL
    p0, p1 = X0 - plan.PAV_HALF, X0 + plan.PAV_HALF
    return [Wall((plan.CB_U, lw), (p0, lw), (0, -1)), Wall((p1, lw), (L - plan.CB_U, lw), (0, -1)),
            Wall((plan.CB_U, W - lw), (p0, W - lw), (0, 1)), Wall((p1, W - lw), (L - plan.CB_U, W - lw), (0, 1)),
            Wall((ew, plan.CB_W), (ew, W - plan.CB_W), (-1, 0)), Wall((L - ew, plan.CB_W), (L - ew, W - plan.CB_W), (1, 0))]


def bays(wall):
    """Window centres along a main wall, and the bracket and flagpole lines half a bay either side of them."""
    n = max(1, int(round(wall.len / BAY))); pitch = PITCH_LONG if wall.len > 120 else PITCH_END; start = (wall.len - pitch * (n - 1)) / 2
    return [start + k * pitch for k in range(n)], [min(max(start + (k - .5) * pitch, 3.2), wall.len - 3.2) for k in range(n + 1)]


def openings(m):
    for wall in main_walls():
        win, mid = bays(wall)
        for k, sc in enumerate(win):
            ogee_window(m, wall, sc, WIN_SILL, WIN_TOP, WIN_W); quatrefoil(m, wall, sc, QUAT_Y, 5.2)
            if wall.len > 120 and k == len(win) // 2: small_door(m, wall, sc)
        for sc in mid:                                       # flagpoles over the brackets, half way between the windows (U1556, U761, U743)
            p = wall.P(sc, 0, OV - 1.5); y = EAVE + 2.0; hexa(m, 'trim', [(p[0] + a * 1.2, v, p[2] + b * 1.2) for v in (EAVE + .3, 51.4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            vase(m, p[0], 51.4, p[2], 5.8, 1.35); m.cyl('pole', (p[0], 57.2, p[2]), (p[0], 75.2, p[2]), .15, seg=6, cap='pole')


def corner_details(m):
    """Arched gables, big window or door under a tiled hood, bracketed cornice and corner pedestals on the corner blocks."""
    f, mid = plan.CB_FACE, 34.45
    for cu in (0, L):
        for cw in (0, W):
            su = 1 if cu == 0 else -1; sw = 1 if cw == 0 else -1
            U, V = (lambda t: cu + su * t), (lambda t: cw + sw * t)
            wl = Wall((min(U(f), U(plan.CB_U)), V(f)), (max(U(f), U(plan.CB_U)), V(f)), (0, -sw)); we = Wall((U(f), min(V(f), V(plan.CB_W))), (U(f), max(V(f), V(plan.CB_W))), (-su, 0))
            for wall in (wl, we):
                sc = wall.len / 2
                arched_gable(m, wall, sc, 12.0, 50.5, GAB, 0.05)
                for a, b in ((-2.5, sc - 12.3), (sc + 12.3, wall.len + 2.5)):              # the cornice stops at the gable
                    wall.block(m, 'trim', a, b, CBC - 1.6, CBC, 0, 2.5)
                    for s in np.linspace(max(a, 0) + 1.4, min(b, wall.len) - 1.2, 4): scroll(m, wall, s, 1.3, 42.3, CBC - 1.6, 2.2)
            # long face: the big arched window (S6)
            sc = wl.len / 2; fan(m, wl, sc, 24.5, 6.4, 'trim', .08); wl.panel(m, 'trim', [(sc - 6.4, 11.0), (sc + 6.4, 11.0), (sc + 6.4, 24.5), (sc - 6.4, 24.5)], .08)
            fan(m, wl, sc, 24.5, 5.1, 'glass', .15); wl.panel(m, 'glass', [(sc - 5.1, 11.6), (sc + 5.1, 11.6), (sc + 5.1, 24.5), (sc - 5.1, 24.5)], .15)
            for x in (-2.5, 0, 2.5): wl.block(m, 'pole', sc + x - .08, sc + x + .08, 11.6, 29, 0, .25)
            wl.block(m, 'trim', sc - 11.5, sc + 11.5, 10.6, 11.4, 0, 2.8); hood(m, wl, sc, 15.8, 34.0, 8.7, 3.8); wl.block(m, 'trim', sc - 5.5, sc + 5.5, 6.6, 9.4, 0, .35)
            for e in (-1, 1): column(m, wl, sc + e * 9.2, -2.5, 11.4, 33.4)
            for wall, sg_ in ((wl, su), (we, sw)):                                          # the second flagpole of each face, over the pedestal beyond the gable
                s2 = wall.len - 6.5 if sg_ > 0 else 6.5; q2 = wall.P(s2, 0, -4.2); hexa(m, 'trim', [(q2[0] + a * 3.4, y, q2[2] + b * 3.4) for y in (CBC, CB_PAR + .8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                vase(m, q2[0], CB_PAR + .8, q2[2], 7.2, 2.0); m.cyl('pole', (q2[0], CB_PAR + 7, q2[2]), (q2[0], CB_PAR + 24, q2[2]), .15, seg=6, cap='pole')
            door(m, we, we.len / 2, SE_GROUND if cu == 0 else NW_GROUND)
            p = (X(U(f + 5.2)), 0, V(f + 5.2)); q = 4.6                                      # corner pedestal with its flagpole
            hexa(m, 'trim', [(p[0] + a * q, y, p[2] + b * q) for y in (CBC, CB_PAR + .8) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            vase(m, p[0], CB_PAR + .8, p[2], 7.2, 2.4); m.cyl('pole', (p[0], CB_PAR + 7, p[2]), (p[0], CB_PAR + 24, p[2]), .15, seg=6, cap='pole')


def cupola(m, cu, cw):
    """Open cupola on a pavilion pier: a panelled block, four round arches under hood mouldings, a small dome and an obelisk (U761, JW130, S6)."""
    h = 8.9; box_ = lambda q, a, b, mat: prism_uw(m, mat, [(cu - q, cw - q), (cu + q, cw - q), (cu + q, cw + q), (cu - q, cw + q)], a, b)      # noqa: E731
    box_(10.0, PCOR - .1, 68.2, 'stucco'); box_(10.5, 68.2, 69.1, 'trim')
    for a, b, n in (((-h, -h), (h, -h), (0, -1)), ((-h, h), (h, h), (0, 1)), ((-h, -h), (-h, h), (-1, 0)), ((h, -h), (h, h), (1, 0))):
        f = Wall((cu + a[0], cw + a[1]), (cu + b[0], cw + b[1]), n); arch_slab(m, 'stucco', f, 0, 2 * h, 69.1, 81.6, h, 3.3, 78.2, -1.8, 0); f.block(m, 'trim', 1.6, 5.2, 77.4, 78.2, 0, .5); f.block(m, 'trim', 2 * h - 5.2, 2 * h - 1.6, 77.4, 78.2, 0, .5)
        for s0, s1 in ((-.8, h - 4.4), (h + 4.4, 2 * h + .8)): f.block(m, 'trim', s0, s1, 81.2, 82.4, -2.2, .8)
        fan(m, f, h, 81.6, 4.6, 'stucco', -.4); arc_ring(m, 'trim', f, h, 81.6, 3.5, 5.2, -4.5, .8, 10); p = f.P(h, 0, -.8); ball(m, p[0], 86.6, p[2], .9)
        for s in (2.4, 2 * h - 2.4): f.block(m, 'trim', s - .9, s + .9, 69.1, 77.4, 0, .5)
    prism_uw(m, 'stucco', [(cu + a * (h - 1), cw + b * (h - 1)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 81.7, CUP_BASE)
    dome_cap(m, (X(cu), CUP_BASE, cw), 7.7, 8.3, 'roof', 16, 6); obelisk(m, X(cu), 90.3, cw, CUP_TOP - 90.3, 1.1); m.cyl('trim', (X(cu), 90.0, cw), (X(cu), 90.9, cw), 1.5, seg=8, cap='trim')
    for a in (-1, 1):
        for b in (-1, 1): vase(m, X(cu + a * 8.2), CUP_BASE, cw + b * 8.2, 2.6, .8)


def pavilions(m):
    """Centre pavilions on both long sides (U761, S6, JW130: the garden side; U743: the north-east one, the same): two piers with cupolas, and between them
    the entrance wall, set back, rising in a scrolled gable to a small temple."""
    hw = plan.PAV_HALF
    for side in (0, 1):
        g = 1 if side == 0 else -1; wf = plan.PAV_OUT if side == 0 else W - plan.PAV_OUT; wr = wf + g * RECESS
        for sx in (-1, 1):
            cu = X0 + sx * (hw - PIER / 2); prism_uw(m, 'trim', [(cu - 15.2, wf - 4.4 * g), (cu + 15.2, wf - 4.4 * g), (cu + 15.2, wf + 24 * g), (cu - 15.2, wf + 24 * g)], PCOR - 1.5, PCOR)
            fw = Wall((cu - PIER / 2, wf), (cu + PIER / 2, wf), (0, -g))
            for s in (4.4, PIER - 4.4): scroll(m, fw, s, 1.7, 53.4, PCOR - 1.5, 3.8)
            for ue, n in ((cu - PIER / 2, -1), (cu + PIER / 2, 1)):
                sw = Wall((ue, min(wf, wf + 20 * g)), (ue, max(wf, wf + 20 * g)), (n, 0))
                for d in (3.2, 9.0) if n * sx > 0 else (3.2,): scroll(m, sw, d if g > 0 else 20 - d, 1.7, 53.4, PCOR - 1.5, 3.8)
            ogee_window(m, fw, PIER / 2, 36.3, 42.6, 3.4); fw.block(m, 'plinth', 0, PIER, -2.5, 5.5, 0, .3); cupola(m, cu, wf + g * PIER / 2)
        wall = Wall((X0 - hw + PIER, wr), (X0 + hw - PIER, wr), (0, -g)); mid = wall.len / 2
        half = [(mid, PCOR - 1.5), (mid, 63.2), (23.9, 65.5), (23.6, 67.6), (22.6, 69.4), (20.6, 70.5), (18.4, 71.6), (17.3, 73.7), (16.9, 76.0), (16.4, 78.0)]      # the gable's scrolled edge
        prof = [(mid + a, y) for a, y in half] + [(mid - a, y) for a, y in half[::-1]]
        for dd in (0., -2.): face(m, 'stucco', [wall.P(s, y, dd) for s, y in prof], wall.out3() * (1 if dd == 0 else -1))
        for (a, y), (b, v) in zip(half[1:], half[2:]):      # its thickness, with a moulding along it
            for e in (-1, 1): face(m, 'trim', [wall.P(mid + e * a, y, .5), wall.P(mid + e * b, v, .5), wall.P(mid + e * b, v, -2), wall.P(mid + e * a, y, -2)], np.array([e * wall.t[0], .5, e * wall.t[1]])); face(m, 'trim', [wall.P(mid + e * a, y, .5), wall.P(mid + e * b, v, .5), wall.P(mid + e * (b - 1.1), v - .4, .5), wall.P(mid + e * (a - 1.1), y - .4, .5)], wall.out3())
        wall.block(m, 'trim', mid - 16.6, mid + 16.6, 77.6, 78.6, -4.8, .9); star(m, wall, mid, 61.5, 7.8)
        far = plan.LONG_WALL - OV + (70. - EAVE) / math.tan(math.radians(PITCH)) + 2; far = far if side == 0 else W - far; e_ = wall.out3()      # the cross roof behind the gable, running into the main roof
        for e in (-1, 1): face(m, 'roof', [(X(X0), 74., wr + g * 2), (X(X0), 74., far + g * 10), (X(X0) + e * (hw - PIER), 60.1, far - g * 20), (X(X0) + e * (hw - PIER), 60.1, wr + g * 2)], (e * .4, 1, 0), two=True)
        # the entrance: a niche with three tall doors under a half dome, columns and a hood from pier to pier
        aw = 10.9; ay = 41.8 - aw
        fan(m, wall, mid, ay, aw + 1.4, 'trim', .08); wall.panel(m, 'trim', [(mid - aw - 1.4, SILL), (mid + aw + 1.4, SILL), (mid + aw + 1.4, ay), (mid - aw - 1.4, ay)], .08)
        fan(m, wall, mid, ay, aw, 'plinth', .16); wall.panel(m, 'glass', [(mid - aw, SILL), (mid + aw, SILL), (mid + aw, 27.5), (mid - aw, 27.5)], .16); wall.panel(m, 'plinth', [(mid - aw, 27.5), (mid + aw, 27.5), (mid + aw, ay), (mid - aw, ay)], .16)
        arc_ring(m, 'trim', wall, mid, ay, aw, aw + 1.4, 0, .9, 16)
        for a, b in ((-aw + .3, -5.4), (-4.4, 4.4), (5.4, aw - .3)): wall.panel(m, 'door', [(mid + a, SILL), (mid + b, SILL), (mid + b, 27.0), (mid + a, 27.0)], .22)
        wall.block(m, 'trim', mid - aw, mid + aw, 18.6, 19.2, 0, .4); wall.block(m, 'trim', mid - aw, mid + aw, 27.0, 28.0, 0, .5)
        for e in (-1, 1): wall.block(m, 'trim', mid + e * 4.9 - .5, mid + e * 4.9 + .5, SILL, 27.0, 0, .6); column(m, wall, mid + e * 15.8, -2.5, 11.6, 42.8); scroll(m, wall, mid + e * 15.8, 2.2, 37.5, 43.0, 6.5)
        hood(m, wall, mid, mid - .1, 43.3, 8.0, 5.4)
        for i in range(5): wall.block(m, 'step', .1, wall.len - .1, -2.5, SILL * (5 - i) / 5, 0, RECESS + 1.0 + 1.25 * i)      # from pier to pier, out past their fronts (U743, U761)
        # the small temple on the gable
        arch = Wall((X0 - 12.3, wr), (X0 + 12.3, wr), (0, -g)); c = 12.3; D = -4.2; arch.block(m, 'stucco', 0, 24.6, 78.6, 93.6, D, -.3); arch.block(m, 'stucco', c - 4.6, c + 4.6, 78.6, 95.0, D, .3); fan(m, arch, c, 95.0, 4.6, 'stucco', .3)
        arc_ring(m, 'trim', arch, c, 95.0, 3.3, 5.0, D, 1.4, 12); fan(m, arch, c, 95.0, 2.9, 'plinth', .4); arch.panel(m, 'plinth', [(c - 2.9, 85.6), (c + 2.9, 85.6), (c + 2.9, 95.0), (c - 2.9, 95.0)], .4); arch.block(m, 'trim', c - 3.5, c + 3.5, 84.6, 85.6, 0, 1.0)
        for e in (-1, 1):
            arch.block(m, 'trim', *sorted((c + e * 4.6, c + e * 14.2)), 93.6, 94.9, D - 1.2, 1.3); arch.panel(m, 'plinth', [(c + e * 7.6 - 1.5, 82), (c + e * 7.6 + 1.5, 82), (c + e * 7.6 + 1.5, 91), (c + e * 7.6 - 1.5, 91)], -.2)
            for a in (5.3, 11.4): arch.block(m, 'trim', c + e * a - .75, c + e * a + .75, 78.6, 93.6, -.3, .6); scroll(m, arch, c + e * a, 1.7, 73.8, 77.6, 1.7)
            arch.block(m, 'trim', *sorted((c + e * 12.3, c + e * 14.6)), 78.6, 83.2, D + .8, -.6); p = arch.P(c + e * 11.4, 0, D / 2); vase(m, p[0], 94.9, p[2], 3.4, .9)
        p = arch.P(c, 0, D / 2 + .4); arch.block(m, 'trim', c - 3., c + 3., 99.4, 101.4, D + .6, -.2); arch.block(m, 'trim', c - 2., c + 2., 101.4, 103., D + 1, -.6); obelisk(m, p[0], 103., p[2], TEMP_TOP - 103., 1.5)


def dome_cap(m, c, r, rise, mat, seg=24, rings=8, two=False):
    """Ellipsoidal cap: radius r at c (y = c[1]), crown rise above."""
    cx, cy, cz = c
    pts = []
    for i in range(rings + 1):
        phi = math.pi / 2 * i / rings
        rr, yy = r * math.cos(phi), cy + rise * math.sin(phi)
        pts.append([(cx + rr * math.cos(t), yy, cz + rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)])
    for i in range(rings):
        for j in range(seg):
            k = (j + 1) % seg
            q = [pts[i][j], pts[i][k], pts[i + 1][k], pts[i + 1][j]]
            if i == rings - 1:
                q = [pts[i][j], pts[i][k], pts[i + 1][j]]
            mid = np.mean(np.array(q), 0) - np.array([cx, cy, cz])
            face(m, mat, q, mid, two=two)


def roof(m):
    """Red hipped roof from the eaves up to a flat deck at 84 ft, round the main block (corner blocks stand clear)."""
    lw, ew = plan.LONG_WALL, plan.END_WALL
    e = [(X(ew) - OV, lw - OV), (X(L - ew) + OV, lw - OV), (X(L - ew) + OV, W - lw + OV), (X(ew) - OV, W - lw + OV)]
    run = (DECK - EAVE) / math.tan(math.radians(PITCH))
    d = [(e[0][0] + run, e[0][1] + run), (e[1][0] - run, e[1][1] + run), (e[2][0] - run, e[2][1] - run), (e[3][0] + run, e[3][1] - run)]
    for i in range(4):
        j = (i + 1) % 4
        ei, ej, di, dj = (np.array(v, float) for v in (e[i], e[j], d[i], d[j])); k = 5.0 / run; hi, hj = ei + (di - ei) * k, ej + (dj - ej) * k; t = (ej - ei) / np.linalg.norm(ej - ei)
        cut = (plan.CB_U - ew + OV) if i % 2 == 0 else (plan.CB_W - lw + OV); a, b = ei + t * cut, ej - t * cut; yk = EAVE + (DECK - EAVE) * k      # the eaves stop at the corner blocks
        notch = []
        if i % 2 == 0:                                      # and leave the set-back entrance wall free
            m_, s_, u_ = (ei + ej) / 2, plan.PAV_HALF - PIER + .5, 3.0 / run; up_ = np.array([0, 1 if i == 0 else -1]) * 3.0; yn = EAVE + (DECK - EAVE) * u_
            notch = [(*(m_ - t * s_), EAVE), (*(m_ - t * s_ + up_), yn), (*(m_ + t * s_ + up_), yn), (*(m_ + t * s_), EAVE)]
        q = [(a[0], EAVE, a[1])] + [(x, y, z) for x, z, y in notch] + [(b[0], EAVE, b[1]), (hj[0], yk, hj[1]), (dj[0], DECK, dj[1]), (di[0], DECK, di[1]), (hi[0], yk, hi[1])]
        mid = np.mean(np.array(q), 0)
        face(m, 'roof', q, np.array([mid[0], 0, mid[2] - W / 2]) / 50 + np.array([0, 1, 0]), two=True)
    face(m, 'roof', [(x, DECK, z) for x, z in d], (0, 1, 0))   # red like the slopes (author)
    for i in range(4):                                     # railing round the deck
        j = (i + 1) % 4
        a, b = np.array(d[i]), np.array(d[j])
        nseg = int(np.linalg.norm(b - a) / 24) + 1; u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]); H = lambda p, q, w, y0, y1, mat: hexa(m, mat, [(c[0] + v[0] * f, y, c[1] + v[1] * f) for y in (y0, y1) for c, f in ((p, -w), (q, -w), (q, w), (p, w))])      # noqa: E731,B023
        H(a, b, .35, DECK - .6, DECK + .9, 'trim'); H(a, b, .15, DECK + .9, DECK + 2.6, 'glass'); H(a, b, .5, DECK + 2.6, DECK + 3.3, 'trim')      # a low slatted parapet (U761, U743)
        for k in range(nseg + 1): p = a + (b - a) * k / nseg; H(p - u * .7, p + u * .7, .7, DECK - .6, DECK + 3.9, 'trim')
    # hip ridges in white trim
    for i in range(4):
        m.cyl('trim', (e[i][0], EAVE, e[i][1]), (d[i][0], DECK, d[i][1]), 0.5, seg=6, cap=None)


def dome(m):
    """The ribbed gold dome on its drum, with a lantern (JW130, U761; colours from the coloured view)."""
    c = (0.0, 0.0, W / 2)
    m.cyl('stucco', (0, DECK - 1, W / 2), (0, DOME_BASE - 3.0, W / 2), DOME_R + 1.0, seg=40, cap=None)
    for k in range(16):                                    # drum windows
        t = 2 * math.pi * (k + 0.5) / 16; r = DOME_R + 1.06
        p = lambda a, y: (r * math.cos(t + a), y, W / 2 + r * math.sin(t + a))
        face(m, 'glass', [p(-0.07, DECK + 2.5), p(0.07, DECK + 2.5), p(0.07, DOME_BASE - 5.0), p(-0.07, DOME_BASE - 5.0)], (math.cos(t), 0, math.sin(t)))
    m.cyl('trim', (0, DOME_BASE - 3.0, W / 2), (0, DOME_BASE, W / 2), DOME_R + 2.0, seg=40, cap='trim')
    dome_cap(m, (0, DOME_BASE, W / 2), DOME_R, DC - DOME_BASE, 'gold', seg=48, rings=12)
    for k in range(RIB_N):                                 # white ribs
        t = 2 * math.pi * (k + RIB_PH) / RIB_N
        prev = None
        for i in range(13):
            phi = math.pi / 2 * i / 12
            rr, yy = (DOME_R + 0.3) * math.cos(phi), DOME_BASE + (DC - DOME_BASE + 0.3) * math.sin(phi)
            p = (rr * math.cos(t), yy, W / 2 + rr * math.sin(t))
            if prev is not None:
                m.cyl('trim', prev, p, 0.45, seg=5, cap=None)
            prev = p
    # lantern
    y0 = DC - 1.0
    for (r0, a0), (r1, a1) in zip(LANT, LANT[1:]): cone(m, 'trim', (0, y0 + a0, W / 2), (0, y0 + a1, W / 2), r0, r1, 16)
    for r, v in ((2.0, 0),): dome_cap(m, (0, LT - 2.0, W / 2), r, 2.0, 'trim', seg=12, rings=4); cone(m, 'trim', (0, y0 + LANT[-1][1], W / 2), (0, LT - 2.0, W / 2), LANT[-1][0], r, 12)


def seen_vines(m):
    """Climbers on the south-east end wall (U1556, late in the fair)."""
    g = np.random.default_rng(95); f = plan.CB_FACE; end = main_walls()[4]; blk = Wall((f, f), (f, plan.CB_W), (-1, 0))
    for wall, sc, w, h in [(end, s, 6.8, t) for s, t in zip(bays(end)[0], (11.2, 11.2, 10.5, 9.0))] + [(blk, 3.2, 4.2, 9.5), (blk, 14.0, 3.4, 8.0)]:
        for _ in range(int(w * h * 1.9)):
            y = SE_GROUND + h * g.random() ** .8; x = sc + (g.random() - .5) * w * (1 - .25 * abs(2 * (y - SE_GROUND) / h - 1)); r = g.uniform(.35, .75); d = g.uniform(.45, .9); a = g.uniform(0, 1.6)
            face(m, 'vine', [wall.P(x + r * math.cos(a + k * math.pi / 2), y + r * math.sin(a + k * math.pi / 2), d + .25 * (k % 2)) for k in range(4)], wall.out3() + np.array([0, .4, 0]))


def lawn_furniture(m):
    """Burpee's chained lawn off the south-east end: bollards, chain and the big mask urn (U1556; agri_ground.LAWN)."""
    import agri_ground as A
    from lawns import chained_posts, mask_urn
    chained_posts(m, [(X(u), A.LAWN_Y, w) for u, w in A.POSTS]); mask_urn(m, X(A.URN[0]), A.LAWN_Y, A.URN[1])


def interior(m):
    lw, ew = plan.LONG_WALL, plan.END_WALL
    face(m, 'floor', [(X(ew) + 1, SILL - 0.4, lw + 1), (X(L - ew) - 1, SILL - 0.4, lw + 1), (X(L - ew) - 1, SILL - 0.4, W - lw - 1), (X(ew) + 1, SILL - 0.4, W - lw - 1)], (0, 1, 0))


def build():
    m = Mesh(MATS)
    for fn in (shell, openings, corner_details, pavilions, roof, dome, interior, seen_vines, lawn_furniture):
        fn(m)
    return m


if __name__ == '__main__':
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'agricultural.glb', W / 2, 'AgriculturalBuilding1905', 'agricultural-model/build_agricultural.py')
    print(f'agricultural.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    pl, poly, san = place.fit(plan.outline_xz(), W / 2, 95, 'W')
    pl['grade_ft'] = GRADE
    pl['grade_note'] = 'Y = 0 is the ground at the long walls, level with the Grand Court there (86.9); floor 3 ft up (scripts/match_bases.py); Sanborn 88 at the east corner, 87 at both north-west corners'
    import agri_ground; pl.update(agri_ground.placement(pl))
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'name': 'Agricultural Building (model ground outline)'},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in poly.exterior.coords]]}}]},
              open(out / 'agricultural_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'], pl['rotation_ccw_deg'])
    if '--fast' not in sys.argv:                          # the review page's file: the building on the graded ground
        from types import SimpleNamespace
        from detail import review_ground
        sys.path.insert(0, str(ROOT.parent / 'scripts'))
        t = math.radians(pl['rotation_ccw_deg'])
        frame = SimpleNamespace(O=(pl['origin_e'], pl['origin_n']), to_world=lambda x, w: (pl['origin_e'] + math.cos(t) * x + math.sin(t) * (w - W / 2),
                                                                                          pl['origin_n'] + math.sin(t) * x - math.cos(t) * (w - W / 2)))
        review_ground(mesh, frame, GRADE, out / 'placement.json', (-420, 380), (-240, 340), step=4, reach=640)
        print('review', write_glb(mesh, out / 'agricultural_review.glb', W / 2, 'AgriculturalBuilding1905', 'agricultural-model/build_agricultural.py'))

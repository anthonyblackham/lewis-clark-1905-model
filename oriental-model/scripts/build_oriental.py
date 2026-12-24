"""Parametric model of the 1905 Oriental Building (the Sanborn's "Oriental Palace", ground plan no. 2), fair-time
state: the two-storey staff hall with pilasters, two rows of eared windows, a full cornice and a balustraded parapet
with urns; the ribbed barrel vault over the hall, ending in a glazed lattice lunette over the entrance and in a
ribbed half-dome over the apse, with a glazed ridge skylight (monitor) along its crest; the round-arched entrance
frontispiece; corner pavilions and transept, each with a pair of small towers (arcaded belvederes under ribbed
domes and flagpoles); the doors and their steps.

Plan: scripts/plan.py (the June 1905 Sanborn, feature 128, with the Official Catalogue main floor plan n128).
Heights: the Sanborn (40 ft to the eaves, 68 to the top of the roof and small towers) and a joint camera match of
two fair-time photos of the long side (OHS bb000411, MCL JWpic-000127: scripts/camera_match.py); see README.md.
Writes ../out/oriental.glb, ../out/placement.json and ../out/oriental_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the building toward the apse, Z toward the plan's bottom side (north-east, the
side the photos look at), Y up from grade. GLB in metres, centred on model (0, 0) at grade, -Z = plan top.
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

FL = 3.0             # top of the base wall (its moulding; photos 2.8)
SILL = -1.0          # door sills, one floor with the entrance's landing (LoC stereograph 2022653983, 2026-12-21)
GL = -3.0            # the ground at the walls: the building stands ~6 ft of base wall above it (same photo)
BASE = -6.5          # the walls run on below the ground
CB = 34.5            # bottom of the main cornice
EAVE = 38.5          # top of the main cornice (photos 38.2-39.6; the Sanborn's 40 ft to the eaves)
BT = 45.0            # top of the parapet balustrade (photos 44-46.5)
VS, VC, VW = 44.0, 70.0, 38.0   # vault: springing, crown, half-width; the half-dome over the apse the same radius.
                                # The galleries' column lines (catalogue plan n128): 25.5 ft in from the long walls,
                                # 11.6 in from the apse wall, so a roof walkway half as wide runs round the apse (author)
VE = -136.0          # the vault's end at the entrance (its lunette), behind the frontispiece
MW, MS, MT = 11.0, 74.0, 78.0   # ridge skylight: half-width, eaves, ridge (photos: ridge 78)
MX = 121.0           # the skylight's apse end (photos 123), over the half-dome
TS = 7.0             # tower half-width
TD = 69.0            # tower dome crown (photos 69, Sanborn 68)
GRADE = 113.0        # raised 3 ft (author, 2026-12-21): the stereograph and OHS bb000409 both show the ground ~3 ft
                     # below this model's y 0; the ground itself stays at 110

MATS = {
    'stucco':  ([0.92, 0.88, 0.76, 1], 0.9),     # staff: warm ivory (Reid colour panorama)
    'plinth':  ([0.78, 0.76, 0.71, 1], 0.9),
    'staff':   ([0.95, 0.94, 0.91, 1], 0.9),     # the court stair, its walls, pedestals and urns (white staff)
    'lamp':    ([0.86, 0.86, 0.83, 1], 0.5),
    'globe':   ([0.98, 0.98, 0.96, 1], 0.35),
    'trim':    ([0.96, 0.95, 0.91, 1], 0.8),
    'shade':   ([0.62, 0.61, 0.58, 1], 0.9),     # the balusters' shadowed screen
    'leads':   ([0.55, 0.55, 0.53, 1], 0.9),     # flat roofs behind the parapet
    'vault':   ([0.27, 0.38, 0.27, 1], 0.6),     # ribbed vault and half-dome: dark green (Reid colour panorama)
    'rib':     ([0.19, 0.27, 0.19, 1], 0.6),
    'tdome':   ([0.58, 0.27, 0.18, 1], 0.6),     # the small towers' domes: red-brown (Reid colour panorama)
    'tdrib':   ([0.44, 0.19, 0.12, 1], 0.6),
    'shingle': ([0.62, 0.60, 0.56, 1], 0.9),     # the log gazebo's shingles: pale in JWpic-000127, weathered in 00909
    'log':     ([0.47, 0.39, 0.30, 1], 0.95),    # its bark-on logs (UO PH037 b225 00909)
    'logend':  ([0.62, 0.52, 0.40, 1], 0.95),
    'vine':    ([0.24, 0.30, 0.18, 1], 0.95),    # the vines grown over its posts
    'mroof':   ([0.47, 0.40, 0.45, 1], 0.7),     # the ridge skylight's roof: slate mauve-grey (Reid colour panorama)
    'sky':     ([0.46, 0.55, 0.62, 1], 0.3),     # the skylight's glazed sides and the lunette: blue-grey
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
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


def window(m, wall, s, y0, y1, w=4.4):
    """An eared sash window: a trim surround with ears at the head, a sill, and a cap over it."""
    rect(m, wall, s, y0 - 0.8, y1 + 0.8, w + 1.6, 'trim', 0.08)
    rect(m, wall, s, y1 + 0.1, y1 + 1.6, w + 2.6, 'trim', 0.1)             # ears
    wall.block(m, 'trim', s - w / 2 - 1.2, s + w / 2 + 1.2, y1 + 2.0, y1 + 2.8, 0, 0.7)   # cap
    wall.block(m, 'trim', s - w / 2 - 0.9, s + w / 2 + 0.9, y0 - 1.3, y0 - 0.7, 0, 0.5)   # sill
    rect(m, wall, s, y0, y1, w, 'glass', 0.12)
    rect(m, wall, s, (y0 + y1) / 2 - 0.15, (y0 + y1) / 2 + 0.15, w, 'trim', 0.16)


def door(m, wall, s, w=8.0, steps=4):
    """A double door with a lattice transom, its surround and a flight of steps down to the ground. Heights off LoC
    stereograph 2022653983 (camera fitted to the building): sill -1, leaves to 7.8, transom 8.3-13, cap 14.3-15.6."""
    rect(m, wall, s, SILL - 0.1, 13.8, w + 2.4, 'trim', 0.95)
    rect(m, wall, s, SILL, 7.8, w, 'door', 1.0)
    rect(m, wall, s, 8.3, 13.0, w, 'glass', 1.0)
    for k in (-1, 0, 1):
        rect(m, wall, s + k * w / 4, 8.3, 13.0, 0.3, 'trim', 1.05)
    wall.block(m, 'trim', s - w / 2 - 2.0, s + w / 2 + 2.0, 14.3, 15.6, 0, 1.4)
    for i in range(steps):                                     # a landing, then steps down on three sides
        hw = w / 2 + 3.5 + i * 1.4
        wall.block(m, 'plinth', s - hw, s + hw, BASE, SILL - i * 0.4, 0, 3.4 + i * 1.4)


def walls(m):
    """Walls round the outline, a plinth, pilasters, two rows of windows, the doors, the cornice and the balustrade."""
    o = plan.outline()
    sgn = 1 if signed_area(o) > 0 else -1
    doors = [(x, z) for x in plan.SIDE_DOORS for z in (plan.HW, -plan.HW)] + \
            [(sum(plan.TRB) / 2, z) for z in (plan.BW, -plan.BW)] + [plan.APSE_DOOR]
    for i in range(len(o)):
        a, b = np.array(o[i]), np.array(o[(i + 1) % len(o)])
        d = b - a
        w = Wall(a, b, (sgn * d[1], -sgn * d[0]))
        face(m, 'stucco', [w.P(0, BASE), w.P(w.len, BASE), w.P(w.len, CB), w.P(0, CB)], w.out3())
        w.block(m, 'plinth', 0, w.len, BASE, FL, 0, 0.5)
        w.block(m, 'trim', -0.3, w.len + 0.3, FL, FL + 1.0, 0, 0.9)           # the base's moulding
        w.block(m, 'trim', -0.3, w.len + 0.3, CB, CB + 1.4, 0, 0.8)           # architrave and frieze
        w.block(m, 'trim', -1.2, w.len + 1.2, CB + 1.4, EAVE, 0.3, 2.2)       # cornice
        w.block(m, 'trim', -0.4, w.len + 0.4, EAVE, EAVE + 1.0, -0.6, 0.6)    # balustrade: sole
        w.block(m, 'shade', 0, w.len, EAVE + 1.0, BT - 1.0, -0.25, 0.25)      #   balusters (a shadowed screen)
        w.block(m, 'trim', -0.4, w.len + 0.4, BT - 1.0, BT, -0.7, 0.7)       #   rail
        if w.len < 5:
            continue
        w.block(m, 'trim', -1.5, 1.5, EAVE, BT + 1.0, -1.0, 1.0)              # pedestal at the corner
        m.cyl('trim', w.P(0, BT + 1.0), w.P(0, BT + 4.2), 1.0, seg=8, cap='pole')   # urn
        # bays: pilasters between, windows in two rows, a door where the plan puts one
        n = max(1, round(w.len / 14.0))
        bay = w.len / n
        for k in range(n + 1):
            s = k * bay
            if 0 < k < n:
                w.block(m, 'trim', s - 1.3, s + 1.3, FL + 1.0, CB, 0, 0.7)
                w.block(m, 'trim', s - 1.6, s + 1.6, CB - 2.0, CB, 0, 1.0)   # capital
                if n >= 4 and k % 2 == 0:
                    w.block(m, 'trim', s - 1.4, s + 1.4, EAVE, BT + 1.0, -1.0, 1.0)
                    m.cyl('trim', w.P(s, BT + 1.0), w.P(s, BT + 4.2), 1.0, seg=8, cap='pole')
        for k in range(n):
            s = (k + 0.5) * bay
            p = w.a + w.t * s
            if any(abs(p[0] - dx) < bay / 2 and abs(p[1] - dz) < 1.0 for dx, dz in doors):
                door(m, w, s)
                window(m, w, s, 21.6, 27.8)
                continue
            if bay < 7.5 or (abs(p[0] - plan.EA) < 0.1 and abs(p[1]) < plan.PV[0]):     # the entrance recess has its own openings
                continue
            window(m, w, s, 5.8, 14.2)
            window(m, w, s, 21.6, 27.8)
    face(m, 'leads', [(x, EAVE - 0.4, z) for x, z in o], (0, 1, 0))


def vault(m):
    """The ribbed barrel vault from the entrance lunette to the apse, the half-dome over the apse, the curb they
    spring from, the lunette, and the glazed ridge skylight."""
    n = 16
    th = np.linspace(0, math.pi, n + 1)
    prof = [(VW * math.cos(t), VS + (VC - VS) * math.sin(t)) for t in th]       # (z, y), z from +VW to -VW
    x0, x1 = VE, plan.AC
    for (za, ya), (zb, yb) in zip(prof[:-1], prof[1:]):
        face(m, 'vault', [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)], (0, (ya + yb) / 2 - VS, (za + zb) / 2))
    for x in np.arange(x0 + 6.0, x1 - 1.0, 7.5):                                 # ribs
        for (za, ya), (zb, yb) in zip(prof[:-1], prof[1:]):
            m.cyl('rib', (x, ya + 0.25, za * 1.005), (x, yb + 0.25, zb * 1.005), 0.35, seg=4, cap=None)
    dome(m, 'vault', plan.AC, 0, VW, VS, VC, -math.pi / 2, math.pi / 2, n=16, rings=8, rib_mat='rib', ribs=16)
    for zc in (VW, -VW):                                                         # curb
        m.box('stucco', x0, x1, EAVE - 0.4, VS, zc - 0.6 if zc > 0 else zc - 0.6, zc + 0.6)
    # the drum under the half-dome, from the roof deck up to its springing, and the wall under the lunette
    az = np.linspace(-math.pi / 2, math.pi / 2, 17)
    for a0, a1 in zip(az[:-1], az[1:]):
        p0 = (plan.AC + VW * math.cos(a0), VW * math.sin(a0)); p1 = (plan.AC + VW * math.cos(a1), VW * math.sin(a1))
        am = (a0 + a1) / 2
        face(m, 'stucco', [(p0[0], EAVE - 0.4, p0[1]), (p1[0], EAVE - 0.4, p1[1]), (p1[0], VS + 0.1, p1[1]), (p0[0], VS + 0.1, p0[1])],
             (math.cos(am), 0, math.sin(am)))
        r0, r1 = VW - 0.2, VW + 0.6                                              # a smooth trim band
        q = lambda r, a: (plan.AC + r * math.cos(a), r * math.sin(a))
        (ax0, az0), (ax1, az1) = q(r1, a0), q(r1, a1)
        face(m, 'trim', [(ax0, VS - 0.6, az0), (ax1, VS - 0.6, az1), (ax1, VS + 0.2, az1), (ax0, VS + 0.2, az0)],
             (math.cos(am), 0, math.sin(am)))
        (bx0, bz0), (bx1, bz1) = q(r0, a0), q(r0, a1)
        face(m, 'trim', [(bx0, VS + 0.2, bz0), (bx1, VS + 0.2, bz1), (ax1, VS + 0.2, az1), (ax0, VS + 0.2, az0)], (0, 1, 0))
        face(m, 'trim', [(bx0, VS - 0.6, bz0), (bx1, VS - 0.6, bz1), (ax1, VS - 0.6, az1), (ax0, VS - 0.6, az0)], (0, -1, 0))
    face(m, 'stucco', [(x0, EAVE - 0.4, -VW), (x0, EAVE - 0.4, VW), (x0, VS, VW), (x0, VS, -VW)], (-1, 0, 0))
    # the entrance lunette: a glazed lattice half-ellipse under the vault's end, in a trim frame
    lun = [(z, y) for z, y in prof]
    face(m, 'trim', [(x0 - 0.3, y, z * 1.04) for z, y in lun] + [(x0 - 0.3, VS - 1, -VW * 1.04), (x0 - 0.3, VS - 1, VW * 1.04)], (-1, 0, 0))
    face(m, 'sky', [(x0 - 0.6, VS + (y - VS) * 0.94, z * 0.94) for z, y in lun], (-1, 0, 0))
    for z in np.linspace(-VW * 0.8, VW * 0.8, 9):                                # lattice mullions
        top = VS + (VC - VS) * math.sqrt(max(0.0, 1 - (z / (VW * 0.94)) ** 2)) * 0.94
        m.box('trim', x0 - 0.9, x0 - 0.6, VS, top, z - 0.25, z + 0.25)
    for y in (VS + 6, VS + 13, VS + 20):
        hw = VW * 0.94 * math.sqrt(max(0.0, 1 - ((y - VS) / ((VC - VS) * 0.94)) ** 2))
        m.box('trim', x0 - 0.9, x0 - 0.6, y - 0.25, y + 0.25, -hw, hw)
    # the ridge skylight: glazed sides on the vault's crown, a low glazed gable roof
    a, b = VE, MX
    yb = VC - 1.5
    for s in (1, -1):
        face(m, 'sky', [(a, yb, s * MW), (b, yb, s * MW), (b, MS, s * MW), (a, MS, s * MW)], (0, 0, s))
        face(m, 'mroof', [(a, MS, s * MW), (b, MS, s * MW), (b, MT, 0), (a, MT, 0)], (0, 1, s * 0.5))
        m.box('trim', a, b, MS - 0.4, MS + 0.3, s * MW - 0.4, s * MW + 0.4)
    for x, sx in ((a, -1), (b, 1)):
        face(m, 'stucco', [(x, yb, -MW), (x, yb, MW), (x, MS, MW), (x, MT, 0), (x, MS, -MW)], (sx, 0, 0))


def dome(m, mat, cx, cz, r, y0, top, a0, a1, n=16, rings=8, rib_mat=None, ribs=0):
    """Part of a dome of revolution (ellipsoidal to reach top) over the azimuths a0..a1 (radians, x-z plane)."""
    hgt = top - y0
    az = np.linspace(a0, a1, n + 1)
    el = np.linspace(0, math.pi / 2, rings + 1)
    for i in range(n):
        for j in range(rings):
            q = []
            for a, e in ((az[i], el[j]), (az[i + 1], el[j]), (az[i + 1], el[j + 1]), (az[i], el[j + 1])):
                q.append((cx + r * math.cos(e) * math.cos(a), y0 + hgt * math.sin(e), cz + r * math.cos(e) * math.sin(a)))
            if j == rings - 1:
                q = q[:3]
            face(m, mat, q, np.mean(np.array(q), 0) - np.array([cx, y0, cz]))
    if rib_mat and ribs:
        for a in np.linspace(a0, a1, ribs + 1)[1:-1] if a1 - a0 < 2 * math.pi - 1e-6 else np.linspace(a0, a1, ribs, endpoint=False):
            for j in range(rings - 1):
                p = [(cx + (r + 0.15) * math.cos(e) * math.cos(a), y0 + (hgt + 0.15) * math.sin(e),
                      cz + (r + 0.15) * math.cos(e) * math.sin(a)) for e in (el[j], el[j + 1])]
                m.cyl(rib_mat, p[0], p[1], max(0.12, r * 0.03), seg=4, cap=None)


def tower(m, x, z):
    """A small tower: a square shaft out of the parapet, an arcaded belvedere, cornice and balustrade, a drum and a
    ribbed dome with a finial and a flagpole."""
    h = TS
    m.box('stucco', x - h, x + h, EAVE - 0.4, 46.5, z - h, z + h)
    m.box('trim', x - h - 0.6, x + h + 0.6, 46.5, 47.5, z - h - 0.6, z + h + 0.6)
    m.box('stucco', x - h, x + h, 47.5, 56.0, z - h, z + h)
    for n3, (ax, az) in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        w = Wall((x + ax * h - az * h, z + az * h + ax * h), (x + ax * h + az * h, z + az * h - ax * h), (ax, az))
        for k in (-1, 0, 1):
            arched(m, w, w.len / 2 + k * 3.6, 48.5, 53.5, 2.4)
        w.block(m, 'trim', -0.3, w.len + 0.3, 51.0, 51.6, 0, 0.3)
    m.box('trim', x - h - 0.8, x + h + 0.8, 56.0, 57.6, z - h - 0.8, z + h + 0.8)
    for s in np.linspace(-h + 0.6, h - 0.6, 6):                                   # balustrade posts
        for px, pz in ((x + s, z - h + 0.3), (x + s, z + h - 0.3), (x - h + 0.3, z + s), (x + h - 0.3, z + s)):
            m.box('trim', px - 0.35, px + 0.35, 57.6, 60.0, pz - 0.35, pz + 0.35)
    m.box('trim', x - h, x + h, 60.0, 60.5, z - h, z + h)
    m.cyl('stucco', (x, 57.6, z), (x, 63.0, z), 5.0, seg=16, cap='pole')
    m.box('trim', x - 5.6, x + 5.6, 62.6, 63.4, z - 5.6, z + 5.6)
    dome(m, 'tdome', x, z, 5.6, 63.4, TD, 0, 2 * math.pi, n=16, rings=6, rib_mat='tdrib', ribs=16)
    m.cyl('trim', (x, TD - 0.3, z), (x, TD + 2.2, z), 0.6, seg=6, cap='pole')
    m.cyl('pole', (x, TD + 2.2, z), (x, TD + 22.0, z), 0.2, seg=6, cap='pole')


def frontispiece(m):
    """The entrance: two piers and a round arch rising over the parapet, with a cartouche, framing a recess with a
    lunette, an arched window and the doors."""
    xf, xb = plan.EP, plan.E1
    p0, p1 = plan.PV
    spring = 38.0
    for s in (1, -1):
        m.box('stucco', xf, xb, BASE, spring, *sorted((s * p0, s * p1)))
        m.box('plinth', xf - 0.6, xb, BASE, FL + 1.0, *sorted((s * (p0 - 0.6), s * (p1 + 0.6))))
        m.box('trim', xf - 0.8, xb, CB, EAVE, *sorted((s * (p0 - 0.8), s * (p1 + 0.8))))
        for zz in (p0 + 1.6, p1 - 1.6):
            m.box('trim', xf - 0.7, xf, FL + 1.0, CB, s * zz - 1.2, s * zz + 1.2)
    k = 14
    th = np.linspace(0, math.pi, k + 1)
    for ta, tb in zip(th[:-1], th[1:]):                                            # the arch ring
        q = [(p0 * math.cos(ta), spring + p0 * math.sin(ta)), (p1 * math.cos(ta), spring + p1 * math.sin(ta)),
             (p1 * math.cos(tb), spring + p1 * math.sin(tb)), (p0 * math.cos(tb), spring + p0 * math.sin(tb))]
        m.prism('stucco', q, 'x', xf, xb)
        q2 = [(p1 * math.cos(ta), spring + p1 * math.sin(ta)), ((p1 + 1.2) * math.cos(ta), spring + (p1 + 1.2) * math.sin(ta)),
              ((p1 + 1.2) * math.cos(tb), spring + (p1 + 1.2) * math.sin(tb)), (p1 * math.cos(tb), spring + p1 * math.sin(tb))]
        m.prism('trim', q2, 'x', xf - 0.8, xb)
    m.box('trim', xf - 1.2, xf + 2.0, spring + p1 - 1.0, spring + p1 + 6.0, -4.0, 4.0)        # cartouche
    m.box('trim', xf - 0.8, xf + 1.5, spring + p1 + 6.0, spring + p1 + 7.0, -5.0, 5.0)
    # the recess: its back face at EA, a lunette under the arch, an arched window, the doors and steps
    m.box('stucco', plan.EA, xb, BASE, spring + p0, -p0, p0)
    rec = Wall((plan.EA, p0), (plan.EA, -p0), (-1, 0))
    rec.panel(m, 'trim', [(p0 + p0 * math.cos(t), spring + p0 * math.sin(t)) for t in np.linspace(0, math.pi, 13)], 0.05)
    rec.panel(m, 'glass', [(p0 + (p0 - 1.2) * math.cos(t), spring + (p0 - 1.2) * math.sin(t)) for t in np.linspace(0, math.pi, 13)], 0.1)
    for t in np.linspace(0.3, math.pi - 0.3, 5):
        rec.block(m, 'trim', p0 + (p0 - 1.2) * math.cos(t) - 0.2, p0 + (p0 - 1.2) * math.cos(t) + 0.2, spring,
                  spring + (p0 - 1.2) * math.sin(t), 0.1, 0.3)
    arched(m, rec, p0, 20.0, 31.0, 10.0, 'trim', 0.05)
    arched(m, rec, p0, 20.6, 31.0, 8.8, 'glass', 0.1)
    door(m, rec, p0, w=10.0, steps=0)          # its sill is level with the landing


def ground(m):
    face(m, 'ground', [(-200, GL - 0.05, -130), (210, GL - 0.05, -130), (210, GL - 0.05, 130), (-200, GL - 0.05, 130)], (0, 1, 0))


# ---- the court in front (author, 2026-12-19; MCL JWpic-000127, the clearest view, from the Foreign Exhibits Palace):
# the walk between the two lawns (author lawns 13 and 14) is one long straight flight its whole length and width, from
# the cross walk along the beds' Oriental side down to the walk along the Foreign Exhibits Palace, between solid white
# cheek walls with a coping; pedestals with spray lamps at the top, pedestals with urns at the foot. The lawns fall
# beside it, just under the walls' coping. The walk along the Foreign Exhibits Palace is cut to that building's level.
LAWN13 = [(7636458, 689708), (7636583, 689527), (7636640, 689568), (7636517, 689748)]
LAWN14 = [(7636493, 689785), (7636361, 689980), (7636302, 689939), (7636297, 689802), (7636404, 689799), (7636440, 689747)]
GAP = [(7636440, 689747), (7636458, 689708), (7636517, 689748), (7636493, 689785)]   # the walk between them
FALL = (0.837, 0.547)                                 # unit vector down the flight, toward the Foreign Exhibits Palace
TOP = 107.0                                           # the cross walk at the flight's head (the survey 106.3-107)
LIFT = 0.6                                            # the ground cover is drawn this far over the graded ground
FOOT = 96.5                                           # the walk at its foot, toward the Foreign Exhibits Palace (author:
                                                      # the mound stands 8-10 ft above it; terraces-model grades it)
RISERS = 23                                           # JWpic-000127: 22-24 steps
WALL_H, WALL_T = 3.2, 1.0                             # the cheek walls above the step line; their thickness
STAIR_W = 27.0                                        # JWpic-000127 camera rays: 25 ft of step between the walls
RUN = 38.0                                            # the refitted cameras of JWpic-000127 and OSU set049 slide 014:
                                                      # head at z ~150-158, long easy treads (terraces-model README)
HEAD_Z = 196.7 - RUN                                  # its foot on the lawns' foot line, model z
STAIR_X = (plan.TRB[0] + plan.TRB[1]) / 2             # on the axis of the transept door it faces (author)
WALL_TOP = 1.0                                        # the retaining walls' coping above the level beds


def to_model(e, n):
    a = math.radians(plan.ROT)
    de, dn = e - plan.ORIGIN[0], n - plan.ORIGIN[1]
    return (de * math.cos(a) + dn * math.sin(a), de * math.sin(a) - dn * math.cos(a))


def walk_frame():
    """The walk between the beds in model feet: x across it (its two edges), z0 at its Oriental end, its length."""
    (x0, za), (x1, zb) = to_model(*GAP[0]), to_model(*GAP[1])
    (x2, zc), (x3, zd) = to_model(*GAP[3]), to_model(*GAP[2])
    xs = sorted([x0, x1, x2, x3])
    return (xs[0] + xs[1]) / 2, (xs[2] + xs[3]) / 2, (za + zb) / 2, (zc + zd) / 2 - (za + zb) / 2


def sloped(m, mat, x0, x1, za, zb, ya, yb, base, base_b=None):
    """A wall from z za to zb whose top falls from ya to yb (model feet, y above grade), its foot at base (falling to
    base_b at zb when given: a coping)."""
    bb = base if base_b is None else base_b
    q = [(x0, base, za), (x1, base, za), (x1, bb, zb), (x0, bb, zb), (x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)]
    for f in ((0, 3, 7, 4), (1, 2, 6, 5), (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)):
        m.poly(mat, [q[i] for i in f], two_sided=True)


def urn(m, x, y, z):
    m.cyl('staff', (x, y, z), (x, y + 0.6, z), 0.55, seg=12, cap='staff')
    m.cyl('staff', (x, y + 0.6, z), (x, y + 1.9, z), 0.95, seg=12, cap='staff')
    m.cyl('staff', (x, y + 1.9, z), (x, y + 2.3, z), 1.15, seg=12, cap='staff')


KIOSK = (25.0, -12.0)                                  # its centre from the stair head's centre: (+x toward the apse, -z
                                                      # toward the building) - JWpic-000127 overlay, on the upper walk


def kiosk(m, cx, y0, cz):
    """The octagonal kiosk at the stair head (JWpic-000127): a panelled base, eight slender posts under a valance, a
    striped awning on the side toward the stair, a broad flat octagonal eave and a dark eight-sided bell dome with a cap
    and a finial. About 11 ft across the body and 19 ft to the finial's tip."""
    oct_ = lambda r, y: [(cx + r * math.cos(math.pi / 8 + i * math.pi / 4), y, cz + r * math.sin(math.pi / 8 + i * math.pi / 4))
                         for i in range(8)]
    def band(r0, ya, r1, yb, mat):
        A, B = oct_(r0, y0 + ya), oct_(r1, y0 + yb)
        for i in range(8):
            j = (i + 1) % 8
            m.poly(mat, [A[i], A[j], B[j], B[i]], two_sided=True)
    def lid(r, y, mat):
        m.poly(mat, oct_(r, y0 + y), two_sided=True)
    R = 5.6                                               # to the corners
    band(R + 0.3, -1.0, R + 0.3, 0.6, 'plinth'); lid(R + 0.3, 0.6, 'plinth')          # a low step
    band(R, 0.6, R, 3.6, 'staff'); band(R + 0.15, 3.6, R + 0.15, 3.9, 'trim')            # the panelled counter
    for x_, _, z_ in oct_(R - 0.2, 0):                                                   # the posts
        m.cyl('staff', (x_, y0 + 0.6, z_), (x_, y0 + 9.2, z_), 0.22, seg=8, cap='staff')
    band(R, 8.4, R, 9.2, 'trim')                                                         # the valance
    A, B = oct_(R + 0.05, y0 + 8.4), oct_(R + 0.9, y0 + 4.8)                             # the awning, toward the stair
    for i, (i0, i1) in enumerate(((2, 3), (1, 2))):
        for k in range(6):
            t0, t1 = k / 6, (k + 1) / 6
            P = lambda t, Q: tuple(Q[i0][c] + (Q[i1][c] - Q[i0][c]) * t for c in range(3))
            m.poly('tdrib' if k % 2 else 'trim', [P(t0, A), P(t1, A), P(t1, B), P(t0, B)], two_sided=True)
    band(R, 9.2, 8.6, 9.0, 'trim'); band(8.6, 9.0, 8.6, 9.6, 'trim'); lid(R, 9.2, 'staff')   # the broad flat eave
    band(8.6, 9.6, 5.9, 10.0, 'trim')
    prof = [(5.9, 10.0), (6.5, 11.0), (6.6, 12.2), (6.1, 13.6), (5.0, 14.8), (3.4, 15.7), (1.6, 16.2)]   # the bell dome
    for (r0, ya), (r1, yb) in zip(prof, prof[1:]):
        band(r0, ya, r1, yb, 'tdome')
    band(1.6, 16.2, 1.6, 16.7, 'trim'); lid(1.6, 16.7, 'trim')                          # the cap and finial
    m.cyl('tdrib', (cx, y0 + 16.7, cz), (cx, y0 + 18.0, cz), 0.25, seg=8, cap='tdrib')
    m.cyl('tdrib', (cx, y0 + 18.0, cz), (cx, y0 + 19.2, cz), 0.08, seg=6, cap='tdrib')


PAVILION = (-24.0, 146.0)                               # the rustic log gazebo: in lawn 13 in line with the kiosk, its stair
                                                      # running down the hill like the grand stair (author): model (x, z)
TERRACE = 111.0                                       # the entrance end's terrace (UO PH037 AM00139): the building's foot
END_WALK = [[0, 105.3], [125, 105.5], [315, 109.0], [415, 112.0]]   # the main walk past the entrance end, by station
                                                      # from model z = 215 (the plaza's west end, 105.3) toward the Forestry


def pavilion(m, cx, y0, cz):
    """The rustic log gazebo west of the court (JWpic-000127, left edge; UO PH037 b225 00909, a man on its steps): an
    octagon of vine-grown log posts on a deck about 4 ft up, a log rail, a low hipped roof of shingles on log rafters
    about 24 ft across, and a broad log stair of six steps with log handrails, down the slope toward the lawn's foot."""
    def oct_(r, y, rot=math.pi / 8):
        return [(cx + r * math.cos(rot + i * math.pi / 4), y, cz + r * math.sin(rot + i * math.pi / 4)) for i in range(8)]
    R, DECK, POST = 10.0, 4.0, 8.0
    A, B = oct_(R, y0 - 1.5), oct_(R, y0 + DECK)
    for i in range(8):                                                      # the log skirt and the deck
        j = (i + 1) % 8
        m.poly('log', [A[i], A[j], B[j], B[i]], two_sided=True)
    m.poly('logend', B, two_sided=True)
    for i, (x_, _, z_) in enumerate(oct_(R - 0.6, 0)):
        m.cyl('log', (x_, y0 + DECK, z_), (x_, y0 + DECK + POST, z_), 0.4, seg=8, cap='logend')        # the posts
        m.cyl('vine', (x_, y0 + DECK, z_), (x_, y0 + DECK + POST - 0.6, z_), 1.1, seg=8, cap='vine')   # their vines
    P = oct_(R - 0.6, y0 + DECK + 2.8)
    for i in range(8):                                                      # the log rail, open at the stair
        if i != 1:
            m.cyl('log', P[i], P[(i + 1) % 8], 0.25, seg=6, cap='logend')
    E = oct_(R - 0.6, y0 + DECK + POST)
    for i in range(8):                                                      # the plate
        m.cyl('log', E[i], E[(i + 1) % 8], 0.3, seg=6, cap='logend')
    eave = oct_(12.0, y0 + DECK + POST - 0.6); apex = (cx, y0 + DECK + POST + 4.2, cz)
    for i in range(8):                                                      # the roof and its log rafters
        m.poly('shingle', [eave[i], eave[(i + 1) % 8], apex], two_sided=True)
        m.cyl('log', eave[i], apex, 0.22, seg=5, cap=None)
    m.cyl('log', apex, (apex[0], apex[1] + 0.8, apex[2]), 0.35, seg=8, cap='logend')
    a0, a1 = oct_(R, 0)[1], oct_(R, 0)[2]                                   # the stair, off the +z (downhill) face
    mx, mz = (a0[0] + a1[0]) / 2, (a0[2] + a1[2]) / 2
    k_ = math.hypot(mx - cx, mz - cz); ox, oz = (mx - cx) / k_, (mz - cz) / k_
    tx, tz = -oz, ox
    n, T, W = 6, 1.35, 4.2
    for k in range(n):
        h = DECK - (k + 1) * DECK / (n + 1)
        c0, c1 = k * T, (k + 1) * T
        q = [(mx + ox * c + tx * w, mz + oz * c + tz * w) for c, w in ((c0, -W), (c0, W), (c1, W), (c1, -W))]
        top = [(x_, y0 + h, z_) for x_, z_ in q]; bot = [(x_, y0 - 1.0, z_) for x_, z_ in q]
        m.poly('log', top, two_sided=True)
        for i in range(4):                                                  # each step a squared log
            j = (i + 1) % 4
            m.poly('log', [bot[i], bot[j], top[j], top[i]], two_sided=True)
    run = n * T
    for w in (-W - 0.3, W + 0.3):                                           # the handrails on log posts
        foot = (mx + ox * run + tx * w, y0 + 2.6, mz + oz * run + tz * w)
        head = (mx + tx * w, y0 + DECK + 2.8, mz + tz * w)
        m.cyl('log', head, foot, 0.32, seg=7, cap='logend')
        for c in (run - 0.4, run / 2):
            b = (mx + ox * c + tx * w, mz + oz * c + tz * w)
            m.cyl('log', (b[0], y0 - 0.5, b[1]), (b[0], y0 + DECK + 2.8 - (DECK + 0.2) * c / run, b[1]), 0.25, seg=6, cap='logend')


def big_urn(m, x, y, z):
    """The entrance's urns, about 4 ft tall (UO PH037 AM00139)."""
    m.cyl('staff', (x, y, z), (x, y + 0.8, z), 0.9, seg=12, cap='staff')
    m.cyl('staff', (x, y + 0.8, z), (x, y + 1.6, z), 0.55, seg=12, cap='staff')
    m.cyl('staff', (x, y + 1.6, z), (x, y + 3.4, z), 1.3, seg=14, cap='staff')
    m.cyl('staff', (x, y + 3.4, z), (x, y + 4.0, z), 1.75, seg=14, cap='staff')


ENTRY_FOOT = -161.5                                    # the entrance's bottom step, pedestal fronts and the bank's foot, one line


FOOT_Y = 104.6       # the main walk as drawn at the bottom step (it was the old flight's foot too)


def entrance_steps(m):
    """The entrance's flight cut into the bank, ending at the bank's foot so nothing stands out in the main walk (author,
    2026-12-21; OHS bb000409, UW AWC2798: the bottom step, the foot pedestals' fronts and the foot of the turf are in
    one line). Cheek walls step down in front of the frontispiece's piers, a big urn at the head and the foot."""
    n, xh, xp = 16, plan.EP - 0.5, plan.EP - 4.0            # 16 risers (OHS bb000409), up to the raised floor
    head = SILL + 0.05
    drop = head - (FOOT_Y - GRADE)
    rise, tread = drop / n, (xh - ENTRY_FOOT) / n
    hw, base, xf = plan.PV[0], -13.0, ENTRY_FOOT
    low = head - drop
    m.box('plinth', xh, plan.EA + 0.5, base, head, -hw, hw)                                    # the landing, into the recess
    for i in range(n):
        m.box('plinth', xh - (i + 1) * tread, xh, base, head - (i + 1) * rise, -hw, hw)
    for s_ in (-1, 1):
        z0, z1 = sorted((s_ * hw, s_ * (hw + 4.0)))
        zc = (z0 + z1) / 2
        m.box('staff', xp - 1.0, plan.EP - 0.6, base, head + 2.2, z0, z1)                     # head pedestal
        big_urn(m, xp + 1.0, head + 2.2, zc)
        m.box('staff', xf + 3.8, xp - 1.0, base, head - 1.2, z0 + 0.3, z1 - 0.3)               # the wall between
        m.box('staff', xf, xf + 3.8, base, low + 3.3, z0, z1)                                 # foot pedestal
        big_urn(m, xf + 1.9, low + 3.3, zc)


def _ground(e, n):
    """The 1902 survey under a point (the fair DEM), before this model's own grading."""
    sys.path.insert(0, str(ROOT.parent / 'scripts'))
    import build_walks
    if not hasattr(_ground, 'g'):
        _ground.g = build_walks.ground()
    return float(_ground.g(e, n))


def court(m):
    from furniture import spray_lamp
    xa, xb = STAIR_X - STAIR_W / 2, STAIR_X + STAIR_W / 2
    top, foot = TOP - GRADE + LIFT, FOOT - GRADE + LIFT
    kiosk(m, STAIR_X + KIOSK[0], top, HEAD_Z + KIOSK[1])
    pavilion(m, PAVILION[0], top, PAVILION[1])
    entrance_steps(m)
    rise, tread, base = (top - foot) / RISERS, RUN / RISERS, foot - 2.5
    for i in range(RISERS):                               # the flight, cut through the lawns' bank
        m.box('staff', xa + WALL_T, xb - WALL_T, base, top - i * rise, HEAD_Z + i * tread, HEAD_Z + (i + 1) * tread)
    for x, sx in ((xa, 1), (xb, -1)):                     # cheek walls falling with it, a coping; pedestals head and foot
        xi = x + sx * WALL_T
        za, zb = HEAD_Z + 1.5, HEAD_Z + RUN - 1.0
        ya, yb = top - 1.5 / tread * rise + WALL_H, foot + 1.0 / tread * rise + WALL_H
        sloped(m, 'staff', *sorted((x, xi)), za, zb, ya, yb, base)
        sloped(m, 'trim', *sorted((x - sx * 0.2, xi + sx * 0.2)), za, zb, ya + 0.35, yb + 0.35, ya - 0.05, yb - 0.05)
        xc = (x + xi) / 2
        m.box('staff', xc - 1.6, xc + 1.6, base, top + WALL_H + 0.6, HEAD_Z - 1.6, HEAD_Z + 1.6)          # head pedestal
        spray_lamp(m, xc, HEAD_Z, y0=top + WALL_H + 0.6)
        m.box('staff', xc - 1.6, xc + 1.6, base, foot + WALL_H + 0.6, HEAD_Z + RUN - 1.6, HEAD_Z + RUN + 1.6)   # foot
        urn(m, xc, foot + WALL_H + 0.6, HEAD_Z + RUN)


def west_court():
    """The Forestry side, read off LoC stereograph 2022653983 (author, 2026-12-21): camera fitted to the building (~10 px),
    edges projected to the ground at the door steps' foot, where both flights fall on their doors. The walk is paved to each door with a
    grass panel between; the Forestry lawn's edge is a straight line of posts, with a walk leading off to that building.
    East of the transept's door the photo does not reach: that panel mirrors the others."""
    from shapely.geometry import Polygon, box
    A = [(-96, -62), (-96, -78), (-131, -79), (-131, -104.5), (-122, -103), (-111, -100.5), (-97, -95.5), (-87, -90), (-80, -82), (-76, -75), (-74, -70), (-74, -62)]
    B = [(-43, -62), (-43, -72), (-44, -78), (-42, -84), (-38, -92), (-34, -99), (-29, -103), (-16, -103), (-8, -97), (1, -87),
         (5, -79), (6, -70), (6, -62)]
    C = [(30, -62), (30, -87), (33, -97), (38, -101.5), (45, -102), (55, -95), (63, -88), (67, -85), (67, -78), (62, -78), (62, -62)]
    D = [(103, -60), (103, -85), (107, -92), (112, -101), (118.5, -106), (124, -106), (124, -60)]
    edge = -121.0
    near = [(-147, -150), (-147, -127), (-145, -123), (-140, edge), (-47, edge), (-42, -122.5), (-38, -127), (-36, -132), (-34, -138), (-32, -150)]
    far = [(-16, -150), (-18, -132), (-18, -124), (-16, edge), (92, edge), (99, -124), (103, -131), (103, -150)]
    band = box(-131, edge, 118, -62)
    for g in (A, B, C, D):
        band = band.difference(Polygon(g))
    band = band.difference(box(-300, -90, -131, -60))
    link = [(-42, edge), (-18, edge), (-18, -132), (-16, -150), (-11, -192), (-27, -192), (-32, -150), (-34, -138), (-36, -132), (-38, -127)]
    paths = [list(p.exterior.coords)[:-1] for p in getattr(band, 'geoms', [band]) if p.area > 1]
    zone = [(-131, -62), (118, -62), (118, -121), (60, -121), (60, -192), (-80, -192), (-80, -121), (-131, -121)]
    return paths + [link], [A, B, C, near, far], zone


def court_placement():
    """The walks' grades and the turf mounds are terraces-model's; here only what must stay out of the grass."""
    from shapely.geometry import Polygon
    R = lambda pts: [[round(v, 2) for v in plan.to_world(x, z)] for x, z in pts]
    xa, xb, hw = STAIR_X - STAIR_W / 2, STAIR_X + STAIR_W / 2, plan.PV[1] - 6
    foot = HEAD_Z + RUN
    # Edges projected from both photos' refitted cameras (JWpic-000127, OSU set049 slide 014; they agree within ~5 ft):
    # a walk along the building links the side doors; the lawn strip outside it ends in a point short of the transept;
    # the cross walk outside that is ~12 ft wide; the forecourt narrows to the grand stair, the kiosk on the lawn's edge.
    inner = [(-71, 76), (-30, 75.5), (20, 79.5), (46, 84.5), (53, 88), (57, 94)]                 # the strip's house side
    outer = [(55, 101), (48, 104), (25, 105.5), (-20, 105), (-80, 101), (-140, 97.5)]           # and its cross walk side
    left = [(56, 119), (58, 126), (63, 145), (70, HEAD_Z - 1)]                                   # lawn 13 to the stair head
    right = [(xb + 1.5, HEAD_Z - 2), (104, 143), (109, 134.5), (115, 131.8), (124, 131)]        # lawn 14 from it
    walk = [(-71, 69), (56, 69), (60, 79), (104, 79), (107, 90), (113, 99), (122, 104), (124, 112), (57, 112)] + inner[::-1]
    fore = [(xa, HEAD_Z), (xb, HEAD_Z)] + right + [(124, 111), (56, 111)] + left
    stair = [(xa, HEAD_Z - 0.5), (xb, HEAD_Z - 0.5), (xb, foot + 5), (xa, foot + 5)]
    entry = [(ENTRY_FOOT, -hw), (plan.EP, -hw), (plan.EP, hw), (ENTRY_FOOT, hw)]
    apse = [(158, -11), (180, -11), (190, 8), (197, 22), (214, 40), (212, 56), (199, 46), (190, 34), (181, 22), (172, 14), (158, 13)]
    grass = [inner + outer + [(-140, 80)],
             [(-141, 128), (-80, 122.5), (-20, 118), (43, 116.5), (52, 116)] + left + [(xa, HEAD_Z), (xa, 197), (-138, 201)],
             [(xb, 197), (xb, HEAD_Z)] + right + [(126, 196)],
             # the turf bank round the entrance end, down to the main walk (b225 00715, b009 AM00139, b228 00131);
             # its foot in line with the bottom step (OHS bb000409), easing in where the walk climbs to the bank (AWC2798)
             [(-130, -101), (-146, -99), (-150.5, -92), (-156, -60), (ENTRY_FOOT, -21), (ENTRY_FOOT, 84), (-159, 93), (-151, 97.3), (-130, 97.5)]]
    west_paths, west_grass, west_zone = west_court()
    return {'path_polygons_2913': [R(g) for g in [walk, fore, stair, entry, apse] + west_paths],
            'grass_polygons_2913': [R(g) for g in grass + west_grass], 'no_door_cuts_2913': [R(west_zone)],
            'high_paths_2913': [R(walk), R(fore)], 'stair_polygons_2913': [R(stair), R(entry)]}


def build():
    m = Mesh(MATS)
    ground(m)
    walls(m)
    vault(m)
    for s in (1, -1):
        for x in plan.PAV_TOWERS + plan.TR_TOWERS:
            tower(m, x, s * plan.TOWER_Z)
    frontispiece(m)
    court(m)
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'oriental.glb', 0.0, 'OrientalBuilding1905', 'oriental-model/build_oriental.py')
    print(f'oriental.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    fid, name, san = place.sanborn(128)
    g = Polygon([plan.to_world(x, z) for x, z in plan.outline()])
    oe, on = plan.ORIGIN
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(oe, 3), 'origin_n': round(on, 3),
          'origin_note': 'GLB origin = model (x 0, z 0) at grade (the Sanborn footprint centroid)',
          'rotation_ccw_deg': round(plan.ROT, 3), 'plan_top_bearing_deg': round((90 - (plan.ROT + 90)) % 360, 1),
          'glb_axes': 'GLB +X = model X (toward the apse), +Y up, -Z = plan top (south-west side). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                  'iou': round(g.intersection(san).area / g.union(san).area, 4),
                  'hausdorff_ft': round(g.exterior.hausdorff_distance(san.exterior), 1),
                  'note': 'read from the Sanborn in the building\'s own axes and made symmetric, not fitted',
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(g.area)},
          'grade_ft': GRADE, 'ground_y_ft': GL,
          'grade_note': 'model y 0; the ground at the walls is 3 ft lower, at 110 (LoC stereograph 2022653983, OHS bb000409)'}
    pl.update(court_placement())
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_id': 128},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}}]},
              open(out / 'oriental_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

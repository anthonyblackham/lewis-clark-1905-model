"""Parametric model of the Auditorium (Festival Hall; expo feature 39, ground plan no. 8), fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.99): a tall hall block with a front bay, lower-fronted
aisles either side set back 18 ft, and one-storey porches in the four corners. Heights: a camera match of MCL
JWpic-000123 and UO PH037 b225_Z01265 (both from the north-east), data/fitted_dims.json. The hall and the aisles
share one cornice (37 ft) and one parapet top (46.7 ft); the Sanborn gives 46 ft. The hip roof the Sanborn notes is
hidden behind the parapet in every photo, so it is kept low. No photo shows the west side or the stage end: they
repeat the east side, plain.

Frame (feet): x = plan u (along the front, east), y up from the ground, z = plan v (toward the back, south).
Writes ../out/auditorium.glb and ../out/placement.json. GLB in metres, origin = plan (0, 0) on the ground.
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

D = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
GRADE = 76.9                 # fair model ground at the block (portland-base fair_model model_info.json)
BASE = 2.8                   # plinth (base course)
CT = round((D['CT'] + D['CA']) / 2, 2)   # cornice crown, hall and aisles
CP = max(D['CP'], 1.3)       # crown projection
TOP = round((D['TT'] + D['TA']) / 2, 2)  # parapet top
FRIEZE = CT - 3.2            # the dentil course and frieze under the crown
STRING = CT - 6.2            # the string course below the frieze (photos)
ROOF = TOP - 3.5             # roof foot inside the parapet
RIDGE = ROOF + 7.0           # low hip roof, unseen in the photos
PORCH = 14.5                 # corner porches' cornice (photos: about a third of the wall)
PLAT = 4.0                   # the front platform at the doors (five steps)
CU = plan.CU

MATS = {
    'wall':  ([0.86, 0.84, 0.78, 1], 0.9),     # plaster and staff
    'trim':  ([0.93, 0.92, 0.88, 1], 0.8),
    'band':  ([0.72, 0.70, 0.64, 1], 0.9),     # shadow lines: the dentils, the panel edges
    'roof':  ([0.42, 0.42, 0.40, 1], 0.9),
    'glass': ([0.13, 0.14, 0.15, 1], 0.3),
    'door':  ([0.55, 0.50, 0.42, 1], 0.7),
    'step':  ([0.66, 0.63, 0.56, 1], 0.9),
    'pole':  ([0.95, 0.95, 0.93, 1], 0.6),
    'flag':  ([0.75, 0.15, 0.17, 1], 0.9),
    'flagb': ([0.20, 0.25, 0.55, 1], 0.9),
    'text':  ([0.55, 0.53, 0.48, 1], 0.9),
}


# ---------------------------------------------------------------- helpers (as missouri-model)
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


def cornice(m, g, low=False):
    """Plinth, string course, dentil frieze and crown, parapet coping: the bands every wall carries (photos)."""
    if not low:
        slab(m, 'trim', grow(g, 0.45), 0.0, BASE)
        walls(m, 'trim', ring_of(grow(g, 0.2)), STRING, STRING + 0.6)
        walls(m, 'band', ring_of(grow(g, 0.35)), FRIEZE, FRIEZE + 0.7)
        walls(m, 'trim', ring_of(grow(g, 0.55)), FRIEZE + 0.7, CT - 0.9)
        slab(m, 'trim', grow(g, CP), CT - 0.9, CT, bottom=True)
        slab(m, 'trim', grow(g, 0.35), TOP - 0.6, TOP)


# ---------------------------------------------------------------- build
def build():
    m = Mesh(MATS)
    hall, aw, ae = Polygon(plan.HALL), Polygon(plan.AISLE_W), Polygon(plan.AISLE_E)
    body = hall.union(aw).union(ae)
    rb = ring_of(body)

    # ---- the body: walls to the parapet top, the bands, the parapet's inner face, the roof
    walls(m, 'wall', rb, 0.0, TOP)
    cornice(m, body)
    inner = grow(body, -1.0)
    walls(m, 'wall', ring_of(inner)[::-1], ROOF, TOP)
    flat(m, 'trim', ring_of(body), TOP)
    flat(m, 'roof', ring_of(inner), ROOF)
    # low hip roof over the hall, behind the parapet (Sanborn: hip; unseen in the photos)
    x0, x1, z0, z1 = CU - plan.HW + 2, CU + plan.HW - 2, 3.0, plan.DEPTH - 3
    rz0, rz1 = z0 + (x1 - x0) / 2 * 0.25, z1 - (x1 - x0) / 2 * 0.25
    a, b, c, d = (x0, ROOF, z0), (x1, ROOF, z0), (x1, ROOF, z1), (x0, ROOF, z1)
    e, f = (CU, RIDGE, rz0), (CU, RIDGE, rz1)
    m.poly('roof', [a, e, b]); m.poly('roof', [c, f, d])
    m.poly('roof', [b, e, f, c]); m.poly('roof', [d, f, e, a])
    # corner pilaster strips on every outer corner of the body (the bead lines in the photos)
    for (u, v) in rb:
        m.box('trim', u - 0.9, u + 0.9, BASE, STRING, v - 0.9, v + 0.9)

    # ---- the front (v = 0): three arched doorways on a platform, FESTIVAL HALL panel, three attic windows
    front = Face((CU - plan.HW, 0.0), (CU + plan.HW, 0.0))              # runs west to east, normal north
    L = front.L; mid = L / 2
    for k in (-1, 0, 1):
        s = mid + k * 13.5
        front.arch_poly(m, 'trim', s, 10.4, PLAT, 16.0, 0.15)
        front.arch_poly(m, 'glass', s, 8.6, PLAT + 9.5, 16.0, 0.25)
        front.quad(m, 'door', s - 4.3, s + 4.3, PLAT, PLAT + 9.5, 0.25)
        front.box(m, 'trim', s - 4.5, s + 4.5, PLAT + 9.3, PLAT + 10.1, 0.0, 0.5)
        m.box('trim', *sorted([front.at(s, 0, 0)[0] - 0.6, front.at(s, 0, 0)[0] + 0.6]), 20.4, 21.6, -0.6, 0.0)   # keystone
        front.box(m, 'trim', s - 4.8, s + 4.8, 24.6, 25.0, 0.0, 0.2)
        front.window(m, s, 8.5, CT + 1.6, TOP - 2.2)                     # attic windows (diamond-paned)
        for j in (-1, 1):
            front.box(m, 'band', s + j * 1.4 - 0.08, s + j * 1.4 + 0.08, CT + 1.6, TOP - 2.2, 0.08, 0.14)
        # flags, poles slanting out from above each arch (photos)
        p0 = front.at(s + 1.0, 21.0, 0.3); p1 = front.at(s - 8.5, 29.5, 4.0)
        m.cyl('pole', p0, p1, 0.12, seg=6, cap='pole')
        q = np.array(p1); dn = np.array(front.at(s - 4.0, 25.0, 2.2)) - q
        m.poly('flag' if k else 'flagb', [tuple(q), tuple(q + dn * 0.55), tuple(q + dn * 0.55 + np.array([0, -4.5, 0])), tuple(q + np.array([0, -4.5, 0]))], two_sided=True)
    for s in (mid - 26.5, mid + 26.5):                                   # small square windows flanking
        front.window(m, s, 2.2, 9.0, 12.2)
    front.box(m, 'band', mid - 21.0, mid + 21.0, 25.6, 29.8, 0.0, 0.12)  # the lettered panel
    front.box(m, 'wall', mid - 20.4, mid + 20.4, 26.0, 29.4, 0.0, 0.2)
    lettering(m, front, mid, 'FESTIVAL HALL', 26.6, 28.9)
    # the platform: four piers with three flights of steps between, one in front of each door
    pw = 13.5
    plat = Polygon([(CU - plan.HW + 4, 0.2), (CU + plan.HW - 4, 0.2), (CU + plan.HW - 4, -5.0), (CU - plan.HW + 4, -5.0)])
    slab(m, 'step', plat, 0.0, PLAT)
    for k in (-1, 0, 1):
        u = CU - k * pw
        for j in range(5):
            y = PLAT * (4 - j) / 5
            if y <= 0:
                continue
            m.box('step', u - 4.0, u + 4.0, 0.0, y, -5.0 - (j + 1) * 1.0, -5.0 - j * 1.0)
    for u in [CU - 1.5 * pw, CU - 0.5 * pw, CU + 0.5 * pw, CU + 1.5 * pw]:
        m.box('trim', u - 2.4, u + 2.4, 0.0, PLAT + 2.6, -9.0, 0.2)

    # ---- aisle sides (u = 0 and 109): three tall arched windows, three groups of three high windows
    for side in (0.0, plan.W):
        f = Face((side, plan.AV1), (side, plan.AV0)) if side == 0 else Face((side, plan.AV0), (side, plan.AV1))
        for t in (0.16, 0.33, 0.50):
            s = f.L * (t if side else 1 - t)
            f.arched_window(m, s, 3.6, 8.0, 21.0)
            for j in (-1, 0, 1):
                f.window(m, s + j * 1.6, 0.9, 27.0, 30.0)
    for side, sgn in ((CU + plan.HW, 1), (CU - plan.HW, -1)):
        f = Face((side, 0.0), (side, plan.AV0)) if sgn > 0 else Face((side, plan.AV0), (side, 0.0))
        for t in (0.3, 0.62):
            f.window(m, f.L * t, 1.6, 10.0, 13.0)
    # stage end (v = 108): plain, a stage door
    back = Face((CU + plan.HW, plan.DEPTH), (CU - plan.HW, plan.DEPTH))
    back.quad(m, 'door', back.L / 2 - 4, back.L / 2 + 4, 0.0, 10.0, 0.08)

    # ---- the four corner porches: one storey, cornice, a door with a flight of steps (photos: the north-east one)
    for i, ring in enumerate(plan.PORCHES):
        g = Polygon(ring).difference(body).buffer(0.01)
        if g.is_empty:
            continue
        g = max(getattr(g, 'geoms', [g]), key=lambda x: x.area)
        walls(m, 'wall', ring_of(g), 0.0, PORCH)
        slab(m, 'trim', grow(g, 0.4), 0.0, BASE - 0.4)
        slab(m, 'trim', grow(g, 0.9), PORCH - 1.2, PORCH, bottom=True)
        flat(m, 'roof', ring_of(grow(g, 0.85)), PORCH + 0.02)
        front_porch = i < 2
        uc = sum(u for u, v in ring) / len(ring)
        if front_porch:                                                  # door facing north, steps out to the lawn
            vmin = min(v for u, v in ring_of(g)); us = [u for u, v in ring_of(g) if abs(v - vmin) < 0.3]
            uc = (min(us) + max(us)) / 2
            f = Face((min(us), vmin), (max(us), vmin))
            f.quad(m, 'door', f.L / 2 - 3.0, f.L / 2 + 3.0, 3.5, 12.0, 0.08)
            for j in range(4):
                m.box('step', uc - 3.2, uc + 3.2, 0.0, 3.5 * (4 - j) / 4, vmin - (j + 1) * 1.1, vmin - j * 1.1)
            for x in (uc - 3.6, uc + 3.6):
                m.box('trim', x - 0.4, x + 0.4, 0.0, 4.3, vmin - 4.6, vmin)

    tris, nbytes = write_glb(m, ROOT / 'out' / 'auditorium.glb', 0.0, 'auditorium', 'auditorium-model/build_auditorium.py')
    print('triangles', tris, 'bytes', nbytes)

    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the outline box's north-west corner, on the ground",
            'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (along the front, east), +Y up, +Z = plan v (toward the back, south). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'fair model ground at the block (portland-base fair_model model_info.json, 76.9)',
            'heights_ft_above_ground': {'front_platform': PLAT, 'porches': PORCH, 'cornice': CT, 'parapet': TOP, 'hip_ridge': RIDGE},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 39 (June 1905 Sanborn sheet 1), fitted in scripts/plan.py (IoU 0.99)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    build()

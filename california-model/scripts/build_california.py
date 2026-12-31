"""Parametric model of the 1905 California State Building (expo feature 154, ground plan no. 10), fair-time state:
a Mission Revival cross of two-storey plastered wings under red tile hip roofs, round a tall flat-topped centre
block; the east front with a stepped campanario gable over three arched doors between two open belfry towers with
bells; the big domed bell tower at the north arm's north-east corner and the taller tower at the south
arm's south-east corner, two octagonal bell stages and a dome on a square base; a lesser belfry at the north arm's north-west corner; carved arched portals with curved
Mission gables at the ends of the north and south arms; the west arm's gabled two-storey core with a porch and
balcony on posts at its end, between one-storey side wings.

Plan: scripts/plan.py (the June 1905 Sanborn, feature 154). Heights: a camera match of the fair-time photo MCL
JWpic-000116 (scripts/camera_match.py) and proportions from UW AWC2812 (the front) and AWC2813 (the big tower);
see README.md. Writes ../out/california.glb, ../out/placement.json and ../out/california_model_footprint_2913.geojson.

Frame (feet): see plan.py. X south, Z west, Y up from grade. GLB in metres, centred on model (0, 0) at grade.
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

FL = 2.0             # ground floor
EAVE = 34.0          # the wings' eaves (photo 34.8-35.7)
E1 = 14.0            # the west arm's one-storey side wings
PITCH = 0.45         # tile roofs, about 24 degrees
OV = 2.5             # roof overhang
CT = 65.0            # top of the centre block's cornice (photo 65-66.5)
FC = 33.1            # top of the front's lower cornice; this and the front's other heights from the Final Report's frontispiece
FA = 44.7            # top of its upper cornice, at the foot of the gable
GT = 65.7            # top of the gable's cap, under its pediment and ball
TB = 31.0            # the big tower's band under its belfry (photo 31)
TT = 48.0            # the big tower's belfry cornice (photo 47-48)
TDB = 69.0           # the big tower's dome crown (photo 67.5-69.4)
TDO = 73.8           # the south-east tower's dome crown (JW116 73.7, the state report's frontispiece 73.8)
GRADE = 109.6        # fair model ground on the Sanborn block (portland-base fair_model model_info.json)

MATS = {
    'stucco':  ([0.93, 0.91, 0.85, 1], 0.9),     # white plaster ("plastered outside", Sanborn)
    'plinth':  ([0.80, 0.78, 0.73, 1], 0.9),
    'trim':    ([0.97, 0.96, 0.92, 1], 0.8),
    'tile':    ([0.68, 0.33, 0.22, 1], 0.8),     # red Mission tile
    'ridge':   ([0.55, 0.25, 0.16, 1], 0.8),
    'dome':    ([0.92, 0.91, 0.87, 1], 0.7),     # the domes: plastered, white in the photos
    'leads':   ([0.55, 0.55, 0.53, 1], 0.9),
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'dark':    ([0.16, 0.15, 0.14, 1], 1.0),     # open belfries and the porch's shade
    'bronze':  ([0.36, 0.29, 0.17, 1], 0.5),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'wood':    ([0.45, 0.36, 0.26, 1], 0.8),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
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


T = 0.2              # a letter's stroke, of its height


def _ring(cx, cy, rx, ry, a0, a1, n):
    """A stroke round part of an ellipse, a0 to a1 degrees, as one outline."""
    q = [(math.cos(a), math.sin(a)) for a in np.radians(np.linspace(a0, a1, n + 1))]
    return [(cx + rx * c, cy + ry * k) for c, k in q] + [(cx + (rx - T) * c, cy + (ry - T) * k) for c, k in q[::-1]]


def _leg(x0, x1, w=0.215):
    return [(x0, 0), (x0 + w, 0), (x1 + w, 1), (x1, 1)]


# plain block capitals, one unit high: each letter's pieces, drawn from UO PH037 b228 00878
GLYPHS = {
    'C': [_ring(0.37, 0.5, 0.37, 0.5, 42, 318, 20)],
    'A': [_leg(0, 0.28), _leg(0.56, 0.28), [(0.13, 0.25), (0.65, 0.25), (0.6, 0.42), (0.18, 0.42)]],
    'L': [[(0, 0), (0.68, 0), (0.68, 0.17), (T, 0.17), (T, 1), (0, 1)]],
    'I': [[(0, 0), (T, 0), (T, 1), (0, 1)]],
    'F': [[(0, 0), (T, 0), (T, 0.41), (0.52, 0.41), (0.52, 0.58), (T, 0.58), (T, 0.83), (0.74, 0.83), (0.74, 1), (0, 1)]],
    'O': [_ring(0.37, 0.5, 0.37, 0.5, 90, 270, 14), _ring(0.37, 0.5, 0.37, 0.5, -90, 90, 14)],
    'R': [[(0, 0), (T, 0), (T, 1), (0, 1)], [(T, 0.83), (0.42, 0.83), (0.42, 1), (T, 1)], [(T, 0.4), (0.42, 0.4), (0.42, 0.57), (T, 0.57)],
          _ring(0.42, 0.7, 0.3, 0.3, -90, 90, 10), [(0.53, 0), (0.76, 0), (0.53, 0.45), (0.3, 0.45)]],
    'N': [[(0, 0), (T, 0), (T, 1), (0, 1)], [(0.55, 0), (0.75, 0), (0.75, 1), (0.55, 1)], [(0.53, 0), (0.75, 0), (0.22, 1), (0, 1)]],
}
# where each letter of the name starts, in letter heights (the same photo)
NAME = list(zip('CALIFORNIA', (0, 0.93, 1.91, 2.82, 3.26, 4.25, 5.24, 6.24, 7.29, 7.67)))
NAME_W = 8.46


def lettering(m, wall, sc, y0, height, mat='plinth', d=0.0, depth=0.25, arc=None):
    """CALIFORNIA in raised block capitals, its foot at y0; with arc = r, round a curve of that radius about (sc, y0)."""
    def at(ox, u, v):
        if arc is None:
            return sc + (ox + u - NAME_W / 2) * height, y0 + v * height
        a = (ox + w / 2 - NAME_W / 2) * height / (arc + height / 2)                # each letter stands square to the curve
        x, r = (u - w / 2) * height, arc + v * height
        return sc + r * math.sin(a) + x * math.cos(a), y0 + r * math.cos(a) - x * math.sin(a)
    for ch, ox in NAME:
        w = max(u for q in GLYPHS[ch] for u, _ in q)
        for q in GLYPHS[ch]:
            if signed_area(q) < 0:
                q = q[::-1]
            sy = [at(ox, u, v) for u, v in q]
            wall.panel(m, mat, sy, d + depth)
            for (s0, a0), (s1, a1) in zip(sy, sy[1:] + sy[:1]):
                n = (wall.t[0] * (a1 - a0), -(s1 - s0), wall.t[1] * (a1 - a0))
                face(m, mat, [wall.P(s0, a0, d), wall.P(s1, a1, d), wall.P(s1, a1, d + depth), wall.P(s0, a0, d + depth)], n)


def prism(m, mat, pts, y0, y1, cap=True):
    """A vertical prism with flat faces over the plan polygon pts [(x, z)]."""
    sgn = 1 if signed_area(pts) > 0 else -1
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        n = (sgn * (b[1] - a[1]), 0, -sgn * (b[0] - a[0]))
        face(m, mat, [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], n)
    if cap:
        face(m, mat, [(x, y1, z) for x, z in pts], (0, 1, 0))


def box_ring(m, mat, x0, x1, z0, z1, y0, y1, e):
    m.box(mat, x0 - e, x1 + e, y0, y1, z0 - e, z1 + e)


def octagon(cx, cz, r, rot=math.pi / 8):
    return [(cx + r * math.cos(rot + k * math.pi / 4), cz + r * math.sin(rot + k * math.pi / 4)) for k in range(8)]


def dome(m, mat, cx, cz, r, y0, top, n=16, rings=7, rib_mat=None, ribs=0):
    """A dome of revolution (ellipsoidal to reach top)."""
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
    if rib_mat and ribs:
        for a in np.linspace(0, 2 * math.pi, ribs, endpoint=False):
            for j in range(rings - 1):
                p = [(cx + (r + 0.12) * math.cos(e) * math.cos(a), y0 + (hgt + 0.12) * math.sin(e),
                      cz + (r + 0.12) * math.cos(e) * math.sin(a)) for e in (el[j], el[j + 1])]
                m.cyl(rib_mat, p[0], p[1], 0.22, seg=4, cap=None)


# ---------------------------------------------------------------- roofs

def hip(m, x0, x1, z0, z1, y, ov=OV, pitch=PITCH, rise=None):
    """A tile hip roof over a rectangle, with a soffit and hip and ridge caps; with rise, cut off flat at y + rise
    (the crossing's roof, which runs up to the centre block)."""
    x0 -= ov; x1 += ov; z0 -= ov; z1 += ov
    if rise is not None:
        r = rise / pitch
        c = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
        t = [(x0 + r, y + rise, z0 + r), (x1 - r, y + rise, z0 + r), (x1 - r, y + rise, z1 - r), (x0 + r, y + rise, z1 - r)]
        for i, n in enumerate(((0, 1, -1), (1, 1, 0), (0, 1, 1), (-1, 1, 0))):
            j = (i + 1) % 4
            face(m, 'tile', [c[i], c[j], t[j], t[i]], n)
            m.cyl('ridge', c[i], t[i], 0.35, seg=5, cap=None)
        face(m, 'leads', t, (0, 1, 0))
        face(m, 'trim', [(p[0], y - 0.05, p[2]) for p in c], (0, -1, 0))
        return y + rise
    w = min(x1 - x0, z1 - z0) / 2
    top = y + w * pitch
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    if x1 - x0 >= z1 - z0:
        r0, r1 = (x0 + w, top, zc), (x1 - w, top, zc)
    else:
        r0, r1 = (xc, top, z0 + w), (xc, top, z1 - w)
    c = [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]
    if x1 - x0 >= z1 - z0:
        faces = [([c[0], c[1], r1, r0], (0, 1, -1)), ([c[2], c[3], r0, r1], (0, 1, 1)),
                 ([c[3], c[0], r0], (-1, 1, 0)), ([c[1], c[2], r1], (1, 1, 0))]
        hips = [(c[0], r0), (c[3], r0), (c[1], r1), (c[2], r1)]
    else:
        faces = [([c[3], c[0], r0, r1], (-1, 1, 0)), ([c[1], c[2], r1, r0], (1, 1, 0)),
                 ([c[0], c[1], r0], (0, 1, -1)), ([c[2], c[3], r1], (0, 1, 1))]
        hips = [(c[0], r0), (c[1], r0), (c[2], r1), (c[3], r1)]
    for pts, n in faces:
        face(m, 'tile', pts, n)
    face(m, 'trim', [(p[0], y - 0.05, p[2]) for p in c], (0, -1, 0))
    for a, b in hips + [(r0, r1)]:
        if np.linalg.norm(np.subtract(a, b)) > 0.1:
            m.cyl('ridge', a, b, 0.35, seg=5, cap=None)
    for (a, b) in zip(c, c[1:] + c[:1]):                                   # fascia
        m.cyl('trim', (a[0], y - 0.3, a[2]), (b[0], y - 0.3, b[2]), 0.3, seg=4, cap=None)
    return top


def arm_roof(m, x0, x1, z0, z1, y, cut, pitch=PITCH, shape=()):
    """An arm's tile hip roof over its eave lines x0..x1, z0..z1, stopping against the towers: cut = plan boxes it does
    not enter (each tower, and all beyond its outer faces), shape = one more outline; so no eave runs out through a front (JWpic-000116, author)."""
    from shapely.geometry import LineString, Polygon, box
    from shapely.ops import unary_union
    from shapely import constrained_delaunay_triangles as cdt
    keep = box(x0, z0, x1, z1).difference(unary_union([box(a, c, b, d) for a, b, c, d in cut] + ([Polygon(shape)] if len(shape) else [])))
    w = min(x1 - x0, z1 - z0) / 2
    high = lambda x, z: y + pitch * min(x - x0, x1 - x, z - z0, z1 - z)      # noqa: E731
    if x1 - x0 >= z1 - z0:
        r0, r1 = (x0 + w, (z0 + z1) / 2), (x1 - w, (z0 + z1) / 2)
        sides = [[(x0, z0), (x1, z0), r1, r0], [(x1, z1), (x0, z1), r0, r1], [(x0, z1), (x0, z0), r0], [(x1, z0), (x1, z1), r1]]
        hips = [((x0, z0), r0), ((x0, z1), r0), ((x1, z0), r1), ((x1, z1), r1), (r0, r1)]
    else:
        r0, r1 = ((x0 + x1) / 2, z0 + w), ((x0 + x1) / 2, z1 - w)
        sides = [[(x0, z1), (x0, z0), r0, r1], [(x1, z0), (x1, z1), r1, r0], [(x0, z0), (x1, z0), r0], [(x1, z1), (x0, z1), r1]]
        hips = [((x0, z0), r0), ((x1, z0), r0), ((x0, z1), r1), ((x1, z1), r1), (r0, r1)]
    pieces = lambda g: [q for q in getattr(g, 'geoms', [g]) if not q.is_empty and q.length > 0.2]      # noqa: E731
    flat = lambda g, h, mat, up: [face(m, mat, [(x, h(x, z), z) for x, z in list(t.exterior.coords)[:-1]], (0, up, 0))      # noqa: E731
                                  for q in pieces(g) if q.area > 0.05 for t in cdt(q).geoms]
    for q in sides:
        flat(Polygon(q).intersection(keep), high, 'tile', 1)
    flat(keep, lambda x, z: y - 0.05, 'trim', -1)
    for a, b in hips:
        for q in pieces(LineString([a, b]).intersection(keep)):
            c = list(q.coords)
            m.cyl('ridge', (c[0][0], high(*c[0]), c[0][1]), (c[-1][0], high(*c[-1]), c[-1][1]), 0.35, seg=5, cap=None)
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):      # fascia
        for q in pieces(LineString([a, b]).intersection(keep)):
            if q.geom_type == 'LineString':
                c = list(q.coords)
                m.cyl('trim', (c[0][0], y - 0.3, c[0][1]), (c[-1][0], y - 0.3, c[-1][1]), 0.3, seg=4, cap=None)


def gable_roof(m, x0, x1, z0, z1, y, ov=OV, pitch=0.55, zw=None):
    """A tile gable roof with its ridge along z, open gable at z1 (the west end), closed into the crossing at z0; zw = where the gable's wall stands."""
    zw = z1 if zw is None else zw
    xc = (x0 + x1) / 2
    w = (x1 - x0) / 2 + ov
    top = y + w * pitch
    for s in (1, -1):
        face(m, 'tile', [(xc + s * w, y, z0), (xc + s * w, y, z1 + ov), (xc, top, z1 + ov), (xc, top, z0)], (s, 1, 0))
        face(m, 'trim', [(xc + s * w, y - 0.05, z0), (xc + s * w, y - 0.05, z1 + ov), (xc, top - 0.05, z1 + ov), (xc, top - 0.05, z0)],
             (s * -0.3, -1, 0))
        m.cyl('trim', (xc + s * w, y - 0.3, z1 + ov), (xc, top - 0.3, z1 + ov), 0.45, seg=4, cap=None)   # barge board
    m.cyl('ridge', (xc, top, z0), (xc, top, z1 + ov), 0.4, seg=5, cap=None)
    face(m, 'stucco', [(x0, y, zw), (x1, y, zw), (xc, y + (x1 - x0) / 2 * pitch, zw)], (0, 0, 1))
    for k in (-0.95, -0.4, 0.4, 0.95):                                     # beams under the end's eaves, each on a strut (AWC2815)
        x = xc + k * (x1 - x0) / 2
        yy = y + (1 - abs(k)) * (x1 - x0) / 2 * pitch
        m.box('trim', x - 0.3, x + 0.3, yy - 0.4, yy + 0.4, zw, z1 + ov - 0.2)
        m.cyl('trim', (x, yy - 6.5, zw), (x, yy - 0.2, z1 - 0.5), 0.35, seg=4, cap=None)
    return top


# ---------------------------------------------------------------- walls

TOWER_BOXES = [(-31.2, -17.2, -101.6, -87.6), (20.2, 34.2, -101.6, -87.6),     # the front belfries
               (-99.6, -77.1, -43.1, -20.6),                                     # the big north-east tower
               (-98.7, -82.7, 12.6, 28.4),                                       # the north-west belfry
               (79.3, 101.6, -37.4, -16.5)]                                      # the octagonal tower's base
FRONT_Z = -101.6
# the entrance front, from UO PH037 b228 00878 scaled between the front's two corners (65.4 ft) and its cornice and string course:
# along the wall from its south corner, (middle, width) of each doorway; the arches spring from the string course
ENTRY = (34.2, -31.2)
DOORS = ((17.4, 8.1), (32.7, 12.1), (48.0, 8.1))
DSILL, DHEAD, DSPRING, DEEP = 5.2, 20.5, 21.2, 1.5             # landing, door head, spring, depth of the recess (depth by eye)
LAMP = (22.1, 18.5, 17.6, 0.8)                               # bracket, top and foot of the shade, ft out from the wall
PORCH = (-19.3, 18.1, 97.6, 104.8)
PORTALS = ((-95.1, -15.0, 9.0, -1), (97.1, -12.5, 12.5, 1))  # the north and south arm ends: wall x, z0, z1, side
# lamps at the side doors, as LAMP: north by JWpic-000116, west by AWC2815, both by eye; the south assumed like the north (author)
ARM_LAMP = (16.6, 13.4, 12.4, 2.0)
WEST_LAMP = (12.2, 9.6, 8.7, 2.0)


def in_box(p, b, e=0.5):
    return b[0] - e <= p[0] <= b[1] + e and b[2] - e <= p[1] <= b[3] + e


def loggia(p):
    return p[1] > 44.0 and (p[0] < -19.0 or p[0] > 17.8)


def lunette(m, w, s, r, spring=14.8):
    """A half-round window with two mullions, standing on the string course."""
    arched(m, w, s, spring - 0.1, spring, 2 * r + 0.7, 'trim', 0.05)
    arched(m, w, s, spring, spring, 2 * r, 'glass', 0.1)
    for k in (-1, 1):
        h = math.sqrt(1 - 0.36 ** 2) * r
        w.block(m, 'trim', s + k * 0.36 * r - 0.12, s + k * 0.36 * r + 0.12, spring, spring + h, 0.1, 0.16)
    w.block(m, 'trim', s - r, s + r, spring, spring + 0.25, 0.1, 0.16)


def sash(m, w, s, y0=27.0, y1=31.0, b=2.9):
    """An upper window: a plain opening with a sill and glazing bars."""
    rect(m, w, s, y0, y1, b, 'glass', 0.06)
    w.block(m, 'trim', s - 0.08, s + 0.08, y0, y1, 0.06, 0.12)
    w.block(m, 'trim', s - b / 2, s + b / 2, (y0 + y1) / 2 - 0.08, (y0 + y1) / 2 + 0.08, 0.06, 0.12)
    w.block(m, 'trim', s - b / 2 - 0.3, s + b / 2 + 0.3, y0 - 0.45, y0, 0, 0.35)


# the courtyard walls' windows, where photos show them: (middle of the wall in plan) -> distances from its end nearer the crossing's
# middle (upper windows, half-round windows, their radius). East arm, crossing and north arm from JWpic-000116; south arm from the
# frontispiece. The south side of the east arm and crossing mirror the north.
EAST_ARM = ([10.4, 14.2, 18.0, 25.0, 28.8, 32.6], [14.2, 28.8], 4.1)
NORTH_ARM = ([20.8], [8.0, 20.8], 4.4)                                      # and three doors, in balcony()
SOUTH_ARM = ([4.8, 11.9, 19.1, 26.3], [8.3, 22.7], 4.5)


def windows(m, w, top, lower=True, upper=True, bay=13.0):
    if top < 25:                                                            # the one-storey wings: arched windows under the eaves
        n = max(1, round(w.len / bay))
        b = w.len / n
        for k in range(n if b >= 7.0 else 0):
            s = (k + 0.5) * b
            arched(m, w, s, 4.5, top - 5.5, min(7.5, b - 3.5), 'trim', 0.05)
            arched(m, w, s, 5.0, top - 5.5, min(6.5, b - 4.5), 'glass', 0.1)
            w.block(m, 'trim', s - 4.0, s + 4.0, 5.8, 6.5, 0, 0.5)
        return
    mid = (w.a + w.b) / 2
    near = lambda x, z: abs(mid[0] - x) < 3 and abs(mid[1] - z) < 6
    known = EAST_ARM if near(-29.9, -70) or near(32.0, -70) else NORTH_ARM if near(-61.4, -41.0) else SOUTH_ARM if near(62.6, -32.5) else None
    if known:
        axis = 1 if abs(w.n[0]) > 0.5 else 0
        start = {id(EAST_ARM): -49.0, id(NORTH_ARM): -45.8, id(SOUTH_ARM): 45.9}[id(known)]
        at = lambda d: abs(start + d * math.copysign(1, mid[axis] - start) - w.a[axis])
        ups, lows, r = [at(d) for d in known[0]], [at(d) for d in known[1]], known[2]
    else:                                                                   # elsewhere by the same rhythm (assumed)
        n = max(2, round(w.len / 6.9)); ups = [(k + 0.5) * w.len / n for k in range(n)]
        n = max(1, round(w.len / 14.5)); lows = [(k + 0.5) * w.len / n for k in range(n)]; r = min(4.4, w.len / n / 2 - 1.2)
    if lower:
        for s in lows:
            lunette(m, w, s, r)
    if upper:
        for s in ups:
            sash(m, w, s, b=2.9 if w.len > 10 else 2.4)


def dress(m, w, y0, top, win=True, entry=False, plain=False):
    if not entry:                                                           # entrance_wall() makes that one, with its arches
        face(m, 'stucco', [w.P(0, y0), w.P(w.len, y0), w.P(w.len, top), w.P(0, top)], w.out3())
    if y0 < 1:
        w.block(m, 'plinth', 0, w.len, 0, FL + 0.8, 0, 0.5)
    if not entry and not plain:                                             # the back towers have only their own cornice
        w.block(m, 'trim', -0.2, w.len + 0.2, top - 1.0, top, 0, 0.8)
    if top > 25 and y0 < 1 and not plain and not entry:
        w.block(m, 'trim', 0, w.len, 13.9, 14.7, 0, 0.3)                    # string course at the half-round windows' foot
    if win:
        windows(m, w, top, lower=y0 < 1)


def walls(m):
    o = plan.outline()
    sgn = 1 if signed_area(o) > 0 else -1
    x = TOWER_BOXES[3][1]                                                   # the west wall, parted where the north-west belfry begins
    i = next(i for i in range(len(o)) if abs(o[i][1] - 28.4) < 0.1 and abs(o[(i + 1) % len(o)][1] - 28.4) < 0.1)
    o = [*o[:i + 1], (x, 28.4), *o[i + 1:]]
    for i in range(len(o)):
        a, b = np.array(o[i]), np.array(o[(i + 1) % len(o)])
        mid = (a + b) / 2
        if abs(mid[0]) < 20 and mid[1] > 97.3:                              # porch() makes the west end
            continue
        d = b - a
        w = Wall(a, b, (sgn * d[1], -sgn * d[0]))
        top = E1 if loggia(mid) else EAVE
        tower = any(in_box(mid, tb) for tb in TOWER_BOXES)
        front = abs(mid[1] - FRONT_Z) < 0.5 and not tower
        dress(m, w, 0, top, win=not tower and not front and w.len >= 8, entry=front,
              plain=any(in_box(mid, tb) for tb in TOWER_BOXES) or abs(mid[0]) > 95 and abs(mid[1]) < 5)
    # the west core above its side wings, and its end wall behind the porch
    x0, x1, z0, z1 = plan.WEST_CORE
    for x, n in ((x0, -1), (x1, 1)):
        dress(m, Wall((x, 43.4), (x, PORCH[2]), (n, 0)), E1, EAVE)
    dress(m, Wall((x0, PORCH[2]), (x1, PORCH[2]), (0, 1)), E1, EAVE, win=False)
    # the crossing's west face above the side wings' roofs, where the wings meet it
    for xa, xb in ((-36.1, x0), (x1, 35.8)):
        dress(m, Wall((xa, 43.4), (xb, 43.4), (0, 1)), E1, EAVE)
    face(m, 'leads', [(x, E1 - 0.3, z) for x, z in [(-36.1, 43.4), (-19.3, 43.4), (-19.3, 97.0), (-36.1, 97.0)]], (0, 1, 0))


def roofs(m):
    arm_roof(m, -29.9 - OV, 32.0 + OV, -98.6, -48.1 + OV, EAVE,             # east arm, to the back of the campanario
             [(-60, -17.2, -120, -87.6), (20.2, 60, -120, -87.6)])
    hip(m, -45.8, 45.9, -49.7, 43.4, EAVE, rise=9.0)        # the crossing, up to the centre block
    arm_roof(m, -95.1, -45.8 + OV, -41.0 - OV, 28.4 + OV, EAVE,             # north arm, to the back of its front
             [(-120, -77.1, -60, -20.6), (-120, -82.7, 12.6, 60)])
    arm_roof(m, 45.6 - OV, 97.1, -32.5 - OV, 29.9 + OV, EAVE,                     # south arm, up to the tower's square base
             [(79.3, 120, -60, -16.5)])
    hip(m, 81.9, 99.8, 16.6, 34.7, EAVE, ov=0.6)                            # its south-west corner block
    gable_roof(m, plan.WEST_CORE[0], plan.WEST_CORE[1], 40.0, PORCH[3], EAVE, zw=PORCH[2])
    for xa, xb in plan.WEST_LOGGIA[:2]:                     # the side wings' shed roofs, against the core
        inner = xb if xa < 0 else xa
        outer = xa if xa < 0 else xb
        so = -1 if xa < 0 else 1
        face(m, 'tile', [(inner, E1 + 6.0, 43.4), (inner, E1 + 6.0, 97.0 + 1.5), (outer + so * 1.5, E1, 97.0 + 1.5),
                         (outer + so * 1.5, E1, 43.4)], (so, 1, 0), two=True)
        face(m, 'tile', [(inner, E1 + 6.0, 97.0 + 1.5), (outer + so * 1.5, E1, 97.0 + 1.5), (outer + so * 1.5, E1, 97.0 + 1.5)],
             (0, 0, 1))
        ze = 97.0 if xa < 0 else 97.6                       # each wing's own end wall
        face(m, 'stucco', [(inner, E1, ze), (inner, E1 + 6.0, ze), (outer, E1, ze)], (0, 0, 1))


def centre_block(m):
    x0, x1, z0, z1 = plan.CENTRE
    m.box('stucco', x0, x1, 30.0, CT - 1.5, z0, z1)
    box_ring(m, 'trim', x0, x1, z0, z1, CT - 1.5, CT, 1.2)
    box_ring(m, 'trim', x0, x1, z0, z1, CT - 3.0, CT - 1.5, 0.4)
    hip(m, x0, x1, z0, z1, CT, ov=1.0, pitch=0.18)
    for x in (x0, x1):                                      # louvred vents
        n = -1 if x == x0 else 1
        w = Wall((x, z0), (x, z1), (n, 0))
        for s in (w.len * 0.3, w.len * 0.7):
            rect(m, w, s, 44.0, 50.0, 3.0, 'trim', 0.05)
            for y in np.arange(44.6, 49.6, 0.9):
                w.block(m, 'shade' if 'shade' in MATS else 'plinth', s - 1.2, s + 1.2, y, y + 0.35, 0, 0.3)
    for z in (z0, z1):
        n = -1 if z == z0 else 1
        w = Wall((x0, z), (x1, z), (0, n))
        for s in (w.len * 0.3, w.len * 0.7):
            rect(m, w, s, 44.0, 50.0, 3.0, 'trim', 0.05)
            for y in np.arange(44.6, 49.6, 0.9):
                w.block(m, 'plinth', s - 1.2, s + 1.2, y, y + 0.35, 0, 0.3)


# ---------------------------------------------------------------- the front

def lamp(m, w, c, at, s=0.0):
    """A white four-sided shade on a chain from a wall bracket: at = heights of the bracket and the shade's top and foot, ft out; s = the wall's own set-back."""
    yb, y1, y0, d = at
    m.cyl('bronze', w.P(c, yb, s), w.P(c, yb, d), 0.12, seg=6, cap='bronze')
    m.cyl('bronze', w.P(c, yb, d), w.P(c, y1, d), 0.06, seg=4, cap=None)
    t, f = ([w.P(c + i * h, y, d + k * h) for i, k in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, y in ((0.35, y1), (0.7, y0)))
    mid = np.array(w.P(c, (y0 + y1) / 2, d))
    for i in range(4):                                                        # a white four-sided shade
        q = [f[i], f[(i + 1) % 4], t[(i + 1) % 4], t[i]]
        face(m, 'trim', q, np.mean(q, 0) - mid)
    face(m, 'trim', t, (0, 1, 0)); face(m, 'trim', f, (0, -1, 0))


def side_doors():
    """(wall, middle, lamp) of the north, south and west doors, for their lamps here and in night-lights."""
    out = [(Wall((x + sx * 2.5, (z0 + z1) / 2 + sx * (z1 - z0) / 2), (x + sx * 2.5, (z0 + z1) / 2 - sx * (z1 - z0) / 2), (sx, 0)), (z1 - z0) / 2, ARM_LAMP)
           for x, z0, z1, sx in PORTALS]
    x0, x1, _, z1 = PORCH
    return out + [(Wall((x0, z1), (x1, z1), (0, 1)), (x1 - x0) / 2, WEST_LAMP)]


def entrance_wall(m):
    """The front below its cornice: three doorways in arched recesses, plastered over the doors, a lamp before each."""
    w = Wall((ENTRY[0], FRONT_Z), (ENTRY[1], FRONT_Z), (0, -1))
    top = FC - 0.8
    arcs = [arch_pts(c, b / 2, DSPRING, 25) for c, b in DOORS]                   # from the far side over to the near one
    edge = [0.0] + [q for c, b in DOORS for q in (c - b / 2, c + b / 2)] + [w.len]
    for s0, s1 in zip(edge[::2], edge[1::2]):                                     # the piers
        w.panel(m, 'stucco', [(s0, 0), (s1, 0), (s1, DSPRING), (s0, DSPRING)], 0)
    left = [(0.0, top), (0.0, DSPRING)]
    for (c, b), a in zip(DOORS, arcs):                                            # above, cut at each arch's crown
        up = a[12:][::-1]                                                         # spring (near side) up to the crown
        w.panel(m, 'stucco', left + up + [(c, top)], 0)
        left = [(c, top)] + a[:13][::-1]
    w.panel(m, 'stucco', left + [(w.len, DSPRING), (w.len, top)], 0)
    for (c, b), a in zip(DOORS, arcs):
        s0, s1 = c - b / 2, c + b / 2
        w.panel(m, 'stucco', [(s0, 0), (s1, 0), (s1, DSILL), (s0, DSILL)], 0)
        run = [(s1, DSILL)] + a + [(s0, DSILL)]
        for p, q in zip(run, run[1:]):                                            # jambs and the arch's underside
            mid = np.array([(p[0] + q[0]) / 2, (p[1] + q[1]) / 2])
            v = np.array([c, min(mid[1], DSPRING)]) - mid
            o3 = np.array([w.t[0] * v[0], v[1], w.t[1] * v[0]])
            face(m, 'stucco', [w.P(*p, 0), w.P(*q, 0), w.P(*q, -DEEP), w.P(*p, -DEEP)], o3)
        face(m, 'plinth', [w.P(s0, DSILL, 0), w.P(s1, DSILL, 0), w.P(s1, DSILL, -DEEP), w.P(s0, DSILL, -DEEP)], (0, 1, 0))
        w.panel(m, 'dark', [(s0, DSILL), (s1, DSILL), (s1, DHEAD), (s0, DHEAD)], -DEEP + 0.05)
        w.block(m, 'trim', s0, s1, DHEAD, DSPRING, -DEEP, 0)                       # the lintel under the plastered head
        for q in (s0, s1 - 0.3):                                                  # the doors, folded back
            w.block(m, 'door', q, q + 0.3, DSILL, DHEAD, -DEEP + 0.05, -0.2)
        lamp(m, w, c, LAMP, -DEEP)


def big_bell(m, w, s, top, foot, r):
    """A bell in the wall's opening: a crown, a waist widening to the lip, half of it standing out of the wall."""
    h = top - foot
    for a, b, k in ((0.0, 0.10, 0.35), (0.10, 0.30, 0.52), (0.30, 0.52, 0.60), (0.52, 0.72, 0.70), (0.72, 0.88, 0.84), (0.88, 1.0, 1.0)):
        m.cyl('bronze', w.P(s, top - a * h, 0.0), w.P(s, top - b * h, 0.0), r * k, seg=14, cap='bronze')


def bell_arch(m, w, s, b, sill, crown, beam, bell_at, corbels):
    """An open bell arch in the front: the dark opening, a pale beam across it, the bell, and a ledge on corbels each side."""
    arched(m, w, s, sill, crown - b / 2, b, 'dark', 0.08)
    w.block(m, 'trim', s - b / 2, s + b / 2, beam, beam + 0.7, 0.08, 0.3)
    big_bell(m, w, s, *bell_at)
    y, inner, outer = corbels
    for k, reach in ((-1, inner), (1, outer)):
        a, c = sorted((s + k * b / 2, s + k * (b / 2 + reach)))
        w.block(m, 'trim', a, c, y, y + 0.35, 0, 0.7)
        q = (a + c) / 2
        for yy in (y - 1.0, sill + 0.3):
            w.block(m, 'trim', q - 0.6, q + 0.6, yy, yy + 0.4, 0, 0.5)


def campanario(m):
    """The east front, after San Antonio de Padua: cornices, the stepped and curved Mission gable with its bell, the frieze's name and
    the three arched doors with their stair. Every height and the gable's outline are read off the frontispiece of the California
    commission's Final Report, squared to the wall with the camera solved for octagon_tower()."""
    xa, xb, xc, zf = -17.2, 20.2, 1.5, FRONT_Z
    m.box('stucco', xa, xb, 0, FC - 0.8, zf + DEEP, zf + 3.0)                     # behind the arches' recesses
    m.box('stucco', xa, xb, FC - 0.8, FA, zf, zf + 3.0)
    # right half of the gable: (ft from the middle, height)
    half = [(21.4, FA), (20.0, 45.6), (18.9, 46.7), (17.8, 48.3), (17.0, 49.8), (16.3, 51.2), (15.4, 51.4), (14.3, 52.0), (13.4, 53.0),
            (12.9, 54.0), (12.7, 54.7), (9.7, 54.7), (9.7, 58.4), (9.0, 59.1), (8.0, 60.0), (6.9, 61.2), (6.1, 62.4), (5.9, 63.0),
            (5.9, GT - 1.4), (6.3, GT), (3.4, GT), (2.6, GT + 0.6), (1.2, GT + 1.2), (0.0, GT + 1.4)]
    full = [(xc + x, y) for x, y in half] + [(xc - x, y) for x, y in reversed(half[:-1])]
    bk = zf + 2.5
    face(m, 'stucco', [(x, y, zf) for x, y in full], (0, 0, -1))
    face(m, 'stucco', [(x, y, bk) for x, y in full], (0, 0, 1))
    for (x0, y0), (x1, y1) in zip(full, full[1:]):
        face(m, 'stucco', [(x0, y0, zf), (x1, y1, zf), (x1, y1, bk), (x0, y0, bk)], (y1 - y0, x0 - x1, 0))
    m.cyl('trim', (xc, GT + 1.2, zf + 0.7), (xc, GT + 1.8, zf + 0.7), 0.4, seg=8, cap='trim')
    dome(m, 'trim', xc, zf + 0.7, 0.75, GT + 2.35, GT + 3.1, n=10, rings=3)       # the ball
    m.cyl('trim', (xc, GT + 1.8, zf + 0.7), (xc, GT + 2.35, zf + 0.7), 0.7, seg=10, cap='trim')
    w = Wall((34.2, zf), (-31.2, zf), (0, -1))
    c = 34.2 - xc
    w.block(m, 'trim', c - 6.4, c + 6.4, GT - 1.4, GT, 0, 0.6)                    # the cap's cornice and the line under it
    w.block(m, 'trim', c - 5.3, c + 5.3, 62.6, 62.85, 0, 0.2)
    w.block(m, 'trim', c - 6.0, c + 6.0, 58.1, 58.6, 0, 0.35)                     # the moulding over the bell
    w.block(m, 'trim', c - 6.2, c + 6.2, 58.6, 59.8, 0, 0.7)
    for k in (-1, 1):
        a, b = sorted((c + k * 9.6, c + k * 12.8))
        w.block(m, 'trim', a, b, 54.2, 54.7, 0, 0.25)                             # the step's edge
        a, b = sorted((c + k * 2.9, c + k * 7.3))
        w.block(m, 'trim', a, b, 53.1, 54.0, 0, 0.6)                              # imposts
    bell_arch(m, w, c, 5.8, FA, 56.7, 52.0, (51.9, 46.2, 2.2), (48.5, 3.9, 3.9))
    side = [34.2 - 28.35, 34.2 + 28.35 - 2 * xc]                                  # the side bells' middles along the wall
    for k, q in zip((-1, 1), side):
        bell_arch(m, w, q, 4.9, FC, 47.1, 43.2, (43.1, 38.0, 1.7), (38.2, 3.6 if k > 0 else 3.4, 3.4 if k > 0 else 3.6))
    # the cornices run right across, the upper one stopping at the bell arches
    w.block(m, 'trim', -0.6, w.len + 0.6, FC - 0.8, FC, 0, 0.6)
    stops = [-0.6, side[0] - 2.45, side[0] + 2.45, side[1] - 2.45, side[1] + 2.45, w.len + 0.6]
    for a, b in zip(stops[::2], stops[1::2]):
        w.block(m, 'trim', a, b, FA - 0.8, FA, 0, 0.6)
    edge = [-0.4] + [q for d, b in DOORS for q in (d - b / 2, d + b / 2)] + [w.len + 0.4]
    for a, b in zip(edge[::2], edge[1::2]):                                       # the string course at the arches' spring
        w.block(m, 'trim', a, b, DSPRING - 0.4, DSPRING + 0.3, 0, 0.3)
    lettering(m, w, c, 37.0, 2.05)                                                # CALIFORNIA, 17.3 ft long
    w.block(m, 'dark', 34.2 + 6.6, 34.2 + 8.2, 9.8, 11.7, 0, 0.12)                # a framed notice by the north door
    entrance_wall(m)
    # the landing in front of the arches, and the flight of steps down from it (the side photo)
    top, n = DSILL, 8
    m.box('plinth', xa - 3.0, xb + 3.0, 0, top, zf - 7.0, zf)
    for i in range(n):
        m.box('plinth', xa - 3.0 - (n - i) * 0.8, xb + 3.0 + (n - i) * 0.8, 0, top * (i + 1) / (n + 1),
              zf - 7.0 - (n - i) * 1.25, zf - 7.0)


def front_belfry(m, x0, x1, z0, z1):
    """A belfry at a front corner: plain up to the upper cornice, then a narrower stage, its cornice and a stepped cap (the frontispiece;
    JWpic-000116 for the cap's steps and the plain side). campanario() makes its front's arch and mouldings."""
    m.box('stucco', x0, x1, 0, FC, z0 + DEEP, z1)
    m.box('stucco', x0, x1, FC - 0.8, FA, z0, z1)
    m.box('plinth', x0 - 0.5, x1 + 0.5, 0, FL + 0.8, z0 - 0.5, z1 + 0.5)
    for y0, y1, e in ((FC - 0.8, FC, 0.6), (FA - 0.8, FA, 0.6), (DSPRING - 0.4, DSPRING + 0.3, 0.3)):
        m.box('trim', x0 - e, x1 + e, y0, y1, z0 + 0.05, z1 + e)                  # round the sides; the front has its own
    a, b = (23.0, x1) if x0 > 0 else (x0, -20.0)
    m.box('stucco', a, b, FA, 48.5, z0, z1)
    m.box('trim', a - 0.5, b + 0.5, 48.4, 48.8, z0 - 0.5, z1 + 0.5)
    m.box('trim', a - 1.2, b + 1.2, 48.8, 50.1, z0 - 1.2, z1 + 1.2)
    xc, zc, hx, hz = (a + b) / 2, (z0 + z1) / 2, (b - a) / 2 - 1.8, (z1 - z0) / 2 - 1.8
    m.box('stucco', xc - hx, xc + hx, 50.1, 52.9, zc - hz, zc + hz)
    for i in range(4):
        e = 0.9 * i - 0.2
        m.box('trim', xc - hx + e, xc + hx - e, 52.9 + 0.5 * i, 53.4 + 0.5 * i, zc - hz + e, zc + hz - e)


def belfry(m, x0, x1, z0, z1, top=46.0, band=TB, faces=((0, -1), (1, 0), (-1, 0), (0, 1))):
    """A square belfry tower: plain shaft, a band, an open arched bell stage, a cornice and a stepped cap."""
    m.box('stucco', x0, x1, 0, top, z0, z1)
    m.box('plinth', x0 - 0.5, x1 + 0.5, 0, FL + 0.8, z0 - 0.5, z1 + 0.5)
    box_ring(m, 'trim', x0, x1, z0, z1, band, band + 0.8, 0.5)
    box_ring(m, 'trim', x0, x1, z0, z1, top, top + 1.2, 0.9)
    box_ring(m, 'stucco', x0, x1, z0, z1, top + 1.2, top + 3.0, -0.8)
    box_ring(m, 'trim', x0, x1, z0, z1, top + 3.0, top + 3.6, -0.4)
    box_ring(m, 'stucco', x0, x1, z0, z1, top + 3.6, top + 5.4, -2.6)
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    m.cyl('trim', (xc, top + 5.4, zc), (xc, top + 7.0, zc), 0.6, seg=6, cap='trim')
    for c in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)):                           # corner finials
        m.cyl('trim', (c[0], top + 1.2, c[1]), (c[0], top + 3.4, c[1]), 0.5, seg=6, cap='trim')
    hx, hz = (x1 - x0) / 2, (z1 - z0) / 2
    for ax, az in faces:
        if ax:
            w = Wall((xc + ax * hx, zc - ax * hz), (xc + ax * hx, zc + ax * hz), (ax, 0))
        else:
            w = Wall((xc + az * hx, zc + az * hz), (xc - az * hx, zc + az * hz), (0, az))
        arched(m, w, w.len / 2, band + 2.5, top - 5.0, min(5.0, w.len * 0.4), 'trim', 0.05)
        arched(m, w, w.len / 2, band + 3.0, top - 5.0, min(4.2, w.len * 0.34), 'dark', 0.1)
        bell(m, w, w.len / 2, top - 4.5)
        if band > 20:
            rect(m, w, w.len / 2, band - 9.0, band - 3.5, 2.8, 'trim', 0.05)
            rect(m, w, w.len / 2, band - 8.6, band - 3.9, 2.2, 'glass', 0.1)


def big_tower(m):
    """The north-east bell tower (AWC2813): square shaft with windows, a band, the bell stage with one arch a face,
    a cornice with corner pinnacles, an octagonal drum with pinnacles, the dome and its lantern."""
    x0, x1, z0, z1 = TOWER_BOXES[2]
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    m.box('stucco', x0, x1, 0, TT, z0, z1)
    m.box('plinth', x0 - 0.5, x1 + 0.5, 0, FL + 0.8, z0 - 0.5, z1 + 0.5)
    box_ring(m, 'trim', x0, x1, z0, z1, TB, TB + 1.0, 0.6)
    box_ring(m, 'trim', x0, x1, z0, z1, TT, TT + 1.4, 1.2)
    hx, hz = (x1 - x0) / 2, (z1 - z0) / 2
    for ax, az in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        if ax:
            w = Wall((xc + ax * hx, zc - ax * hz), (xc + ax * hx, zc + ax * hz), (ax, 0))
        else:
            w = Wall((xc + az * hx, zc + az * hz), (xc - az * hx, zc + az * hz), (0, az))
        arched(m, w, w.len / 2, TB + 3.0, TT - 6.0, 6.0, 'trim', 0.05)
        arched(m, w, w.len / 2, TB + 3.5, TT - 6.0, 5.0, 'dark', 0.1)
        bell(m, w, w.len / 2, TT - 5.5)
        sash(m, w, w.len / 2, 23.0, 29.4, 3.9)                                     # AWC2813: the upper one close under the band
        q = w.len / 2
        w.panel(m, 'glass', [(q - 3.2, 9.7), (q + 3.2, 9.7), (q + 3.2, 14.6), (q + 1.6, 15.3), (q, 15.5), (q - 1.6, 15.3), (q - 3.2, 14.6)], 0.06)
        w.block(m, 'trim', q - 3.5, q + 3.5, 9.3, 9.7, 0, 0.35)
    for c in ((x0, z0), (x0, z1), (x1, z0), (x1, z1)):                           # corner pinnacles
        m.cyl('trim', (c[0], TT + 1.4, c[1]), (c[0], TT + 4.5, c[1]), 0.8, seg=6, cap='trim')
        m.cyl('trim', (c[0], TT + 4.5, c[1]), (c[0], TT + 6.5, c[1]), 0.35, seg=6, cap='trim')
    drum = octagon(xc, zc, 8.0)
    prism(m, 'stucco', drum, TT + 1.4, 56.0)
    prism(m, 'trim', octagon(xc, zc, 8.8), 56.0, 57.2)
    for x, z in drum:
        m.cyl('trim', (x, 57.2, z), (x, 59.5, z), 0.45, seg=6, cap='trim')
    dome(m, 'dome', xc, zc, 8.0, 57.2, TDB - 2.5, n=24)
    m.cyl('trim', (xc, TDB - 2.8, zc), (xc, TDB - 0.6, zc), 1.0, seg=8, cap='trim')
    dome(m, 'dome', xc, zc, 1.3, TDB - 0.6, TDB + 0.6, n=8, rings=3)
    m.cyl('trim', (xc, TDB + 0.6, zc), (xc, TDB + 3.0, zc), 0.25, seg=6, cap='trim')


def flats(cx, cz, w):
    """An octagon w feet across its flats, a flat to each side of the building."""
    return octagon(cx, cz, w / 2 / math.cos(math.pi / 8))


def octagon_tower(m):
    """The south arm's south-east tower, after Mission San Luis Rey: a plain square base, two octagonal bell stages, a
    smooth dome and a small square lantern. Measured from the frontispiece of the California commission's Final Report
    (1906), its camera solved on the front and the north-east tower. It shows arches on the east side and none on the north;
    the south (the mission's front) is assumed like the east, and the west plain."""
    x0, x1, z0, z1 = TOWER_BOXES[4]
    xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
    m.box('stucco', x0, x1, 0, 40.4, z0, z1)
    m.box('plinth', x0 - 0.5, x1 + 0.5, 0, FL + 0.8, z0 - 0.5, z1 + 0.5)
    box_ring(m, 'trim', x0, x1, z0, z1, 40.4, 41.8, 1.1)
    # each stage: across the flats, foot, top; its cornice; the arches' width, sill and crown
    for w8, y0, y1, wc, yc, aw, sill, crown in ((20.3, 41.8, 52.8, 22.6, 53.9, 4.4, 42.2, 50.1),
                                                (17.8, 53.9, 62.8, 20.2, 63.9, 3.5, 55.2, 61.6)):
        sh = flats(xc, zc, w8)
        prism(m, 'stucco', sh, y0, y1)
        face(m, 'trim', [(x, y1, z) for x, z in flats(xc, zc, wc)], (0, -1, 0))
        prism(m, 'trim', flats(xc, zc, wc), y1, yc)
        for k in range(8):
            a, b = sh[k], sh[(k + 1) % 8]
            n = ((a[0] + b[0]) / 2 - xc, (a[1] + b[1]) / 2 - zc)
            w = Wall(a, b, n)
            if n[1] < -1 and abs(n[0]) < 0.1 or n[0] > 1 and abs(n[1]) < 0.1:    # an open arch, east and south, a beam across it
                sp = crown - aw / 2
                arched(m, w, w.len / 2, sill, sp, aw, 'dark', 0.08)
                w.block(m, 'wood', w.len / 2 - aw / 2, w.len / 2 + aw / 2, sp - 0.7, sp - 0.1, 0.05, 0.2)
                if y0 < 50:
                    bell(m, w, w.len / 2, sp - 0.6)
            elif y0 < 50 and n[0] < -1 and abs(n[1]) < 0.1:                      # north, a small square opening over the arm's roof
                rect(m, w, w.len / 2, 42.2, 46.6, 3.4, 'dark', 0.08)
    ring = [(xc + 8.8 * math.cos(t), zc + 8.8 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    prism(m, 'dome', ring, 63.9, 65.2, cap=False)
    dome(m, 'dome', xc, zc, 8.8, 65.2, TDO, n=24)
    h = 1.7                                                                      # the lantern, an arched light a side
    m.box('dome', xc - h, xc + h, TDO - 1.0, 77.1, zc - h, zc + h)
    box_ring(m, 'trim', xc - h, xc + h, zc - h, zc + h, 77.1, 77.7, 0.5)
    dome(m, 'dome', xc, zc, h, 77.7, 80.0, n=12, rings=4)
    for ax, az in ((0, -1), (1, 0), (-1, 0), (0, 1)):
        w = Wall((xc + ax * h + az * h, zc + az * h - ax * h), (xc + ax * h - az * h, zc + az * h + ax * h), (ax, az))
        arched(m, w, h, 73.9, 76.0, 0.9, 'dark', 0.05)


def portal(m, xf, z0, z1, sx):
    """An arm-end portal (AWC2813): a carved arched doorway in a frontispiece whose curved Mission gable rises over
    the eaves. xf: the end face; sx: +1 the face looks south, -1 north."""
    zc = (z0 + z1) / 2
    hw = (z1 - z0) / 2
    xa, xb = sorted((xf, xf + sx * 2.5))
    m.box('stucco', xa, xb, 0, EAVE, z0, z1)
    prof = [(-hw, EAVE)]
    for t in np.linspace(0, 1, 9):
        prof.append((-hw + (hw - 3.0) * t, EAVE + 2.0 + 9.0 * math.sin(t * math.pi / 2) ** 1.5))
    prof += [(-3.0, EAVE + 12.5), (0, EAVE + 13.5)]
    full = dedupe(prof + [(-z, y) for z, y in reversed(prof[:-1])])
    xo = xf + sx * 2.5
    face(m, 'stucco', [(xo, y, zc + z) for z, y in full], (sx, 0, 0))
    face(m, 'stucco', [(xf, y, zc + z) for z, y in full], (-sx, 0, 0))
    for (za, ya), (zb, yb) in zip(full, full[1:]):
        face(m, 'trim', [(xf, ya, zc + za), (xo, ya, zc + za), (xo, yb, zc + zb), (xf, yb, zc + zb)], (0, 1, (za + zb) / 2))
    w = Wall((xo, zc + sx * hw), (xo, zc - sx * hw), (sx, 0))
    arched(m, w, hw, 0.5, EAVE + 4.0, 2 * hw - 5.0, 'trim', 0.05)               # the carved surround
    arched(m, w, hw, FL, EAVE - 2.0, 2 * hw - 9.0, 'plinth', 0.1)
    arched(m, w, hw, FL, 13.0, 6.0, 'door', 0.15)
    arched(m, w, hw, 18.0, 26.0, 5.0, 'glass', 0.15)
    w.block(m, 'trim', hw - 4.0, hw + 4.0, 17.2, 17.9, 0, 0.8)                       # the ledge, clear of the arch and the lamp's bracket
    lettering(m, w, hw, EAVE - 2.0, 1.2, mat='dark', d=0.1, depth=0.12, arc=4.9)  # the name in dark letters round the arch (JWpic-000116; south arm assumed the same)
    for i in range(5):
        w.block(m, 'plinth', hw - 5.0 - i * 0.5, hw + 5.0 + i * 0.5, FL * (4 - i) / 5, FL * (5 - i) / 5, 0, 1.2 + i * 1.2)


def porch(m):
    """The west end (AWC2815): a closed lower storey with the arched door between engaged columns, the name and a lamp; on it an open
    balcony with a dark railing, under the big gable, whose wall stands back at the core's end. Widths scaled from the photo
    between the outer columns; heights squeezed to the model's storeys, by eye."""
    x0, x1, z0, z1 = PORCH
    xc = (x0 + x1) / 2
    for a, b, n in (((x0, z1), (x1, z1), (0, 1)), ((x0, 97.0), (x0, z1), (-1, 0)), ((x1, z0), (x1, z1), (1, 0))):
        w = Wall(a, b, n)
        w.panel(m, 'stucco', [(0, 0), (w.len, 0), (w.len, 16.0), (0, 16.0)], 0)
        w.block(m, 'plinth', 0, w.len, 0, FL + 0.8, 0, 0.5)
    w = Wall((x0, z1), (x1, z1), (0, 1))
    c = w.len / 2
    arched(m, w, c, FL, 10.4, 7.6, 'plinth', 0.55)                                 # the recess, drawn flat
    rect(m, w, c, FL, 10.0, 6.8, 'dark', 0.6)
    w.block(m, 'trim', c - 7.0, c - 3.8, 10.0, 10.5, 0, 0.3); w.block(m, 'trim', c + 3.8, c + 7.0, 10.0, 10.5, 0, 0.3)
    w.block(m, 'trim', c - 3.4, c + 3.4, 10.0, 10.5, 0, 0.7)
    lettering(m, w, c, 14.5, 1.2)
    for s in (-17.0, -10.8, 10.8, 17.0):
        m.cyl('trim', w.P(c + s, FL + 0.8, 0.5), w.P(c + s, 15.2, 0.5), 0.9, seg=10, cap=None)
        w.block(m, 'trim', c + s - 1.2, c + s + 1.2, 15.2, 16.0, 0, 1.6)
    for i in range(5):
        w.block(m, 'plinth', c - 5.0 - i * 0.5, c + 5.0 + i * 0.5, FL * (4 - i) / 5, FL * (5 - i) / 5, 0, 1.2 + i * 1.2)
    # the balcony, a little wider than the wall beyond the side wings' roofs
    e, zi = 1.7, 98.7
    m.box('door', x0, x1, 16.0, 17.0, z0, zi)
    m.box('door', x0 - e, x1 + e, 16.0, 17.0, zi, z1 + e)
    for a, b, n in (((x0 - e, z1 + e), (x1 + e, z1 + e), (0, 1)), ((x0 - e, zi), (x0 - e, z1 + e), (-1, 0)), ((x1 + e, zi), (x1 + e, z1 + e), (1, 0))):
        r = Wall(a, b, n)
        r.block(m, 'door', 0, r.len, 19.8, 20.2, -0.4, 0)
        for s in np.arange(0.4, r.len, 1.0):
            r.block(m, 'door', s - 0.2, s + 0.2, 17.0, 19.8, -0.3, -0.1)
    # the wall behind it, its columns stepping down to the sides
    w = Wall((x0, z0), (x1, z0), (0, 1))
    rect(m, w, c, 17.0, 24.5, 3.8, 'dark', 0.1)
    for k in (-1, 1):
        arched(m, w, c + k * 7.4, 19.5, 23.5, 3.8, 'trim', 0.05)
        arched(m, w, c + k * 7.4, 20.0, 23.5, 3.0, 'glass', 0.1)
        for s, y in ((4.7, 29.0), (10.4, 25.5), (15.7, 23.0)):
            m.cyl('trim', w.P(c + k * s, 17.0, 0.4), w.P(c + k * s, y, 0.4), 0.8, seg=10, cap=None)
            w.block(m, 'trim', c + k * s - 1.1, c + k * s + 1.1, y, y + 0.8, 0, 1.4)


def balcony(m, w, y=22.9):
    """The dark wooden balcony on the north arm's courtyard side, from the crossing to the tower, on slanting struts, with its three
    doors (JWpic-000116; heights from the frontispiece). A photo from before the opening, AWC2813, has it still painted pale."""
    L = w.len
    w.block(m, 'door', 0, L, y - 1.1, y, 0, 4.5)
    w.block(m, 'door', 0, L, y + 2.7, y + 3.0, 4.1, 4.5)
    w.block(m, 'door', 0, L, y + 0.2, y + 0.4, 4.2, 4.4)
    for s in np.arange(0.4, L, 0.8):
        w.block(m, 'door', s - 0.14, s + 0.14, y, y + 2.7, 4.2, 4.4)
    for d in (1.2, 14.4, 28.0):                                                # struts between the half-round windows
        s = L - d
        for k in range(8):
            t0, t1 = k / 8, (k + 1) / 8
            w.block(m, 'door', s - 0.35, s + 0.35, y - 6.6 + 5.5 * t0, y - 6.6 + 5.5 * t1 + 0.35, max(0, 3.9 * t0 - 0.35), 3.9 * t1 + 0.1)
    for d in (3.0, 7.7, 14.3):                                                 # doors, from the crossing
        rect(m, w, L - d, y, 31.0, 3.5, 'trim', 0.05)
        rect(m, w, L - d, y, 30.8, 2.9, 'dark', 0.08)


def ground(m):
    face(m, 'ground', [(-140, -0.05, -140), (140, -0.05, -140), (140, -0.05, 140), (-140, -0.05, 140)], (0, 1, 0))


def build():
    m = Mesh(MATS)
    ground(m)
    walls(m)
    roofs(m)
    centre_block(m)
    campanario(m)
    for b in TOWER_BOXES[:2]:
        front_belfry(m, *b)
    belfry(m, *TOWER_BOXES[3], top=44.0, band=29.0)
    big_tower(m)
    octagon_tower(m)
    for p in PORTALS:
        portal(m, *p)
    porch(m)
    for w, c, at in side_doors():
        lamp(m, w, c, at)
    balcony(m, Wall((-77.1, -41.0), (-45.8, -41.0), (0, -1)))
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'california.glb', 0.0, 'CaliforniaBuilding1905', 'california-model/build_california.py')
    print(f'california.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    fid, name, san = place.sanborn(154)
    g = Polygon([plan.to_world(x, z) for x, z in plan.outline()])
    oe, on = plan.ORIGIN
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(oe, 3), 'origin_n': round(on, 3),
          'origin_note': 'GLB origin = model (x 0, z 0) at grade (the Sanborn footprint centroid)',
          'rotation_ccw_deg': 270.0, 'plan_top_bearing_deg': 90.0,
          'glb_axes': 'GLB +X = model X (south), +Y up, +Z = model Z (west). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                  'iou': round(g.intersection(san).area / g.union(san).area, 4),
                  'hausdorff_ft': round(g.exterior.hausdorff_distance(san.exterior), 1),
                  'note': 'read from the Sanborn, lightly squared, not fitted',
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(g.area)},
          'grade_ft': GRADE, 'grade_note': 'the fair model ground on the Sanborn block (portland-base fair_model model_info.json)'}
    # gravel from the stairs to the walks (JWpic-000116, UO b228 00878): the front opening, the walk along the stair's foot behind two planted
    # islands (its south half mirrored), and the south door's walk (assumed)
    pl['path_polygons_2913'] = [[(7636196, 689640), (7636200, 689645), (7636207, 689637), (7636207, 689694), (7636200, 689686), (7636196, 689691)],
                                [(7636184, 689600), (7636195, 689600), (7636196.5, 689640), (7636196.5, 689691), (7636196, 689772), (7636186.5, 689772), (7636184, 689704), (7636184, 689600)],
                                [(7636074, 689572), (7636084, 689572), (7636085, 689548), (7636089, 689538), (7636069, 689538), (7636073, 689548)]]
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_id': 154},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}}]},
              open(out / 'california_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

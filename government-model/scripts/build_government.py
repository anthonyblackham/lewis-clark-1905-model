"""Parametric model of the 1905 U.S. Government group, fair-time state: the Government Building (twin lantern
towers, five-arch arcade, one broad gable roof, a ribbed half-dome on an apse at each end), the two curved
peristyles, and the Alaska & Philippines and Fisheries pavilions.

Plan: scripts/plan.py (the June 1905 Sanborn, sheet 2 inset, symmetrised). Heights: data/fitted_dims.json and the
probes in scripts/camera_match.py (Portland Archives A2004-002.8159, OSU lantern slide 49-3, UO PH037 b225 00127).
Writes ../out/government.glb, ../out/placement.json and ../out/government_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the main building from its middle (north-east +), Z from its back wall toward
the court (south-east +), Y up from grade. GLB in metres, centred on (0, FRONT/2) at grade, -Z = north-west.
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

FD = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
UC, L, F = plan.UC, plan.L, plan.FRONT
END, FE = plan.END, plan.FRONT_END
TB = FD['TB']                 # 173.7 towers: ledge at the top of the shaft
TU = 203.0                    # towers: upper cornice of the belfry stage (A2004-002.8159 probe 202.8)
TT = FD['TT']                 # 248.7 towers: top of the lantern dome
TWH = plan.TOWER_W / 2
CORN = FD['CORN']             # 66.9 front cornice over the arcade
EAVE = 91.0                   # main roof eaves front and back (A2004-002.8159 probe 90.8)
RIDGE = 141.0                 # main ridge (fit GE 139.2 for the end-gable apex trim; probes 138-143)
RIDGE_W = 124.0               # ridge over the middle of the building
OV = 3.0
QF_Y, QF_R = 148.0, 5.5       # the towers' quatrefoils
APSE_C, APSE_R = plan.APSE
APSE_TOP = 55.0               # apse wall cornice (OSU 49-3)
DT = FD['DT']                 # 104.5 end domes: top (A2004-002.8159 probe 105.8)
PER_TOP = 31.0                # peristyles: top of the balustrade (b225 00127 probe 30.9; Sanborn 30)
PE = FD['PE']                 # 32.6 pavilions: 1.5-storey wing, eave
PRIDGE = 60.0                 # pavilions: ridge (b225 00127 probe 60.0)
PEG = FD['PEG']               # 62.1 pavilions: the wing's curved outer end gable
BE = FD['BE']                 # 39.2 pavilions: 2-storey inner block, eave (b225 00127)
BRIDGE = 72.0                 # pavilions: the block's roof ridge, just under its gable heads, well above the wing (Fisheries hill view, author 2026-12-14)
SHOULDER = 47.0               # pavilions: the block gables' low shoulders under tiled hoods (Fisheries view, about 46-49)
PFG = FD['PFG']               # 76.5 pavilions: the block's curved gables on the court and lake faces (OSU 49-3, b225 00127)
GRADE = 27.0                  # fair model ground on the group's blocks (26.0-28.0, 1896 city datum)

MATS = {
    'stucco':  ([0.90, 0.89, 0.85, 1], 0.9),
    'plinth':  ([0.76, 0.74, 0.70, 1], 0.9),
    'trim':    ([0.96, 0.95, 0.92, 1], 0.8),
    'roof':    ([0.66, 0.24, 0.14, 1], 0.8),    # red tile roofs (colour panorama, author 2026-12-14)
    'dome':    ([0.27, 0.28, 0.30, 1], 0.6),    # end domes: dark in every photo (colour not seen)
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'sky':     ([0.42, 0.48, 0.46, 1], 0.3),    # glazed band along the ridge (grey-green in the colour panorama)
    'dark':    ([0.16, 0.15, 0.14, 1], 0.9),    # open arcades in shadow
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'floor':   ([0.58, 0.48, 0.36, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


def X(u):
    return u - UC


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts, two_sided=two)


def box_uw(m, mat, u0, u1, y0, y1, w0, w1):
    m.box(mat, X(u0), X(u1), y0, y1, w0, w1)


def extrude(m, mat, uw, y0, y1, top=None):
    """Vertical walls round a plan polygon (u, w) from y0 to y1, and an optional top cap."""
    p = [(X(u), w) for u, w in uw]
    s = 1 if signed_area(p) > 0 else -1
    for i in range(len(p)):
        (x0, z0), (x1, z1) = p[i], p[(i + 1) % len(p)]
        n = np.array([s * (z1 - z0), 0, -s * (x1 - x0)])     # outward for a CCW (x, z) polygon
        face(m, mat, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], n)
    if top:
        face(m, top, [(x, y1, z) for x, z in p], (0, 1, 0))


class Wall:
    """A vertical wall face from (u0, w0) to (u1, w1) with outward normal n (in u, w)."""
    def __init__(self, a, b, n):
        self.a = np.array([X(a[0]), a[1]], float); self.b = np.array([X(b[0]), b[1]], float)
        self.len = float(np.linalg.norm(self.b - self.a)); self.t = (self.b - self.a) / self.len
        self.n = np.array(n, float)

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


def arch_pts(sc, half, spring, n=12):
    return [(sc + half * math.cos(t), spring + half * math.sin(t)) for t in np.linspace(0, math.pi, n)]


def arched(m, wall, sc, sill, top, w, mat='glass', d=0.06):
    h = w / 2
    wall.panel(m, mat, [(sc - h, sill), (sc + h, sill)] + arch_pts(sc, h, top - h)[1:-1], d)


def rect(m, wall, sc, y0, y1, w, mat='glass', d=0.06):
    wall.panel(m, mat, [(sc - w / 2, y0), (sc + w / 2, y0), (sc + w / 2, y1), (sc - w / 2, y1)], d)


def roundel(m, wall, sc, y, r, mat='glass', d=0.06):
    wall.panel(m, mat, [(sc + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], d + 0.03)
    wall.panel(m, 'trim', [(sc + (r + 1.2) * math.cos(t), y + (r + 1.2) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], d)


def diamond(m, wall, sc, y, r):
    wall.panel(m, 'trim', [(sc, y - r - 1.5), (sc + r + 1.5, y), (sc, y + r + 1.5), (sc - r - 1.5, y)], 0.04)
    wall.panel(m, 'glass', [(sc, y - r), (sc + r, y), (sc, y + r), (sc - r, y)], 0.08)


def pyramid(m, mat, cx, cz, half, y0, apex):
    c = [(cx - half, y0, cz - half), (cx + half, y0, cz - half), (cx + half, y0, cz + half), (cx - half, y0, cz + half)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        mid = np.array([(a[0] + b[0]) / 2 - cx, 0.5, (a[2] + b[2]) / 2 - cz])
        face(m, mat, [a, b, (cx, apex, cz)], mid, two=True)


def dome(m, mat, cx, cz, r, y0, top, a0, a1, n=16, rings=8, rib_mat=None, ribs=0):
    """Part of a dome of revolution (ellipsoidal to reach top) over the azimuths a0..a1 (radians, in the x-z plane)."""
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
            mid = np.mean(np.array(q), 0)
            face(m, mat, q, mid - np.array([cx, y0, cz]))
    if rib_mat and ribs:
        for a in np.linspace(a0, a1, ribs + 1)[1:-1]:
            for j in range(rings - 1):
                p0 = (cx + (r + 0.3) * math.cos(el[j]) * math.cos(a), y0 + (hgt + 0.3) * math.sin(el[j]), cz + (r + 0.3) * math.cos(el[j]) * math.sin(a))
                p1 = (cx + (r + 0.3) * math.cos(el[j + 1]) * math.cos(a), y0 + (hgt + 0.3) * math.sin(el[j + 1]), cz + (r + 0.3) * math.cos(el[j + 1]) * math.sin(a))
                m.cyl(rib_mat, p0, p1, 0.9, seg=5, cap=None)


def mission(e, t, h, r):
    """Profile (s, y) of a curved Mission gable over half-width h from eave e to top t with a round head of radius r,
    as in the construction views (b225 00765, Z01557): straight sides, a small stepped shoulder, a cove sweeping up
    to the round head. Built as the left half to the crown and mirrored, so it is exactly symmetrical."""
    step = min(3.0, h * 0.1)
    c0 = e + 6.0                       # top of the shoulder
    left = [(-h, 0.0), (-h, c0), (-h + step, c0), (-h + step, c0 + 2.0)]
    y0, y1 = c0 + 2.0, t - r
    for k in range(1, 10):
        q = k / 9
        left.append((-h + step + (h - step - r) * q, y0 + (y1 - y0) * (1 - math.sqrt(max(0.0, 1 - q * q)))))
    for k in range(1, 9):
        a = math.pi - (math.pi / 2) * k / 8
        left.append((r * math.cos(a), y1 + r * math.sin(a)))
    right = [(-x, y) for x, y in reversed(left[:-1])]
    return left + right


def scroll_gable(es, t, h, r):
    """The pavilion blocks' court and lake gables (Fisheries view, author 2026-12-14): from the full width at es a
    convex scroll rises to a neck, then a cove sweeps up to a round head of radius r; symmetrical."""
    xn, yn = -0.6 * h, es + 9.0
    left = [(-h, 0.0), (-h, es)]
    for k in range(1, 8):
        q = (math.pi / 2) * k / 7
        left.append((-h + (xn + h) * (1 - math.cos(q)), es + (yn - es) * math.sin(q)))
    y1 = t - r
    for k in range(1, 10):                                 # cove up to the head
        q = k / 9
        left.append((xn + (-r - xn) * q, yn + (y1 - yn) * (1 - math.sqrt(max(0.0, 1 - q * q)))))
    for k in range(1, 9):
        a = math.pi - (math.pi / 2) * k / 8
        left.append((r * math.cos(a), y1 + r * math.sin(a)))
    right = [(-x, y) for x, y in reversed(left[:-1])]
    return left + right


def end_gable(e, t, h):
    """The wings' outer end gables (Fisheries close view, author 2026-12-14): straight sides to the eave, a small
    curl at each corner, a convex sweep up to a ledge, then a small flat-topped crest; symmetrical."""
    yc, ys = e + 11.0, t - 8.5               # top of the corner curls; the crest ledge (photo ratios to the width)
    cw = 0.11 * 2 * h                        # crest half-width
    left = [(-h, 0.0), (-h, e)]
    for k in range(1, 6):                    # corner curl
        a = (math.pi / 2) * k / 5
        left.append((-h + 3.0 * (1 - math.cos(a)), e + (yc - e) * math.sin(a)))
    for k in range(1, 9):                    # convex sweep to the ledge
        q = k / 8
        left.append((-h + 3.0 + (-cw - 1.5 - (-h + 3.0)) * q, yc + (ys - yc) * math.sin(q * math.pi / 2)))
    left += [(-cw, ys), (-cw, ys + 1.2)]     # a small step, then the crest's swelling sides and flat top
    for k in range(1, 8):
        a = (math.pi / 2) * k / 7
        left.append((-cw * math.cos(a) ** 0.45, ys + 1.2 + (t - ys - 1.2) * math.sin(a) ** 0.7))
    right = [(-x, y) for x, y in reversed(left[:-1])]
    return left + right


def seg_window(m, wall, sc, sill, spring, top, w, d):
    """A tall window with a segmental head, its hood moulding, mullions, a transom and a sill."""
    hw, sg = w / 2, top - spring
    R = (hw * hw + sg * sg) / (2 * sg)
    def head(off, n=10):
        a0 = math.asin(min(1.0, (hw + off) / (R + off)))
        return [(sc + (R + off) * math.sin(a), top - R + (R + off) * math.cos(a)) for a in np.linspace(a0, -a0, n)]
    wall.panel(m, 'glass', [(sc - hw, sill), (sc + hw, sill)] + head(0)[::-1][::-1], d + 0.05)
    hood = head(1.6) + head(0.4)[::-1]
    wall.panel(m, 'trim', hood, d + 0.1)
    for k in (-1, 1):
        wall.panel(m, 'trim', [(sc + k * hw / 3 - 0.35, sill), (sc + k * hw / 3 + 0.35, sill), (sc + k * hw / 3 + 0.35, top - 0.5), (sc + k * hw / 3 - 0.35, top - 0.5)], d + 0.1)
    wall.panel(m, 'trim', [(sc - hw, sill + 0.62 * (spring - sill)), (sc + hw, sill + 0.62 * (spring - sill)), (sc + hw, sill + 0.62 * (spring - sill) + 0.6), (sc - hw, sill + 0.62 * (spring - sill) + 0.6)], d + 0.1)
    wall.block(m, 'trim', sc - hw - 2.5, sc + hw + 2.5, sill - 1.2, sill, 0, d + 1.0)


def quatrefoil(m, wall, sc, y, r, d):
    from shapely.geometry import Point
    from shapely.ops import unary_union
    q = unary_union([Point(sc + dx * r * 0.62, y + dy * r * 0.62).buffer(r * 0.55, 8) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))])
    wall.panel(m, 'trim', list(q.buffer(1.1, 8).exterior.coords)[:-1], d)
    wall.panel(m, 'glass', list(q.exterior.coords)[:-1], d + 0.05)


def slab(m, wall, prof, d0, d1, mat):
    """Extrude a profile (s, y) on a wall face (s measured from the wall's middle) between depths d0 and d1."""
    mid = wall.len / 2
    pts = [(mid + s_, y) for s_, y in prof]
    if signed_area(pts) < 0:
        pts = pts[::-1]
    face(m, mat, [wall.P(s_, y, d1) for s_, y in pts], wall.out3())
    face(m, mat, [wall.P(s_, y, d0) for s_, y in pts], -wall.out3())
    t3 = np.array([wall.t[0], 0, wall.t[1]])
    for i in range(len(pts)):
        (sa, ya), (sb, yb) = pts[i], pts[(i + 1) % len(pts)]
        n2 = np.array([yb - ya, -(sb - sa)])          # outward for a CCW (s, y) polygon
        n3 = t3 * n2[0] + np.array([0, 1, 0]) * n2[1]
        face(m, mat, [wall.P(sa, ya, d0), wall.P(sb, yb, d0), wall.P(sb, yb, d1), wall.P(sa, ya, d1)], n3)


def gable_front(m, wall, e, t, r, mat='stucco', T=1.6, prof=None, cornice=True):
    """A robust curved gable facade over the whole of a wall face: the parapet slab from the ground (so the face
    reads as one piece), a coping rim round its curved top, and the cornice carried across at the eave."""
    from shapely.geometry import Polygon, box
    h = wall.len / 2
    prof = prof or mission(e, t, h, r)
    slab(m, wall, prof, 0.0, T, mat)
    P0 = Polygon(prof)                                      # a moulded coping along the whole curved top, standing proud of the face
    rim = P0.buffer(1.0, join_style=2).difference(P0.buffer(-1.3, join_style=2)).intersection(box(-h - 2, e + 1.0, h + 2, t + 3))
    for g in getattr(rim, 'geoms', [rim]):
        if g.geom_type == 'Polygon' and g.area > 1:
            slab(m, wall, list(g.simplify(0.05).exterior.coords)[:-1], -0.8, T + 1.5, 'trim')
    if cornice:
        wall.block(m, 'trim', -1.2, wall.len + 1.2, e - 3.0, e, 0, T + 1.4)
    return T


# ---------------------------------------------------------------- main building

def body_uw():
    """The main footprint without the apses (the end walls run straight across them)."""
    return [p for p in plan.main_uw() if END - 0.01 <= p[0] <= L - END + 0.01]


def main_building(m):
    extrude(m, 'stucco', body_uw(), 0, EAVE)
    box_uw(m, 'plinth', END - 0.6, L - END + 0.6, 0, 4.0, plan.BACK_MID - 0.6, F + 0.6)
    # one broad gable roof over the whole width, ridge along the building
    k = (RIDGE - EAVE) / RIDGE_W
    u0, u1 = END - OV, L - END + OV
    for w_e, sz in ((plan.BACK - OV, -1), (F + OV, 1)):
        ye = EAVE - k * OV
        face(m, 'roof', [(X(u0), ye, w_e), (X(u1), ye, w_e), (X(u1), RIDGE, RIDGE_W), (X(u0), RIDGE, RIDGE_W)], (0, 1, sz), two=True)
        # glazed band along the ridge between the towers, a third of the way down each slope (colour panorama)
        a, b = RIDGE_W + sz * 0.5, RIDGE_W + sz * 44
        ya, yb = RIDGE - k * 0.5 + 0.25, RIDGE - k * 44 + 0.25
        c0, c1 = plan.TOWER_C + TWH, L - plan.TOWER_C - TWH
        face(m, 'sky', [(X(c0), ya, a), (X(c1), ya, a), (X(c1), yb, b), (X(c0), yb, b)], (0, 1, sz))
    # the ridge's raised middle: its bulb line stops short of the towers and steps down (JWpic-000136, 2022654029)
    box_uw(m, 'sky', plan.TOWER_C + TWH + 27, L - plan.TOWER_C - TWH - 27, RIDGE - 3, RIDGE + 4.5, RIDGE_W - 5, RIDGE_W + 5)
    # end walls rise as pediments: gable wall, raking cornices, the horizontal cornice
    for ue, sx in ((END, -1), (L - END, 1)):
        x = X(ue)
        face(m, 'stucco', [(x, EAVE, plan.BACK), (x, EAVE, F), (x, RIDGE, RIDGE_W)], (sx, 0, 0))
        for w0, w1, y0, y1 in ((plan.BACK - OV, RIDGE_W, EAVE - k * OV, RIDGE), (F + OV, RIDGE_W, EAVE - k * OV, RIDGE)):
            q = [(x + sx * 2.0, y0, w0), (x + sx * 2.0, y1, w1), (x + sx * 2.0, y1 + 2.5, w1), (x + sx * 2.0, y0 + 2.5, w0)]
            face(m, 'trim', q, (sx, 0, 0))
            face(m, 'trim', [(x, y0 + 2.5, w0), (x + sx * 2.0, y0 + 2.5, w0), (x + sx * 2.0, y1 + 2.5, w1), (x, y1 + 2.5, w1)], (0, 1, 0), two=True)
        m.box('trim', x, x + sx * 2.0, EAVE - 3.0, EAVE, plan.BACK - 1, F + 1)
        lunette = Wall((ue, F if sx < 0 else plan.BACK), (ue, plan.BACK if sx < 0 else F), (sx, 0))
        c = RIDGE_W if sx < 0 else F - RIDGE_W
        arched(m, lunette, c if sx < 0 else F - RIDGE_W, EAVE + 2, EAVE + 26, 34)
        m.cyl('pole', (x, RIDGE, RIDGE_W), (x, RIDGE + 24, RIDGE_W), 0.25, seg=6, cap='pole')
    # front: cornice over the arcade, attic windows, dormers on the roof
    front = Wall((FE, F), (L - FE, F), (0, 1))
    front.block(m, 'trim', -1, front.len + 1, CORN - 3, CORN, 0, 1.6)
    ts0, ts1 = plan.TOWER_C - TWH - FE, plan.TOWER_C + TWH - FE          # the towers stand in front of the main eave (JWpic-000136)
    for s0, s1 in ((-1, ts0), (ts1, front.len - ts1), (front.len - ts0, front.len + 1)):
        front.block(m, 'trim', s0, s1, EAVE - 2.5, EAVE, 0, 2.2)
    for s in np.arange(10, front.len - 5, 18.5):
        u = FE + s
        if abs(u - plan.TOWER_C) < TWH + 4 or abs(u - (L - plan.TOWER_C)) < TWH + 4:
            continue
        rect(m, front, s, CORN + 6, CORN + 16, 7)
        ye = EAVE + k * 6
        box_uw(m, 'trim', u - 3, u + 3, EAVE, ye + 6, F - 8, F - 2)
        pyramid(m, 'trim', X(u), F - 5, 3.6, ye + 6, ye + 10)
    # the five-arch arcade between the towers, arched doors and windows outside them
    a0, a1 = plan.TOWER_C + TWH, L - plan.TOWER_C - TWH
    bay = (a1 - a0) / 5
    for i in range(5):
        s = a0 + bay * (i + 0.5) - FE
        arched(m, front, s, 0, 46, 27, 'dark')
        front.block(m, 'trim', s - bay / 2 + 1, s - bay / 2 + 5, 0, CORN - 3, 0, 2.5)
        front.block(m, 'trim', s + bay / 2 - 5, s + bay / 2 - 1, 0, CORN - 3, 0, 2.5)
    for u in (FE + 9.5, L - FE - 9.5):
        arched(m, front, u - FE, 0, 24, 10, 'door')
        arched(m, front, u - FE, 34, 56, 9)
    # back and ends: two storeys of arched windows
    back = Wall((plan.BLK[1], plan.BACK_MID), (L - plan.BLK[1], plan.BACK_MID), (0, -1))
    for s in np.arange(9, back.len - 4, 18.0):
        arched(m, back, s, 10, 34, 10)
        arched(m, back, s, 44, 68, 10)
    back.block(m, 'trim', -1, back.len + 1, CORN - 3, CORN, 0, 1.6)
    for u0, u1 in ((plan.BLK[0], plan.BLK[1]), (L - plan.BLK[1], L - plan.BLK[0])):
        bw = Wall((u1, plan.BACK), (u0, plan.BACK), (0, -1))
        for s in (12, bw.len / 2, bw.len - 12):
            arched(m, bw, s, 10, 34, 10)
            arched(m, bw, s, 44, 68, 10)
    for ue, sx in ((END, -1), (L - END, 1)):
        for w0, w1 in ((plan.CORNER[1], APSE_C - APSE_R), (APSE_C + APSE_R, plan.FRONT_END_W)):
            ew = Wall((ue, w0), (ue, w1), (sx, 0))
            for s in np.arange(9, ew.len - 4, 18.0):
                arched(m, ew, s, 10, 34, 9)
                arched(m, ew, s, 44, 68, 9)
    # apses and their ribbed half-domes
    for ue, sx in ((END, -1), (L - END, 1)):
        a0, a1 = (math.pi / 2, 3 * math.pi / 2) if sx < 0 else (-math.pi / 2, math.pi / 2)
        ring = [(X(ue) + APSE_R * math.cos(a), APSE_C + APSE_R * math.sin(a)) for a in np.linspace(a0, a1, 17)]
        for i in range(16):
            (xa, za), (xb, zb) = ring[i], ring[i + 1]
            mid = np.array([(xa + xb) / 2 - X(ue), 0, (za + zb) / 2 - APSE_C])
            face(m, 'stucco', [(xa, 0, za), (xb, 0, zb), (xb, APSE_TOP, zb), (xa, APSE_TOP, za)], mid)
            if i % 2 == 1:
                n3 = mid / np.linalg.norm(mid); t3 = np.array([xb - xa, 0, zb - za]) / math.hypot(xb - xa, zb - za)
                c3 = np.array([(xa + xb) / 2, 0, (za + zb) / 2]) + n3 * 0.08
                for y0, y1 in ((12, 30), (38, 48)):
                    face(m, 'glass', [c3 - t3 * 4 + [0, y0, 0], c3 + t3 * 4 + [0, y0, 0], c3 + t3 * 4 + [0, y1, 0], c3 - t3 * 4 + [0, y1, 0]], n3)
        m.cyl('trim', (X(ue), APSE_TOP - 3, APSE_C), (X(ue), APSE_TOP, APSE_C), APSE_R + 1.5, seg=32, cap=None)
        spring = DT - APSE_R
        m.cyl('stucco', (X(ue), APSE_TOP, APSE_C), (X(ue), spring, APSE_C), APSE_R - 1.0, seg=32, cap=None)
        dome(m, 'dome', X(ue), APSE_C, APSE_R - 1.0, spring, DT, a0, a1, n=16, rings=8, rib_mat='trim', ribs=8)
        m.cyl('trim', (X(ue) + sx * 0.1, DT - 1, APSE_C), (X(ue) + sx * 0.1, DT + 6, APSE_C), 2.5, seg=8, cap='trim')


def towers(m):
    for tc in (plan.TOWER_C, L - plan.TOWER_C):
        u0, u1, w0, w1 = tc - TWH, tc + TWH, F - 2 * TWH, F
        cx, cz = X(tc), F - TWH
        box_uw(m, 'stucco', u0, u1, 0, TB, w0, w1)
        box_uw(m, 'plinth', u0 - 1, u1 + 1, 0, 6, w0 - 1, w1 + 1)
        box_uw(m, 'trim', u0 - 2, u1 + 2, TB - 3, TB + 1.5, w0 - 2, w1 + 2)                 # the ledge
        box_uw(m, 'trim', u0 - 1, u1 + 1, CORN - 3, CORN, w0 - 1, w1 + 1)
        walls = [Wall((u0, w1), (u1, w1), (0, 1)), Wall((u1, w0), (u0, w0), (0, -1)),
                 Wall((u0, w0), (u0, w1), (-1, 0)), Wall((u1, w1), (u1, w0), (1, 0))]
        for wl in walls:
            quatrefoil(m, wl, TWH, QF_Y, QF_R, 0.06)                   # the shaft is otherwise plain (night close view JWpic-000136)
        arched(m, walls[0], TWH, 0, 34, 16, 'plinth')                  # a niche (its statue group is not modelled)
        # belfry: corner piers, open arches in shadow, upper cornice, corner urns
        h = TWH - 3
        box_uw(m, 'dark', tc - h + 1.5, tc + h - 1.5, TB + 1.5, TU - 2, F - TWH - h + 1.5, F - TWH + h - 1.5)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.box('stucco', cx + sx * h, cx + sx * (h - 7), TB + 1.5, TU, cz + sz * h, cz + sz * (h - 7))
                m.cyl('trim', (cx + sx * (h - 1), TU + 2, cz + sz * (h - 1)), (cx + sx * (h - 1), TU + 9, cz + sz * (h - 1)), 1.6, seg=8, cap='trim')
        for sx in (-1, 1):
            m.box('stucco', cx - 2, cx + 2, TB + 1.5, TU, cz + sx * h, cz + sx * (h - 2))
            m.box('stucco', cx + sx * h, cx + sx * (h - 2), TB + 1.5, TU, cz - 2, cz + 2)
        m.box('stucco', cx - h, cx + h, TU - 6, TU, cz - h, cz + h)
        m.box('trim', cx - h - 1.5, cx + h + 1.5, TU, TU + 2.5, cz - h - 1.5, cz + h + 1.5)
        # lantern: an octagon of arches, a cornice and a small dome
        lr, ly0, ly1 = 10.0, TU + 2.5, TT - 15.0
        m.cyl('stucco', (cx, ly0, cz), (cx, ly0 + 3, cz), lr + 1.5, seg=8, cap='trim')
        m.cyl('dark', (cx, ly0 + 3, cz), (cx, ly1, cz), lr - 1.5, seg=8, cap=None)
        for a in np.arange(8) * math.pi / 4 + math.pi / 8:
            m.cyl('stucco', (cx + lr * math.cos(a), ly0 + 3, cz + lr * math.sin(a)), (cx + lr * math.cos(a), ly1, cz + lr * math.sin(a)), 1.3, seg=5, cap=None)
        m.cyl('trim', (cx, ly1, cz), (cx, ly1 + 2, cz), lr + 1.5, seg=8, cap='trim')
        dome(m, 'stucco', cx, cz, lr, ly1 + 2, TT - 3, 0, 2 * math.pi, n=12, rings=5)
        m.cyl('trim', (cx, TT - 4, cz), (cx, TT, cz), 1.4, seg=6, cap='trim')
        m.cyl('pole', (cx, TT, cz), (cx, TT + 22, cz), 0.25, seg=6, cap='pole')


# ---------------------------------------------------------------- peristyles

def peristyles(m):
    r0, r1 = plan.PER_R
    for side in (1, -1):
        cu = UC + side * plan.PER_C[0]; cw = plan.PER_C[1]
        n = 40
        angs = [math.radians(plan.PER_A[0] + (plan.PER_A[1] - plan.PER_A[0]) * i / n) for i in range(n + 1)]
        P = lambda r, a, y: (X(cu + side * r * math.cos(a)), y, cw + r * math.sin(a))
        cen = lambda a: np.array([X(cu + side * (r0 + r1) / 2 * math.cos(a)), 0, cw + (r0 + r1) / 2 * math.sin(a)])
        for i in range(n):
            a, b = angs[i], angs[i + 1]
            for r, sgn in ((r0 - 1, -1), (r1 + 1, 1)):
                c = np.array(P(r, (a + b) / 2, 0)) - np.array([X(cu), 0, cw]); c[1] = 0
                face(m, 'stucco', [P(r, a, 22), P(r, b, 22), P(r, b, 27), P(r, a, 27)], sgn * c, two=True)      # entablature
                face(m, 'trim', [P(r, a, 27), P(r, b, 27), P(r, b, PER_TOP), P(r, a, PER_TOP)], sgn * c, two=True)   # balustrade
            face(m, 'stucco', [P(r0 - 1, a, 27), P(r0 - 1, b, 27), P(r1 + 1, b, 27), P(r1 + 1, a, 27)], (0, 1, 0), two=True)
            face(m, 'plinth', [P(r0 - 1, a, 2), P(r0 - 1, b, 2), P(r1 + 1, b, 2), P(r1 + 1, a, 2)], (0, 1, 0))
            for r, sgn in ((r0 - 1, -1), (r1 + 1, 1)):
                c = np.array(P(r, (a + b) / 2, 0)) - np.array([X(cu), 0, cw]); c[1] = 0
                face(m, 'plinth', [P(r, a, 0), P(r, b, 0), P(r, b, 2), P(r, a, 2)], sgn * c)
        for r in (r0 + 1, r1 - 1):
            k = int(r * math.radians(plan.PER_A[1] - plan.PER_A[0]) / 11.0)
            for i in range(k + 1):
                a = math.radians(plan.PER_A[0] + (plan.PER_A[1] - plan.PER_A[0]) * i / k)
                if i == 0:
                    continue
                m.cyl('stucco', P(r, a, 2), P(r, a, 22), 1.3, seg=8, cap=None)


# ---------------------------------------------------------------- pavilions

def pavilion(m, side):
    """A 2-storey block at the inner end (curved gables on its court and lake faces, the peristyle at its north-west
    side) and a 1.5-storey wing on to the outer end (gable roof along the building, a curved end gable)."""
    (b0, b1, bw0, bw1), (g0, g1, gw0, gw1) = plan.pav_parts(side)
    # wing
    wc = (gw0 + gw1) / 2
    extrude(m, 'stucco', [(g0, gw0), (g1, gw0), (g1, gw1), (g0, gw1)], 0, PE)
    box_uw(m, 'plinth', g0 - 0.5, g1 + 0.5, 0, 3, gw0 - 0.5, gw1 + 0.5)
    box_uw(m, 'trim', g0 - 1.5, g1 + 1.5, PE - 2.5, PE, gw0 - 1.5, gw1 + 1.5)
    k = (PRIDGE - PE) / (wc - gw0)
    outer, inner = (g0, g1) if side < 0 else (g1, g0)
    for we, sz in ((gw0 - 2, -1), (gw1 + 2, 1)):
        face(m, 'roof', [(X(g0), PE - 2 * k, we), (X(g1), PE - 2 * k, we), (X(g1), PRIDGE, wc), (X(g0), PRIDGE, wc)], (0, 1, sz), two=True)
        a, b = wc + sz * 3, wc + sz * 13
        face(m, 'sky', [(X(g0 + 20), PRIDGE - 3 * k + 0.2, a), (X(g1 - 20), PRIDGE - 3 * k + 0.2, a),
                        (X(g1 - 20), PRIDGE - 13 * k + 0.2, b), (X(g0 + 20), PRIDGE - 13 * k + 0.2, b)], (0, 1, sz))
        for u in (g0 + (g1 - g0) * i / 5 for i in range(1, 5)):   # four spiked finials, between the windows
            m.box('trim', X(u) - 1.3, X(u) + 1.3, PE - 1, PE + 4.5, we - sz * 2.8, we - sz * 0.2)
            m.cyl('trim', (X(u), PE + 4.5, we - sz * 1.5), (X(u), PE + 15, we - sz * 1.5), 0.35, seg=5, cap='trim')
    sx = 1 if outer > inner else -1
    ew = Wall((outer, gw1 if sx < 0 else gw0), (outer, gw0 if sx < 0 else gw1), (sx, 0))
    eh = ew.len / 2
    T = gable_front(m, ew, PE, PEG, 0, prof=end_gable(PE, PEG, eh), cornice=False)
    for s0, s1 in ((-1.5, 6.0), (ew.len - 6.0, ew.len + 1.5)):     # the side cornices return round the corners under hoods
        ew.block(m, 'trim', s0, s1, PE - 3.0, PE, 0, T + 1.4)
        face(m, 'roof', [ew.P(s0, PE + 1.6, T), ew.P(s1, PE + 1.6, T), ew.P(s1, PE - 0.5, T + 3.5), ew.P(s0, PE - 0.5, T + 3.5)],
             ew.out3() + np.array([0, 1, 0]), two=True)
    cw = 0.11 * ew.len                                       # the crest's moulded cap: overhangs, ends curl up, swells in the middle
    cap = [(-cw - 1.8, PEG - 2.6), (cw + 1.8, PEG - 2.6), (cw + 2.2, PEG - 0.4), (cw + 1.2, PEG - 0.3)]
    cap += [(cw * x, PEG - 1.2 + 2.6 * math.cos(x * math.pi / 2) ** 0.8) for x in np.linspace(0.85, -0.85, 13)]
    cap += [(-cw - 1.2, PEG - 0.3), (-cw - 2.2, PEG - 0.4)]
    slab(m, ew, cap, -0.6, T + 1.8, 'trim')
    seg_window(m, ew, eh, 17, 34, 37.5, ew.len * 0.58, T)     # the big segmental-headed window (Fisheries close view)
    rect(m, ew, eh + 1, 3.5, 10, 3.4, 'door', d=T + 0.06)
    for wl in (Wall((g0, gw1), (g1, gw1), (0, 1)), Wall((g1, gw0), (g0, gw0), (0, -1))):
        for i in range(5):                                   # five windows high in the wall (Fisheries view)
            rect(m, wl, wl.len * (i + 0.5) / 5, 17, 25, 11)
    # the 2-storey block
    bc = (b0 + b1) / 2; bh = (b1 - b0) / 2; wm = (bw0 + bw1) / 2
    extrude(m, 'stucco', [(b0, bw0), (b1, bw0), (b1, bw1), (b0, bw1)], 0, BE)
    box_uw(m, 'plinth', b0 - 0.5, b1 + 0.5, 0, 3, bw0 - 0.5, bw1 + 0.5)
    box_uw(m, 'trim', b0 - 1.5, b1 + 1.5, BE - 2.5, BE, bw0 - 1.5, bw1 + 1.5)
    kb = (BRIDGE - BE) / bh
    for ue, sxx in ((b0 - 2, -1), (b1 + 2, 1)):           # roof ridge across the building, between the curved gables
        face(m, 'roof', [(X(ue), BE - 2 * kb, bw0 + 0.5), (X(ue), BE - 2 * kb, bw1 - 0.5), (X(bc), BRIDGE, bw1 - 0.5), (X(bc), BRIDGE, bw0 + 0.5)],
             (sxx, 1, 0), two=True)
        xs = lambda d: X(bc) + (ue - bc) / abs(ue - bc) * d           # skylight frame along the ridge (b225 00765)
        face(m, 'sky', [(xs(1), BRIDGE - kb + 0.2, bw0 + 14), (xs(1), BRIDGE - kb + 0.2, bw1 - 14),
                        (xs(11), BRIDGE - 11 * kb + 0.2, bw1 - 14), (xs(11), BRIDGE - 11 * kb + 0.2, bw0 + 14)], (sxx, 1, 0))
    for wf, sz in ((bw1, 1), (bw0, -1)):
        fw = Wall((b0, wf), (b1, wf), (0, sz)) if sz > 0 else Wall((b1, wf), (b0, wf), (0, sz))
        prof = scroll_gable(SHOULDER, PFG, bh + 1.5, 15.0)
        T = gable_front(m, fw, SHOULDER, PFG, 15.0, prof=prof)
        D = T + 0.06
        quatrefoil(m, fw, bh, SHOULDER + 10, 5.5, D)                # high in the gable
        for sh in (0, 1):                                      # tiled hoods at the corners, under the scrolls
            s0, s1 = (-1.0, 2 * bh * 0.27) if sh == 0 else (2 * bh * 0.73, 2 * bh + 1.0)
            q = [fw.P(s0, SHOULDER + 1.0, T), fw.P(s1, SHOULDER + 1.0, T), fw.P(s1, SHOULDER - 3.5, T + 4.5), fw.P(s0, SHOULDER - 3.5, T + 4.5)]
            face(m, 'roof', q, fw.out3() + np.array([0, 1, 0]), two=True)
        arched(m, fw, bh, 0, 24, 8, 'door', d=D + 1.3)        # door in a pilastered frame with a scroll pediment
        for k in (-1, 1):
            fw.block(m, 'trim', bh + k * 8.5 - 1.4, bh + k * 8.5 + 1.4, 2, 34, T, T + 1.3)
        fw.panel(m, 'trim', [(bh - 7.1, 2), (bh + 7.1, 2), (bh + 7.1, 33), (bh - 7.1, 33)], T + 1.2)
        fw.block(m, 'trim', bh - 11, bh + 11, 34, 36.5, T, T + 1.8)
        fw.panel(m, 'trim', [(bh - 11, 36.5), (bh - 6, 41), (bh - 3, 39), (bh + 3, 39), (bh + 6, 41), (bh + 11, 36.5)], T + 1.4)
        fw.block(m, 'trim', bh - 6.5, bh + 6.5, 0, 1.8, T, T + 6)
    for ue, sxx in ((b0, -1), (b1, 1)):
        ew = Wall((ue, bw1 if sxx < 0 else bw0), (ue, bw0 if sxx < 0 else bw1), (sxx, 0))
        for t in np.arange(12, ew.len - 8, 14.0):
            rect(m, ew, t, 24, 34, 7)
            if ue != inner:
                rect(m, ew, t, 6, 18, 7)
    m.cyl('pole', (X(bc), PFG, bw1), (X(bc), PFG + 20, bw1), 0.25, seg=6, cap='pole')


def ground(m):
    face(m, 'ground', [(-UC - 280, -0.05, -40), (UC + 280, -0.05, -40), (UC + 280, -0.05, 500), (-UC - 280, -0.05, 500)], (0, 1, 0))


def build():
    m = Mesh(MATS)
    ground(m); main_building(m); towers(m); peristyles(m)
    for side in (1, -1):
        pavilion(m, side)
    return m


if __name__ == '__main__':
    import place
    from shapely.affinity import rotate, translate
    from shapely.geometry import Polygon
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'government.glb', F / 2, 'GovernmentGroup1905', 'government-model/build_government.py')
    print(f'government.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    pl, poly, san = place.fit(plan.xz(plan.main_uw()), F / 2, 345, 'N')
    pl['grade_ft'] = GRADE
    pl['grade_note'] = 'median of the ground under the five Sanborn blocks in the fair model (portland-base fair_model model_info.json)'
    feats = []
    for fid, fn in plan.PARTS.items():
        p = Polygon([(x, -(z - F / 2)) for x, z in plan.xz(fn())])
        g = translate(rotate(p, pl['rotation_ccw_deg'], origin=(0, 0)), pl['origin_e'], pl['origin_n'])
        s = place.sanborn(fid)[2]
        pl.setdefault('parts', {})[str(fid)] = {'iou': round(g.intersection(s).area / g.union(s).area, 3),
                                                 'hausdorff_ft': round(g.exterior.hausdorff_distance(s.exterior), 1)}
        feats.append({'type': 'Feature', 'properties': {'feature_id': fid},
                      'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}})
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': feats}, open(out / 'government_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'], pl['rotation_ccw_deg'], pl['parts'])

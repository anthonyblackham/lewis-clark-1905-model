"""Parametric model of the 1905 Machinery, Electricity and Transportation Building, fair-time state: the long
two-storey main hall under one red hipped roof with a flat-topped skylight along its middle, the two flat-roofed
1 1/2-storey wings reaching west to make the court front a U, the curved centre gable with its star window over the
fanlit entrance and its small hipped hood, the statue group, the W.C. behind and the open-walled Farming Machinery
Exhibits along the north end.

Plan: scripts/plan.py (the June 1905 Sanborn, feature 21, with the Official Catalogue floor plan n84).
Heights: read off the two square-on court-front photos (MCL JWpic-000125 and UO PH037 b225 Z01552) scaled by the
277 ft between the wings, and the Sanborn (60 ft to the top of the roof); see README.md.
Writes ../out/machinery.glb, ../out/placement.json and ../out/machinery_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the building (south +), Z from the back wall (east) toward the court (west +),
Y up from grade. GLB in metres, centred on (0, WING_Z / 2) at grade, -Z = east (plan top).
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
import machinery_ground  # noqa: E402
import statues  # noqa: E402
import plan  # noqa: E402

UC = 0.0
D, WZ, CX = plan.DEPTH, plan.WING_Z, plan.CX
EAVE = 30.0          # main hall eaves (court-front photos: 29-31 ft; the Sanborn prints 40)
RT = 58.0            # main hall: the roof's flat top; the skylight curb takes it to the Sanborn's 60 (JW125 overlay)
FW = 8.0             # half-width of the flat top
OV = 2.5             # eave overhang
WH = 33.0            # wings: top of the parapet (photos 30-35)
GT = 62.0            # centre gable: top of its round head (JW125 62, Z01552 60)
GRADE = 68.3         # from UO b225 00775 and JWpic-000125 against the 1902 survey (machinery_ground.py); the ground runs from 63 (north) to 76 (south)
FOOT = -9.0          # how far the walls run down: the ground stands under Y 0 along the north part

MATS = {
    'stucco':  ([0.90, 0.89, 0.85, 1], 0.9),
    'plinth':  ([0.76, 0.74, 0.70, 1], 0.9),
    'trim':    ([0.96, 0.95, 0.92, 1], 0.8),
    'roof':    ([0.66, 0.24, 0.14, 1], 0.8),    # red roof on the main hall (colour view, author 2026-12-14)
    'flat':    ([0.62, 0.62, 0.60, 1], 0.9),    # wings, W.C. and farm shed: pale flat roofing, not red (colour view)
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'sky':     ([0.70, 0.73, 0.74, 1], 0.3),    # the flat-topped skylight along the ridge, light grey in the colour view
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'post':    ([0.80, 0.78, 0.72, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'statue':  ([0.93, 0.92, 0.89, 1], 0.7),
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



# ---------------------------------------------------------------- shared pieces

def lattice(m, wall, sc, y0, y1, w, d=0.06):
    """A lattice window: dark glass with a frame, a centre bar and two cross bars (the diamond leading reads as grey)."""
    rect(m, wall, sc, y0 - 0.6, y1 + 0.6, w + 1.2, 'trim', d)
    rect(m, wall, sc, y0, y1, w, 'glass', d + 0.03)
    for k in (-1, 0, 1):
        rect(m, wall, sc + k * w / 3, y0, y1, 0.35, 'trim', d + 0.06)
    rect(m, wall, sc, (y0 + y1) / 2 - 0.2, (y0 + y1) / 2 + 0.2, w, 'trim', d + 0.06)


def band(m, wall, y0, y1, w, step, skip=(), margin=8.0, d=0.06):
    """Lattice windows evenly along a wall, leaving out any whose centre falls in a skip range (s0, s1)."""
    n = max(1, int((wall.len - 2 * margin) // step) + 1)
    span = (n - 1) * step
    for i in range(n):
        s = wall.len / 2 - span / 2 + i * step
        if any(a - w / 2 - 1 < s < b + w / 2 + 1 for a, b in skip):
            continue
        lattice(m, wall, s, y0, y1, w, d)


def flagpole(m, x, y, z, h=22.0):
    m.cyl('pole', (x, y, z), (x, y + h, z), 0.22, seg=6, cap='pole')
    m.box('pole', x - 0.5, x + 0.5, y + h, y + h + 1, z - 0.5, z + 0.5)


def hip_roof(m, mat, x0, x1, z0, z1, e, top, ov, flat_hw=None):
    """A hipped roof over the rectangle x0..x1, z0..z1 from eaves e (overhanging by ov) up to a flat top at `top`
    of half-width flat_hw across the short side (a ridge when 0)."""
    zc = (z0 + z1) / 2
    hw = flat_hw or 0.0
    k = (top - e) / ((z1 - z0) / 2 - hw)
    ye = e - k * ov
    a = [(x0 - ov, ye, z0 - ov), (x1 + ov, ye, z0 - ov), (x1 + ov, ye, z1 + ov), (x0 - ov, ye, z1 + ov)]
    run = (z1 - z0) / 2 - hw
    t = [(x0 + run, top, zc - hw), (x1 - run, top, zc - hw), (x1 - run, top, zc + hw), (x0 + run, top, zc + hw)]
    for i in range(4):
        q = [a[i], a[(i + 1) % 4], t[(i + 1) % 4], t[i]]
        c = np.mean(q, 0); n = newell(np.array(q, float))
        face(m, mat, q, n if n[1] > 0 else -n)
    face(m, mat, [p[:1] + (p[1] - 0.05,) + p[2:] for p in a], (0, -1, 0))   # soffit
    return t, k


# ---------------------------------------------------------------- main hall

def main_hall(m):
    x0, x1 = plan.MAIN_N, plan.MAIN_S
    extrude(m, 'stucco', plan.main_xz(), FOOT, EAVE)
    for (xa, za), (xb, zb), n in (((x0, D), (x1, D), (0, 1)), ((x1, 0), (x0, 0), (0, -1)),
                                  ((x0, 0), (x0, D), (-1, 0)), ((x1, D), (x1, 0), (1, 0))):
        Wall((xa, za), (xb, zb), n).block(m, 'trim', -1, float(np.hypot(xb - xa, zb - za)) + 1, EAVE - 2.5, EAVE, 0, 1.5)
    t, k = hip_roof(m, 'roof', x0, x1, 0, D, EAVE, RT, OV, FW)
    # the flat-topped skylight along the middle of the roof: a low curb and a flat glazed top
    sx0, sx1 = t[0][0] + 6, t[1][0] - 6
    m.box('trim', sx0, sx1, RT - 0.5, RT + 1.5, D / 2 - FW + 0.5, D / 2 + FW - 0.5)
    face(m, 'sky', [(sx0 + 0.6, RT + 1.55, D / 2 - FW + 1.1), (sx1 - 0.6, RT + 1.55, D / 2 - FW + 1.1),
                    (sx1 - 0.6, RT + 1.55, D / 2 + FW - 1.1), (sx0 + 0.6, RT + 1.55, D / 2 + FW - 1.1)], (0, 1, 0))
    # windows: one high band of lattice windows (sill 19, head 26.5 ft, 15.3 ft apart) on every face
    front = Wall((x0, D), (x1, D), (0, 1))
    wn, ws = plan.WING_N, plan.WING_S
    sk = [(wn[0] - x0, wn[1] - x0), (ws[0] - x0, ws[1] - x0), (CX - x0 - 30, CX - x0 + 30)]
    band(m, front, 19.0, 26.5, 9.7, 15.3, sk)
    band(m, Wall((x1, 0), (x0, 0), (0, -1)), 19.0, 26.5, 9.7, 15.3, [(x1 - plan.WC[1], x1 - plan.WC[0])])
    band(m, Wall((x1, D), (x1, 0), (1, 0)), 19.0, 26.5, 9.7, 15.3)
    band(m, Wall((x0, 0), (x0, D), (-1, 0)), 19.0, 26.5, 9.7, 15.3)   # north end, above the farm shed roof
    # big doors on the court front beside each wing and on the back (plan n84 steps)
    # (sills and sizes from b225 00775 and JW125: the ground climbs 7 ft along the front and the doors climb with it)
    rect(m, front, -105.8 - x0, -2.4, 7.3, 8.6, 'trim', 0.08); rect(m, front, -104.6 - x0, -2.4, 6.4, 3.2, 'door', 0.12)
    m.box('trim', -110.6, -101.0, 7.3, 7.9, D, D + 0.9)
    m.box('plinth', -110.0, -101.6, FOOT, -2.5, D, D + 4)
    rect(m, front, -60.5 - x0, FOOT, 16.4, 15.4, 'trim', 0.08); rect(m, front, -60.5 - x0, FOOT, 15.7, 14.0, 'plinth', 0.12)       # the wagon door, boarded shut
    rect(m, front, 154.0 - x0, 7.4, 16.6, 9.0, 'trim', 0.08); rect(m, front, 154.4 - x0, 7.4, 15.8, 3.4, 'door', 0.12)
    m.box('trim', 149.0, 159.0, 16.6, 17.2, D, D + 0.9)
    m.box('plinth', 148.6, 159.4, 0, 7.3, D, D + 4)
    for i in range(6):
        m.box('plinth', 149.4, 158.6, 0, 6.7 - 0.6 * i, D + 4 + 1.05 * i, D + 5.05 + 1.05 * i)
    for xa in (145.6, 159.4):                                     # low cheek blocks
        m.box('trim', xa, xa + 3.0, 0, 6.6, D, D + 6.5)
    back = Wall((x1, 0), (x0, 0), (0, -1))
    for xd, y in ((-113.0, -4.4), (158.0, 1.6)):                  # sills assumed at the ground there
        rect(m, back, x1 - xd, y, y + 13, 11, 'door', 0.08)
    return k


def entrance(m, k):
    """The centre entrance: pilasters, an arch surround with a fanlight over the doors, a low hipped hood and the
    curved gable with its star window above (JW125 / Z01552 / b228 00107)."""
    f = Wall((CX - 40, D), (CX + 40, D), (0, 1))
    c = 40.0
    for s in (c - 22, c + 22):                                   # pilasters running up into the gable's pedestals
        f.block(m, 'trim', s - 1.6, s + 1.6, FOOT + 5, EAVE, 0, 2.0)
    f.block(m, 'trim', c - 13, c + 13, FOOT + 5, EAVE - 2.5, 0, 1.2)    # arch surround
    arched(m, f, c, 16 - 9, 25, 18, 'trim', 1.25)
    arched(m, f, c, 16 - 8, 24, 16, 'glass', 1.3)
    for a in np.linspace(math.pi * 0.1, math.pi * 0.9, 5):       # fanlight bars
        p0 = (c + 2 * math.cos(a), 16 + 2 * math.sin(a)); p1 = (c + 8 * math.cos(a), 16 + 8 * math.sin(a))
        nx, ny = -math.sin(a) * 0.2, math.cos(a) * 0.2
        f.panel(m, 'trim', [(p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny)], 1.35)
    rect(m, f, c, 2.4, 11.2, 4.4, 'door', 1.3)
    m.box('plinth', CX - 12, CX + 12, FOOT + 5, 2.4, D, D + 4)     # the landing and seven steps down to the walk (JW125)
    for i in range(6):
        m.box('plinth', CX - 12, CX + 12, FOOT + 5, 1.87 - 0.53 * i, D + 4 + 1.1 * i, D + 5.1 + 1.1 * i)
    # the hood: a low hipped roof across the front on brackets, eaves at the main eave line
    hz0, hz1 = D - 2, D + 7
    hip_roof(m, 'roof', CX - 32, CX + 32, hz0, hz1 + (hz1 - hz0), EAVE - 1.0, EAVE + 5.5, 1.5)
    # the curved gable: head r 8.6 to GT, shoulders at 50 ft, coves down to pedestals at +-21.5 (JW125, 3.59 px/ft)
    r, hc = 8.6, GT - 8.6
    left = [(-21.5, EAVE - 1.0), (-21.5, 40.4)]
    for q in np.linspace(0, 1, 8)[1:]:                            # cove up to the shoulder
        left.append((-21.5 + 9.0 * q, 40.4 + 7.8 * (1 - math.cos(q * math.pi / 2))))
    left += [(-12.5, 50.1), (-r, 50.1), (-r, hc)]
    for kk in range(1, 9):
        a = math.pi - (math.pi / 2) * kk / 8
        left.append((r * math.cos(a), hc + r * math.sin(a)))
    prof = left + [(-x, y) for x, y in reversed(left[:-1])]
    gw = Wall((CX - 21.5, D + 0.3), (CX + 21.5, D + 0.3), (0, 1))
    T = gable_front(m, gw, EAVE, GT, r, prof=[(x, y) for x, y in prof], cornice=False, T=2.0)
    m.box('stucco', CX - 21.4, CX + 21.4, EAVE - 1, 50, D - 6, D + 0.3)      # its body back into the roof
    # eight-pointed star window
    star = []
    for i in range(16):
        rr = 5.0 if i % 2 == 0 else 3.4
        a = math.pi / 2 + i * math.pi / 8
        star.append((21.5 + rr * math.cos(a), 50.5 + rr * math.sin(a)))
    gw.panel(m, 'trim', [(21.5 + (x - 21.5) * 1.25, 50.5 + (y - 50.5) * 1.25) for x, y in star], T + 0.05)
    gw.panel(m, 'glass', star, T + 0.1)
    for s in (0.0, 43.0):                                        # pedestals with finials and flagpoles
        gw.block(m, 'trim', s - 2.0, s + 2.0, 38, 46.5, -1, T + 1.0)
        p = gw.P(s, 46.5, T / 2)
        pyramid(m, 'trim', p[0], p[2], 1.6, 46.5, 50.5)
        flagpole(m, p[0], 50.5, p[2], 20)


# ---------------------------------------------------------------- wings, W.C., farm shed

def wing(m, xr, door_x):
    p = plan.wing_xz(xr)
    extrude(m, 'stucco', p, FOOT, WH)
    m.box('flat', xr[0] + 1.5, xr[1] - 1.5, WH - 2.0, WH - 1.9, D - 0.5, WZ - 1.5)
    walls = [Wall((xr[0], WZ), (xr[1], WZ), (0, 1)), Wall((xr[0], D), (xr[0], WZ), (-1, 0)), Wall((xr[1], WZ), (xr[1], D), (1, 0))]
    for w in walls:
        w.block(m, 'trim', -1, w.len + 1, WH - 4.5, WH - 2.5, 0, 1.4)     # cornice under the parapet
        w.block(m, 'trim', -0.5, w.len + 0.5, WH - 0.6, WH, -1.5, 0.6)       # parapet coping
        band(m, w, 18.0, 27.5, 12.0, 16.5, margin=9.0)
    front = walls[0]
    y = -2.6 if door_x < 0 else 6.8                               # sills at the ground (JW125 for the south wing)
    rect(m, front, door_x - xr[0], y, y + 10, 9, 'door', 0.08)
    m.box('plinth', door_x - 6, door_x + 6, y - 4, y, WZ, WZ + 4)


def wc(m):
    x0, x1, z0 = plan.WC
    extrude(m, 'stucco', plan.wc_xz(), FOOT + 2, 11)
    face(m, 'flat', [(x0 - 1, 11, z0 - 1.5), (x1 + 1, 11, z0 - 1.5), (x1 + 1, 13.5, 0), (x0 - 1, 13.5, 0)], (0, 1, 0), two=True)
    w = Wall((x1, z0), (x0, z0), (0, -1))
    for s in (8, w.len / 2, w.len - 8):
        rect(m, w, s, 7, 10, 4, 'glass')


def farm_shed(m):
    """Farming Machinery Exhibits: open-walled (dashed on the Sanborn), a lean-to on posts from the north wall out to
    the street line."""
    xs0, xs1 = plan.farm_xz()[0][0], plan.farm_xz()[3][0]      # street line at the back and at the front
    hi, lo = 17.0, 12.5
    inner = [(plan.MAIN_N, -1.0), (plan.MAIN_N, D), (plan.WING_N[0], D), (plan.WING_N[0], WZ + 1.0)]
    outer = lambda z: xs0 + (xs1 - xs0) * z / WZ
    for z0, z1, xi in ((-1.0, D, plan.MAIN_N), (D, WZ + 1.0, plan.WING_N[0])):
        q = [(outer(z0) - 1.0, lo, z0), (xi, hi, z0), (xi, hi, z1), (outer(z1) - 1.0, lo, z1)]
        face(m, 'flat', q, (0, 1, 0), two=True)
    for z in np.linspace(0, WZ, 13):
        x = outer(z)
        m.box('post', x - 0.4, x + 0.4, FOOT, lo + 0.3, z - 0.4, z + 0.4)
        m.box('post', x - 0.6, x + 0.6, lo - 1.0, lo, z - 0.6, z + 0.6)
    for z in (0.0, WZ):                                          # end posts and beams
        x0 = outer(z); xi = plan.MAIN_N if z < D else plan.WING_N[0]
        m.box('post', x0, xi, lo - 0.8, lo, z - 0.3, z + 0.3)
    zs = np.linspace(0, WZ, 13)                                  # the plate along the post heads
    for za, zb in zip(zs[:-1], zs[1:]):
        xa, xb = outer(za), outer(zb)
        face(m, 'post', [(xa, lo - 0.8, za), (xb, lo - 0.8, zb), (xb, lo, zb), (xa, lo, za)], (-1, 0, 0), two=True)


def flagpoles(m, k):
    """Poles along the front slope of the main roof (JW125: grouped toward each wing)."""
    zp = D - 8.0
    yp = EAVE + k * 8.0
    for x in (-188, -155, -144, -134, -124, 87, 101, 117, 132, 201):
        flagpole(m, float(x), yp, zp)


def ground(m):
    face(m, 'ground', [(-320, -0.05, -60), (320, -0.05, -60), (320, -0.05, 290), (-320, -0.05, 290)], (0, 1, 0))


def plaza_statue(m):
    """'A Step Toward Civilization' (Solon H. Borglum, 1904) on its pedestal out in Concourse Plaza, facing west: placed where JW125's and UO b228 00107's rays cross
    (+-10 ft along them); sizes from the building behind it; the pedestal's length from 00107 and Sights and Scenes p. 62"""
    x, z = machinery_ground.STATUE; y = machinery_ground.STATUE_FT - machinery_ground.Y0
    m.box('statue', x - 5.5, x + 5.5, y - 2, y, z - 12, z + 12); statues.flared(m, 'statue', x, y, z, 11.0, 8.8, 3.6, 24.0, 22.0, foot=1.4)
    m.box('statue', x - 4.4, x + 4.4, y + 3.6, y + 6.1, z - 11, z + 11)
    m.box('statue', x - 4.6, x + 4.6, y + 6.1, y + 6.35, z - 11.2, z + 11.2); m.box('statue', x - 4.9, x + 4.9, y + 6.35, y + 6.9, z - 11.5, z + 11.5)
    statues.step_toward_civilization(m, 'statue', (x, y + 6.85, z + 1.6), 1.83)


def build():
    m = Mesh(MATS)
    ground(m); plaza_statue(m)
    k = main_hall(m)
    entrance(m, k)
    wing(m, plan.WING_N, -167.0)
    wing(m, plan.WING_S, 215.0)
    wc(m); farm_shed(m); flagpoles(m, k)
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    from shapely.affinity import rotate, translate
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    cz = WZ / 2
    tris, nbytes = write_glb(mesh, out / 'machinery.glb', cz, 'MachineryBuilding1905', 'machinery-model/build_machinery.py')
    print(f'machinery.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    # placement: the plan is read in the Sanborn's own axes, so the transform is exact (rotation -90: plan top east)
    fid, name, san = place.sanborn(21)
    oe, on = 7637800 + plan.XB - cz, 690000 + plan.YC
    mo = Polygon([(x, -(z - cz)) for x, z in plan.outline()])
    g = translate(rotate(mo, -90.0, origin=(0, 0)), oe, on)
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(oe, 3), 'origin_n': round(on, 3),
          'origin_note': f'GLB origin = model (x 0, z {cz:g}) at grade', 'rotation_ccw_deg': -90.0,
          'plan_top_bearing_deg': 90.0, 'glb_axes': 'GLB +X = model X (plan right = south), +Y up, -Z = plan top (east). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                  'iou': round(g.intersection(san).area / g.union(san).area, 4),
                  'hausdorff_ft': round(g.exterior.hausdorff_distance(san.exterior), 1),
                  'note': 'read from the Sanborn axes, not fitted; the shed behind (Sanborn "Shed") is left out',
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(mo.area)},
          'grade_ft': GRADE, 'grade_note': 'photos 00775 and JW125 against the 1902 survey; see machinery_ground.py'}
    pl |= machinery_ground.placement()
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_id': 21},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}}]},
              open(out / 'machinery_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

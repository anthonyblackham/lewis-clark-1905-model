"""Parametric model of the 1905 Manufactures, Liberal Arts and Varied Industries Building, fair-time state.

Plan: scripts/plan.py (Official Catalogue floor plan n64 scaled to the June 1905 Sanborn). Heights and bay spacing:
data/fitted_dims.json and the probes in scripts/camera_match.py (JWpic-000129 and UO b228 00126).
Writes ../out/manufactures.glb, ../out/placement.json and ../out/manufactures_model_footprint_2913.geojson.

Frame (feet): X along the long sides (south-east +), Y up from grade, Z plan down (south-west +), 0 at the outer face
of the north-east wall. GLB in metres, centred on (0, depth/2) at grade, -Z = north-east.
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
D, XR = plan.DEPTH, plan.X_RIGHT
PAR = FD['PAR']                 # 47.1 parapet top (Sanborn: 48 to the top of the roof)
CANOPY_TOP = 41.9               # eave canopy meets the wall (JW129 probe)
BRACKET = FD['EAVE']            # 38.2 bracket line under the canopy
CANOPY_OUT = 4.0                # canopy projection (assumed; the photos show its edge but not its depth)
WIN_SILL, WIN_TOP, WIN_W = 14.5, 31.5, 14.5     # window glazing (probes: sills 13.7-15.5, crowns 31.0-32.4, 14-17 wide)
ARCH_RISE = 2.5
BAY = 21.6                      # window bay (JW129 NE side, U126 SW side)
FLOOR = 2.3                     # flush door sills (SFL)
OC_Y = FD['OCY']                # corner oculus
GRADE = 85.3                    # city datum: the north-east wall's foot (manuf_ground.py; the 1902 survey reads 82.8)
WALL_T = 1.2
FRONT_D = max(plan.FRONT['d1'], CANOPY_OUT + 0.15)   # SW block depth: plan 3.8, set just past the main canopy so its face is smooth
PAV_HW = 10.0                   # half-width of the SW entrance tower
POLE_H = 16.0                   # flagpoles above the parapet (author: about 2/3 of the first guess, 24)

MATS = {
    'stucco':  ([0.86, 0.84, 0.78, 1], 0.9),
    'plinth':  ([0.72, 0.70, 0.65, 1], 0.9),
    'trim':    ([0.94, 0.93, 0.89, 1], 0.8),
    'canopy':  ([0.50, 0.50, 0.49, 1], 0.55),   # standing-seam metal canopies (colour not recorded)
    'roof':    ([0.36, 0.35, 0.34, 1], 0.95),   # composition roofing (Sanborn)
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'sky':     ([0.92, 0.94, 0.95, 1], 0.3),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'step':    ([0.70, 0.69, 0.66, 1], 0.95),
    'floor':   ([0.58, 0.48, 0.36, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


def face(m, mat, pts, out):
    pts = [tuple(map(float, p)) for p in pts]
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts)


def face2(m, mat, pts, out):
    """A roof panel seen from both sides (the entrance roofs overhang and are seen from below)."""
    face(m, mat, pts, out)
    face(m, mat, pts, -np.asarray(out, float))


def hexa(m, mat, c):
    c = np.asarray(c, float); ctr = c.mean(0)
    for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        q = c[list(f)]
        face(m, mat, q, q.mean(0) - ctr)


class Side:
    """A straight wall face: point A at s = 0, unit direction t along the wall, outward normal n (all in plan x, z)."""
    def __init__(self, name, a, b):
        self.name = name
        self.a = np.array(a, float); d = np.array(b, float) - self.a
        self.len = float(np.linalg.norm(d)); self.t = d / self.len
        self.n = np.array([self.t[1], -self.t[0]])          # outward for a clockwise (plan) outline

    def P(self, s, y, off=0.0):
        p = self.a + self.t * s + self.n * off
        return (p[0], y, p[1])

    def s_of(self, x, z):
        return float((np.array([x, z]) - self.a) @ self.t)

    def out3(self):
        return np.array([self.n[0], 0, self.n[1]])

    def block(self, m, mat, s0, s1, y0, y1, o0, o1):
        c = [self.P(s0, y0, o0), self.P(s1, y0, o0), self.P(s1, y0, o1), self.P(s0, y0, o1)]
        hexa(m, mat, c + [(p[0], y1, p[2]) for p in c])

    def panel(self, m, mat, pts_sy, off, out_sign=1):
        face(m, mat, [self.P(s, y, off) for s, y in pts_sy], self.out3() * out_sign)


def sides():
    (nx, nz), (ex, ez), (sx, sz), (wx, wz) = plan.corners()
    return {'NE': Side('NE', (nx, nz), (ex, ez)), 'SE': Side('SE', (ex, ez), (sx, sz)),
            'SW': Side('SW', (sx, sz), (wx, wz)), 'N': Side('N', (wx, wz), (nx, nz))}


# ---------------------------------------------------------------- openings
SIDE_DOORS = {   # positions (plan x or z) of the doors on each face, and their kind
    'NE': [('porch', 126.5), ('porch', -3.4)],                     # plan porches; JW129
    'SE': [('flush', 58.2), ('flush', 141.0)],                     # plan marks; JW129 / U126
    'SW': [('flush', -142.0), ('flush', 123.1), ('front', -9.5)],  # plan marks + centre frontispiece; U126
    'N':  [('flush', FD['NT'])],                                   # U126 (distance from the W corner)
}


def door_s(side, key, v):
    if key == 'N':
        return v
    if key in ('NE', 'SW'):
        return side.s_of(v, side.a[1])
    return side.s_of(side.a[0], v)


def window(m, side, sc):
    w2 = WIN_W / 2
    arc = [(sc + w2 * math.cos(a), WIN_TOP - ARCH_RISE + ARCH_RISE * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    outline = [(sc - w2, WIN_SILL), (sc + w2, WIN_SILL)] + arc
    side.panel(m, 'glass', outline, 0.05)
    side.panel(m, 'sky', outline, -(WALL_T + 0.05), -1)
    f = 0.3
    bars = [(sc - w2 - 0.4, sc + w2 + 0.4, WIN_SILL - 0.7, WIN_SILL)]                     # sill
    for k in (-1, 0, 1):
        x = sc + k * WIN_W / 4 * (1 if k else 0) + (k * WIN_W / 4 if k else 0) / 1
        bars.append((sc + k * WIN_W / 3.2 - f / 2, sc + k * WIN_W / 3.2 + f / 2, WIN_SILL, WIN_TOP - (ARCH_RISE if k else 0)))
    for y in (WIN_SILL + 6.0, WIN_TOP - ARCH_RISE - 1.0):
        bars.append((sc - w2, sc + w2, y - f / 2, y + f / 2))
    for s0, s1, y0, y1 in bars:
        side.panel(m, 'trim', [(s0, y0), (s1, y0), (s1, y1), (s0, y1)], 0.12)
    side.panel(m, 'trim', [(sc - w2 - 0.6, WIN_SILL - 0.4), (sc - w2, WIN_SILL - 0.4), (sc - w2, WIN_TOP - ARCH_RISE), (sc - w2 - 0.6, WIN_TOP - ARCH_RISE)], 0.1)
    side.panel(m, 'trim', [(sc + w2, WIN_SILL - 0.4), (sc + w2 + 0.6, WIN_SILL - 0.4), (sc + w2 + 0.6, WIN_TOP - ARCH_RISE), (sc + w2, WIN_TOP - ARCH_RISE)], 0.1)


def upper_window(m, side, sc, y_bottom):
    """The top of an arched window over a doorway, above its canopy (JW129, U126)."""
    w2 = WIN_W / 2
    arc = [(sc + w2 * math.cos(a), WIN_TOP - ARCH_RISE + ARCH_RISE * math.sin(a)) for a in np.linspace(0, math.pi, 9)]
    outline = [(sc - w2, y_bottom), (sc + w2, y_bottom)] + arc
    side.panel(m, 'glass', outline, 0.05)
    side.panel(m, 'sky', outline, -(WALL_T + 0.05), -1)
    f = 0.3
    for k in (-1, 0, 1):
        side.panel(m, 'trim', [(sc + k * WIN_W / 3.2 - f / 2, y_bottom), (sc + k * WIN_W / 3.2 + f / 2, y_bottom),
                               (sc + k * WIN_W / 3.2 + f / 2, WIN_TOP - (ARCH_RISE if k else 0)), (sc + k * WIN_W / 3.2 - f / 2, WIN_TOP - (ARCH_RISE if k else 0))], 0.12)
    y = WIN_TOP - ARCH_RISE - 1.0
    side.panel(m, 'trim', [(sc - w2, y - f / 2), (sc + w2, y - f / 2), (sc + w2, y + f / 2), (sc - w2, y + f / 2)], 0.12)
    for e in (-1, 1):
        side.panel(m, 'trim', [(sc + e * w2, y_bottom), (sc + e * (w2 + 0.6), y_bottom), (sc + e * (w2 + 0.6), WIN_TOP - ARCH_RISE), (sc + e * w2, WIN_TOP - ARCH_RISE)], 0.1)


def door(m, side, sc, kind):
    sill = 4.5 if kind == 'porch' else FLOOR
    head = FD['DH'] if kind == 'porch' else FD['SDH']
    w2 = 3.6
    side.panel(m, 'door', [(sc - w2, sill), (sc + w2, sill), (sc + w2, head), (sc - w2, head)], 0.06)
    side.panel(m, 'glass', [(sc - w2, head + 0.5), (sc + w2, head + 0.5), (sc + w2, head + 4.5), (sc - w2, head + 4.5)], 0.06)
    for e in (-1, 1):                                       # pilasters with ball finials
        side.block(m, 'stucco', sc + e * (w2 + 0.4) - 0.9, sc + e * (w2 + 0.4) + 0.9, 0, head + 9.5, 0, 1.2)
        p = side.P(sc + e * (w2 + 0.4), head + 10.3, 0.6)
        m.cyl('trim', (p[0], head + 9.5, p[2]), (p[0], head + 10.5, p[2]), 0.5, seg=10, cap='trim')
        m.cyl('trim', (p[0], head + 10.5, p[2]), (p[0], head + 11.6, p[2]), 0.75, seg=10, cap='trim')
    # canopy: sloped metal roof from the wall out over the door
    y0, out = head + 7.5, 5.0
    upper_window(m, side, sc, y0 - 0.2)
    a, b = sc - w2 - 2.2, sc + w2 + 2.2
    side.panel(m, 'canopy', [(a, y0), (b, y0), (b, y0 - 2.6), (a, y0 - 2.6)], 0.02)
    face(m, 'canopy', [side.P(a, y0, 0), side.P(b, y0, 0), side.P(b, y0 - 2.6, out), side.P(a, y0 - 2.6, out)], np.array([0, 1, 0]) + side.out3())
    face(m, 'trim', [side.P(a, y0 - 2.6, out), side.P(b, y0 - 2.6, out), side.P(b, y0 - 3.4, out), side.P(a, y0 - 3.4, out)], side.out3())
    for e in (a, b):
        face(m, 'trim', [side.P(e, y0, 0), side.P(e, y0 - 2.6, out), side.P(e, y0 - 3.4, out), side.P(e, y0 - 3.4, 0)],
             np.array([side.t[0], 0, side.t[1]]) * (1 if e == b else -1))
    if kind == 'porch':                                     # landing with stairs down both ends (plan, JW129)
        hw = 21.0 / 2
        side.block(m, 'step', sc - hw + 5, sc + hw - 5, 0, sill, 0, plan.PORCH_D)
        for e in (-1, 1):
            for k in range(4):
                s_in = sc + e * (hw - 5 + 5 * k / 4)
                side.block(m, 'step', min(s_in, s_in + e * 5 / 4), max(s_in, s_in + e * 5 / 4), 0, sill * (4 - k) / 5, 0, plan.PORCH_D)
    else:
        side.block(m, 'step', sc - w2 - 1.5, sc + w2 + 1.5, 0, sill, 0, 3.0)


def frontispiece(m, side):
    """SW centre entrance (plan + author, from the photo of the entrance): a wider block 3.8 ft proud, up to the main
    parapet, with no eave canopy of its own. The porch, A-frame, pyramids and flags are in entrance_pavilion."""
    f = plan.FRONT
    s0, s1 = sorted((door_s(side, 'SW', f['x0']), door_s(side, 'SW', f['x1'])))
    c0, c1 = sorted((door_s(side, 'SW', f['c0']), door_s(side, 'SW', f['c1'])))
    side.block(m, 'stucco', s0, s1, 0, PAR, 0, FRONT_D)                                    # wider projecting block
    side.block(m, 'stucco', s0, s1, PAR, PAR + 0.8, -0.2, FRONT_D)                       # flush top (smooth face, author v7)
    # no eave canopy on the block (author, v6)
    side.block(m, 'step', c0 - 2, c1 + 2, 0, FLOOR, FRONT_D, f['d2'] + 2)
    for sd in (s0 + 3.5, s1 - 3.5):                         # end doors (U126 shows one at the left end)
        side.panel(m, 'door', [(sd - 3, FLOOR), (sd + 3, FLOOR), (sd + 3, FD['SDH']), (sd - 3, FD['SDH'])], FRONT_D + 0.06)
    return s0, s1


def openings(m):
    for key, side in sides().items():
        busy = []
        for kind, v in SIDE_DOORS[key]:
            s = door_s(side, key, v)
            if kind == 'front':
                busy.append(frontispiece(m, side))
            else:
                door(m, side, s, kind); busy.append((s - 6, s + 6))
        # windows on the bay grid, anchored on the first door, clear of corners and doors
        anchor = door_s(side, key, SIDE_DOORS[key][0][1])
        k0 = math.floor((14 - anchor) / BAY); k1 = math.ceil((side.len - 14 - anchor) / BAY)
        for k in range(k0, k1 + 1):
            sc = anchor + k * BAY
            if sc - WIN_W / 2 < 13 or sc + WIN_W / 2 > side.len - 13:
                continue
            if any(a - WIN_W / 2 < sc < b + WIN_W / 2 for a, b in busy):
                continue
            window(m, side, sc)
        for k in range(k0, k1 + 2):                         # pilaster strips between the bays
            sp = anchor + (k - 0.5) * BAY
            if 12 < sp < side.len - 12 and not any(a - 1 < sp < b + 1 for a, b in busy):
                side.block(m, 'stucco', sp - 0.8, sp + 0.8, 0, CANOPY_TOP, 0, 0.35)
            if 12 < sp < side.len - 12 and not any(a - 1 < sp < b + 1 for a, b in busy if b - a > 20):   # a flagpole over each pier
                c = side.P(sp, PAR, -0.6)
                m.cyl('pole', (c[0], PAR, c[2]), (c[0], PAR + POLE_H, c[2]), 0.2, seg=8, cap='pole')
                m.cyl('pole', (c[0], PAR + POLE_H, c[2]), (c[0], PAR + POLE_H + 0.7, c[2]), 0.4, seg=8, cap='pole')


# ---------------------------------------------------------------- shell
def ring_segments(outline, off_out, off_in):
    """Hexahedra around a closed outline (clockwise), between offsets off_in (negative = inside) and off_out."""
    pts = np.array(outline)
    n = len(pts)
    normals = []
    for i in range(n):
        d = pts[(i + 1) % n] - pts[i]; d /= np.linalg.norm(d); normals.append(np.array([d[1], -d[0]]))
    vn = [(normals[i - 1] + normals[i]) / np.linalg.norm(normals[i - 1] + normals[i]) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        yield pts[i], pts[j], vn[i], vn[j]


def band(m, mat, outline, y0, y1, o_in, o_out):
    for p, q, ni, nj in ring_segments(outline, o_out, o_in):
        c = [p + ni * o_in, q + nj * o_in, q + nj * o_out, p + ni * o_out]
        hexa(m, mat, [(c[k][0], y0, c[k][1]) for k in range(4)] + [(c[k][0], y1, c[k][1]) for k in range(4)])


def shell(m):
    w = plan.wall_outline(8)
    band(m, 'stucco', w, 0, CANOPY_TOP, -WALL_T, 0)                       # walls
    band(m, 'plinth', w, 0, 3.0, -0.2, 0.25)                              # base course
    band(m, 'trim', w, WIN_SILL - 1.2, WIN_SILL - 0.6, -0.1, 0.3)          # string course under the windows
    band(m, 'stucco', w, CANOPY_TOP, PAR - 0.8, -1.0, 0)                  # parapet
    band(m, 'trim', w, PAR - 0.8, PAR, -1.2, 0.35)                        # parapet cap
    band(m, 'trim', w, CANOPY_TOP - 1.0, CANOPY_TOP, -0.1, 0.25)          # moulding where the canopy meets the wall
    # the eave canopy: metal skirt from the wall at CANOPY_TOP out and down, all round
    for p, q, ni, nj in ring_segments(w, 0, 0):
        a, b = p, q
        a2, b2 = p + ni * CANOPY_OUT, q + nj * CANOPY_OUT
        face(m, 'canopy', [(a[0], CANOPY_TOP, a[1]), (b[0], CANOPY_TOP, b[1]), (b2[0], CANOPY_TOP - 2.4, b2[1]), (a2[0], CANOPY_TOP - 2.4, a2[1])], (0, 1, 0))
        face(m, 'trim', [(a2[0], CANOPY_TOP - 2.4, a2[1]), (b2[0], CANOPY_TOP - 2.4, b2[1]), (b2[0], CANOPY_TOP - 3.2, b2[1]), (a2[0], CANOPY_TOP - 3.2, a2[1])],
             (ni[0] + nj[0], 0, ni[1] + nj[1]))
        face(m, 'trim', [(a[0], CANOPY_TOP - 3.2, a[1]), (b[0], CANOPY_TOP - 3.2, b[1]), (b2[0], CANOPY_TOP - 3.2, b2[1]), (a2[0], CANOPY_TOP - 3.2, a2[1])], (0, -1, 0))
    # brackets under the canopy, about every 7 ft (three to a bay)
    per = np.concatenate([[0], np.cumsum([np.linalg.norm(np.array(w[(i + 1) % len(w)]) - np.array(w[i])) for i in range(len(w))])])
    for s in np.arange(3.0, per[-1], 7.2):
        i = int(np.searchsorted(per, s) - 1); p = np.array(w[i]); q = np.array(w[(i + 1) % len(w)])
        d = (q - p) / np.linalg.norm(q - p); nrm = np.array([d[1], -d[0]]); c = p + d * (s - per[i])
        b0, b1 = c - d * 0.25, c + d * 0.25
        hexa(m, 'trim', [(b0[0], BRACKET, b0[1]), (b1[0], BRACKET, b1[1]), (b1[0] + nrm[0] * 3.2, CANOPY_TOP - 3.2, b1[1] + nrm[1] * 3.2),
                         (b0[0] + nrm[0] * 3.2, CANOPY_TOP - 3.2, b0[1] + nrm[1] * 3.2)] +
             [(b0[0], CANOPY_TOP - 3.2, b0[1]), (b1[0], CANOPY_TOP - 3.2, b1[1]), (b1[0] + nrm[0] * 3.2, CANOPY_TOP - 3.0, b1[1] + nrm[1] * 3.2),
              (b0[0] + nrm[0] * 3.2, CANOPY_TOP - 3.0, b0[1] + nrm[1] * 3.2)])


def corners_detail(m):
    """Rounded corner piers: an oculus and a narrow window (U126, JW129)."""
    w = plan.wall_outline(8)
    for ci in range(4):
        p = np.array(w[ci * 9 + 4]); q = np.array(w[ci * 9 + 5]); d = (q - p) / np.linalg.norm(q - p); nrm = np.array([d[1], -d[0]])
        c = p + nrm * 0.1
        ring = [(c[0] + d[0] * 1.8 * math.cos(a), OC_Y + 1.8 * math.sin(a), c[1] + d[1] * 1.8 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
        face(m, 'glass', ring, (nrm[0], 0, nrm[1]))
        m.cyl('trim', (c[0], OC_Y, c[1]), (c[0] + nrm[0] * 0.4, OC_Y, c[1] + nrm[1] * 0.4), 2.3, seg=16, cap=None)
        face(m, 'glass', [(c[0] - d[0] * 1.0, 16.0, c[1] - d[1] * 1.0), (c[0] + d[0] * 1.0, 16.0, c[1] + d[1] * 1.0),
                          (c[0] + d[0] * 1.0, 27.0, c[1] + d[1] * 1.0), (c[0] - d[0] * 1.0, 27.0, c[1] - d[1] * 1.0)], (nrm[0], 0, nrm[1]))


def roof(m):
    """Composition roof behind the parapet: low hip rising to the Sanborn's 48 ft (not seen in any photo)."""
    w = plan.wall_outline(4)
    inner = [np.array(p) for p in w]
    ctr = np.mean(inner, axis=0)
    y_edge, y_top = CANOPY_TOP + 1.5, 48.0
    sh = [ctr + (p - ctr) * 0.12 for p in inner]
    for i in range(len(inner)):
        j = (i + 1) % len(inner)
        a, b, c2, d2 = inner[i], inner[j], sh[j], sh[i]
        face(m, 'roof', [(a[0], y_edge, a[1]), (b[0], y_edge, b[1]), (c2[0], y_top, c2[1]), (d2[0], y_top, d2[1])], (0, 1, 0))
    face(m, 'roof', [(p[0], y_top, p[1]) for p in sh], (0, 1, 0))


def entrance_pavilion(m):
    """The A-frame entrance on the south-west centre entrance, facing the Agricultural Building (author; photo of the
    entrance). A one-storey porch juts from the wider block; the tower rises off it to an A-frame roof whose peak is
    level with the roof flag tops, with a pyramid roof merged into each side of the A-frame at its foot. The rear of
    the A-frame and of both pyramids is flush with the main wall line (author, v5). Three flags: one per pyramid and one
    on the A-frame. Sizes judged from the photo; the porch follows the plan (columns 22.5 ft apart, 9.4 ft out)."""
    side = sides()['SW']
    f = plan.FRONT
    c0, c1 = sorted((door_s(side, 'SW', f['c0']), door_s(side, 'SW', f['c1'])))
    n2 = side.n; t2 = side.t
    c = np.array(side.P((c0 + c1) / 2, 0, 0))[[0, 2]]          # on the wall line, centred on the porch
    def Q(u, y, v):                                            # u along the side, v out from the main wall
        p = c + t2 * u + n2 * v
        return (p[0], y, p[1])
    def box(mat, u0, u1, y0, y1, v0, v1):
        cc = [Q(u0, y0, v0), Q(u1, y0, v0), Q(u1, y0, v1), Q(u0, y0, v1)]
        hexa(m, mat, cc + [(q[0], y1, q[2]) for q in cc])
    fr = np.array([n2[0], 0, n2[1]])
    d1, d2 = FRONT_D, f['d2']
    hw = PAV_HW
    # one-storey porch: solid ends, two columns, an entablature it shares with the tower above
    pw, PT = 12.4, 22.5
    box('step', -pw - 1, pw + 1, 0, FLOOR, d1, d2 + 1.5)
    for e in (-1, 1):
        box('stucco', e * pw - 3.0 * e, e * pw, FLOOR, PT, d1, d2)
    for u in (-pw + 4.5, pw - 4.5):
        p = Q(u, 0, d2 - 1.2)
        m.cyl('trim', (p[0], FLOOR, p[2]), (p[0], PT, p[2]), 0.9, seg=14, cap='trim')
    box('trim', -pw, pw, PT, PT + 2.0, d1, d2)
    # on the porch roof: a post with a ball finial at each front corner and a rail between them, like the other doors'
    # pilasters (author's photo of the entrance)
    yt = PT + 2.0
    for e in (-1, 1):
        u = e * (pw - 1.5)
        box('stucco', u - 0.9, u + 0.9, yt, yt + 2.2, d2 - 2.4, d2 - 0.6)
        p = Q(u, 0, d2 - 1.5)
        m.cyl('trim', (p[0], yt + 2.2, p[2]), (p[0], yt + 2.9, p[2]), 0.55, seg=10, cap='trim')
        m.cyl('trim', (p[0], yt + 2.9, p[2]), (p[0], yt + 5.0, p[2]), 1.3, seg=12, cap='trim')
    box('trim', -pw + 2.4, pw - 2.4, yt + 1.2, yt + 1.7, d2 - 1.8, d2 - 1.2)
    face(m, 'door', [Q(-3.5, FLOOR, d1 + 0.06), Q(3.5, FLOOR, d1 + 0.06), Q(3.5, 15.0, d1 + 0.06), Q(-3.5, 15.0, d1 + 0.06)], fr)
    face(m, 'glass', [Q(-3.5, 15.5, d1 + 0.06), Q(3.5, 15.5, d1 + 0.06), Q(3.5, 20.5, d1 + 0.06), Q(-3.5, 20.5, d1 + 0.06)], fr)
    # A-frame across the middle of the block: eaves at the parapet cap, 40 ft wide, peak level with the flag tops;
    # rear on the main wall line, front just past the block face (author's markup, v6)
    top = PAR + POLE_H
    aw, ye = 20.0, PAR + 0.8
    v0, v1 = 0.0, f['d2'] + 0.8                                 # out just past the porch (author, v7)
    for e in (-1, 1):
        face2(m, 'canopy', [Q(e * aw, ye, v0), Q(e * aw, ye, v1), Q(0, top, v1), Q(0, top, v0)],
             np.array(Q(e, 0, 0)) - np.array(Q(0, 0, 0)) + np.array([0, 2, 0]))
    for v, s_ in ((d1, 1), (0.3, -1)):                                  # gable wall flush with the block
        face(m, 'stucco', [Q(-aw + 1.0, ye, v), Q(aw - 1.0, ye, v), Q(0, top - 0.8, v)], fr * s_)
    # round window in the gable, just above the eave line (author, v7)
    cy, r = PAR + 3.5, 4.3
    ring = [Q(r * math.cos(t), cy + r * math.sin(t), d1 + 0.06) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    face(m, 'glass', ring, fr)
    for k in range(24):
        t0, t1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        face(m, 'trim', [Q(r * math.cos(t0), cy + r * math.sin(t0), d1 + 0.1), Q(r * math.cos(t1), cy + r * math.sin(t1), d1 + 0.1),
                         Q((r + 0.7) * math.cos(t1), cy + (r + 0.7) * math.sin(t1), d1 + 0.1), Q((r + 0.7) * math.cos(t0), cy + (r + 0.7) * math.sin(t0), d1 + 0.1)], fr)
    # a pyramid roof at each end of the block, between the A-frame eave and the block corner
    pyr = []
    for e in (-1, 1):
        u, hu = e * 26.6, 6.5
        ye_p, apex, vc = PAR + 0.8, PAR + 6.6, v1 / 2
        ring = [(u - hu, v0), (u + hu, v0), (u + hu, v1), (u - hu, v1)]
        for i in range(4):
            (a0, b0), (a1, b1) = ring[i], ring[(i + 1) % 4]
            nrm = np.array(Q((a0 + a1) / 2 - u, 0, (b0 + b1) / 2 - vc)) - np.array(Q(0, 0, 0))
            face2(m, 'canopy', [Q(a0, ye_p, b0), Q(a1, ye_p, b1), Q(u, apex, vc)], nrm / np.linalg.norm(nrm) * 3 + np.array([0, 2, 0]))
        pyr.append(Q(u, apex, vc))
    for b0 in pyr + [Q(0, top, (v0 + v1) / 2)]:                     # three flags, in the row of the roof flags
        m.cyl('pole', b0, (b0[0], b0[1] + POLE_H, b0[2]), 0.2, seg=8, cap='pole')
        m.cyl('pole', (b0[0], b0[1] + POLE_H, b0[2]), (b0[0], b0[1] + POLE_H + 0.7, b0[2]), 0.4, seg=8, cap='pole')


def interior(m):
    w = plan.wall_outline(4)
    ctr = np.mean(np.array(w), axis=0)
    pts = [ctr + (np.array(p) - ctr) * 0.995 for p in w]
    face(m, 'floor', [(p[0], FLOOR, p[1]) for p in pts], (0, 1, 0))


def ground(m):
    face(m, 'ground', [(-XR - 50, -0.05, -50), (XR + 50, -0.05, -50), (XR + 50, -0.05, D + 50), (-XR - 50, -0.05, D + 50)], (0, 1, 0))


def build():
    m = Mesh(MATS)
    for fn in (ground, shell, corners_detail, openings, roof, entrance_pavilion, interior):
        fn(m)
    return m


if __name__ == '__main__':
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'manufactures.glb', D / 2, 'ManufacturesBuilding1905', 'manufactures-model/build_manufactures.py')
    print(f'manufactures.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    pl, poly, san = place.fit(plan.ground_outline(), D / 2, 61, 'N')
    pl['grade_ft'] = GRADE
    pl['grade_note'] = 'Sanborn 85-88 round the building and the door sills in JWpic-000129 and b228 00126 (scripts/manuf_ground.py)'
    import manuf_ground; pl.update(manuf_ground.placement(pl))
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'name': 'Manufactures Building (model ground outline)'},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in poly.exterior.coords]]}}]},
              open(out / 'manufactures_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'], pl['rotation_ccw_deg'])

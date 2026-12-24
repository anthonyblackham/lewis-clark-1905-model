"""Parametric model of the 1905 Foreign Palace (Foreign Exhibits Building), fair-time state.

Plan: scripts/plan.py (the June 1905 Sanborn footprint, symmetrised; the catalogue plan n117 agrees). Heights:
data/fitted_dims.json and the probes in scripts/camera_match.py (JWpic-000128, OSU lantern slides 49-12 and 49-13).
Writes ../out/foreign.glb, ../out/placement.json and ../out/foreign_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the building from its middle (south-east +), Z across from the north-east side,
Y up from grade. GLB in metres, centred on (0, W/2) at grade, -Z = north-east.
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
LW, EW, CT = plan.LONG_WALL, plan.END_WALL, plan.CT
EAVE = FD['EAVE']             # 49.1 roof edge (Sanborn: 46 to the eaves)
OV = 4.0                      # eave overhang (fit 8.9 with the brackets; the roofing itself kept shorter)
RIDGE = 71.0                  # monitor ridge (OSU 49-12 probes 70-75)
FLAT = 56.5                   # flat deck where the lower roof stops (Sanborn: 56 to the top; author's markup)
MON_HW = 12.2                 # monitor half-width (author's markup)
MON_END = 10.0                # monitor ends this far in from the hall ends (JWpic-000128)
TC = FD['TC']                 # 54.0 corner towers: corbel table under the belvedere
BELV = 62.0                   # belvedere arcade top (OSU 49-12 probe 60)
TAP = FD['TAP']               # 81.6 corner tower cap apex
CAP_OV = 6.0                  # tower cap overhang
LE = FD['LE']                 # 44.3 end loggia: eave
ARCH = FD['ARCH']             # 47.5 centre pavilion: crown of the great arch
PTOP = FD['PTOP']             # 81.1 centre pavilion: top of the balustrade
PTAP = FD['PTAP']             # 102.5 centre pavilion towers: cap apex (Sanborn: towers up to 102)
WIN_SILL, WIN_TOP, WIN_W = 12.9, 29.7, 9.0    # long-wall windows (OSU 49-12 probes)
BAY = 18.5                    # window bay (OSU 49-12 probes)
MED_Y = 39.4                  # round medallion windows in the frieze
GRADE = 90.6                  # floor 94.2 (sunken-gardens-model/scripts/court.py has the evidence; was 94.5, the pre-fair survey's median)
PH = plan.PAV_HALF
PTW = 17.2                    # pavilion towers (Z01530; the catalogue plan says about 17; plan.PAV_T keeps the Sanborn's outline)
C1 = 58.4                     # lower cornice of the pavilion front (Z01530)
AY, AR = 22.8, (28.2, 24.4, 20.6)     # the great arch: springing, and the radii of its steps
REC, FL = 4.2, 3.6            # the porch's depth (as far as the hall's wall behind allows), its floor
HOOD, HY = 6.1, 75.0          # round hoods over the tower niches

MATS = {
    'stucco':  ([0.90, 0.89, 0.85, 1], 0.9),
    'plinth':  ([0.76, 0.74, 0.70, 1], 0.9),
    'trim':    ([0.96, 0.95, 0.92, 1], 0.8),
    'roof':    ([0.24, 0.26, 0.29, 1], 0.6),    # main and loggia roofs: dark grey (coloured view, author 2026-12-14)
    'cap':     ([0.66, 0.24, 0.14, 1], 0.8),    # tower caps and hoods: red (same view)
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'dark':    ([0.16, 0.15, 0.14, 1], 0.9),    # open arcades in shadow
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'step':    ([0.72, 0.71, 0.68, 1], 0.95),
    'floor':   ([0.58, 0.48, 0.36, 1], 0.9),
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


def box_uw(m, mat, u0, u1, y0, y1, w0, w1):
    m.box(mat, X(u0), X(u1), y0, y1, w0, w1)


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


def arched_window(m, wall, sc, sill, top, w, mat='glass'):
    h = w / 2; spring = top - h
    wall.panel(m, mat, [(sc - h, sill), (sc + h, sill)] + arch_pts(sc, h, spring)[1:-1])
    wall.block(m, 'trim', sc - h - 1.0, sc + h + 1.0, sill - 0.9, sill - 0.2, 0, 0.7)


def roundel(m, wall, sc, y, r, mat='glass'):
    wall.panel(m, mat, [(sc + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)])
    wall.panel(m, 'trim', [(sc + (r + 1.2) * math.cos(t), y + (r + 1.2) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0.03)


def pyramid(m, mat, cx, cz, half, y0, apex):
    c = [(cx - half, y0, cz - half), (cx + half, y0, cz - half), (cx + half, y0, cz + half), (cx - half, y0, cz + half)]
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        mid = np.array([(a[0] + b[0]) / 2 - cx, 0.5, (a[2] + b[2]) / 2 - cz])
        face(m, mat, [a, b, (cx, apex, cz)], mid, two=True)


def belvedere(m, cx, cz, half, y0, y1, apex, ov):
    """Open arcaded belvedere on a tower: corner piers, arcade in shadow, balustrade, a hipped cap and a flagpole."""
    p = 1.6
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.box('stucco', cx + sx * half - (p if sx > 0 else 0), cx + sx * half + (0 if sx > 0 else p), y0, y1,
                  cz + sz * half - (p if sz > 0 else 0), cz + sz * half + (0 if sz > 0 else p))
    m.box('stucco', cx - half + .3, cx + half - .3, y0, y1 - 1.5, cz - half + .3, cz + half - .3)
    n = 3 if half < 10 else 4; w = (2 * half - 2 * p) / n                                                  # arched openings: 3 on the portal towers, 4 on the corner ones (Z01529, Z01530)
    for a, b, nn in (((-1, -1), (1, -1), (0, -1)), ((1, 1), (-1, 1), (0, 1)), ((-1, 1), (-1, -1), (-1, 0)), ((1, -1), (1, 1), (1, 0))):
        wl = Wall((cx + a[0] * (half - .3) + X0, cz + a[1] * (half - .3)), (cx + b[0] * (half - .3) + X0, cz + b[1] * (half - .3)), nn); r = w * .36
        for k in range(n): c = p - .3 + w * (k + .5); wl.panel(m, 'dark', [(c - r, y0 + 2), (c + r, y0 + 2)] + arch_pts(c, r, y1 - 2.4 - r, 10), .1)
    m.box('trim', cx - half - 0.4, cx + half + 0.4, y0, y0 + 3.0, cz - half - 0.4, cz + half + 0.4)       # balustrade
    m.box('stucco', cx - half, cx + half, y1 - 1.5, y1, cz - half, cz + half)
    pyramid(m, 'cap', cx, cz, half + ov, y1, apex); q = half + ov
    face(m, 'trim', [(cx - q, y1 - .05, cz - q), (cx + q, y1 - .05, cz - q), (cx + q, y1 - .05, cz + q), (cx - q, y1 - .05, cz + q)], (0, -1, 0))      # the boarded soffit, pale at night
    m.cyl('pole', (cx, apex - 0.5, cz), (cx, apex + 26, cz), 0.2, seg=6, cap='pole')


# ---------------------------------------------------------------- masses

def hall(m):
    """Main hall between the end loggias, with a gabled metal roof, the long-wall windows, frieze roundels and brackets."""
    box_uw(m, 'stucco', EW, L - EW, 0, EAVE, LW, W - LW)
    for wall in long_walls():
        wall.block(m, 'plinth', 0, wall.len, 0, 3.0, -0.2, 0.4)
        wall.block(m, 'trim', 0, wall.len, WIN_TOP + 3.0, WIN_TOP + 3.8, 0, 0.5)       # string course
        n = int(wall.len // BAY); start = (wall.len - (n - 1) * BAY) / 2
        for k in range(n):
            sc = start + k * BAY
            arched_window(m, wall, sc, WIN_SILL, WIN_TOP, WIN_W)
            roundel(m, wall, sc, MED_Y, 1.8)
            for e in (-1, 1):                                  # paired brackets under the eave
                wall.block(m, 'trim', sc + e * BAY / 2 - 0.5, sc + e * BAY / 2 + 0.5, EAVE - 6.0, EAVE, 0, OV * 0.9)
    # roof: a low hipped band from the eaves up to a flat deck at FLAT, and a gabled monitor down the middle
    # carrying the slope on up to the ridge (author's markup; photos of the north-east side and JWpic-000128)
    slope = (RIDGE - EAVE) / ((W - 2 * LW) / 2 + OV)
    run = (FLAT - EAVE) / slope
    e = [(X(EW) - OV, LW - OV), (X(L - EW) + OV, LW - OV), (X(L - EW) + OV, W - LW + OV), (X(EW) - OV, W - LW + OV)]
    d = [(e[0][0] + run, e[0][1] + run), (e[1][0] - run, e[1][1] + run), (e[2][0] - run, e[2][1] - run), (e[3][0] + run, e[3][1] - run)]
    for i in range(4):
        j = (i + 1) % 4
        q = [(e[i][0], EAVE, e[i][1]), (e[j][0], EAVE, e[j][1]), (d[j][0], FLAT, d[j][1]), (d[i][0], FLAT, d[i][1])]
        mid = np.mean(np.array(q), 0)
        face(m, 'roof', q, np.array([mid[0] / 40, 1, (mid[2] - W / 2) / 40]), two=True)
    face(m, 'roof', [(x, FLAT, z) for x, z in d], (0, 1, 0))
    mw = MON_HW; mt = RIDGE - slope * mw                # monitor wall top, on the original slope
    m0, m1 = X(EW + MON_END), X(L - EW - MON_END)
    for sz in (-1, 1):
        z = W / 2 + sz * mw
        face(m, 'stucco', [(m0, FLAT, z), (m1, FLAT, z), (m1, mt, z), (m0, mt, z)], (0, 0, sz))
        face(m, 'dark', [(m0 + 2, FLAT + 2.5, z + sz * 0.05), (m1 - 2, FLAT + 2.5, z + sz * 0.05), (m1 - 2, mt - 1.5, z + sz * 0.05),
                         (m0 + 2, mt - 1.5, z + sz * 0.05)], (0, 0, sz))                                   # clerestory
        face(m, 'roof', [(m0 - 1, mt - 0.4, z + sz * 1.0), (m1 + 1, mt - 0.4, z + sz * 1.0), (m1 + 1, RIDGE, W / 2), (m0 - 1, RIDGE, W / 2)],
             (0, 1, sz), two=True)
    for x, sx in ((m0, -1), (m1, 1)):
        face(m, 'stucco', [(x, FLAT, W / 2 - mw), (x, FLAT, W / 2 + mw), (x, mt, W / 2 + mw), (x, RIDGE, W / 2), (x, mt, W / 2 - mw)], (sx, 0, 0))
    m.cyl('trim', (m0 - 1, RIDGE + 0.3, W / 2), (m1 + 1, RIDGE + 0.3, W / 2), 0.5, seg=6, cap=None)


DOOR_X, DOOR_LAND = 117.9, 13.0      # side doors: from the middle of the building; the landing's depth


def long_walls():
    p0, p1 = X0 - PH, X0 + PH
    return [Wall((CT, LW), (p0, LW), (0, -1)), Wall((p1, LW), (L - CT, LW), (0, -1)),
            Wall((CT, W - LW), (p0, W - LW), (0, 1)), Wall((p1, W - LW), (L - CT, W - LW), (0, 1))]


def corner_towers(m):
    for cu in (0, L):
        for cw in (0, W):
            u0, u1 = sorted((cu, cu + (CT if cu == 0 else -CT))); w0, w1 = sorted((cw, cw + (CT if cw == 0 else -CT)))
            box_uw(m, 'stucco', u0, u1, 0, TC, w0, w1)
            box_uw(m, 'plinth', u0 - 0.3, u1 + 0.3, 0, 3.0, w0 - 0.3, w1 + 0.3)
            box_uw(m, 'trim', u0 - 0.8, u1 + 0.8, TC - 2.5, TC, w0 - 0.8, w1 + 0.8)        # corbel table
            cx, cz = X((u0 + u1) / 2), (w0 + w1) / 2
            belvedere(m, cx, cz, CT / 2 - 1.0, TC, BELV + 2.0, TAP, CAP_OV)
            # windows: an arched window on each outer face, a row of small windows above with a balcony
            for wall in (Wall((u0, w0), (u1, w0), (0, -1)), Wall((u1, w1), (u0, w1), (0, 1)),
                         Wall((u0, w1), (u0, w0), (-1, 0)), Wall((u1, w0), (u1, w1), (1, 0))):
                arched_window(m, wall, wall.len / 2, 8.0, 22.0, 9.0)
                for k in range(5):
                    arched_window(m, wall, wall.len / 2 + (k - 2) * 3.4, 33.0, 39.0, 2.2)
                wall.block(m, 'trim', wall.len / 2 - 9, wall.len / 2 + 9, 31.0, 32.2, 0, 3.0)     # balcony
                face(m, 'cap', [wall.P(wall.len / 2 - 8, 26.5, 0), wall.P(wall.len / 2 + 8, 26.5, 0),
                                 wall.P(wall.len / 2 + 8, 23.5, 4.5), wall.P(wall.len / 2 - 8, 23.5, 4.5)],
                     np.array([0, 1, 0]) + wall.out3(), two=True)                              # window hood


def loggias(m):
    """Open three-arch loggia at each end between the towers, flush with the tower faces (JW128, OSU 49-12)."""
    for end in (0, 1):
        uf = 0.0 if end == 0 else L
        n = (-1, 0) if end == 0 else (1, 0)
        wall = Wall((uf, W - CT), (uf, CT), n) if end == 0 else Wall((uf, CT), (uf, W - CT), n)
        ub, uo = sorted((uf, EW if end == 0 else L - EW))
        # front: piers and upper wall, with the three arches open into a shadowed loggia
        span = wall.len; aw = 15.0; spring = 30.0
        centres = [span / 2 + k * 20.0 for k in (-1, 0, 1)]
        prof = [(0, 0), (span, 0), (span, LE - 1)]
        prof += [(0, LE - 1)]
        box_uw(m, 'dark', ub + 1.0, uo - 1.0, 0, spring + aw / 2, CT, W - CT)
        # upper wall
        wall.block(m, 'stucco', 0, span, spring + aw / 2, LE - 1, -1.5, 0)
        for s0, s1 in [(0, centres[0] - aw / 2)] + [(centres[i] + aw / 2, centres[i + 1] - aw / 2) for i in range(2)] + [(centres[2] + aw / 2, span)]:
            wall.block(m, 'stucco', s0, s1, 0, spring + aw / 2, -1.5, 0)
        for c in centres:
            pts = [(c - aw / 2, spring)] + [(c + aw / 2 * math.cos(t), spring + aw / 2 * math.sin(t)) for t in np.linspace(math.pi, 0, 10)][1:-1] + [(c + aw / 2, spring)]
            for (s_a, y_a), (s_b, y_b) in zip(pts[:-1], pts[1:]):           # spandrels above each arch
                wall.panel(m, 'stucco', [(s_a, y_a), (s_b, y_b), (s_b, spring + aw / 2 + 0.01), (s_a, spring + aw / 2 + 0.01)], 0.0)
            roundel(m, wall, c, 37.0, 2.0)
        if end:                                                                    # southeast: five low steps the whole width (JWpic-000128)
            for k in range(5): wall.block(m, 'step', 0.5, span - .5, -1.5, 3.0 - .5 * k, 0, 2.0 + 1.1 * k)
        else:                                                                      # northwest: a solid front, a tall flight in the southwest bay (b225 00912)
            a_, b_ = centres[0] - aw / 2, centres[0] + aw / 2; wall.block(m, 'stucco', b_, span - .5, -4.0, 3.0, 0, 5.0); wall.block(m, 'trim', b_, span - .5, 3.0, 3.3, 0, 5.2); wall.block(m, 'stucco', .5, a_, -4.0, 3.0, 0, 5.0)
            for k in range(11): wall.block(m, 'step', a_, b_, -4.0, 3.0 - .52 * k, 0, 1.0 + 1.0 * k)
            for q in (a_, b_ - 1.2): m.prism('stucco', [(wall.P(q, 0, 0)[0], -4.0), (wall.P(q, 0, 12.5)[0], -4.0), (wall.P(q, 0, 12.5)[0], -1.6), (wall.P(q, 0, 1.0)[0], 4.2), (wall.P(q, 0, 0)[0], 4.2)], 'z', *sorted((wall.P(q, 0)[2], wall.P(q + 1.2, 0)[2])))
        # hip roof over the loggia, rising back to the hall gable
        y0, y1 = LE, LE + 8.0
        a = [(X(ub - (1 if end == 0 else -1) * 0 - (2 if end == 0 else 0)), CT), (X(uo + (2 if end == 1 else 0)), CT)]
        uo_x = X(uf) + (-2.0 if end == 0 else 2.0); ui_x = X(EW if end == 0 else L - EW)
        face(m, 'roof', [(uo_x, y0, CT), (uo_x, y0, W - CT), (ui_x, y1, W - CT - 4), (ui_x, y1, CT + 4)],
             (-1 if end == 0 else 1, 1, 0), two=True)


def pavilion(m):
    """Centre transept across the building, on each long side a deep arched portal between two towers. Refitted 2026-12-22 to the
    night photograph UO PH037 b228 Z01530 (nearly square on, 6.39 px/ft over the Sanborn's 94.8 ft front) and UW AWC2801: 17 ft towers,
    two cornices with a gallery of three times five arches between, the stepped arch with three doorways behind it."""
    u0, u1 = X0 - PH, X0 + PH
    fw, bw = plan.PAV_MW, W - plan.PAV_MW
    box_uw(m, 'stucco', u0 + 0.5, u1 - 0.5, 0, PTOP - 4.0, fw + REC, bw - REC)
    for a0, a1, b0, b1 in ((u0 + 0.8, u1 - 0.8, fw + 0.4, fw + 1.4), (u0 + 0.8, u1 - 0.8, bw - 1.4, bw - 0.4),
                           (u0 + 0.8, u0 + 1.8, fw + 0.4, bw - 0.4), (u1 - 1.8, u1 - 0.8, fw + 0.4, bw - 0.4)):
        box_uw(m, 'trim', a0, a1, PTOP - 4.0, PTOP, b0, b1)                               # balustrade
    face(m, 'roof', [(X(u0 + 1), PTOP - 3.95, fw + 1), (X(u1 - 1), PTOP - 3.95, fw + 1), (X(u1 - 1), PTOP - 3.95, bw - 1),
                     (X(u0 + 1), PTOP - 3.95, bw - 1)], (0, 1, 0))                        # flat deck
    for u, su in ((u0 + .5, -1), (u1 - .5, 1)):                                           # the two cornices run on round the sides
        for y0, y1, d in ((C1 - 2.2, C1 + 1.6, 1.4), (PTOP - 5.5, PTOP - 4.0, 1.2)):
            box_uw(m, 'trim', *sorted((u, u + su * d)), y0, y1, fw, bw)
        box_uw(m, 'stucco', *sorted((u, u - su * 2)), 0, PTOP - 4.0, fw + .1, bw - .1)
    for side in (0, 1):
        n = (0, -1) if side == 0 else (0, 1)
        wf = fw if side == 0 else bw
        wall = Wall((u0, wf), (u1, wf), n) if side == 0 else Wall((u1, wf), (u0, wf), n)
        mid = wall.len / 2; R0, R1, R2 = AR
        arc = lambda r, k=25: [(mid + r * math.cos(t), AY + r * math.sin(t)) for t in np.linspace(0, math.pi, k)]      # noqa: E731,B023
        # the front, cut round the arch; two steps back to the doors
        top = PTOP - 4.0
        for e in (-1, 1): wall.panel(m, 'stucco', [(mid + e * R0, 0), (mid + e * (PH - PTW + .5), 0), (mid + e * (PH - PTW + .5), AY), (mid + e * R0, AY)], 0)
        o = arc(R0); xs = PH - PTW + .5
        for (sa, ya), (sb, yb) in zip(o, o[1:]): wall.panel(m, 'stucco', [(sa, ya), (sb, yb), (sb, top), (sa, top)], 0)
        for e in (-1, 1): wall.panel(m, 'stucco', [(mid + e * R0, AY), (mid + e * xs, AY), (mid + e * xs, top), (mid + e * R0, top)], 0)
        for ro, ri, d in ((R0, R1, .25), (R1, R2, -2.4)):                                  # the carved rings and their returns
            po, pi = ([(mid + ro, 0)] + arc(ro) + [(mid - ro, 0)]), ([(mid + ri, 0)] + arc(ri) + [(mid - ri, 0)]); back = -2.4 if ri == R1 else -REC
            for k in range(len(po) - 1):
                wall.panel(m, 'plinth' if ro == R0 else 'trim', [po[k], po[k + 1], pi[k + 1], pi[k]], d)
                p, q = pi[k], pi[k + 1]; face(m, 'stucco', [wall.P(*p, d), wall.P(*q, d), wall.P(*q, back), wall.P(*p, back)], np.array(wall.P(mid, AY)) - np.array(wall.P((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)), two=True)
        z = -REC + .06                                                                     # the back of the porch: a fan window in three lights over three arched doorways
        for a, b in ((-15.4, -7.2), (-6.0, 6.0), (7.2, 15.4)):
            xs_ = np.linspace(a, b, 9); wall.panel(m, 'glass', [(mid + a, 31.0), (mid + b, 31.0)] + [(mid + x, max(31.05, 23.0 + math.sqrt(16.8 ** 2 - x * x))) for x in xs_[::-1]], z)
        for k in (-1, 0, 1):
            c = mid + 13.4 * k
            for r, mat, d in ((6.9, 'trim', .05), (5.7, 'glass', .1)): wall.panel(m, mat, [(c - r, FL), (c + r, FL)] + arch_pts(c, r, 21.6, 14), z + d)
            wall.panel(m, 'door', [(c - 5.7, FL), (c + 5.7, FL), (c + 5.7, 16.6), (c - 5.7, 16.6)], z + .15); wall.block(m, 'trim', c - 5.7, c + 5.7, 16.6, 17.4, z, z + .7)
        for e in (-1, 1): wall.block(m, 'trim', mid + e * 6.7 - .8, mid + e * 6.7 + .8, FL, 21.6, z, z + .9)
        wall.block(m, 'floor', mid - R2, mid + R2, 0, FL, -REC, 0)
        for k in range(9): wall.block(m, 'step', mid - R2 - 1, mid + R2 + 1, -3.0, FL - k * .62, 0, 1.1 * (k + 1))      # eight risers to the walk, between low piers (b225 00794)
        for e in (-1, 1): wall.block(m, 'stucco', mid + e * (R2 + 1), mid + e * (R2 + 6.6), -3.0, FL, 0, 6.6); wall.block(m, 'trim', mid + e * (R2 + 1), mid + e * (R2 + 6.8), FL, FL + .35, 0, 6.8)
        # lower cornice, gallery, upper cornice
        for y0, y1, d in ((C1 - 2.2, C1, .9), (C1, C1 + 1.6, 1.7), (PTOP - 7.2, PTOP - 5.5, .8), (PTOP - 5.5, PTOP - 4.0, 1.6)): wall.block(m, 'trim', mid - xs, mid + xs, y0, y1, 0, d)
        for k in (-1, 0, 1):
            for j in range(5): arched_window(m, wall, mid + k * 20.6 + (j - 2) * 3.35, C1 + 3.0, C1 + 9.6, 2.5, 'dark')
        for e in (-1, 1):
            wall.block(m, 'trim', mid + e * 10.3 - .8, mid + e * 10.3 + .8, C1 + 1.6, PTOP - 7.2, 0, 1.0)                 # pilaster between the groups
            for a in (-1.0, .4): wall.block(m, 'trim', mid + e * 10.3 + a - .3, mid + e * 10.3 + a + .9, C1 - 4.6, C1 - 2.2, 0, 1.3)     # brackets under both cornices
            for q in range(4):                                                                                            # the carved quatrefoil panels
                c = (mid + e * 23.2 + 2.3 * math.cos(q * math.pi / 2), 50.4 + 2.3 * math.sin(q * math.pi / 2)); wall.panel(m, 'plinth', [(c[0] + 2.4 * math.cos(t), c[1] + 2.4 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 12, endpoint=False)], .12 + .01 * q)
    for su in (u0, u1 - PTW):
        for side, sw in ((0, plan.PAV_TW), (1, W - plan.PAV_TW - PTW)):
            box_uw(m, 'stucco', su, su + PTW, 0, PTOP + 1.0, sw, sw + PTW)
            box_uw(m, 'trim', su - .9, su + PTW + .9, C1 - 1.4, C1 + 1.0, sw - .9, sw + PTW + .9)
            box_uw(m, 'trim', su - .7, su + PTW + .7, PTOP - 5.6, PTOP - 4.2, sw - .7, sw + PTW + .7)
            belvedere(m, X(su + PTW / 2), sw + PTW / 2, PTW / 2 - .5, PTOP + 1.0, PTOP + 13.0, PTAP, 4.0)
            wall = Wall((su, sw), (su + PTW, sw), (0, -1)) if side == 0 else Wall((su + PTW, sw + PTW), (su, sw + PTW), (0, 1)); c = PTW / 2
            for r0, r1, d in ((HOOD, HOOD - 1.7, 1.0),):                                                                  # the round hood over the niche, breaking the upper cornice
                for t0, t1 in zip(np.linspace(0, math.pi, 13), np.linspace(0, math.pi, 13)[1:]):
                    q = [(c + r * math.cos(t), HY + r * math.sin(t)) for r, t in ((r0, t0), (r0, t1), (r1, t1), (r1, t0))]; wall.panel(m, 'trim', q, d); face(m, 'trim', [wall.P(*q[0], d), wall.P(*q[1], d), wall.P(*q[1], 0), wall.P(*q[0], 0)], (0, 1, 0), two=True)
            wall.panel(m, 'stucco', [(c - 4.3, C1 + 1.0), (c + 4.3, C1 + 1.0)] + arch_pts(c, 4.3, HY, 14), .8); wall.panel(m, 'dark', [(c - 3.6, C1 + 1.0), (c + 3.6, C1 + 1.0)] + arch_pts(c, 3.6, HY, 14), .85)
            roundel(m, wall, c, HY + .4, 1.5, 'trim')
            for e in (-1, 1): wall.block(m, 'trim', c + e * 4.9 - .5, c + e * 4.9 + .5, C1 + 1.0, HY - 1.0, 0, 1.0)
            wall.block(m, 'trim', c - 2.4, c + 2.4, 5.0, 40.0, 0, .6); wall.block(m, 'trim', c - 3.1, c + 3.1, 40.0, 46.6, 0, 1.5); wall.block(m, 'trim', c - 4.9, c + 4.9, 46.6, 48.6, 0, 2.2)      # the great pilaster and its capital
            wall.block(m, 'plinth', c - 4.2, c + 4.2, 0, 5.0, 0, 1.4)


def side_doors(m):
    """One pair of doors under the fifth window from the corner in each long wall (catalogue floor plan n117; UO b216 00784, OSU 49-12,
    JWpic-000128): a landing straight out from the wall, six steps down, level side walls to the foot."""
    for wall in long_walls():
        s = abs(math.copysign(DOOR_X, wall.a[0]) - wall.a[0])
        wall.panel(m, 'trim', [(s - 3.7, FL), (s + 3.7, FL), (s + 3.7, 12.6), (s - 3.7, 12.6)], .45); wall.panel(m, 'door', [(s - 3.1, FL), (s + 3.1, FL), (s + 3.1, 12.0), (s - 3.1, 12.0)], .5)
        wall.block(m, 'stucco', s - 5.8, s + 5.8, -5.0, FL - .1, 0, DOOR_LAND); wall.block(m, 'floor', s - 5.8, s + 5.8, FL - .1, FL, 0, DOOR_LAND)
        for k in range(6): wall.block(m, 'step', s - 4.6, s + 4.6, -5.0, FL - .62 * (k + 1), DOOR_LAND + k, DOOR_LAND + k + 1)
        for e in (-1, 1):
            a, b = sorted((s + e * 4.6, s + e * 5.8)); wall.block(m, 'stucco', a, b, -5.0, FL + .3, 0, DOOR_LAND + 6.5); wall.block(m, 'trim', a - .2, b + .2, FL + .3, FL + .7, 0, DOOR_LAND + 6.7)


def interior(m):
    face(m, 'floor', [(X(EW) + 1, 3.0, LW + 1), (X(L - EW) - 1, 3.0, LW + 1), (X(L - EW) - 1, 3.0, W - LW - 1), (X(EW) + 1, 3.0, W - LW - 1)], (0, 1, 0))


def ground(m):
    face(m, 'ground', [(-X0 - 60, -0.05, -60), (X0 + 60, -0.05, -60), (X0 + 60, -0.05, W + 60), (-X0 - 60, -0.05, W + 60)], (0, 1, 0))


def build():
    m = Mesh(MATS)
    o = plan.outline_xz(); c = np.mean(o, 0)
    for (xa, za), (xb, zb) in zip(o, o[1:] + o[:1]): face(m, 'plinth', [(xa, -5, za), (xb, -5, zb), (xb, 0, zb), (xa, 0, za)], (zb - za, 0, xa - xb), two=True)   # the footing, down to the sloping ground
    for fn in (ground, hall, corner_towers, loggias, pavilion, side_doors, interior):
        fn(m)
    return m


if __name__ == '__main__':
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'foreign.glb', W / 2, 'ForeignPalace1905', 'foreign-model/build_foreign.py')
    print(f'foreign.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    pl, poly, san = place.fit(plan.outline_xz(), W / 2, 111, 'N')
    pl['grade_ft'] = GRADE
    pl['grade_note'] = 'floor 94.2: photos and the Sanborn together (sunken-gardens-model/scripts/court.py)'
    import foreign_ground; pl.update(foreign_ground.placement(GRADE))
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'name': 'Foreign Palace (model ground outline)'},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in poly.exterior.coords]]}}]},
              open(out / 'foreign_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'], pl['rotation_ccw_deg'])

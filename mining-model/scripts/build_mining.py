"""Parametric model of the 1905 Mining Building (Lewis and Clark Exposition), fair-time state (June 1905).

Reads ../data/dimensions.csv: the plan comes from the Official Catalogue floor plan (scaled to the Sanborn),
heights from the joint camera match of M864, JW124 and the catalogue view (scripts/camera_match.py).
Writes ../out/mining.glb, ../out/placement.json and ../out/mining_model_footprint_2913.geojson.

Frame (feet): X east from the middle of the main block, Y up from grade, Z south from the outer face of the
north wall. The GLB is in metres, centred on the main block (z = depth/2) at grade, -Z = north.
"""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
from mesh import Mesh, newell, write_glb  # noqa: E402
import mining_ground  # noqa: E402

RAW = {r['key']: r['value'] for r in csv.DictReader(open(ROOT / 'data' / 'dimensions.csv', encoding='utf-8'))}


def n(k):
    return float(RAW[k])


def nl(k):
    return [float(v) for v in RAW[k].split(',')]


W2, D = n('length') / 2, n('depth')
EAVE, OV, RIDGE, RL = n('eave'), n('eave_overhang'), n('ridge'), n('ridge_half')
DZ = n('deck_half')                       # half the deck's width across the building
BRK, SAG = n('flare_at'), n('flare_sag')  # the flare at the eaves: where up the slope it ends, and how far under the straight slope
CZ, CF = n('cross_z'), n('cross_foot')    # the entrance's cross hips: their peak's z, their feet's x
SOFFIT = EAVE - 1.2                    # underside of the boxed eave at the wall; fascia above it
FLOOR, PLINTH = n('floor'), n('plinth')
WT, WS, WX0, WX1 = n('win_top'), n('win_bottom'), n('win_x0'), n('win_x1')
PIER_X, PIER_W, PIER_D, PIER_TOP = nl('pier_x'), n('pier_w'), n('pier_d'), n('pier_top')
OC_Y = n('oculus_y')
WALL_T = 1.0

MATS = {
    'stucco':  ([0.84, 0.82, 0.76, 1], 0.9),    # staff / stucco (photos: near white)
    'plinth':  ([0.66, 0.64, 0.59, 1], 0.9),
    'trim':    ([0.93, 0.92, 0.88, 1], 0.8),
    'roof':    ([0.47, 0.48, 0.49, 1], 0.55),   # standing-seam metal; colour not recorded
    'seam':    ([0.33, 0.34, 0.35, 1], 0.55),
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'sky':     ([0.92, 0.94, 0.95, 1], 0.3),      # window panes seen from inside (daylight)
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'dark':    ([0.06, 0.06, 0.06, 1], 0.9),
    'step':    ([0.70, 0.69, 0.66, 1], 0.95),
    'floor':   ([0.58, 0.48, 0.36, 1], 0.9),
    'timber':  ([0.52, 0.42, 0.30, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


def face(m, mat, pts, out):
    """Polygon whose normal points along `out` (flipped if needed)."""
    pts = [tuple(map(float, p)) for p in pts]
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts)


def hexa(m, mat, c):
    """Eight corners (bottom 0-3, top 4-7, same order) of any convex hexahedron; faces wound outward."""
    c = np.asarray(c, float); ctr = c.mean(0)
    for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        q = c[list(f)]
        face(m, mat, q, q.mean(0) - ctr)


def beam(m, mat, p0, p1, w, h, up):
    """A w x h bar from p0 to p1, its h side along `up` (bar sits on the p0-p1 line)."""
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); up = np.asarray(up, float); up /= np.linalg.norm(up)
    d = p1 - p0; s = np.cross(d, up); s *= w / 2 / np.linalg.norm(s)
    b = [p0 - s, p0 + s, p1 + s, p1 - s]
    hexa(m, mat, b + [q + up * h for q in b])


def roof_y(x, z):
    """Top of the roof: a hip with a flat deck on top; the lowest quarter of each slope is flared (JW124)."""
    r = min((W2 + OV - abs(x)) / (W2 + OV - RL), (D / 2 + OV - abs(z - D / 2)) / (D / 2 + OV - DZ))
    return float(np.interp(r, [0, BRK, 1], [EAVE, EAVE + BRK * (RIDGE - EAVE) - SAG, RIDGE]))


def walls(m):
    t = WALL_T
    m.box('stucco', -W2, W2, 0, SOFFIT, 0, t)                 # north
    m.box('stucco', -W2, W2, 0, SOFFIT, D - t, D)             # south
    m.box('stucco', -W2, -W2 + t, 0, SOFFIT, t, D - t)        # west
    m.box('stucco', W2 - t, W2, 0, SOFFIT, t, D - t)          # east
    p = 0.35                                                    # plinth and a moulded band under the windows
    m.box('plinth', -W2 - p, W2 + p, 0, PLINTH, -p, D + p)
    m.box('trim', -W2 - 0.25, W2 + 0.25, SOFFIT - 1.2, SOFFIT, -0.25, D + 0.25)   # frieze under the soffit
    for sx in (-1, 1):                                          # corner downspouts
        for z in (-0.4, D + 0.4):
            m.cyl('trim', (sx * (W2 + 0.4), 0, z), (sx * (W2 + 0.4), SOFFIT, z), 0.3, seg=8, cap='trim')


def window(m, along, a0, a1, plane, nrm):
    """One leaded window on a wall face. along='x' (long walls, plane = z) or 'z' (end walls, plane = x)."""
    e = 0.06 * nrm

    def P(a, y, k=0.0):
        return (a, y, plane + e * (1 + k)) if along == 'x' else (plane + e * (1 + k), y, a)
    out = np.array([0, 0, nrm]) if along == 'x' else np.array([nrm, 0, 0])
    face(m, 'glass', [P(a0, WS), P(a1, WS), P(a1, WT), P(a0, WT)], out)
    ki = -(WALL_T / 0.06 + 2)                                   # the same pane seen from inside
    face(m, 'sky', [P(a0, WS, ki), P(a1, WS, ki), P(a1, WT, ki), P(a0, WT, ki)], -out)
    f = 0.35
    for (b0, b1, y0, y1) in [(a0, a1, WT - f, WT), (a0, a1, WS, WS + f), (a0, a0 + f, WS, WT), (a1 - f, a1, WS, WT),
                             ((a0 + a1) / 2 - f / 3, (a0 + a1) / 2 + f / 3, WS, WT), (a0, a1, (WS + WT) / 2 - f / 3, (WS + WT) / 2 + f / 3)]:
        face(m, 'trim', [P(b0, y0, 1), P(b1, y0, 1), P(b1, y1, 1), P(b0, y1, 1)], out)
    for (b0, y0), (b1, y1) in [((a0, WS), (a1, WT)), ((a0, WT), (a1, WS))]:   # the lattice reads as an X per sash
        dv = np.array([b1 - b0, y1 - y0]); dv /= np.linalg.norm(dv); o = np.array([-dv[1], dv[0]]) * 0.08
        face(m, 'trim', [P(b0 - o[0], y0 - o[1], 1), P(b1 - o[0], y1 - o[1], 1), P(b1 + o[0], y1 + o[1], 1), P(b0 + o[0], y0 + o[1], 1)], out)


def sill(m, along, a0, a1, plane, nrm):
    if along == 'x':
        m.box('trim', a0 - 0.6, a1 + 0.6, WS - 0.55, WS, plane, plane + 0.6 * nrm)
    else:
        m.box('trim', plane, plane + 0.6 * nrm, WS - 0.55, WS, a0 - 0.6, a1 + 0.6)


def window_runs(m):
    nwin = 9
    step = (WX1 - WX0) / nwin
    for sx in (-1, 1):
        for zplane, nrm in ((D, 1), (0, -1)):                   # south front and (assumed the same) north side
            a0, a1 = sorted((sx * WX0, sx * WX1))
            for i in range(nwin):
                window(m, 'x', a0 + i * step + 0.15, a0 + (i + 1) * step - 0.15, zplane, nrm)
            sill(m, 'x', a0, a1, zplane, nrm)
    groups = [tuple(map(float, g.split('-'))) for g in RAW['end_win_groups'].split(',')]
    for xplane, nrm in ((W2, 1), (-W2, -1)):
        for z0, z1 in groups:
            k = 5; st = (z1 - z0) / k
            for i in range(k):
                window(m, 'z', z0 + i * st + 0.15, z0 + (i + 1) * st - 0.15, xplane, nrm)
            sill(m, 'z', z0, z1, xplane, nrm)


def entrance(m):
    """South front: four piers, three doors with oculi above, a slightly advanced frontispiece and the steps."""
    hx = max(abs(x) for x in PIER_X) + PIER_W / 2
    m.box('stucco', -hx, hx, PLINTH, SOFFIT - 1.2, D, D + 0.8)
    m.box('trim', -hx - 0.6, hx + 0.6, PIER_TOP, PIER_TOP + 2.2, D, D + PIER_D + 0.5)          # entablature
    m.box('trim', -hx - 0.3, hx + 0.3, PIER_TOP + 2.2, SOFFIT - 1.2, D, D + 1.4)               # attic over it
    for px in PIER_X:
        m.box('stucco', px - PIER_W / 2, px + PIER_W / 2, 0, PIER_TOP, D, D + PIER_D)
        m.box('trim', px - PIER_W / 2 - 0.3, px + PIER_W / 2 + 0.3, PIER_TOP - 1.0, PIER_TOP, D, D + PIER_D + 0.3)
        for k in range(-2, 3):                                  # fluting
            x = px + k * PIER_W / 5.5
            face(m, 'plinth', [(x - 0.12, PLINTH + 0.5, D + PIER_D + 0.02), (x + 0.12, PLINTH + 0.5, D + PIER_D + 0.02),
                               (x + 0.12, PIER_TOP - 1.4, D + PIER_D + 0.02), (x - 0.12, PIER_TOP - 1.4, D + PIER_D + 0.02)], (0, 0, 1))
    zf = D + 0.82
    for i in range(3):
        cx = (PIER_X[i] + PIER_X[i + 1]) / 2
        face(m, 'door', [(cx - 3.5, FLOOR, zf), (cx + 3.5, FLOOR, zf), (cx + 3.5, 12.0, zf), (cx - 3.5, 12.0, zf)], (0, 0, 1))
        face(m, 'glass', [(cx - 3.5, 12.4, zf), (cx + 3.5, 12.4, zf), (cx + 3.5, 15.5, zf), (cx - 3.5, 15.5, zf)], (0, 0, 1))
        m.box('trim', cx - 4.2, cx + 4.2, 15.5, 16.4, D + 0.8, D + 1.3)                     # door cornice
        m.box('trim', cx - 4.0, cx - 3.5, FLOOR, 15.5, D + 0.8, D + 1.1)
        m.box('trim', cx + 3.5, cx + 4.0, FLOOR, 15.5, D + 0.8, D + 1.1)
        m.cyl('trim', (cx, OC_Y, D + 0.8), (cx, OC_Y, D + 1.25), 2.05, seg=20, cap=None)       # oculus ring
        ang = np.linspace(0, 2 * math.pi, 20, endpoint=False)
        face(m, 'glass', [(cx + 1.7 * math.cos(a), OC_Y + 1.7 * math.sin(a), D + 0.84) for a in ang], (0, 0, 1))
    hs, sd = n('step_half'), n('step_depth')
    k = 3
    for i in range(k):                                          # three steps up to the floor
        m.box('step', -hs, hs, 0, FLOOR * (i + 1) / k, D, D + sd - i * sd / (k + 0.5))


def east_door(m):
    z0, z1 = n('east_door_z0'), n('east_door_z1')
    x = W2 + 0.06
    face(m, 'door', [(x, FLOOR, z0), (x, FLOOR, z1), (x, n('east_door_head') - 3, z1), (x, n('east_door_head') - 3, z0)], (1, 0, 0))
    face(m, 'glass', [(x, n('east_door_head') - 2.6, z0), (x, n('east_door_head') - 2.6, z1), (x, n('east_door_head'), z1), (x, n('east_door_head'), z0)], (1, 0, 0))
    m.box('trim', W2, W2 + 0.5, n('east_door_head'), n('east_door_head') + 0.8, z0 - 0.7, z1 + 0.7)
    s0, s1, dep = n('east_stair_z0'), n('east_stair_z1'), n('east_stair_depth')
    m.box('step', W2, W2 + 5.0, 0, FLOOR, s0, s1)              # landing
    k = 4
    for i in range(k):
        m.box('step', W2 + 5.0, W2 + 5.0 + (dep - 5.0) * (k - i) / k, 0, FLOOR * (i + 1) / (k + 1), s0, s1)
    for z in (s0 + 0.2, s1 - 0.2):                              # stair rails
        beam(m, 'trim', (W2 + dep, 3.0, z), (W2 + 5.0, FLOOR + 3.0, z), 0.25, 0.25, (0, 1, 0))
        beam(m, 'trim', (W2 + 5.0, FLOOR + 3.0, z), (W2 + 0.1, FLOOR + 3.0, z), 0.25, 0.25, (0, 1, 0))
        for xx in (W2 + dep - 0.2, W2 + 5.0, W2 + 0.3):
            m.box('trim', xx - 0.15, xx + 0.15, 0, FLOOR + 3.0 if xx < W2 + 5.5 else 3.0, z - 0.15, z + 0.15)


def north_door(m):
    h, vd = n('north_door_half'), n('north_vest_depth')
    m.box('stucco', -h - 1.5, h + 1.5, 0, 13.0, -vd, 0)
    m.box('trim', -h - 2.0, h + 2.0, 13.0, 14.0, -vd - 0.5, 0)
    face(m, 'door', [(-h, FLOOR, -vd - 0.06), (h, FLOOR, -vd - 0.06), (h, 11.5, -vd - 0.06), (-h, 11.5, -vd - 0.06)], (0, 0, -1))
    m.box('step', -h - 1.5, h + 1.5, 0, FLOOR / 2, -vd - 3.0, -vd)


def oregon_wing(m):
    """West wing (Oregon exhibit, plan space 552). Built after the catalogue photo; height and roof not seen."""
    ad, z0, z1, hgt = n('annex_depth'), n('annex_z0'), n('annex_z1'), n('annex_wall')
    x0 = -W2 - ad
    m.box('stucco', x0, -W2, 0, hgt, z0, z1)
    m.box('plinth', x0 - 0.35, -W2, 0, PLINTH, z0 - 0.35, z1 + 0.35)
    m.box('trim', x0 - 1.0, -W2, hgt, hgt + 1.2, z0 - 1.0, z1 + 1.0)
    dz0, dz1 = n('annex_door_z0'), n('annex_door_z1')
    m.box('stucco', x0 - 3.6, x0, 0, 12.0, dz0, dz1)
    m.box('trim', x0 - 4.0, x0, 12.0, 12.8, dz0 - 0.4, dz1 + 0.4)
    face(m, 'door', [(x0 - 3.66, FLOOR, dz0 + 2), (x0 - 3.66, FLOOR, dz1 - 2), (x0 - 3.66, 10.5, dz1 - 2), (x0 - 3.66, 10.5, dz0 + 2)], (-1, 0, 0))


def cross_hips():
    """The two hips over the entrance, from a peak on the front slope down to the eave (JW124, M864, CAT; each strung with bulbs)."""
    P = lambda x, z: (x, roof_y(x, z) + .15, z)      # noqa: E731
    zk = D + OV - BRK * (D / 2 + OV - DZ)
    return [[P(0, CZ), P(s * CF * (zk - CZ) / (D + OV - CZ), zk), P(s * CF, D + OV)] for s in (-1, 1)]


def roof(m):
    ex, ez, mid = W2 + OV, OV, D / 2
    c = {'sw': (-ex, D + ez), 'se': (ex, D + ez), 'ne': (ex, -ez), 'nw': (-ex, -ez)}
    E = lambda k: (c[k][0], EAVE, c[k][1])
    top = {'sw': (-RL, mid + DZ), 'se': (RL, mid + DZ), 'ne': (RL, mid - DZ), 'nw': (-RL, mid - DZ)}
    at = lambda k, r: (c[k][0] + r * (top[k][0] - c[k][0]), float(np.interp(r, [0, BRK, 1], [EAVE, EAVE + BRK * (RIDGE - EAVE) - SAG, RIDGE])), c[k][1] + r * (top[k][1] - c[k][1]))
    for i, j, out in (('sw', 'se', (0, 1, 1)), ('ne', 'nw', (0, 1, -1)), ('se', 'ne', (1, 1, 0)), ('nw', 'sw', (-1, 1, 0))):
        for r0, r1 in ((0, BRK), (BRK, 1)):
            face(m, 'roof', [at(i, r0), at(j, r0), at(j, r1), at(i, r1)], out)
    face(m, 'roof', [at(k, 1) for k in ('sw', 'se', 'ne', 'nw')], (0, 1, 0))                 # the deck between the two rows of poles
    for k in c:                                                 # white rolls up the hips and round the deck
        m.cyl('trim', at(k, 0), at(k, BRK), 0.3, seg=6, cap='trim'); m.cyl('trim', at(k, BRK), at(k, 1), 0.3, seg=6, cap='trim')
    for i, j in (('sw', 'se'), ('se', 'ne'), ('ne', 'nw'), ('nw', 'sw')):
        m.cyl('trim', at(i, 1), at(j, 1), 0.25, seg=6, cap='trim')
    for q in cross_hips():
        for a, b in zip(q, q[1:]):
            m.cyl('trim', a, b, 0.35, seg=6, cap='trim')
    ring = [E('sw'), E('se'), E('ne'), E('nw')]                 # fascia and soffit
    for a, b in zip(ring, ring[1:] + ring[:1]):
        mp = (np.array(a) + np.array(b)) / 2; out = np.array([mp[0], 0, mp[2] - D / 2])
        face(m, 'trim', [a, b, (b[0], SOFFIT, b[2]), (a[0], SOFFIT, a[2])], out)
    wall = [(-W2, SOFFIT, D), (W2, SOFFIT, D), (W2, SOFFIT, 0), (-W2, SOFFIT, 0)]
    for i in range(4):
        a, b = ring[i], ring[(i + 1) % 4]
        face(m, 'trim', [(a[0], SOFFIT, a[2]), (b[0], SOFFIT, b[2]), wall[(i + 1) % 4], wall[i]], (0, -1, 0))
    # standing seams, about 2.5 ft apart, eave to deck or hip
    sp = 2.5
    for side in (1, -1):                                        # long sides: rib at x, z from eave toward the deck
        for x in np.arange(-ex + sp / 2, ex, sp):
            r1 = min(1.0, (ex - abs(x)) / (ex - RL)); P = lambda r: (x, roof_y(0, mid + side * (mid + ez - r * (mid + ez - DZ))), mid + side * (mid + ez - r * (mid + ez - DZ)))      # noqa: E731,B023
            for r0, r2 in ((0, min(BRK, r1)), (BRK, r1)):
                if r2 > r0: beam(m, 'seam', P(r0), P(r2), 0.18, 0.2, np.array([0, .87, side * .5]))
    for side in (1, -1):                                        # hip ends: rib at z
        for z in np.arange(-ez + sp / 2, D + ez, sp):
            r1 = min(1.0, (mid + ez - abs(z - mid)) / (mid + ez - DZ)); P = lambda r: (side * (ex - r * (ex - RL)), roof_y(ex - r * (ex - RL), mid), z)      # noqa: E731,B023
            for r0, r2 in ((0, min(BRK, r1)), (BRK, r1)):
                if r2 > r0: beam(m, 'seam', P(r0), P(r2), 0.18, 0.2, np.array([side * .5, .87, 0]))
    # eave brackets (the rafter-end dots under the soffit), about 3 ft apart
    for x in np.arange(-W2 + 1.5, W2, 3.0):
        for z0, z1 in ((D, D + OV - 0.3), (0, -OV + 0.3)):
            m.box('trim', x - 0.2, x + 0.2, SOFFIT - 1.0, SOFFIT, z0, z1)
    for z in np.arange(1.5, D, 3.0):
        for x0, x1 in ((W2, W2 + OV - 0.3), (-W2, -W2 - OV + 0.3)):
            m.box('trim', x0, x1, SOFFIT - 1.0, SOFFIT, z - 0.2, z + 0.2)


def ventilator(m):
    """Louvred ridge ventilator, fair time only (JW124); not in the March photos or the catalogue view."""
    vh, vt = n('vent_half'), n('vent_top')
    hw = 4.0
    yb = RIDGE - 0.5
    m.box('stucco', -vh, vh, yb, vt - 1.4, D / 2 - hw, D / 2 + hw)
    for x in np.arange(-vh + 1.0, vh, 2.0):                    # louvre slats as dark slots
        for zz, s in ((D / 2 + hw + 0.04, 1), (D / 2 - hw - 0.04, -1)):
            face(m, 'dark', [(x - 0.6, yb + 0.6, zz), (x + 0.6, yb + 0.6, zz), (x + 0.6, vt - 2.0, zz), (x - 0.6, vt - 2.0, zz)], (0, 0, s))
    for s in (1, -1):
        face(m, 'roof', [(-vh - 1, vt - 1.4, D / 2 + s * (hw + 1)), (vh + 1, vt - 1.4, D / 2 + s * (hw + 1)), (vh + 1, vt, D / 2), (-vh - 1, vt, D / 2)], (0, 1, s))
    for s in (1, -1):
        face(m, 'trim', [(s * (vh + 1), vt - 1.4, D / 2 - hw - 1), (s * (vh + 1), vt - 1.4, D / 2 + hw + 1), (s * (vh + 1), vt, D / 2)], (s, 0, 0))


def flagpoles(m):
    """Eight poles in two rows of four, along the deck's front and back edges (JW124, M864, CAT)."""
    for z in (D / 2 - DZ, D / 2 + DZ):
        for x in np.linspace(-RL, RL, 4):
            m.cyl('trim', (x, RIDGE, z), (x, RIDGE + 1.2, z), 0.8, seg=8, cap='trim'); m.cyl('trim', (x, RIDGE + 1.2, z), (x, RIDGE + 3.6, z), 0.45, seg=8, cap='trim')
            m.cyl('pole', (x, RIDGE + 3.6, z), (x, RIDGE + 22, z), 0.22, seg=8, cap='pole')
            m.cyl('pole', (x, RIDGE + 22, z), (x, RIDGE + 22.8, z), 0.45, seg=8, cap='pole')


def interior(m):
    m.box('floor', -W2 + WALL_T, W2 - WALL_T, PLINTH - 1.6, FLOOR, WALL_T, D - WALL_T)
    for x in nl('post_x'):
        for z in nl('post_z'):
            m.box('timber', x - 0.5, x + 0.5, FLOOR, SOFFIT - 1.0, z - 0.5, z + 0.5)


def ground(m):
    face(m, 'ground', [(-W2 - 60, -0.05, -40), (W2 + 60, -0.05, -40), (W2 + 60, -0.05, D + 40), (-W2 - 60, -0.05, D + 40)], (0, 1, 0))


def build():
    m = Mesh(MATS)
    for fn in (ground, walls, window_runs, entrance, east_door, north_door, oregon_wing, roof, ventilator, flagpoles, interior):
        fn(m)
    return m


def outline():
    """Ground outline in the model frame (plan): main block, the steps, the Oregon wing; for placement."""
    hs, sd = n('step_half'), n('step_depth')
    ad, z0, z1 = n('annex_depth'), n('annex_z0'), n('annex_z1')
    return [(-W2, 0), (W2, 0), (W2, D), (hs, D), (hs, D + sd), (-hs, D + sd), (-hs, D), (-W2, D),
            (-W2, z1), (-W2 - ad, z1), (-W2 - ad, z0), (-W2, z0)]


if __name__ == '__main__':
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'mining.glb', D / 2, 'MiningBuilding1905', 'mining-model/build_mining.py')
    print(f'mining.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    pl, poly, san = place.fit(outline(), D / 2, 38, 'N')
    pl['grade_ft'] = n('grade')
    pl['grade_note'] = 'photos M864, JW124 and JW125; see mining_ground.py'
    pl |= mining_ground.placement(pl)
    pl['note'] = ('Wing as drawn in the catalogue plan (centred on the west end, 63 ft); the Sanborn draws it 71 ft long '
                  'and flush with the south wall. The plan version fits the Sanborn footprint better (IoU 0.897 vs 0.887).')
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'name': 'Mining Building (model ground outline)'},
                             'geometry': {'type': 'Polygon', 'coordinates': [[list(map(lambda v: round(v, 3), c)) for c in poly.exterior.coords]]}}]},
              open(out / 'mining_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'], pl['rotation_ccw_deg'])

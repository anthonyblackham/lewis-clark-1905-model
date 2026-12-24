"""The American Inn's deck, banks and steps (2026-12-23): a planked deck on piles along the inn's east side, 5 ft above the Esplanade, with a white
face hung over the lagoon to just above the water, bollards, rails and cluster lamps, broad steps down to the Esplanade at its north end, and the
curbed turf banks round the verandahs.

The inn stood on piles over the lake (UO PH037 b216 00831 and 00832, 10 March 1905), so this is a deck, not filled land: the pile heads show under
the face in b216 00930. Levels and places are read from MCL JWpic-000155 (camera solved on the inn and the Esplanade's posts, within a few px): deck
26.0, face's foot 19.4, curb's cap 29, posts 20.4 ft apart from v -164.6. b216 00053 (the same side square on, across the lagoon) gives 18 posts, a
lamp on every second one and on the corner. The lagoon edge is the author's traced drive (sanborn_structures fid 59); JWpic-000168 agrees.
Assumed: that the lake-front bank is as deep as the east one and runs the whole front (seen only as far as the front porch); the depth of its steps."""
import json
import math
import numpy as np
from pathlib import Path
from shapely.geometry import Polygon

import frame as F

INN = json.load(open(Path(__file__).resolve().parents[2] / 'american-inn-model' / 'out' / 'placement.json'))
T = math.radians(INN['rotation_ccw_deg'])
FLOOR = INN['heights_ft_above_walk']['floor'] - .8       # the underside of the verandah's floor boards
DECK, FACE = 5.0, -1.6                  # above the Esplanade (21)
ESP_FACE = -2.4                         # the Esplanade's own face on the lagoon side
A, B = (286.3, -181.8), (284.2, 190.0)  # the lagoon edge (u, v)
HEAD = -164.6                           # the head of the north steps
VER_N, VER_E, WEST_U = -165.0, 238.0, -239.0      # the verandah's edges: lake front, east side, west end
DEEP, CURB = 15.0, 3.0                  # the banks: depth, curb above the deck or the Esplanade
GAP_E, GAP_N, STAIR_N = (-17.0, 44.0), (-21.0, 41.0), (165.0, 198.0)      # openings: the porches' steps; a flight up to the front verandah


def edge(v):
    return A[0] + (B[0] - A[0]) * (v - A[1]) / (B[1] - A[1])


def world(u, v):
    return INN['origin_e'] + u * math.cos(T) + v * math.sin(T), INN['origin_n'] + u * math.sin(T) - v * math.cos(T)


def xz(u, v):
    return F.to_local(*world(u, v))


def front():
    """The strip along the inn's front, where the Esplanade is open to the steps and the banks (no rail)."""
    return Polygon([xz(*p) for p in ((WEST_U - 60, -200), (284.5, -200), (284.5, -160), (WEST_U - 60, -160))])


def _quad(m, mat, P, toward):
    """A polygon of (u, v, y) points facing `toward` (du, dv, dy)."""
    from mesh import newell
    a, b = np.array(xz(0, 0)), np.array(xz(*toward[:2])); d = (b[0] - a[0], toward[2], b[1] - a[1])
    P = [(q[0], y, q[1]) for u, v, y in P for q in [xz(u, v)]]
    m.poly(mat, P if np.dot(newell(np.array(P)), d) > 0 else P[::-1])


UP = (0, 0, 1)


def _board(m, p, q, lo_p, hi_p, lo_q, hi_q, t=.5, cap=.35):
    """A boarded curb from p to q (u, v), t thick, its foot and top given at each end, with a light cap."""
    p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0]]) * t / 2
    for s in (1, -1):
        _quad(m, 'fascia', [(*(p + n * s), lo_p), (*(q + n * s), lo_q), (*(q + n * s), hi_q), (*(p + n * s), hi_p)], (*(n * s), 0))
    c = n * 1.5
    _quad(m, 'wall', [(*(p + c), hi_p + cap), (*(q + c), hi_q + cap), (*(q - c), hi_q + cap), (*(p - c), hi_p + cap)], UP)
    for s in (1, -1):
        _quad(m, 'wall', [(*(p + c * s), hi_p), (*(q + c * s), hi_q), (*(q + c * s), hi_q + cap), (*(p + c * s), hi_p + cap)], (*(n * s), 0))
    for e, lo, hi, s in ((p, lo_p, hi_p, -1), (q, lo_q, hi_q, 1)):
        _quad(m, 'fascia', [(*(e + n), lo), (*(e - n), lo), (*(e - n), hi + cap), (*(e + n), hi + cap)], (*(d * s), 0))


def _steps(m, u0, u1, v0, y0, v1, y1, n):
    """n risers from (v0, y0) up to (v1, y1), across u0..u1 (numbers, or functions of v)."""
    f = [w if callable(w) else (lambda v, w=w: w) for w in (u0, u1)]; dv, dy = (v1 - v0) / n, (y1 - y0) / n
    for i in range(n):
        va, vb, y = v0 + dv * i, v0 + dv * (i + 1), y0 + dy * (i + 1)
        _quad(m, 'fascia', [(f[0](va), va, y - dy), (f[1](va), va, y - dy), (f[1](va), va, y), (f[0](va), va, y)], (0, -dv, 0))
        _quad(m, 'planks', [(f[0](va), va, y), (f[1](va), va, y), (f[1](vb), vb, y), (f[0](vb), vb, y)], UP)


def build(m, bollards):
    ce, cn = VER_E + DEEP, VER_N - DEEP                           # the curbs' lines
    # the deck, its lagoon face with a wooden edge board, the pile heads under it, the south end
    _quad(m, 'planks', [(VER_E - 5, HEAD, DECK), (edge(HEAD), HEAD, DECK), (*B, DECK), (VER_E - 5, B[1], DECK)], UP)
    a, h, b = (edge(A[1]), A[1]), (edge(HEAD), HEAD), B; o = (1, 0, 0); at = lambda p, d: (p[0] + d, p[1])      # noqa: E731
    for p, q, yp, yq in ((h, b, DECK, DECK), (a, h, 0.0, DECK)):
        _quad(m, 'wall', [(*p, FACE), (*q, FACE), (*q, yq - .9), (*p, yp - .9)], o)
        _quad(m, 'fascia', [(*at(p, .3), yp - .9), (*at(q, .3), yq - .9), (*at(q, .3), yq + .15), (*at(p, .3), yp + .15)], o)
        _quad(m, 'fascia', [(*at(p, -.5), yp + .15), (*at(q, -.5), yq + .15), (*at(q, .3), yq + .15), (*at(p, .3), yp + .15)], UP)
    for v in np.arange(A[1] + 2, B[1], 7.5):
        x, z = xz(edge(v) - .8, v); m.cyl('pile', (x, FACE + .3, z), (x, -7.0, z), .5, seg=6, cap=None)
    _quad(m, 'fascia', [(VER_E - 5, B[1], FACE), (*B, FACE), (*B, DECK), (VER_E - 5, B[1], DECK)], (0, 1, 0))
    c = xz(250, 0); n = [0]
    bollards(m, xz(*h), xz(edge(182.2), 182.2), c, every=20.4, ylev=lambda x, z: DECK, lamp_every=2, counter=n, lod=1)
    from furniture import cluster_lamp
    from build_lakefront import BOLLARD_H, LAMP_S
    x, z = xz(edge(HEAD) - 1.2, HEAD); cluster_lamp(m, x, z, y0=DECK + BOLLARD_H, s=LAMP_S, rot=0, lod=1)      # the corner post has one too
    # the broad steps down to the Esplanade, their curb falling with them
    _steps(m, ce, edge, A[1], 0.0, HEAD, DECK, 8)
    _board(m, (ce, HEAD), (ce, cn), DECK, DECK + CURB, 0.0, CURB)
    # the east banks
    for v0, v1 in ((VER_N, GAP_E[0]), (GAP_E[1], B[1])):
        _quad(m, 'turf', [(VER_E, v0, FLOOR), (VER_E, v1, FLOOR), (ce, v1, DECK + CURB - .2), (ce, v0, DECK + CURB - .2)], UP)
        _board(m, (ce, v0), (ce, v1), DECK, DECK + CURB, DECK, DECK + CURB)
    for v in GAP_E:
        _board(m, (VER_E, v), (ce, v), DECK, FLOOR, DECK, DECK + CURB)
    # the lake-front banks: turf from the curb up to the verandah; the corner piece meets the east bank
    y1 = CURB - .2
    _quad(m, 'turf', [(VER_E, VER_N, FLOOR), (ce, VER_N, DECK + CURB - .2), (ce, cn, y1), (VER_E, cn, y1)], UP)
    for u0, u1 in ((STAIR_N[1], VER_E), (GAP_N[1], STAIR_N[0]), (WEST_U, GAP_N[0])):
        _quad(m, 'turf', [(u0, VER_N, FLOOR), (u1, VER_N, FLOOR), (u1, cn, y1), (u0, cn, y1)], UP)
    for u0, u1 in ((STAIR_N[1], ce), (GAP_N[1], STAIR_N[0]), (WEST_U, GAP_N[0])):
        _board(m, (u0, cn), (u1, cn), -.6, CURB, -.6, CURB)
    for u in (*STAIR_N, *GAP_N, WEST_U):
        _board(m, (u, VER_N), (u, cn), 0.0, FLOOR + .6, -.6, CURB)
    _steps(m, *STAIR_N, cn, 0.0, VER_N, FLOOR + .8, 14)
    _quad(m, 'planks', [(GAP_N[0], A[1] - 3, -.02), (GAP_N[1], A[1] - 3, -.02), (GAP_N[1], VER_N + 1, -.02), (GAP_N[0], VER_N + 1, -.02)], UP)
    _quad(m, 'planks', [(WEST_U, A[1] - 3, -.02), (edge(A[1]), A[1] - 3, -.02), (edge(A[1]), cn + .5, -.02), (WEST_U, cn + .5, -.02)], UP)


def grading():
    """The bare ground meeting the deck's south end, where the traced drive comes down to it."""
    W = lambda P: [[round(c, 2) for c in world(*p)] for p in P]      # noqa: E731
    return [{'ring': W([(228, 188), (279, 188), (279, 236), (228, 236)]), 'axis': W([(258, 188), (258, 236)]),
             'profile': [[0.0, 25.4], [48.0, 26.4]], 'feather_ft': 6, 'what': "the drive at the south end of the American Inn's deck"}]

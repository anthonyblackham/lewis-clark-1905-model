"""The slope's turf terraces, benches, lamps, trees and beds (2026-12-22): the author's lantern slide, OHS bb000403 (Kiser's panorama), UO H00524 / Z01235.

The corner by the Idaho Building is measured: those three views, all from the Utah Building's roof, were solved together (corner-study/), and
the edges, benches and lamps below are where they agree (2-5 ft between photos; the group as a whole +-10 ft).
- LONG steps: low turf steps under Gray Boulevard's lake edge, both sides of the stair (the Sanborn's 'Terraced Slope for Seats'), each with a
  gravel lip. East: four rows at the corner, a fifth from x 349 and a sixth from x 328 (bb000403), 10 ft deep, 1.45 ft high. West: 12-13 ft
  deep (00922), the rise from the edge's level and the 1902 ground below.
- BENCH bank: three gravel paths on a curved turf bank, 12 park benches, 10 wooden steps beside the road (not yet built in H00524).
- Lamps and young trees along the boulevard; the balustrade along Lake View Terrace; the beds, the clipped row and two statue pedestals on the lawn.
Not modelled: shrubs west of the stair, the bear group.
"""
import math
import numpy as np
from shapely.geometry import LineString, Polygon
import stairway as ST
import statues
GRADE = 21.0
EDGE = 19.0                        # the boulevard's lake edge from the author's centre line
TREAD, LIP, FACE = 12.0, 1.6, 1.4  # step depth, its gravel lip, the turf face's run
TREAD_E, RISE_E = 10.0, 1.45       # east of the stair (bb000403)
LONG = [(76, 387, 0, 4), (76, 349, 4, 1), (76, 328, 5, 1), (-383, -76, 0, 3), (-330, -76, 3, 1)]      # x from, to, first row, rows. West: A2004-002.781 has three rows on to x -415, before the roofing kiosk (f158) was put on their end; they stop at its floor. The fourth row's end is not seen
TOP = [(490, 175.5, 53.85), (469, 191, 54.1), (443, 210, 53.6), (424, 220.5, 53.7), (414, 221, 53.4), (407, 216, 52.6)]
PATHS = [[(483.7, 168.6, 52.75), (473, 181, 52.1), (459, 190.5, 51.9), (432, 206.5, 51.8), (414, 212, 51.7), (405, 208, 51.7)],
         [(483.3, 162.8, 50.8), (472, 172, 50.3), (458, 181, 50.1), (437, 192.5, 50.0), (417, 201.5, 50.0), (405, 197.3, 50.1)],
         [(481.5, 157.0, 48.15), (465, 165.5, 48.3), (440, 180.5, 48.3), (419, 190.5, 48.3), (406, 189.5, 48.6)]]
BENCH_X = [(476, 465, 451, 435, 420, 409), (475, 458, 442, 426), (476, 422)]        # along each path (the slide; bb000403 agrees)
# the diagonal walk: one ramp from the boulevard down behind the Hungarian Restaurant; the turf rows and bench paths run out flush into its edges (bb000403)
RAMP = [(398, 219, 53.6), (398, 214.5, 53.3), (398, 211, 52.6), (398, 207, 51.95), (398, 197, 50.45), (397.5, 189, 49.05), (397.5, 182, 47.8), (397.5, 174, 46.1), (396.5, 162, 43.0), (394, 147, 38.9), (390.5, 134, 35.3), (384.5, 124, 32.6), (376, 116, 30.9)]
RAMP_W = 9.0
STEPS = ((489.6, 167.8), (486.4, 155.5), 53.4, 11, 5.0 / 11)                        # head, foot, platform level, risers, rise (solved from the slide)
STEP_W = 3.5                                                                        # half width
PLATFORM = [(490.2, 53.75, 175.6), (500.0, 53.75, 172.0)]                           # its back edge, on the drive
APRON = ([(466, 48.58, 162.0), (474.5, 48.52, 157.0), (479.0, 48.4, 152.0), (480.7, 48.3, 149.4), (482.3, 47.95, 145.5), (485, 47.6, 139.3), (487.4, 47.3, 131.5)],       # where the lowest path, the steps and the walk run together:
         [(466, 48.58, 164.6), (475, 48.52, 160.6), (483.2, 48.44, 156.9), (490.0, 48.42, 155.0), (492.5, 48.1, 149.0), (495.8, 47.7, 141.8), (499.4, 47.22, 131)])          # its lawn side, its bank side
# the turf bank that carries the bowl's curve on from the steps, between the drive (top edge) and the lower walk (foot): x, level, z
BOWL_TOP = [(493.0, 53.45, 167.0), (497.8, 53.6, 163.2), (501.2, 53.6, 156), (504.6, 53.4, 148), (510, 53.0, 136), (516, 52.5, 123), (520.5, 51.9, 111), (524, 51.3, 100), (526.5, 50.8, 88), (528, 50.5, 75),
            (530, 50.3, 60), (535, 50.1, 44), (543, 50, 27), (551.5, 50, 10), (562, 50, -6), (575, 50, -20), (589, 50, -31), (602, 50, -38)]          # round the knoll's edge in front of the Utah Building (UO b228-00071)
BOWL_FOOT = [(489.9, 48.42, 154.7), (492.6, 48.05, 149.3), (496, 47.6, 141.5), (499.6, 47.1, 130.5), (502.8, 46.3, 118), (505, 45.1, 106.5), (506, 43.5, 94.8), (505.8, 41.3, 81), (505.2, 38.6, 66), (505, 35.7, 51),
             (506, 32.6, 35.5), (508, 29.4, 19.8), (511.5, 26.2, 5), (515.8, 23.5, -8), (522, 21.7, -18), (530, 21.1, -25.5), (534.5, 21, -32), (539, 20.9, -39.5), (546, 20.7, -52), (557, 20, -64), (572, 18.6, -75)]      # past the walk's mouth it is the bank's foot by the Utah booth (UO b225-00671)
# the walk below the steps: down to the Esplanade's end, where the Sanborn joins it to the shore and the booth's photographer stood. LANDING and GABLE only shape the
# flat shelf round the lagoon's tip and the restaurant's end (UO b228-00955, bb000403): grass, no path drawn (the author: none is likely)
LOWER_WALK = [(487.4, 48.0, 148.5), (490, 47.6, 142), (493.6, 47.1, 131), (496.8, 46.3, 119), (499, 45.1, 107), (500, 43.5, 95), (499.8, 41.3, 81), (499.2, 38.6, 66), (499, 35.7, 51), (500, 32.6, 35), (502, 29.4, 19), (505.3, 26.2, 3.5), (509.5, 23.4, -10), (513, 21.75, -20), (515, 21.15, -27)]
def _round(L, n):
    """L (x, level, z) as n points of one smooth curve."""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    q = np.array(L, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]; u = np.linspace(0, t[-1], n); c = CubicSpline(t, q[:, [0, 2]])(u)
    return [(round(float(a), 2), round(float(y), 2), round(float(b), 2)) for (a, b), y in zip(c, PchipInterpolator(t, q[:, 1])(u))]


LANDING = _round([(513, 21.55, -18.5), (502, 21.65, -10), (487, 21.8, -1), (470, 21.95, 5.5), (454, 22.15, 13.5), (441, 22.35, 26), (433.5, 22.6, 41), (431, 22.8, 55)], 26)
MOUTH = ([(501.9, 25.05, -1), (504.1, 23.7, -8.5), (506.6, 22.2, -16.5), (508.0, 21.25, -24.0), (508.3, 21.12, -27.5)],
         [(512.9, 25.25, .3), (516.1, 23.5, -8.6), (520.9, 22.0, -16.5), (530, 21.15, -25.5), (531, 21.12, -28.5)])          # the walk's end, widening to the bank's foot, onto the planks
GABLE = _round([(431, 22.8, 53), (433, 23.4, 68), (436, 24.0, 84), (434.5, 24.7, 97), (427, 25.5, 106.5), (414, 26.8, 111), (398, 28.7, 114), (380, 30.8, 117.5)], 22)
# the head of the wooden steps: one gravel surface from the top riser and the bench bank's edge right across to the middle of the road (the author: a seamless path)
HEAD_ROAD = [(505.0, 53.42, 147.2), (513.5, 53.3, 146), (513.5, 53.62, 164), (511.5, 54.05, 177), (509, 54.3, 187), (493, 54.25, 190), (486, 54.15, 186), (483.6, 54.0, 180.0)]      # its far side, in the road
LAMPS = [(492, 176.5, 53.9), (431.5, 222, 53.5), (386, 217, 52.8), (510.0, 115.5, 49.4)]
SAPLINGS = [(482.5, 190, 54.2), (471, 198, 54.1), (460, 205, 54.0), (450, 211, 53.8), (429, 226, 53.5)]
MATS = {'rough': ([0.60, 0.60, 0.41, 1], 1.0), 'drive': ([0.80, 0.68, 0.52, 1], 1.0), 'turf': ([0.40, 0.52, 0.30, 1], 1.0), 'turf_face': ([0.34, 0.45, 0.26, 1], 1.0), 'tread': ([0.62, 0.55, 0.45, 1], .9), 'bench': ([0.34, 0.30, 0.24, 1], .8),
        'trunk': ([0.36, 0.30, 0.24, 1], 1.0), 'leaf': ([0.27, 0.40, 0.22, 1], 1.0), 'bush': ([0.24, 0.36, 0.20, 1], 1.0), 'rose': ([0.72, 0.42, 0.42, 1], 1.0)}


def _T():
    import hillside
    return hillside.slope()


def edge(x, d=0.0):
    """A point d ft down-slope of the boulevard's lake edge at x: (x, z), and the edge's level."""
    T = _T(); s = (np.interp(x + 5, T.gx, T.gz) - np.interp(x - 5, T.gx, T.gz)) / 10; n = np.array([s, -1.0]) / math.hypot(s, 1)
    return (x + n[0] * (EDGE + d), float(np.interp(x, T.gx, T.gz)) + n[1] * (EDGE + d)), float(np.interp(x, T.gx, T.gy))


_raw = None


def rise(x):
    """Each step's rise: a quarter of the fall from the edge to the 1902 ground 55 ft below it, kept to what the photos show."""
    global _raw
    if _raw is None:
        import walks_draft as WD
        g = WD.Ground(); X = np.arange(-340, 451, 10.0); v = []
        for a in X:
            (px, pz), y = edge(a, 55); v.append((y - np.mean([g(px + i, pz + j) for i in (-8, 0, 8) for j in (-8, 0, 8)])) / 4)
        v = np.clip(v, 1.6, 2.3); k = np.ones(9) / 9; _raw = (X, np.convolve(np.pad(v, 4, 'edge'), k, 'valid'))
    return float(np.interp(x, *_raw))


def _step(x):
    """Tread and rise at x."""
    return (TREAD_E, RISE_E) if x > 0 else (TREAD, rise(x))


def _xe(x, d):
    """The rows' ends by the diagonal walk step back down the slope, to keep clear of it."""
    return x - .13 * max(d, 0) if x > 386 else x


def _rows(x):
    return max(k0 + n for a, b, k0, n in LONG if a <= x <= b)


def grading(W):
    """Profiles for terrain_cuts: the ground set a little under the steps and the bench bank, so their own surfaces draw."""
    out = []
    for a, b, k0, _ in LONG:
        if k0: continue
        xs = np.unique(np.r_[np.arange(a, b - 12, 20.0), b, [v for q in LONG for v in q[:2] if a < v < b]])
        for x0, x1 in zip(xs, xs[1:]):
            if x1 - x0 < 2: continue
            xm = (x0 + x1) / 2; (t, h), n = _step(xm), _rows(xm); y = edge(xm)[1]; f = lambda d: y - h * (d / t + 1) - 1.4      # noqa: E731  (under every tread)
            ring = [edge(x0, 3)[0], edge(x1, 3)[0], edge(x1, n * t)[0], edge(x0, n * t)[0]]
            out.append({'ring': W(ring), 'axis': W([edge(xm, 3)[0], edge(xm, n * t)[0]]), 'profile': [[0, round(f(3), 2)], [(n - 1.5) * t, round(f((n - 1.5) * t), 2)], [n * t - 3, round(y - n * h - .9, 2)]], 'feather_ft': 2 if x1 > 386 else 4 if x1 > b - 1 or x0 < a + 1 else 14, 'what': 'under the long turf steps'})
        # beside the stair the rows run out: the bare bank, just under them, out to the court's bank
        for x0, x1 in ((76, 84), (56, 78)) if a > 0 else ((-84, -76), (-78, -56)):
            xm = 80. if a > 0 else -80.; t, h = _step(xm); n = _rows(xm); ds = [LIP + FACE + 1, t, n * t, n * t + 9]
            out.append({'ring': W([edge(x0, 3)[0], edge(x1, 3)[0], edge(x1, n * t + 9)[0], edge(x0, n * t + 9)[0]]), 'axis': W([edge(xm, 0)[0], edge(xm, 90)[0]]),
                        'profile': [[d, round(_env(xm, d) - (1.35 if abs(x0 + x1) > 150 else .85), 2)] for d in ds], 'feather_ft': 5, 'what': 'the bank where the turf steps run out'})
    lo = [(p[0] - 5, p[1] - 9) for p in PATHS[2]]; hi = [(482, 181.5)] + [p[:2] for p in TOP[1:]]         # on past the lowest path, to the lawn
    out.append({'ring': W(hi + lo[::-1]), 'axis': W([(462, 196), (444, 165)]), 'profile': [[0, 51.6], [25.5, 46.6], [36, 46.6]], 'feather_ft': 4, 'what': 'under the bench bank'})
    out.append({'ring': W([(382, 178), (394, 178), (394, 212), (386, 212)]), 'axis': W([(390, 212), (390, 178)]), 'profile': [[0, 51.0], [15, 48.9], [34, 45.2]], 'feather_ft': 2, 'what': 'under the rows ends by the ramp'})
    a, b = np.array(STEPS[0]), np.array(STEPS[1]); u = (b - a) / np.linalg.norm(b - a); e = np.array([-u[1], u[0]]); L = np.linalg.norm(b - a)      # e: toward the drive
    out.append({'ring': W([a - e * 3.2, a + e * 7, b + e * 7, b - e * 3.2]), 'axis': W([a, b]), 'profile': [[0, STEPS[2] - .7], [round(L, 1), STEPS[2] - 5.65]], 'feather_ft': 2.5, 'what': 'under the wooden steps, the turf beside them flush with the treads'})
    w = [(q[0] - 2.5, q[2] - 1.5) for q in APRON[0]]; g = [(q[0], q[2]) for q in APRON[1][:-1]] + [(496.5, 149), (498, 143)]
    out.append({'ring': W(w + g[::-1]), 'axis': W([(478, 157), (489.5, 143)]), 'profile': [[0, 47.7], [18, 47.0]], 'feather_ft': 2.5, 'what': 'under the gravel at the steps foot'})
    a_, u_, v_, L_, y_, f_ = _loop_steps(); w_ = v_ * (LOOP_STEPS[3] + 3); b_ = a_ + u_ * L_
    out.append({'ring': W([a_ - w_, a_ + w_, b_ + w_, b_ - w_]), 'axis': W([a_, b_]), 'profile': [[0, round(y_ - 1.2, 2)], [round(L_ - 6, 1), round(y_ - f_ - 1.3, 2)], [round(L_, 1), round(y_ - f_ - 1.3, 2)]], 'feather_ft': 5, 'what': 'under the steps down from the loop road'})
    p = [np.array(q)[[0, 2]] for q in PLATFORM]
    out.append({'ring': W([a - e * 3.4, a + e * 7, p[1], p[0]]), 'axis': W([a, (p[0] + p[1]) / 2]), 'profile': [[0, 53.1], [8, 53.4]], 'feather_ft': 2, 'what': "under the steps' platform"})
    return out


# the lawn below the corner (x, z, level): the bank's foot, the lower walk, the diagonal walk, the long steps' foot, the yard behind the Hungarian
# Restaurant (two men stand on it in bb000403). The 1902 survey is 5-10 ft higher here: the fair cut it.
LAWN = [(478, 150, 47.9), (463, 157, 47.2), (439, 171.5, 47.2), (418, 181, 47.2), (482.5, 141, 47.3), (488, 121, 46.0), (490.5, 107, 44.8),
        *[(x, z, y - .45) for x, z, y in RAMP if z < 185], (417, 109, 31.5), (391, 112, 31),
        (372, 161, 45.7), (350, 153, 44.2), (330, 141, 41.6), (365, 140, 39.0), (343, 124, 31.5), (446, 99, 27), (490, 81, 40.5), (472, 84, 34.5), (460, 125, 40.5), (440, 150, 42.8), (472, 108, 38.5)]


def lawn(W):
    """spot_surfaces_2913 for terrain_cuts."""
    ring = [(484, 146), (465, 155), (439, 170), (418, 180), (404, 180), (388, 176), (368, 164), (345, 150), (326, 139), (320, 130), (343, 122), (376, 113), (425, 101), (447, 97), (470, 82), (490, 80), (491, 96), (488, 119)]
    return [{'ring': W(ring), 'spots': [[*W([(x, z)])[0], y] for x, z, y in LAWN], 'pins': [], 'feather_ft': 6}, _bowl_ground(W), *_head_ground(W), *_landing_ground(W)]


def _bowl(n=48):
    """The bank's top edge and foot, as two smooth curves of n stations: (x, level, z)."""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    out = []
    for L in (BOWL_TOP, BOWL_FOOT):
        q = np.array(L, float); t = np.r_[0, np.cumsum(np.sqrt(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T)))]; t /= t[-1]; c = CubicSpline(t, q[:, [0, 2]]); g = np.linspace(0, 1, 400); s = np.r_[0, np.cumsum(np.hypot(*np.diff(c(g), axis=0).T))]
        u = np.interp(np.linspace(0, s[-1], n), s, g); p = c(u); out.append(np.c_[p[:, 0], PchipInterpolator(t, q[:, 1])(u), p[:, 1]])
    return out


def _side(L, off, n=30):
    """L (x, level, z) resampled, moved off ft to its right-hand side looking down it (-: left)."""
    q = np.array(L, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, [0, 2]], axis=0).T))]; u = np.linspace(0, t[-1], n); c = np.c_[[np.interp(u, t, q[:, k]) for k in range(3)]].T
    d = np.gradient(c[:, [0, 2]], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; c[:, 0] -= d[:, 1] * off; c[:, 2] += d[:, 0] * off
    return c


def _bowl_ground(W):
    """The ground under the bank and the lower walk, a little down, so their own surfaces draw. Graded after the Utah Building's lawn."""
    t, f = _bowl(44); w = _side(LOWER_WALK, -8.5); w = w[w[:, 2] < 139]; k = np.array([.25, .5, .75]); mid = [a + (b - a) * [s, .85 * s + .15 * s * s * (3 - 2 * s), s] - [0, .25, 0] for a, b in zip(t[::2], f[::2]) for s in k]
    ring = [tuple(p[[0, 2]]) for p in t] + [tuple(p[[0, 2]]) for p in f[::-1] if p[2] < -24] + [(515, -30)] + [tuple(p[[0, 2]]) for p in w[::-1]] + [(485, 139.3), (489.9, 154.7)]
    return {'ring': W(ring), 'spots': [[*W([(p[0], p[2])])[0], round(p[1] - .35, 2)] for p in [*t, *f, *w, *mid, (485.2, 47.55, 139.3)]], 'pins': [], 'feather_ft': 5, 'grade_order': 0.5, 'what': 'the knoll\'s bank and the lower walk'}


def _head():
    """The steps' head as a closed ring of (x, level, z), and how many of its points lie along the road."""
    a, b = np.array(STEPS[0]), np.array(STEPS[1]); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]) * STEP_W; P = lambda q: (q[0], STEPS[2], q[1])      # noqa: E731
    t = _bowl(120)[0]; t = t[t[:, 2] > 147.5]; p, q = P(a - v), P(a + v); lip = [tuple(np.array(p) + (np.array(q) - p) * k) for k in (0, .33, .67, 1)]
    return lip + [tuple(k) for k in t[1:]] + HEAD_ROAD + [PLATFORM[0]], len(HEAD_ROAD)


def _head_core():
    """The ring less a strip along the road side, where the road itself runs on beneath it."""
    from shapely.geometry import Polygon
    R, _ = _head(); G = Polygon([(x, z) for x, y, z in R]).buffer(0)
    return G.difference(LineString([(x, z) for x, y, z in HEAD_ROAD[1:]]).buffer(3.0, cap_style=2))


def _head_ground(W):
    """Two grades: the road half eased 8 ft into the road, then the whole ring, cut close at the steps and the bank."""
    from shapely.geometry import Polygon
    R, _ = _head(); G = Polygon([(x, z) for x, y, z in R]).buffer(0); near = LineString([(p[0], p[2]) for p in R if tuple(p) not in HEAD_ROAD[1:-1]]); far = G.difference(near.buffer(9.0)); far = max(getattr(far, 'geoms', [far]), key=lambda q: q.area)
    sp = [[*W([(x, z)])[0], round(y - (.85 if i < 4 else .45), 2)] for i, (x, y, z) in enumerate(R)]
    return [{'ring': W(q), 'spots': sp, 'pins': [], 'feather_ft': h, 'grade_order': o, 'what': "under the gravel at the steps' head"} for q, h, o in ((list(far.exterior.coords)[:-1], 8, 0.59), ([(x, z) for x, y, z in R], 2, 0.6))]


def head(m):
    """One smooth mesh over that ring, its road side tucked under the road."""
    from scipy.interpolate import RBFInterpolator
    from scipy.spatial import Delaunay
    from shapely.geometry import Point, Polygon
    R, n = _head(); A = np.array(R); G = Polygon(A[:, [0, 2]]); D = np.array(G.segmentize(2.0).exterior.coords)[:-1]; f = RBFInterpolator(A[:, [0, 2]], A[:, 1], kernel='thin_plate_spline', smoothing=.02)
    x0, z0, x1, z1 = G.bounds; I = np.array([(x, z) for x in np.arange(x0, x1, 2.5) for z in np.arange(z0, z1, 2.5) if G.buffer(-1.2).contains(Point(x, z))]); Q = np.r_[D, I]
    ring = np.r_[A, A[:1]]; L = LineString(ring[:, [0, 2]]); c = np.r_[0, np.cumsum(np.hypot(*np.diff(ring[:, [0, 2]], axis=0).T))]; y = f(Q); y[:len(D)] = [np.interp(L.project(Point(p)), c, ring[:, 1]) for p in D]
    V = np.c_[Q[:, 0], y - GRADE, Q[:, 1]]; T = [t for t in Delaunay(Q).simplices if G.buffer(.01).contains(Point(Q[t].mean(axis=0)))]; N = np.zeros_like(V); F_ = []
    for t in T:
        k = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); t = t if k[1] > 0 else t[::-1]; F_ += [int(i) for i in t]; N[t] += k * np.sign(k[1])
    m.add('drive', V, N / np.linalg.norm(N, axis=1)[:, None], F_)
    e = np.array(HEAD_ROAD); H = Polygon(G.buffer(1.5, join_style=2).exterior.coords).exterior; q = [H.interpolate(H.project(Point(p[0], p[2]))) for p in e]
    o = [(k.x, p[1] - .35, k.y) for k, p in zip(q, e)]; o[0] = (506.6, e[0][1] - .35, 145.4); _strip(m, 'drive', e, o)


def _landing_ground(W):
    out = []
    for L, h, n in ((LANDING, 7.5, 16), (GABLE, 6, 10)):
        a, b = _side(L, -h, n), _side(L, h, n); out.append({'ring': W([p[[0, 2]] for p in a] + [p[[0, 2]] for p in b[::-1]]), 'spots': [[*W([(p[0], p[2])])[0], round(p[1] - .35, 2)] for p in [*a, *b]], 'pins': [], 'feather_ft': 8, 'grade_order': 0.4, 'what': 'the landing by the restaurant'})
    return out


def bowl(m):
    """The bank, one smooth surface; its upper part beside the steps is the bare, rough verge of the drive (the slide), narrowing to nothing at z 84."""
    t, f = _bowl(120); G = []; q = [.02 + .43 * min(1, max(0, (p[2] - 84) / 30)) for p in t]
    for a, b, v in zip(t, f, q):
        k = np.r_[np.linspace(0, v, 4), np.linspace(v, 1, 8)[1:]]; e = .85 * k + .15 * k * k * (3 - 2 * k)      # a nearly even slope, eased at the crest and the toe
        G.append([(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * r - GRADE, a[2] + (b[2] - a[2]) * s) for s, r in zip(k, e)])
    G = np.array(G); N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N *= np.sign(N[..., 1:2]); N /= np.linalg.norm(N, axis=2)[..., None]
    for i in range(len(G) - 1):
        for j in range(G.shape[1] - 1):
            v = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]; nn = [N[i, j], N[i + 1, j], N[i + 1, j + 1], N[i, j + 1]]
            up = np.cross(v[1] - v[0], v[2] - v[0])[1] > 0; m.add('rough' if j < 3 and t[i][2] > 84 else 'turf', v, nn, [0, 1, 2, 0, 2, 3] if up else [0, 2, 1, 0, 3, 2])


def ramp_line():
    """The ramp's centre line every ~2 ft and its two edges: arrays of (x, level, z), west edge, centre, east edge."""
    from scipy.interpolate import PchipInterpolator, CubicSpline
    q = np.array(RAMP, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T))]; u = np.linspace(0, t[-1], int(t[-1] / 2) + 1)
    c = np.c_[PchipInterpolator(t, q[:, 0])(u), PchipInterpolator(t, q[:, 2])(u), PchipInterpolator(t, q[:, 1])(u)]
    d = np.gradient(c[:, [0, 2]], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.c_[d[:, 1], -d[:, 0]] * RAMP_W / 2      # n points west (-x) going down-slope
    e = lambda s: np.c_[c[:, 0] + s * n[:, 0], c[:, 1], c[:, 2] + s * n[:, 1]]      # noqa: E731
    w, a = e(1), e(-1)
    return (w, c, a) if w[0, 0] < a[0, 0] else (a, c, w)


def _on_ramp(z, side):
    """The point of the ramp's west (0) or east (2) edge at z."""
    e = ramp_line()[side][::-1]; return (float(np.interp(z, e[:, 2], e[:, 0])), float(np.interp(z, e[:, 2], e[:, 1])), z)


def ramp(m):
    w, c, a = ramp_line(); up = [0, .04, 0]; _strip(m, 'gravel', w + up, c + up); _strip(m, 'gravel', c + up, a + up)
    for e, s, z0 in ((w, -1, 180.5), (a, 1, 184)):                 # turf shoulders, down into the lawn
        k = e[:, 2] < z0; f = e[k]; o = f.copy(); o[:, 0] += s * 3.2; o[:, 1] -= 1.0; _strip(m, 'turf', f + up, o)


def mask():
    """Ground these surfaces cover (model frame): the lawns and paths leave it out."""
    from shapely import make_valid
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = []
    for a, b, k0, n in LONG:
        xs = np.linspace(a, b, int((b - a) / 10) + 1); d = (k0 + n) * _step(a)[0] + 6
        out.append(Polygon([edge(x, .3)[0] for x in xs] + [edge(_xe(x, d), d)[0] for x in xs[::-1]]))
    lo = [(p[0], p[2]) for p in _dense(PATHS[2])]; hi = [(p[0], p[2]) for p in _dense(TOP)]
    a, b = np.array(STEPS[0]), np.array(STEPS[1]); steps = _steps_mask()
    w, _, e = ramp_line(); walk = Polygon([p[[0, 2]] for p in w] + [p[[0, 2]] for p in e[::-1]]).buffer(.6, cap_style=2, join_style=2)
    zs = np.arange(176, 213, 4.0); join = Polygon([(379, 167), *[(386, z) for z in zs], *[(400, z) for z in zs[::-1]], (396, 167)]); join2 = Polygon([(400, z) for z in (186, 214.3)] + [(407, 215), (407, 186)])
    return unary_union([make_valid(q) for q in out] + [make_valid(Polygon(hi + lo[::-1])).buffer(1.0), steps, make_valid(walk).intersection(Polygon([(300, 0), (500, 0), (500, 215.4), (300, 215.4)])), join, join2]).buffer(0)


def _steps_mask():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    a, b = np.array(STEPS[0]), np.array(STEPS[1]); u = (b - a) / np.linalg.norm(b - a); e = np.array([-u[1], u[0]]) * STEP_W
    return unary_union([Polygon([a - e, a + e, b + e, b - e]), _head_core(), Polygon([(q[0], q[2]) for q in APRON[0] + APRON[1][::-1]]), Polygon([p[[0, 2]] for p in _bowl(120)[0]] + [p[[0, 2]] for p in _bowl(120)[1][::-1]]).buffer(0), Polygon([(q[0], q[2]) for q in MOUTH[0][1:] + MOUTH[1][:0:-1]]).buffer(0), Polygon([(524.0, -34.4), (521.6, -45.5), (532.7, -47.9), (535.1, -36.8)]).buffer(2)]).buffer(.05)


def _strip(m, mat, A, B):
    """A ribbon between two polylines of (x, level, z), facing up."""
    P = np.array([[(x, y - GRADE, z) for x, y, z in L] for L in (A, B)], float)
    for i in range(P.shape[1] - 1):
        for t in ((P[0, i], P[1, i], P[1, i + 1]), (P[0, i], P[1, i + 1], P[0, i + 1])):
            a, b, c = t; n = np.cross(b - a, c - a)
            if np.linalg.norm(n) < 1e-9: continue
            if n[1] < 0: b, c = c, b; n = -n
            m.add(mat, [a, b, c], [n / np.linalg.norm(n)] * 3, [0, 1, 2])


def _end(m, P):
    """Close a step's end with a turf wall down to under the lawn (seen from both sides)."""
    lo = min(p[1] for p in P) - 3.0
    m.poly('turf', [(x, y - GRADE, z) for x, y, z in P] + [(P[-1][0], lo - GRADE, P[-1][2]), (P[0][0], lo - GRADE, P[0][2])], two_sided=True)


def long_steps(m):
    for a, b, k0, n in LONG:
        xs = np.linspace(a, b, int((b - a) / 10) + 1); xs = np.unique(np.r_[xs, np.linspace(76, 76 + EASE, 8) * (1 if a > 0 else -1)]); L = [_eased(x, k0, n) for x in xs]
        if not k0 and a > 0:                       # the last 15 ft ease down (or up) to the ramp's level, so the rows meet it flush
            r = [_on_ramp(v[2], 0) for v in L[-1]]; dy = [e[1] - v[1] for e, v in zip(r, L[-1])]; dy[-1] -= .8      # the foot goes under the lawn
            L = [q for x, q in zip(xs, L) if x < b - 15]
            for x in np.arange(b - 15, b + .1, 2.5):
                s = (x - b + 15) / 18; s = s * s * (3 - 2 * s); L.append([(v[0], v[1] + s * d, v[2], v[3]) for v, d in zip(_prof(x, k0, n), dy)])
        for k in range(len(L[0]) - 1): _strip(m, L[0][k + 1][3], [q[k][:3] for q in L], [q[k + 1][:3] for q in L])
        _end(m, [q[:3] for q in L[0]])
        if a < 0: _end(m, [q[:3] for q in L[-1]])
        elif not k0:                               # the rows run out flush into the ramp's edge; the fifth and sixth end in the lawn
            q = L[-1]; r = [_on_ramp(v[2], 0) for v in q]; r[-1] = (r[-1][0], r[-1][1] - .8, r[-1][2])
            for k in range(len(q) - 1): _strip(m, q[k + 1][3], [q[k][:3], r[k]], [q[k + 1][:3], r[k + 1]])
            L = L + [[(*v, None) for v in r]]
        if not k0: _strip(m, 'turf', [q[0][:3] for q in L], [(q[0][0], q[0][1] - .75, q[0][2] + 3.5) for q in L])
        if not k0 and a > 0: c = [q[0] for q in L if q[0][0] > 340]; g = [min(1, (v[0] - c[0][0]) / 25) for v in c]; d_ = [(v[0], v[1] + .4 * s, v[2] + 1.2 * s) for v, s in zip(c, g)]; _strip(m, 'turf', [v[:3] for v in c], d_); _strip(m, 'turf', d_, [(v[0], v[1] - 1.0, v[2] + 1.6) for v in d_])      # tucked under the boulevard's lip


EASE = 14.0                                                                            # ft over which the rows run out into the bank beside the stair


def _env(x, d):
    """The plain bank under the rows at x, d ft down from the boulevard's edge: it touches the foot of every riser."""
    t, h = _step(x); return edge(x)[1] + .35 - (h + .1) * float(np.interp(d, [0, LIP + FACE + .8, 99], [0, 1, 1 + (99 - LIP - FACE - .8) / t]))


def _eased(x, k0, n):
    """_prof, sunk into the plain bank by |x| 76 (00922: the turf steps begin a little way off the stair, out of a smooth bank)."""
    s = 1 - min(1, max(0, (abs(x) - 76) / EASE)); s = s * s * (3 - 2 * s); P = _prof(x, k0, n)
    if not s: return P
    t = _step(x)[0]; D = [k0 * t] + [v for k in range(k0, k0 + n) for v in (k * t + LIP, k * t + LIP + FACE + .8, (k + 1) * t)] + [(k0 + n) * t + LIP, (k0 + n) * t + 9]
    return [(p[0], p[1] - s * (p[1] - _env(x, d) + 1.2 * min(1, max(0, d - LIP) / 6)), p[2], p[3]) for p, d in zip(P, D)]


def _prof(x, k0, n):
    """Section down n steps from row k0 at x: (x, level, z, material of the piece ending here)."""
    t, h = _step(x); out = []; y = edge(x)[1] + .35 - k0 * (h + .1)
    def pt(d, lv, mat): (px, pz), _ = edge(_xe(x, d), d); out.append((px, lv, pz, mat))
    pt(k0 * t, y, 'gravel')
    for k in range(k0, k0 + n):
        d = k * t; pt(d + LIP, y - .05, 'gravel'); pt(d + LIP + FACE + .8, y - h, 'turf_face'); pt(d + t, y - h - .1, 'turf'); y -= h + .1
    d = (k0 + n) * t; pt(d + LIP, y - .05, 'gravel'); pt(d + 9, y - 2.4, 'turf')
    return out


def _dense(L, n=40):
    a = np.array(L, float); l = LineString(a[:, :2]); t = [l.project(__import__('shapely').Point(p)) for p in a[:, :2]]; s = np.linspace(0, l.length, n)
    q = np.array([l.interpolate(v).coords[0] for v in s]); 
    for _ in range(6): q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
    return [(x, y, z) for (x, z), y in zip(q, np.interp(s, t, a[:, 2]))]


def bench_bank(m):
    ends = []; up = _dense(TOP); last = [(x, y + .5 * min(1, max(0, (490 - x) / 15)), z) for x, y, z in up]
    lip = last + [_on_ramp(last[-1][2], 2)]; g = [min(1, max(0, (452 - x) / 12)) for x, y, z in lip]; a, b = [(x + .3 * s, y + .35 * s, z + 1.4 * s) for (x, y, z), s in zip(lip, g)], [(x + .6 * s, y - .8 * s, z + 2.8 * s) for (x, y, z), s in zip(lip, g)]; _strip(m, 'turf', lip, a); _strip(m, 'turf', a, b)      # a low turf edge lapping the boulevard's
    cheek = [('turf_face', last[0])]
    for i, p in enumerate(PATHS):
        c = _dense(p); mix = lambda f, dy: [tuple(np.array(u) * (1 - f) + np.array(v) * f + [0, dy, 0]) for u, v in zip(last, c)]      # noqa: E731
        d = np.mean([math.dist((u[0], u[2]), (v[0], v[2])) for u, v in zip(last, c)]); f0 = max(.0, 1 - 1.5 / d); f1 = 1 + 1.5 / d
        inner = [(q[0], v[1] + .35, q[2]) for q, v in zip(mix(f0, 0), c)]; outer = [(q[0], v[1] + .3, q[2]) for q, v in zip(mix(f1, 0), c)]
        _strip(m, 'turf_face', last, inner); _strip(m, 'gravel', inner, outer)
        for j in [min(range(len(c) - 1), key=lambda k: abs(c[k][0] - x)) for x in BENCH_X[i]]:
            a, b = np.array(c[j]), np.array(c[j + 1]); w = np.array(last[j]) - a; bench(m, a + [0, .33, 0] + w / np.linalg.norm(w[[0, 2]]) * .4, math.atan2(b[2] - a[2], b[0] - a[0]))
        cheek += [('turf_face', inner[0]), ('gravel', outer[0])]; ends += [('turf_face', last[-1], inner[-1]), ('gravel', inner[-1], outer[-1])]; last = outer
    last = [q for q in last if q[0] < 476]; foot = [(x + 2.5, y - 1.7, z - 5.0) for x, y, z in last]; _strip(m, 'turf_face', last, foot); ends.append(('turf_face', last[-1], foot[-1]))
    for mat, p, q in ends: _strip(m, mat, [p, _on_ramp(p[2], 2)], [q, _on_ramp(q[2], 2)])      # and the bench paths too
    # the wooden steps beside the road
    a, b, y0, n, rise_ = STEPS; a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]]) * STEP_W; L = np.linalg.norm(b - a) / (n - 1)
    P = lambda q, y: (q[0], y, q[1])      # noqa: E731
    def side(p):                                  # the point of the steps' bank side level with p: the turf and the paths run into it flush
        d = float(np.clip((np.array([p[0], p[2]]) - a) @ u, 0, L * (n - 1))); return P(a + u * d - v, y0 - .2 - rise_ * d / L)
    q = [side(p) for _, p in cheek]; q[0] = PLATFORM[0]
    for i in range(1, len(q), 2): y = (q[i][1] + q[i + 1][1]) / 2; q[i], q[i + 1] = (q[i][0], y, q[i][2]), (q[i + 1][0], y, q[i + 1][2])      # each path arrives level
    for (_, p0), (mat, p1), q0, q1 in zip(cheek, cheek[1:], q, q[1:]): _strip(m, mat, [p0, q0], [p1, q1])
    head(m)
    for i in range(-1, n - 1):                    # i = -1: the platform's timber edge; the last riser stands on the gravel
        p, q = a + u * (L * i if i >= 0 else -.9), a + u * (L * (i + 1) + (.12 if i < n - 2 else 0)); y = y0 - rise_ * (i + 1) + (.03 if i < 0 else 0)
        ST.hexa(m, 'tread', [(*c_, )[:1] + (y - 1.2 - GRADE,) + (*c_, )[1:] for c_ in (p - v, p + v, q + v, q - v)], [(*c_, )[:1] + (y - GRADE,) + (*c_, )[1:] for c_ in (p - v, p + v, q + v, q - v)])
    _strip(m, 'drive', *MOUTH); _strip(m, 'drive', [(487.2, 47.3, 132), (488.3, 47.0, 127.5)], [(499.6, 47.25, 131.5), (500.4, 46.95, 126.5)])      # onto the Esplanade's planks; and the gravel at the steps lapping the walk
    w, e = APRON; _strip(m, 'drive', w, e); _strip(m, 'turf', w, [(x - 3.2, y - 1.1, z - 2.2) for x, y, z in w])

def bench(m, p, ang):
    """A slatted park bench 7 ft long; p its middle on the ground (level city datum), its back uphill."""
    c, s = math.cos(ang), math.sin(ang); up = -1 if c < 0 else 1
    def bx(u0, u1, y0, y1, v0, v1):
        q = [(p[0] + u * c - v * up * s, p[2] + u * s + v * up * c) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
        ST.hexa(m, 'bench', [(x, p[1] + y0 - GRADE, z) for x, z in q], [(x, p[1] + y1 - GRADE, z) for x, z in q])
    for v in (-.75, -.3, .15): bx(-3.5, 3.5, 1.35, 1.45, v, v + .36)
    for y in (1.9, 2.45): bx(-3.5, 3.5, y, y + .36, .62, .7)
    for u in (-3.1, 0, 3.1): bx(u - .08, u + .08, 0, 1.35, -.7, -.55); bx(u - .08, u + .08, 0, 2.8, .52, .62)


def lamp(m, x, y, z):
    """The boulevard's standard (922, the slide): stepped base, slim post, a globe over a ring of small ones."""
    P = lambda dx, dy, dz: (x + dx, y + dy - GRADE, z + dz)      # noqa: E731
    m.cyl('wall', P(0, -.5, 0), P(0, 1.0, 0), .85, seg=8, cap='wall'); m.cyl('wall', P(0, 1, 0), P(0, 3.4, 0), .5, seg=8, cap='wall'); m.cyl('wall', P(0, 3.4, 0), P(0, 9.6, 0), .19, seg=6, cap=None)
    def globe(c, r):
        for a, b, q in ((-r, -r * .5, .75), (-r * .5, r * .5, 1.0), (r * .5, r, .75)): m.cyl('globe', (c[0], c[1] + a, c[2]), (c[0], c[1] + b, c[2]), r * q, seg=7, cap='globe')
    globe(P(0, 10.3, 0), .62)
    for k in range(6):
        t = k * math.pi / 3; e = P(1.5 * math.cos(t), 9.0, 1.5 * math.sin(t)); m.cyl('wall', P(0, 9.4, 0), e, .07, seg=4, cap=None); globe((e[0], e[1] + .1, e[2]), .33)


def tree(m, x, y, z, h, r, seed):
    """A young upright street tree."""
    g = np.random.default_rng(seed); m.cyl('trunk', (x, y - .5 - GRADE, z), (x, y + h * .5 - GRADE, z), .22, seg=5, cap=None)
    zs = np.linspace(h * .3, h, 6); rs = r * np.array([.45, .95, 1.0, .85, .5, .06]) * g.uniform(.85, 1.15, 6)
    for i in range(5): _cone(m, 'leaf', x, z, y + zs[i] - GRADE, y + zs[i + 1] - GRADE, rs[i], rs[i + 1], g.uniform(0, 1))
    _cone(m, 'leaf', x, z, y + zs[0] - .5 - GRADE, y + zs[0] - GRADE, .05, rs[0], 0)


def _cone(m, mat, x, z, y0, y1, r0, r1, ph, seg=7):
    a = np.linspace(0, 2 * math.pi, seg + 1) + ph; s = (r0 - r1) / (y1 - y0)
    for i in range(seg):
        V = [np.array((x + r * math.cos(t), y, z + r * math.sin(t))) for t, r, y in ((a[i], r0, y0), (a[i + 1], r0, y0), (a[i + 1], r1, y1), (a[i], r1, y1))]
        N = [np.array((math.cos(t), s, math.sin(t))) / math.hypot(1, s) for t in (a[i], a[i + 1], a[i + 1], a[i])]
        m.add(mat, V, N, [0, 2, 1, 0, 3, 2])


def boulevard(m):
    """Lamps and trees along both edges. The trees stand ~25 ft apart. The promenade's lamps moved to lamps-model on 2026-12-23 (measured from photos)."""
    import hillside
    from shapely.geometry import Point
    from shapely.ops import unary_union
    keep = unary_union([LineString(P[:, [0, 2]]).buffer(w / 2 + 2) for _, _, w, P in hillside.walks()] + [hillside.stair_mask().buffer(6)]); T = _T(); n = 0
    for x in np.arange(-315, 431, 5.0):
        for side, off in ((1, 0), (-1, 1)):
            i = round((x + 315) / 5); lampy, treey = (i + 6 * off) % 12 == 0, (i + 2 * off) % 4 == 2
            treey = treey and side < 0                     # the slide: young trees on the uphill side only
            if x < -70: continue                           # west of the stair: below
            if not (lampy or treey) or (side > 0 and x > 375): continue       # the corner's own: LAMPS
            (px, pz), y = edge(x, 1.6 - 1.0) if side > 0 else edge(x, -2 * EDGE - (3.0 if lampy else 9.0))
            if abs(px) < 78 or keep.contains(Point(px, pz)): continue
            if side < 0: y = _lawn(px, pz)
            if not lampy: tree(m, px, y, pz, 17 + (i * 7) % 5, 2.4, i + 1000 * off)
            n += 1
    import promenade as PR
    for i, x in enumerate(np.arange(-412, -98, 21.0)):       # one row on the grass just behind the path (A2004-002.781, AM00165; spacing 13-25 ft there)
        px, pz = PR.at(x, PR.TREE_OFF)
        if min(abs(x - a) for a in (-98.9, -257.5)) > 6: tree(m, px, edge(x)[1], pz, 17 + (i * 7) % 5, 2.2, 700 + i); n += 1      # clear of lamps WS1, WS3
    for i, (x, z, y) in enumerate(SAPLINGS): tree(m, x, y, z, 19 + i % 3, .7, 900 + i)
    return n + len(SAPLINGS)


def bush(m, mat, x, z, y, r, h, seed):
    g = np.random.default_rng(seed)
    _cone(m, mat, x, z, y - .4 - GRADE, y + h * .55 - GRADE, r * .8, r, g.uniform(0, 1), 6); _cone(m, mat, x, z, y + h * .55 - GRADE, y + h - GRADE, r, r * .3, g.uniform(0, 1), 6)


_ny = None


def _lawn(x, z):
    """The slope's level, or the New York Building's own lawn where its grading takes over (its spot heights)."""
    global _ny
    import json, frame as F
    from pathlib import Path
    from scipy.interpolate import LinearNDInterpolator
    if _ny is None:
        r = json.loads((Path(__file__).resolve().parents[2] / 'newyork-model' / 'out' / 'placement.json').read_text(encoding='utf-8'))['spot_surfaces_2913'][0]
        from shapely.geometry import Polygon
        q = np.array([[*F.to_local(e, n), h] for e, n, h in r['spots']], float); _ny = (Polygon([F.to_local(*p) for p in r['ring']]), LinearNDInterpolator(q[:, :2], q[:, 2]))
    from shapely.geometry import Point
    y = _T()(x, z)
    if _ny[0].contains(Point(x, z)):
        h = float(_ny[1](x, z))
        if h == h: return h
    return y


PIONEER, URN = (-268, 434), (-112, 416)      # x, z of the statue and of the urn on the loop road's lawn


# the railed steps west of the urn, from the loop road down west-north-west to the narrow path (UO b225 00025): (x, z, level) of the top and the foot, treads, half width.
# Place, fall and width from that photo and A2004-002.781 together (2026-12-23): fill at the road, cut at the path against the 1902 slope.
LOOP_STEPS = ((-145.5, 377.3, 69.3), (-159.5, 359.5, 61.1), 14, 3.3)      # where the two sight lines cross, evened with the first placing: loop_road.py


def _loop_steps():
    """(top, direction down, across, length, level at the top, fall)."""
    a, b = np.array(LOOP_STEPS[0]), np.array(LOOP_STEPS[1]); L = float(np.hypot(*(b - a)[:2])); u = (b - a)[:2] / L
    return a[:2], u, np.array([-u[1], u[0]]), L, float(a[2]), float(a[2] - b[2])


def steps_plan(wide=1.6):
    """The steps' plan with its rails, kept clear of gravel and turf."""
    a, u, v, L, _, _ = _loop_steps(); w = v * (LOOP_STEPS[3] + wide); return Polygon([a - w, a + w, a + w + u * L, a - w + u * L])


def loop_steps(m):
    """Timber steps from the loop road down to the narrow path, a plank rail on posts each side."""
    a, u, v, L, y0, fall = _loop_steps(); n, hw = LOOP_STEPS[2:]; g = L / n
    def bar(p, q, y, z, w, h, mat='tread'):         # a timber from p to q (plan), tops y and z, w wide, h deep
        p, q = np.array(p), np.array(q); d = (q - p) / np.linalg.norm(q - p); e = np.array([-d[1], d[0]]) * w / 2; c = ((p - e, y), (p + e, y), (q + e, z), (q - e, z))
        ST.hexa(m, mat, [(k[0], t - h - GRADE, k[1]) for k, t in c], [(k[0], t - GRADE, k[1]) for k, t in c])
    lev = lambda d: y0 - fall * min(max(d, 0), L) / L      # noqa: E731
    for i in range(n): y = y0 - fall * i / (n - 1); bar(a + u * g * i, a + u * (g * (i + 1) + .1), y, y, 2 * hw, 2.6)
    for s in (1, -1):
        k = a + v * s * (hw + .15); ds = np.linspace(.2, L - .2, 6)
        for d in ds: bar(k + u * (d - .17), k + u * (d + .17), lev(d) + 2.9, lev(d) + 2.9, .34, 5.4)
        for d, e in zip(ds, ds[1:]): bar(k + u * (d - .2), k + u * (e + .2), lev(d) + 3.05, lev(e) + 3.05, .55, .17)


def big_urn(m, T, x, z):
    """The carved urn on a low block, west of the stair: sizes read off UO b225 00025 (4.4 px a foot there), +-10%. Its relief is a plain band here."""
    top = T(x, z + 4.4) + 1.6; lo = min(T(x, z - 4.4), T(x - 4.4, z)) - 1.5; W = 'wall'
    m.box(W, x - 4.4, x + 4.4, lo - GRADE, T(x, z) + .3 - GRADE, z - 4.4, z + 4.4); m.box(W, x - 3.9, x + 3.9, lo - GRADE, top - GRADE, z - 3.9, z + 3.9)
    m.box(W, x - 2.6, x + 2.6, top - GRADE, top + .5 - GRADE, z - 2.6, z + 2.6); y0 = top + .5 - GRADE
    pr = [(1.7, 0), (1.5, .5), (1.6, .8), (2.1, 1.2), (2.4, 1.9), (2.5, 2.8), (2.6, 2.9), (2.6, 4.6), (2.45, 4.75), (2.4, 6.4), (2.6, 6.9), (3.2, 7.3), (3.25, 7.8), (2.7, 7.9), (2.3, 7.3), (0, 7.2)]
    a = np.linspace(0, 2 * math.pi, 25)
    for (r, h), (q, k) in zip(pr, pr[1:]):
        for t, u in zip(a, a[1:]):
            P = lambda c, w, y: (x + c * math.cos(w), y0 + y, z + c * math.sin(w))      # noqa: E731
            v = [P(r, t, h), P(q, t, k), P(q, u, k), P(r, u, h)]; m.poly(W, v if q > 0 else [v[0], v[1], v[3]])


def beds(m):
    """The slide: massed bushes round the platform walk's end and beside the New York Building's stair, a clipped row along the round-landing walk, two pedestals."""
    import hillside
    from shapely.geometry import Point, Polygon
    from shapely.ops import unary_union
    T = _T(); W_ = {n: (w, P) for n, _, w, P in hillside.walks()}; keep = unary_union([LineString(P[:, [0, 2]]).buffer(w / 2 + 2.5) for w, P in W_.values()] + [__import__('loop_road').shapes()[0].buffer(2.5)]); g = np.random.default_rng(5)
    NY = Polygon([(402, 250), (402, 272), (352, 268), (352, 250)])          # by the New York stair: dark shrubs up the bank (bb000403)
    bed = unary_union([Polygon([(238, 464), (253, 446), (251, 420), (246, 395), (243, 372), (205, 362), (172, 400), (190, 436)]), Polygon([(142, 440), (142, 404), (130, 393), (122, 393), (124, 440)]),
                       NY]); x0, z0, x1, z1 = bed.bounds
    for x in np.arange(x0, x1, 5.5):
        for z in np.arange(z0, z1, 5.5):
            q = (x + g.uniform(-1.5, 1.5), z + g.uniform(-1.5, 1.5))
            if bed.contains(Point(q)) and not keep.contains(Point(q)): bush(m, 'rose' if g.random() < .22 and not NY.contains(Point(q)) else 'bush', *q, _lawn(*q), g.uniform(1.4, 2.3), g.uniform(2.0, 3.4), int(g.integers(1e6)))
    for x, y, z in np.r_[W_['bank walk, west'][1], W_['bank walk, east'][1]]:      # the clipped row at the bank's toe, behind its walk (both photographs)
        if 42 < x < 160 or -200 < x < -42: q = (x, z + 6.4); bush(m, 'bush', *q, T(*q), 1.3, 2.2, int(abs(x) * 10))
    # The Pioneer (JWpic-000143) stood ~200 ft west of the stair, where the ground plan prints STATUE: UO b225 00025 and b228 00002 show it from behind,
    # A2004-002.999 from the west. 00025 puts its foot at about x -281, z 422-462; the traced walks cross there, so it stands on the nearest open grass.
    # What stands beside the stair in those photos is a carved urn (URN). The Cowboy at Rest was on the west hillside: cowboy-model/.
    for s in (1, -1): big_urn(m, T, s * URN[0], URN[1])      # a pair: the slide shows the east one, A2004-002.781 both (the east behind the platform's lamp)
    loop_steps(m); __import__('terrace_corner').build(m, _lawn, bush)
    for x, z, f in ((*PIONEER, statues.grazing_horse),):
        top = T(x, z + 9) + 1.0; lo = min(T(x, z - 9), T(x, z)) - 1.5
        statues.flared(m, 'wall', x, lo - GRADE, z, 9.4, 7.4, top - lo - .7, 19.0, 17.0, foot=2.4); m.box('wall', x - 4.1, x + 4.1, top - .7 - GRADE, top - GRADE, z - 8.9, z + 8.9)
        f(m, 'wall', (x, top - GRADE, z), 1.4, 90, h=.15)
    for s, f, turn in ((-1, statues.lewis, 51), (1, statues.clark, -45)):      # at the outer ends of the balustrade (the rail runs off toward the stair in both: JWpic-000139, 000140)
        x, z = ST.rail_line(s)[-1]; x += s * 3.0; z += 1.6; y = ST.Y_TERR - .1; statues.flared(m, 'wall', x, y - .6 - GRADE, z, 7.8, 6.4, 5.9, foot=1.2); m.box('wall', x - 2., x + 2., y + 5.3 - GRADE, y + 6.1 - GRADE, z - 2., z + 2.)
        f(m, 'wall', (x, y + 6.5 - GRADE, z), 1.65, turn, h=.1)


def build(m):
    m.mats.update(MATS)
    for k in MATS: m.parts.setdefault(k, ([], [], []))
    long_steps(m); bench_bank(m); bowl(m); ramp(m); n = boulevard(m); beds(m); print('boulevard lamps and trees', n)

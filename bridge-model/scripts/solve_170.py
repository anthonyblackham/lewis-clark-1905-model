"""MCL JWpic-000170 (from the Government tower) solved on the bridge itself: arches 1-12, the landing, the Trail pier's waterline, the Agricultural Building.
Then the lamps at the Government end and the court's two far lamps. Trail frame u, v; full-scan pixels.
Left free the camera slides out behind the Government Building; data/cam_170.json is the solve held at the front parapet beside the west tower (elev. 106)."""
import sys, json  # noqa: E401
from pathlib import Path
R0 = Path(__file__).resolve().parents[1]; LC = R0.parent; sys.path[:0] = [str(LC / 'peninsula-model/scripts'), str(LC / 'trail-model/scripts'), str(LC / 'building-kit')]
import numpy as np
from scipy.optimize import least_squares
from solve_views import JW, cam, project, gr
import frame as F
W = lambda u, v, y: (*F.to_world(u, v), y)      # noqa: E731
b = lambda x, y: (2020 + x / 6, 1160 + y / 6)      # noqa: E731
a_ = lambda x, y: (1630 + x / 4, 1290 + y / 4)      # noqa: E731
CR = [(740, 935), (697, 970), (650, 1005), (600, 1045), (548, 1088), (490, 1135), (432, 1180), (370, 1228), (300, 1282), (227, 1340), (147, 1405)]
PTS = [(b(*p), W(-1540.6 + 37.28 * (12 - i + .5), -5.5, 26.3), 1.) for i, p in enumerate(CR)] + [(a_(1600, 455), W(-1540.6 + 37.28 * 1.5, -5.5, 26.3), .7),
      (b(780, 998), W(-1020.5, -5.5, 18.), 1.), (b(1240, 1003), W(-1020.5, 29.5, 18.), .7), (b(1255, 597), W(-487., -5.5, 18.), 1.)] + [p for p in JW if np.max(p[2]) > 0][:5]


def solve():
    U = np.array([p[0] for p in PTS], float); X = np.array([p[1] for p in PTS], float); w = np.array([np.broadcast_to(p[2], 2) for p in PTS]); best = None
    pri = [(5, 0, .03), (7, 1405, 60), (8, 1131, 60)]
    for e, n, z in ((7634964, 692962, 125), (7635000, 692900, 130), (7634980, 692840, 160)):
        res = lambda x: np.r_[((project(cam(x), X) - U) * w / 2).ravel(), [(x[i] - v) / s for i, v, s in pri]]      # noqa: E731
        q = least_squares(res, [e, n, z, np.radians(151), -.02, 0, 3300, 1405, 1131], x_scale=[50, 50, 10, .05, .05, .01, 300, 50, 50], loss='soft_l1', max_nfev=600)
        if best is None or q.cost < best[0]: best = q.cost, q.x, project(cam(q.x), X) - U
    return best


def at(c, p, y):
    """pixel -> (u, v) on the level y"""
    R, o, f, cx, cy = c; d = np.array([(p[0] - cx) / f, (p[1] - cy) / f, 1.]) @ R; q = o + (y - o[2]) / d[2] * d; return np.round(F.to_plan(q[0], q[1]), 1).tolist(), q.round(1).tolist()


if __name__ == '__main__':
    k, x, e = solve(); c = cam(x); print('cost', round(k, 1), x[:3].round(1), np.degrees(x[3:6]).round(2), x[6:].round()); print(e.round(1).tolist())
    for y in (43.5, 45., 46.5): print('saucer at', y, {n: at(c, a_(*p), y)[0] for n, p in dict(EA=(200, 512), EB=(378, 430), EC=(624, 322), ED=(822, 240), EE=(995, 168), EF=(1143, 108), W0=(1348, 402), Wend=(1600, 518), W1=(1500, 297), W2=(1627, 213), W3=(1735, 150), W4=(1828, 92)).items()})
    print('awning corners, 39', [at(c, a_(*p), 39.)[0] for p in ((1200, 465), (1400, 575), (1562, 572))], 'wall top, 33.5', [at(c, a_(*p), 33.5)[0] for p in ((1480, 440), (1560, 370))])
    v = lambda x, y: (30 + 1.725 * x, 900 + 1.725 * y)      # noqa: E731
    print('court lamps by the ball (39.7):', {n: (at(c, v(*p), 39.7)[1]) for n, p in dict(G2=(1151, 592), G1=(1263, 365), G6=(992, 367)).items()})

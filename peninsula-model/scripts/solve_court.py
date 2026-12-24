"""The court's two views, 2026-12-23 -> data/views.json (replaces solve_views.py's own result, whose court lay 60-110 ft too far along the slide's line of sight).
1. JWpic-000170: held by the Bridge of Nations' arches 1-12, its landing and the Trail pier's waterline (bridge-model/scripts/solve_170.py's points), the Agricultural
   Building, a stand on the Government Building's front parapet (y -90 +-15 in its frame), and six lawn corners' SIDEWAYS place in the slide.
2. Slide 49-3: solve_views.py's points and those six corners laid on the ground by view 1.
Independent check: the boat landing's booth falls ~20 ft from the Sanborn's landing (80 ft off before); lamps G2, G5 of lamps-model show in the slide within ~10 ft."""
import sys, json, math  # noqa: E401
from pathlib import Path
R0 = Path(__file__).resolve().parents[1]; LC = R0.parent; sys.path[:0] = [str(LC / 'bridge-model/scripts')]
import numpy as np
from scipy.optimize import least_squares
import solve_170 as S
import solve_views as V
OLD = [7632884.3627, 688995.3687, 301.6212, .50533615, -.03707068, .00806082, 9617.8548, 1188.7024, 874.8285]; K2 = 2810 / 1600      # the slide's first camera: it read TIE's world places
TIE = [((960, 1087), (7635112, 692592)), ((402, 1087), (7635208, 692655)), ((505, 948), (7635262, 692555)), ((920, 945), (7635195, 692497)), ((290, 1086), (7635232, 692672)), ((440, 948), (7635290, 692580))]
U, X = (np.array([p[i] for p in S.PTS], float) for i in (0, 1)); w = np.array([np.broadcast_to(p[2], 2) for p in S.PTS]); eu, ev = np.array(S.F.EU), np.array(S.F.EV)
O, t = np.array([7635040.786, 692982.057]), math.radians(28.028); back = np.array([-math.sin(t), math.cos(t)])


def sideways(q, g): g = np.array(g, float); d = g - OLD[:2]; d /= np.linalg.norm(d); return (q[0] - g[0]) * d[1] - (q[1] - g[1]) * d[0]


def ground(c, p):
    y = 29.
    for _ in range(6): g = S.at(c, p, y)[1]; y = float(V.ground(g[0], g[1]))
    return (*g[:2], y)


if __name__ == '__main__':
    def res(q):
        P = X.copy(); P[:15, :2] += q[9] * eu + q[10] * ev; P[:12, 2] += q[11]; c = S.cam(q[:9])
        return np.r_[((S.project(c, P) - U) * w / 2).ravel(), [sideways(S.at(c, (a[0] * K2, a[1] * K2), 30.)[1], g) / 8 for a, g in TIE], q[5] / .03, (q[7] - 1405) / 40, (q[8] - 1131) / 40, q[9] / 8, q[10] / 5, q[11] / .7, ((q[:2] - O) @ back + 90) / 15]
    J = json.load(open(LC / 'bridge-model/data/cam_170.json')); q = least_squares(res, [*J['cam'], *J['shift']], x_scale=[50, 50, 10, .05, .05, .01, 300, 50, 50, 5, 5, 1], loss='soft_l1', max_nfev=300); c = S.cam(q.x[:9]); print('JW', round(q.cost, 1), q.x.round(3).tolist())
    old = V.cam(OLD); tie = [(tuple(V.project(old, np.array([V.gr(*g)]))[0]), ground(c, (a[0] * K2, a[1] * K2)), .7) for a, g in TIE]
    x, e, k = V.solve(V.OSU + tie, OLD, [(7, 1185, 60), (8, 875, 60), (5, 0, .03)]); print('OSU', round(k, 1), x.round(3).tolist(), 'ties px', e[-6:].round().tolist())
    json.dump(dict(OSU=x.tolist(), JW=q.x[:9].tolist()), open(R0 / 'data/views.json', 'w'), indent=1)

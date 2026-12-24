"""SUPERSEDED for data/views.json by solve_court.py (2026-12-23); running this file overwrites it with the older solve.
Two views over the peninsula, solved in world feet (full-size scan pixels) -> data/views.json
OSU: lantern slide 49-3 from the hills (Government group + the peninsula's Sanborn corners); JW: MCL JWpic-000170 from the Government Building."""
import sys; sys.path.append(str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'trail-model/scripts')); from geo import *  # noqa: E401,F403
from scipy.optimize import least_squares
R0 = Path(__file__).resolve().parents[1]; G = json.load(open(LC / 'government-model/out/placement.json')); GD = json.load(open(LC / 'government-model/data/fitted_dims.json')); A = json.load(open(LC / 'agricultural-model/out/placement.json')); AD = json.load(open(LC / 'agricultural-model/data/fitted_dims.json'))


def model(P, x, z, y): a = math.radians(P['rotation_ccw_deg']); return (P['origin_e'] + x * math.cos(a) + z * math.sin(a), P['origin_n'] + x * math.sin(a) - z * math.cos(a), P['grade_ft'] + y)
def gv(x, y, z): return model(G, eval(str(x), {'UC': 226.9, 'L': 453.8}), (eval(str(z), {'F': 247.7}) - 123.85), eval(str(y), {}, GD))      # noqa: E302
def ag(u, w, y): return model(A, u - 238.8, w - 113.6, y)      # noqa: E302
def gr(e, n, up=0): return (e, n, float(ground(e, n)) + up)      # noqa: E302
K = 2370 / 1600
OSU = [((p['px'][0] * K, p['px'][1] * K), gv(*p['ft']), 1.) for p in json.load(open(LC / 'government-model/data/photo_points.json'))['OSU3']['points']]
OSU += [((1833, 1240), gr(7634865, 692072.5), 1.), ((2045, 1222), gr(7634967.7, 692077.5), 1.), ((1741, 1227), gr(7634863.5, 692140), .6), ((1308, 1263), gr(7634672, 692140), 1.), ((1237, 1272), gr(7634634, 692120), .6)]
JW = [((1001, 985), ag(238.8, 113.6, AD['DC']), 1.), ((1001, 975), ag(238.8, 113.6, AD['LT']), .0), ((922, 1066), ag(477, 193.4, AD['GAB']), 1.), ((1073, 1066), ag(477, 33.8, AD['GAB']), 1.), ((890, 1127), ag(477.6, 218, 0), .7), ((1113, 1127), ag(477.6, 9.3, 0), .7), ((1262, 1200), (7636300, 690592, 40), (.7, 0)), ((2697, 1112), (lambda q: (q[0], q[1], 103.))(__import__('frame').to_world(220., 310.)), 1.)]


def cam(x): cy, sy, cp, sp, cr, sr = [f(v) for v in x[3:6] for f in (math.cos, math.sin)]; F = np.array([sy * cp, cy * cp, sp]); r = np.array([cy, -sy, 0]); d = np.cross(F, r); return np.array([cr * r + sr * d, cr * d - sr * r, F]), np.array(x[:3]), x[6], x[7], x[8]
def solve(pts, x0, pri, dims=0):      # noqa: E302
    U = np.array([p[0] for p in pts], float); X = np.array([p[1] for p in pts]); w = np.array([np.broadcast_to(p[2], 2) for p in pts])
    def res(x): return np.r_[((project(cam(x), X) - U) * w / 4).ravel(), [(x[i] - v) / s for i, v, s in pri]]
    q = least_squares(res, x0, x_scale=[50, 50, 10, .05, .05, .01, 300, 50, 50], loss='soft_l1', max_nfev=600); return q.x, project(cam(q.x), X) - U, q.cost


if __name__ == '__main__':
    x, e, c = solve(OSU, [7632700, 688670, 321, math.radians(32), -.05, 0, 10475, 1215, 868], [(7, 1185, 40), (8, 875, 40), (5, 0, .03)]); print('OSU', round(c, 1), x[:3].round(), np.degrees(x[3:6]).round(2), x[6:].round()); print(e.round(1).tolist()); o = dict(OSU=x.tolist())
    # JW170: lawn corners read off the flattened slide hold the near ground
    K2 = 2810 / 1600
    TIE = [((960, 1087), (7635112, 692592)), ((402, 1087), (7635208, 692655)), ((505, 948), (7635262, 692555)), ((920, 945), (7635195, 692497)), ((290, 1086), (7635232, 692672)), ((440, 948), (7635290, 692580))]
    J = JW + [((a[0] * K2, a[1] * K2), gr(*b), .35) for a, b in TIE]; best = None
    J += [((2032, 1452), (7635200, 692048, 18.), .5)]      # Bridge of Nations, west face at the shore (the photo's boat landing sits ~60 ft off the Sanborn's: not used)
    for e0, n0, z0 in ((7634964, 692962, 125), (7634900, 692960, 120), (7635050, 692900, 110)):
        x, e, c = solve(J, [e0, n0, z0, math.radians(151), -.02, 0, 3300, 1405, 1131], [(7, 1405, 90), (8, 1131, 90), (5, 0, .03)]); print('JW', round(c, 2), x[:3].round(), np.degrees(x[3:6]).round(2), x[6:].round(), e.round().tolist())
        if best is None or c < best[1]: best = (x, c)
    o['JW'] = best[0].tolist(); json.dump(o, open(R0 / 'data/views.json', 'w'), indent=1)

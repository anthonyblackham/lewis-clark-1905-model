"""Camera of UO PH037 AM00165 (across the lake to the Government Building) in world feet, then the tents of the peninsula's U.S. Military Camp
projected onto the ground there (26 ft, city datum). Control: the finished Government, lake front, restaurant and boat landing models. -> data/cam_165.json"""
import json, math, sys  # noqa: E401
from pathlib import Path
import cv2, numpy as np
from scipy.optimize import least_squares
R = Path(__file__).resolve().parents[1]; LC = R.parent; O = np.array([7635500., 691500., 0.]); W, H = 9884, 7848
P = json.load(open(LC / 'government-model/out/placement.json')); a = math.radians(P['rotation_ccw_deg']); c, s = math.cos(a), math.sin(a)
gov = lambda x, y, z: (P['origin_e'] + c * x + s * z, P['origin_n'] + s * x - c * z, P['grade_ft'] + y)      # noqa: E731
z7 = lambda x, y: (x / .45 + 2635, y / .45 + 2075)      # noqa: E731  picks on the 0.45x crop
C = [('tower W top', gov(-132.9, 248.7, 101.8), z7(889, 36), 1), ('tower E top', gov(132.9, 248.7, 101.8), z7(1299, 57), 1),
     ('tower W ledge', gov(-132.9, 173.7, 123.8), z7(885, 137), 1), ('tower E ledge', gov(132.9, 173.7, 123.8), z7(1296, 155), 1),
     ('Fisheries SW corner', gov(-469.8, 0, 343.7), z7(329, 400), 1), ('Alaska NE corner', gov(469.8, 0, 343.7), z7(1864, 447), 1),
     ('bandstand finial', (7636299., 690591.7, 53.5), (1066 * 6.59, 621 * 6.59), .15),
     ('restaurant W', (7634866.6, 692072.6, 28.5), z7(45, 430), .7), ('restaurant E', (7634967.6, 692077.5, 28.5), z7(208, 437), .7),
     ('east landing S', (7635594., 692431., 19.), z7(1580, 505), 1), ('east landing E', (7635668., 692471., 19.), z7(1740, 512), 1),
     ('south landing W', (7635307., 692274., 19.), z7(950, 475), .7), ('south landing E', (7635365., 692265., 19.), z7(1080, 485), .7)]
X = np.array([p[1] for p in C]) - O; U = np.array([p[2] for p in C]); w = np.array([p[3] for p in C])


def proj(q, X):
    Y = X @ cv2.Rodrigues(q[:3])[0].T + q[3:6]; return q[6] * Y[:, :2] / Y[:, 2:3] + (W / 2, H / 2 + q[7])


def start(pos, look, f):
    z = np.subtract(look, pos).astype(float); z /= np.linalg.norm(z); x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x); M = np.array([x, np.cross(z, x), z]); return np.r_[cv2.Rodrigues(M)[0].ravel(), -M @ np.asarray(pos, float), f, 0.]


best = None
for e, n in ((7636500, 690050), (7636350, 690000), (7636700, 690200)):
    for f in (10000., 14000.):
        r = least_squares(lambda q: ((proj(q, X) - U) * w[:, None]).ravel().tolist() + [q[7] / 60], start(np.array([e, n, 130]) - O, np.array([7635600, 692200, 20]) - O, f), x_scale='jac', loss='soft_l1', f_scale=15, max_nfev=400)
        if best is None or r.cost < best.cost: best = r
q = best.x; M = cv2.Rodrigues(q[:3])[0]; cam = -M.T @ q[3:6] + O; print('camera', cam.round(1), 'focal', round(q[6]), 'centre dy', round(q[7]))
for p, v in zip(C, proj(q, X) - U): print(f'  {p[0]:20s}', v.round(1))


def ground(x, y, z=26.):
    d = M.T @ np.array([(x - W / 2) / q[6], (y - H / 2 - q[7]) / q[6], 1.]); k = (z - cam[2]) / d[2]; return cam + k * d, k * q[6] ** -1


# Depth along these grazing rays is anchored on two things the plan gives: the mess house's foot (row 270) and the shore (row 388).
FIX = lambda y: y - (12 + (y - 270) * 31 / 118)      # noqa: E731
# (x, foot row, width) on the crop at (6721, 2800); 'bell' = square tent with a pointed top, door toward the lake
T = {'bell': [(342, 300, 42), (452, 270, 42), (540, 277, 40), (577, 277, 42), (628, 284, 42), (667, 282, 44), (732, 294, 44), (767, 290, 42), (892, 296, 42), (935, 292, 50), (997, 292, 50), (1168, 290, 46), (1240, 282, 40), (671, 330, 60), (752, 316, 50), (775, 330, 60), (935, 320, 60), (1200, 312, 42)],
     'wall': [(1055, 326, 50), (1110, 316, 112)], 'fly': [(855, 325, 98), (996, 325, 68)], 'shed': [(518, 262, 165)]}
# the back row's feet, smoothed: one tent's row reads +-4 px = +-40 ft of depth, but the tents stand in line
B = np.array([(x, y) for x, y, _ in T['bell'] if x > 440 and y < 300]); LINE = np.polyfit(B[:, 0], B[:, 1], 1); T['bell'] = [(x, float(np.polyval(LINE, x)) + 6 if x > 440 and y < 300 else y, wd) for x, y, wd in T['bell']]
sys.path.insert(0, str(R / 'scripts')); from build_camps import DEM, TF, ground as dem  # noqa: E402
out = {}
for k, v in T.items():
    for x, y, wd in v:
        z = 26.
        for _ in range(6): g, ft = ground(x + 6721, FIX(y) + 2800, z); z = .5 * z + .5 * min(max(dem(g[0], g[1]), 22.), 28.)
        out.setdefault(k, []).append([round(float(g[0]), 1), round(float(g[1]), 1), round(float(wd * ft), 1)])
json.dump({'photo': 'UO PH037 AM00165', 'origin': O.tolist(), 'cam': q.tolist(), 'camera_world': cam.tolist(), 'size': [W, H], 'tents_e_n_width': out}, open(R / 'data/cam_165.json', 'w'), indent=1)

"""The bandstand's true size from UO PH037 b225 00025, whose camera is solved WITHOUT the bandstand: Government Building towers across the lake (finished
model), the plaza wall and ticket office (Sanborn sheet 1). The podium's and eave's corners are then projected. Pixels: the full scan / 4.33."""
import json, math, sys  # noqa: E401
from pathlib import Path
import cv2, numpy as np  # noqa: E401
from scipy.optimize import least_squares
LC = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(LC / 'lakefront-model/scripts')); import frame as F  # noqa: E402
O = np.array([7636300., 690592., 0.]); PP = np.array([833., 793.])                  # the print's centre
P = json.load(open(LC / 'government-model/out/placement.json')); a = math.radians(P['rotation_ccw_deg']); c, s = math.cos(a), math.sin(a)
gov = lambda x, y, z: (P['origin_e'] + c * x + s * z, P['origin_n'] + s * x - c * z, P['grade_ft'] + y)  # noqa: E731
sb = lambda x, y, z=21.: (7636190 + x * .16923, 690700 - y * .16923, z)              # noqa: E731  picks on the Sanborn crop
g1 = lambda x, y: (860 + x / 9, 800 + y / 9); g2 = lambda x, y: (1000 + x / 7.5, 800 + y / 7.5); g3 = lambda x, y: (440 + x / 3.7, 540 + y / 3.7)  # noqa: E731,E702
C = [('tower W top', gov(-132.9, 248.7, 101.8), g3(1202, 38), 1), ('tower E top', gov(132.9, 248.7, 101.8), g3(1615, 45), 1),
     ('tower W ledge', gov(-132.9, 173.7, 123.8), g3(1202, 150), 1), ('tower E ledge', gov(132.9, 173.7, 123.8), g3(1613, 160), 1),
     ('Fisheries SW', gov(-469.8, 0, 343.7), g3(645, 424), 1), ('landing W', (7635307., 692274., 19.), g3(1290, 490), .5), ('landing E', (7635365., 692265., 19.), g3(1405, 490), .5),
     ('booth SE', sb(82, 440), g1(478, 505), 1), ('office W', sb(290, 157), g1(1257, 425), 1), ('office E', sb(347, 150), g1(1393, 430), 1)]
LINE = [(sb(82, 440), sb(425, 950), [g1(560, 548), g1(700, 640), g1(845, 755), g1(950, 822)])]          # the west wall's deck edge
W3 = np.array([p[1] for p in C]) - O; U = np.array([p[2] for p in C]); w = np.array([p[3] for p in C])


def pr(q, X, up=None):
    Y = X @ cv2.Rodrigues(q[:3])[0].T + q[3:6]; return q[6] * Y[:, :2] / Y[:, 2:3] + PP + (0, q[7])


def look(p, t):
    z = np.subtract(t, p); z = z / np.linalg.norm(z); x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x); return np.array([x, np.cross(z, x), z])


def solve(drop=None):
    k = np.ones(len(C)) if drop is None else (np.arange(len(C)) != drop).astype(float); best = None

    def res(q):
        r = [((pr(q, W3) - U) * (w * k)[:, None]).ravel(), [q[7] / 40]]
        for A, B, ps in LINE:
            a_, b_ = pr(q, np.array([A, B]) - O); n = np.array([a_[1] - b_[1], b_[0] - a_[0]]); n = n / np.linalg.norm(n); r.append([(np.array(p) - a_) @ n for p in ps])
        return np.concatenate(r)
    for x, z in ((-150, 700), (150, 700), (0, 500), (-250, 900)):
        p = np.array([*F.to_world(x, z), 130.]) - O; M = look(p, np.array([*F.to_world(-150, -300), 21.]) - O)
        r = least_squares(res, np.r_[cv2.Rodrigues(M)[0].ravel(), -M @ p, 1700., 0], x_scale=[.02] * 3 + [20] * 3 + [150, 20], loss='soft_l1', f_scale=1.5, max_nfev=400)
        if best is None or r.cost < best.cost: best = r
    return best.x, best.cost


def drop_to(q, uv, z):
    M = cv2.Rodrigues(q[:3])[0]; cam = -M.T @ q[3:6]; d = M.T @ np.array([(uv[0] - PP[0]) / q[6], (uv[1] - PP[1] - q[7]) / q[6], 1.]); t = (z - cam[2]) / d[2]; e = cam + t * d + O; return np.array(F.to_local(e[0], e[1]))


# image corners, left to right: podium cornice, column feet (centres), eave corners
POD = [g2(118, 478), g2(200, 548), g2(450, 578), g2(745, 575), g2(860, 530)]
EAV = [g2(155, 245), g2(462, 298), g2(770, 292), g2(955, 250)]
MEN = [((g1(1478, 405)), (g1(1478, 320))), (g2(1380, 650), g2(1380, 560)), (g2(1352, 768), g2(1352, 675)), (g2(1380, 535), g2(1380, 450))]


def octfit(L):                                                                      # centre, circumradius, turn of a regular octagon through ordered corners
    L = np.array(L); n = len(L)
    f = lambda v: np.concatenate([[v[0] + v[2] * math.sin(v[3] + i * math.pi / 4) - L[i, 0], v[1] + v[2] * math.cos(v[3] + i * math.pi / 4) - L[i, 1]] for i in range(n)])  # noqa: E731
    r = min((least_squares(f, [*L.mean(0), 25, t], bounds=([-99, -99, 5, -99], [99, 99, 60, 99])) for t in np.arange(0, 6.3, .7)), key=lambda r: r.cost); return r.x, math.sqrt(2 * r.cost / n)


if __name__ == '__main__':
    for d in [None] + ([0, 1, 4, 7, 8, 9] if len(sys.argv) > 1 else []):
        q, cost = solve(d); M = cv2.Rodrigues(q[:3])[0]; cam = -M.T @ q[3:6] + O
        print('\nwithout', C[d][0] if d is not None else '-', 'cost', round(cost, 1), 'camera', cam.round(), np.round(F.to_local(*cam[:2])), 'f', q[6].round(), 'dy', q[7].round(1))
        if d is None: print('  resid', [(p[0], *np.round(e, 1).tolist()) for p, e in zip(C, pr(q, W3) - U)])
        for h in (4.3, 5.0, 6.0):
            v, e = octfit([drop_to(q, p, 21 + h) for p in POD]); print(f'  podium top at {h}: across flats {2 * v[2] * math.cos(math.pi / 8):.1f}  centre {v[0]:.1f},{v[1]:.1f}  misfit {e:.1f}')
        for h in (17.5, 20., 22.):
            v, e = octfit([drop_to(q, p, 21 + h) for p in EAV]); print(f'  eave at {h}: across flats {2 * v[2] * math.cos(math.pi / 8):.1f}  centre {v[0]:.1f},{v[1]:.1f}  misfit {e:.1f}')
        if d is None:
            for a_, b_ in MEN:
                g = drop_to(q, a_, 21); lo, hi = 0, 12.
                X = np.array([[*F.to_world(*g), 21 + t] for t in np.linspace(0, 10, 101)]) - O; k = np.argmin(abs(pr(q, X)[:, 1] - b_[1])); print('  man at', g.round(), 'height', k / 10)

"""Joint solve of the bandstand from UO PH037 b225 00025 (lake view, band25.py) and b216 00891 (close up): two free cameras, one bandstand. Free: its centre,
base height above 21, and each level's height and width across the flats. 00025's camera is held by the Government Building, plaza wall and ticket office."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))  # noqa: E401,E702
import math, cv2, numpy as np; from scipy.optimize import least_squares  # noqa: E401,E702
import band25 as B; from band25 import g2, sb, gov, F, O, look  # noqa: E401,E702
h1 = lambda x, y: (16 + x / 4.7, 640 + y / 4.7); h2 = lambda x, y: (440 + x / 3.2, 730 + y / 3.2)  # noqa: E731,E702
PC = np.array([801., 692.]); N = None
FIX = [('office W', sb(290, 157), h1(1128, 755), 1), ('office E', sb(347, 150), h1(1388, 755), 1), ('Alaska end', gov(469.8, 25, 343.7), h1(628, 190), 1), ('far shore', gov(430, -8.5, 480), h1(560, 345), 1)]
XF = np.array([p[1] for p in FIX]) - O; UF = np.array([p[2] for p in FIX])
LV = ['foot', 'podium', 'eave', 'attic']                                            # octagon levels; corners by k, counted from the one at angle 22.5 + 45 k
O25 = {'podium': [(4, g2(118, 478)), (3, g2(200, 548)), (2, g2(450, 578)), (1, g2(745, 575)), (0, g2(860, 530))], 'foot': [(1, g2(745, 625))],
       'eave': [(3, g2(155, 245)), (2, g2(462, 298)), (1, g2(770, 292)), (0, g2(955, 250))], 'attic': [(3, g2(215, 183)), (2, g2(465, 208)), (1, g2(745, 208)), (0, g2(858, 180))]}
O891 = {'podium': [(4, h2(55, 105)), (3, h2(425, 130)), (2, h2(1122, 130))], 'foot': [(2, h2(1118, 308))],
        'eave': [(4, (401, 562)), (3, (538, 541)), (2, (812, 543)), (1, (995, 565))], 'attic': [(4, (467, 520)), (3, (585, 502)), (2, (787, 502)), (1, (937, 521))]}
T25, T891 = {'top': (1000 - 150 + 863 / 4, 740 + 155 / 4), 'pole': (850 + 866 / 4, 740 + 8 / 4)}, {'top': (711, 333), 'pole': (713, 152)}


def pr891(q, X): Y = X @ cv2.Rodrigues(q[:3])[0].T + q[3:6]; return q[6] * Y[:, :2] / Y[:, 2:3] + PC + (0, q[7])  # noqa: E704


def world(x, z, y): e, n = F.to_world(x, z); return np.array([e, n, 21 + y]) - O  # noqa: E704


def shape(v):                                                                       # v: cx cz | base, podium, eave, attic, top, pole (ft above 21) | AF podium, eave, attic
    H = dict(zip(LV + ['top', 'pole'], v[2:8])); A = dict(foot=v[8], podium=v[8] + .8, eave=v[9], attic=v[10])
    def cor(l, k): r = A[l] / 2 / math.cos(math.pi / 8); t = math.radians(22.5 + 45 * k); return world(v[0] + r * math.cos(t), v[1] + r * math.sin(t), H[l])  # noqa: E306,E704
    return cor, lambda t: world(v[0], v[1], H[t])


def res(p, sh=0, parts=False, tie=1.):
    q, r, v = p[:8], p[8:16], p[16:]; cor, ax = shape(v); W = np.array([B.pr(q, B.W3) - B.U]).reshape(-1, 2) * B.w[:, None]
    out = [W.ravel(), [q[7] / 40, r[7] / 60, (v[0] + 1.2) / 3 * tie, v[1] / 3 * tie, (v[2] - 3.6) * 4 * SLOPE]]
    e25 = {l: np.array([B.pr(q, cor(l, k)[None])[0] - u for k, u in P]) for l, P in O25.items()}; e25['foot'] = e25['foot'] * .4
    e89 = {l: np.array([pr891(r, cor(l, k + sh)[None])[0] - u for k, u in P]) for l, P in O891.items()}
    t = [B.pr(q, ax(k)[None])[0] - u for k, u in T25.items()] + [(pr891(r, ax(k)[None])[0] - u) / 2 for k, u in T891.items()]
    eF = (pr891(r, XF) - UF) / 1.5
    if parts: return e25, e89, t, eF, W
    return np.concatenate([*out, *[e.ravel() for e in e25.values()], *[e.ravel() / 2 for e in e89.values()], np.ravel(t), eF.ravel()])


g1w = None; SLOPE = float('slope' in sys.argv)      # 'slope': the foot held at the plaza's measured level (24.6 ft; band_checks.py)
if __name__ == '__main__':
    q0, _ = B.solve(); best = None; tie = 0. if 'free' in sys.argv else 1.
    for sh in (0, -1):
        for x, z in ((-70, 110), (-20, 130), (-110, 70), (10, 130)):
            p = world(x, z, 12); M = look(p, world(5, 0, 14)); r0 = np.r_[cv2.Rodrigues(M)[0].ravel(), -M @ p, 1500, 0]
            s = least_squares(res, np.r_[q0, r0, [-1, 0, 3, 8, 26, 30, 45, 62, 48, 60, 47]], args=(sh, False, tie), loss='soft_l1', f_scale=1.5, max_nfev=300,
                              x_scale=[.02] * 3 + [20] * 3 + [150, 20] + [.05] * 3 + [10] * 3 + [150, 20] + [3] * 11)
            if best is None or s.cost < best[0]: best = (s.cost, sh, s.x)
    cost, sh, p = best; v = p[16:]; print('cost', round(cost, 1), 'turn', sh)
    print('centre', v[:2].round(1), ' heights above 21: foot %.1f podium %.1f eave %.1f attic %.1f dome top %.1f pole %.1f' % tuple(v[2:8])); print('above its foot:', (v[3:8] - v[2]).round(1))
    print('across flats: podium %.1f eave %.1f attic %.1f' % tuple(v[8:]))
    for n, q in (('00025', p[:8]), ('00891', p[8:16])):
        c = -cv2.Rodrigues(q[:3])[0].T @ q[3:6] + O; print(n, 'camera', np.round(F.to_local(c[0], c[1]), 0), 'elev', round(c[2], 1), 'f', round(q[6]), 'dy', round(q[7], 1))
    for a in res(p, sh, True): print('  ', {k: np.round(e, 1).tolist() for k, e in a.items()} if isinstance(a, dict) else np.round(a, 1).tolist())
    np.save(Path(__file__).with_name('band_joint.npy'), p)

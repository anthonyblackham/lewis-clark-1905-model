"""stair_tri.py plus UO PH037 b228 00027 (summer 1905, down the stair from the upper flight; camera free, held by the Government Building and Fisheries).
Then the bandstand, never used in the fit, is tested in 00027: its size left free with 1.0 = the model.   ['drop25' | 'drop922']"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))  # noqa: E401,E702
import math, numpy as np, cv2; from scipy.optimize import least_squares  # noqa: E401,E702
import stair_tri as T; from stair_tri import p25, p922, s25, g2, B, J, F0  # noqa: E401,E702
s27 = lambda x, y: (640 + x / 2.6, 480 + y / 2.6); C27 = np.array([893., 828.])      # noqa: E731
P = dict(T.PAIR); O27 = {'head saucer': (None, s27(958, 765)), 'viewpoint saucer': (s27(412, 790), s27(1067, 770)), 'pair A saucer': (s27(343, 735), s27(1166, 710)), 'pair B saucer': (s27(153, 608), s27(1463, 576))}
P['viewpoint saucer'] = (s25(855, 127), s25(1290, 122), None, None); P['pair A saucer'] = (s25(1105, 160), s25(1586, 155), (798, 418), (618.5, 415)); P['pair B saucer'] = (s25(1655, 262), None, (768, 393), (627, 390)); P['twin saucer'] = (s25(373, 193), s25(1616, 175), P['twin saucer'][2], P['twin saucer'][3])
N = list(P); GOV = [(B.C[i][1], u) for i, u in ((0, s27(829, 70)), (1, s27(1207, 58)), (2, s27(832, 178)), (3, s27(1209, 170)), (4, s27(322, 440)))]


def loc(e): x, z = B.F.to_local(e[0], e[1]); return (x, e[2] - 21, z)      # noqa: E704


XG = np.array([loc(e) for e, _ in GOV]); UG = np.array([u for _, u in GOV])


def p27(q, X): Y = np.atleast_2d(X) @ cv2.Rodrigues(q[:3])[0].T + q[3:6]; return q[6] * Y[:, :2] / Y[:, 2:3] + C27 + (0, q[7])      # noqa: E704


def resid(v, w):
    q, r, X = v[:9], v[9:17], v[17:].reshape(-1, 3); out = [((p922(q, T.XA) - T.UA) / 12).ravel() * w[1], q[7:9] / 120, (p27(r, XG) - UG).ravel() / 1.5, [r[7] / 60]]
    for n, (x, y, z) in zip(N, X):
        W, E, w9, e9 = P[n]; xs = np.array([(-x, y, z), (x, y, z)]); a = p25(xs); out += [(a[i] - u) * w[0] for i, u in ((0, W), (1, E)) if u is not None]; b = p922(q, xs); out += [(b[i] - u) / 3 * w[1] for i, u in ((0, w9), (1, e9)) if u is not None]
        c = p27(r, xs); out += [(c[i] - u) / 2 for i, u in enumerate(O27.get(n, ())) if u is not None]
        out.append(np.array([x - 25, y - 30, z - 160]) / 400)
    for a, b in T.SAME: out.append((X[N.index(a)] - X[N.index(b)])[[0, 2]] * 2)
    return np.concatenate([np.ravel(o) for o in out])


def solve(w=(1., 1.)):
    s0 = T.solve(); X0 = [*s0.x[9:].reshape(-1, 3), (16, 40, 205), (16, 42, 235), (17, 46, 262)]; best = None
    for z in (300., 340.):
        c = np.array([3., 48., z]); d = np.array([-120., 20, -1500]) - c; d /= np.linalg.norm(d); r = np.cross(d, [0, 1., 0]); r /= np.linalg.norm(r); M = np.array([r, np.cross(d, r), d])
        s = least_squares(resid, np.r_[s0.x[:9], cv2.Rodrigues(M)[0].ravel(), -M @ c, 1450, 0, np.ravel(X0)], args=(w,), loss='soft_l1', max_nfev=250, x_scale=[.02] * 3 + [10] * 3 + [100, 20, 20] + [.02] * 3 + [10] * 3 + [100, 20] + [3] * (3 * len(N)))
        if best is None or s.cost < best.cost: best = s
    return best


def band(r):      # the bandstand in 00027: foot fixed, size free, and the camera as solved from everything else
    v = np.load(F0)[16:]; u = {('attic', 0): s27(925, 632), ('attic', 1): s27(793, 640), ('attic', 2): s27(605, 645), ('attic', 3): s27(478, 640), ('eave', 0): s27(984, 668), ('eave', 1): s27(808, 697), ('eave', 2): s27(593, 697), ('eave', 3): s27(415, 685), ('top', 0): s27(690, 430)}
    def pts(s, dx=0, dz=0): w = v.copy(); w[2:8] = 3.8 + (v[2:8] - v[2]) * s; w[8:] = v[8:] * s; w[0], w[1] = -1.2 + dx, dz; cor, ax = J.shape(w); return np.array([loc((ax('top') if l == 'top' else cor(l, k)) + J.O) for l, k in u])      # noqa: E306,E704
    U = np.array(list(u.values())); f = lambda a: (p27(r, pts(a[0], a[1], a[2])) - U).ravel()      # noqa: E731
    o = least_squares(lambda a: np.r_[f(a), a[1] / 3, a[2] / 3], [1., 0, 0], loss='soft_l1'); return o.x, f(o.x).reshape(-1, 2).round(1).tolist(), np.abs(f([1., 0, 0])).mean()


if __name__ == '__main__':
    w = {'drop25': (.02, 1.), 'drop922': (1., .02)}.get(sys.argv[1] if len(sys.argv) > 1 else '', (1., 1.)); s = solve(w); q, r, X = s.x[:9], s.x[9:17], s.x[17:].reshape(-1, 3); cam = lambda q: (-cv2.Rodrigues(q[:3])[0].T @ q[3:6] + [0, 21, 0]).round(1)      # noqa: E731
    print('cost', round(s.cost, 1), '00922', cam(q), '00027', cam(r), 'f', r[6].round(), 'gov resid', (p27(r, XG) - UG).round(1).tolist())
    for n, x in zip(N, X):
        xs = np.array([(-x[0], x[1], x[2]), x]); g = lambda A, U: [np.round(a - u, 1).tolist() if u is not None else None for a, u in zip(A, U)]      # noqa: E731
        print(f'  {n:18s} x {x[0]:5.1f} level {x[1] + 21:5.1f} z {x[2]:6.1f}  25', g(p25(xs), P[n][:2]), '922', g(p922(q, xs), P[n][2:]), '27', g(p27(r, xs), O27.get(n, (None, None))))
    b = band(r); print('bandstand in 00027: size', b[0][0].round(3), 'moved', b[0][1:].round(1), 'mean miss at 1.0:', round(b[2], 1), 'px'); np.save(T.R / 'data/stair_tri3.npy', s.x) if len(sys.argv) < 2 else None
    print('flight from 00922:', *[(lab, lv, *[T.ray922(q, T.s922(*u), lv)[[0, 2]].round(1).tolist() for u in us]) for lab, us, lv in (('top', ((650, 492), (1205, 490)), 40), ('bottom', ((617, 890), (1340, 880)), 27), ('bottom', ((617, 890), (1340, 880)), 28.5), ('bottom', ((617, 890), (1340, 880)), 30))], sep='\n   ')

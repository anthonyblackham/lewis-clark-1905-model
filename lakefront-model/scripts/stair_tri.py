"""The lower Grand Stairway triangulated (2026-12-23): UO PH037 b225 00025 (camera from the bandstand work, small-buildings-model/data/band_joint.npy, held by the
Government Building, plaza wall and ticket office) and b216 00922 (up the axis; camera free, held by the Agricultural dome and the Foreign Palace towers).
Lamps and urns stand in mirrored pairs about the axis: x, y, z of each pair is free. The 1.0 ft tread assumed before is not used."""
import json, math, sys  # noqa: E401
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R.parent / 'small-buildings-model/data'), str(R / 'scripts')]
import cv2, numpy as np  # noqa: E401
from scipy.optimize import least_squares
import band25 as B, band_joint as J  # noqa: E401
from band25 import g2
s25 = lambda x, y: (1060 + x / 5, 880 + y / 5); s922 = lambda x, y: (220 + x / 1.7, 360 + y / 1.7)      # noqa: E731
q25 = np.load(R.parent / 'small-buildings-model/data/band_joint.npy')[:8]; PC = np.array([800., 509.5]); FT0 = 21.; F0 = R.parent / 'small-buildings-model/data/band_joint.npy'
# pair: 25 west, 25 east, 922 west (right), 922 east (left)
PAIR = {'head saucer': (g2(993, 583), g2(1578, 578), s922(1257, 265), s922(607, 262)), 'head lamp foot': (s25(364, 88), s25(753, 86), s922(1257, 412), s922(605, 408)),
        'parapet saucer': (s25(98, 44), s25(1235, 33), s922(1632, 246), s922(107, 240)), 'parapet lamp foot': (s25(96, 118), s25(1235, 125), s922(1632, 368), s922(104, 370)),
        'twin saucer': (s25(373, 193), None, s922(1370, 213), s922(307, 207)), 'urn rim': (g2(820, 718), g2(1400, 717), s922(1413, 598), s922(541, 610))}
SAME = [('head saucer', 'head lamp foot'), ('parapet saucer', 'parapet lamp foot')]
A = json.load(open(R / 'data/photo_points.json', encoding='utf-8'))['P922']['points'][:6]; ev = lambda t: float(eval(t)); XA = np.array([[ev(v) for v in p['ft']] for p in A]); UA = np.array([p['px'] for p in A], float)      # noqa: E731


def p922(q, X): Y = np.atleast_2d(X) @ cv2.Rodrigues(q[:3])[0].T + q[3:6]; return q[6] * Y[:, :2] / Y[:, 2:3] * [1, 1] + PC + q[7:9]      # noqa: E704


def p25(X): return B.pr(q25, np.array([J.world(x, z, y) for x, y, z in np.atleast_2d(X)]))      # noqa: E704


N = list(PAIR)


def resid(v, w25=1.):
    q, X = v[:9], v[9:].reshape(-1, 3); out = [((p922(q, XA) - UA) / 4).ravel(), q[7:9] / 120]
    for n, (x, y, z) in zip(N, X):
        W, E, w9, e9 = PAIR[n]; xs = np.array([(-x, y, z), (x, y, z)])
        a = p25(xs); out += [(a[0] - W) * w25] + ([(a[1] - E) * w25] if E is not None else []); b = p922(q, xs); out += [(b[0] - w9) / 3, (b[1] - e9) / 3]
    for a, b in SAME: out.append((X[N.index(a)] - X[N.index(b)])[[0, 2]] * 2)
    return np.concatenate([np.ravel(o) for o in out])


def solve(w25=1.):
    best = None; X0 = [(15, 33, 107), (15, 25, 107), (41, 33, 116), (41, 25, 116), (43, 34, 200), (17, 13, 80)]
    for h, z in ((32, 14), (40, 5), (30, -20)):
        for f in (1200., 1500.):
            c = np.array([10., h, z]); d = np.array([-5., 30, 300]) - c; d /= np.linalg.norm(d); r = np.cross(d, [0, 1., 0]); r /= np.linalg.norm(r); M = np.array([r, np.cross(d, r), d])
            s = least_squares(resid, np.r_[cv2.Rodrigues(M)[0].ravel(), -M @ c, f, 0, 0, np.ravel(X0)], kwargs=dict(w25=w25), x_scale=[.02] * 3 + [10] * 3 + [100, 20, 20] + [3] * 18, loss='soft_l1', max_nfev=200)
            if best is None or s.cost < best.cost: best = s
    return best


def ray922(q, uv, level=None, z=None):
    M = cv2.Rodrigues(q[:3])[0]; c = -M.T @ q[3:6]; d = M.T @ np.array([*((np.array(uv) - PC - q[7:9]) / q[6]), 1.]); t = (level - FT0 - c[1]) / d[1] if level is not None else (z - c[2]) / d[2]; return c + t * d


if __name__ == '__main__':
    s = solve(); q, X = s.x[:9], s.x[9:].reshape(-1, 3); M = cv2.Rodrigues(q[:3])[0]; print('cost', round(s.cost, 1), '00922 camera x y(city) z', (-M.T @ q[3:6] + [0, 21, 0]).round(1), 'f', q[6].round(), 'shift', q[7:9].round())
    print('anchors', (p922(q, XA) - UA).round(1).tolist())
    for n, x in zip(N, X):
        xs = np.array([(-x[0], x[1], x[2]), x]); W, E, w9, e9 = PAIR[n]; print(f'{n:18s} x {x[0]:5.1f}  level {x[1] + 21:5.1f}  z {x[2]:6.1f}', ' 25:', (p25(xs) - np.array([W, E or W])).round(1).tolist(), ' 922:', (p922(q, xs) - np.array([w9, e9])).round(1).tolist())
    np.save(R / 'data/stair_tri.npy', s.x)
    print('flight from 00922 (rays to a level):')
    for lab, l, r_, lv in (('top step', (650, 492), (1205, 490), (39, 40, 41)), ('bottom step', (617, 890), (1340, 880), (26, 27, 28))):
        for v in lv: a, b = ray922(q, s922(*l), v), ray922(q, s922(*r_), v); print('  ', lab, v, 'east', a[[0, 2]].round(1), 'west', b[[0, 2]].round(1))
    for lab, uv in (('viewpoint rail top', (845, 243)), ('viewpoint wall foot', (845, 352))):
        for lv in ((51, 52) if 'top' in lab else (39, 40, 41)): print('  ', lab, lv, ray922(q, s922(*uv), lv)[[0, 2]].round(1))
    J_ = s.jac; C = np.linalg.pinv(J_.T @ J_); print('sigma z (at 1 px):', dict(zip(N, np.sqrt(np.diag(C))[9:].reshape(-1, 3).round(1).tolist())))

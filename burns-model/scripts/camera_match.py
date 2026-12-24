"""Front photo (Multnomah County Library JWpic-000151) solved with the cottage's dimensions, starting from the Sanborn. Writes data/cam.json"""
import sys, json, math; from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / 'scripts'), str(R.parent / 'building-kit')]
import numpy as np, camfit as C, plan as P
from scipy.optimize import least_squares
W, H = 1600, 1165
d0 = dict(W=16.2, B=49.6, zB=0., L=71.6, zC=-4.8, K=8.8, K2=7., AP=17., RT=14.8, DH=6.4, FE=6.9); sg = dict(W=1.2, B=3., zB=.3, L=1.5, zC=2., K=3, K2=2, AP=4, RT=4, DH=.35, FE=1.5)
PTS = [('NE base', (395, 878), '0,0,0', 1), ('SE base', (173, 853), '0,0,-W', 1), ('NW base', (1411, 838), 'L,0,zC', 1), ('skew foot N', (397, 612), '0,K,0', 1), ('skew foot S', (190, 625), '0,K,-W', .7), ('apex', (275, 395), '0,AP,-W/2', .6),
 ('ridge E', (365, 440), '2.4,RT,-W/2', .8), ('ridge W', (1278, 592), 'L-.12*W,RT,zC-W/2*.99', .8), ('eave W', (1411, 712), 'L,K2,zC', .8), ('bend', (1297, 847), 'B,0,zB', .7), ('door1 L', (657, 684), '18.4,DH,0', 0), ('eave line 1', (420, 662), '.9,FE,.6', .5), ('eave line 2', (1000, 692), '35,FE,.6', 0)]
K = list(d0)
def pts(d, E=None): return np.array([eval(e, {}, d) for _, _, e, _ in (E or PTS)], float)
U = np.array([p[1] for p in PTS], float); w = np.array([p[3] for p in PTS])
def res(x):
    d = dict(zip(K, x[9:])); r = (C.project(x[:9], pts(d), W, H) - U) * w[:, None] / 2.5
    # both door 1 jamb lines: head and sill of the same upright, 6.4 ft
    return np.r_[r.ravel(), x[7] / .04, x[8] / .06, [(d[k] - d0[k]) / sg[k] for k in K], (x[6] - 2000) / 900]
c = C.solve(pts(d0)[w > 0], U[w > 0], W, H); q = least_squares(res, np.r_[c.x, 0, 0, list(d0.values())], loss='soft_l1', f_scale=2, x_scale='jac', max_nfev=800); x = q.x; d = {k: round(float(v), 2) for k, v in zip(K, x[9:])}
if __name__ == '__main__':
    import cv2
    e = np.linalg.norm(C.project(x[:9], pts(dict(zip(K, x[9:]))), W, H) - U, axis=1); print([(p[0], round(v, 1)) for p, v in zip(PTS, e)]); Rm, _ = cv2.Rodrigues(x[:3]); cc = -Rm.T @ x[3:6]; f = Rm.T @ np.array([0, 0, 1.]); w0, w1 = P.to_world(cc[0], cc[2]), P.to_world(cc[0] + f[0], cc[2] + f[2])
    print('cost', round(q.cost, 1), d, 'cam', cc.round(1), [round(v) for v in w0], 'bearing', round(math.degrees(math.atan2(w1[0] - w0[0], w1[1] - w0[1])) % 360, 1), 'f', round(x[6]), x[7:9].round(3)); json.dump(dict(cam=x[:9].tolist(), dims=d, W=W, H=H), open(R / 'data/cam.json', 'w'), indent=1)
    at = lambda px, ax, v: C.probe(x[:9], px, W, H, (ax, v), {}).round(2)      # noqa: E731
    F = {'w1': (529, 681, 578, 774), 'adm': (629, 720, 657, 744), 'd1': (657, 684, 720, 877), 'w2': (838, 699, 873, 780), 'sign': (935, 705, 992, 749), 'w3': (1058, 725, 1084, 781), 'd2': (1118, 708, 1156, 850), 'w4': (1194, 717, 1209, 781), 'd3': (1264, 717, 1296, 849)}
    for k, (a, b, c_, e_) in F.items(): print(k, at((a, b), 'z', 0)[:2], at((c_, e_), 'z', 0)[:2])
    t = (d['zC']) / (d['L'] - d['B'])
    for k, px in {'w5 TL': (1361, 731), 'w5 BR': (1367, 777)}.items():
        best = min((abs(at(px, 'x', X)[2] - (X - d['B']) * t), X, at(px, 'x', X)[1]) for X in np.arange(d['B'], d['L'], .1)); print(k, best)
    for k, px in {'chim TL': (252, 365), 'chim top': (303, 350), 'chim F corner base': (303, 447), 'chimR': (355, 365), 'chim cap b': (303, 362), 'pole1 foot': (633, 480), 'pole1 top': (632, 212), 'ch2 L': (783, 470), 'ch2 F': (834, 460), 'ch2 R': (866, 465), 'ch2 Fbase': (835, 543), 'ch2 top': (834, 454), 'pole2 ft': (1152, 568), 'pole2 top': (1149, 364), 'pole3 ft': (1279, 590), 'pole3 top': (1278, 428), 'ridge a': (500, 460), 'ridge b': (770, 508), 'ridge c': (900, 526), 'ridge d': (1080, 552)}.items(): print(k, 'mid', at(px, 'z', -d['W'] / 2)[:2], 'x0', at(px, 'x', 0)[1:])
    for k, px in {'bench1': (490, 890), 'bench1L': (446, 808), 'bench2': (880, 874), 'bench3': (1110, 860), 'bench4': (1262, 850), 'tents': (90, 775), 'tent top': (60, 703)}.items(): print(k, at(px, 'y', 0))

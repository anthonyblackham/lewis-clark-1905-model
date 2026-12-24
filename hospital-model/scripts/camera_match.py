"""One photo (Multnomah County Library JWpic-000164a), camera and heights solved together on the Sanborn plan. Writes data/cam.json, viewer/cams.json"""
import sys, json, math; from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R / 'scripts'), str(R.parent / 'building-kit')]
import numpy as np, plan as P, camfit as C
from scipy.optimize import least_squares
W, H = 1600, 1122; L, D = P.L, P.W; pz0, pz1 = P.PZ
dims0 = dict(CT=15., CB=14., RT=18., o=1.6, gs=0., gn=0., gw=0., PX=8.7, ri=.1, pf=.8, ab=12.); sig = dict(CT=3, CB=3, RT=3, o=.7, gs=.01, gn=1, gw=1.5, PX=.6, ri=.5, pf=.7, ab=3)
PTS = [('SE base', (363, 861), '0,gs,L', 1), ('NE base', (1323, 857), '0,gn,0', 1), ('SW base', (220, 853), '-D,gw,L', .6), ('SE cornice', (352, 614), 'o,CT,L+o', 1), ('SW cornice', (197, 579), '-D-o,CT,L+o', 1), ('NE cornice', (1358, 611), 'o,CT,-o', 1),
 ('SE soffit', (367, 630), '0,CB,L', 1), ('NE soffit', (1335, 623), '0,CB,0', 1), ('SW soffit', (224, 600), '-D,CB,L', .7), ('SE rail', (373, 565), '-ri,RT,L-ri', 1), ('SW rail', (227, 541), '-D+ri,RT,L-ri', 1), ('NE rail', (1334, 569), '-ri,RT,ri', 1), ('NW rail', (1075, 549), '-D+ri,RT,ri', .5),
 ('portico slab N', (1071, 843), 'PX,pf,pz0', .7), ('portico beam S', (825, 667), 'PX-.4,ab,pz1-.4', .5), ('portico beam N', (1069, 663), 'PX-.4,ab,pz0+.4', .7), ('portico rail S', (836, 575), 'PX-.4,RT,pz1-.4', .7), ('portico rail N', (1065, 574), 'PX-.4,RT,pz0+.4', .7)]
K = list(dims0)
def pts(d): return np.array([eval(e, {}, dict(L=L, D=D, pz0=pz0, pz1=pz1, **d)) for _, _, e, _ in PTS], float)
U = np.array([p[1] for p in PTS], float); w = np.array([p[3] for p in PTS])
def res(x):
    d = dict(zip(K, x[9:])); r = (C.project(x[:9], pts(d), W, H) - U) * w[:, None] / 2.5
    return np.r_[r.ravel(), x[7] / .06, x[8] / .06, [(d[k] - dims0[k]) / sig[k] for k in K]]
c = C.solve(pts(dims0), U, W, H); best = least_squares(res, np.r_[c.x, 0, 0, list(dims0.values())], loss='soft_l1', f_scale=2, x_scale='jac', max_nfev=600)
x = best.x; d = {k: round(float(v), 2) for k, v in zip(K, x[9:])}; e = np.linalg.norm(C.project(x[:9], pts(dict(zip(K, x[9:]))), W, H) - U, axis=1)
if __name__ == '__main__':
    import cv2
    for p, v in zip(PTS, e): print(f'{p[0]:16s} {v:5.1f}')
    Rm, _ = cv2.Rodrigues(x[:3]); cc = -Rm.T @ x[3:6]; print('cost', round(best.cost, 1), d, 'cam', cc.round(1), 'world', [round(v, 1) for v in P.to_world(cc[0], cc[2])], 'elev', round(cc[1] + P.GRADE, 1), 'f', x[6].round(0), 'shift', x[7:9].round(3))
    json.dump(dict(cam=x[:9].tolist(), dims=d, W=W, H=H), open(R / 'data/cam.json', 'w'), indent=1); json.dump(dict(hospital=C.viewer_cam(x[:9], W, H, L / 2)), open(R / 'viewer/cams.json', 'w'), indent=1)

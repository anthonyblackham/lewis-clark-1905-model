"""Station (JWpic-000135, UO PH037 00826) and restaurant (UO PH037 00484): cameras + heights in the plan frames. -> data/cams.json, data/dims.json"""
import json, sys  # noqa: E401
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / 'scripts')); import plan as P  # noqa: E402,E702


def rot(yaw, pit, rol):
    cy, sy, cp, sp, cr, sr = [f(v) for v in (yaw, pit, rol) for f in (np.cos, np.sin)]
    F = np.array([sy * cp, sp, cy * cp]); r = np.array([cy, 0, -sy]); d = np.cross(F, r) if False else np.array([sy * sp, -cp, cy * sp])
    return np.array([cr * r + sr * d, cr * d - sr * r, F])


def proj(c, X):          # c: x y z yaw pitch roll f ; image centre given; X (u, y, v), v away from the viewer
    d = (np.asarray(X, float) - c[:3]) @ rot(*c[3:6]).T; return d[:, :2] / d[:, 2:3] * c[6] + c[7:9]


def fit(sets, dims, pri):
    names = list(dims); nd = len(names)
    def unpack(x): D = dict(zip(names, x[:nd])); return D, [x[nd + 9 * i:nd + 9 * i + 9] for i in range(len(sets))]      # noqa: E306
    def res(x):      # noqa: E306
        D, C = unpack(x); o = [(D[k] - v) / s for k, (v, s) in pri.items()]
        for (pid, pts, c0, wh), c in zip(sets, C):
            X = [[eval(str(q), {}, D) for q in p[1]] for p in pts]; o += list(((proj(c, X) - np.array([p[0] for p in pts])) / 3).ravel()); o += [(c[7] - wh[0]) / 60, (c[8] - wh[1]) / 60, c[5] / .03]
        return np.array(o)
    x0 = [dims[k] for k in names] + [v for s in sets for v in s[2]]
    q = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .1), loss='soft_l1', max_nfev=3000); D, C = unpack(q.x)
    print({k: round(v, 2) for k, v in D.items()})
    for (pid, pts, _, _), c in zip(sets, C):
        e = proj(c, [[eval(str(z), {}, D) for z in p[1]] for p in pts]) - np.array([p[0] for p in pts]); print(pid, np.round(c, 2).tolist()); print('   ', [(p[2], *np.round(v).astype(int).tolist()) for p, v in zip(pts, e)])
    return D, {s[0]: list(map(float, c)) for s, c in zip(sets, C)}


# seen from the land the front runs right (N corner) to left: x = -u keeps left/right as in the photo
J = [((80, 913), ('-L', 0, 0), 'E gr'), ((1390, 897), (0, 0, 0), 'N gr'), ((962, 535), ('-(W2+O)', 'E2', '-O'), 'E2 l'), ((1455, 562), ('O', 'E2', '-O'), 'E2 r'), ((1100, 466), ('-W2/2', 'R2', 'W2/2'), 'apex'),
     ((15, 668), ('-(L+O)', 'E1', '-O'), 'E1 l'), ((1040, 692), ('-(W2-1.5)', 'E1', '-O'), 'E1 r'), ((520, 586), ('-RU', 'R1', 'DP/2'), 'ridge1'),
     ((686, 345), ('-(TU+TW)', 'TS', 'DP-TW'), 'tw l'), ((857, 338), ('-TU', 'TS', 'DP-TW'), 'tw r'), ((657, 393), ('-(TU+TW)', 'TS-3', 'DP'), 'tw back'), ((754, 157), ('-(TU+TW/2)', 'TT', 'DP-TW/2'), 'tw top'), ((670, 243), ('-(TU+TW/2+TE)', 'TV', 'DP-TW/2+TE'), 'tv l'), ((845, 203), ('-(TU+TW/2-TE)', 'TV', 'DP-TW/2-TE'), 'tv r'), ((712, 193), ('-(TU+TW/2+TE)', 'TV', 'DP-TW/2-TE'), 'tv m')]
U = [((1250, 1035), (0, 0, 0), 'N gr'), ((1470, 962), (0, 0, 'DP'), 'W gr'), ((665, 592), ('-(W2+O)', 'E2', '-O'), 'E2 l'), ((1290, 525), ('O', 'E2', '-O'), 'E2 c'), ((1528, 667), ('O', 'E2', 'DP+O'), 'E2 far'), ((1090, 462), ('-W2/2', 'R2', 'W2/2'), 'apex'),
     ((65, 790), ('-(L+O)', 'E1', '-O'), 'E1 l'), ((780, 755), ('-(W2-1.5)', 'E1', '-O'), 'E1 r'), ((840, 372), ('-(TU+TW)', 'TS+3', 'DP-TW'), 'tw l'), ((978, 170), ('-(TU+TW/2)', 'TT', 'DP-TW/2'), 'tw top'), ((743, 700), ('-W2', 13.5, 0), 'corner'), ((125, 880), ('-L', 4, 0), 'E wall')]
ST = dict(L=P.ST_L, DP=P.ST_D, W2=22.5, O=3., E2=19., R2=25., E1=12., R1=18., RU=50., TU=32., TW=12., TS=38., TT=50., TE=8., TV=46.)
SP = dict(L=(P.ST_L, .4), DP=(P.ST_D, .6), W2=(23, 2), O=(3, 1), E2=(19, 4), E1=(12, 3), RU=(50, 6), TU=(33, 3), TW=(12, 1.5))
# restaurant: u along the north front runs right in the photo, seen from the NE corner
Q = [((655, 703), (0, 0, 0), 'NE base'), ((655, 447), (0, 'H', 0), 'NE cap'), ((803, 690), ('B', 0, 0), 'c1'), ((803, 462), ('B', 'H', 0), 'c1t'), ((930, 684), ('2*B', 0, 0), 'c2'), ((1037, 676), ('3*B', 0, 0), 'c3'), ((1130, 673), ('4*B', 0, 0), 'c4'), ((1210, 667), ('5*B', 0, 0), 'c5'), ((1280, 663), ('6*B', 0, 0), 'c6'), ((1340, 660), ('7*B', 0, 0), 'c7'), ((1397, 657), ('8*B', 0, 0), 'c8'), ((1447, 654), ('9*B', 0, 0), 'c9'), ((1447, 520), ('9*B', 'H', 0), 'c9t'),
     ((500, 703), (0, 0, 'S'), 'd1'), ((373, 701), (0, 0, '2*S'), 'd2'), ((267, 700), (0, 0, '3*S'), 'd3'), ((177, 698), (0, 0, '4*S'), 'd4'), ((98, 697), (0, 0, '5*S'), 'd5'), ((98, 530), (0, 'H', '5*S'), 'd5t'), ((650, 415), ('-V', 'EV', '-V'), 'eave'), ((40, 515), ('-V', 'EV', '5*S+V'), 'eave l'), ((1487, 507), ('9*B+V', 'EV', '-V'), 'eave r'), ((650, 363), ('-SV', 'SG', '-SV'), 'sign top'), ((655, 782), (0, '-G', 0), 'ground')]
QD = dict(B=11., S=13., H=10., V=3., EV=10.8, SG=14.5, G=3., SV=1.5); QP = dict(B=(P.RS_L / 9 - .15, .25), S=(P.RS_D / 5 - .25, .4), V=(2.5, 1), SV=(2, .7))

if __name__ == '__main__':
    D, C = fit([('JW135', J, [-45, 5.5, -72, .06, .05, 0, 1300, 750, 603], (750, 603)), ('UO826', U, [-8, 5.5, -55, -.35, .08, 0, 1500, 800, 690], (800, 690))], ST, SP)
    D2, C2 = fit([('UO484', Q, [-35, 3, -50, .6, .03, 0, 1300, 760, 530], (760, 530))], QD, QP)
    json.dump(dict(station=D, restaurant=D2), open(R / 'data/dims.json', 'w'), indent=1); json.dump({**C, **C2}, open(R / 'data/cams.json', 'w'), indent=1)

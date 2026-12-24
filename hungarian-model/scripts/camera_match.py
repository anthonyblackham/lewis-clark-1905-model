"""Cameras for the two photos of the Csarda, solved together with its heights and tower sizes from picked points (full-scan
pixels), the plan held to the Sanborn (scripts/plan.py; the towers' centres may move a few ft).
  K  OHS bb000403, Kiser panorama: tried as a cylinder (swing lens) and as a flat plate.
  J  MCL JWpic-000103, from the hill: flat plate, cropped at the right.
    python hungarian-model/scripts/camera_match.py [--write]"""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import plan
L, HW, DL, DW = 110.0, 36.6, 119.8, 36.6
# free dimensions: (start, sigma)
D = {'EH': (10, 6), 'RH': (22, 6), 'OV': (3, 1.5), 'OE': (2, 1), 'GL': (-1, 2),
     'a': (5, 1), 'b': (5.6, 1), 'c': (7.2, 1.5), 's': (3.3, 1), 'h1': (12, 4), 'h2': (17, 4), 'h3': (20, 4), 'h4': (22, 4), 'h5': (36, 6),
     'u1': (10.3, 2.5), 'v1': (15.9, 2.5), 'u2': (26.5, 2.5), 'v2': (31.5, 2.5), 'u3': (109.2, 2.5), 'v3': (16.8, 2.5), 'u4': (92, 2.5), 'v4': (31.8, 2.5)}
K = [('gable foot R', (3451, 2416), '0', '0', '0'), ('gable top R', (3458, 2095), '0', 'EH', '0'), ('gable top L', (2518, 2072), '0', 'EH', '-HW'),
     ('ridge near', (2962, 1797), '-OE', 'RH', '-HW/2'), ('eave near R', (3522, 2132), '-OE', 'EH-OV*(RH-EH)/(HW/2)', 'OV'),
     ('eave near L', (2433, 2110), '-OE', 'EH-OV*(RH-EH)/(HW/2)', '-HW-OV'), ('eave far R', (3589, 1722), 'L+OE', 'EH-OV*(RH-EH)/(HW/2)', 'OV'),
     ('ridge far', (3274, 1546), 'L+OE', 'RH', '-HW/2'), ('deck corner', (4475, 2443), '0', '0', 'DW')]
def tower(n, pts):
    u, v = f'u{n}', f'v{n}'
    q = {'jl': (f'{u}-b', 'h1', f'{v}-b'), 'jr': (f'{u}-b', 'h1', f'{v}+b'), 'pl': (f'{u}-b', 'h2', f'{v}-b'), 'pr': (f'{u}-b', 'h2', f'{v}+b'),
         'el': (f'{u}-c', 'h3', f'{v}-c'), 'er': (f'{u}-c', 'h3', f'{v}+c'), 'sl': (f'{u}-s', 'h4', f'{v}-s'), 'sr': (f'{u}-s', 'h4', f'{v}+s'),
         'ap': (u, 'h5', v), 'ebl': (f'{u}+c', 'h3', f'{v}-c'), 'll': (f'{u}-a', 'h1-.1', f'{v}-a'), 'lr': (f'{u}-a', 'h1-.1', f'{v}+a')}
    return [(f'T{n} {k}', px, *q[k]) for k, px in pts.items()]
K += tower(1, dict(pl=(3770, 1960), pr=(4026, 1965), jl=(3770, 2073), jr=(4026, 2080), el=(3741, 1892), er=(4055, 1888), sl=(3825, 1829), sr=(3960, 1830), ap=(3888, 1508), ll=(3790, 2076), lr=(4015, 2081)))
K += tower(2, dict(pl=(4142, 1891), pr=(4377, 1893), jl=(4142, 1997), jr=(4377, 2001), el=(4126, 1830), er=(4402, 1826), sl=(4177, 1770), sr=(4306, 1771), ap=(4238, 1475)))
K += tower(3, dict(jl=(3733, 1730), el=(3719, 1610), sl=(3772, 1572), sr=(3853, 1573)))
K += tower(4, dict(jl=(4003, 1772), el=(4003, 1643), er=(4198, 1638), sl=(4045, 1603), sr=(4138, 1603)))
jp = lambda x, y: (2440 + x / 5, 870 + y / 5)
J = [('J ridge', jp(970, 617), 'L+OE', 'RH', '-HW/2'), ('J gable top L', jp(682, 785), 'L', 'EH', '0'), ('J gable top R', jp(1343, 925), 'L', 'EH', '-HW'),
     ('J T3 ap', jp(409, 330), 'u3', 'h5', 'v3'), ('J T4 ap', jp(343, 270), 'u4', 'h5', 'v4'), ('J T2 ap', jp(1097, 208), 'u2', 'h5', 'v2'), ('J T1 ap', jp(1530, 222), 'u1', 'h5', 'v1'),
     ('J T2 el', jp(945, 437), 'u2+c', 'h3', 'v2+c'), ('J T2 er', jp(1236, 450), 'u2-c', 'h3', 'v2-c'), ('J T3 er', jp(560, 607), 'u3-c', 'h3', 'v3-c'), ('J T3 el', jp(262, 607), 'u3+c', 'h3', 'v3+c'),
     ('J T3 foot b', jp(400, 768), 'u3+b', 'h1', 'v3-b')]


def cam(p, X, cyl, cx, cy):
    """p: u, v, h, yaw, pitch, roll, f. Yaw in plan (u,v); returns pixels."""
    u, v, h, yaw, pit, rol, f = p
    d = X - np.array([u, h, v])
    if cyl:
        az = np.arctan2(d[:, 2], d[:, 0]); da = (az - yaw + np.pi) % (2 * np.pi) - np.pi
        x = f * da; y = -f * (d[:, 1] / np.hypot(d[:, 0], d[:, 2]) - pit)
    else:
        f3 = np.array([math.cos(yaw) * math.cos(pit), math.sin(pit), math.sin(yaw) * math.cos(pit)])
        r3 = np.array([-math.sin(yaw), 0, math.cos(yaw)]); u3 = np.cross(r3, f3)
        z = d @ f3; x = f * (d @ r3) / z; y = -f * (d @ u3) / z
    c, s = math.cos(rol), math.sin(rol)
    return np.c_[cx + c * x - s * y, cy + s * x + c * y]


def ns(d): return {**dict(L=L, HW=HW, DL=DL, DW=DW), **d}


def run(cyl, joint=True, starts=((4000, 45),)):
    ks = list(D); C0 = np.array([D[k][0] for k in ks], float); SG = np.array([D[k][1] for k in ks])
    P = K + (J if joint else [])
    def unpack(x): return dict(zip(ks, x[:len(ks)])), x[len(ks):len(ks) + 7], x[len(ks) + 7:]
    def pr(x):
        d, k, j = unpack(x); n = ns(d)
        X = np.array([[eval(e, {}, n) for e in p[2:]] for p in P], float)
        a = cam(k, X[:len(K)], cyl, 3143.5, 1252)
        return np.vstack([a, cam(j, X[len(K):], False, 1393, 1018.5)]) if joint else a
    U = np.array([p[1] for p in P])
    S = np.r_[np.full(len(K), 4.0), np.full(len(P) - len(K), 1.5)][:, None]
    def res(x):
        d, k, j = unpack(x)
        r = [((pr(x) - U) / S).ravel(), (x[:len(ks)] - C0) / SG, [k[5] / .02], [(d['b'] - d['a']) / 1.5 - .3]]
        if joint: r.append([j[5] / .02])
        return np.concatenate(r)
    best = None
    kt = plan.to_plan(7636776, 690859); jt = plan.to_plan(7636235, 690032)
    for f, h in starts:
        if True:
            to = np.array([20, 0.]) - kt; tj = np.array([110, 0.]) - jt
            x0 = np.r_[C0, kt[0], kt[1], h, math.atan2(to[1], to[0]), -.15, 0, f]
            if joint: x0 = np.r_[x0, jt[0], jt[1], 90, math.atan2(tj[1], tj[0]) , -.1, 0, 3600]
            try: s = least_squares(res, x0, loss='soft_l1', x_scale=np.r_[SG, [10, 10, 10, .1, .05, .01, 300] * (2 if joint else 1)], max_nfev=400)
            except Exception as e: continue
            if best is None or s.cost < best.cost: best = s
    d, k, j = unpack(best.x); e = np.hypot(*(pr(best.x) - U).T)
    return best.cost, d, k, j, e, P


def ray(k, px, cx=3143.5, cy=1252):
    u, v, h, yaw, pit, rol, f = k
    x, y = px[0] - cx, px[1] - cy; c, s_ = math.cos(rol), math.sin(rol); x, y = c * x + s_ * y, -s_ * x + c * y
    f3 = np.array([math.cos(yaw) * math.cos(pit), math.sin(pit), math.sin(yaw) * math.cos(pit)]); r3 = np.array([-math.sin(yaw), 0, math.cos(yaw)])
    return np.array([u, h, v]), f3 + x / f * r3 - y / f * np.cross(r3, f3)


def hit(k, px, axis, val, **c):
    o, d = ray(k, px, **c); i = 'uyv'.index(axis)
    return o + d * (val - o[i]) / d[i]


if __name__ == '__main__':
    c, d, k, j, e, P = run('--cylinder' in sys.argv)
    print('cost', round(c, 1), 'rms K', round(math.sqrt((e[:len(K)] ** 2).mean()), 1), 'J', round(math.sqrt((e[len(K):] ** 2).mean()), 1))
    print({a: round(float(b), 2) for a, b in d.items()})
    print(' '.join(f'{p[0]}:{x:.0f}' for p, x in zip(P, e) if x > 6))
    if '--write' in sys.argv:
        json.dump({'dims': {a: round(float(b), 3) for a, b in d.items()}, 'K': list(map(float, k)), 'J': list(map(float, j))}, open(ROOT / 'data' / 'fit.json', 'w'), indent=1)

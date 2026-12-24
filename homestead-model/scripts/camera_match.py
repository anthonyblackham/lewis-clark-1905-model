"""Solve five photos together: their cameras, the heights of the Lincoln Homestead and the Maine State Building, and where Maine stood.

    python scripts/camera_match.py [--write]
Points: [name, frame H|M, u, y, v, px, py]; expressions over the dims below. data/photo_points.py holds them.
"""
import json, math, sys
from pathlib import Path
import cv2, numpy as np
from scipy.optimize import least_squares
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT / 'data')]
import camfit, plan  # noqa: E402
from photo_points import POINTS, PRIORS, FIXED, START  # noqa: E402
NAMES = list(PRIORS)


def world(pts, ns):
    out = []
    for n, fr, u, y, v, *_ in pts:
        p = tuple(eval(str(e), {}, ns) for e in (u, y, v)); out.append(plan.maine(p, ns) if fr == 'M' else p)
    return np.array(out, float)


def start_cam(st, w, h):
    pos, look, f = np.array(st[0], float), np.array(st[1], float), st[2] * w
    z = look - pos; z /= np.linalg.norm(z); x = np.cross([0, 1., 0], z); x = -x / np.linalg.norm(x); y = np.cross(z, x)
    R = np.array([x, y, z]); return np.r_[cv2.Rodrigues(R)[0].ravel(), -R @ pos, f, 0, 0]


def run(ids, iters=1):
    sizes = {i: cv2.imread(str(ROOT / 'viewer/photos' / f'{i}.jpg')).shape[:2][::-1] for i in ids}
    used = [k for k in NAMES if any(k in str(e).replace('+', ' ').replace('-', ' ').replace('*', ' ').replace('/', ' ').replace('(', ' ').replace(')', ' ').split()
                                   for i in ids for p in POINTS[i] for e in p[2:5]) or k in ('MX', 'MY', 'MZ', 'MA')]
    x0 = np.r_[np.concatenate([start_cam(START[i], *sizes[i]) for i in ids]), [PRIORS[k][0] for k in used]]
    n = len(ids)

    def ns_of(x): return {**FIXED, **{k: PRIORS[k][0] for k in NAMES}, **dict(zip(used, x[9 * n:]))}

    def resid(x):
        ns = ns_of(x); o = []
        for j, i in enumerate(ids):
            c = x[9 * j:9 * j + 9]; P = POINTS[i]; w, h = sizes[i]
            uv = camfit.project(c, world(P, ns), w, h); U = np.array([p[5:7] for p in P], float)
            r = np.nan_to_num((uv - U) * (1600 / w) / 4., nan=1e3); m = np.array([[p[5] is not None, p[6] is not None] for p in P]); o.append(r[m]); o.append(c[7:9] / .12)
        o.append([(ns[k] - PRIORS[k][0]) / PRIORS[k][1] for k in used]); return np.concatenate(o)
    sc = np.r_[np.tile([.05, .05, .05, 5, 5, 5, 200, .05, .05], n), [max(PRIORS[k][1], .1) for k in used]]
    r = least_squares(resid, x0, loss='soft_l1', f_scale=3, x_scale=sc, max_nfev=1500)
    ns = ns_of(r.x); J = np.linalg.pinv(r.jac.T @ r.jac)
    sig = dict(zip(used, np.sqrt(np.diag(J))[9 * n:]))
    return ns, {i: r.x[9 * j:9 * j + 9] for j, i in enumerate(ids)}, sig, sizes, r.cost


def lines(d):
    W, V1, V2, UE, e = d['W'], d['V1'], d['V2'], d['UE'], d['OE']; m = lambda *q: [plan.maine(p, d) for p in q]
    L = [[(-e, d['ET'], -e), (W + e, d['ET'], -e), (W + e, d['RT'], V1 / 2), (W + e, d['ET'], V1 + e), (-e, d['ET'], V1 + e), (-e, d['RT'], V1 / 2), (-e, d['ET'], -e)],
         [(W + e, d['RT'], V1 / 2), (-e, d['RT'], V1 / 2)], [(W, 0, 0), (0, 0, 0), (0, 0, V1), (W, 0, V1), (W, 0, 0)], [(UE, 0, V1), (UE, 0, V2), (UE, d['E2'], V2)]]
    for x in (0, W):
        L += [[(x, 0, z), (x, d['ET'] - 1.5, z)] for z in (0, V1)]
    w, D, o = d['MW'], d['MD'], d['MO']
    L += [m((-o, d['ME'], -o), (w + o, d['ME'], -o), (w + o, d['ME'], D + o), (-o, d['ME'], D + o), (-o, d['ME'], -o)), m((0, 0, 0), (w, 0, 0), (w, 0, D), (0, 0, D), (0, 0, 0)),
          m((w + o, d['ME'], -o), (d['MRN'], d['MR'], D / 2), (d['MRS'], d['MR'], D / 2), (-o, d['ME'], -o))] + [m((x, 0, z), (x, d['ME'] - 1, z)) for x in (0, w) for z in (0, D)]
    return L


if __name__ == '__main__':
    ids = [a for a in sys.argv[1:] if not a.startswith('-')] or list(POINTS)
    ns, cams, sig, sizes, cost = run(ids); print('cost', round(cost, 1))
    print({k: (round(ns[k], 2), round(sig[k], 2)) for k in sig})
    vc = {}
    for i in ids:
        w, h = sizes[i]; P = POINTS[i]; uv = camfit.project(cams[i], world(P, ns), w, h)
        er = [((0 if p[5] is None else a - p[5]), (0 if p[6] is None else b - p[6])) for p, (a, b) in zip(P, uv)]; k = 1600 / w
        c = camfit.viewer_cam(cams[i], w, h, 0); vc[i] = c
        print(f"== {i} rms {math.sqrt(np.mean([a * a + b * b for a, b in er])) * k:.1f}px@1600 fov {c['fov']} cam {[round(q / .3048, 1) for q in c['pos']]} shift {c['shift']}")
        print('   ' + '; '.join(f"{p[0]} {a:.0f},{b:.0f}" for p, (a, b) in zip(P, er) if math.hypot(a, b) * k > 5))
        q = [{'name': p[0], 'px': [p[5] if p[5] is not None else t[0], p[6] if p[6] is not None else t[1]], 'ft': [0, 0, 0]} for p, t in zip(P, uv)]
        camfit.overlay(ROOT / 'viewer/photos' / f'{i}.jpg', ROOT / 'review' / f'match_{i}.jpg', cams[i], lines(ns), [], w, False, ns) if False else None
        img = cv2.imread(str(ROOT / 'viewer/photos' / f'{i}.jpg'))
        for pl in lines(ns):
            z = camfit.project(cams[i], pl, w, h)
            for a, b in zip(z[:-1], z[1:]):
                if np.abs(np.r_[a, b]).max() < 1e5: cv2.line(img, tuple(map(int, a)), tuple(map(int, b)), (40, 60, 255), 1, cv2.LINE_AA)
        for e, t in zip(q, uv):
            cv2.circle(img, tuple(int(v) for v in e['px']), 4, (0, 200, 0), 1); cv2.line(img, tuple(int(v) for v in e['px']), tuple(map(int, t)), (0, 200, 255), 2)
        cv2.imwrite(str(ROOT / 'review' / f'match_{i}.jpg'), img)
    if '--write' in sys.argv:
        json.dump({k: round(float(v), 3) for k, v in ns.items()}, open(ROOT / 'data/fitted_dims.json', 'w'), indent=1); json.dump(vc, open(ROOT / 'viewer/cams.json', 'w'), indent=1)
        json.dump({i: list(map(float, c)) for i, c in cams.items()}, open(ROOT / 'data/cams_raw.json', 'w'))

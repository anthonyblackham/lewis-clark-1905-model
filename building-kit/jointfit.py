"""Solve several photos of one building together: cameras and dims. A model's data/photo_points.py gives POINTS {photo: [(name, u, y, v, px, py)]}
(expressions over the dims; None = not used), PRIORS {dim: (value, sigma)}, FIXED, START {photo: (pos, look, focal / width)} and optionally CENTRE
{photo: (dx, dy)} = the lens axis off the picture's middle (a crop), CAMS {photo: fixed raw camera}, LINES(d) = polylines for the overlay."""
import json, math
import cv2, numpy as np
from scipy.optimize import least_squares
import camfit


def world(pts, ns): return np.array([[eval(str(e), {'math': math}, ns) for e in p[1:4]] for p in pts], float)


def start_cam(st, w, h, ctr):
    if len(st) == 9:                                                     # a raw camera from an earlier solve
        return np.array(st, float)
    pos, look, f = np.array(st[0], float), np.array(st[1], float), st[2] * w
    z = look - pos; z /= np.linalg.norm(z); x = -np.cross([0, 1., 0], z); x /= np.linalg.norm(x); R = np.array([x, np.cross(z, x), z])
    return np.r_[cv2.Rodrigues(R)[0].ravel(), -R @ pos, f, ctr]


def solve(root, M, write=False, sig_c=.12):
    ids = list(M.POINTS); fx = getattr(M, 'CAMS', {}); free = [i for i in ids if i not in fx]; ct = getattr(M, 'CENTRE', {}); K = list(M.PRIORS)
    img = {i: cv2.imread(str(root / 'viewer/photos' / f'{i}.jpg')) for i in ids}; sz = {i: img[i].shape[1::-1] for i in ids}; n = len(free)
    x0 = np.r_[np.concatenate([start_cam(M.START[i], *sz[i], ct.get(i, (0, 0))) for i in free]) if n else [], [M.PRIORS[k][0] for k in K]]
    ns_of = lambda x: {**M.FIXED, **dict(zip(K, x[9 * n:]))}                                                                      # noqa: E731
    cam = lambda x, i: np.array(fx[i]) if i in fx else x[9 * free.index(i):9 * free.index(i) + 9]                                  # noqa: E731
    U = {i: np.array([[np.nan if q is None else q for q in p[4:6]] for p in M.POINTS[i]], float) for i in ids}

    def resid(x):
        ns = ns_of(x); o = []
        for i in ids:
            c = cam(x, i); w, h = sz[i]; r = (camfit.project(c, world(M.POINTS[i], ns), w, h) - U[i]) * (1600 / w) / 4.; o.append(r[~np.isnan(U[i])])
            if i in free: o.append((c[7:9] - ct.get(i, (0, 0))) / sig_c)
        o.append([(ns[k] - M.PRIORS[k][0]) / M.PRIORS[k][1] for k in K]); return np.concatenate(o)
    sc = np.r_[np.tile([.05, .05, .05, 5, 5, 5, 200, .05, .05], n), [max(M.PRIORS[k][1], .1) for k in K]]
    r = least_squares(resid, x0, loss='soft_l1', f_scale=3, x_scale=sc, max_nfev=1500); ns = ns_of(r.x); sg = np.sqrt(np.diag(np.linalg.pinv(r.jac.T @ r.jac)))[9 * n:]
    print('cost', round(r.cost, 1), {k: (round(float(ns[k]), 2), round(float(s), 2)) for k, s in zip(K, sg)}); vc = {}
    for i in ids:
        c = cam(r.x, i); w, h = sz[i]; uv = camfit.project(c, world(M.POINTS[i], ns), w, h); e = np.nan_to_num(uv - U[i]) * 1600 / w; vc[i] = camfit.viewer_cam(c, w, h, 0)
        print(f"== {i} rms {math.sqrt((e ** 2).sum(1).mean()):.1f}px@1600 fov {vc[i]['fov']} cam {[round(q / .3048, 1) for q in vc[i]['pos']]} shift {vc[i]['shift']}")
        print('   ' + '; '.join(f'{p[0]} {a:.0f},{b:.0f}' for p, (a, b) in zip(M.POINTS[i], e) if math.hypot(a, b) > 5)); A = img[i].copy()
        for pl in M.LINES(ns):
            z = camfit.project(c, pl, w, h)
            for a, b in zip(z[:-1], z[1:]):
                if np.abs(np.r_[a, b]).max() < 1e5: cv2.line(A, tuple(map(int, a)), tuple(map(int, b)), (40, 60, 255), 1, cv2.LINE_AA)
        for q in U[i]:
            if not np.isnan(q).any(): cv2.circle(A, tuple(map(int, q)), 4, (0, 200, 0), 1)
        cv2.imwrite(str(root / 'review' / f'match_{i}.jpg'), A)
    if write:
        json.dump({k: round(float(v), 3) for k, v in ns.items()}, open(root / 'data/fitted_dims.json', 'w'), indent=1); json.dump(vc, open(root / 'viewer/cams.json', 'w'), indent=1)
        json.dump({i: list(map(float, cam(r.x, i))) for i in ids}, open(root / 'data/cams_raw.json', 'w'))
    return ns, vc

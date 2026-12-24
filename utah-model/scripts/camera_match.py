"""Camera-match the Utah Building photos (MCL JWpic-000117, Official Photographic Co. album 0022) (building-kit/camfit.py) and solve the heights with the cameras.

    python scripts/camera_match.py [--write]      (--write saves data/fitted_dims.json)
Frame: x = plan u, y up from the ground, z = plan v. See scripts/plan.py.
"""
import json
import math
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
import camfit  # noqa: E402
import plan  # noqa: E402

FIXED = {'W': plan.W, 'PB': 0.6}
LATE = []
# CE the end columns' centres in from the side walls' lines, PD the porch depth to the wall, CT the capitals' tops,
# CN the cornice's top edge, CO its overhang, RT the roof posts' tops, all from the porch floor
PRIORS = {'CE': (1.0, 1.5), 'PD': (13.4, 3.0), 'DEP': (53.6, 2.0),
          # window centres in from each side wall (the front is symmetrical), casing half-width, casing foot
          'C1': (6.9, 3.0), 'C2': (20.0, 3.0), 'C3': (32.5, 3.0), 'HW': (3.2, 0.5), 'YS': (2.2, 1.0), 'UH': (21.3, 1.5), 'US': (15.2, 1.0), 'HC': (0.95, 0.15),
          # the side: roof posts S2..S5, and its first three windows' near edges, from the front line
          'S2': (16.5, 4.0), 'S3': (30.0, 4.0), 'S4': (43.0, 4.0), 'S5': (55.0, 4.0), 'V1': (22.5, 4.0), 'V2': (35.5, 4.0), 'CT': (20.0, 5.0), 'CN': (24.0, 5.0), 'CO': (2.0, 1.0), 'RT': (28.0, 5.0)}


def fit_spot(ph, fixed, free, sigma=20.0):
    """One camera whose ground position is known (cam_uv, plan ft): rotation, height, focal, lens shift and the
    free dims, with the position held to within sigma ft. For photos with too few points to place themselves."""
    import numpy as np
    import cv2 as _cv
    from scipy.optimize import least_squares
    cu, cv_ = ph['cam_uv']; w, h = ph['w'], ph['h']
    U = np.array([camfit.pixels(p, w, ph['mirrored']) for p in ph['pts']], float)
    ns0 = dict(fixed); ns0.update({k: PRIORS[k][0] for k in free})
    X0 = camfit.evaluate([p['ft'] for p in ph['pts']], ns0)
    best = None
    for f0 in (0.8 * w, 1.2 * w, 1.8 * w):
        for yc in (-8.0, 5.0, 25.0):
            C = np.array([cu, yc, cv_]); tgt = X0.mean(0); z = tgt - C; z /= np.linalg.norm(z)
            x = np.cross([0, 1.0, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x)
            R = np.array([x, -y, z]); rv = _cv.Rodrigues(R)[0].ravel()
            p0 = np.r_[rv, -R @ C, f0, 0, 0, [PRIORS[k][0] for k in free]]
            def resid(p):
                ns = dict(fixed); ns.update(zip(free, p[9:]))
                X = camfit.evaluate([q['ft'] for q in ph['pts']], ns)
                Rm = _cv.Rodrigues(p[:3])[0]; Cc = -Rm.T @ p[3:6]
                return np.r_[((camfit.project(p[:9], X, w, h) - U) / camfit.PICK_SIGMA).ravel(),
                             p[7] / camfit.SHIFT_SIGMA, p[8] / camfit.SHIFT_SIGMA,
                             (Cc[0] - cu) / sigma, (Cc[2] - cv_) / sigma,
                             [(v - PRIORS[k][0]) / PRIORS[k][1] for k, v in zip(free, p[9:])]]
            r = least_squares(resid, p0, loss='soft_l1', f_scale=3)
            if best is None or r.cost < best.cost:
                best = r
    return dict(zip(free, best.x[9:])), best.x[:9]


def keylines(d):
    W, P, E = d['W'], d['PD'], d['PD'] + d['DEP']
    box = lambda y, o: [(-o, y, -o), (W + o, y, -o), (W + o, y, E + o), (-o, y, E + o), (-o, y, -o)]
    L = [box(d['CN'], d['CO']), box(d['RT'], -0.6), [(0, 0, P), (W, 0, P), (W, d['CT'], P), (0, d['CT'], P), (0, 0, P)],
         [(0, 0, P), (0, 0, E), (0, d['CT'], E), (0, d['CT'], P)]]
    for i in range(8):
        u = d['CE'] + i * (W - 2 * d['CE']) / 7
        L.append([(u, 0, 0), (u, d['CT'], 0)])
    return L


def main():
    pts_all = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))
    photos = []
    for pid, v in pts_all.items():
        if pid.startswith('_'):
            continue
        h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg')).shape[:2]
        photos.append({'id': pid, 'pts': [p for p in v['points'] if not p.get('off')], 'w': w, 'h': h,
                       'mirrored': v.get('mirrored', False), 'probe': v.get('probe', []), 'cam_uv': v.get('cam_uv')})
    # stage 1: the two lake-front photos fix the heights; stage 2: the hillside aerial (few points) is solved
    # with those held, so its weak geometry cannot pull them, and reads the centre roof's apex (CA)
    def used(phs):
        u = {k for ph in phs for p in ph['pts'] for c in p['ft'] for k in PRIORS if k in str(c)}
        return [k for k in PRIORS if k in u]
    main = [ph for ph in photos if ph['id'] not in LATE]; late = sorted([ph for ph in photos if ph['id'] in LATE], key=lambda ph: LATE.index(ph['id']))
    free = used(main)
    if main:
        res, dims, cams = camfit.fit(main, PRIORS, FIXED, free)
    else:
        dims, cams = {}, []
    if late:
        fixed2 = dict(FIXED); fixed2.update({k: dims[k] for k in free})
        free2 = [k for k in used(late) if k not in free]
        for ph in late:
            f3 = [k for k in used([ph]) if k not in fixed2]
            d2, c2 = fit_spot(ph, fixed2, f3, sigma=30.0)
            dims.update(d2); cams.append(c2); fixed2.update(d2); free2 = list(dict.fromkeys(free2 + f3))
        photos = main + late; free += free2
    ns = dict(FIXED); ns.update(dims)
    print('dims', {k: round(v, 2) for k, v in dims.items() if k in free})
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    lines = keylines(ns)
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], 0.0, ph['mirrored'])
        print(f"== {ph['id']}: rms {rms:.1f} px, fov {vc['fov']}, camera {[round(v / camfit.FT) for v in vc['pos']]} ft")
        for p, e in zip(ph['pts'], err):
            print(f"   {p['name']:<40} {e:6.1f}")
        for p in ph['probe']:
            X = camfit.probe(cam, p['px'], ph['w'], ph['h'], p['plane'], ns)
            print(f"   probe {p['name']:<34} x {X[0]:7.1f}  y {X[1]:6.1f}  z {X[2]:7.1f}")
        camfit.overlay(ROOT / 'viewer' / 'photos' / f"{ph['id']}.jpg", ROOT / 'review' / f"match_{ph['id']}.jpg",
                       cam, lines, ph['pts'], ph['w'], ph['mirrored'], ns, ph['probe'])
        old[ph['id']] = vc
    json.dump(old, open(cpath, 'w'), indent=1)
    if '--write' in sys.argv:
        json.dump({k: round(v, 2) for k, v in dims.items()}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

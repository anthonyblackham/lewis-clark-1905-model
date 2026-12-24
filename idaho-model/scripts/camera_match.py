"""Camera-match the Idaho Building photos (MCL JWpic-000118, Official Photographic Co. 0022, LoC stereo 2022654038) (building-kit/camfit.py) and solve the heights with the cameras.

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

FIXED = {'W': plan.W, 'D': plan.D, 'CB0': plan.CB0, 'CB1': plan.CB1, 'CM': (plan.CB0 + plan.CB1) / 2, 'RD': plan.RD, 'PLAT': plan.PLAT}
LATE = []
# heights from the porch floor. VB the porch valance's foot, HB the hall's boards' foot, VE the side valance's end (v), GO the end
# overhang; RY/RV the main ridge, KY/KV the break where the porch roof meets it, PE/PO the porch eave, BE/BO the back eave;
# CE/CO the centre roof's eave, PH/PY/PV its two peaks; NA/NB the big windows' casing edges from the middle, WT/WB its top and foot
PRIORS = {'VB': (11, 3), 'HB': (11, 4), 'VE': (31.8, 5), 'GO': (4, 2), 'RY': (36, 6), 'RV': (62.65, 0.4), 'KY': (17, 4), 'KV': (22, 8), 'PE': (14, 3), 'PO': (4, 2),
          'BE': (13, 4), 'BO': (4, 2), 'CE': (19, 4), 'CO': (4, 2), 'PH': (13, 4), 'PY': (28, 5), 'PV': (12, 6), 'NA': (11, 3), 'NB': (20, 3), 'WT': (11, 3), 'WB': (2, 1.5)}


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
    g, w = -d['GO'], d['W'] + d['GO']
    end = lambda x: [(x, d['PE'], -d['PO']), (x, d['KY'], d['KV']), (x, d['RY'], d['RV']), (x, d['BE'], d['D'] + d['BO'])]
    c, a, b = d['CO'], d['CB0'] - d['CO'], d['CB1'] + d['CO']
    L = [end(g), end(w)] + [[p, q] for p, q in zip(end(g), end(w))]
    L += [[(a, d['CE'], d['KV']), (a, d['CE'], -c), (b, d['CE'], -c), (b, d['CE'], d['KV'])]]
    for s, e in ((-1, a), (1, b)):
        L.append([(e, d['CE'], -c), (d['CM'] + s * d['PH'], d['PY'], d['PV'])])
    L += [[(0, 0, 0), (0, d['VB'], 0), (d['W'], d['VB'], 0), (d['W'], 0, 0), (0, 0, 0)], [(0, 0, d['RD']), (0, d['VB'], d['RD'])], [(0, 0, d['D']), (0, d['HB'], d['D']), (0, d['HB'], d['VE'])]]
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

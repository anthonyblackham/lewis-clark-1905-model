"""Camera-match the New York Building photos (MCL JWpic-000112, OHS ba020846, Portland Archives A2004-002.789, LoC stereo 2022654010) and solve the heights with the cameras.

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

FIXED = {'W': plan.W, 'D': plan.D, 'CM': plan.W / 2, }
LATE = ['ST10']
# heights from the main floor. CT/CO cornice top and overhang, AB architrave foot, BL belt; UnA/UnB, GnA/GnB the upper and ground windows'
# edges from the middle, UT/UB, GT/GB their tops and feet; AH/AT/AF the attic panel's half length, top, front; RY/RH ridge; TC/TL the terrace
# wall's cap, high and at the landing, SU/SL the slope between them
PRIORS = {'CT': (26, 4), 'CO': (2.5, 1), 'AB': (22, 4), 'BL': (15, 4), 'U1A': (5.3, 1), 'U1B': (9.2, 1), 'U2A': (15.6, 1), 'U2B': (19.4, 1), 'U3A': (26, 1), 'U3B': (30, 1),
          'UT': (21, 4), 'UB': (16, 4), 'G1A': (15.2, 1), 'G1B': (19.8, 1), 'G2A': (25.7, 1), 'G2B': (30.4, 1), 'GT': (9, 3), 'GB': (0.4, 0.4),
          'AH': (15, 1.5), 'AT': (31, 4), 'AF': (0.5, 1.0), 'RY': (33, 4), 'RH': (17, 3), 'TC': (1, 1.5), 'TL': (-4, 2), 'SU': (93, 2), 'SL': (102.6, 2),
          # the porticos: NR/NV the north one's square part (outer u, west v), SJ where the south one's cornice springs; F the main floor, city datum
          'NR': (82.6, 1), 'NV': (3.8, .8), 'NE': (30.4, 1), 'SJ': (4.8, 1), 'F': (74.5, .1),
          # TV the terrace wall's face, TN its north end, LV where the north stair starts down, PX the front steps' outer wall end
          'TV': (-10.9, 1.5), 'TN': (110.8, 2), 'LV': (-3, 1.5), 'PX': (17.5, 1.5),
          # the flagstaffs' tips: QC/QV over the front, QN/QE over the porticos (the south one the north one's mirror)
          'QC': (49, 4), 'QV': (0.8, 2), 'QN': (82, 3), 'QE': (45, 3)}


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
        for yc in (-8.0, -5.0, 5.0):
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
    W, D, c = d['W'], d['D'], d['CO']
    ring = lambda y, o: [(-o, y, -o), (W + o, y, -o), (W + o, y, D + o), (-o, y, D + o), (-o, y, -o)]   # noqa: E731
    L = [ring(d['CT'], c), ring(d['AB'], 0), ring(d['BL'], 0), ring(0, 0)] + [[(x, 0, z), (x, d['AB'], z)] for x in (0, W) for z in (0, D)]
    for s in (-1, 1):
        for n, t, b in (('U1', 'UT', 'UB'), ('U2', 'UT', 'UB'), ('U3', 'UT', 'UB'), ('G1', 'GT', 'GB'), ('G2', 'GT', 'GB')):
            p, q = d['CM'] + s * d[n + 'A'], d['CM'] + s * d[n + 'B']; L.append([(p, d[t], 0), (q, d[t], 0), (q, d[b], 0), (p, d[b], 0), (p, d[t], 0)])
    a, r = d['AH'], d['RH']; m = d['CM']
    L.append([(m - a, d['AT'], d['AF']), (m + a, d['AT'], d['AF'])]); L.append([(-c, d['CT'], -c), (m - r, d['RY'], D / 2), (m + r, d['RY'], D / 2), (W + c, d['CT'], -c)])
    if 'TC' in d and 'SU' in d:
        L.append([(28.3, d['TC'], d['TV']), (d['SU'], d['TC'], d['TV']), (d['SL'], d['TL'], d['TV']), (d['TN'], d['TL'], d['TV']), (d['TN'], d['TL'], -3), (d['TN'], -14, -3)])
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
    q = json.load(open(ROOT.parent / 'corner-study' / 'ny_cam.json')); x0, y0, x1, y1 = q['crop']; w = x1 - x0      # UO H00524, solved in ../corner-study/ny_fit.py
    r3 = lambda v: [round(float(c) * .3048, 3) for c in v]      # noqa: E731
    old['P524'] = {'pos': r3(q['pos']), 'look': r3([a + 100 * b for a, b in zip(q['pos'], q['f'])]), 'up': [round(-c, 4) for c in q['d']], 'fov': round(math.degrees(2 * math.atan((y1 - y0) / 2 / q['F'])), 2),
                   'f_px': round(q['F'] * 1600 / w, 1), 'shift': [round((q['cx'] - (x0 + x1) / 2) / w, 4), round((q['cy'] - (y0 + y1) / 2) / w, 4)], 'mirrored': False}
    json.dump(old, open(cpath, 'w'), indent=1)
    if '--write' in sys.argv:
        json.dump({k: round(v, 2) for k, v in dims.items()}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

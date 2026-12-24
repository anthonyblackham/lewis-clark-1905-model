"""Camera-match 00922 (building-kit/camfit.py): solve the camera with the stairway's sizes, anchored on the
Agricultural dome and the Foreign Exhibits towers (fixed, from their models). Then 00870 (from Government Island),
which sees the stair head-on: its rows give the landings' levels (fit_870).

    python scripts/camera_match.py
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
import camfit  # noqa: E402

FIXED = {'TL': 1.0}   # 12 in treads: the tread trades one-for-one with the camera's distance; 1.0 puts it on the
                      # bandstand's roof (the photo's own title), 0.7 free would put it 30 ft up the forecourt
PRIORS = {'ZL0': (92.0, 30.0), 'YL0': (25.0, 4.0), 'WL': (30.0, 8.0), 'ZB': (195.0, 25.0),
          'YR': (49.0, 5.0), 'BLX': (37.0, 12.0), 'BLZ': (215.0, 25.0), 'RPX': (42.0, 12.0), 'ZPC': (172.0, 25.0),
          'ZT': (442.0, 4.0), 'WU': (32.0, 8.0), 'Z1L': (287.0, 40.0), 'Y1L': (60.5, 8.0), 'XU': (21.0, 6.0)}
FREE = list(PRIORS)


def keylines(d):
    G = 21.0
    d = dict(d, ZL1=d['ZL0'] + 26 * d['TL'])
    L = []
    for s in (1, -1):
        L.append([(s * d['WL'] / 2, d['YL0'] - G, d['ZL0']), (s * d['WL'] / 2, 40 - G, d['ZL1'])])
        L.append([(s * d['WU'] / 2, d['YR'] - G, 255.0), (s * d['WU'] / 2, 85.5 - G, d['ZT'])])
    L.append([(-d['WL'] / 2, 40 - G, d['ZL1']), (d['WL'] / 2, 40 - G, d['ZL1'])])
    L.append([(-d['WU'] / 2, 85.5 - G, d['ZT']), (d['WU'] / 2, 85.5 - G, d['ZT'])])
    L.append([(-300, 40 - G, d['ZB']), (300, 40 - G, d['ZB'])])
    return L


def fit_870(pts, w, h):
    """00870 with its camera held on the island: ~25 ft city datum (+-8), near the axis (+-300) and out in the lake
(z -1300 +-500; the two buildings frame the stair evenly). Free Y2, the round landing's level.
    Weakly held: the points bunch near the stair, so yaw trades with the lens shift (0.47) and the overlay drifts away
    from the stair (the Esplanade's shore leg). Holding it level, fixing the shift at 0, or adding the Agricultural
    Building's corners all fit worse; the stair's levels stay within ~2 ft through every variant."""
    from scipy.optimize import least_squares
    pts = dict(pts, points=[p for p in pts['points'] if not p.get('off')])
    U = np.array([p['px'] for p in pts['points']], float)
    X_of = lambda y2: camfit.evaluate([p['ft'] for p in pts['points']], {'Y2': y2})
    C_of = lambda c: -cv2.Rodrigues(np.asarray(c[:3]))[0].T @ c[3:6]
    best = None
    for D in (1500, 2500, 4000):
        for f0 in (3000, 6000, 10000):
            def res(x):
                c, y2 = x[:9], x[9]
                return np.r_[((camfit.project(c, X_of(y2), w, h) - U) / camfit.PICK_SIGMA).ravel(), (C_of(c)[1] - 4.0) / 8.0, C_of(c)[0] / 300.0, (C_of(c)[2] + 1300.0) / 500.0,
                             c[7] / camfit.SHIFT_SIGMA, c[8] / camfit.SHIFT_SIGMA, (y2 - 70.0) / 15.0]
            R0 = cv2.Rodrigues(np.array([0.0, 0.0, math.pi]))[0]          # looking +z (up the axis), image y down, +x left
            t0 = -R0 @ np.array([0.0, 4.0, -float(D)])
            r = least_squares(res, np.r_[0, 0, math.pi, t0, f0, 0, 0, 70.0], loss='soft_l1', f_scale=3)
            if best is None or r.cost < best.cost:
                best = r
    c, y2 = best.x[:9], best.x[9]
    err = np.linalg.norm(camfit.project(c, X_of(y2), w, h) - U, axis=1)
    print(f"== P870: rms {math.sqrt((err ** 2).mean()):.1f} px, camera {C_of(c).round()} ft, round landing {y2:.1f}")
    for p, e in zip(pts['points'], err):
        print(f"   {p['name']:<24} {e:6.1f}")
    for pr in pts['probe']:
        print(f"   probe {pr['name']:<30}", [(z, round(camfit.probe(c, pr['px'], w, h, ['z', str(z)], {})[1] + 21, 1)) for z in (200, 230, 275, 305, 345)])
    return c, y2


# the three views from the Utah Building's roof, solved together in ../corner-study: crop (x0, y0, x1, y1) of the frame the camera was solved in, and the photo's width here
CORNER = {'PSLIDE': ('S', (-517.6, -1934.2, 3019.5, 718.6), 1024), 'P403': ('K', (0, 700, 3300, 2504), 1600), 'P524': ('H', (52, 1500, 4754, 3535), 1600)}


def corner_cam(pid):
    """A corner photo's camera in the viewer's frame. Rows right, down, forward in (east, up, -north), EPSG:2913, city datum."""
    import frame as F
    k, (x0, y0, x1, y1), px = CORNER[pid]; q = json.load(open(ROOT.parent / 'corner-study' / 'cams_solved.json'))[k]; W, H = x1 - x0, y1 - y0
    P = lambda v: (lambda a: np.array([a[0], q['o'][1] + v[1] - 21.0, a[1]]))(F.to_local(q['o'][0] + v[0], q['o'][2] - v[2]))      # noqa: E731
    C = P((0, 0, 0)); fwd = P(np.array(q['f']) * 100); down = P(q['d']) - C; m = lambda p: [round(float(v) * 0.3048, 3) for v in p]      # noqa: E731
    return {'pos': m(C), 'look': m(fwd), 'up': [round(float(-u), 4) for u in down], 'fov': round(math.degrees(2 * math.atan(H / 2 / q['F'])), 2),
            'f_px': round(q['F'] * px / W, 1), 'shift': [round((q['cx'] - x0 - W / 2) / W, 4), round((q['cy'] - y0 - H / 2) / W, 4)], 'mirrored': False}


def main():
    pts_all = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))
    photos = []
    for pid, v in pts_all.items():
        if pid.startswith('_'):
            continue
        h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg')).shape[:2]
        photos.append({'id': pid, 'pts': [p for p in v['points'] if not p.get('off')], 'w': w, 'h': h,
                       'mirrored': v.get('mirrored', False), 'probe': v.get('probe', [])})
    res, dims, cams = camfit.fit(photos, PRIORS, FIXED, FREE)
    ns = dict(FIXED); ns.update(dims)
    print('dims', {k: round(v, 1) for k, v in dims.items()})
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], 0.0, ph['mirrored'])
        print(f"== {ph['id']}: rms {rms:.1f} px, fov {vc['fov']}, camera {[round(v / camfit.FT, 1) for v in vc['pos']]} ft")
        for p, e in zip(ph['pts'], err):
            print(f"   {p['name']:<24} {e:6.1f}")
        camfit.overlay(ROOT / 'viewer' / 'photos' / f"{ph['id']}.jpg", ROOT / 'review' / f"match_{ph['id']}.jpg",
                       cam, keylines(ns), ph['pts'], ph['w'], ph['mirrored'], ns, ph['probe'])
        old[ph['id']] = vc
    h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P870.jpg')).shape[:2]
    c, y2 = fit_870(pts_all['_P870'], w, h)
    dims['Y2_870'] = y2
    old['P870'] = camfit.viewer_cam(c, w, h, 0.0)
    old.update({k: corner_cam(k) for k in CORNER})
    json.dump(old, open(cpath, 'w'), indent=1)
    dims['ZL1'] = dims['ZL0'] + 26 * FIXED['TL']
    json.dump({k: round(v, 2) for k, v in dims.items()}, open(ROOT / 'data' / 'stair_fit.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

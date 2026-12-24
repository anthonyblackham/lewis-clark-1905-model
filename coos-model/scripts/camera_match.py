"""Camera-match the fair-time photos (building-kit/camfit.py), solving the heights (floor, wall top, columns) with the
cameras, to lay the photos over the model in the viewer and to read where the windows and pedestals stand.

    python scripts/camera_match.py [--write]      (--write saves data/fitted_dims.json for build_coos.py)
"""
import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
import camfit  # noqa: E402
import plan  # noqa: E402

FIXED = {'FL': 3.0}   # the floor above grade: the porch base and skirting, about 3 ft in both photos
PRIORS = {'PH': (1.3, 1.0), 'WC': (22.0, 4.0), 'CAP': (12.0, 3.0), 'CT': (25.0, 4.0)}
FREE = list(PRIORS)


def keylines(d):
    o = plan.outline(); o = o + o[:1]
    L = [[(x, d['FL'], z) for x, z in o], [(x, d['WC'] - 0.7, z) for x, z in o], [(x, d['CT'], z) for x, z in o]]
    for x, z in plan.outline():
        L.append([(x, d['FL'], z), (x, d['WC'], z)])
    for sx in (-1, 1):
        for xo in (0.75, 2.35):
            x = sx * (plan.BX - xo); z = plan.HZ + plan.BZ - 0.75
            L.append([(x, d['FL'], z), (x, d['FL'] + d['CAP'], z)])
    return L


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
    print('dims', {k: round(v, 2) for k, v in dims.items()})
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], 0.0, ph['mirrored'])
        print(f"== {ph['id']}: rms {rms:.1f} px, fov {vc['fov']}, camera {[round(v / camfit.FT) for v in vc['pos']]} ft")
        for p, e in zip(ph['pts'], err):
            print(f"   {p['name']:<34} {e:6.1f}")
        for p in ph['probe']:
            X = camfit.probe(cam, p['px'], ph['w'], ph['h'], p['plane'], ns)
            print(f"   probe {p['name']:<28} x {X[0]:7.2f}  y {X[1]:6.2f}  z {X[2]:7.2f}")
        camfit.overlay(ROOT / 'viewer' / 'photos' / f"{ph['id']}.jpg", ROOT / 'review' / f"match_{ph['id']}.jpg",
                       cam, keylines(ns), ph['pts'], ph['w'], ph['mirrored'], ns, ph['probe'])
        old[ph['id']] = vc
    json.dump(old, open(cpath, 'w'), indent=1)
    if '--write' in sys.argv:
        json.dump({k: round(v, 2) for k, v in dims.items()}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

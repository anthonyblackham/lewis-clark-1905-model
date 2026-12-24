"""Camera-match the fair-time photos (building-kit/camfit.py), solving the heights (cornice, floor, tower domes)
with the cameras, to lay the photos over the model in the viewer.

    python scripts/camera_match.py [--mirror PID,...]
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

FIXED = {}
PRIORS = {'E': (26.0, 5.0), 'RH': (38.0, 6.0), 'ZS': (142.0, 3.0), 'ZP': (60.0, 30.0), 'D': (40.5, 4.0), 'S0': (6.0, 4.0), 'SP': (11.0, 3.0), 'CH': (22.0, 5.0)}
FREE = list(PRIORS)
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    o = plan.outline(84); o = o + o[:1]
    L = [[(x, 0, z) for x, z in o], [(x, d['E'], z) for x, z in o]]
    L += [[(-149.7, d['RH'], 16.9), (-149.7, d['RH'], d['ZS'] - 20.2)]]
    return L


def main():
    pts_all = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))
    photos = []
    for pid, v in pts_all.items():
        if pid.startswith('_'):
            continue
        h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg')).shape[:2]
        photos.append({'id': pid, 'pts': [p for p in v['points'] if not p.get('off')], 'w': w, 'h': h,
                       'mirrored': v.get('mirrored', False) ^ (pid in MIRROR), 'probe': v.get('probe', [])})
    res, dims, cams = camfit.fit(photos, PRIORS, FIXED, FREE)
    ns = dict(FIXED); ns.update(dims)
    print('dims', {k: round(v, 1) for k, v in dims.items()})
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], 0.0, ph['mirrored'])
        print(f"== {ph['id']}: rms {rms:.1f} px, fov {vc['fov']}, camera {[round(v / camfit.FT) for v in vc['pos']]} ft")
        for p, e in zip(ph['pts'], err):
            print(f"   {p['name']:<24} {e:6.1f}")
        camfit.overlay(ROOT / 'viewer' / 'photos' / f"{ph['id']}.jpg", ROOT / 'review' / f"match_{ph['id']}.jpg",
                       cam, keylines(ns), ph['pts'], ph['w'], ph['mirrored'], ns, ph['probe'])
        old[ph['id']] = vc
    if not MIRROR:
        json.dump(old, open(cpath, 'w'), indent=1)


if __name__ == '__main__':
    main()

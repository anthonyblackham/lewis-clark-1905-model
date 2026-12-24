"""Camera-match the fair-time photos (building-kit/camfit.py), solving the heights (cornice, floor, tower domes)
with the cameras (Washington Building), to lay the photos over the model in the viewer.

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
# FL is pinned to the model's datum: y 0 = the walks round the pad, which the stair feet probe 7-8 ft below the porch floor
PRIORS = {'FL': (7.5, 0.2), 'CAP': (28.0, 6.0), 'WC': (40.0, 6.0), 'PA': (50.0, 6.0), 'AT': (46.0, 6.0), 'PB': (7.0, 3.0)}
FREE = list(PRIORS)
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    o = plan.outline(); o = o + o[:1]
    L = [[(x, d['FL'], z) for x, z in o], [(x, d['WC'], z) for x, z in o]]
    L += [[(x, d['FL'], plan.HZ - 1.85), (x, d['FL'] + d['CAP'], plan.HZ - 1.85)] for x in plan.cols()]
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
        for pr in ph['probe']:
            X = camfit.probe(cam, pr['px'], ph['w'], ph['h'], pr['plane'], ns)
            print(f"   probe {pr['name']:<22} ft {[round(v, 1) for v in X]}")
        old[ph['id']] = vc
    if not MIRROR:
        json.dump(old, open(cpath, 'w'), indent=1)


if __name__ == '__main__':
    main()

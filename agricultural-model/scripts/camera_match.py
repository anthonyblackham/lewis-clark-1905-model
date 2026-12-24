"""Camera-match the Agricultural Building photos (building-kit/camfit.py) and fit the heights the plan doesn't give.

    python scripts/camera_match.py [FROZEN,DIMS | -] [--mirror PID,...]

Model frame (ft): see plan.py (X along the building from its middle, NW +; Z across from the SW side; Y up).
--mirror solves the listed photos flipped left-right, to test whether a print is mirrored.
"""
import csv
import json
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
import camfit  # noqa: E402

sys.path.insert(0, str(ROOT / 'scripts'))
import plan  # noqa: E402
import math
FIXED = {'X0': plan.X0}
PRIORS = {   # value, sigma (ft)
    'EAVE': (45.0, 10.0),   # lower edge of the main roof at the eave (Sanborn: 52 ft to the eaves)
    'OV':   (3.0, 3.0),     # eave overhang past the wall
    'CBC':  (52.0, 10.0),   # corner blocks: top of the bracketed cornice
    'GAB':  (62.0, 12.0),   # corner-block bays: apex of the arched gable
    'SILL': (3.0, 2.0),     # door sills (raised floor)
    'PCOR': (52.0, 10.0),   # centre pavilion: top of the corner-pier cornice
    'PGAB': (70.0, 15.0),   # centre pavilion: top of the curved central gable
    'DC':   (120.0, 30.0),  # dome crown
    'LT':   (140.0, 30.0),  # lantern tip
}
for a in sys.argv[1:]:
    pass
FREEZE = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') and sys.argv[1] != '-' else set()
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    w = plan.outline_xz(); w = w + [w[0]]
    lines = [[(x, 0, z) for x, z in w], [(x, d['CBC'], z) for x, z in w]]
    for x, z in plan.outline_xz():
        lines.append([(x, 0, z), (x, d['CBC'], z)])
    r = 35.0
    lines.append([(r * math.cos(t), d['DC'] - r, plan.W / 2 + r * math.sin(t)) for t in [i * math.pi / 24 for i in range(49)]])
    lines.append([(0, d['DC'], plan.W / 2), (0, d['LT'], plan.W / 2)])
    return lines


def main():
    pts_all = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))
    photos = []
    for pid, v in pts_all.items():
        if pid.startswith('_'):
            continue
        h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg')).shape[:2]
        mir = v.get('mirrored', False) ^ (pid in MIRROR)
        photos.append({'id': pid, 'pts': [p for p in v['points'] if not p.get('off')], 'w': w, 'h': h, 'mirrored': mir,
                       'probe': v.get('probe', [])})
    free = [k for k in PRIORS if k not in FREEZE]
    res, dims, cams = camfit.fit(photos, PRIORS, FIXED, free)
    ns = dict(FIXED); ns.update(dims)
    print('fitted (ft):', ', '.join(f'{k} {dims[k]:.1f}' for k in free))
    out = {}
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], plan.W / 2, ph['mirrored'])
        print(f"== {ph['id']}{' (mirrored)' if ph['mirrored'] else ''}: rms {rms:.1f} px, fov {vc['fov']}, "
              f"camera {[round(v / camfit.FT) for v in vc['pos']]} ft, shift {vc['shift']}")
        for p, e in zip(ph['pts'], err):
            print(f"   {p['name']:<22} {e:6.1f}")
        for p in ph['probe']:
            X = camfit.probe(cam, camfit.pixels(p, ph['w'], ph['mirrored']), ph['w'], ph['h'], p['plane'], ns)
            print(f"   probe {p['name']:<18} -> x {X[0]:.1f} y {X[1]:.1f} z {X[2]:.1f}")
        camfit.overlay(ROOT / 'viewer' / 'photos' / f"{ph['id']}.jpg", ROOT / 'review' / f"match_{ph['id']}.jpg",
                       cam, keylines(ns), ph['pts'], ph['w'], ph['mirrored'], ns, ph['probe'])
        out[ph['id']] = vc
    if not MIRROR:
        old.update(out); json.dump(old, open(cpath, 'w'), indent=1)
        json.dump({k: round(v, 2) for k, v in dims.items()}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

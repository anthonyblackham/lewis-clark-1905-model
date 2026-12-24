"""Camera-match the Foreign Palace photos (building-kit/camfit.py) and fit the heights the plan doesn't give.

    python scripts/camera_match.py [FROZEN,DIMS | -] [--mirror PID,...]

Model frame (ft): see plan.py (X along the building from its middle, SE +; Z across from the NE side; Y up).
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
    'EAVE': (40.0, 10.0),   # lower edge of the main roof (Sanborn: 46 ft to the eaves)
    'OV':   (3.0, 3.0),     # eave overhang past the wall
    'TC':   (55.0, 15.0),   # corner towers: the corbel table under the belvedere
    'TAP':  (85.0, 20.0),   # corner towers: apex of the cap
    'LE':   (35.0, 10.0),   # end loggia: eave
    'ARCH': (40.0, 12.0),   # centre pavilion: crown of the great arch
    'PTAP': (100.0, 20.0),
    'PTOP': (70.0, 15.0),
    'PD':   (60.0, 40.0),   # centre pavilion: depth from the outer line to its back towers   # centre pavilion: top of the balustrade  # centre pavilion towers: apex of the cap (Sanborn: towers up to 102)
}
for a in sys.argv[1:]:
    pass
FREEZE = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') and sys.argv[1] != '-' else set()
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    w = plan.outline_xz(); w = w + [w[0]]
    lines = [[(x, 0, z) for x, z in w], [(x, d['EAVE'], z) for x, z in w]]
    for x, z in plan.outline_xz():
        lines.append([(x, 0, z), (x, d['EAVE'], z)])
    for cu in (0, plan.L):
        for cw in (0, plan.W):
            su = 1 if cu == 0 else -1; sw = 1 if cw == 0 else -1
            sq = [(cu - plan.X0, cw), (cu + su * plan.CT - plan.X0, cw), (cu + su * plan.CT - plan.X0, cw + sw * plan.CT), (cu - plan.X0, cw + sw * plan.CT)]
            lines.append([(x, d['TC'], z) for x, z in sq + sq[:1]])
            c = (cu + su * plan.CT / 2 - plan.X0, cw + sw * plan.CT / 2)
            for x, z in sq:
                lines.append([(x, d['TC'], z), (x, 0, z)])
            lines.append([(c[0], d['TC'], c[1]), (c[0], d['TAP'], c[1])])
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

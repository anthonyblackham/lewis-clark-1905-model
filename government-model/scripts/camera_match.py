"""Camera-match the Government group photos (building-kit/camfit.py) and fit the heights the plan doesn't give.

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
FIXED = {'UC': plan.UC, 'L': plan.L, 'F': plan.FRONT}
PRIORS = {   # value, sigma (ft)
    'TB':   (170.0, 40.0),  # towers: ledge at the top of the shaft, under the belfry
    'TT':   (240.0, 50.0),  # towers: top of the lantern dome (Sanborn heights estimated up to 255)
    'CORN': (60.0, 20.0),   # main front: cornice over the arcade
    'GE':   (100.0, 30.0),  # main: end gable apex
    'DT':   (80.0, 25.0),   # end domes: top
    'PE':   (30.0, 10.0),   # pavilions: eave
    'PEG':  (50.0, 15.0),   # pavilions: end gable top
    'BE':   (40.0, 10.0),   # pavilions: 2-storey inner block, eave
    'PFG':  (70.0, 15.0),   # pavilions: 2-storey block, top of its curved gables on the court and lake faces
}
for a in sys.argv[1:]:
    pass
FREEZE = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') and sys.argv[1] != '-' else set()
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    lines = []
    for pts in (plan.main_uw(), plan.pav_uw(1), plan.pav_uw(-1), plan.per_uw(1), plan.per_uw(-1)):
        p = [(u - plan.UC, w) for u, w in pts] + [(pts[0][0] - plan.UC, pts[0][1])]
        lines.append([(x, 0, z) for x, z in p])
    for side in (1, -1):
        p = [(u - plan.UC, w) for u, w in plan.pav_uw(side)]; p.append(p[0])
        lines.append([(x, d['PE'], z) for x, z in p])
    for u0 in (plan.TOWER_C, plan.L - plan.TOWER_C):
        sq = [(u0 - 22 - plan.UC, plan.FRONT - 44), (u0 + 22 - plan.UC, plan.FRONT - 44), (u0 + 22 - plan.UC, plan.FRONT), (u0 - 22 - plan.UC, plan.FRONT)]
        lines.append([(x, d['TB'], z) for x, z in sq + sq[:1]])
        for x, z in sq:
            lines.append([(x, 0, z), (x, d['TB'], z)])
        lines.append([(u0 - plan.UC, d['TB'], plan.FRONT - 22), (u0 - plan.UC, d['TT'], plan.FRONT - 22)])
    m = [(u - plan.UC, plan.FRONT) for u in (plan.FRONT_END, plan.L - plan.FRONT_END)]
    lines.append([(x, d['CORN'], z) for x, z in m])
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
    fd = ROOT / 'data' / 'fitted_dims.json'
    res, dims, cams = camfit.fit(photos, PRIORS, FIXED, free, json.load(open(fd)) if fd.exists() else None)
    ns = dict(FIXED); ns.update(dims)
    print('fitted (ft):', ', '.join(f'{k} {dims[k]:.1f}' for k in free))
    out = {}
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], plan.FRONT / 2, ph['mirrored'])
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

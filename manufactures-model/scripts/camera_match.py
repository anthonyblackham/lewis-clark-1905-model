"""Camera-match the Manufactures building photos (building-kit/camfit.py) and fit the heights the plan doesn't give.

    python scripts/camera_match.py [FROZEN,DIMS | -] [--mirror PID,...]

Model frame (ft): X east from the middle of the main block, Y up from grade, Z south from the north wall.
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
FIXED = {'XR': plan.X_RIGHT, 'D': plan.DEPTH, 'XL': plan.x_angled(0)}
PRIORS = {   # value, sigma (ft)
    'EAVE': (30.0, 8.0),    # lower edge of the bracketed eave canopy
    'OV':   (4.0, 3.0),     # projection of the picked edge (the bracket line, near the wall)
    'PAR':  (40.0, 8.0),    # parapet top (Sanborn: 48 ft to the top of the roof)
    'PSB':  (0.0, 3.0),     # parapet face set back from the wall face
    'OCY':  (26.0, 8.0),    # corner oculus centre
    'DH':   (12.0, 5.0),    # NE porch door head (below the transom)
    'FL':   (3.0, 2.0),     # NE porch landing / door sill
    'SFL':  (0.5, 1.5),     # flush door sills (SE end, SW side)
    'SDH':  (12.0, 5.0),    # flush door head
    'DX2':  (-9.0, 25.0),   # second SW door seen in U126 (x)
    'NT':   (200.0, 40.0),  # N-end door: distance from the W corner along the end
}
for a in sys.argv[1:]:
    pass
FREEZE = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') and sys.argv[1] != '-' else set()
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    out = [[(x, 0, z) for x, z in plan.wall_outline(4)] + [plan.wall_outline(4)[0] + ()]]
    w = plan.wall_outline(4); w = w + [w[0]]
    lines = [[(x, 0, z) for x, z in w], [(x, d['PAR'], z) for x, z in w]]
    o = d['OV']
    e = plan.fillet([(plan.x_angled(-o) - o * 0.47, -o), (d['XR'] + o, -o), (d['XR'] + o, d['D'] + o),
                     (plan.x_angled(d['D'] + o) - o * 1.0, d['D'] + o)], [8 + o, 11 + o, 11 + o, 14 + o], 4)
    lines.append([(x, d['EAVE'], z) for x, z in e + [e[0]]])
    for x, z in plan.corners():
        lines.append([(x, 0, z), (x, d['PAR'], z)])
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
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], FIXED['D'] / 2, ph['mirrored'])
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

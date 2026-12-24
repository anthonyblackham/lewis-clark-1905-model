"""Camera-match the Mining Building photos (building-kit/camfit.py) and fit the heights the plan doesn't give.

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

D = {r['key']: r['value'] for r in csv.DictReader(open(ROOT / 'data' / 'dimensions.csv', encoding='utf-8'))}
num = lambda k: float(D[k])
FIXED = {'W2': num('length') / 2, 'D': num('depth'), 'EP': num('pier_d'),
         'EH': max(abs(float(v)) for v in D['pier_x'].split(',')) + num('pier_w') / 2,
         'ED': (num('east_door_z0') + num('east_door_z1')) / 2}
PRIORS = {   # value, sigma (ft)
    'EAVE':  (30.0, 6.0),    # eave edge; Sanborn: one storey "=2", 56 ft to the top
    'OV':    (5.0, 3.0),     # eave projection beyond the wall
    'RIDGE': (56.0, 8.0),    # Sanborn printed height
    'RL':    (50.0, 10.0),   # ridge half-length (equal-pitch hip: length/2 - depth/2 = 51)
    'DH':    (13.0, 5.0),    # east door head
    'OC':    (20.0, 6.0),    # centre of the entrance oculi
    'WA':    (35.0, 10.0),   # south window run, inner end (X), mirrored west of the entrance
    'WB':    (80.0, 12.0),   # south window run, outer end (X)
    'WT':    (24.0, 6.0),    # window band top
    'WS':    (16.0, 6.0),    # window band bottom (sash)
}
for a in sys.argv[1:]:
    pass
FREEZE = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and not sys.argv[1].startswith('--') and sys.argv[1] != '-' else set()
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    W2, Dp, OV, E, R, RL = d['W2'], d['D'], d['OV'], d['EAVE'], d['RIDGE'], d['RL']
    lines = []
    wall = [(-W2, 0), (W2, 0), (W2, Dp), (-W2, Dp), (-W2, 0)]
    lines.append([(x, 0, z) for x, z in wall])
    for x, z in wall[:4]:
        lines.append([(x, 0, z), (x, E - 1.5, z)])
    eave = [(-W2 - OV, -OV), (W2 + OV, -OV), (W2 + OV, Dp + OV), (-W2 - OV, Dp + OV), (-W2 - OV, -OV)]
    lines.append([(x, E, z) for x, z in eave])
    lines.append([(-RL, R, Dp / 2), (RL, R, Dp / 2)])
    for sx in (-1, 1):
        for zz in (-OV, Dp + OV):
            lines.append([(sx * (W2 + OV), E, zz), (sx * RL, R, Dp / 2)])
    for px in [float(v) for v in D['pier_x'].split(',')]:
        for e in (-1, 1):
            x = px + e * num('pier_w') / 2
            lines.append([(x, 0, Dp + d['EP']), (x, E - 2, Dp + d['EP'])])
    lines.append([(-d['EH'], d['OC'], Dp), (d['EH'], d['OC'], Dp)])
    for s in (-1, 1):
        a, b = s * d['WA'], s * d['WB']
        lines.append([(a, d['WS'], Dp), (b, d['WS'], Dp), (b, d['WT'], Dp), (a, d['WT'], Dp), (a, d['WS'], Dp)])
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

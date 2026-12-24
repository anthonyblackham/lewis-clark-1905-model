"""Camera-match the court-front photo (building-kit/camfit.py) with the heights fixed, to lay it over the model in
the viewer and check the heights read off it.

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
import build_machinery as b  # noqa: E402

FIXED = {'CX': plan.CX, 'D': plan.DEPTH, 'WZ': plan.WING_Z, 'WN1': plan.WING_N[1], 'WS0': plan.WING_S[0],
         'EAVE': b.EAVE, 'WH': b.WH, 'GT': b.GT, 'RT': b.RT}
MIRROR = set(sys.argv[sys.argv.index('--mirror') + 1].split(',')) if '--mirror' in sys.argv else set()


def keylines(d):
    L = [[(x, 0, z) for x, z in plan.outline() + plan.outline()[:1]]]
    for xr in (plan.WING_N, plan.WING_S):
        p = plan.wing_xz(xr); L.append([(x, d['WH'], z) for x, z in p + p[:1]])
    p = plan.main_xz(); L.append([(x, d['EAVE'], z) for x, z in p + p[:1]])
    L.append([(plan.MAIN_N + 42, d['RT'], d['D'] / 2 + 8), (plan.MAIN_S - 42, d['RT'], d['D'] / 2 + 8)])
    L.append([(d['CX'], d['EAVE'], d['D']), (d['CX'], d['GT'], d['D'])])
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
    res, dims, cams = camfit.fit(photos, {}, FIXED, [])
    ns = dict(FIXED)
    cpath = ROOT / 'viewer' / 'cams.json'
    old = json.load(open(cpath)) if cpath.exists() else {}
    for ph, cam in zip(photos, cams):
        rms, err = camfit.report(ph, cam, ns)
        vc = camfit.viewer_cam(cam, ph['w'], ph['h'], plan.WING_Z / 2, ph['mirrored'])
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

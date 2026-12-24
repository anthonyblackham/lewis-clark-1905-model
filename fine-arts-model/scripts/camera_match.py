"""Camera-match the Fine Arts Building's ground photo (MCL JWpic-000164b = Sights & Scenes p. 32) and solve the
wall height with the camera.

    python scripts/camera_match.py [--write]      (--write saves data/fitted_dims.json)

The photo looks south at the north wing's entrance front. Its end-wall corners alone leave the camera's pitch and
lens shift free (a 4-point fit put the far walls in the sky), so this solves the camera directly, with the image
centre held at the frame's centre, from the end wall's corners plus the far wall across the courtyard (the south
wing's north wall, v 170.5, at unknown u, standing on ground GS ft off the front's). The bird's-eye stereo view
(LoC 2022653974, S74) is used by eye only.
Frame: x = plan u, y up from the ground, z = plan v. See scripts/plan.py.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
import camfit  # noqa: E402
import plan  # noqa: E402

PID = 'J164'
OBS = [((122, 478), 'NE corner, wall top'), ((678, 474), 'NW corner, wall top'), ((125, 848), 'NE corner, foot'),
       ((680, 828), 'NW corner, foot'), ((1490, 632), 'far wall, right, top'), ((1490, 718), 'far wall, right, foot'),
       ((1300, 628), 'far wall, middle, top'), ((1300, 714), 'far wall, middle, foot')]


def points(q):
    EH, GS, XA, XB = q[:4]
    return {'NE corner, wall top': (plan.U1, EH, 0), 'NW corner, wall top': (plan.U0, EH, 0),
            'NE corner, foot': (plan.U1, 0, 0), 'NW corner, foot': (plan.U0, 0, 0),
            'far wall, right, top': (XA, EH + GS, plan.SV), 'far wall, right, foot': (XA, GS, plan.SV),
            'far wall, middle, top': (XB, EH + GS, plan.SV), 'far wall, middle, foot': (XB, GS, plan.SV)}


def rot(yaw, pitch, roll):
    """Rows: image right, image down, forward. yaw 0 looks along +v (south); +u (east) is then on the left."""
    fwd = np.array([np.sin(yaw), 0, np.cos(yaw)]); right = np.array([-np.cos(yaw), 0, np.sin(yaw)]); up = np.array([0, 1.0, 0])
    f2 = fwd * np.cos(pitch) + up * np.sin(pitch); u2 = up * np.cos(pitch) - fwd * np.sin(pitch)
    r2 = right * np.cos(roll) + u2 * np.sin(roll); u3 = u2 * np.cos(roll) - right * np.sin(roll)
    return np.array([r2, -u3, f2])


def cam_params(x):
    R = rot(*x[3:6]); C = np.array(x[:3]); return np.r_[cv2.Rodrigues(R)[0].ravel(), -R @ C, x[6], 0.0, x[11]]


def main():
    h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{PID}.jpg')).shape[:2]

    def res(x):
        P = points(x[7:]); cam = cam_params(x)
        uv = camfit.project(cam, [P[k] for _, k in OBS], w, h)
        return np.r_[((uv - [p for p, _ in OBS]) / 2.0).ravel(), (x[8] + 4.2) / 1.5, (x[9] - plan.UW) / 80, (x[7] - 16) / 4]
    best = None
    for cu in (90, 105, 120):
        for cv_ in (-40, -70, -110):
            for ch in (5, 15, 30):
                for f in (1000, 1500, 2200):
                    r = least_squares(res, [cu, ch, cv_, 0, 0, 0, f, 16, 0, plan.UW, 30, 0.0], loss='soft_l1')
                    if best is None or r.cost < best.cost:
                        best = r
    x = best.x; cam = cam_params(x); P = points(x[7:])
    dims = {'EH': x[7], 'GS': x[8], 'XA': x[9], 'XB': x[10]}
    print('dims', {k: round(float(v), 2) for k, v in dims.items()})
    uv = camfit.project(cam, [P[k] for _, k in OBS], w, h)
    vc = camfit.viewer_cam(cam, w, h, 0.0)
    print(f"== {PID}: rms {np.sqrt(np.mean(np.sum((uv - [p for p, _ in OBS]) ** 2, 1))):.1f} px, fov {vc['fov']}, "
          f"camera {[round(v / camfit.FT, 1) for v in vc['pos']]} ft")
    for (p, k), q in zip(OBS, uv):
        print(f"   {k:<28} {np.hypot(*(q - p)):6.1f}")
    pp = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))[PID]
    ns = {'EH': x[7]}
    for p in pp.get('probe', []):
        X = camfit.probe(cam, p['px'], w, h, p['plane'], ns)
        print(f"   probe {p['name']:<34} x {X[0]:7.1f}  y {X[1]:6.1f}  z {X[2]:7.1f}")
    L = []
    for r in (plan.NWING, plan.SWING, plan.CORNER):
        L += [[(u, 0.0, v) for u, v in r + r[:1]], [(u, x[7], v) for u, v in r + r[:1]]]
        L += [[(u, 0.0, v), (u, x[7], v)] for u, v in r]
    camfit.overlay(ROOT / 'viewer' / 'photos' / f'{PID}.jpg', ROOT / 'review' / f'match_{PID}.jpg', cam, L,
                   [{'name': k, 'px': list(p), 'ft': list(P[k])} for p, k in OBS], w, False, ns, pp.get('probe', []))
    json.dump({PID: vc}, open(ROOT / 'viewer' / 'cams.json', 'w'), indent=1)
    if '--write' in sys.argv:
        json.dump({k: round(float(v), 2) for k, v in dims.items()}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

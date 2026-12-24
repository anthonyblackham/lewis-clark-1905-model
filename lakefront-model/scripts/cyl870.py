"""00870 as a swing-lens panorama (cylindrical projection) rather than a pinhole with a lens shift.
    python scripts/cyl870.py
"""
import json, math, sys
from pathlib import Path
import cv2
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit')); sys.path.insert(0, str(ROOT / 'scripts'))
import camfit  # noqa: E402

R0 = cv2.Rodrigues(np.array([0.0, 0.0, math.pi]))[0]


def project(c, X, w, h):
    """c = rvec(3), camera centre(3), f px/rad, cx, cy offsets (fraction of w)."""
    R = cv2.Rodrigues(np.asarray(c[:3]))[0] @ R0
    P = (R @ (np.asarray(X, float) - c[3:6]).T).T
    a = np.arctan2(P[:, 0], P[:, 2]); rr = np.hypot(P[:, 0], P[:, 2])
    return np.c_[w / 2 + c[7] * w + c[6] * a, h / 2 + c[8] * w + c[6] * P[:, 1] / rr]


def ray(c, px, w, h):
    R = cv2.Rodrigues(np.asarray(c[:3]))[0] @ R0
    a = (px[0] - w / 2 - c[7] * w) / c[6]; t = (px[1] - h / 2 - c[8] * w) / c[6]
    d = R.T @ np.array([math.sin(a), t, math.cos(a)])
    return np.asarray(c[3:6], float), d / np.linalg.norm(d)


def points(use_off=True):
    pts = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))['_P870']['points']
    return [p for p in pts if use_off or not p.get('off')]


def fit(pts, w, h, y2=66.8, cam_y=4.0):
    U = np.array([p['px'] for p in pts], float)
    X = camfit.evaluate([p['ft'] for p in pts], {'Y2': y2})
    best = None
    for D in (1000, 1400, 2000, 3000):
        for f0 in (1500, 3000, 6000):
            def res(x):
                return np.r_[((project(x, X, w, h) - U) / camfit.PICK_SIGMA).ravel(), (x[4] - cam_y) / 8.0, x[3] / 300.0,
                             (x[5] + 1300.0) / 500.0, x[7] / 0.5, x[8] / 0.5]
            r = least_squares(res, np.r_[0, 0, 0, 0, cam_y, -float(D), f0, 0, 0], loss='soft_l1', f_scale=3)
            if best is None or r.cost < best.cost:
                best = r
    c = best.x
    err = np.linalg.norm(project(c, X, w, h) - U, axis=1)
    return c, err


if __name__ == '__main__':
    h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P870.jpg')).shape[:2]
    for use_off in (False, True):
        pts = points(use_off)
        c, err = fit(pts, w, h)
        print(f"cylindrical, {len(pts)} pts: rms {math.sqrt((err**2).mean()):.1f} px  camera {np.round(c[3:6])}  f {c[6]:.0f} px/rad "
              f"(hfov of the crop {math.degrees(w / c[6]):.0f} deg)  centre {c[7]:.3f},{c[8]:.3f}")
        for p, e in zip(pts, err):
            print(f"   {p['name']:<34}{e:5.1f}")

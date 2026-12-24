"""Solve photo cameras from picked 2D <-> 3D point pairs and draw the model's key lines over each photo.

data/photo_points.json:
  { "<photo id>": { "points": [ {"name":..., "px":[u,v], "ft":[x,y,z]}, ... ],
                    "probe":  [ {"name":..., "px":[u,v]} ] } }
px is in the 1600-px viewer copy (viewer/photos/<id>.jpg); ft is the model frame (feet, X across,
Y up from grade, Z from the north vestibule face). Unknowns: rotation, position, focal length
(principal point fixed at the image centre). Writes viewer/cams.json (metres, viewer frame) and
review/match_<id>.jpg; prints per-point residuals so wrong dimensions show up as outliers.
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, str(Path(__file__).parent))
import build_forestry as B  # noqa: E402

ROOT = B.ROOT
FT = B.FT


def project(params, X, w, h):
    rvec, tvec, f = params[:3], params[3:6], params[6]
    dx, dy = (params[7] * w, params[8] * w) if len(params) > 8 else (0.0, 0.0)
    K = np.array([[f, 0, w / 2 + dx], [0, f, h / 2 + dy], [0, 0, 1]], float)
    uv, _ = cv2.projectPoints(np.asarray(X, float), rvec, tvec, K, None)
    return uv.reshape(-1, 2)


def to_cv(X):
    """model ft (x right, y up, z south) -> a right-handed frame for OpenCV (same axes, y up is fine)."""
    return np.asarray(X, float)


def solve(pts, w, h, guess=None):
    X = to_cv([p['ft'] for p in pts]); U = np.array([p['px'] for p in pts], float)
    best = None
    for f0 in (0.8 * w, 1.1 * w, 1.6 * w, 2.4 * w):
        K = np.array([[f0, 0, w / 2], [0, f0, h / 2], [0, 0, 1]])
        # flip y in image space for solvePnP: OpenCV image v runs down, model y up -> handled by rotation
        ok, rv, tv = cv2.solvePnP(X, U, K, None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok:
            continue
        x0 = np.r_[rv.ravel(), tv.ravel(), f0]
        res = least_squares(lambda p: (project(p, X, w, h) - U).ravel(), x0, loss='soft_l1', f_scale=8)
        if best is None or res.cost < best.cost:
            best = res
    return best


def apply_dims(d):
    for k in ('EAVE', 'LOGTOP', 'RIDGE', 'OVER', 'EAVE_X'):
        setattr(B, k, d[k])
    B.TAN = (B.RIDGE - B.EAVE) / B.EAVE_X
    B.D['cross_ridge'] = d['CR']; B.D['cross_half_width'] = d['CW']; B.D['cross_verge_half'] = d['CV']


def keylines():
    """Polylines (ft) tracing the model's main edges, for the overlay."""
    D = B.D; L = B.L; HW = B.HW; VW = B.VW; VD = B.VD; BN = B.BN; BS = B.BS; MW = B.MW
    lines = []
    def ring(y, pts):
        lines.append([(x, y, z) for x, z in pts] + [(pts[0][0], y, pts[0][1])])
    outline = [(-VW, 0), (VW, 0), (VW, VD), (HW, VD), (HW, BN), (MW, BN), (MW, BS), (HW, BS), (HW, L - VD),
               (VW, L - VD), (VW, L), (-VW, L), (-VW, L - VD), (-HW, L - VD), (-HW, BS), (-MW, BS), (-MW, BN),
               (-HW, BN), (-HW, VD), (-VW, VD)]
    ring(B.FLOOR, outline); ring(B.LOGTOP, outline)
    for x, z in outline:
        lines.append([(x, B.FLOOR, z), (x, B.LOGTOP, z)])
    E = B.EAVE_X; zl, zh = -B.OVER, L + B.OVER
    for s in (-1, 1):
        lines.append([(s * E, B.roof_y(E), zl), (s * E, B.roof_y(E), zh)])
    gt = D['gable_top_half']
    zr = D['jerkin_ridge_z']
    lines.append([(0, B.RIDGE, zr), (0, B.RIDGE, L - zr)])
    for z, za in ((zl, zr), (zh, L - zr)):
        lines.append([(-E, B.roof_y(E), z), (-gt, B.roof_y(gt), z), (gt, B.roof_y(gt), z), (E, B.roof_y(E), z)])
        lines.append([(-gt, B.roof_y(gt), z), (0, B.RIDGE, za), (gt, B.roof_y(gt), z)])   # jerkinhead hips
    cw = D['cross_half_width']; cr = D['cross_ridge']; cv_ = D['cross_verge_half']
    for zc in ((VD + BN) / 2, L - (VD + BN) / 2):
        for s in (-1, 1):
            lines.append([(s * cv_, B.EAVE, zc - cw), (s * cv_, cr, zc), (s * cv_, B.EAVE, zc + cw)])
            lines.append([(s * cv_, cr, zc), (s * (B.RIDGE - cr) / B.TAN, cr, zc)])
    pc = D['porch_col_half']
    for s in (-1, 1):
        for py in B.pxlist('porch_col_y_px'):
            z = B.fz(py); lines.append([(s * pc, B.FLOOR, z), (s * pc, B.roof_y(pc), z)])
    return lines


def overlay(pid, params, pts, probes, dims=None):
    if dims:
        apply_dims(dims)
    img = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg'))
    h, w = img.shape[:2]
    for pl in keylines():
        uv = project(params, pl, w, h)
        for a, b in zip(uv[:-1], uv[1:]):
            if np.all(np.isfinite([*a, *b])) and np.all(np.abs([*a, *b]) < 1e5):
                cv2.line(img, tuple(int(v) for v in a), tuple(int(v) for v in b), (40, 60, 255), 2, cv2.LINE_AA)
    U = np.array([p['px'] for p in pts]); P = project(params, [p['ft'] for p in pts], w, h)
    for (u, v), (pu, pv), p in zip(U, P, pts):
        cv2.circle(img, (int(u), int(v)), 7, (0, 220, 0), 2)
        cv2.line(img, (int(u), int(v)), (int(pu), int(pv)), (0, 220, 255), 2)
        cv2.putText(img, p['name'], (int(u) + 8, int(v) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 160, 0), 2)
    for p in probes:
        u, v = p['px']; cv2.drawMarker(img, (int(u), int(v)), (255, 160, 0), cv2.MARKER_CROSS, 18, 2)
        cv2.putText(img, p['name'], (int(u) + 8, int(v) + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 120, 0), 2)
    cv2.imwrite(str(ROOT / 'review' / f'match_{pid}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 88])


def viewer_cam(params, w, h):
    rvec, tvec, f = params[:3], params[3:6], params[6]
    R, _ = cv2.Rodrigues(rvec)
    C = -R.T @ tvec                         # camera centre, ft
    fwd = R.T @ np.array([0, 0, 1.0]); down = R.T @ np.array([0, 1.0, 0])
    m = lambda p: [round(p[0] * FT, 3), round(p[1] * FT, 3), round((p[2] - B.L / 2) * FT, 3)]
    look = C + fwd * 100
    up = (-down).tolist()
    fov = math.degrees(2 * math.atan(h / 2 / f))
    return {'pos': m(C), 'look': m(look), 'up': [round(u, 4) for u in up], 'fov': round(fov, 2), 'f_px': round(f, 1)}


# ---------------------------------------------------------------- joint fit
# Free dimensions with their documentary value and a prior sigma (ft). Fixed plan dimensions come
# from build_forestry. Point coordinates in photo_points.json are expressions over both.
PRIORS = {
    'EAVE':   (B.EAVE, 3.0),          # D5 31.3, Sanborn 34
    'LOGTOP': (B.LOGTOP, 2.0),
    'RIDGE':  (B.RIDGE, 4.0),          # photos ~61.5 (D5 65.3, Sanborn 66)
    'CR':     (B.D['cross_ridge'], 4.0),
    'CW':     (B.D['cross_half_width'], 6.0),
    'CV':     (B.D['cross_verge_half'], 3.0),
    'OVER':   (B.OVER, 3.0),
    'EAVE_X': (B.EAVE_X, 2.0),
}
SHIFT_SIGMA = 0.15
FREEZE = set(sys.argv[1].split(',')) if len(sys.argv) > 1 and sys.argv[1] != '-' else set()
FIXED = {k: getattr(B, k) for k in ('L', 'HW', 'VW', 'VD', 'BN', 'BS', 'MW', 'FLOOR')}
FIXED.update(NC=B.D['nave_col_half'], PC=B.D['porch_col_half'], ZN=(B.VD + B.BN) / 2, ZS=B.L - (B.VD + B.BN) / 2,
             fz=B.fz, fx=B.fx)


def coords(pts, dims):
    ns = dict(FIXED); ns.update(dims)
    return np.array([[eval(str(c), {}, ns) for c in p['ft']] for p in pts], float)


def fit(photos, free):
    """photos: list of (pid, pts, w, h). Jointly solve each camera and the free dimensions."""
    names = list(free)
    dims0 = {k: PRIORS[k][0] for k in PRIORS}
    cams0 = []
    for pid, pts, w, h in photos:
        r = solve([{'ft': list(x), 'px': p['px']} for p, x in zip(pts, coords(pts, dims0))], w, h)
        cams0.append(np.r_[r.x, 0.0, 0.0])
    NP = 9
    x0 = np.r_[np.concatenate(cams0), [dims0[k] for k in names]]
    def unpack(x):
        d = dict(dims0); d.update({k: v for k, v in zip(names, x[NP * len(photos):])}); return d
    def resid(x):
        d = unpack(x); out = []
        for i, (pid, pts, w, h) in enumerate(photos):
            U = np.array([p['px'] for p in pts], float)
            c = x[NP * i:NP * i + NP]
            out.append(((project(c, coords(pts, d), w, h) - U) / 4.0).ravel())   # 4 px picking sigma
            out.append([c[7] / SHIFT_SIGMA, c[8] / SHIFT_SIGMA])                  # lens shift prior
        out.append([(d[k] - PRIORS[k][0]) / PRIORS[k][1] for k in names])
        return np.concatenate(out)
    res = least_squares(resid, x0, loss='soft_l1', f_scale=3)
    return res, unpack(res.x), NP


def main():
    pts_all = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))
    cams_path = ROOT / 'viewer' / 'cams.json'
    cams = json.load(open(cams_path)) if cams_path.exists() else {}
    free = [k for k in PRIORS if k not in FREEZE]
    photos = []
    for pid, d in pts_all.items():
        if pid.startswith('_'):
            continue
        img = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg')); h, w = img.shape[:2]
        photos.append((pid, [p for p in d['points'] if not p.get('off')], w, h))
    res, dims, NP = fit(photos, free)
    print('fitted dimensions (ft):')
    for k in free:
        print(f'   {k:<7} {dims[k]:7.1f}   (prior {PRIORS[k][0]:.1f} +- {PRIORS[k][1]})')
    for i, (pid, pts, w, h) in enumerate(photos):
        x = res.x[NP * i:NP * i + NP]
        X = coords(pts, dims)
        P = project(x, X, w, h)
        err = np.linalg.norm(P - np.array([p['px'] for p in pts]), axis=1)
        cam = viewer_cam(x, w, h)
        cam['shift'] = [round(float(x[7]), 4), round(float(x[8]), 4)]
        print(f'   lens shift x {x[7]:+.3f} y {x[8]:+.3f} (fraction of width)')
        print(f'== {pid}: rms {math.sqrt((err**2).mean()):.1f} px, fov {cam["fov"]} deg, camera '
              f'{[round(v/FT,1) for v in cam["pos"]]} ft (viewer frame)')
        for p, e in zip(pts, err):
            print(f'   {p["name"]:<30} {e:6.1f} px')
        R, _ = cv2.Rodrigues(x[:3]); C = -R.T @ x[3:6]
        for p in pts_all[pid].get('probe', []):
            if 'plane' in p:
                ray = R.T @ np.array([(p['px'][0] - w / 2 - x[7] * w) / x[6], (p['px'][1] - h / 2 - x[8] * w) / x[6], 1.0])
                ax, val = p['plane']; j = 'xyz'.index(ax)
                ns = dict(FIXED); ns.update(dims); val = eval(str(val), {}, ns)
                t = (val - C[j]) / ray[j]; Xp = C + t * ray
                print(f'   probe {p["name"]:<24} -> x {Xp[0]:.1f}  y {Xp[1]:.1f}  z {Xp[2]:.1f} ft')
        cams[pid] = cam
        pts_ft = [dict(p, ft=list(xx)) for p, xx in zip(pts, X)]
        overlay(pid, x, pts_ft, pts_all[pid].get('probe', []), dims)
    json.dump(cams, open(cams_path, 'w'), indent=1)
    json.dump({k: round(v, 2) for k, v in dims.items()}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

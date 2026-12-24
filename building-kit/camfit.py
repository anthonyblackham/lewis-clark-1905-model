"""Shared camera matching for the fair's building models: solve each photo's camera from picked 2D <-> 3D point
pairs, jointly with free building dimensions (each with a documentary prior), and draw the model's key lines
over the photo for review. Generalised from forestry-model/scripts/camera_match.py (2026-12-14).

Points file (data/photo_points.json):
  { "<photo id>": { "mirrored": false, "points": [ {"name":..., "px":[u,v], "ft":["expr","expr","expr"]}, ... ],
                    "probe":  [ {"name":..., "px":[u,v], "plane":["x"|"y"|"z", "expr"]} ] } }
px is in the 1600-px viewer copy; ft expressions are evaluated over the fixed and free dimensions. A point with
"off": true is listed but not used. "mirrored": true flips the photo left-right before solving (a print made
from the wrong side of the negative); the viewer then shows the photo flipped.
Unknowns per photo: rotation, position, focal length and a lens shift (cropped prints), with a weak prior.
"""
import math

import cv2
import numpy as np
from scipy.optimize import least_squares

FT = 0.3048
SHIFT_SIGMA = 0.15
PICK_SIGMA = 4.0       # px


def project(params, X, w, h):
    rvec, tvec, f = params[:3], params[3:6], params[6]
    dx, dy = (params[7] * w, params[8] * w) if len(params) > 8 else (0.0, 0.0)
    K = np.array([[f, 0, w / 2 + dx], [0, f, h / 2 + dy], [0, 0, 1]], float)
    uv, _ = cv2.projectPoints(np.asarray(X, float), rvec, tvec, K, None)
    return uv.reshape(-1, 2)


def solve(X, U, w, h):
    """One camera from points alone (no lens shift): the starting point for the joint fit."""
    X = np.asarray(X, float); U = np.asarray(U, float)
    best = None
    for f0 in (0.8 * w, 1.1 * w, 1.6 * w, 2.4 * w):
        K = np.array([[f0, 0, w / 2], [0, f0, h / 2], [0, 0, 1]])
        ok, rv, tv = cv2.solvePnP(X, U, K, None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok:
            continue
        res = least_squares(lambda p: (project(p, X, w, h) - U).ravel(), np.r_[rv.ravel(), tv.ravel(), f0],
                            loss='soft_l1', f_scale=8)
        if best is None or res.cost < best.cost:
            best = res
    return best


def evaluate(exprs, ns):
    return np.array([[eval(str(c), {}, ns) for c in e] for e in exprs], float)


def pixels(p, w, mirrored):
    u, v = p['px']
    return (w - u, v) if mirrored else (u, v)


def fit(photos, priors, fixed, free, init=None):
    """photos: list of dicts {id, pts, w, h, mirrored}. Jointly solve each camera and the free dimensions.
    init: optional starting dims (e.g. an earlier fit) when the priors make a poor start for a camera.
    Returns (least_squares result, fitted dims, per-photo parameter vectors)."""
    dims0 = {k: v[0] for k, v in priors.items()}
    dims0.update({k: v for k, v in (init or {}).items() if k in dims0})
    NP = 9
    cams0 = []
    for ph in photos:
        ns = dict(fixed); ns.update(dims0)
        r = solve(evaluate([p['ft'] for p in ph['pts']], ns), [pixels(p, ph['w'], ph['mirrored']) for p in ph['pts']], ph['w'], ph['h'])
        cams0.append(np.r_[r.x, 0.0, 0.0])
    x0 = np.r_[np.concatenate(cams0), [dims0[k] for k in free]]

    def unpack(x):
        d = dict(dims0); d.update(zip(free, x[NP * len(photos):])); return d

    def resid(x):
        d = unpack(x); ns = dict(fixed); ns.update(d); out = []
        for i, ph in enumerate(photos):
            c = x[NP * i:NP * i + NP]
            U = np.array([pixels(p, ph['w'], ph['mirrored']) for p in ph['pts']], float)
            out.append(((project(c, evaluate([p['ft'] for p in ph['pts']], ns), ph['w'], ph['h']) - U) / PICK_SIGMA).ravel())
            out.append([c[7] / SHIFT_SIGMA, c[8] / SHIFT_SIGMA])
        out.append([(d[k] - priors[k][0]) / priors[k][1] for k in free])
        return np.concatenate(out)

    res = least_squares(resid, x0, loss='soft_l1', f_scale=3)
    return res, unpack(res.x), [res.x[NP * i:NP * i + NP] for i in range(len(photos))]


def report(ph, cam, ns):
    X = evaluate([p['ft'] for p in ph['pts']], ns)
    U = np.array([pixels(p, ph['w'], ph['mirrored']) for p in ph['pts']], float)
    err = np.linalg.norm(project(cam, X, ph['w'], ph['h']) - U, axis=1)
    return math.sqrt((err ** 2).mean()), err


def probe(cam, px, w, h, plane, ns):
    """Intersect the ray through pixel px with the plane axis = value (model ft)."""
    R, _ = cv2.Rodrigues(np.asarray(cam[:3])); C = -R.T @ cam[3:6]
    ray = R.T @ np.array([(px[0] - w / 2 - cam[7] * w) / cam[6], (px[1] - h / 2 - cam[8] * w) / cam[6], 1.0])
    ax, val = plane; j = 'xyz'.index(ax); val = eval(str(val), {}, ns)
    t = (val - C[j]) / ray[j]
    return C + t * ray


def overlay(img_path, out_path, cam, lines, pts, w, mirrored, ns, probes=()):
    img = cv2.imread(str(img_path))
    if mirrored:
        img = cv2.flip(img, 1)
    h = img.shape[0]
    for pl in lines:
        uv = project(cam, pl, w, h)
        for a, b in zip(uv[:-1], uv[1:]):
            if np.all(np.isfinite([*a, *b])) and np.all(np.abs([*a, *b]) < 1e5):
                cv2.line(img, tuple(int(v) for v in a), tuple(int(v) for v in b), (40, 60, 255), 2, cv2.LINE_AA)
    X = evaluate([p['ft'] for p in pts], ns); P = project(cam, X, w, h)
    for p, (pu, pv) in zip(pts, P):
        u, v = pixels(p, w, mirrored)
        cv2.circle(img, (int(u), int(v)), 7, (0, 220, 0), 2)
        cv2.line(img, (int(u), int(v)), (int(pu), int(pv)), (0, 220, 255), 2)
        cv2.putText(img, p['name'], (int(u) + 8, int(v) - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 160, 0), 2)
    for p in probes:
        u, v = pixels(p, w, mirrored)
        cv2.drawMarker(img, (int(u), int(v)), (255, 160, 0), cv2.MARKER_CROSS, 18, 2)
    cv2.imwrite(str(out_path), img, [cv2.IMWRITE_JPEG_QUALITY, 88])


def viewer_cam(cam, w, h, centre_z, mirrored=False):
    """The camera for the three.js viewer: metres, model centred on (0, centre_z)."""
    R, _ = cv2.Rodrigues(np.asarray(cam[:3])); C = -R.T @ cam[3:6]
    fwd = R.T @ np.array([0, 0, 1.0]); down = R.T @ np.array([0, 1.0, 0])
    m = lambda p: [round(p[0] * FT, 3), round(p[1] * FT, 3), round((p[2] - centre_z) * FT, 3)]
    return {'pos': m(C), 'look': m(C + fwd * 100), 'up': [round(u, 4) for u in (-down)],
            'fov': round(math.degrees(2 * math.atan(h / 2 / cam[6])), 2), 'f_px': round(float(cam[6]), 1),
            'shift': [round(float(cam[7]), 4), round(float(cam[8]), 4)], 'mirrored': bool(mirrored)}

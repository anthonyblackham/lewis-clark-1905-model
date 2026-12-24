"""Interior camera solve: like camera_match.py, but point coordinates may use free per-point unknowns
(names starting with v_, e.g. the z of a nave column whose bay is not known) and interior dimensions
(COLTOP: underside of the column capitals, GZ: gallery floor, RAIL: top of the gallery rail).

data/interior_points.json: { "<photo id>": { "init": {"v_c1": 150, ...}, "points": [...] } }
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
from camera_match import project, viewer_cam, FT  # noqa: E402

ROOT = B.ROOT
PRI = {'COLTOP': (B.D['column_top'], 8.0), 'GZ': (B.D['gallery_z'], 4.0), 'RAIL': (B.D['gallery_z'] + 4.2, 5.0)}
FIX = dict(NC=B.D['nave_col_half'], FLOOR=B.FLOOR, L=B.L, RIDGE=B.RIDGE, fz=B.fz, fx=B.fx, HW=B.HW, MW=B.MW)


def run(pid, spec):
    img = cv2.imread(str(ROOT / 'viewer' / 'photos' / f'{pid}.jpg')); h, w = img.shape[:2]
    pts = [p for p in spec['points'] if not p.get('off')]
    vnames = sorted(spec.get('init', {}))
    dnames = list(PRI)
    U = np.array([p['px'] for p in pts], float)
    c0 = spec.get('cam0')   # rough camera: [x, y, z] ft and a look-at point

    def coords(vals):
        ns = dict(FIX); ns.update(vals)
        return np.array([[eval(str(c), {}, ns) for c in p['ft']] for p in pts], float)

    # initial camera from a look-at guess
    C = np.array(c0['pos'], float); T = np.array(c0['look'], float)
    f = T - C; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); d = np.cross(f, r)
    R = np.vstack([r, d, f])          # rows: camera x (right), y (down), z (forward)
    rv, _ = cv2.Rodrigues(R); tv = -R @ C
    f0 = w / 2 / math.tan(math.radians(c0.get('hfov', 70)) / 2)
    x0 = np.r_[rv.ravel(), tv, f0, 0, 0, [PRI[k][0] for k in dnames], [spec['init'][k] for k in vnames]]

    def unpack(x):
        vals = {k: v for k, v in zip(dnames, x[9:9 + len(dnames)])}
        vals.update({k: v for k, v in zip(vnames, x[9 + len(dnames):])})
        return vals

    def resid(x):
        vals = unpack(x)
        e = ((project(x[:9], coords(vals), w, h) - U) / 4.0).ravel()
        pri = [(vals[k] - PRI[k][0]) / PRI[k][1] for k in dnames] + [x[7] / 0.05, x[8] / 0.2]
        if spec.get('level'):            # verticals are vertical in the photo: camera x and z axes horizontal
            Rm, _ = cv2.Rodrigues(x[:3]); pri += [Rm[0, 1] / 0.005, Rm[2, 1] / 0.005]
        return np.r_[e, pri]

    res = least_squares(resid, x0, loss='soft_l1', f_scale=3)
    vals = unpack(res.x)
    P = project(res.x[:9], coords(vals), w, h)
    err = np.linalg.norm(P - U, axis=1)
    cam = viewer_cam(res.x, w, h); cam['shift'] = [round(float(res.x[7]), 4), round(float(res.x[8]), 4)]
    print(f'== {pid}: rms {math.sqrt((err**2).mean()):.1f} px, fov {cam["fov"]}, camera at '
          f'{[round(v, 1) for v in (np.array(cam["pos"]) / FT + [0, 0, B.L / 2])]} ft (model frame), shift {cam["shift"]}')
    for k in dnames:
        print(f'   {k:<7} {vals[k]:6.1f} ft  (prior {PRI[k][0]:.1f})')
    for k in vnames:
        print(f'   {k:<7} {vals[k]:6.1f}')
    for p, e in zip(pts, err):
        print(f'   {p["name"]:<26} {e:6.1f} px')
    # overlay: nave column axes at the plan positions, gallery edges, capitals
    for py in B.pxlist('nave_col_y_px') + [844, 3424]:
        for xs in ([-1, 1] if py not in (844, 3424) else []):
            pass
    lines = []
    zs = [B.fz(p) for p in B.pxlist('nave_col_y_px')]
    for s in (-1, 1):
        for z in zs:
            lines.append([(s * FIX['NC'], B.FLOOR, z), (s * FIX['NC'], vals['COLTOP'], z)])
        lines.append([(s * FIX['NC'], vals['GZ'], 0), (s * FIX['NC'], vals['GZ'], B.L)])
        lines.append([(s * FIX['NC'], vals['RAIL'], 0), (s * FIX['NC'], vals['RAIL'], B.L)])
        lines.append([(s * FIX['NC'], vals['COLTOP'], 0), (s * FIX['NC'], vals['COLTOP'], B.L)])
    for py in (844, 3424):
        for px in (1050, 1231):
            lines.append([(B.fx(px), B.FLOOR, B.fz(py)), (B.fx(px), vals['COLTOP'], B.fz(py))])
    for a in lines:
        uv = project(res.x[:9], a, w, h)
        if np.all(np.isfinite(uv)) and np.all(np.abs(uv) < 1e5):
            cv2.line(img, tuple(int(v) for v in uv[0]), tuple(int(v) for v in uv[1]), (40, 60, 255), 2, cv2.LINE_AA)
    for (u, v), (pu, pv), p in zip(U, P, pts):
        cv2.circle(img, (int(u), int(v)), 6, (0, 220, 0), 2)
        cv2.line(img, (int(u), int(v)), (int(pu), int(pv)), (0, 220, 255), 2)
        cv2.putText(img, p['name'], (int(u) + 7, int(v) - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 200, 0), 1)
    cv2.imwrite(str(ROOT / 'review' / f'match_{pid}.jpg'), img, [cv2.IMWRITE_JPEG_QUALITY, 88])
    return cam, vals


if __name__ == '__main__':
    spec = json.load(open(ROOT / 'data' / 'interior_points.json', encoding='utf-8'))
    cams_path = ROOT / 'viewer' / 'cams.json'
    cams = json.load(open(cams_path))
    fits = {}
    for pid, sp in spec.items():
        if len(sys.argv) > 1 and pid not in sys.argv[1:]:
            continue
        cams[pid], fits[pid] = run(pid, sp)
    json.dump(cams, open(cams_path, 'w'), indent=1)
    old = json.load(open(ROOT / 'data' / 'interior_fit.json')) if (ROOT / 'data' / 'interior_fit.json').exists() else {}
    old.update({k: {n: round(v, 2) for n, v in d.items()} for k, d in fits.items()})
    json.dump(old, open(ROOT / 'data' / 'interior_fit.json', 'w'), indent=1)

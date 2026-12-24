"""Draft the hillside walks round the Grand Stairway (author's request 2026-12-15) for the author to correct in QGIS.

Walks traced along their visible bands in the camera-matched 00922 (data/walk_picks.json) are projected onto the
pre-fair ground (combined_dem, city datum), giving plan positions; the ground plan gives which walks there are and
where they join the stair. Writes qgis/walks_draft.gpkg (layer walk_lines, the author's walks.gpkg schema) - never the
author's own walks.gpkg - and review/walks_draft_plan.png / walks_draft_photo.jpg.

    python scripts/walks_draft.py
"""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
import camfit  # noqa: E402
import camera_match as CM  # noqa: E402
import frame as F  # noqa: E402

GRADE = 21.0
SCR = Path('logs')


class Ground:
    """The pre-fair ground (combined_dem, city datum) sampled in the lakefront frame."""
    def __init__(self):
        self.dem = cv2.imread(str(ROOT.parent / 'qgis' / 'terrain' / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32)
        t = [float(v) for v in (ROOT.parent / 'qgis' / 'terrain' / 'combined_dem.tfw').read_text().split()]
        self.cell, self.e0, self.n0 = t[0], t[4], t[5]

    def __call__(self, x, z):
        e, n = F.to_world(x, z)
        c, r = (e - self.e0) / self.cell, (self.n0 - n) / self.cell
        c0, r0 = int(c), int(r); fc, fr = c - c0, r - r0
        d = self.dem
        return float((d[r0, c0] * (1 - fc) + d[r0, c0 + 1] * fc) * (1 - fr) + (d[r0 + 1, c0] * (1 - fc) + d[r0 + 1, c0 + 1] * fc) * fr)


def camera_922():
    pts = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))['P922']
    h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P922.jpg')).shape[:2]
    ph = [{'id': 'P922', 'pts': [p for p in pts['points'] if not p.get('off')], 'w': w, 'h': h, 'mirrored': False}]
    _, dims, cams = camfit.fit(ph, CM.PRIORS, CM.FIXED, CM.FREE)
    return cams[0], w, h


def ray(cam, px, w, h):
    R, _ = cv2.Rodrigues(np.asarray(cam[:3])); C = -R.T @ cam[3:6]
    d = R.T @ np.array([(px[0] - w / 2 - cam[7] * w) / cam[6], (px[1] - h / 2 - cam[8] * w) / cam[6], 1.0])
    return C, d / np.linalg.norm(d)


def drop(cam, px, w, h, ground, step=1.0, far=1500.0):
    """Where the ray through px meets the ground: (x, z, level city datum, grazing angle deg) or None."""
    C, d = ray(cam, px, w, h)
    prev = None
    t = 5.0
    while t < far:
        p = C + d * t
        gy = ground(p[0], p[2]) - GRADE
        above = p[1] - gy
        if prev is not None and above <= 0:
            t0, a0 = prev
            tt = t0 + (t - t0) * a0 / (a0 - above)
            q = C + d * tt
            slope = math.degrees(math.asin(max(-1, min(1, -d[1]))))
            return q[0], q[2], ground(q[0], q[2]), slope
        prev = (t, above)
        t += step
    return None


if __name__ == '__main__' and '--check' not in sys.argv and '--write' not in sys.argv:
    cam, w, h = camera_922()
    g = Ground()
    picks = json.load(open(ROOT / 'data' / 'walk_picks.json', encoding='utf-8'))
    for k, v in picks.items():
        if k.startswith('_'):
            continue
        out = [drop(cam, p, w, h, g) for p in v['px']]
        print(k, [(round(o[0]), round(o[1]), round(o[2], 1), round(o[3], 1)) if o else None for o in out])


def plan_to_true():
    """Thin-plate spline from the warped ground plan's (x, z) to true (x, z) through data/walk_plan.json's controls."""
    from scipy.interpolate import RBFInterpolator
    wp = json.load(open(ROOT / 'data' / 'walk_plan.json', encoding='utf-8'))
    P = np.array([c[0] for c in wp['control']], float); T = np.array([c[1] for c in wp['control']], float)
    return RBFInterpolator(P, T, kernel='thin_plate_spline', smoothing=1.0), wp


def drafted():
    """The walks as dense 3D polylines in the lakefront frame: [(name, meta, [(x, level city datum, z)])]."""
    f, wp = plan_to_true()
    g = Ground()
    out = []
    for name, v in wp['walks'].items():
        P = np.array(v['plan'], float)
        dense = []
        for a, b in zip(P[:-1], P[1:]):
            n = max(2, int(np.linalg.norm(b - a) / 4))
            dense += [a + (b - a) * t for t in np.linspace(0, 1, n, endpoint=False)]
        dense.append(P[-1])
        T = f(np.array(dense))
        out.append((name, v, [(x, g(x, z), z) for x, z in T]))
    return out


def check_photo(walks, path):
    cam, w, h = camera_922()
    img = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P922.jpg'))
    cols = [(0, 0, 255), (0, 160, 255), (0, 220, 0), (255, 0, 0), (255, 0, 255), (0, 255, 255), (255, 255, 0),
            (128, 0, 255), (0, 128, 128), (200, 100, 0)]
    for k, (name, v, pts) in enumerate(walks):
        X = np.array([(x, y - GRADE, z) for x, y, z in pts])
        uv = camfit.project(cam, X, w, h)
        c = cols[k % len(cols)]
        for a, b in zip(uv[:-1], uv[1:]):
            if np.all(np.abs([*a, *b]) < 5000):
                cv2.line(img, tuple(int(t) for t in a), tuple(int(t) for t in b), c, 2, cv2.LINE_AA)
        mid = uv[len(uv) // 2]
        if 0 < mid[0] < w and 0 < mid[1] < h:
            cv2.putText(img, name[:22], (int(mid[0]), int(mid[1]) - 6), 0, 0.42, c, 1, cv2.LINE_AA)
    cv2.imwrite(str(path), img, [cv2.IMWRITE_JPEG_QUALITY, 90])


def check_plan(walks, path):
    import plan_frame as PF
    X, Z0, Z1, ppf = 380.0, -60.0, 620.0, 1.4
    img = PF.warp('sanborn1', X, Z0, Z1, ppf)
    to = lambda x, z: (int((X - x) * ppf), int((Z1 - z) * ppf))
    import stairway as ST
    for kind, z0, z1, y0, y1 in ST.layout():
        cv2.rectangle(img, to(ST.W_U / 2, z0), to(-ST.W_U / 2, z1), (90, 90, 90), 1)
    cv2.rectangle(img, to(ST.W_L / 2, ST.Z_L0), to(-ST.W_L / 2, ST.Z_L1), (90, 90, 90), 1)
    cv2.circle(img, to(0, ST.Z_VC), int(ST.R_VP * ppf), (90, 90, 90), 1)
    for name, v, pts in walks:
        P = np.array([to(x, z) for x, y, z in pts], np.int32)
        cv2.polylines(img, [P], False, (0, 120, 0) if v['kind'] == 'walk' else (0, 60, 160), max(2, int(v['width'] * ppf)), cv2.LINE_AA)
        x, y, z = pts[len(pts) // 2]
        cv2.putText(img, f"{name[:26]}", to(x + 5, z + 6), 0, 0.38, (0, 0, 0), 1, cv2.LINE_AA)
    cv2.imwrite(str(path), img)


if __name__ == '__main__' and '--check' in sys.argv:
    W = drafted()
    for name, v, pts in W:
        print(f"{name:<36} {pts[0][1]:5.1f} -> {pts[-1][1]:5.1f}")
    check_photo(W, ROOT / 'review' / 'walks_draft_photo.jpg')
    check_plan(W, ROOT / 'review' / 'walks_draft_plan.png')


def write(walks, path):
    """qgis/walks_draft.gpkg, layer walk_lines, in the author's walks.gpkg schema (EPSG:2913)."""
    from pyogrio.raw import write as wr
    from shapely.geometry import LineString
    from shapely import to_wkb
    geoms, cols = [], {k: [] for k in ('name', 'kind', 'width_ft', 'elev_from_ft', 'elev_to_ft', 'surface', 'elev_ft',
                                       'source', 'confidence', 'note')}
    for name, v, pts in walks:
        line = LineString([F.to_world(x, z) for x, y, z in pts]).simplify(1.0)
        geoms.append(to_wkb(line))
        ef = v.get('elev_from') if v.get('elev_from') is not None else round(pts[0][1], 1)
        et = v.get('elev_to') if v.get('elev_to') is not None else round(pts[-1][1], 1)
        cols['name'].append(name); cols['kind'].append(v['kind']); cols['width_ft'].append(float(v['width']))
        cols['elev_from_ft'].append(float(ef)); cols['elev_to_ft'].append(float(et))
        cols['surface'].append('gravel'); cols['elev_ft'].append(np.nan)
        cols['source'].append('DRAFT (Claude 2026-12-15): Official Ground Plan rubber-sheeted onto the camera-matched stair, '
                              'Sanborn Gray Blvd and the building models (lakefront-model/data/walk_plan.json)')
        cols['confidence'].append(v['confidence'])
        cols['note'].append(f"joins: {v['joins']}. Check vs 00922: {v['check']}. Levels: stair joins as fitted, "
                            f"other ends from the pre-fair DEM (the 1905 grading may differ). Width guessed.")
    fields = list(cols)
    arrays = [np.array(cols[k], dtype=object) if isinstance(cols[k][0], str) else np.array(cols[k], float) for k in fields]
    wr(str(path), np.array(geoms, dtype=object), arrays, fields, layer='walk_lines', driver='GPKG',
       geometry_type='LineString', crs='EPSG:2913')


if __name__ == '__main__' and '--write' in sys.argv:
    out = ROOT.parent / 'qgis' / 'walks_draft.gpkg'
    assert out.name != 'walks.gpkg'
    if out.exists():
        out.unlink()                       # the draft is this script's own output; the author's walks.gpkg is never touched
    W = drafted()
    write(W, out)
    check_photo(W, ROOT / 'review' / 'walks_draft_photo.jpg')
    check_plan(W, ROOT / 'review' / 'walks_draft_plan.png')
    print('wrote', out, len(W), 'walks')

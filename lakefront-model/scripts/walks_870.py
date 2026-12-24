"""Redraw of the hillside walks from the author's four lines on 00870 (2026-12-15): walks_draft_v2.gpkg.

Seen from the island 00870 looks nearly level across the lake, so a line's image row gives its height well and its
distance up the slope poorly. Each point's ray is dropped onto the ground; the ground is the pre-fair DEM corrected
so that each line crosses the stair at the landing the author named (the 1905 grading near the stair).
    python scripts/walks_870.py
"""
import json, math, sys
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit')); sys.path.insert(0, str(ROOT / 'scripts'))
import camfit, camera_match as CM, frame as F, stairway as S  # noqa: E402
import walks_draft as WD  # noqa: E402

SK = ROOT / 'data' / 'ref' / '870_user_walk_sketch_2026-12-15.webp'


def register():
    """Homography from the sketch's pixels to viewer/photos/P870.jpg's (SIFT on the photo, red masked out)."""
    im = cv2.imread(str(SK)); ref = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P870.jpg'), 0)
    b, g, r = [im[:, :, i].astype(int) for i in range(3)]
    red = (r > 150) & (g < 90) & (b < 90)
    q = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); q[red] = int(np.median(q))
    s = cv2.SIFT_create(4000)
    k1, d1 = s.detectAndCompute(q, None); k2, d2 = s.detectAndCompute(ref, None)
    good = [a for a, c in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * c.distance]
    H, _ = cv2.findHomography(np.float32([k1[a.queryIdx].pt for a in good]), np.float32([k2[a.trainIdx].pt for a in good]), cv2.RANSAC, 3.0)
    return H, red


def snap(guide, red, tol=9):
    """Dense line along the guide, each sample moved to the nearest red pixel's centre across the line."""
    G = np.array(guide, float); out = []
    for a, b in zip(G[:-1], G[1:]):
        L = np.linalg.norm(b - a); t = (b - a) / L; n = np.array([-t[1], t[0]])
        for s in np.arange(0, L, 3.0):
            p = a + t * s
            hits = [k for k in range(-tol, tol + 1) if red[int(round((p + n * k)[1])), int(round((p + n * k)[0]))]]
            out.append(p + n * np.mean(hits) if hits else p)
    out.append(G[-1])
    P = np.array(out)
    return cv2.GaussianBlur(P.reshape(-1, 1, 2), (1, 9), 0).reshape(-1, 2) if len(P) > 9 else P


def camera_870():
    pts = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))['_P870']
    h, w = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P870.jpg')).shape[:2]
    c, _ = CM.fit_870(pts, w, h)
    return c, w, h


class Graded(WD.Ground):
    """The DEM plus a smooth correction (Gaussian bumps along the axis) found from the stair crossings."""
    corr = []                                       # (z, dy, sigma)

    def __call__(self, x, z):
        return super().__call__(x, z) + sum(dy * math.exp(-((z - zc) ** 2) / (2 * s * s)) for zc, dy, s in self.corr)


def main():
    H, red = register()
    cam, w, h = camera_870()
    d = json.load(open(ROOT / 'data' / 'walk_sketch_870.json', encoding='utf-8'))
    g = Graded()
    px = {k: cv2.perspectiveTransform(snap(v['guide'], red).reshape(-1, 1, 2).astype(np.float32), H).reshape(-1, 2)
          for k, v in d['lines'].items()}
    # where each named line crosses the stair's centre line, and at what height its ray passes there
    def at_axis(name):
        P = px[name]; best = None
        for p in P:
            C, r = WD.ray(cam, p, w, h)
            t = -C[0] / r[0]
            q = C + r * t
            if best is None or abs(p[0] - best[0][0]) > 0 and abs(q[0]) < 1e-6:
                pass
        # pick the sample whose ray crosses x=0 nearest the stair (the image column of the axis)
        ax = camfit.project(cam, np.array([[0, 30, 300.0]]), w, h)[0][0]
        i = int(np.argmin(np.abs(P[:, 0] - ax)))
        return P[i]
    print('stair crossings (ray at the expected z -> height; expected level):')
    for name, z0, z1 in (('walk across the round landing', S.layout()[3][1], S.layout()[3][2]),
                         ('walk across the platform', S.layout()[1][1], S.layout()[1][2]),
                         ('cross road', S.Z_VC, S.Z_U0), ('Gray Boulevard (check only)', 140, 178)):
        p = at_axis(name); C, r = WD.ray(cam, p, w, h)
        hs = [(C + r * ((z - C[2]) / r[2]))[1] + WD.GRADE for z in (z0, z1)]
        print(f"  {name:<32} z {z0:.0f}-{z1:.0f}: ray at {hs[0]:.1f}-{hs[1]:.1f}  (level {d['lines'][name]['level']}); DEM {g(0, (z0 + z1) / 2):.1f}")
    return H, cam, w, h, px, d, g


if __name__ == '__main__' and '--v2' not in sys.argv:
    main()


class Slope:
    """The 1905 slope, smooth: at each x, straight from Gray Boulevard (the author's trace, its level from the DEM there,
    40 at the stair) up to the top of the slope (z 430, a little behind the stair's top landing) at the terrace's level
    (the Agricultural side lower, the Foreign Exhibits side higher, as their building grades 82.9 / 94.5)."""
    Z_TOP = 430.0

    def __init__(self):
        from pyogrio.raw import read
        from shapely import from_wkb
        meta, _, geom, fields = read(str(ROOT.parent / 'qgis' / 'walks.gpkg'), layer='walk_lines')
        c = [F.to_local(*p[:2]) for p in from_wkb(geom[list(fields[0]).index('Gray Boulevard')]).coords]
        c = sorted(c)
        dem = WD.Ground()
        self.gx = np.array([p[0] for p in c]); self.gz = np.array([p[1] for p in c])
        gy = []
        for x, z in c:
            try:
                v = dem(x, z)
            except IndexError:
                v = -9999
            gy.append(v if v > 0 else np.nan)
        gy = np.array(gy); gy[np.isnan(gy)] = np.interp(self.gx[np.isnan(gy)], self.gx[~np.isnan(gy)], gy[~np.isnan(gy)])
        gy += 40.0 - np.interp(0, self.gx, gy)          # 40 where it crosses the stair
        self.gy = gy

    def top(self, x):
        return float(np.interp(x, [-300, -100, 0, 100, 300], [93, 88, 85.5, 84, 83]))

    def __call__(self, x, z):
        zg, yg = np.interp(x, self.gx, self.gz), np.interp(x, self.gx, self.gy)
        f = (z - zg) / (self.Z_TOP - zg)
        return yg + (self.top(x) - yg) * min(f, 1.0) if f > 0 else yg + f * 0.0 + (z - zg) * 0.12


def hit(cam, p, w, h, ground, z0=0.0, z1=700.0):
    """Where the ray through p meets the ground between z0 and z1: (x, z, level) or None."""
    C, r = WD.ray(cam, p, w, h)
    ts = np.linspace((z0 - C[2]) / r[2], (z1 - C[2]) / r[2], 700)
    prev = None
    for t in ts:
        q = C + r * t
        a = q[1] + WD.GRADE - ground(q[0], q[2])
        if prev is not None and a <= 0 < prev[1]:
            tt = prev[0] + (t - prev[0]) * prev[1] / (prev[1] - a)
            q = C + r * tt
            return q[0], q[2], q[1] + WD.GRADE
        prev = (t, a)
    return None


def plan_true(X=450.0, Z0=60.0, Z1=600.0, ppf=2.0):
    """The ground plan rubber-sheeted onto true positions (inverse of walks_draft.plan_to_true), +x on the left."""
    from scipy.interpolate import RBFInterpolator
    import plan_frame as PF
    wp = json.load(open(ROOT / 'data' / 'walk_plan.json', encoding='utf-8'))
    P = np.array([c[0] for c in wp['control']], float); T = np.array([c[1] for c in wp['control']], float)
    inv = RBFInterpolator(T, P, kernel='thin_plate_spline', smoothing=1.0)
    PX, PZ0, PZ1, pp = 520.0, -80.0, 720.0, 3.0
    src = PF.warp.__wrapped__(PX, PZ0, PZ1, pp) if hasattr(PF.warp, '__wrapped__') else None
    img = cv2.imread(str(ROOT / 'data' / 'clips' / 'groundplan.png'))
    a, d_, b, e, c, f = [float(v) for v in (ROOT / 'data' / 'clips' / 'groundplan.pgw').read_text().split()]
    W_, H_ = int(2 * X * ppf), int((Z1 - Z0) * ppf)
    u, v = np.meshgrid(np.arange(W_), np.arange(H_))
    tx, tz = X - u / ppf, Z1 - v / ppf
    pl = inv(np.c_[tx.ravel(), tz.ravel()])
    gx, gz = pl[:, 0], pl[:, 1] + F.ZB
    E = F.GO[0] + gx * F.C + gz * F.S; N = F.GO[1] + gx * F.S - gz * F.C
    det = a * e - b * d_
    col = (e * (E - c) - b * (N - f)) / det; row = (-d_ * (E - c) + a * (N - f)) / det
    out = cv2.remap(img, col.reshape(H_, W_).astype(np.float32), row.reshape(H_, W_).astype(np.float32), cv2.INTER_LINEAR,
                    borderValue=(255, 255, 255))
    to = lambda x, z: (int((X - x) * ppf), int((Z1 - z) * ppf))
    return out, to


# ---- the redraw (v2) --------------------------------------------------------------------------------------------
# A plain camera for the sketch, in its own pixels: on the axis 1382 ft out in the lake (00870's fit), the stair's
# axis at column AX, F px per radian. Its bearings put both ends of the author's sketched Gray Boulevard on their GIS
# trace of it, and the Agricultural Building's far corner and the Foreign Exhibits' NW tower within ~1-2%; the full
# pinhole fit's lens shift (0.47) bends them. Rows give heights, calibrated on the three stair crossings.
CZ, AX, F_SK = -1382.0, 1250.0, 4060.0
CROSS = {'walk across the round landing': (333.0, 67.0), 'walk across the platform': (291.0, 58.0), 'cross road': (244.0, 48.0)}


def sketch_lines():
    d = json.load(open(ROOT / 'data' / 'walk_sketch_870.json', encoding='utf-8'))
    _, red = register()
    return {k: snap(v['guide'], red) for k, v in d['lines'].items()}, d


def row_model(L):
    """height = yc + (r0 - row) / F * D  fitted on the stair crossings; returns (yc, r0)."""
    A, b = [], []
    for k, (z, y) in CROSS.items():
        P = L[k]; row = P[np.argmin(np.abs(P[:, 0] - AX)), 1]
        D = z - CZ
        A.append([1.0, D / F_SK]); b.append(y + row * D / F_SK)
    (yc, r0), *_ = np.linalg.lstsq(np.array(A), np.array(b), rcond=None)
    return yc, r0


class Terraced(Slope):
    """Slope with the stair's own rise shape: height fraction vs fraction of the way from Gray Boulevard to the top
    (z 430), taken from the axis (Gray 40 at z 170, the cross road 48 at 244, platform 58 at 291, round landing 67 at
    333, terrace 85.5 at 430) and used at every x."""
    def __init__(self):
        super().__init__()
        zg = float(np.interp(0, self.gx, self.gz))
        zs = np.array([zg, 244, 291, 333, self.Z_TOP]); ys = np.array([40, 48, 58, 67, 85.5])
        self.fz = (zs - zg) / (self.Z_TOP - zg); self.fy = (ys - 40) / (85.5 - 40)

    def __call__(self, x, z):
        zg, yg = np.interp(x, self.gx, self.gz), np.interp(x, self.gx, self.gy)
        f = (z - zg) / (self.Z_TOP - zg)
        if f <= 0:
            return yg + (z - zg) * 0.12
        return yg + (self.top(x) - yg) * float(np.interp(min(f, 1.0), self.fz, self.fy)) + max(0.0, z - self.Z_TOP) * 0.0


def place(P, yc, r0, ground, bias=None):
    """Each sketch point -> (x, z, level) on the ground along its bearing. bias(sx) adds px to the row (up = +)."""
    out = []
    for sx, row in P:
        if bias is not None:
            row = row - bias(sx)
        th = (AX - sx) / F_SK
        zs = np.linspace(-100, 700, 1601)
        D = zs - CZ
        hr = yc + (r0 - row) / F_SK * D
        hg = np.array([ground(th * d, z) for d, z in zip(D, zs)])
        a = hr - hg
        i = np.where((a[:-1] > 0) & (a[1:] <= 0))[0]
        if len(i) == 0:
            out.append(None); continue
        i = i[0]; t = a[i] / (a[i] - a[i + 1]); z = zs[i] + (zs[i + 1] - zs[i]) * t
        out.append((th * (z - CZ), z, yc + (r0 - row) / F_SK * (z - CZ)))
    return out


META = {
    'walk across the round landing': dict(kind='walk', width=10, conf='medium',
        joins='crosses the stair at the round landing (67); NE end climbs to the terrace by the Agricultural Building, SW end hairpins back into the platform walk'),
    'walk across the platform': dict(kind='walk', width=10, conf='medium',
        joins='crosses the stair at the platform (58); NE end curves up into the round-landing walk, SW end hairpins up into it'),
    'cross road': dict(kind='road', width=20, conf='medium',
        joins="crosses the stair behind the viewpoint (48); NE end climbs to the terrace beyond the Agricultural Building, SW half runs down to Gray Boulevard (the plan's Tonquin?)"),
    'link (diagonal)': dict(kind='walk', width=8, conf='low', joins='short link from the round-landing walk down to the cross road, NE side'),
}


def redraw():
    L, d = sketch_lines(); yc, r0 = row_model(L); T = Terraced()
    from shapely.geometry import LineString
    from pyogrio.raw import read
    from shapely import from_wkb
    meta, _, geom, fields = read(str(ROOT.parent / 'qgis' / 'walks.gpkg'), layer='walk_lines')
    gray = LineString([F.to_local(*p[:2]) for p in from_wkb(geom[list(fields[0]).index('Gray Boulevard')]).coords])
    out = []
    for k, m in META.items():
        # the sketched Gray reads low on the SW (its 00870 height falls 4-6 ft under the author's trace's level there),
        # and the cross road's SW half runs into it: raise that half by the same, nothing at the stair, ~5 ft where they meet
        bias = (lambda sx: max(0.0, min(1.0, (sx - AX) / 500.0)) * 5.0 * F_SK / 1650.0) if k == 'cross road' else None
        R = place(L[k][::2], yc, r0, T, bias)
        pts = []
        for r, (sx, row) in zip(R, L[k][::2]):
            if r is None:                               # above the slope's top: on the terrace's edge
                th = (AX - sx) / F_SK; z = Slope.Z_TOP
                r = (th * (z - CZ), z, T(th * (z - CZ), z))
            pts.append(r)
        P = np.array(pts)
        P[:, :2] = cv2.GaussianBlur(P[:, :2].reshape(-1, 1, 2).astype(np.float64), (1, 7), 0).reshape(-1, 2) if len(P) > 7 else P[:, :2]
        line = LineString(P[:, :2])
        if k == 'cross road':                           # its SW end stops on Gray Boulevard (the author's trace)
            hit_ = line.intersection(gray)
            if not hit_.is_empty:
                hp = hit_ if hit_.geom_type == 'Point' else min(hit_.geoms, key=lambda g: g.x)
                keep = [i for i in range(len(P)) if not (P[i, 0] < hp.x)]
                P = np.vstack([P[keep], [[hp.x, hp.y, float(np.interp(hp.x, T.gx, T.gy))]]])
        out.append((k, m, P))
    return out


def write_v2(walks, path):
    from pyogrio.raw import write as wr
    from shapely.geometry import LineString
    from shapely import to_wkb
    cols = {k: [] for k in ('name', 'kind', 'width_ft', 'elev_from_ft', 'elev_to_ft', 'surface', 'elev_ft', 'source', 'confidence', 'note')}
    geoms = []
    for name, m, P in walks:
        geoms.append(to_wkb(LineString([F.to_world(x, z) for x, z, y in P]).simplify(1.0)))
        lv = P[:, 2]
        cols['name'].append(name); cols['kind'].append(m['kind']); cols['width_ft'].append(float(m['width']))
        cols['elev_from_ft'].append(round(float(lv[0]), 1)); cols['elev_to_ft'].append(round(float(lv[-1]), 1))
        cols['surface'].append('gravel'); cols['elev_ft'].append(np.nan)
        cols['source'].append("DRAFT v2 (Claude 2026-12-15): the author's lines on 00870, placed on the slope by bearing and height "
                              '(lakefront-model/scripts/walks_870.py)')
        cols['confidence'].append(m['conf'])
        cols['note'].append(f"{m['joins']}. Level {lv.min():.0f}-{lv.max():.0f} ft along it. Up-slope position assumes a smooth "
                            "slope from your Gray Boulevard to the terrace edge at z 430 with the stair's rise; +-20 ft. Width guessed.")
    f = list(cols)
    arr = [np.array(cols[k], dtype=object) if isinstance(cols[k][0], str) else np.array(cols[k], float) for k in f]
    wr(str(path), np.array(geoms, dtype=object), arr, f, layer='walk_lines', driver='GPKG', geometry_type='LineString', crs='EPSG:2913')


def check_v2(walks):
    from pyogrio.raw import read
    from shapely import from_wkb
    img, to = plan_true(X=470, Z0=60, Z1=600, ppf=2.0)
    img = cv2.addWeighted(img, 0.55, np.full_like(img, 255), 0.45, 0)
    for zz in range(100, 601, 50):
        cv2.line(img, to(470, zz), to(-470, zz), (200, 120, 120), 1); cv2.putText(img, f'z{zz}', to(468, zz + 2), 0, 0.45, (160, 60, 60), 1)
    for xx in range(-450, 451, 50):
        cv2.line(img, to(xx, 60), to(xx, 600), (120, 120, 200), 1); cv2.putText(img, f'x{xx}', to(xx - 2, 598), 0, 0.45, (60, 60, 160), 1)
    _, _, geom, _ = read(str(ROOT.parent / 'qgis' / 'lakefront_stair_footprint.gpkg'), layer='stair_parts')
    for g in geom:
        g = from_wkb(g)
        for p in getattr(g, 'geoms', [g]):
            cv2.polylines(img, [np.array([to(*F.to_local(*c[:2])) for c in p.exterior.coords], np.int32)], True, (0, 0, 0), 1)
    _, _, geom, _ = read(str(ROOT.parent / 'qgis' / 'walks.gpkg'), layer='walk_lines')
    for g in geom:
        cv2.polylines(img, [np.array([to(*F.to_local(*c[:2])) for c in from_wkb(g).coords], np.int32)], False, (0, 150, 0), 3)
    cols = {'walk across the round landing': (200, 0, 200), 'walk across the platform': (0, 120, 255), 'cross road': (0, 0, 220), 'link (diagonal)': (200, 120, 0)}
    for name, m, P in walks:
        cv2.polylines(img, [np.array([to(x, z) for x, z, y in P], np.int32)], False, cols[name], 3, cv2.LINE_AA)
        for i in range(0, len(P), max(1, len(P) // 6)):
            x, z, y = P[i]; cv2.putText(img, f'{y:.0f}', to(x, z + 4), 0, 0.42, cols[name], 1, cv2.LINE_AA)
    cv2.imwrite(str(ROOT / 'review' / 'walks_v2_plan.png'), img)
    cam, w, h = WD.camera_922()
    ph = cv2.imread(str(ROOT / 'viewer' / 'photos' / 'P922.jpg'))
    for name, m, P in walks:
        uv = camfit.project(cam, np.c_[P[:, 0], P[:, 2] - WD.GRADE, P[:, 1]], w, h)
        ok = (P[:, 1] > 5)
        for a, b, o in zip(uv[:-1], uv[1:], ok[1:]):
            if o and np.all(np.abs([*a, *b]) < 4000):
                cv2.line(ph, tuple(int(t) for t in a), tuple(int(t) for t in b), cols[name], 2, cv2.LINE_AA)
    cv2.imwrite(str(ROOT / 'review' / 'walks_v2_922.jpg'), ph, [cv2.IMWRITE_JPEG_QUALITY, 90])


if __name__ == '__main__' and '--v2' in sys.argv:
    out = ROOT.parent / 'qgis' / 'walks_draft_v2.gpkg'
    assert out.name not in ('walks.gpkg', 'walks_draft.gpkg')
    if out.exists():
        out.unlink()                                    # this script's own output
    Wv = redraw()
    write_v2(Wv, out)
    check_v2(Wv)
    for name, m, P in Wv:
        print(f"{name:<32} {len(P):4d} pts  x {P[:,0].max():5.0f} .. {P[:,0].min():5.0f}  level {P[0,2]:.1f} -> {P[-1,2]:.1f}")
    print('wrote', out)

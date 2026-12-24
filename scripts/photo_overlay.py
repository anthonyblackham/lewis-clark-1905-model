"""Photo overlay check: solve a photo's camera from picked points, then draw the fair's walks (and the buildings
round them) into the photo, so the traced walks can be checked against what the photographer saw.

World frame: EPSG:2913 feet (E, N) and the city datum (ft) for height, as the terrain and every placement.json use.

walks-model/data/photo_cams.json
  { "<photo id>": { "file": "sources/...jpg",            # relative to lewis-clark-1905/
                    "lens": "pinhole" | "cyl",           # cyl = swing-lens panorama (azimuth across, tan up)
                    "guess": {"E":.., "N":.., "Z":.., "yaw":.., "pitch":.., "roll":.., "f":..},   # f in px of 'file'
                    "points": [ {"name":.., "px":[u, v], "at": [E, N, Z]}              # u, v in px of 'file'
                                | {"name":.., "px":[u, v], "model": "oriental-model", "near": [E, N, Z]} ],
                    "free": ["E","N","Z","yaw","pitch","roll","f"] } }
  A "model" point snaps "near" to the closest vertex of that finished model's GLB (so a tower top is the model's
  own tower top). yaw = view bearing (deg clockwise from grid north), pitch up +, roll clockwise +.

python scripts/photo_overlay.py <photo id> [--guess]   (--guess: draw with the guess, no solve)
Writes walks-model/review/overlay_<id>.jpg and prints each point's residual (px).
"""
import json
import math
import struct
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares
from shapely.geometry import LineString

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
DATA = ROOT / 'walks-model' / 'data' / 'photo_cams.json'
REVIEW = ROOT / 'walks-model' / 'review'
MODELS = ['agricultural', 'california', 'entrance', 'foreign', 'forestry', 'government', 'lakefront', 'machinery',
          'manufactures', 'mining', 'oregon', 'oriental', 'sunken-gardens', 'washington', 'water-tower']
COL = {'walk': (60, 200, 255), 'path': (60, 255, 140), 'road': (255, 170, 60), 'stairway': (255, 80, 255),
       'draft': (80, 80, 255)}


# ---------------------------------------------------------------- scene
def glb_points(path):
    b = Path(path).read_bytes()
    n = struct.unpack_from('<I', b, 12)[0]
    js = json.loads(b[20:20 + n]); bin_ = b[20 + n + 8:]
    out = []
    for mesh in js['meshes']:
        for prim in mesh['primitives']:
            acc = js['accessors'][prim['attributes']['POSITION']]
            bv = js['bufferViews'][acc['bufferView']]
            a = np.frombuffer(bin_, np.float32, acc['count'] * 3, bv.get('byteOffset', 0) + acc.get('byteOffset', 0))
            out.append(a.reshape(-1, 3))
    return np.vstack(out)


def placed(model):
    """A finished model's vertices in world (E, N, Z city datum), as the fair viewer places them."""
    d = ROOT / f'{model}-model' / 'out'
    pl = json.load(open(d / 'placement.json'))
    glb = next(p for p in d.glob('*.glb'))
    P = glb_points(glb).astype(float)
    th = math.radians(pl['rotation_ccw_deg'])
    px, py = P[:, 0] / 0.3048, -P[:, 2] / 0.3048
    e = pl['origin_e'] + px * math.cos(th) - py * math.sin(th)
    n = pl['origin_n'] + px * math.sin(th) + py * math.cos(th)
    return np.c_[e, n, pl['grade_ft'] + P[:, 1] / 0.3048]


def walk_edges():
    """[(kind, Nx3 left edge, Nx3 right edge)] draped on the graded ground, as build_walks draws them."""
    import build_walks as BW
    gy = BW.ground()
    out = []
    for name, kind, w, line, mat, src in BW.lines():
        n = max(2, int(line.length / 6.0) + 1)
        P = np.array([line.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)])
        d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        nv = np.c_[-d[:, 1], d[:, 0]] * (w / 2)
        edges = []
        for A in (P + nv, P - nv):
            z = np.array([gy(*p) for p in A])
            edges.append(np.c_[A, z + 0.5])
        out.append(('draft' if mat == 'walk_draft' else kind, name, edges))
    return out


def footprints():
    """Fair structures standing 1905-08-01 from the common base: (name, ring Nx2, ground, top)."""
    from pyogrio.raw import read
    from shapely import from_wkb
    import build_walks as BW
    gy = BW.ground()
    meta, _, g, f = read(str(ROOT / 'layers' / 'base.gpkg'), layer='structures')
    nm = list(meta['fields']); out = []
    for i, x in enumerate(g):
        r = {k: f[j][i] for j, k in enumerate(nm)}
        if not r['in_fair'] or r['kind'] == 'bridge':
            continue
        if not (str(r['date_from'] or '0') <= '1905-08-01' <= str(r['date_to'] or '9')):
            continue
        geom = from_wkb(x)
        for poly in getattr(geom, 'geoms', [geom]):
            ring = np.array(poly.exterior.coords)[:, :2]
            g0 = gy(*poly.representative_point().coords[0])
            if not np.isfinite(g0):
                continue
            h = r['eave_ft'] if r['eave_ft'] and np.isfinite(r['eave_ft']) else 20.0
            out.append((r['name'] or r['id'], ring, g0, g0 + h))
    return out


# ---------------------------------------------------------------- camera
KEYS = ['E', 'N', 'Z', 'yaw', 'pitch', 'roll', 'f']


def rot(yaw, pitch, roll):
    """Rows = camera right, up, forward in world (E, N, Z)."""
    y, p, r = map(math.radians, (yaw, pitch, roll))
    fwd = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
    right0 = np.array([math.cos(y), -math.sin(y), 0.0])
    up0 = np.cross(right0, fwd)
    right = right0 * math.cos(r) - up0 * math.sin(r)
    up = up0 * math.cos(r) + right0 * math.sin(r)
    return np.array([right, up, fwd])


def project(c, X, w, h, lens='pinhole'):
    R = rot(c['yaw'], c['pitch'], c['roll'])
    q = (np.asarray(X, float) - [c['E'], c['N'], c['Z']]) @ R.T     # (right, up, fwd)
    cx, cy = w / 2 + c.get('dx', 0.0), h / 2 + c.get('dy', 0.0)
    if lens == 'cyl':
        az = np.arctan2(q[:, 0], q[:, 2]); hz = np.hypot(q[:, 0], q[:, 2])
        u = cx + c['f'] * az; v = cy - c['f'] * q[:, 1] / hz
        ok = hz > 1
    else:
        ok = q[:, 2] > 1
        z = np.where(ok, q[:, 2], 1)
        u = cx + c['f'] * q[:, 0] / z; v = cy - c['f'] * q[:, 1] / z
    return np.c_[u, v], ok


def snap(pt, cache):
    if 'at' in pt:
        return np.array(pt['at'], float)
    if pt['model'] not in cache:
        cache[pt['model']] = placed(pt['model'].replace('-model', ''))
    V = cache[pt['model']]
    near = np.array(pt['near'], float)
    return V[np.argmin(np.linalg.norm(V - near, axis=1))]


def pnp_guess(X, U, w, h):
    """A starting camera from OpenCV's PnP (pinhole), tried over a few focal lengths."""
    o = X.mean(0); best = None
    for f0 in (0.7 * w, 1.0 * w, 1.4 * w, 2.0 * w, 3.0 * w):
        K = np.array([[f0, 0, w / 2], [0, f0, h / 2], [0, 0, 1]])
        ok, rv, tv = cv2.solvePnP(X - o, U, K, None, flags=cv2.SOLVEPNP_SQPNP)
        if not ok:
            continue
        e = np.linalg.norm(cv2.projectPoints(X - o, rv, tv, K, None)[0].reshape(-1, 2) - U, axis=1).mean()
        if best is None or e < best[0]:
            best = (e, f0, rv, tv)
    e, f0, rv, tv = best
    R = cv2.Rodrigues(rv)[0]; C = (-R.T @ tv).ravel() + o
    fwd, right = R[2], R[0]
    yaw = math.degrees(math.atan2(fwd[0], fwd[1])); pitch = math.degrees(math.asin(fwd[2]))
    y = math.radians(yaw); right0 = np.array([math.cos(y), -math.sin(y), 0.0]); up0 = np.cross(right0, fwd)
    roll = math.degrees(math.atan2(-right @ up0, right @ right0))
    print(f'  PnP start: mean error {e:.1f} px, f {f0:.0f}')
    return {'E': C[0], 'N': C[1], 'Z': C[2], 'yaw': yaw, 'pitch': pitch, 'roll': roll, 'f': f0}


def solve(spec, w, h, cache):
    if 'guess' not in spec:
        X = np.array([snap(p, cache) for p in spec['points']]); U = np.array([p['px'] for p in spec['points']], float)
        spec['guess'] = pnp_guess(X, U, w, h)
    c = dict(spec['guess'])
    free = spec.get('free', KEYS)
    pts = spec['points']
    X = np.array([snap(p, cache) for p in pts]); U = np.array([p['px'] for p in pts], float)

    def res(v):
        cc = dict(c); cc.update(zip(free, v))
        uv, ok = project(cc, X, w, h, spec.get('lens', 'pinhole'))
        return np.where(ok[:, None], uv - U, 1e4).ravel()
    r = least_squares(res, [c.get(k, 0.0) for k in free], loss='soft_l1', f_scale=6)
    c.update(zip(free, r.x))
    e = res(r.x).reshape(-1, 2)
    return c, X, U, e


# ---------------------------------------------------------------- draw
class Occluder:
    """Is a world point hidden behind a building (its footprint prism, ground to eave/top) from the camera?"""
    def __init__(self, fps, cam):
        from shapely.geometry import Polygon
        from shapely.strtree import STRtree
        self.polys = [Polygon(r).buffer(-1.5) for _, r, _, _ in fps]
        self.top = [tp for _, _, _, tp in fps]
        self.tree = STRtree(self.polys); self.cam = np.array([cam['E'], cam['N'], cam['Z']])

    def hidden(self, X):
        from shapely.geometry import LineString
        C = self.cam; out = np.zeros(len(X), bool)
        for i, p in enumerate(X):
            seg = LineString([C[:2], p[:2]]); L = seg.length
            if L < 1:
                continue
            for j in self.tree.query(seg, predicate='intersects'):
                pg = self.polys[j]
                if pg.contains(seg.interpolate(L - 0.5)):      # the point itself stands inside this building
                    continue
                g = seg.intersection(pg)
                for part in getattr(g, 'geoms', [g]):
                    for q in part.coords:
                        tq = seg.project(__import__('shapely').geometry.Point(q)) / L
                        if C[2] + (p[2] - C[2]) * tq < self.top[j]:
                            out[i] = True; break
                    if out[i]:
                        break
                if out[i]:
                    break
        return out


def draw(spec, c, w, h, img, pts=None):
    lens = spec.get('lens', 'pinhole')
    over = img.copy()
    t = max(1, round(w / 1600))
    fps = footprints()
    occ = Occluder(fps, c)

    def poly(X, col, th, test=False):
        uv, ok = project(c, X, w, h, lens)
        if test:
            ok = ok & ~occ.hidden(X)
        for i in range(len(uv) - 1):
            if ok[i] and ok[i + 1] and abs(uv[i, 0] - uv[i + 1, 0]) < w / 2:
                cv2.line(over, tuple(np.int32(uv[i])), tuple(np.int32(uv[i + 1])), col, th, cv2.LINE_AA)
    for name, ring, g0, top in fps:
        if np.hypot(ring[0, 0] - c['E'], ring[0, 1] - c['N']) > 3500:
            continue
        poly(np.c_[ring, np.full(len(ring), g0)], (150, 150, 150), t)
        poly(np.c_[ring, np.full(len(ring), top)], (110, 110, 110), t)
    import build_walks as BW
    import build_ground_cover as GC
    site, other = GC.walk_areas()
    gpoly, _ = GC.cover(site, other, GC.grass_source()[1])
    if True:
        gy = BW.ground()
        for pg in gpoly.geoms:
            for ring in [pg.exterior, *pg.interiors]:
                r = ring.segmentize(4.0); xy = np.array(r.coords)[:, :2]
                if np.min(np.hypot(xy[:, 0] - c['E'], xy[:, 1] - c['N'])) > 3500:
                    continue
                z = np.array([gy(*q) for q in xy])
                poly(np.c_[xy, z + 0.3], (40, 140, 40), 2 * t, test=True)
    sg = site.buffer(0)
    for kind, name, edges in walk_edges():
        if '--lines' not in sys.argv and sg.contains(LineString(edges[0][:, :2]).centroid):
            continue                     # inside the site the cover is drawn instead (--lines to show them too)
        for E_ in edges:
            if np.min(np.hypot(E_[:, 0] - c['E'], E_[:, 1] - c['N'])) > 3500:
                continue
            poly(E_, COL.get(kind, (255, 255, 255)), 2 * t, test=True)
    if '--models' in sys.argv:
        rng = np.random.default_rng(0)
        for k, m in enumerate(MODELS):
            V = placed(m)
            if np.min(np.hypot(V[:, 0] - c['E'], V[:, 1] - c['N'])) > 3000:
                continue
            V = V[rng.choice(len(V), min(len(V), 20000), replace=False)]
            uv, ok = project(c, V, w, h, lens)
            col = tuple(int(x) for x in cv2.cvtColor(np.uint8([[[k * 12 % 180, 255, 255]]]), cv2.COLOR_HSV2BGR)[0, 0])
            for (u, v), o in zip(uv, ok):
                if o and 0 <= u < w and 0 <= v < h:
                    cv2.circle(over, (int(u), int(v)), t, col, -1)
            uv0, ok0 = project(c, V.mean(0)[None] + [0, 0, 60], w, h, lens)
            if ok0[0]:
                cv2.putText(over, m, tuple(np.int32(uv0[0])), cv2.FONT_HERSHEY_SIMPLEX, 0.9 * t, col, 2 * t)
    out = cv2.addWeighted(over, 0.75, img, 0.25, 0)
    if pts is not None:
        X, U, e = pts
        uv, _ = project(c, X, w, h, lens)
        for (u, v), (a, b) in zip(U, uv):
            cv2.circle(out, (int(u), int(v)), 6 * t, (0, 0, 255), t)
            cv2.drawMarker(out, (int(a), int(b)), (0, 255, 255), cv2.MARKER_CROSS, 12 * t, t)
    return out


def to_ground(c, uv, w, h, gy, step=1.0, far=3000.0):
    """Pinhole pixel(s) -> the point where the ray meets the graded ground (E, N, Z), by marching then bisecting."""
    R = rot(c['yaw'], c['pitch'], c['roll']); C = np.array([c['E'], c['N'], c['Z']])
    out = []
    for u, v in np.atleast_2d(uv):
        d = R.T @ np.array([(u - w / 2 - c.get('dx', 0.0)) / c['f'], -(v - h / 2 - c.get('dy', 0.0)) / c['f'], 1.0])
        d /= np.linalg.norm(d)
        prev, hit = 0.0, None
        t = 2.0
        while t < far:
            p = C + d * t
            g = gy(p[0], p[1])
            if np.isfinite(g) and p[2] <= g:
                lo, hi = prev, t
                for _ in range(30):
                    mid = (lo + hi) / 2; q = C + d * mid
                    lo, hi = (mid, hi) if q[2] > gy(q[0], q[1]) else (lo, mid)
                hit = C + d * hi; break
            prev = t; t += step * max(1.0, t / 100)
        out.append(hit if hit is not None else np.full(3, np.nan))
    return np.array(out)


def ground_edges(pid, spec, c, w, h):
    """spec['edges']: [{"name", "kind": "grass", "px": [[u, v], ...], "closed": bool}] -> plan polygons/lines."""
    import build_walks as BW
    from shapely.geometry import Polygon
    gy = BW.ground(); out = []
    for e in spec.get('edges', []):
        P = to_ground(c, np.array(e['px'], float), w, h, gy)
        ok = np.all(np.isfinite(P), axis=1)
        geom = (Polygon(P[ok, :2]) if e.get('closed') else LineString(P[ok, :2])) if ok.sum() >= 2 else None
        out.append((e, P, geom))
        print(f"  edge {e['name']:<40} {ok.sum()}/{len(P)} on the ground" + (f", {geom.area:,.0f} sq ft" if e.get('closed') and geom else ''))
    return out


def main():
    pid = sys.argv[1]
    spec = json.load(open(DATA))[pid]
    img = cv2.imread(str(ROOT / spec['file'])); h, w = img.shape[:2]
    cache = {}
    if '--guess' in sys.argv or not spec.get('points'):
        c, pts = spec['guess'], None
    else:
        c, X, U, e = solve(spec, w, h, cache)
        pts = (X, U, e)
        for p, r in zip(spec['points'], e):
            print(f"  {p['name']:<34}{np.hypot(*r):7.1f} px")
        print('camera', {k: round(v, 2) for k, v in c.items()})
    REVIEW.mkdir(parents=True, exist_ok=True)
    out = draw(spec, c, w, h, img, pts)
    if spec.get('edges'):
        from pyogrio.raw import write
        from shapely import to_wkb
        E = ground_edges(pid, spec, c, w, h)
        t = max(1, round(w / 1600))
        for e, P, g in E:
            pts_ = np.int32(e['px'])
            cv2.polylines(out, [pts_], bool(e.get('closed')), (255, 0, 255), 2 * t, cv2.LINE_AA)
        rows = [(e, g) for e, P, g in E if g is not None]
        if rows:
            dst = ROOT / 'qgis' / 'photo_ground_edges.gpkg'      # this script's own file: projected photo edges
            write(str(dst), np.array([to_wkb(g if not e.get('closed') else g.exterior) for e, g in rows], dtype=object),
                  [np.array([pid] * len(rows), dtype=object), np.array([e['name'] for e, _ in rows], dtype=object),
                   np.array([e.get('kind', '') for e, _ in rows], dtype=object),
                   np.array([e.get('role', '') for e, _ in rows], dtype=object),
                   np.array([e.get('group', e['name']) for e, _ in rows], dtype=object)],
                  ['photo', 'name', 'kind', 'role', 'group'], layer=pid, geometry_type='LineString', crs='EPSG:2913', driver='GPKG',
                  append=False)
    cv2.imwrite(str(REVIEW / f'overlay_{pid}.jpg'), out, [cv2.IMWRITE_JPEG_QUALITY, 88])
    json.dump(c, open(REVIEW / f'overlay_{pid}_camera.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

"""World helpers: EPSG:2913 ft + city elevation. Cameras are (R 3x3 rows right/down/forward, position, f, cx, cy) in world feet (E, N, elev)."""
import json, math; from pathlib import Path
import numpy as np, cv2, sqlite3
from shapely import wkb
LC = Path(__file__).resolve().parents[2]; M = .3048
_t = [float(v) for v in open(LC / 'qgis/terrain/combined_dem.tfw').read().split()]; DEM = cv2.imread(str(LC / 'qgis/terrain/combined_dem.tif'), -1)


def dem(e, n):
    """combined_dem, bilinear, arrays"""
    c, r = (np.asarray(e, float) - _t[4]) / _t[0], (np.asarray(n, float) - _t[5]) / _t[3]; c, r = np.clip(c, 0, DEM.shape[1] - 1.001), np.clip(r, 0, DEM.shape[0] - 1.001); i, j = r.astype(int), c.astype(int); y, x = r - i, c - j
    return (DEM[i, j] * (1 - x) + DEM[i, j + 1] * x) * (1 - y) + (DEM[i + 1, j] * (1 - x) + DEM[i + 1, j + 1] * x) * y


def ground(e, n):
    """the peninsula's graded surface (grade.py), without its banks"""
    import grade; return grade.surface(e, n)


def from_viewer(c, w, h, P):
    """a viewer camera (metres, model frame of placement P) -> world camera"""
    a = math.radians(P['rotation_ccw_deg']); ca, sa = math.cos(a), math.sin(a); d = lambda v: np.array([v[0] * ca + v[2] * sa, v[0] * sa - v[2] * ca, v[1]])      # noqa: E731
    p = d(np.array(c['pos']) / M) + [P['origin_e'], P['origin_n'], P['grade_ft']]; F = d(np.subtract(c['look'], c['pos'])); F /= np.linalg.norm(F); up = d(np.array(c['up'])); r = np.cross(F, up); r /= np.linalg.norm(r); dn = np.cross(F, r); s = c.get('shift') or [0, 0]
    return np.array([r, dn, F]), p, h / 2 / math.tan(math.radians(c['fov']) / 2), w / 2 + s[0] * w, h / 2 + s[1] * w


def project(cam, X):
    R, p, f, cx, cy = cam; q = (np.asarray(X, float) - p) @ R.T; return np.c_[cx + f * q[:, 0] / q[:, 2], cy + f * q[:, 1] / q[:, 2]]


def ortho(cam, img, e0, e1, n0, n1, res=.5, z=None):
    """photo laid flat on the ground; north up"""
    E, N = np.meshgrid(np.arange(e0, e1, res), np.arange(n1, n0, -res)); Z = ground(E.ravel(), N.ravel()) if z is None else np.full(E.size, float(z)); q = project(cam, np.c_[E.ravel(), N.ravel(), Z]).astype(np.float32); return cv2.remap(img, q[:, 0].reshape(E.shape), q[:, 1].reshape(E.shape), cv2.INTER_LINEAR)


def features(path='qgis/expo-model.gpkg'):
    db = sqlite3.connect(f'file:{(LC / path).as_posix()}?mode=ro', uri=True); g = db.execute("select column_name from gpkg_geometry_columns where table_name='buildings'").fetchone()[0]; out = {}
    for f, n, b in db.execute(f'select feature_id,display_name,"{g}" from buildings'):
        if b: out[str(f)] = (n, wkb.loads(b[8 + {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(b[3] >> 1) & 7]:]))
    return out

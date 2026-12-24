"""Place a building model on its Sanborn footprint: one rigid transform (no scaling) fitted by IoU to the
georeferenced footprint in expo-model.gpkg `buildings` (EPSG:2913 ft). Generalised from
forestry-model/scripts/place.py (2026-12-14).

The model outline is given in the model frame (x = plan right, z = plan down, ft) with the GLB origin at
(0, centre_z); local v = -(z - centre_z), so +v = plan top. `top_dir` says which way plan top should face
('N', 'S', 'E', 'W'); of the two long-axis starts, the one whose plan top points that way is kept.
"""
import math
import sqlite3
from pathlib import Path

from scipy.optimize import minimize
from shapely import wkb
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon

GPKG = Path(__file__).resolve().parents[1] / 'qgis' / 'expo-model.gpkg'


def gpkg_geom(b):
    env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(b[3] >> 1) & 7]
    return wkb.loads(bytes(b[8 + env:]))


def sanborn(feature_id):
    c = sqlite3.connect(GPKG)
    fid, name, g = c.execute('select fid, display_name, geom from buildings where feature_id = ?', (feature_id,)).fetchone()
    return fid, name, gpkg_geom(g)


def fit(outline_xz, centre_z, feature_id, top_dir='N', starts=None):
    fid, name, san = sanborn(feature_id)
    mo = Polygon([(x, -(z - centre_z)) for x, z in outline_xz])
    cx, cy = san.centroid.x, san.centroid.y
    if starts is None:
        rect = san.minimum_rotated_rectangle.exterior.coords
        e = [(rect[i + 1][0] - rect[i][0], rect[i + 1][1] - rect[i][1]) for i in range(2)]
        lng = max(e, key=lambda v: math.hypot(*v)); sht = min(e, key=lambda v: math.hypot(*v))
        a_long = math.degrees(math.atan2(lng[1], lng[0])); a_short = math.degrees(math.atan2(sht[1], sht[0]))
        starts = [a - 90 for a in (a_long, a_long + 180, a_short, a_short + 180)]

    def place(p, poly=mo):
        return translate(rotate(poly, p[2], origin=(0, 0)), cx + p[0], cy + p[1])

    want = {'N': (0, 1), 'S': (0, -1), 'E': (1, 0), 'W': (-1, 0)}[top_dir]
    best = None
    for a in starts:
        r = minimize(lambda p: -place(p).intersection(san).area / place(p).union(san).area, [0, 0, a],
                     method='Nelder-Mead', options={'xatol': 0.01, 'fatol': 1e-7, 'maxiter': 4000})
        th = math.radians(r.x[2]); v = (-math.sin(th), math.cos(th))
        if v[0] * want[0] + v[1] * want[1] > 0.5 and (best is None or r.fun < best.fun):
            best = r
    p = best.x
    pl = place(p)
    th = math.radians(p[2]); vx, vy = -math.sin(th), math.cos(th)
    return {
        'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)',
        'origin_e': round(cx + p[0], 3), 'origin_n': round(cy + p[1], 3),
        'origin_note': f'GLB origin = model (x 0, z {centre_z:g}) at grade',
        'rotation_ccw_deg': round(p[2], 3),
        'plan_top_bearing_deg': round((math.degrees(math.atan2(vx, vy)) + 360) % 360, 2),
        'glb_axes': 'GLB +X = model X (plan right), +Y up, -Z = plan top. Metres.',
        'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
        'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                'iou': round(pl.intersection(san).area / pl.union(san).area, 4),
                'hausdorff_ft': round(pl.exterior.hausdorff_distance(san.exterior), 1),
                'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(mo.area)},
    }, pl, san

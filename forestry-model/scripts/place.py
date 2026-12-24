"""Place the model on the ground: one rigid transform (no scaling) fitted to the georeferenced Sanborn
footprint (expo-model.gpkg buildings, feature 142 "Forestry Building", EPSG:2913 ft), checked against
the M10009 location plat (NW portico deeper, with steps).

Writes ../out/placement.json: origin of the GLB (footprint centre at grade) in EPSG:2913, the rotation
(degrees clockwise from grid north to the building's NW->SE axis reversed: the GLB's -Z = plan top = NW),
the grade elevation, and the fit quality.
"""
import json
import math
import sqlite3
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from shapely import wkb
from shapely.affinity import rotate, translate
from shapely.geometry import Polygon

sys.path.insert(0, str(Path(__file__).parent))
import build_forestry as B  # noqa: E402

GPKG = B.ROOT.parent / 'qgis' / 'expo-model.gpkg'


def gpkg_geom(b):
    env = {0: 0, 1: 32, 2: 48, 3: 48, 4: 64}[(b[3] >> 1) & 7]
    return wkb.loads(bytes(b[8 + env:]))


def model_outline():
    """Ground-storey outline in local (u east-ish = model X, v = model -(Z - L/2), so +v = plan top)."""
    L, HW, VW, VD, BN, BS = B.L, B.HW, B.VW, B.VD, B.BN, B.BS
    PE = B.D['porch_edge_half']
    pts = [(-VW, 0), (VW, 0), (VW, VD), (HW, VD), (HW, BN), (PE, BN), (PE, BS), (HW, BS), (HW, L - VD),
           (VW, L - VD), (VW, L), (-VW, L), (-VW, L - VD), (-HW, L - VD), (-HW, BS), (-PE, BS), (-PE, BN),
           (-HW, BN), (-HW, VD), (-VW, VD)]
    return Polygon([(x, -(z - L / 2)) for x, z in pts])


def main():
    c = sqlite3.connect(GPKG)
    fid, name, g = c.execute("select fid, display_name, geom from buildings where display_name = 'Forestry Building'").fetchone()
    san = gpkg_geom(g)
    mo = model_outline()
    cx, cy = san.centroid.x, san.centroid.y
    rect = san.minimum_rotated_rectangle.exterior.coords
    # initial angle: long side of the Sanborn rectangle
    e = [(rect[i + 1][0] - rect[i][0], rect[i + 1][1] - rect[i][1]) for i in range(2)]
    long = max(e, key=lambda v: math.hypot(*v))
    a0 = math.degrees(math.atan2(long[1], long[0])) - 90     # rotate local +v onto the long side

    def place(p, poly=mo):
        return translate(rotate(poly, p[2], origin=(0, 0)), cx + p[0], cy + p[1])

    best = None
    for a in (a0, a0 + 180):
        r = minimize(lambda p: -place(p).intersection(san).area / place(p).union(san).area, [0, 0, a],
                     method='Nelder-Mead', options={'xatol': 0.01, 'fatol': 1e-7, 'maxiter': 4000})
        # which end is NW? plan top (+v) should point the more northerly/westerly way (plat: NW portico)
        top = place(r.x, Polygon([(0, 0), (0, 1), (0.1, 0)])).exterior.coords[1]
        v = (top[0] - (cx + r.x[0]), top[1] - (cy + r.x[1]))
        northish = v[1] > 0
        print(f'start {a:7.2f}: IoU {-r.fun:.4f}, plan top points {"N" if northish else "S"} (vector {v[0]:+.2f},{v[1]:+.2f})')
        if northish and (best is None or r.fun < best.fun):
            best = r
    p = best.x
    pl = place(p)
    iou = pl.intersection(san).area / pl.union(san).area
    hd = pl.exterior.hausdorff_distance(san.exterior)
    # bearing of plan top (local +v) clockwise from grid north
    th = math.radians(p[2])
    vx, vy = -math.sin(th), math.cos(th)
    bearing = (math.degrees(math.atan2(vx, vy)) + 360) % 360
    out = {
        'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)',
        'origin_e': round(cx + p[0], 3), 'origin_n': round(cy + p[1], 3),
        'origin_note': 'GLB origin = footprint centre (model z = L/2) at finished grade',
        'rotation_ccw_deg': round(p[2], 3),
        'plan_top_bearing_deg': round(bearing, 2),
        'glb_axes': 'GLB +X = model X (plan right), +Y up, -Z = plan top (NW end). Metres.',
        'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
        'grade_ft': 117.1,
        'grade_note': 'ground_median of the Sanborn footprint in the fair model (portland-base fair_model model_info.json, same datum as that model)',
        'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name}, Sanborn June 1905 sheet 1)',
                'iou': round(iou, 4), 'hausdorff_ft': round(hd, 1),
                'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(mo.area)},
    }
    json.dump(out, open(B.ROOT / 'out' / 'placement.json', 'w'), indent=1)
    print(json.dumps(out, indent=1))
    # footprint as GeoJSON for QGIS checking
    gj = {'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
          'features': [{'type': 'Feature', 'properties': {'name': 'Forestry Building model footprint (ground storey)'},
                        'geometry': {'type': 'Polygon', 'coordinates': [list(map(list, pl.exterior.coords))]}}]}
    json.dump(gj, open(B.ROOT / 'out' / 'forestry_model_footprint_2913.geojson', 'w'))


if __name__ == '__main__':
    main()

"""Parametric model of the 1905 fair's Water Tower (expo features 143, 144, 145, ground plan no. 109): three
100,000-gallon tanks in a triangle, each on its own octagonal lattice-clad trestle in two stages with white bands,
the tanks clad in salmon boards with vertical battens, splaying evenly toward the foot like a lamp shade, with a dark rim.

Plan: the June 1905 Sanborn ("3 water tanks, cap'y 100,000 gallons each, on trestle 42 ft above grade"): the three
circles from expo-model.gpkg, 29.3-29.8 ft across. Heights: the Sanborn's 42 ft to the tanks; the tanks' 25 ft and the
band between the trestle's stages at 25 ft from a fair-time photo's proportions (the author's crop: the tanks' height
0.85 of their width), colours from the 1905 Reid colour panorama (author). See README.md.
Writes ../out/water_tower.glb, ../out/placement.json and ../out/water_tower_model_footprint_2913.geojson.

Frame (feet): x east, z south, y up from grade; origin at the three tanks' centroid. GLB in metres.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
from mesh import Mesh, newell, write_glb  # noqa: E402

FEATURES = (143, 144, 145)
TB = 42.0            # tank bottom: the trestle's height (Sanborn)
TH = 25.0            # tank cladding height (photo: 0.85 of the width)
BAND = 25.0          # the band between the trestle's two lattice stages (photo)
TR = 12.0            # the octagonal trestle's corner radius (author: hexagonal or octagonal)
TAPER = 0.8          # the tank's rim radius over its foot's (author: like a lamp shade)
GRADE = 120.6        # fair model ground under the three (portland-base fair_model model_info.json: 120.3, 121.0, 120.4)

MATS = {
    'tank':    ([0.80, 0.55, 0.45, 1], 0.9),     # salmon boarding (Reid colour panorama)
    'batten':  ([0.64, 0.38, 0.30, 1], 0.9),
    'rim':     ([0.42, 0.21, 0.15, 1], 0.9),     # the dark rim at the tanks' top
    'top':     ([0.36, 0.30, 0.27, 1], 1.0),
    'lattice': ([0.80, 0.70, 0.47, 1], 0.9),     # the trestles' lattice cladding: tan
    'dark':    ([0.20, 0.19, 0.16, 1], 1.0),     # behind the lattice
    'band':    ([0.93, 0.91, 0.86, 1], 0.8),     # white bands and ledges
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


def face(m, mat, pts, out):
    pts = [tuple(map(float, p)) for p in pts]
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts)


def frustum(m, mat, c, y0, y1, r0, r1, n=32, cap=None):
    """A ring of flat faces from radius r0 at y0 to r1 at y1."""
    a = np.linspace(0, 2 * math.pi, n + 1)
    for i in range(n):
        q = [(c[0] + r * math.cos(t), y, c[1] + r * math.sin(t)) for r, y, t in
             ((r0, y0, a[i]), (r0, y0, a[i + 1]), (r1, y1, a[i + 1]), (r1, y1, a[i]))]
        am = (a[i] + a[i + 1]) / 2
        face(m, mat, q, (math.cos(am), (r0 - r1) / max(1e-6, y1 - y0), math.sin(am)))
    if cap:
        face(m, cap, [(c[0] + r1 * math.cos(t), y1, c[1] + r1 * math.sin(t)) for t in a[:-1]], (0, 1, 0))


def trestle(m, c, rot):
    """An octagonal trestle clad in lattice (author): a dark core, laths on each face, corner posts, the band between its
    stages and the ledge under the tank."""
    ring = lambda r: [c + r * np.array([math.cos(rot + math.pi / 8 + k * math.pi / 4), math.sin(rot + math.pi / 8 + k * math.pi / 4)])
                      for k in range(8)]
    corners = ring(TR)
    for i in range(8):
        a, b = corners[i], corners[(i + 1) % 8]
        n = (a + b) / 2 - c
        face(m, 'dark', [(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], TB, b[1]), (a[0], TB, a[1])], (n[0], 0, n[1]))
        d = b - a; L = np.linalg.norm(d); t = d / L; nn = n / np.linalg.norm(n)
        P = lambda s, y, o=0.25: (a[0] + t[0] * s + nn[0] * o, y, a[1] + t[1] * s + nn[1] * o)
        for y0, y1 in ((0.0, BAND - 0.6), (BAND + 0.6, TB - 1.2)):
            for s in np.arange(0.85, L - 0.5, 1.7):            # upright laths
                face(m, 'lattice', [P(s - 0.18, y0), P(s + 0.18, y0), P(s + 0.18, y1), P(s - 0.18, y1)], (nn[0], 0, nn[1]))
            for y in np.arange(y0 + 0.9, y1 - 0.3, 1.7):        # cross laths
                face(m, 'lattice', [P(0, y - 0.18, 0.3), P(L, y - 0.18, 0.3), P(L, y + 0.18, 0.3), P(0, y + 0.18, 0.3)], (nn[0], 0, nn[1]))
        m.cyl('band', (a[0], 0, a[1]), (a[0], TB, a[1]), 0.5, seg=6, cap='band')     # corner post
    for y0, y1, e in ((BAND - 0.6, BAND + 0.6, 0.9), (TB - 1.2, TB, 1.5)):   # the band and the ledge under the tank
        rg = ring(TR + e)
        for i in range(8):
            a, b = rg[i], rg[(i + 1) % 8]
            n = (a + b) / 2 - c
            face(m, 'band', [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])], (n[0], 0, n[1]))
        face(m, 'band', [(p[0], y1, p[1]) for p in rg], (0, 1, 0))
        face(m, 'band', [(p[0], y0, p[1]) for p in rg], (0, -1, 0))


def tank(m, c, r):
    """The tank's cladding: a lamp shade splaying evenly from the rim to the foot (author), the foot on the Sanborn
    circle, boarded with battens; a dark rim and a flat top."""
    rt = r * TAPER
    frustum(m, 'band', c, TB, TB + 0.8, r + 0.3, r + 0.3)
    frustum(m, 'tank', c, TB + 0.8, TB + TH - 1.5, r, rt)
    frustum(m, 'rim', c, TB + TH - 1.5, TB + TH, rt + 0.4, rt + 0.4, cap='top')
    for k in range(24):                                        # battens
        t = 2 * math.pi * k / 24
        d = np.array([math.cos(t), math.sin(t)]); e = np.array([-d[1], d[0]]) * 0.25
        q = [(c[0] + (r + 0.06) * d[0] - e[0], TB + 0.8, c[1] + (r + 0.06) * d[1] - e[1]),
             (c[0] + (r + 0.06) * d[0] + e[0], TB + 0.8, c[1] + (r + 0.06) * d[1] + e[1]),
             (c[0] + (rt + 0.06) * d[0] + e[0], TB + TH - 1.5, c[1] + (rt + 0.06) * d[1] + e[1]),
             (c[0] + (rt + 0.06) * d[0] - e[0], TB + TH - 1.5, c[1] + (rt + 0.06) * d[1] - e[1])]
        face(m, 'batten', q, (d[0], (r - rt) / TH, d[1]))


def build(circles):
    m = Mesh(MATS)
    face(m, 'ground', [(-45, -0.05, -45), (45, -0.05, -45), (45, -0.05, 45), (-45, -0.05, 45)], (0, 1, 0))
    for c, r in circles:
        rot = math.atan2(c[1], c[0])                           # each trestle faces the group's centre
        trestle(m, np.array(c), rot)
        tank(m, c, r)
    return m


if __name__ == '__main__':
    import place
    from shapely.geometry import Point
    from shapely.ops import unary_union
    geoms = [place.sanborn(f)[2] for f in FEATURES]
    cs = [np.array(g.centroid.coords[0]) for g in geoms]
    O = np.mean(cs, 0)
    circles = [((c[0] - O[0], -(c[1] - O[1])), math.sqrt(g.area / math.pi)) for c, g in zip(cs, geoms)]
    out = ROOT / 'out'; out.mkdir(exist_ok=True)
    mesh = build(circles)
    tris, nbytes = write_glb(mesh, out / 'water_tower.glb', 0.0, 'WaterTower1905', 'water-tower-model/build_water_tower.py')
    print(f'water_tower.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    model = unary_union([Point(O[0] + c[0], O[1] - c[1]).buffer(r + 0.5, 32) for c, r in circles])
    san = unary_union(geoms)
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(O[0], 3), 'origin_n': round(O[1], 3),
          'origin_note': 'GLB origin = the three tanks\' centroid at grade',
          'rotation_ccw_deg': 0.0, 'plan_top_bearing_deg': 0.0,
          'glb_axes': 'GLB +X = east, +Y up, -Z = north. Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': 'expo-model.gpkg buildings features 143, 144, 145 (Water Tower)',
                  'iou': round(model.intersection(san).area / model.union(san).area, 4),
                  'note': 'the Sanborn circles, tank cladding 0.5 ft proud',
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(model.area)},
          'grade_ft': GRADE, 'grade_note': 'the fair model ground under the tanks (portland-base fair_model model_info.json)'}
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_ids': list(FEATURES)},
                             'geometry': {'type': 'MultiPolygon', 'coordinates': [[[[round(v, 3) for v in c] for c in g.exterior.coords]]
                                                                                for g in model.geoms]}}]},
              open(out / 'water_tower_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

"""Look at the site: the fair DEM in the plan frame, and the deck level from bandstand points in the panorama."""
import sys, json, numpy as np
from pathlib import Path
import plan, camera_match as C
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
R = C.ROOT.parent
D = np.array(Image.open(R/'qgis/terrain/combined_dem.tif'), float); w = [float(x) for x in (R/'qgis/terrain/combined_dem.tfw').read_text().split()]
def z(u, v):
    e, n = plan.to_world(u, v); return D[round((n-w[5])/w[3]), round((e-w[4])/w[0])]
print('DEM  v:', *range(-60, 121, 12))
for u in range(-60, 201, 20): print(f'{u:5d}', *[f'{z(u, v):5.1f}' for v in range(-60, 121, 12)])
L = json.load(open(R/'lakefront-model/out/placement.json'))
for r in L['grade_polygons_2913']: print('lakefront fill', [tuple(round(c) for c in plan.to_plan(*p)) for p in r])
k = json.load(open(C.ROOT/'data/fit.json'))['K']
u, v = plan.to_plan(7636300, 690592.3); print('bandstand at', round(u), round(v))
o, _ = C.ray(k, (0, 0)); dist = np.hypot(u-o[0], v-o[2])
for nm, px in (('base', (4617, 1494)), ('dome top', (4617, 1164))):
    o, d = C.ray(k, px); q = o + d * dist / np.hypot(d[0], d[2]); print(nm, 'ft from deck', np.round(q[[0, 2, 1]], 1))

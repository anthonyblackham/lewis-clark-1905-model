"""qgis/lamps_draft.gpkg: every lamp post known at the 1905 fair, for the author to correct. WRITTEN ONCE: refuses to run if the file exists (it is the author's from then on).
built_by 'lamps-model' = the model reads the point from this layer; any other value = that building's own model draws it, the point is for reference."""
import csv, sys  # noqa: E401
from pathlib import Path
import numpy as np, shapely  # noqa: E401
from pyogrio.raw import write
LC = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(LC / 'lamps-model/scripts')); from posts import posts  # noqa: E402,E702
OUT = LC / 'qgis/lamps_draft.gpkg'
if OUT.exists(): sys.exit('qgis/lamps_draft.gpkg exists: it is the author\'s now, not touched')
SRC = {'bridge-model': ('two views', 6, 'bridge-model/README.md'), 'lakefront-model': ('assumed spacing', 15, 'spacing from A2004-002.2269 and two Kiser views')}
R = []
for r in csv.DictReader(open(LC / 'lamps-model/data/placed_lamps.csv', encoding='utf8')):
    R.append((float(r['e']), float(r['n']), r['id'], 'ring of six and a ball', r['place'], r['basis'], float(r['error_ft']), float(r['moved_ft']), r['sources'], 'lamps-model', r['note']))
c = {}
for m, kind, e, n, z, g, w in posts():
    if m == 'lamps-model': continue
    k = m.replace('-model', ''); c[k] = c.get(k, 0) + 1; b, err, src = SRC.get(m, ('building model', 10, m + '/README.md'))
    if m == 'lakefront-model' and kind == 'spray': b, err, src = 'two views', 5, 'Grand Stairway lamps; ' + m + '/README.md'
    R.append((e, n, f'{k}-{c[k]}', 'tall spray lamp' if kind == 'spray' else 'cluster lamp', k.replace('-', ' '), b, float(err), 0., src, m, ''))
A = list(zip(*R)); g = shapely.to_wkb(shapely.points(np.array(A[0]), np.array(A[1])))
write(str(OUT), np.array(g, object), [np.array(a, float if isinstance(a[0], float) else object) for a in A[2:]], 'id type place basis error_ft moved_ft sources built_by note'.split(), layer='lamps', driver='GPKG', geometry_type='Point', crs='EPSG:2913')
print(len(R), 'lamps ->', OUT)

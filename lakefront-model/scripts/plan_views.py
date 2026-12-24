"""Review images of the fair plans in the model frame (z up the stair = image up, +x to the left: the view up the stair), with the author's traces and the
Sanborn footprints over them: review/plan_<source>.png. Reads data/clips (clip_sources.py)."""
import sys
from pathlib import Path
import cv2
import numpy as np
from pyogrio.raw import read
from shapely import from_wkb
HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parent
sys.path.insert(0, str(HERE / 'scripts'))
import frame as F

def view(name, x0, x1, z0, z1, ppf):
    W, H = int((x1 - x0) * ppf), int((z1 - z0) * ppf)
    gx, gz = np.meshgrid(x1 - (np.arange(W) + .5) / ppf, z1 - (np.arange(H) + .5) / ppf)
    e = F.ORIGIN[0] + gx * F.C + gz * F.S
    n = F.ORIGIN[1] + gx * F.S - gz * F.C
    px = lambda x, z: (int((x1 - x) * ppf), int((z1 - z) * ppf))
    for k in ('sanborn1', 'schiffers', 'groundplan'):
        img = cv2.imread(str(HERE / 'data' / 'clips' / f'{k}.png'))
        a, _, _, d, ex, ny = [float(v) for v in (HERE / 'data' / 'clips' / f'{k}.pgw').read_text().split()]
        out = cv2.remap(img, ((e - ex) / a).astype(np.float32), ((n - ny) / d).astype(np.float32), cv2.INTER_LINEAR)
        def poly(g, col, t=2):
            pts = np.array([px(*F.to_local(*c)) for c in g.exterior.coords], np.int32)
            cv2.polylines(out, [pts], True, col, t, cv2.LINE_AA)
        meta, fid, geom, f = read(ROOT / 'qgis' / 'walks.gpkg', layer='walk_areas', return_fids=True)
        for i in range(len(fid)):
            poly(from_wkb(geom[i]), (0, 0, 255))
        meta, fid, geom, f = read(ROOT / 'qgis' / 'expo-model.gpkg', layer='buildings', return_fids=True)
        for i in range(len(fid)):
            g = from_wkb(geom[i])
            if g.geom_type == 'Polygon': poly(g, (255, 120, 0), 1)
        for zz in range(int(z0 // 50 * 50), int(z1), 50):
            p = px(x1, zz); cv2.putText(out, str(zz), (2, p[1]), cv2.FONT_HERSHEY_SIMPLEX, .4, (0, 160, 0), 1)
            cv2.line(out, px(x1, zz), px(x1 - 8, zz), (0, 160, 0), 1)
        cv2.line(out, px(0, z0), px(0, z1), (0, 160, 0), 1)
        cv2.imwrite(str(HERE / 'review' / f'{name}_{k}.png'), out)

view('overview', -350, 350, -250, 620, 1.2)
view('bandstand', -110, 110, -110, 110, 4)

"""Third placing of the hillside walks: qgis/walks_draft_v3.gpkg (never the author's walks.gpkg; v2 is kept).

The upper walks are the author's own trace (hillside.traced(), read from walks.gpkg): it crosses the stair at z 401, 335 and 237, on the round landing,
the platform and the cross road as the lantern slide places them. So only the walks below Gray Boulevard and the road to the Utah Building are drafted here, from the slide (hillside-study/steps.py).
    python scripts/walks_v3.py
"""
import sys
from pathlib import Path
import cv2, numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT.parent / 'building-kit')]
import frame as F, walks_870 as W8, stairway as ST, terraces as T3
OUT = ROOT.parent / 'qgis' / 'walks_draft_v3.gpkg'
# x, level, z: three photos from the Utah Building's roof solved together (corner-study/). The diagonal walk drops to the yard behind the Hungarian Restaurant.
# the road's middle keeps 9 ft in from the knoll's edge, so its side meets the bank; then it runs beside the Utah Building's north wall (UO b228-00071 loses it at the corner; its end behind is the author's reading)
_top = np.array([p for p in T3.BOWL_TOP if p[2] < 126]); _d = np.gradient(_top[:, [0, 2]], axis=0); _d /= np.linalg.norm(_d, axis=1)[:, None]
def _utah(u, v):
    """A point of the Utah Building's plan (u north along its front, v back) at the level of its lawn."""
    import importlib.util
    s = importlib.util.spec_from_file_location('utah_plan', ROOT.parent / 'utah-model' / 'scripts' / 'plan.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); x, z = F.to_local(*m.to_world(u, v)); return (float(x), 50.0, float(z))


# past the front corner it turns to run hard against the north side deck (its outer face u 103.2), to the building's back corner (v 67.6; the author's markup)
UTAH_ROAD = [(499, 55.2, 216), (502, 54.0, 178), (508, 53.55, 165), (513.5, 53.25, 148), (519, 52.95, 136)] + [(x - 9 * d[1], y, z + 9 * d[0]) for (x, y, z), d in list(zip(_top, _d))[:-3]] + [_utah(*p) for p in ((82, -22.6), (94, -15.2), (103.6, -6.6), (110, 3), (112.6, 13), (112.8, 24), (112.8, 46), (112.8, 67.6))]
LOWER = [('diagonal walk by the benches', 'walk', 9.0, [(x, y - .45, z) for x, z, y in T3.RAMP]),
         ('walk below the bench steps', 'walk', 12.0, [(493.0, 47.17, 133)] + T3.LOWER_WALK[3:]),
         ('road to the Utah Building', 'road', 20.0, UTAH_ROAD),
         ('walk to the Utah Building door', 'walk', 10.5, [_utah(45.0, -32), _utah(45.0, -18), _utah(45.0, -3.4)]),      # gravel, as wide as the front steps, square to the front (MCL JWpic-000117, solved camera)
         ('forecourt above the bench bank', 'road', 22.0, [(428, 53.7, 231), (450, 54.1, 220), (476, 54.3, 201), (497, 54.05, 183)]),
         ('forecourt by the boulevard', 'road', 22.0, [(452, 54.5, 236), (480, 54.7, 220), (500, 54.9, 203)])]

if __name__ == '__main__':
    import hillside
    if OUT.exists(): OUT.unlink()               # this script's own output
    rows = [(n, dict(kind=k, width=w, conf='medium', joins="from the author's lantern slide"), np.array([(x, z, y) for x, y, z in p])) for n, k, w, p in LOWER]
    W8.write_v2(rows, OUT)
    for n, m, P in rows: print(f'{n:32s} x {P[0,0]:.0f},{P[0,1]:.0f} -> {P[-1,0]:.0f},{P[-1,1]:.0f}  level {P[0,2]:.1f} -> {P[-1,2]:.1f}')
    im = cv2.imread(str(ROOT.parent / 'qgis' / 'georeference' / 'efiles16943_official-ground-plan_modified_test.tif')); c, e0, n0 = .6712856507149656, 7633678.475537755, 692596.8240316537
    k = 2.; W_, H_ = int(900 * k), int(560 * k); u, v = np.meshgrid(np.arange(W_), np.arange(H_)); E, N = F.to_world(u / k - 340, v / k)
    o = cv2.addWeighted(cv2.remap(im, ((E - e0) / c).astype(np.float32), ((n0 - N) / c).astype(np.float32), 1), .6, np.full((H_, W_, 3), 255, np.uint8), .4, 0)
    pt = lambda x, z: (int((x + 340) * k), int(z * k))
    for kd, a, b, *_ in ST.layout(): cv2.rectangle(o, pt(-14, a), pt(14, b), (0, 0, 0), 2)
    rows = [(n, {}, P[:, [0, 2, 1]]) for n, _, _, P in hillside.walks()]
    for i, (n, m, P) in enumerate(rows): cv2.polylines(o, [np.array([pt(x, z) for x, z, y in P])], False, [(200, 0, 200), (0, 120, 255), (0, 0, 220), (200, 120, 0), (0, 160, 0), (0, 160, 0), (90, 90, 90)][i % 7], 4, cv2.LINE_AA)
    cv2.imwrite(str(ROOT / 'review' / 'walks_v3_helmert_plan.png'), o)

"""Second batch, 2026-12-23: the Government court's lamps and the globes hung in the trees below the Washington Building.
-> data/placed_night.csv and qgis/lamps_draft_night.gpkg (written ONCE; the author's from then on: the script refuses if it exists).
Court: MCL JWpic-000136 (night, camera from the two towers) and JWpic-000170 (day, camera held by the bridge's arches: peninsula-model/scripts/solve_court.py;
G1, G2, G6 were moved to it in the author's layer on 2026-12-23, at the author's word). Slope: LoC 2022654030 and 2022654053 (night), both from the Washington
Building's porch, solved together (13 points each on the Government towers and the Chutes); globe height 10 ft assumed, so distance is good to 30 ft or so."""
import csv, json, sys  # noqa: E401
from pathlib import Path
import numpy as np, shapely  # noqa: E401
from pyogrio.raw import write
LC = Path(__file__).resolve().parents[2]; OUT = LC / 'qgis/lamps_draft_night.gpkg'
N, D = 'MCL JWpic-000136 (night)', 'MCL JWpic-000170 (day)'; POST, HUNG = 'court lamp, ring of six', 'globe hung in a tree'; CT = 'Government court'
R = [('G1', CT, 7635084.2, 692305.9, POST, 'two views', 25, f'{D}; {N}', 'placed from the day view, at the end of the row of white posts'), ('G2', CT, 7635036.8, 692556.5, POST, 'two views', 15, f'{D}; {N}', 'lawn corner; placed from the day view'),
     ('G3', CT, 7634940., 692715., POST, 'one view', 40, N, ''), ('G4', CT, 7635135., 692808., POST, 'one view', 35, N, 'at the edge of the drive before the arcade'), ('G5', CT, 7635329., 692882., POST, 'one view', 40, N, 'before the east peristyle'),
     ('G6', CT, 7635146.2, 692353.1, POST, 'one view', 25, D, 'its foot is hidden by the crowd')]
FAINT = {64, 84, 67, 76, 99, 91}         # specks in one scan only: left out
for i, e, n, dz, b in json.load(open(LC / 'lamps-model/data/slope_globes_solve.json')):
    if i not in FAINT: two = b == 'two' or i in (0, 9, 19, 21, 41, 10); R.append((f'S{i}', 'Slope below the Washington Building', 7636000. + e, 690000. + n, HUNG, 'one viewpoint, two photos' if two else 'one view', 30, 'LoC 2022654030' + ('; LoC 2022654053' if two else ''), 'height 10 ft assumed'))
if __name__ == '__main__':
    F = 'id place e n type basis error_ft sources note'.split()
    with open(LC / 'lamps-model/data/placed_night.csv', 'w', newline='', encoding='utf8') as f: w = csv.writer(f); w.writerow(F); w.writerows(R)
    if OUT.exists(): sys.exit('qgis/lamps_draft_night.gpkg exists: it is the author\'s now, not touched')
    A = list(zip(*R)); S = lambda k: np.array(A[k], object)      # noqa: E731
    write(str(OUT), np.array(shapely.to_wkb(shapely.points(np.array(A[2]), np.array(A[3]))), object), [S(0), S(4), S(1), S(5), np.array(A[6], float), S(7), np.array(['lamps-model'] * len(R), object), S(8)],
          'id type place basis error_ft sources built_by note'.split(), layer='lamps', driver='GPKG', geometry_type='Point', crs='EPSG:2913'); print(len(R), 'lamps ->', OUT)

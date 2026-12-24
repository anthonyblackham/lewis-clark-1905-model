"""Second camera match (2026-12-22): door sills, steps and the ground at the walls, from four photos solved together.

Corner blocks are plain boxes (faces 9.3 ft in from the Sanborn's outer line); the outer strips are tiled hoods on columns.
Y = 0 is the ground at the garden pavilion's piers in U761. Window sills (WS) and quatrefoils (QH) run level all round.
Writes data/bases.json and data/bases_points.json.   python scripts/match_bases.py
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts')]
import camfit  # noqa: E402
import plan  # noqa: E402

B = 9.3; L, W = plan.L, plan.W; X0 = L / 2
FIXED = {'X0': X0, 'B': B, 'L': L, 'W': W}
PRI = {'WS': (13.5, 4), 'QH': (40.5, 5), 'Q': (24.85, 1.5), 'P': (24.85, 1.5), 'UC': (126.1, 3), 'PCOR': (60.6, 6), 'PGAB': (76.5, 8), 'DC': (133, 12), 'LT': (153.8, 15), 'DH': (14, 5), 'PF': (0.7, 1.0)}
garden = lambda y, k, z='14.7': [f'UC+({k})*Q-X0', y, z]            # noqa: E731  k = 2 beside the pavilion ... -2 beside the block
garden2 = lambda y, k: [f'L-UC-({k})*Q-X0', y, '14.7']              # noqa: E731  the north-west half, mirrored
end = lambda y, k: ['15.9-X0', y, f'W/2+({k})*P']                   # noqa: E731  end wall, k = -1.5 .. 1.5
PTS = {'S6': [], 'U1556': [], 'JW130': [], 'U761': []}


def add(pid, name, px, ft):
    PTS[pid].append({'name': name, 'px': list(px), 'ft': [str(c) for c in ft]})


for k, x, y, q in ((2, 503.6, 641, (501, 534)), (1, 561.3, 638, (561, 526)), (0, 624.4, 634, (623, 513)), (-1, 701.9, 631, (699, 499.5)), (-2, 784, 628, (782, 482.6))):
    add('S6', f'g sill {k}', (x, y), garden('WS', k)); add('S6', f'g quatrefoil {k}', q, garden('QH', k))
for k, x in ((-2, 182), (-1, 206), (0, 231.6), (1, 261)):
    add('S6', f'nw sill {k}', (x, 664), garden2('WS', k))
for k, x, y in ((-1.5, 1262, 620), (-.5, 1323, 625), (.5, 1376, 629), (1.5, 1422, 631)):
    add('S6', f'end sill {k}', (x, y), end('WS', k))
add('S6', 'lantern', (657.7, 236), ('0', 'LT', 'W/2'))
for k, x, qx, qy in ((-1.5, 1067.5, 1068.6, 389), (-.5, 1235.4, 1237, 391), (.5, 1395.8, 1397.5, 394.7), (1.5, 1549, 1552.7, 395.8)):
    add('U1556', f'end sill {k}', (x, 584), end('WS', k)); add('U1556', f'end quatrefoil {k}', (qx, qy), end('QH', k))
add('U1556', 'S door head', (768, 574), ('B-X0', 'DH', '34.45')); add('U1556', 'lantern', (931, 118), ('0', 'LT', 'W/2'))
for k, x, y, qx, qy in ((-1.5, 1179, 676, 1177, 553), (-.5, 1243, 675, 1241.8, 557.4), (.5, 1303, 673, 1301, 561.7), (1.5, 1358.4, 673, 1356.6, 564.7)):
    add('JW130', f'end sill {k}', (x, y), end('WS', k)); add('JW130', f'end quatrefoil {k}', (qx, qy), end('QH', k))
for k, x, q in ((2, 543, (540.4, 580)), (1, 597.7, (594.7, 576)), (0, 655.8, (655, 569.7)), (-1, 719.8, (717, 565.5)), (-2, 788.4, (786.7, 558.7))):
    add('JW130', f'g sill {k}', (x, 681), garden('WS', k)); add('JW130', f'g quatrefoil {k}', q, garden('QH', k))
for k, x, qy in ((-2, 190.5, 612.6), (-1, 220, 611), (0, 252.4, 608), (1, 286, 606)):
    add('JW130', f'nw sill {k}', (x, 686), garden2('WS', k)); add('JW130', f'nw quatrefoil {k}', (x - .5, qy), garden2('QH', k))
add('JW130', 'S door head', (1075.6, 670.5), ('B-X0', 'DH', '34.45')); add('JW130', 'E door head', (1460.6, 668), ('B-X0', 'DH', 'W-34.45')); add('JW130', 'lantern', (725, 263), ('0', 'LT', 'W/2')); add('JW130', 'dome crown', (725, 318), ('0', 'DC', 'W/2'))
for k, x, y in ((-2, 329, 560), (-1, 422, 562), (0, 520, 562.6), (1, 618.6, 563.4), (2, 720, 564)):
    add('U761', f'nw sill {k}', (x, y), garden2('WS', k))
for k, x, y in ((2, 1275, 574), (1, 1393.8, 574.7), (0, 1519, 575.5)):
    add('U761', f'g sill {k}', (x, y), garden('WS', k))
for n, x, X in (('nw', 776, '46.6'), ('se', 1204, '-46.6')):
    add('U761', f'pavilion {n} ground', (x, 644), (X, '0', 'PF')); add('U761', f'pavilion {n} cornice', (x, 366), (X, 'PCOR', 'PF'))
add('U761', 'dome crown', (985, 118), ('0', 'DC', 'W/2')); add('U761', 'lantern', (985, 42), ('0', 'LT', 'W/2'))
add('U761', 'quatrefoil nw -2', (330, 452), garden2('QH', -2))

GR = 'z', '14.7'; EB = 'x', 'B-X0'; EW = 'x', '15.9-X0'; GB = 'z', 'B'; PF = 'z', 'PF'
PROBE = {  # name, pixel, plane
    'U761': [('central sill (jamb foot)', (934.3, 627.8), PF), ('pier ground NW', (800, 645), PF), ('SE small door sill', (1519, 637), GR), ('NW small door sill', (519, 614), GR), ('NW small door step foot', (519, 631), GR),
             ('wall base by NW pavilion', (630, 625.6), GR), ('wall base, NW wall far', (306.5, 620.8), GR), ('wall base by SE pavilion', (1236, 637), GR), ('wall base, SE wall', (1438, 639.4), GR), ('W block base', (225, 624), GB)],
    'S6': [('SE small door sill', (623, 691), GR), ('S corner base', (1079, 710), GB), ('S corner base (end)', (1079, 710), EB), ('garden block base, W edge', (836, 702), GB), ('pavilion pier base', (422, 697.4), PF), ('S door sill', (1171, 687), EB),
           ('end wall base left', (1262, 704), EW), ('end wall base right', (1450, 699), EW), ('E door sill', (1511.6, 683), EB), ('E corner base', (1540, 687), EB), ('plinth top S corner', (1079, 668), GB)],
    'U1556': [('S door sill', (768, 673.8), EB), ('step foot', (768, 679.6), EB), ('S corner base', (577, 678), EB), ('end wall base left', (1067, 671.5), EW), ('end wall base right', (1549, 671.5), EW), ('plinth top', (590, 653.5), EB), ('hood edge', (768, 435), EB), ('door jamb left', (729, 640), EB), ('door jamb right', (808, 640), EB),
              ('hood left', (653, 432), EB), ('hood right', (898, 430), EB), ('fanlight top', (768, 468), EB), ('fanlight base', (768, 506), EB), ('column left', (698, 560), EB), ('column right', (841, 560), EB), ('pedestal top', (698, 604), EB), ('block left edge', (577, 500), EB), ('block right edge', (958.6, 500), EB), ('window crown', (1067, 466), EW), ('window left', (1041, 550), EW), ('window right', (1090, 550), EW)],
    'JW130': [('pier ground', (466, 730.5), PF), ('S corner x', (993.6, 600), EB), ('E corner x', (1506, 640), EB)]}


def main():
    ph = []
    for pid, pts in PTS.items():
        h, w = cv2.imread(str(ROOT / 'viewer/photos' / f'{pid}.jpg')).shape[:2]; ph.append({'id': pid, 'pts': pts, 'w': w, 'h': h, 'mirrored': False})
    _, d, cams = camfit.fit(ph, PRI, FIXED, list(PRI)); ns = {**FIXED, **d}; out = {'dims': {k: round(float(v), 2) for k, v in d.items()}, 'probes': {}}
    print(out['dims'])
    for p, c in zip(ph, cams):
        rms, err = camfit.report(p, c, ns); print(f"== {p['id']} rms {rms:.1f}", ' '.join(f"{q['name']}:{e:.0f}" for q, e in zip(p['pts'], err) if e > 7))
        for n, px, pl in PROBE.get(p['id'], []):
            v = camfit.probe(c, px, p['w'], p['h'], pl, ns); out['probes'][f"{p['id']}: {n}"] = [round(float(v[0] + X0), 1), round(float(v[2]), 1), round(float(v[1]), 1)]; print(f"   {n:<28} u {v[0] + X0:6.1f}  w {v[2]:6.1f}  height {v[1]:5.1f}")
        out.setdefault('cams', {})[p['id']] = camfit.viewer_cam(c, p['w'], p['h'], W / 2)
    json.dump(out, open(ROOT / 'data/bases.json', 'w'), indent=1); json.dump(PTS, open(ROOT / 'data/bases_points.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

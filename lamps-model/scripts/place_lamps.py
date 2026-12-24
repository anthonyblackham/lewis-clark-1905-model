"""The free-standing lamps measured from photos -> data/placed_lamps.csv (EPSG:2913 ft). As measured, then slid to the road edge where noted.
Cameras: A2004-002.781 and the Burns Cottage view solved together (2026-12-23); LoC 2022653985 (trail-model 'auto'); A2004-002.999 (trees-model); AWC2825 (stair lamps)."""
import csv, math, sys  # noqa: E401
from pathlib import Path
import numpy as np
LC = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(LC / 'lakefront-model/scripts'), str(LC / 'building-kit')]
import frame as F, terraces as T  # noqa: E401,E402
TWO, ONE, GAP = 'two views', 'one view', 'assumed spacing'
CAM = (7635745., 690505.)                       # A2004-002.781, joint solve
R = []


def add(i, place, e, n, basis, err, src, m=None, note=''):
    m = m or (e, n); R.append((i, place, round(e, 1), round(n, 1), basis, err, round(math.hypot(e - m[0], n - m[1]), 1), src, note))


def kerb(side, x):
    """on the modelled promenade's lake kerb (side 1) or lawn kerb (-1) at local x, as (e, n)"""
    (a, b), _ = T.edge(x, .6) if side > 0 else T.edge(x, -2 * T.EDGE - 3); return F.to_world(a, b)[:2]


def nearest(side, e, n): return min((kerb(side, x) for x in np.arange(-520, 700, 1.)), key=lambda q: math.hypot(q[0] - e, q[1] - n))


def slide(side, e, n):
    """where the sight line from CAM through the lamp crosses the kerb"""
    d = np.array([e, n]) - CAM; d /= np.hypot(*d)
    def off(q): v = np.array(q) - CAM; return abs(v[0] * d[1] - v[1] * d[0])        # noqa: E306
    c = [kerb(side, x) for x in np.arange(-520, 700, .5)]; c = [q for q in c if math.hypot(q[0] - e, q[1] - n) < 90 and np.dot(np.array(q) - CAM, d) > 0]
    return min(c, key=off)


W = 7600000, 690000; g = lambda e, n: (W[0] + e, W[1] + n)      # noqa: E731,E702
A, B, C, D = 'A2004-002.781', 'Burns Cottage view', 'LoC 2022653985', 'A2004-002.999'
for i, e, n, b, err, s in (('N1', 36292, 437, ONE, 20, A), ('N2', 36246, 413.5, ONE, 20, A), ('N3', 36194, 391, ONE, 20, A), ('N4', 36109, 363, ONE, 20, A), ('N5', 36045.5, 350, ONE, 20, A), ('N6', 35993, 333, TWO, 15, A + '; ' + C), ('N7', 35932.5, 305, ONE, 20, A)):
    m = g(e, n); add('W' + i, 'Promenade west of the Grand Stairway, lake side', *slide(1, *m), b, err, s, m)
for i, e, n, b, err, s in (('S1', 36287, 414, ONE, 25, A), ('S2', 36188.5, 377.5, TWO, 25, A + '; ' + B), ('S3', 36139.5, 353.5, ONE, 25, A), ('S4', 36112, 302, TWO, 20, A + '; ' + B), ('S5', 36056, 295, TWO, 20, A + '; ' + B), ('S6', 36005.5, 280, TWO, 15, A + '; ' + C)):
    m = g(e, n); q = slide(-1, *m) if i > 'S3' else tuple(np.array(m) + 15 * (np.array(m) - CAM) / math.dist(m, CAM))      # S1-S3 stand on the grass wedge between the front path and the road: only the front row's own 15 ft correction
    if i in ('S4', 'S5'): q, err = {'S4': g(36138.1, 293.5), 'S5': g(36074.6, 282.7)}[i], 25      # 2026-12-23: on the grass 12 ft past the road's uphill edge, on the sight line (the photo's own relation); as moved in the author's layer
    add('W' + i, 'Promenade west of the Grand Stairway, ' + ('grass wedge between path and road' if i < 'S4' else 'park side'), *q, b, err, s, m)
P4, PS, P5 = 'UO H00524 (P403)', "author's lantern slide", 'P524'
for i, e, n in (('F3', 36701.4, 612.1), ('F5', 36656.3, 589.5), ('F7', 36611.7, 570.8)): m = g(e, n); add('E' + i, 'Promenade east of the Grand Stairway, lake side', *nearest(1, *m), TWO, 8, f'{P4}; {PS}; {P5}', m)
for x in (200, 155, 110): add(f'EF{9 + (200 - x) // 45 * 2}', 'Promenade east of the Grand Stairway, lake side', *kerb(1, x), GAP, 25, P4, note='lamps show here in P403 but were not measured one by one; set at the row\'s 45 ft spacing')
for i, e, n, b in (('B2', 36708.5, 580.3, TWO), ('B4', 36668.3, 569.1, TWO), ('B6', 36630.9, 560.4, TWO), ('B8', 36578.2, 521.5, TWO), ('B9', 36526.5, 489.8, ONE)): m = g(e, n); add('E' + i, 'Promenade east of the Grand Stairway, park side', *nearest(-1, *m), b, 10 if b == TWO else 20, P4 + (f'; {PS}; {P5}' if b == TWO else ''), m)
for k, (x, z, y) in enumerate(T.LAMPS): add(f'C{k + 1}', 'North-east corner of the promenade', *F.to_world(x, z)[:2], TWO, 8, f'{P4}; {P5}; {PS}')
add('I1', 'Idaho Building front walk', *g(36836.8, 662.7), TWO, 12, 'S38; ST10'); add('I2', 'Idaho Building front walk', *g(36852.3, 669.3), ONE, 15, 'S38', note='foot partly hidden')
add('V1', 'Park path at Virginia Avenue', *g(35975, 256), ONE, 15, C); add('V2', 'Park path at Virginia Avenue', *g(35965, 248), ONE, 15, C)
add('T1', 'Trail road, park side', *g(35889.2, 231.1), ONE, 40, D); add('T2', 'Trail road, park side', *g(35712, 206), ONE, 35, D, g(35712, 222)); add('T3', 'Trail road, park side', *g(35678, 200), ONE, 30, D, g(35678, 212), note='foot hidden')
# AWC2825 gives each lamp's side of the road and its distance (from its height); its direction is loose, so the lamps go on the edges of the author's Astor Drive at that distance
from pyogrio.raw import read; from shapely import from_wkb; from shapely.geometry import Point      # noqa: E401,E402,E702
_A = read(str(LC / 'qgis/walks.gpkg'), layer='walk_lines'); ASTOR = from_wkb(_A[2][[str(q) for q in _A[3][0]].index('Astor Drive')]); S0 = ASTOR.project(Point(7635591.7, 690242.6)); DIR = -1 if S0 > ASTOR.length / 2 else 1
for i, d in (('L4', 98), ('L3', 136), ('L2', 259), ('L5', 276), ('L6', 286), ('R6', 100), ('R5', 124), ('R4', 143), ('R3', 184), ('R1', 218), ('R2', 237)):
    q = lambda t: np.array(ASTOR.interpolate(t).coords[0])      # noqa: E731
    lo, hi = 0., 600.
    for _ in range(40): t = (lo + hi) / 2; lo, hi = (t, hi) if math.dist(q(S0 + DIR * t), (7635591.7, 690242.6)) < d else (lo, t)
    c = q(S0 + DIR * lo); v = q(S0 + DIR * (lo + 3)) - c; v /= np.hypot(*v); k = 14. * (1 if i[0] == 'L' else -1); add('H' + i, 'Road past the hospital (Astor Drive)', c[0] - v[1] * k, c[1] + v[0] * k, ONE, 40, 'AWC2825', note='side and distance from the photo, set on the road edge')
if __name__ == '__main__':
    with open(LC / 'lamps-model/data/placed_lamps.csv', 'w', newline='', encoding='utf8') as f: w = csv.writer(f); w.writerow('id place e n basis error_ft moved_ft sources note'.split()); w.writerows(R)
    for r in R: print(*r[:1], *r[2:7])

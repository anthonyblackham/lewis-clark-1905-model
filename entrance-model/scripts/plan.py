"""Plan of the main entrance group (expo features 369 Main Entrance, 370 the Administration Building's colonnade,
84 Administration Building, 68 the entrance row, 101 Administration Restaurant), from the June 1905 Sanborn.

Frame (feet): x east, z south, y up, origin at the centre of the colonnade's arc (a circle fitted to the Sanborn
outline); y = 0 at GRADE. Each structure stands on its own ground (the fair model's), given as a base height.
"""
import math

ORIGIN = (7637072.8, 689427.8)      # EPSG:2913 ft: the colonnade arc's centre = model (0, 0)
ROT = 0.0
GRADE = 89.6                         # the colonnade's ground (fair model, key 13's colonnade), 1896 city datum

# the colonnade: a quarter-plus circle, 18 ft deep, from the Administration Building's north end to the entrance row
R_IN, R_OUT = 120.0, 138.0
A0, A1 = 178.0, 70.0                 # math angles (deg, ccw from east, y north): west end at the Administration Building


def to_world(x, z):
    return (ORIGIN[0] + x, ORIGIN[1] - z)


def from_world(e, n):
    return (e - ORIGIN[0], ORIGIN[1] - n)


def arc_xz(r, a):                     # a in math degrees, north = +y = -z
    return (r * math.cos(math.radians(a)), -r * math.sin(math.radians(a)))


# Sanborn outlines (world ft), simplified to 1 ft
SANBORN = {
    84: [(7636903.5, 689431.4), (7636943.8, 689431.1), (7636943.0, 689286.0), (7636902.5, 689285.3)],
    101: [(7636809.1, 689364.2), (7636854.3, 689385.2), (7636869.4, 689385.0), (7636869.0, 689295.4), (7636809.7, 689296.4)],
    68: [(7637171.9, 689550.9), (7637121.7, 689550.8), (7637121.1, 689620.3), (7637171.6, 689621.2)],
}
# the gate line: a long, thin, angled strip of booths and turnstiles (Sanborn 369), as its centre line and depth
GATE = [(7637033.2, 689323.0), (7637150.0, 689401.5), (7637168.2, 689422.8)]
GATE_DEPTH = 8.0

# the ground under each (fair model, model_info key / block), city datum
BASE = {84: 99.5, 101: 106.0, 68: 86.9, 369: 92.5}
ARC_BASE = {178.0: 95.0, 70.0: 87.2}  # the colonnade's ground at its two ends (1902-05 terrain, city datum)


def outline(fid):
    return [from_world(*p) for p in SANBORN[fid]]


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    import numpy as np
    _, _, g = place.sanborn(370)
    a = np.radians(np.linspace(A1, A0, 60))
    ring = [ (ORIGIN[0] + R_OUT * math.cos(t), ORIGIN[1] + R_OUT * math.sin(t)) for t in a] + \
           [ (ORIGIN[0] + R_IN * math.cos(t), ORIGIN[1] + R_IN * math.sin(t)) for t in a[::-1]]
    m = Polygon(ring)
    print('colonnade area', round(m.area), 'sanborn', round(g.area), 'IoU', round(m.intersection(g).area / m.union(g).area, 3))
    for fid in (84, 101, 68):
        print(fid, [tuple(round(v, 1) for v in p) for p in outline(fid)])

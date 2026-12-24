"""Plan of the row of the Ambulance, Armory and Police Station (expo features 66, 64, 366), one long building
in the entrance row's line, north of the Fire Station row (feature 68), from the June 1905 Sanborn, sheet 1.

Frame (u, v) ft: u along the west front toward the north, v toward the back (east); origin the front's south
corner (the SW corner). Model frame: x = u, y up, z = v. Seen from the front (west), +u (north) is on the viewer's left.
The three Sanborn outlines join into one 144.6 x 16.2 ft rectangle: Ambulance u 0-42.6, Armory 42.6-82.8,
Police Station 82.8-144.6.
"""
import math

O = (7637156.15, 689661.32)
_N = (7637155.97, 689805.93)
_b = math.atan2(_N[0] - O[0], _N[1] - O[1])
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))
W = math.hypot(_N[0] - O[0], _N[1] - O[1])
D = 16.2
USES = [('AMBULANCE', 0.0, 42.6), ('ARMORY', 42.6, 82.8), ('POLICE', 82.8, W)]


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('police-row-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    san = unary_union([place.sanborn(f)[2] for f in (66, 64, 366)])
    w = Polygon([to_world(0, 0), to_world(W, 0), to_world(W, D), to_world(0, D)])
    print('W', round(W, 1), 'IoU', round(w.intersection(san).area / w.union(san).area, 4))

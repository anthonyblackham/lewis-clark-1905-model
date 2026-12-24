"""Plan of the Colorado Building ("Colorado Agricultural Exhibit"; expo feature 46; ground plan no. 23), from the June
1905 Sanborn, sheet 1: 'Colorado Bldg.', plastered, one storey, an octagon about 42 x 41 ft. Its pedimented Ionic
porch is on the west face (photos: the Auditorium and Chapman School show behind it, left and right).

Frame (u, v) ft: u along the front toward the north (bearing 1.5), v toward the back (bearing 91.5, east); origin at
the front face's south corner. Model frame: x = u, y up, z = v (right-handed, as masonic-model).
Seen from the front, +u (north) is on the viewer's LEFT.

The Sanborn's octagon is lopsided (a sketch); it is made symmetric about the front's middle (u = FC):
  front and back faces 23.2 ft (u 0-23.2), the diagonals step out 9.55 ft and back 11.5 ft, side faces v 11.5-29.1.
"""
import math

O = (7637480.9, 690002.5)
_b = math.radians(1.48)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


F = 23.2              # the front (and back) face
CU, CV = 9.55, 11.5   # the diagonals' step out (u) and back (v)
D = 40.6
FC = F / 2
OCT = [(0.0, 0.0), (F, 0.0), (F + CU, CV), (F + CU, D - CV), (F, D), (0.0, D), (-CU, D - CV), (-CU, CV)]


def outline():
    from shapely.geometry import Polygon
    return Polygon(OCT)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('colorado-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(46)
    w = Polygon([to_world(*p) for p in OCT])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))

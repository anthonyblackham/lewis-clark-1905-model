"""Plan of the Masonic Building (expo feature 129; not on the ground plan), from the June 1905 Sanborn, sheet 1
(expo-model.gpkg `buildings`, place.sanborn(129)): 'Masonic Bldg.', plastered, 2 storeys, with a 1-storey porch
on its front. Its front faces north-west, toward the walk past the Massachusetts Building's west end.
Photos (MCL JWpic-000108, UW AWC2789, the same view): "A.F.&A.M. & O.E.S." on the porch frieze.

Frame (u, v) ft: u along the front toward the north-east (bearing 58.1, the Massachusetts frame's), v toward the back
(bearing 148.1, south-east); origin at the main block's west corner (the front wall is v = 0, the porch at v < 0).
Model frame: x = u, y up, z = v. Seen from the front, +u (north-east) is on the viewer's LEFT.

Parts (the Sanborn's corners snapped; scripts/plan.py run alone reports the fit):
  MAIN    the two-storey block, u 0-42, v 0-25.5
  PORCH   the one-storey porch (the balcony on its roof), u 13.5-29, v -9.5-0
"""
import math

O = (7636410.36, 689309.16)
_b = math.radians(58.1)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


W, D = 42.0, 25.5
MAIN = [(0.0, 0.0), (W, 0.0), (W, D), (0.0, D)]
P0, P1, PD = 13.5, 29.0, 9.5
PORCH = [(P0, -PD), (P1, -PD), (P1, 0.0), (P0, 0.0)]


def outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    return unary_union([Polygon(p) for p in (MAIN, PORCH)]).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('masonic-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(129)
    for c in san.exterior.coords:
        print([round(x, 1) for x in to_plan(*c)])
    o = outline()
    w = Polygon([to_world(*p) for p in o.exterior.coords])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))

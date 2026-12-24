"""Plan of the roast beef sandwich stand on the Trail (expo feature 221; ground plan no. 67 "Roast Beef"), from the
June 1905 Sanborn, sheet 2 (Trail panel): 'Roast Beef Sandwiches', one storey, with a brick fireplace near the front
(the spit roaster). It fronts east on the Trail; the Land of the Midnight Sun abuts its south side and the Carnival of
Venice entrance its north side. A narrower back part (v 47-60) steps out at the west, with stairs on the Sanborn.

Frame (u, v) ft: u along the front toward the SOUTH (bearing 169.5), v toward the back (bearing 259.5, west); origin at
the front's north corner (the front wall is v = 0). Model frame: x = u, y up, z = v (right-handed, as masonic-model).
Seen from the Trail, +u (south) is on the viewer's LEFT, toward the Midnight Sun.

Parts (the Sanborn's corners; scripts/plan.py run alone reports the fit):
  MAIN   u 0-50.8, v 0-47.2   the stand: three open bays on the front
  BACK   u 1.8-51.3 at v 47.5, to v 60.5   the back part
"""
import math
import sys

# --f48: the second stand, Sanborn feature 48, standalone beside the Missouri Building (built from this one, as the
# author asked): a 40 x 61 ft rectangle squared to the Missouri Building, its 40 ft front facing north-west like the
# Missouri front (MCL Preservica sdb:IO|1021fd41-ca89-4818-ad34-c724ed4e2f65 shows that front and its lattice rail).
SITE = 48 if '--f48' in sys.argv else 221
O = (7637396.45, 689941.05) if SITE == 48 else (7635496.5, 690534.0)
_b = math.radians(56.8 if SITE == 48 else 169.46)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


W, D = (40.0, 61.0) if SITE == 48 else (50.8, 47.2)
MAIN = [(0.0, 0.0), (W, 0.0), (W, D), (0.0, D)]
BACK = None if SITE == 48 else [(1.8, D - 0.1), (51.3, D - 0.1), (51.3, 60.4), (1.8, 60.4)]


def outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    return unary_union([Polygon(p) for p in (MAIN, BACK) if p]).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('roast-beef-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(SITE)
    for c in san.exterior.coords:
        print([round(x, 1) for x in to_plan(*c)])
    o = outline()
    w = Polygon([to_world(*p) for p in o.exterior.coords])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))

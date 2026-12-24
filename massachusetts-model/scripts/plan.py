"""Plan of the Massachusetts State Building (expo feature 120, ground plan no. 15), from the June 1905 Sanborn, sheet 1
(expo-model.gpkg `buildings`, place.sanborn(120)): 'Mass. State Building', plastered, 2 storeys with 1-storey wings,
hip roof, 44 ft. It stands on the bank above the boulevard, its front facing north-west.

Frame (u, v) ft: u along the front toward the north-east (bearing 58.1), v toward the back (bearing 148.1, south-east);
origin at the outline's bounding corner (the portico's front is v = 0). Model frame: x = u, y up, z = v.
Seen from the front, +u (north-east) is on the viewer's LEFT.

Parts, the Sanborn's corners snapped; the front symmetric about u = 48.35 (scripts/plan.py run alone reports the fit):
  MAIN     the two-storey block, a cross: front part u 10.25-87.85, v 11.8-35; back part u 20.5-79, v 35-56.6
  CENTRE   its central pavilion, 6 ft proud of the front (u 26.3-70.4, v 6-11.8)
  PORTICO  the two-storey portico, 6 ft further out (u 33-63.7, v 0-6)
  WINGS    one-storey open decks at each end: WING_SW u 0-10.25, WING_NE u 87.85-96.7, v 12-35
  BACK     the one-storey open deck behind (u 36.5-65, v 56.6-65.2)
"""
import math

O = (7636493.82, 689340.28)
_b = math.radians(58.1)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


W = 96.7
CU = W / 2


def sym(u0, v0, v1):
    """A rectangle symmetric about the centre line, from u0 to W - u0."""
    return [(u0, v0), (W - u0, v0), (W - u0, v1), (u0, v1)]


# The two-storey block is a cross: its front part runs out to the Sanborn's double lines (u 10.25 and 87.85, its "2"
# strips, and the corners both front photos show at the cornice), its back part is narrower (u 20.5-79).
MAIN = [(10.25, 11.8), (87.85, 11.8), (87.85, 35.0), (79.0, 35.0), (79.0, 56.6), (20.5, 56.6), (20.5, 35.0), (10.25, 35.0)]
CORE = [(20.5, 11.8), (79.0, 11.8), (79.0, 56.6), (20.5, 56.6)]        # the hip roof's rectangle
CENTRE = sym(26.3, 6.0, 11.8)
PORTICO = sym(33.0, 0.0, 6.0)
# one-storey open decks (the Sanborn's "1" pieces; author, from the photos): at each end of the front part, and behind
WING_SW = [(0.0, 12.2), (10.25, 12.2), (10.25, 35.2), (0.0, 35.2)]     # the south-west deck (viewer's right)
WING_NE = [(87.85, 11.5), (W, 11.5), (W, 34.9), (87.85, 34.9)]
BACK = [(36.5, 56.6), (65.0, 56.6), (65.0, 65.2), (36.5, 65.2)]        # as the Sanborn: not on the centre line


def outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    parts = [MAIN, CENTRE, PORTICO, WING_SW, WING_NE, BACK]
    return unary_union([Polygon(p) for p in parts]).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('massachusetts-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(120)
    o = outline()
    w = Polygon([to_world(*p) for p in o.exterior.coords])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))

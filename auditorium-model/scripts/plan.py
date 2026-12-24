"""Plan of the Auditorium (Festival Hall; expo feature 39, ground plan no. 8), from the June 1905 Sanborn, sheet 1
(expo-model.gpkg `buildings`, place.sanborn(39)): 'Auditorium', 2 storeys with the stage 1=2, plastered and staff,
46 ft. The front (three arched doors, FESTIVAL HALL) faces north; the stage is at the south end by the boardwalk.

Frame (u, v) ft: u along the front toward the east (bearing 93), v toward the back (bearing 183, south); origin at
the outline's bounding corner (the front is v = 0, the west side u = 0). Model frame: x = u, y up, z = v.

Parts, read with the photos (all from the north-east):
  HALL     the tall centre block, the full depth: the front bay (v 0-18), the hall and the stage bay (v 91-108)
  AISLES   lower blocks either side (u 0-17.4 and 91.6-109), v 18-91, their fronts set back 18 ft
  PORCHES  one-storey porches across the four re-entrant corners, the Sanborn's chamfers
The Sanborn's corners are snapped symmetric about the centre line u = 54.5 (scripts/plan.py run alone reports the fit).
"""
import math

O = (7637556.31, 690104.08)
_b = math.radians(93.0)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


W = 109.0                      # overall width (the aisles' outer walls)
CU = W / 2                     # centre line
HW = 36.4                      # half-width of the tall hall block (u 18.1-90.9)
AV0, AV1 = 18.0, 91.0          # the aisles' front and back walls
DEPTH = 108.0                  # the stage bay's back wall
HALL = [(CU - HW, 0.0), (CU + HW, 0.0), (CU + HW, DEPTH), (CU - HW, DEPTH)]
AISLE_W = [(0.0, AV0), (CU - HW, AV0), (CU - HW, AV1), (0.0, AV1)]
AISLE_E = [(W - u, v) for u, v in AISLE_W[::-1]]
# corner porches: front corners chamfered from the aisle front to the hall side, back corners the same
PORCH_FW = [(5.0, AV0), (5.0, 12.5), (11.0, 6.5), (CU - HW, 5.0), (CU - HW, AV0)]
PORCH_BW = [(6.8, AV1), (CU - HW, AV1), (CU - HW, 104.0), (14.3, 104.0), (6.8, 96.5)]


def mirror(r):
    return [(W - u, v) for u, v in r[::-1]]


PORCHES = [PORCH_FW, mirror(PORCH_FW), PORCH_BW, mirror(PORCH_BW)]


def outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    parts = [Polygon(HALL), Polygon(AISLE_W), Polygon(AISLE_E)] + [Polygon(p) for p in PORCHES]
    return unary_union(parts).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('auditorium-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(39)
    o = outline()
    w = Polygon([to_world(*p) for p in o.exterior.coords])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))

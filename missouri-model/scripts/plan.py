"""Plan of the Missouri State Building (expo feature 365, ground plan no. 12), from the June 1905 Sanborn, sheet 1
(expo-model.gpkg `buildings`, place.sanborn(365)): 'Missouri State Bldg.', 1-2 storeys (two under the dome, drawn as
a circle), one-storey wings behind; with the round portico dashed on the front.

Frame (u, v) ft: u along the front toward the north-east (bearing 56.8), v toward the back (bearing 146.8); origin at
the outline's bounding corner (the portico's front is v = 0). Model frame: x = u, y up, z = v (right-handed).

Parts, the Sanborn's corners snapped to the axes (scripts/plan.py run alone reports the fit):
  MAIN     the block, 75.9 x 59.4 ft, with corner pavilions 4 ft proud of the front and a bay on each side at the back
  PORTICO  semicircle r 18.4 centred (37.7, 18.6) with straight sides back to the front wall (v 24.9)
  ANNEX_A  one-storey wing across the back (the St Louis Artists' Guild annex, Missouri Commission report)
  ANNEX_B  the small wing at the back-left corner (the reception room annex, ibid.)
The report gives the building as 60 x 80 ft.
"""
import math

O = (7637284.52, 689891.11)
_b = math.radians(56.8)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


FRONT, BACK = 24.9, 80.0       # the recessed front wall; the back wall of the block
PAV_V = 20.8                   # front of the corner pavilions
PAV_W = 15.0                   # their width
MAIN = [(0, PAV_V), (PAV_W, PAV_V), (PAV_W, FRONT), (60.6, FRONT), (60.6, PAV_V), (75.5, PAV_V), (75.5, 37.4),
        (72.7, 37.4), (72.7, 64.0), (75.9, 64.0), (75.9, BACK), (1.1, BACK), (1.1, 64.0), (5.0, 64.0), (5.0, 35.6),
        (0, 35.6)]
PC, PR = (37.7, 18.6), 18.4    # portico: centre and radius of its semicircle
ANNEX_A = [(16.2, BACK), (72.6, BACK), (72.6, 102.4), (16.2, 102.4)]
ANNEX_B = [(5.4, BACK), (16.2, BACK), (16.2, 92.4), (5.4, 92.4)]


def portico():
    from shapely.geometry import Polygon
    arc = [(PC[0] + PR * math.cos(t), PC[1] - PR * math.sin(t)) for t in [math.pi * k / 48 for k in range(49)]]
    return Polygon([(PC[0] - PR, FRONT + 0.1)] + arc[::-1] + [(PC[0] + PR, FRONT + 0.1)])


def outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    return unary_union([Polygon(MAIN), portico(), Polygon(ANNEX_A), Polygon(ANNEX_B)]).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('missouri-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(365)
    o = outline()
    w = Polygon([to_world(*p) for p in o.exterior.coords])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))

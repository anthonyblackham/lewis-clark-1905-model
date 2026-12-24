"""Plan of the Fine Arts Building (ground plan no. 16; Sanborn 'Museum of Art', expo feature 146), from the June 1905
Sanborn, sheet 1 (expo-model.gpkg `buildings`, place.sanborn(146)): 'Area 7,900 sq ft, hollow artificial stone
walls, 16 ft to eaves'. An L: a long wing running north-south on the east, a shorter wing along the south, a cut
corner between them with a small frame colonnade, and a frame entrance (feature 381) against the south wing's west end.

Frame (u, v) ft: u toward the east (bearing 90.2, the Sanborn's walls), v toward the south (bearing 180.2);
origin at the north-west corner of the L's bounding box. Model frame: x = u, y up, z = v.

Parts (the Sanborn's corners snapped; scripts/plan.py run alone reports the fit):
  NWING   the north-south wing, u 106-130.7, v 0-198.3 (the north end, v = 0, is the entrance front)
  SWING   the south wing, u 0.7-130.7, v 170.5-198.3
  CORNER  the block in the inside corner, its north-west face cut on the diagonal (the colonnade stands there)
  ENT     the frame entrance (feature 381), an L of 8 ft wide porches north of the south wing's west end
"""
import math

O = (7636228.8, 689223.6)
_b = math.radians(90.2)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


U0, U1 = 106.0, 130.7            # the north wing's west and east walls
LEN = 198.3                      # the south wall, v
SV = 170.5                       # the south wing's north wall
NWING = [(U0, 0.0), (U1, 0.0), (U1, LEN), (U0, LEN)]
UW = 0.7                         # the south wing's west end
SWING = [(UW, SV), (U1, SV), (U1, LEN), (UW, LEN)]
CORNER = [(72.0, SV), (72.0, 159.4), (95.1, 138.1), (U0, 137.3), (U0, SV)]
ENT = [(UW, SV), (9.1, SV), (9.2, 128.0), (-6.8, 128.0), (-6.8, 137.5), (UW, 137.5)]


def outline():
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    return unary_union([Polygon(p) for p in (NWING, SWING, CORNER)]).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('fine-arts-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    for fid, part in ((146, outline()), (381, Polygon(ENT))):
        _, _, san = place.sanborn(fid)
        print(fid, [[round(x, 1) for x in to_plan(*c)] for c in san.exterior.coords])
        w = Polygon([to_world(*p) for p in part.exterior.coords])
        print('  IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
              'areas', round(w.area), round(san.area))

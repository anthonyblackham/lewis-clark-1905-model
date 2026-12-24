"""Plan of the National Cash Register Company's pavilion (expo feature 56, ground plan no. 112), from the June 1905
Sanborn, sheet 1 (expo-model.gpkg `buildings`, place.sanborn(56)): 'Nat'l Cash Register / Stereo Rm.', one storey;
a block about 45.5 x 38.7 ft with a semicircular open colonnade (dashed on the sheet) centred on its front, and a
partitioned strip 'Mot. Ho.' (the motion-picture room: '"A trip to the N.C.R.", motion pictures free', 00905)
19 ft wide along the north-east side that runs 13 ft past the back.

Frame (u, v) ft: origin = the block's west front corner (Sanborn vertex 0); u along the front toward the
north-east (bearing 58.2), v toward the back (bearing 148.2). The front (colonnade) faces bearing 328.2.
Model frame: x = u, y up, z = v (right-handed).
"""
import math

O = (7637242.0, 689837.1)
_b = math.radians(58.2)
EU = (math.sin(_b), math.cos(_b))           # world step per +1 ft u
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


W = 45.8            # the front, wall to wall
D = 38.7            # the block's depth (south-west side)
STRIP = (27.0, 45.8)  # the motion-picture strip across u, running to v = DS
DS = 51.6           # its depth (13 ft past the back)
ARC_C, ARC_A, ARC_B = 23.4, 14.6, 17.2   # the colonnade: centre u on the front wall, half-width, depth (a
                                         # stilted half-ellipse on the sheet: 29 ft across, 17.5 ft out)


def outline():
    from shapely.geometry import Polygon, box
    body = box(0, 0, W, D).union(box(STRIP[0], 0, STRIP[1], DS))
    arc = Polygon([(ARC_C + ARC_A * math.cos(t), -ARC_B * math.sin(t)) for t in [math.pi * k / 48 for k in range(49)]]).buffer(0.05)
    return body.union(arc).buffer(0.05).buffer(-0.05)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('ncr-model', 1)[0] + 'building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(56)
    w = Polygon([to_world(*p) for p in outline().exterior.coords])
    print('IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1),
          'areas', round(w.area), round(san.area))
    print('sanborn in plan', [tuple(round(c, 1) for c in to_plan(*p)) for p in san.exterior.coords])

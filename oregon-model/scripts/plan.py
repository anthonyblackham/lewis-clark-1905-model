"""Plan of the Oregon State Building (expo feature 114, ground plan no. 9).

The June 1905 Sanborn footprint (expo-model.gpkg feature 114), read in the building's own axes and made symmetric:
x along the front (toward the Oriental Building), z toward the front (the side the stair and the photos face), y up,
0 at the footprint's centroid. A two-storey block 92 by 46 ft (Sanborn 2), its centre 54 ft wide carried out front
and back by tall porticoes (Sanborn 1=2) about 14 ft deep.
"""
import math

ORIGIN = (7636675.82901417, 689387.80647147)   # EPSG:2913 ft: the Sanborn footprint's centroid = model (0, 0)
ROT = 121.85                                     # ccw degrees of the model x axis (the long side's bearing)
HX, HZ = 46.0, 23.0     # main block half-length and half-depth
CX = 27.0               # half-width of the centre (and its porticoes)
PZ = 37.0               # porticoes' outer face
COLS = [-24.0, -14.4, -4.8, 4.8, 14.4, 24.0]   # six columns across each portico, the outer pair against its side walls
COLZ = 35.0             # column centres


def to_world(x, z):
    a = math.radians(ROT)
    return (ORIGIN[0] + x * math.cos(a) + z * math.sin(a), ORIGIN[1] + x * math.sin(a) - z * math.cos(a))


def outline():
    return [(-HX, -HZ), (-CX, -HZ), (-CX, -PZ), (CX, -PZ), (CX, -HZ), (HX, -HZ),
            (HX, HZ), (CX, HZ), (CX, PZ), (-CX, PZ), (-CX, HZ), (-HX, HZ)]


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(114)
    mo = Polygon([to_world(x, z) for x, z in outline()])
    print('area', round(mo.area), 'sanborn', round(san.area), 'IoU', round(mo.intersection(san).area / mo.union(san).area, 4),
          'hausdorff', round(mo.hausdorff_distance(san), 1))

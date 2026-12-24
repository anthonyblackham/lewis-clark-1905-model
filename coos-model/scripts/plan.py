"""Plan of the Coos County Building (expo feature 103, ground plan no. 111, earlier no. 50).

The June 1905 Sanborn footprint ("Coos Co. Buildg.", frame, 1 storey; expo-model.gpkg feature 103), read in the
building's own axes and made symmetric: x along the front toward the west (to the right, seen from the court), z out of
the front (north, toward Columbia Court), y up, 0 at the centre of the main block. A 62 x 50 ft block with an entrance bay
19.5 ft wide carried 9.6 ft out from the front's centre over an open porch.
"""
import math

ORIGIN = (7636763.2, 689311.3)   # EPSG:2913 ft: the main block's centre = model (0, 0)
ROT = 178.5                      # ccw degrees of the model x axis (the front runs at bearing 271.5, toward the west)
HX, HZ = 31.0, 25.2              # main block half-length and half-depth
BX, BZ = 9.75, 9.6               # entrance bay half-width and how far it stands out of the front


def to_world(x, z):
    a = math.radians(ROT)
    return (ORIGIN[0] + x * math.cos(a) + z * math.sin(a), ORIGIN[1] + x * math.sin(a) - z * math.cos(a))


def outline():
    return [(-HX, -HZ), (HX, -HZ), (HX, HZ), (BX, HZ), (BX, HZ + BZ), (-BX, HZ + BZ), (-BX, HZ), (-HX, HZ)]


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(103)
    mo = Polygon([to_world(x, z) for x, z in outline()])
    print('area', round(mo.area), 'sanborn', round(san.area), 'IoU', round(mo.intersection(san).area / mo.union(san).area, 4),
          'hausdorff', round(mo.hausdorff_distance(san), 1))

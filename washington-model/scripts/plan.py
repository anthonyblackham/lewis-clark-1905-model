"""Plan of the Washington State Building (expo feature 150, ground plan no. 11).

The June 1905 Sanborn footprint (expo-model.gpkg feature 150), read off the sheet in the building's own axes and
made symmetric: x along the front (the north face, x toward the west end), z out of the front (north), y up,
0 at the footprint's centre. A two-storey block 172 by 134.5 ft (Sanborn 2, 40 ft): a long two-storey porch across
the middle of each long face between corner pavilions, its back wall 11.7 ft in and 22.5 ft in at the centre;
an end wing 89 ft wide, 11.5 ft out from each end, with its own short porch in the middle.
"""
import math

ORIGIN = (7636177.6, 689881.95)   # EPSG:2913 ft: the Sanborn footprint's centre = model (0, 0)
ROT = 180.28                      # ccw degrees of the model x axis (x runs west along the north front)
HX, HZ = 86.1, 67.25    # main block half-length and half-depth
CW = 31.7               # the corner pavilions' width along the long faces
PX = HX - CW            # the long porches' half-length (54.4)
PD1, PD2 = 11.7, 22.5   # the long porches' depth: at the ends and in the centre
PCX = 24.6              # half-width of the porch's deeper centre
WX, WZ = 97.6, 44.5     # the end wings: outer face and half-width
EP = 13.8               # the end porches' half-width (their back wall is the main block's end wall)
NCOL = 10               # columns across each long porch (OHS bb000381)


def to_world(x, z):
    a = math.radians(ROT)
    return (ORIGIN[0] + x * math.cos(a) + z * math.sin(a), ORIGIN[1] + x * math.sin(a) - z * math.cos(a))


def outline():
    return [(HX, HZ), (HX, WZ), (WX, WZ), (WX, -WZ), (HX, -WZ), (HX, -HZ),
            (-HX, -HZ), (-HX, -WZ), (-WX, -WZ), (-WX, WZ), (-HX, WZ), (-HX, HZ)]


def cols():
    """Column centres along a long porch: NCOL evenly over the porch, the outer pair just in from the pavilions."""
    a = PX - 8.0   # an anta at each pavilion, about a bay's width short of the first column (BB381)
    return [-a + 2 * a * k / (NCOL - 1) for k in range(NCOL)]


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(150)
    mo = Polygon([to_world(x, z) for x, z in outline()])
    print('area', round(mo.area), 'sanborn', round(san.area), 'IoU', round(mo.intersection(san).area / mo.union(san).area, 4),
          'hausdorff', round(mo.hausdorff_distance(san), 1))

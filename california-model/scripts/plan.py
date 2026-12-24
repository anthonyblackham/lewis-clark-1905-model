"""Plan of the California State Building (expo feature 154, ground plan no. 10).

Outline from the June 1905 Sanborn footprint (expo-model.gpkg buildings feature 154). The Sanborn sheet is drawn
square to the compass here, so the plan is read in its own axes: x = sheet right = south, z = sheet down = west,
0 at the footprint's centroid. A cross plan:
  - the east arm (the Mission front, facing the Oriental Building), 2 storeys, with a 3-storey corner tower at each
    front corner;
  - the crossing, 2 storeys, with the tall centre block (Sanborn 1=3) rising out of it;
  - the north arm, 2 storeys, with a 3-storey tower at each outer corner;
  - the south arm, 2 storeys, with the 4-storey octagonal tower at its south-east corner;
  - the west arm: a 2-storey core with its end gable (UW AWC2815), between 1-storey arcades on posts.
"""
ORIGIN = (7636079.24127054, 689667.87030921)   # EPSG:2913 ft: the Sanborn footprint's centroid = model (0, 0)

OUTLINE = [   # the Sanborn footprint in (x, z), lightly squared
    (-19.3, 104.8), (-19.3, 97.0), (-36.1, 97.0), (-36.1, 43.9), (-45.3, 43.9), (-45.3, 28.4), (-98.7, 28.4),
    (-98.7, 12.6), (-95.1, 12.6), (-95.1, -19.0), (-99.6, -19.0), (-99.6, -43.1), (-77.1, -43.1), (-77.1, -41.0),
    (-45.8, -41.0), (-45.8, -49.7), (-29.9, -49.7), (-29.9, -90.4), (-31.2, -90.4), (-31.2, -101.6),
    (34.2, -101.6), (34.2, -90.9), (32.0, -90.9), (32.0, -48.1), (45.9, -48.1), (45.9, -32.5), (79.3, -32.5),
    (79.3, -37.4), (101.6, -37.4), (101.6, -16.5), (97.1, -16.5), (97.1, 16.6), (99.8, 16.6), (99.8, 34.7),
    (81.9, 34.7), (81.9, 29.9), (45.6, 29.9), (45.6, 43.4), (35.8, 43.4), (35.8, 97.6), (18.1, 97.6),
    (18.1, 104.8)]

EAST = (-29.9, 32.0, -101.6, -48.1)      # east arm: x0, x1, z0, z1
CROSS = (-45.8, 45.9, -49.7, 43.4)       # the crossing
CENTRE = (-24.2, 24.3, -29.3, 19.2)      # the tall centre block (Sanborn 1=3, dashed)
NORTH = (-99.6, -45.8, -41.0, 28.4)      # north arm
SOUTH = (45.6, 101.6, -32.5, 29.9)       # south arm
WEST_CORE = (-19.3, 18.1, 43.4, 104.8)   # west arm: the 2-storey core
WEST_LOGGIA = ((-36.1, -19.3), (18.1, 35.8), 43.4, 97.0)   # the 1-storey arcades either side
FRONT_TOWERS = [(-26.2, -96.1), (28.0, -96.1)]   # Sanborn marks (-26.2, -97.6), (27.3, -97.3)
NORTH_TOWERS = [(-91.7, -35.0), (-91.9, 20.5)]   # Sanborn marks (-91.7, -36.0), (-91.9, 22.5)
OCT_TOWER = (90.5, -27.0)                         # Sanborn mark (88.9, -30.2): the 4-storey octagon
TS = 7.0                                          # half-width of the square towers


def to_world(x, z):
    """x south, z west -> EPSG:2913 (e, n)."""
    return (ORIGIN[0] - z, ORIGIN[1] - x)


def outline():
    return list(OUTLINE)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(154)
    mo = Polygon([to_world(x, z) for x, z in outline()])
    print('area', round(mo.area), 'sanborn', round(san.area), 'IoU', round(mo.intersection(san).area / mo.union(san).area, 4),
          'hausdorff', round(mo.hausdorff_distance(san), 1))

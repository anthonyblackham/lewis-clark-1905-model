"""Plan of the Oriental Building (expo feature 128, ground plan no. 2; the Sanborn's "Oriental Palace").

Outline from the June 1905 Sanborn footprint (expo-model.gpkg buildings feature 128), read in the building's own
axes and made symmetric about its long axis; checked against the Official Catalogue main floor plan n128.
  - The hall, 2 storeys, 127 ft wide, from the entrance end (plan left) to the transept.
  - Corner pavilions at the entrance end, projecting 17 ft from each long side, with a 3-ft centre bay. Each carries
    two small towers (Sanborn tower marks).
  - The entrance end: the hall's end wall, with the entrance frontispiece (two piers and a recessed arch) in its
    middle.
  - The transept, projecting 17 ft each side, with a 3-ft centre (door) bay and a small tower at each corner.
  - The apse: a half circle of 50 ft radius beyond the transept.

Frame (ft): x along the building toward the apse (plan right), 0 at the Sanborn footprint's centroid;
z across it, toward the plan's bottom side (the side the fair-time photos from the grand stair look at). Y up.
The Sanborn footprint's long axis points 123.2 deg ccw from east (x), so the plan's top side faces north-east.
"""
import math

ROT = 123.19756579221647           # degrees ccw from east of the +x axis
ORIGIN = (7636396.56861734, 689572.96337132)   # EPSG:2913 ft: the Sanborn footprint's centroid = model (0, 0)

HW = 63.5                          # hall half-width (long walls)
PW = 80.5                          # pavilion and transept faces
BW = 83.8                          # their 3-ft centre bays
E0 = -143.0                        # entrance end: the pavilions' end faces
E1 = -138.0                        # the end wall between pavilion and frontispiece
EP = -146.0                        # the frontispiece piers' faces
EA = -142.0                        # the arch recess face
PV = (16.0, 26.0)                  # frontispiece piers: |z| range
PAV = (E0, -94.9)                  # pavilions along x
PAVB = (-127.7, -107.9)            # pavilion centre bays
TR = (61.0, 110.3)                 # transept along x
TRB = (76.1, 94.0)                 # transept centre bays (the doors)
AC, AR = 111.0, 50.0               # apse centre (x) and radius
PAV_TOWERS = (-135.5, -100.7)      # x of the two towers on each pavilion (Sanborn)
TR_TOWERS = (68.5, 103.8)          # x of the towers on each end of the transept (Sanborn)
TOWER_Z = 74.0                     # |z| of the towers' centres (Sanborn 72.5-75.4)
APSE_DOOR = (AC + AR * math.cos(math.radians(10)), 0.0)   # the middle facet's centre
SIDE_DOORS = (-58.9, 17.7)         # catalogue plan n128: the doors at the cross aisles, each long side


def half_outline():
    """The z >= 0 half, from the entrance end's axis round to the apse's axis."""
    p = [(EA, 0), (EA, PV[0]), (EP, PV[0]), (EP, PV[1]), (E1, PV[1]), (E1, 61.6), (E0, 61.6), (E0, PW),
         (PAVB[0], PW), (PAVB[0], BW), (PAVB[1], BW), (PAVB[1], PW), (PAV[1], PW), (PAV[1], HW),
         (TR[0], HW), (TR[0], PW), (TRB[0], PW), (TRB[0], BW), (TRB[1], BW), (TRB[1], PW), (TR[1], PW),
         (TR[1], AR - 0.5)]
    for k in range(1, 5):                     # nine 17-ft facets round the apse, the door in the middle one (OSU set049
        a = math.radians(90 - 20 * k)         # slide 014, camera-matched: its pilasters fall on nine bays, not twelve)
        p.append((AC + AR * math.cos(a), AR * math.sin(a)))
    return p


def outline():
    h = half_outline()
    return h + [(x, -z) for x, z in reversed(h[1:-1])]


def to_world(x, z):
    a = math.radians(ROT)
    return (ORIGIN[0] + x * math.cos(a) + z * math.sin(a), ORIGIN[1] + x * math.sin(a) - z * math.cos(a))


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    _, _, san = place.sanborn(128)
    mo = Polygon([to_world(x, z) for x, z in outline()])
    print('area', round(mo.area), 'sanborn', round(san.area), 'IoU', round(mo.intersection(san).area / mo.union(san).area, 4),
          'hausdorff', round(mo.hausdorff_distance(san), 1))

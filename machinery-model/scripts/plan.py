"""Plan of the Machinery, Electricity and Transportation Building (expo feature 21, ground plan no. 6).

Outline from the June 1905 Sanborn footprint (expo-model.gpkg buildings feature 21) read in its own axes, checked
against the Official Catalogue floor plan n84 (the plan's top is the back wall, east; its left is north):
  - the main hall, 2 storeys (Sanborn 1=2, 40 ft to eaves, 60 ft to the top of the roof), about 100 ft deep along
    the whole length;
  - two wings of 1 1/2 storeys (Sanborn 1=1 1/2) reaching west from its ends, so the court front is a U;
  - the W.C. behind the back wall (Sanborn "W.C."; the plan's MEN / WOMEN bay); the shed beside it is left out
    (author, 2026-12-14);
  - the Farming Machinery Exhibits along the north end, open-walled (dashed on the Sanborn), between the building's
    north wall and the street line, which runs skew. Its width follows the plan's North Side Annex: 32 ft at the
    back, 28 ft at the front.

Frame (ft): x along the building, south +, 0 at the middle of the main hall; z from the back (east) wall, west +,
so the main hall's court front is at z = DEPTH and the wing fronts at z = WING_Z. Y up. Plan top = east.
Sanborn axes: xs east from 7637800, ys north from 690000 (the building is almost square to the grid).
"""
XB = 202.5                      # Sanborn xs of the back wall
YC = (535.5 - 9.0) / 2          # Sanborn ys of the main hall's middle: north end 535.5 (street line), south -9
NORTH_E, NORTH_W = 503.5, 478.4  # Sanborn ys of the building's north wall at the back and at the wing front
STREET_E, STREET_W = 535.5, 506.4


def S(xs, ys):
    """Sanborn axes -> model (x, z)."""
    return (YC - ys, XB - xs)


DEPTH = XB - 102.3              # main hall depth, 100.2
WING_Z = XB - 2.4               # wing fronts, 200.1
MAIN_N, MAIN_S = YC - 497.0, YC + 9.0   # main hall ends (north end squared at the mean of the skew north wall)
WING_S = (YC - 100.6, YC - 5.7)  # south wing, x range
WING_N = (YC - 485.0, YC - 378.1)  # north wing, x range (north end squared)
CX = YC - 240.0                 # centre of the court front between the wings: the entrance and its gable
WC = (YC - 261.0, YC - 214.0, -21.0)   # W.C.: x range, back face z
SHED = (YC - 364.0, YC - 310.0, -31.0)  # the shed (not modelled)


def main_xz():
    return [(MAIN_N, 0), (MAIN_S, 0), (MAIN_S, DEPTH), (MAIN_N, DEPTH)]


def wing_xz(xr):
    return [(xr[0], DEPTH), (xr[1], DEPTH), (xr[1], WING_Z), (xr[0], WING_Z)]


def farm_xz():
    """The open-walled farming machinery shed: north wall of the building to the street line."""
    return [S(XB, STREET_E), S(XB, NORTH_E), S(2.4, NORTH_W), S(2.4, STREET_W)]


def wc_xz():
    return [(WC[0], WC[2]), (WC[1], WC[2]), (WC[1], 0), (WC[0], 0)]


def outline():
    """The whole Sanborn outline (without the shed) for placing on the footprint."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    u = unary_union([Polygon(p) for p in (main_xz(), wing_xz(WING_S), wing_xz(WING_N), farm_xz(), wc_xz())]).buffer(0.01)
    return list(u.exterior.coords)[:-1]


if __name__ == '__main__':
    print('main', MAIN_N, MAIN_S, 'depth', DEPTH, 'wings', WING_S, WING_N, 'to', WING_Z, 'centre', CX)
    print('farm', [tuple(round(v, 1) for v in p) for p in farm_xz()])

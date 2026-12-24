"""Plan of the American Inn (expo feature 328, ground plan no. 39), read from the June 1905 Sanborn, sheet 2.

Plan frame (u, v) in feet, as on the gridded review image `review/sanborn_grid.jpg`: u along the lake front toward the
east (bearing 78.5), v toward the back (the hillside, bearing 168.5); the lake front (Esplanade) faces bearing 348.5.
The sheet was fitted to the footprint layer by a similarity (IoU 0.988 on the tinted outline).

The building is a comb, not a ring round one courtyard (author, from the hillside view): a front range on the lake,
a back range on the hill, side ranges, and two inner ranges running front to back between long light wells
("Earth on planked areas"). Corner pavilions (Sanborn "3"), the ranges "2", the dining room "1" with two 7 ft
skylights, the kitchen "1 = 1 1/2", one-storey verandahs round the outside, eaves marked 35 ft.
"""
import math

O = (7634342.876, 690581.259)            # EPSG:2913 ft of plan (0, 0)
EU = (0.97987, 0.19936)                  # world step per +1 ft of u
EV = (0.19936, -0.97987)                 # world step per +1 ft of v


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


# ---- walls of the building proper (outer faces), from the gridded sheet
FRONT, BACK = -142.0, 165.0              # front and back range outer walls
LEFT, RIGHT = -222.0, 214.0              # west and east outer walls (the east side has jogs; see RIGHT_JOGS)
RANGE_D = 41.0                           # depth of the front and back ranges (court wall at -101 / 124)
PAV = {                                   # corner pavilions (3 storeys), each about 54 x 46
    'front_w': rect(-224.0, -169.0, -148.0, -102.0), 'front_e': rect(162.0, 216.0, -146.0, -102.0),
    'back_w': rect(-224.0, -169.0, 121.0, 166.0), 'back_e': rect(160.0, 215.0, 125.0, 171.0),
}
FRONT_CENTRE = rect(-48.0, 44.0, -147.0, -102.0)     # centre pavilion behind the portico
PORTICO = rect(-30.0, 26.0, -163.0, -147.0)          # two-storey portico (width from the photos, to fit)
BACK_CENTRE = rect(-20.0, 41.0, 160.0, 169.0)        # the back's centre projection
RANGES = {                                            # roofed ranges between the outer ring and the wells
    'front': rect(-169.0, 162.0, FRONT, -101.0),
    'back': rect(-169.0, 160.0, 124.0, BACK),
    'west': rect(LEFT, -179.0, -102.0, 121.0),
    'east': rect(134.0, RIGHT, -102.0, 125.0),         # hotel lobby & sitting rooms, about 80 ft deep
    'inner1': rect(-7.0, 25.5, -20.0, 124.0),
    'inner2': rect(73.0, 106.5, -20.0, 124.0),
}
DINING = rect(-52.0, 73.0, -101.0, -20.0)             # one storey, two skylights
SKYLIGHTS = [rect(-37.5, -24.0, -95.0, -45.0), rect(43.5, 57.0, -95.0, -45.0)]
KITCHEN = rect(-153.0, -55.0, -68.0, 48.0)            # one storey with a 1 1/2 storey centre
KITCHEN_HIGH = rect(-133.0, -73.0, -60.0, 35.0)
LAUNDRY = rect(-136.0, -62.0, 70.0, 108.0)            # laundry and boiler house (the stack)
WELLS = [rect(-179.0, -55.5, -101.0, 122.0), rect(-55.5, -7.0, -20.0, 122.5), rect(25.5, 73.0, -18.5, 124.0),
         rect(106.5, 134.0, -65.0, 124.5)]
VERANDAH_OUT = 21.0                                   # one-storey verandah depth outside the walls


def footprint():
    """Union of all roofed parts plus the verandah band: compare with the Sanborn outline."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    parts = list(PAV.values()) + [FRONT_CENTRE, PORTICO, BACK_CENTRE, DINING, KITCHEN, LAUNDRY] + list(RANGES.values())
    body = unary_union([Polygon(p) for p in parts])
    return body, body.envelope.buffer(0)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('scripts', 1)[0] + '../building-kit')
    import place
    from shapely.geometry import Polygon
    body, _ = footprint()
    from shapely.ops import unary_union
    outer = unary_union([Polygon(g.exterior) for g in getattr(body, 'geoms', [body])]).buffer(VERANDAH_OUT, join_style=2)
    outer = max(getattr(outer, 'geoms', [outer]), key=lambda g: g.area)
    w = Polygon([to_world(*p) for p in outer.exterior.coords])
    _, _, san = place.sanborn(328)
    print('outline with verandahs: area', round(w.area), 'sanborn', round(san.area),
          'IoU', round(w.intersection(san).area / w.union(san).area, 4), 'hausdorff', round(w.hausdorff_distance(san), 1))


# ---- the author's own trace (2026-12-18) is the plan source: qgis/expo-model.gpkg layer sanborn_structures.
# fid 60 main block (3 storeys, one polygon with the three wells as holes); 61/63/65/67 one-storey verandahs
# (back, east x2, front; none on the west, water side); 62/64/66 two-storey porches (back, east, front centre);
# 72 dining room (1) with skylights 73/74; 71 kitchen (1) with its 69 centre (1 1/2); 68 laundry and boiler (1);
# 70 lobby stair block (1 1/2); 76 one-storey block behind it (added by the author 2026-12-18); 75 one-storey L at the head of the east well. fid 61 has no building_id set.
USER_FIDS = list(range(60, 77))


def user_parts():
    """[(fid, stories, note, shapely geometry in plan (u, v) ft)] from the author's sanborn_structures trace."""
    import sqlite3
    import numpy as np
    from shapely.ops import transform
    kit = __file__.rsplit('american-inn-model', 1)[0] + 'building-kit'
    import sys
    sys.path.insert(0, kit)
    import place
    c = sqlite3.connect(place.GPKG)
    Mi = np.linalg.inv(np.array([EU, EV]).T)
    def w2p(x, y, z=None):
        uv = (np.c_[np.atleast_1d(x), np.atleast_1d(y)] - np.array(O)) @ Mi.T
        return uv[:, 0], uv[:, 1]
    out = []
    for fid in USER_FIDS:
        st, g, note = c.execute('select stories, geom, note from sanborn_structures where fid = ?', (fid,)).fetchone()
        out.append((fid, st, note, transform(w2p, place.gpkg_geom(g))))
    return out

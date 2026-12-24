"""The fair's ground round the building, as a spot surface for scripts/terrain_cuts.py. Heights: city datum, in the building's (u, w) frame.

Garden side: the Grand Court's sloping plane (sunken-gardens-model/scripts/court.py; 86.9 at the middle). SPOTS below were written when the
court stood at a level 85.5: placement() raises the ones on it. North-east side 1.2 ft higher than then (it was 85.5; January 1905 photo b225 00743 has the north-east side the same). South-east end 88:
U1556 (ground 2.4-2.8 ft over the garden side's at the wall, and as high under the photographer 180 ft out) and the
Sanborn's 88. The chained lawn off that end lies as high (2 ft over Y = 0): there the urn's place in U1556 and its bearing in JW130 cross. North-west end 87 (the Sanborn's two spots). Outside the ring's pins the ground stays as it was.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'foreign-model/scripts'))
import foreign_ground  # noqa: E402

COURT = foreign_ground._court()

SPOTS = [(0, 34, 88), (4, 15, 88), (4, 60, 88), (4, 100, 87.8), (4, 150, 87.5), (4, 193, 88), (2, 217, 87.6),                 # south-east wall
         (-30, 40, 88), (-30, 100, 87.8), (-30, 150, 87.6), (-28, 193, 87.6), (-70, 40, 88), (-70, 100, 87.5),
         (-105, 60, 87.6), (30, 6, 87.0), (58, 6, 86.0), (100, 6, 85.6), (240, -2, 85.5), (380, 6, 85.5), (430, 6, 85.7), (466, 6, 86.6),
         (478, 34, 87), (478, 75, 87), (478, 113, 87), (478, 150, 87), (478, 193, 87), (476, 218, 86.8), (494, 40, 87), (494, 113, 87), (494, 190, 87),
         (30, 222, 86.8), (60, 220, 86), (100, 216, 85.6), (150, 216, 85.5), (190, 230, 85.5), (240, 232, 85.5), (290, 230, 85.5), (340, 216, 85.5), (400, 216, 85.6), (440, 222, 86.2),
         (100, 240, 85.6), (240, 245, 85.5), (380, 240, 85.7)] + [(u, w, 86.0) for u in (60, 150, 240, 330, 420) for w in (50, 113, 180)]      # last: under the floor
SPOTS += [(u, w, 88.7) for u, w in ((-82, 2), (-118, 2), (-153, 2), (-153, 26), (-118, 30), (-118, 48), (-87, 40), (-87, 69), (-50, 60), (-50, 20))]
RING = [(-176, 30), (-172, -14), (-140, -20), (-75, -20), (60, -20), (90, 1), (400, 1), (440, -14), (495, -14), (522, 0), (524, 113), (522, 235), (500, 272), (400, 285), (240, 288),
        (60, 285), (-10, 272), (-50, 222), (-50, 148), (-100, 112), (-150, 62)]      # stops 15 ft short of the police row (f64-f366, grade 85)


# The lawns (feet, building frame). The strip round the building is a plain band, broken only at its own doors (author, 2026-12-22): 23 ft deep at the wall on the
# south-east end (U1556), assumed the same all round. The chained lawn's 18 posts are U1556's, on the ground at 88.7.
BAND = (-14., -9., 489.6, 236.2)
DOORS = [(u0, w - 9, u1, w + 9) for u0, u1 in ((-20, 20), (457, 500)) for w in (34.45, 192.75)] + [(u - 9.5, w0, u + 9.5, w1) for u in (126.1, 351.5) for w0, w1 in ((-15, 18), (209, 243))] + [(213.5, w0, 264.1, w1) for w0, w1 in ((-15, 12), (215, 243))]
LAWN_Y = 1.8
_side = lambda a, b, n: [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]      # noqa: E731
C1, C2, C3, C4 = (-153.5, 1.6), (-153.5, 26.5), (-85.5, 69.0), (-81.8, 1.6)
POSTS = _side(C1, C2, 2) + _side(C2, C3, 6) + _side(C3, C4, 5) + _side(C4, C1, 5)
URN = (-103.0, 28.6)


def level(u, w, h, e, n):
    if h >= 87: return h                                                      # the Sanborn's own spots
    if w > 200 or 40 < w < 200: return min(87., h + 1.2)
    x, z = COURT.plan.from_world(e, n); return round(max(COURT.ground(x, z), 86.2), 2)


def placement(pl):
    t = math.radians(pl['rotation_ccw_deg'])

    def world(u, w):
        x, z = u - 238.8, w - 113.6
        return [round(pl['origin_e'] + math.cos(t) * x + math.sin(t) * z, 2), round(pl['origin_n'] + math.sin(t) * x - math.cos(t) * z, 2)]
    ring = [world(*p) for p in RING]
    from shapely.geometry import Polygon, box
    from shapely.geometry.polygon import orient
    band = box(*BAND).buffer(-10).buffer(10, quad_segs=8); lawn = Polygon([C1, C2, C3, C4]).buffer(-7).buffer(5.8, quad_segs=8)
    R = lambda q: [world(*c) for c in orient(q).exterior.coords]      # noqa: E731
    grass = {'grass_polygons_2913': [R(band), R(lawn)], 'path_polygons_2913': [R(box(*d)) for d in DOORS], 'no_door_cuts_2913': [R(band.buffer(1)), R(lawn.buffer(1))],
             'lawn_replaced_2913': [R(box(-122, -10, -30, 95))]}
    return {**grass, 'spot_surfaces_2913': [{'ring': ring, 'spots': [[*world(u, w), level(u, w, h, *world(u, w))] for u, w, h in SPOTS], 'pins': [ring + ring[:1]], 'feather_ft': 12.0, 'grade_order': 5}]}

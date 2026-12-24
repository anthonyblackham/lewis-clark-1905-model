"""The court ground along the Machinery Building's front at the fair, as a spot surface for scripts/terrain_cuts.py.
City datum, in the plan.py frame (x along the building, south +; z west + from the back wall).

Everywhere else the ground is the 1902 survey: JWpic-000125 (fair time), read at the feet of the people in it, keeps
within a foot or two of it across the court. Along the front wall the same photo and UO b225 00775 (26 Feb 1905) put the
ground a little under the survey in the middle, by the entrance steps.

Concourse Plaza's lawns (lawns()) follow the two photographs that look along it (JW125 and UO b228 00107), tidied into plain
curves about the statue (author, 2026-12-22): an oval lawn under the statue with gravel all round it, a straight walk from there to
the entrance with a lawn on each side up to the building, a crescent and a larger lawn to the west. The small lawn north-east of
the crescent mirrors the southern one and is partly assumed. The 1905 ground plan is simpler (one round and one square lawn).
The author's own lawns in qgis/walks.gpkg are only read; 'lawn_replaced_2913' leaves them out here."""
import numpy as np

import plan

Y0 = 68.3           # model Y 0: the level that puts both photos' ground line on the survey along the wall (+-1 ft)
D = plan.DEPTH
SPOTS = [(-104, D + 3, 65.0), (-60, D + 3, 65.4), (-12, D + 3, 66.6), (10, D + 14, 67.0), (24, D + 14, 67.3), (45, D + 14, 67.9), (58, D + 3, 68.9), (112, D + 3, 70.6),
         (152, D + 8, 71.9)]
SPOTS += [(x, D - 12, h) for x, h in ((-104, 65.0), (-60, 65.4), (-12, 66.6), (24, 67.4), (58, 68.9), (112, 70.6), (150, 71.9))]      # under the floor
STATUE, STATUE_FT = (24.8, 309.6), 73.0       # the pedestal's foot: the photos give 74 to 76, the 1902 survey 70.5; a low rise in the lawn

WALKS = [[(760, 228), (904, 228), (904, 253), (760, 253)], [(800, 342), (904, 342), (904, 363), (800, 363)], [(800, 116), (904, 116), (904, 136), (800, 136)],
         [(436, 300), (454, 304), (451, 324), (436, 324)],
         [(1040, 180), (1060, 180), (1060, 384), (1018, 384), (1018, 344), (1040, 344)]]      # to the entrance and the two corner doors; the ragged end of Mining's strip; along the back fence


def lawns():
    """E - 7637000, N - 690000"""
    from shapely import affinity
    from shapely.geometry import Point, Polygon, box
    C = (693, 238); oval = lambda a, b: affinity.scale(Point(C).buffer(1, quad_segs=48), a, b)      # noqa: E731
    disc = lambda r: Point(C).buffer(r, quad_segs=48)      # noqa: E731
    rnd = lambda q, r: q.buffer(-r).buffer(2 * r, quad_segs=10).buffer(-r, quad_segs=10)      # noqa: E731
    sector = lambda a0, a1, r0, r1: disc(r1).difference(disc(r0)).intersection(Polygon([C] + [(C[0] + 400 * np.cos(np.radians(a)), C[1] + 400 * np.sin(np.radians(a))) for a in np.linspace(a0, a1, 9)]))      # noqa: E731
    east = lambda n0, n1: box(728, n0, 903, n1).difference(oval(58, 44))      # noqa: E731
    return {'statue': oval(40, 26),
            'north-east': rnd(east(253, 342), 12), 'south-east': rnd(east(136, 228), 12),
            'south': rnd(sector(248, 279, 62, 126), 9), 'north': rnd(sector(81, 112, 62, 112), 9), 'crescent': rnd(sector(141, 205, 62, 127), 9),
            'mining': Polygon([(455, 308), (492, 314), (489, 331), (452, 325)]),      # the strip left of Mining's entrance, like the one on its right
            'west': rnd(Polygon([(418, 284), (560, 304), (580, 150), (484, 150)]).difference(disc(147)), 12)}


REPLACED = [(484, 118), (800, 118), (858, 136), (858, 342), (800, 342), (484, 312), (410, 290)]      # the traced lawns left out here
RING = [(-114, D - 25), (161, D - 25), (161, D + 50), (-114, D + 50)]


def placement():
    w = lambda x, z: [round(7637800 + plan.XB - z, 2), round(690000 + plan.YC - x, 2)]      # noqa: E731
    R = [w(*p) for p in RING]
    G = lambda r: [[round(7637000. + e, 2), round(690000. + n, 2)] for e, n in r]      # noqa: E731
    L = [G(q.simplify(.1).exterior.coords) for q in lawns().values()]
    se, sn = w(*STATUE); ring = [[se + 34 * np.cos(a), sn + 30 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 24, endpoint=False)]
    rise = {'ring': ring, 'spots': [[se + a, sn + b, STATUE_FT] for a in (-13, 0, 13) for b in (-6.5, 0, 6.5)], 'pins': [ring + ring[:1]], 'feather_ft': 6.0, 'grade_order': 4}
    return {'spot_surfaces_2913': [{'ring': R, 'spots': [w(x, z) + [h] for x, z, h in SPOTS], 'pins': [R + R[:1]], 'feather_ft': 10.0, 'grade_order': 4}, rise],
            'not_built_2913': [G([(1003.4, 309), (1040, 309), (1040, 366), (1003.4, 366)])],      # the Sanborn's shed, left out (author): ground
            'grass_polygons_2913': L, 'path_polygons_2913': [G(q) for q in WALKS], 'lawn_replaced_2913': [G(REPLACED)], 'no_door_cuts_2913': L}

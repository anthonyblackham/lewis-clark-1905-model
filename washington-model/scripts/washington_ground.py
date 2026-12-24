"""The ground round the Washington Building: one smooth surface, its lawns and walks (2026-12-22, replaces the model's own turf pad and
the two turf mounds terraces-model stood under it).

Plan feet (plan.py: x west, z north), heights above the model's Y = 0 (105.5 ft city datum). What the photos give:
  - east end: JW119 and PH75 (b216_00075, the EAST end from the north-east) cross within 0.5 ft at the stair's foot, (-116.4, 13.3) at
    -2.8. The lawns either side meet the wall at 5.6 and run down to the walk; their outer edges are JW119's.
  - north front: BB381's white base stands on ground at -7 to -8; a walk with a rail runs along the foot of the broad flight.
  - west end: BB381 has the base's foot at -1 to -1.4 and the stair's end at about -5.5.
  - south porch: JW119 shows a few low steps the whole length of the porch, straight off the road.
Assumed: the south-west corner, the west lawn's levels and the walks' widths past the photos' edges.
"""
import plan

W = plan.to_world
HX, HZ, WX, WZ, PX = plan.HX, plan.HZ, plan.WX, plan.WZ, plan.PX
EAST_FOOT, WEST_FOOT, SOUTH_FOOT = -2.8, -4.8, 5.3
# outer edges of the two east lawns (JW119), with the ground there
SE_EDGE = [(-57, -72, 4.0), (-80, -69, 2.9), (-95, -63, 1.9), (-107, -40, 0.7), (-109, -18, -1.6)]
NE_EDGE = [(-110, 17, -3.2), (-121, 32, -4.0), (-123, 60, -6.2), (-112, 73, -7.0), (-93, 81, -7.4), (-60, 88, -7.8)]
# walks: centre line with levels, width
EAST_WALK = [(-113.4, -80, 2.0), (-114.5, -48, 0.9), (-117.5, -22, -1.4), (-123, 0, -2.8), (-127, 18, -3.4), (-133, 45, -5.4), (-136, 68, -7.0), (-139, 82, -8.0)]
NORTH_WALK = [(-134, 68, -7.0), (-118, 81, -7.4), (-92, 89, -7.8), (-55, 96, -8.0), (0, 97, -8.0), (55, 96, -8.0), (95, 88, -8.0), (127, 80, -8.6), (172, 76, -11.6)]
WEST_WALK = [(127, 80, -8.6), (127, 45, -6.6), (127, 0, -4.8), (127, -40, -3.2), (125, -78, -1.4)]
WALK_W = 12.0
WALLS = [(-WX - .6, z, 5.6) for z in (-44, -30, -16)] + [(-WX - .6, z, 5.4) for z in (16, 30, 44)] + [(-HX - .6, -50, 5.6), (-HX - .6, -60, 5.0), (-HX - .6, -67, 4.0)] + \
        [(-72, -HZ - .6, 4.4), (-90, -36, 5.4), (-90, 36, 5.2), (-78, -58, 4.8), (-HX - .6, 50, 4.2), (-HX - .6, 59, -1.5), (-HX, HZ + .8, -5.5), (-70, HZ + .8, -7.0), (-45, HZ + .8, -7.4), (45, HZ + .8, -7.2), (70, HZ + .8, -6.4),
         (HX + .6, HZ + .8, -5.2)] + [(HX + .6, 52, -3.6), (WX + .6, 44, -2.6), (WX + .6, 24, -1.4), (WX + .6, 0, -1.0), (WX + .6, -17, -0.8), (WX + .6, -44, 0.4),
         (HX + .6, -56, 2.4), (HX + .6, -67, 3.6), (72, -HZ - .6, 4.6)]
SOUTH = [(x, z, y) for x, a, b in ((-54, 5.0, 3.6), (-27, 5.3, 4.0), (0, 5.3, 4.0), (27, 5.3, 3.9), (54, 5.1, 3.6), (80, 3.6, 2.4), (-85, 2.8, 2.6)) for z, y in ((-76, a), (-92, b))] + [(105, -76, 0.2), (105, -92, 0.3)] + \
        [(-64, -79, 3.4), (-72, -73, 3.5), (-80, -76, 2.7), (-88, -74, 2.4), (-96, -70, 2.0), (-104, -56, 1.5), (-110, -66, 1.7), (-112, -86, 2.0), (-126, -72, 1.5)]      # the road's bend at the south-east corner
UNDER = [(x, z, 2.0 if x < 40 else 0.0) for x in (-60, -20, 20, 60) for z in (-40, 0)] + [(x, 40, -3.0) for x in (-60, -20, 20, 60)]      # under the floors
LAWNW = [(148, 40, -8.2), (148, 0, -5.6), (148, -40, -3.8)]
NORTH = [(x, z, y) for x in (-55, 0, 55) for z, y in ((104, -8.2), (118, -15.0))]
RING = [(-138, -60), (-138, 78), (-84, 110), (-70, 134), (68, 134), (120, 118), (178, 92), (178, -60), (150, -84), (128, -106), (-50, -106), (-100, -100), (-122, -84)]


def _strip(line, w):
    from shapely.geometry import LineString
    return LineString([p[:2] for p in line]).buffer(w / 2, cap_style='flat', join_style='round')


def lawns():
    from shapely.geometry import Point, Polygon, box
    from shapely.ops import unary_union
    walks = [_strip(l, WALK_W) for l in (EAST_WALK, NORTH_WALK, WEST_WALK)] + [Polygon([(-117, -14), (-109, -18), (-117, -20)])]
    walks.append(Polygon([p[:2] for p in NE_EDGE[:4]] + [p[:2] for p in EAST_WALK[:2:-1]]).buffer(0.5))      # paved from the lawn's edge to the walk
    walks.append(Point(-141, 65).buffer(5))
    stairs = [box(-118, -13.4, -96, 13.4), box(96, -13.4, 122, 13.4), box(-37.4, 60, 37.4, 92)]
    hold = unary_union([_strip(l, WALK_W) for l in (EAST_WALK, NORTH_WALK, WEST_WALK)] + stairs)
    xy = lambda L: [p[:2] for p in L]      # noqa: E731
    east = Polygon([(-57, -60)] + xy(SE_EDGE) + [(-112, -13.4), (-112, 13.4)] + xy(NE_EDGE) + [(-60, 60)])
    east = east.difference(box(-130, -13.4, -90, 13.4))
    north = Polygon([(-63, 60), (-63, 87.5), (-50, 90.5), (0, 92), (55, 91), (95, 83), (122, 76), (122, -58), (119, -66), (111, -70), (86, -68), (80, -60)])
    bank = Polygon([(-80, 97), (-55, 101), (0, 102), (55, 101), (95, 93), (127, 85), (172, 81), (172, 104), (68, 142), (-80, 99)])
    rnd = lambda g: g.buffer(-3).buffer(3, quad_segs=6)      # noqa: E731
    g = [rnd(q) for p in (east.difference(hold), north.difference(hold)) for q in getattr(p, 'geoms', [p])] + [bank.difference(hold)]
    return [q for p in g for q in getattr(p, 'geoms', [p]) if q.area > 60], walks, stairs


def placement(grade):
    from shapely.geometry import box
    from shapely.geometry.polygon import orient
    R = lambda q: [[round(v, 2) for v in W(*c)] for c in orient(q).exterior.coords]      # noqa: E731
    S = [p for L in (SE_EDGE, NE_EDGE, EAST_WALK, NORTH_WALK, WEST_WALK, WALLS, SOUTH, UNDER, LAWNW, NORTH) for p in L]
    S = list(dict.fromkeys(S))
    G, P, T = lawns()
    ring = [[round(v, 2) for v in W(*p)] for p in RING]
    return {'spot_surfaces_2913': [{'ring': ring, 'spots': [[*[round(v, 2) for v in W(x, z)], round(grade + y, 2)] for x, z, y in S], 'pins': [ring + ring[:1]],
                                    'feather_ft': 10.0, 'grade_order': 6}],
            'grass_polygons_2913': [R(q) for q in G], 'path_polygons_2913': [R(q) for q in P + T],
            'no_door_cuts_2913': [R(q.buffer(1)) for q in G] + [R(box(130, -66, 172, 72))],
            'lawn_replaced_2913': [R(box(-90, -80, 121, 80))]}


def level(x, z):
    """The north walk's level under the rail (feet over Y = 0)."""
    import numpy as np
    return float(np.interp(x, [p[0] for p in NORTH_WALK], [p[2] for p in NORTH_WALK]))

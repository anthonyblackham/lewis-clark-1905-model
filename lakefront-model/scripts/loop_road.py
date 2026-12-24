"""The walks of the hillside round the Grand Stairway, where two photographs have them (redrawn 2026-12-24).

Portland Archives A2004-002.781 (June 1905, from the Shoot the Chutes tower; camera from stair_top.py) gives the layout; UO b216 00922 / MCL JWpic-000134
(4 April 1905, from the bandstand) crosses it. At the head and foot of the wooden steps, the fork and the statue the two sight lines pass within 0.5-2.3 ft of
each other, and the statue comes out 4 ft from its place in the catalogue. Points seen in 781 alone are dropped onto the 1902 ground, +-10 ft beside the stair,
+-25 ft in the park corner: there 781 reads everything too far up the slope, and the lines are drawn back to meet the author's road and avenue (which
also has to clear the trees with the globes, A2004-002.999).
What they show, against the ground plan the author traced:
- the walk behind the hedge (BANK) climbs to the terrace corner west of the stair, it does not come down to the platform's walk;
- the platform's walk is one thin, nearly straight line to the head of the wooden steps, and opens there into a wide walk up to the terrace corner;
- from the foot of the steps one S-shaped walk runs down to the road, widening; a thin level walk joins it from the road (FORK). There is no round junction;
- a loop round the statue, and a walk from the avenue down to the S; east of the stair a wide diagonal and a second walk down to the road.
The trace (qgis/walks.gpkg) is not touched: placement 'replaced_walks_2913' leaves these lines out (REPLACED, by their ends) and surfaces.roads() draws these.
WALKS: name -> ([(x, z, half width)], [(share of the length, level)] or None for the 1902 ground's own, smoothed). Curves run through the points.
"""
import numpy as np
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

W = lambda h, *p: [(x, z, h) for x, z in p]      # noqa: E731
WALKS = {
    'platform, east': (W(3, (14, 369.5), (55, 373), (95, 378), (130, 382), (152, 385), (166, 391)), [(0, 64.3), (1, 63.8)]),
    'diagonal, east': ([(158, 384, 5), (170, 394, 6.5), (179, 411, 7), (181, 427, 7), (174, 441, 6.5), (160, 448, 5), (140, 449, 3.2)], [(0, 63.8), (.12, 64.1), (.9, 71.3), (1, 71.2)]),
    'bank walk, east': ([(14, 436.5, 5), (40, 437, 5), (70, 441, 3.2), (105, 446.5, 3), (145, 449.5, 3.5), (180, 451, 6), (207, 454.5, 7), (232, 467, 7), (258, 486, 7), (276, 500, 7), (300, 511, 7), (318, 517, 7), (332, 520, 7), (346, 522, 8), (358, 529, 10)], [(0, 71.), (.4, 71.2), (.53, 71.6), (.68, 74.2), (.75, 75.9), (.82, 79.2), (.88, 82.6), (.92, 85.), (.96, 86.4), (1, 86.8)]),
    'to the road, east': (W(4, (246, 480), (260, 470), (265, 452), (262, 428), (257, 403), (253, 380), (251, 364)), [(0, 73.2), (.12, 71.6), (.3, 69.), (.6, 66.8), (.95, 64.2), (1, 64.)]),
    'to the New York Building': (W(2.6, (386, 462), (398, 457), (409, 449), (417, 437), (421, 423), (422, 407)), None),
    'platform, west': (W(3, (-14, 369.5), (-50, 371.5), (-90, 374.5), (-122, 377), (-147, 381)), [(0, 64.3), (1, 69.5)]),
    'to the terrace, west': ([(-138, 379.5, 3.2), (-152, 383, 4.6), (-167, 390, 7.8), (-181, 401, 10), (-193, 417, 10), (-202, 437, 9.5), (-208, 462, 8.5), (-210, 500, 8), (-210, 532, 8.5)], [(0, 69.4), (.1, 70.), (.5, 80.), (.68, 84.4), (.93, 90.4), (1, 90.6)]),
    'bank walk, west': ([(-14, 436.5, 5), (-40, 437, 5), (-68, 440, 3.2), (-100, 445, 3), (-135, 452, 3), (-168, 461, 3), (-205, 474, 3)], [(0, 71.), (.4, 72.), (.95, 84.), (1, 84.5)]),
    'S walk': ([(-159, 361, 3.7), (-174, 349.5, 3.9), (-197, 333, 4), (-223, 311, 4), (-254, 285, 4.2), (-279, 266, 4.4), (-298, 254, 4.5), (-318, 241, 4.5), (-337, 223, 4.6), (-356, 197, 4.8), (-374, 167, 5), (-389, 138, 5.3), (-399, 113, 5.8), (-404, 99, 6.5)], [(0, 61.), (.16, 58.5)]),
    'fork': ([(-112, 239, 4), (-126, 246, 3.2), (-150, 253.5, 2.8), (-185, 258.5, 2.8), (-225, 261, 2.8), (-262, 262.5, 3), (-286, 260, 3.5)], None),
    'to the avenue, lower': ([(-322, 236, 4.5), (-341, 243, 3.6), (-366, 254, 3), (-392, 266, 3), (-412, 277, 3.5)], None),
    'to the avenue, middle': ([(-290, 257, 4.5), (-299, 270, 3.8), (-306, 290, 3.4), (-312, 313, 3.4), (-320, 338, 3.4), (-331, 362, 3.8), (-346, 378, 3.8), (-369, 391, 3), (-394, 401, 3.5)], None),
    'to the avenue, upper': ([(-334, 366, 4.2), (-327, 383, 4.4), (-319, 404, 4), (-315, 428, 4), (-318, 450, 4), (-330, 476, 5)], None),
    'loop round the statue': ([(-320, 408, 3.6), (-298, 412, 3.4), (-275, 413, 3), (-252, 421, 3), (-238, 432, 3.2), (-233, 443, 3.4), (-238, 453, 3.4), (-252, 460, 3), (-276, 466, 3), (-304, 473, 3), (-330, 479, 3.5)], None),
    'Virginia Avenue': ([(-268.3, 543.3, 8), (-277, 517, 8), (-297, 494, 8), (-328, 475, 8), (-360, 453, 8), (-383, 428, 8), (-395, 397, 8), (-399, 360, 8), (-402, 325, 8), (-409, 291, 8.5), (-422, 254, 9), (-438, 219, 9), (-453, 183, 9), (-470, 141, 8.5), (-484, 101, 8), (-497.5, 59.7, 8)], None),
}
# the ends of the traced lines these stand for (walks.gpkg, model frame); the last is the cut end left where the platform's walk was drawn before
REPLACED = [[(179.9, 445.0), (-167.4, 454.3)], [(-146.5, 415.1), (-317.4, 217.2)], [(-161.6, 399.7), (-295.6, 426.3)], [(-165.2, 494.5), (361.6, 515.7)], [(235.5, 445.1), (239.6, 308.3)], [(-314.7, 209.2), (-145.0, 203.8)],
            [(-331.6, 202.0), (-373.4, 127.6)], [(-336.5, 215.1), (-428.9, 249.4)], [(-268.3, 543.3), (-497.5, 59.7)], [(-388.0, 344.5), (-325.9, 222.8)], [(-338.4, 282.2), (-215.5, 404.3)], [(-290.4, 326.2), (-295.6, 426.3)], [(-251.9, 348.5), (-276.5, 387.8)]]


def curve(pts, step=3.0):
    """The points as one smooth curve, a station every ~step ft: columns as given."""
    from scipy.interpolate import PchipInterpolator, make_interp_spline
    q = np.array(pts, float); t = np.r_[0, np.cumsum(np.hypot(*np.diff(q[:, :2], axis=0).T) ** .5)]      # centripetal: no loops at close points
    c = make_interp_spline(t, q[:, :2], k=min(3, len(q) - 1), bc_type='natural' if len(q) > 3 else None); u = np.linspace(0, t[-1], 400); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c(u), axis=0).T))]
    v = np.interp(np.linspace(0, d[-1], max(3, int(d[-1] / step) + 1)), d, u); return np.c_[c(v), *[PchipInterpolator(t, q[:, k])(v) for k in range(2, q.shape[1])]]


def lines():
    """{name: (stations (x, z, half width), levels or None)}"""
    out = {}
    for n, (p, lv) in WALKS.items():
        c = curve(p); d = np.r_[0, np.cumsum(np.hypot(*np.diff(c[:, :2], axis=0).T))] / 1.0; out[n] = (c, d / d[-1], lv)
    return out


def ribbon(c):
    k = [Point(x, z).buffer(h, quad_segs=12) for x, z, h in c]; return unary_union([unary_union([a, b]).convex_hull for a, b in zip(k, k[1:])])


def shapes():
    """The walks as one surface, every inside corner eased with a curve; the timber steps draw themselves."""
    import terraces
    g = unary_union([ribbon(c) for c, _, _ in lines().values()]); g = g.buffer(7, quad_segs=12).buffer(-7, quad_segs=12)
    import hillside
    road = LineString(hillside.road_line()).buffer(hillside.ROAD_W / 2).intersection(box(300, 380, 430, 560))
    top = unary_union([g, road, box(-226, 525.8, 384, 545), box(350, 530, 424, 556)]); ease = lambda r: top.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)      # noqa: E731  (the end walks open into the terrace's gravel, drawn there by the main site's own cover)
    g = g.union(ease(16).intersection(unary_union([box(-240, 498, -190, 540), box(350, 490, 430, 556)]))).union(ease(3.5).intersection(box(250, 490, 350, 540)))      # the lawn's long tip only just rounded
    return [g.difference(terraces.steps_plan())]

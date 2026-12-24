"""Peninsula walks, lawns, trees: DRAFT read off lantern slide 49-3 and JWpic-000170 laid flat (solve_views.py), with the Sanborn shore.
Re-read 2026-12-23: JWpic-000170 through a camera held by the bridge's arches (solve_court.py) gives the court's lawns, the slide only what lies west of them;
the slide alone had put the court 60-110 ft too far off along its line of sight.
World feet minus (7630000, 690000). Shore: Sanborn June 1905."""
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
O = (7630000., 690000.)
CO, CU, CV = (5099., 2873.), (.8829, .4696), (.4696, -.8829)      # the court's own frame: middle of the Government Building's front, along it, out from it
def court(a, b): return CO[0] + a * CU[0] + b * CV[0], CO[1] + a * CU[1] + b * CV[1]
WALKS = {      # name: (width, centreline)
    'court walk': (20, [court(-265, 270), court(265, 270)]),
    'lake walk': (20, [court(-250, 433), court(265, 433)]),
    'cross walk 1': (18, [court(-66, 40), court(-66, 433)]),
    'cross walk 2': (18, [court(66, 40), court(66, 433)]),
    'landing walk': (16, [court(-240, 590), (5195, 2255), (5232, 2278), (5276, 2290), (5307, 2300)]),
    'station walk': (20, [court(-265, 366), court(-330, 364), (4935, 2378), (4872, 2352), (4818, 2336), (4775, 2300), (4735, 2262), (4700, 2212), (4655, 2170)]),
    'shore walk': (18, [(4822, 2338), (4795, 2362), (4765, 2392), (4742, 2440), (4730, 2490), (4718, 2545), (4708, 2600), (4704, 2650), (4712, 2730), (4735, 2790), (4775, 2850), (4838, 2908), (4872, 2960)]),
    'restaurant path': (8, [(4672, 2150), (4735, 2184), (4790, 2206), (4846, 2210), (4920, 2207), (4993, 2208), (5050, 2205), court(-300, 574), court(-250, 574)]),
    'terrace path': (8, [(4990, 2128), (5015, 2142), (5063, 2154), (5110, 2168), court(-290, 612), court(-250, 610)]),
    'south path': (8, [(4846, 2214), (4834, 2262), (4819, 2326)]),
    'Fisheries door': (14, [court(-342, 229), court(-270, 229)]), 'Alaska door': (14, [court(342, 229), court(270, 229)]),
}
DRIVE_W = 70.      # ft
HALF = [(0, 0), (150, 0), (195, 2), (232, 11), (268, 32), (292, 62), (302, 98), (304, 145)]      # half of the drive's outer edge; the peristyles are mirror images, so the drive is too (author, 2026-12-24)
DRIVE = [court(-304, 230)] + [court(-a, b) for a, b in HALF[::-1]] + [court(*q) for q in HALF[1:]] + [court(304, 230), court(304, 505)]      # outer edge of the drive: one even road from the plaza along the building's front, the peristyles and the Alaska Building to the landing f362 (author's line, 2026-12-24, after JWpic-000171)
ROAD = [court(-304, 232), court(-304, 225), court(-234, 225), court(-234, 232), (5217.91, 2210.89), (5152.19, 2182.5)]      # the drive carried straight on to the bridge, grass to either side: the author's drawing, 2026-12-24 (the wide gravel read off the photographs until then is left out)
STAIR = [(5557, 2497), (5633, 2537), (5640, 2522), (5564, 2482)]      # f362's steps: top edge first
SMALL = [(5306, 2272), (5311, 2339), (5336, 2348), (5365, 2265), (5337, 2256), (5333, 2268)]      # f364, its shore side drawn straight; shore edge first
BRIDGE = [(5152.19, 2182.5), (5217.91, 2210.89)]      # the end of the Bridge of Nations' deck, post to post (bridge-model)
JOINS = [(STAIR[:2], 25.6, 55.), (SMALL[:2], 19.4, 60.), (BRIDGE, 30., 45.)]      # where the ground meets a deck flush: (edge, its level, ft the ground takes to come to it); land on the left, going along the edge
UNDER = [STAIR, [(5564, 2482), (5593, 2430), (5668, 2470), (5640, 2522)], SMALL, [(5217.91, 2210.89), (5152.19, 2182.5), (5183, 2126), (5215, 1960), (5270, 1960), (5250, 2061)]]      # no lawn or gravel under these
SHOREFILL = [[court(214, 440), court(326, 440), court(330, 556), court(214, 556)], [(5288, 2262), (5312, 2264), (5317, 2345), (5296, 2346)]]      # the bank carried out to the landings' edges
TERRACE = [(4848, 2072), (4850, 2160), (4905, 2178), (4985, 2166), (5004, 2130), (4998, 2066), (4940, 2050), (4870, 2054)]   # packed ground round the restaurant (slide, UO PH037 00484)
SHORE = [(4490, 2560), (4530, 2520), (4552, 2470), (4560, 2420), (4562, 2360), (4556, 2300), (4552, 2240), (4556, 2200), (4578, 2160), (4590, 2130), (4604, 2090), (4640, 2045), (4700, 2000), (4780, 1962), (4860, 1945), (4940, 1945), (5020, 1960), (5060, 1980), (5120, 2008), (5200, 2048), (5248, 2067), (5300, 2100), (5315, 2145), (5320, 2175), (5317, 2220), (5307, 2270), (5304, 2292), (5312, 2330), (5320, 2370), (5350, 2408), (5400, 2432), (5455, 2456), (5490, 2458), (5558, 2476), (5600, 2530), (5630, 2570)]


def walks(): return unary_union([LineString(_smooth(p)).buffer(w / 2, cap_style='flat', join_style='round') for w, p in WALKS.values()])
def _north():      # the plaza's side of the bridge's end, carried on to either side
    (a, b), (c, d) = BRIDGE; L = ((c - a) ** 2 + (d - b) ** 2) ** .5; u, v = (c - a) / L, (d - b) / L; n = (v, -u); n = n if n[1] > 0 else (-v, u); p, q = (a - 300 * u, b - 300 * v), (c + 300 * u, d + 300 * v)
    return Polygon([p, q, (q[0] + 400 * n[0], q[1] + 400 * n[1]), (p[0] + 400 * n[0], p[1] + 400 * n[1])])
def _smooth(p):
    for _ in range(3): p = [p[0]] + [(u * a[0] + (1 - u) * b[0], u * a[1] + (1 - u) * b[1]) for a, b in zip(p[:-1], p[1:]) for u in (.75, .25)] + [p[-1]]
    return p
def drive(): return unary_union([LineString(_smooth(DRIVE)).buffer(-DRIVE_W, single_sided=True), Polygon([court(304, 470), STAIR[1], STAIR[0], court(234, 470)]), Polygon(ROAD)]).buffer(.05)      # noqa: E302
def gravel(): return unary_union([walks(), drive(), Polygon(TERRACE).buffer(0)]).buffer(5).buffer(-7).buffer(2).union(Polygon([(5276 - 4, 2290 - 9), (5307.2, 2288), (5308.6, 2313), (5270, 2297)])).difference(unary_union([Polygon(p) for p in UNDER] + [Polygon(UNDER[-1]).buffer(14).difference(_north())]))      # noqa: E302

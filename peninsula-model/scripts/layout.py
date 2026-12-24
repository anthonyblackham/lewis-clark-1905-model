"""Peninsula walks, lawns, trees: DRAFT read off lantern slide 49-3 and JWpic-000170 laid flat (solve_views.py), with the Sanborn shore.
Re-read 2026-12-23: JWpic-000170 through a camera held by the bridge's arches (solve_court.py) gives the court's lawns, the slide only what lies west of them;
the slide alone had put the court 60-110 ft too far off along its line of sight.
World feet minus (7630000, 690000). Shore: Sanborn June 1905."""
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
O = (7630000., 690000.)
WALKS = {      # name: (width, centreline)
    'court walk': (20, [(5050, 2540), (5080, 2549), (5160, 2597), (5207, 2624), (5275, 2662), (5386, 2720), (5450, 2754)]),
    'lake walk': (20, [(5125, 2388), (5142, 2398), (5236, 2455), (5346, 2516), (5405, 2548), (5485, 2590), (5535, 2616)]),
    'cross walk 1': (18, [(5070, 2783), (5130, 2661), (5170, 2585), (5233, 2471), (5243, 2454)]),
    'cross walk 2': (18, [(5184, 2866), (5274, 2662), (5352, 2520)]),
    'landing walk': (16, [(5180, 2240), (5228, 2276), (5276, 2290), (5306, 2300)]),
    'station walk': (20, [(4935, 2378), (4872, 2352), (4818, 2336), (4775, 2300), (4735, 2262), (4700, 2212), (4655, 2170)]),
    'hatchery walk': (15, [(4822, 2342), (4795, 2362), (4765, 2392), (4742, 2440), (4738, 2500), (4722, 2560), (4712, 2600)]),
    'shore walk': (22, [(4745, 2540), (4715, 2600), (4706, 2650), (4714, 2730), (4735, 2790), (4775, 2850), (4838, 2908), (4872, 2960)]),
    'restaurant path': (8, [(4672, 2150), (4735, 2184), (4790, 2206), (4846, 2210), (4920, 2207), (4993, 2208), (5062, 2205), (5106, 2221)]),
    'terrace path': (8, [(4990, 2128), (5015, 2142), (5063, 2154), (5110, 2168), (5144, 2196)]),
    'south path': (8, [(4846, 2214), (4834, 2262), (4819, 2326)]),
}
PLAZA = [(4928, 2563), (4946, 2629), (4968, 2680), (4984, 2652), (4993, 2593), (5007, 2574), (5023, 2560), (5044, 2553), (5065, 2552), (5080, 2536), (5084, 2525), (5109, 2474), (5142, 2415), (5141, 2368), (5160, 2325), (5183, 2276), (5205, 2250), (5221, 2212), (5240, 2119), (5183, 2108), (5183, 2123), (5153, 2184), (5118, 2190), (5091, 2222), (5058, 2263), (5010, 2259), (4972, 2237), (4957, 2286), (4936, 2357), (4925, 2378), (4935, 2416), (4919, 2496)]
DRIVE_W = 70.      # ft
DRIVE = [(4940, 2524), (4918, 2580), (4908, 2640), (4912, 2700), (4932, 2752), (4962, 2796), (5002, 2824), (5193, 2923), (5246, 2951), (5300, 2973), (5352, 2968), (5402, 2940), (5440, 2893), (5476, 2822), (5512, 2750), (5560, 2650), (5612, 2532)]      # outer edge of the drive: one even road from the plaza along the building's front, the peristyle and the Alaska Building to the landing f362 (author's line, 2026-12-24, after JWpic-000171)
TERRACE = [(4848, 2072), (4850, 2160), (4905, 2178), (4985, 2166), (5004, 2130), (4998, 2066), (4940, 2050), (4870, 2054)]   # packed ground round the restaurant (slide, UO PH037 00484)
SHORE = [(4490, 2560), (4530, 2520), (4552, 2470), (4560, 2420), (4562, 2360), (4556, 2300), (4552, 2240), (4556, 2200), (4578, 2160), (4590, 2130), (4604, 2090), (4640, 2045), (4700, 2000), (4780, 1962), (4860, 1945), (4940, 1945), (5020, 1960), (5060, 1980), (5120, 2008), (5200, 2048), (5248, 2067), (5300, 2100), (5315, 2145), (5320, 2175), (5317, 2220), (5307, 2270), (5304, 2292), (5312, 2330), (5320, 2370), (5350, 2408), (5400, 2432), (5455, 2456), (5490, 2458), (5558, 2476), (5600, 2530), (5630, 2570)]


def walks(): return unary_union([LineString(p).buffer(w / 2, cap_style='flat', join_style='round') for w, p in WALKS.values()])
def _smooth(p):
    for _ in range(3): p = [p[0]] + [(u * a[0] + (1 - u) * b[0], u * a[1] + (1 - u) * b[1]) for a, b in zip(p[:-1], p[1:]) for u in (.75, .25)] + [p[-1]]
    return p
def drive(): return LineString(_smooth(DRIVE)).buffer(-DRIVE_W, single_sided=True)      # noqa: E302
def gravel(): return unary_union([walks(), Polygon(PLAZA).buffer(0), drive(), Polygon(TERRACE).buffer(0)]).buffer(2).buffer(-4).buffer(2)      # noqa: E302

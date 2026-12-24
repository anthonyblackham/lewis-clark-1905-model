"""Dancing Pavilion (expo feature 78): striped canvas roof and curtains on a timber frame. Plan: June 1905 Sanborn ("Canvas sides & roof on frame", check room).
Heights and canvas: MCL JWpic-000112 (west end), JWpic-000113 (north side), Sights and Scenes p. 58 and UO PH037 b216 00008 (south roof slope, ridge).
Frame (feet): x = plan u (north), y up from the dance floor, z = plan v (east).     python scripts/build_dancing.py [--fast]"""
import json, math, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon, box
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT.parent / 'scripts')]
import plan  # noqa: E402
from mesh import Mesh, write_glb  # noqa: E402
from detail import review_ground  # noqa: E402
FLOOR = 74.5                                   # dance floor, city datum: the curtains' foot in both close photos
W, L, CR, CL = plan.W, plan.L, plan.CR, plan.CL
EY, RY, HW, HE, C = 10.5, 20.9, 11.4, 13.5, (plan.CR + plan.W) / 2       # eave, ridge, the hipped ends' run (Sanborn's dashed triangles), ridge line
PER, DK = 1.15, .38                            # stripe repeat and the dark stripe's width (JWpic-000112)
MATS = {'canvas': ([.91, .88, .79, 1], 1.), 'stripe': ([.50, .22, .18, 1], 1.), 'pin': ([.74, .60, .52, 1], 1.), 'under': ([.97, .93, .84, 1], 1.), 'frame': ([.62, .52, .38, 1], .95), 'fascia': ([.90, .88, .81, 1], .9),
        'floor': ([.66, .53, .36, 1], .6), 'joist': ([.45, .37, .28, 1], .95), 'board': ([.58, .50, .39, 1], .95)}


def striped(m, pts, along, start=0.):
    """A flat canvas sheet cut into its stripes; pts (x, y, z), along = the stripes' repeat direction in plan (x, z)."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n); p, n = (p, n) if n[1] > 0 else (p[::-1], -n)
    a = np.array(along, float); q = np.array([-a[1], a[0]]); S = p[:, [0, 2]]; pg = Polygon(np.c_[S @ a, S @ q]).buffer(0); s0, t0, s1, t1 = pg.bounds
    Y = lambda x, z: p[0][1] - (n[0] * (x - p[0][0]) + n[2] * (z - p[0][2])) / n[1]      # noqa: E731
    k = math.floor((s0 - start) / PER)
    while start + k * PER < s1:
        o = start + k * PER; k += 1
        for mat, b, c in (('stripe', 0, DK), ('pin', DK + .1, DK + .17), ('pin', PER - .17, PER - .1), ('canvas', DK, DK + .1), ('canvas', DK + .17, PER - .17), ('canvas', PER - .1, PER)):
            g = pg.intersection(box(o + b, t0 - 1, o + c, t1 + 1))
            for r in getattr(g, 'geoms', [g]):
                if r.geom_type == 'Polygon' and r.area > 1e-4:
                    v = [a * s + q * t for s, t in list(r.exterior.coords)[:-1]]; f = [(x, Y(x, z), z) for x, z in v]
                    f = f if np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])) @ n > 0 else f[::-1]
                    m.poly(mat, f)
    m.poly('under', [tuple(np.array(v) - n * .06) for v in p[::-1]])


def fringe(m, a, b, out):
    """Eave between plan points a and b: pale fascia board with the roof's scalloped edge hanging over it."""
    a, b, out = (np.array(v, float) for v in (a, b, out)); ln = np.linalg.norm(b - a); d = (b - a) / ln; n = round(ln / .58); P = lambda s, y, o: (*(a + d * s + out * o)[:1], y, (a + d * s + out * o)[1])      # noqa: E731
    lo, hi = np.minimum(a, b) - .08, np.maximum(a, b) + .08; m.box('fascia', lo[0], hi[0], EY - 1.75, EY - .05, lo[1], hi[1])
    for i in range(n):
        s, w = ln * i / n, ln / n; m.poly('stripe' if i % 2 == 0 else 'canvas', [P(s, EY + .05, .22), P(s, EY - .55, .3), P(s + w * .25, EY - .8, .3), P(s + w * .75, EY - .8, .3), P(s + w, EY - .55, .3), P(s + w, EY + .05, .22)], two_sided=True)


def curtain(m, a, b, out, gaps=()):
    """Hanging stripes from under the fascia to the floor. gaps = (s0, s1, tie): the canvas drawn back at tie-height either side of an opening."""
    a, b, out = (np.array(v, float) for v in (a, b, out)); ln = np.linalg.norm(b - a); d = (b - a) / ln; n = round(ln / PER)
    ys = [EY - 1.6, 6.6, 4.2, 2.0, .12]
    def pull(s, y):
        for g0, g1 in gaps:                                # the canvas each side leans away from the opening toward the foot
            mid, k = (g0 + g1) / 2, (EY - 1.6 - y) / (EY - 1.7); r = 7.
            if abs(s - mid) < r: e = abs(s - mid) / r; half = (g1 - g0) / 2 * (.25 + .75 * k); s = mid + math.copysign(half + (r - half) * e, s - mid)
        return s
    def at(s, y):
        q = a + d * pull(s, y) + out * (.13 * math.sin(s * 5.2) + .07 * math.sin(s * 1.7) * (1 - y / EY) - .3); return (q[0], y, q[1])
    for i in range(n):
        o = ln * i / n; w = ln / n
        for mat, p, q in (('stripe', 0, .33), ('canvas', .33, .44), ('pin', .44, .5), ('canvas', .5, .82), ('pin', .82, .88), ('canvas', .88, 1)):
            s, t = o + w * p, o + w * q
            if any((s + t) / 2 > (g0 + g1) / 2 > (o + w * p) for g0, g1 in gaps): continue
            for y1, y0 in zip(ys, ys[1:]):
                m.poly(mat, [at(s, y0), at(t, y0), at(t, y1), at(s, y1)], two_sided=True)


def frame(m):
    T = lambda s: .35                                       # noqa: E731
    xs = [CR + .4, C - 15, C + 15, W - .4]; zs = np.linspace(.4, L - .4, 10)
    top = lambda x: EY - 1.8 if x in (xs[0], xs[3]) else EY + (RY - EY) * (1 - abs(x - C) / (C - CR)) - .75      # noqa: E731
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            t = top(x) if 0 < i < 9 or j in (0, 3) else EY - 1.8; m.box('frame', x - .27, x + .27, 0, t, z - .27, z + .27)
            for s in (-1, 1):                                # braces along the wall (JWpic-000113 shows them)
                if 0 < i + s * .5 < 9: m.cyl('frame', (x, t - 2.7, z), (x, t - .15, z + s * 2.6), .16, seg=4, cap=None)
        if 0 < i < 9:
            m.box('frame', xs[0], xs[3], EY - 2.1, EY - 1.6, z - .12, z + .12); r = RY - .75
            for x0 in (xs[0], xs[3]):
                m.cyl('frame', (x0, EY - .7, z), (C, r, z), .2, seg=4, cap=None)
            m.box('frame', C - .16, C + .16, EY - 1.6, r, z - .16, z + .16)
    for x in xs:
        t = top(x); a, b = (zs[1], zs[-2]) if x in xs[1:3] else (zs[0], zs[-1]); m.box('frame', x - .16, x + .16, t - .25, t + .2, a, b)
    for z in (zs[0], zs[-1]):
        m.box('frame', xs[0], xs[3], EY - 2.05, EY - 1.6, z - .16, z + .16)
    m.box('frame', C - .12, C + .12, RY - .8, RY - .25, HW, L - HE)
    for x, z in ((xs[0], zs[0]), (xs[3], zs[0]), (xs[0], zs[-1]), (xs[3], zs[-1])):
        m.cyl('frame', (x, EY - .6, z), (C, RY - .75, HW if z < 50 else L - HE), .2, seg=4, cap=None)
    for z in np.linspace(.4, CL - .4, 4):                    # check room
        m.box('frame', .15, .6, 0, EY - 1.8, z - .22, z + .22); m.box('frame', .15, CR, EY - 1.5, EY - 1.1, z - .1, z + .1)


def floor(m):
    for x0, x1, z1 in ((CR, W, L), (0, CR, CL)):
        m.box('joist', x0, x1, -.9, -.12, 0, z1); n = round((x1 - x0) / .5)
        for i in range(n):
            a = x0 + (x1 - x0) * i / n; m.box('floor', a + .01, a + (x1 - x0) / n - .01, -.12, 0, 0, z1)
    for (x0, z0), (x1, z1) in (((W, 0), (W, L)), ((0, 0), (W, 0)), ((CR, CL), (CR, L)), ((0, CL), (CR, CL)), ((0, 0), (0, CL)), ((CR, L), (W, L))):      # upright skirting boards to the ground
        ln = math.hypot(x1 - x0, z1 - z0); n = round(ln / .8)
        for i in range(n):
            a, b = (i + .03) / n, (i + .97) / n; p = lambda t: (x0 + (x1 - x0) * t, z0 + (z1 - z0) * t)      # noqa: E731
            (a0, a1), (b0, b1) = p(a), p(b); m.box('board', a0 - .05, b0 + .05, -7.5, -.15, a1 - .05, b1 + .05)


def build():
    m = Mesh(MATS); A, B = (C, RY, HW), (C, RY, L - HE); e = .25; k = (RY - EY) / (C - CR); lo = EY - k * e
    sw, nw, se, ne = (CR - e, lo, -e), (W + e, lo, -e), (CR - e, lo, L + e), (W + e, lo, L + e)
    striped(m, [sw, A, B, se], (0, 1)); striped(m, [nw, ne, B, A], (0, 1)); striped(m, [sw, nw, A], (1, 0)); striped(m, [se, B, ne], (1, 0))
    striped(m, [(-e, EY - .45, -e), (CR - .1, EY - .02, -e), (CR - .1, EY - .02, CL + e), (-e, EY - .45, CL + e)], (0, 1))      # the check room's canvas, nearly flat
    f = lambda a, b, o: fringe(m, a, b, o)                   # noqa: E731
    f((CR, 0), (W, 0), (0, -1)); f((W, 0), (W, L), (1, 0)); f((CR, CL), (CR, L), (-1, 0)); f((CR, L), (W, L), (0, 1)); f((0, 0), (0, CL), (-1, 0)); f((0, 0), (CR, 0), (0, -1)); f((0, CL), (CR, CL), (0, 1))
    curtain(m, (CR, 0), (W, 0), (0, -1), [(6.0, 7.5), (27.2, 32.8)]); curtain(m, (W, 0), (W, L), (1, 0), [(6.0, 9.2), (22.8, 26.3), (52, 56), (82, 86), (112, 116)])
    curtain(m, (CR, CL), (CR, L), (-1, 0), [(14, 18), (44, 48), (74, 78)]); curtain(m, (CR, L), (W, L), (0, 1)); curtain(m, (0, 0), (CR, 0), (0, -1), [(8, 12)])
    for (x0, z0), (x1, z1) in (((0, 0), (0, CL)), ((0, CL), (CR, CL))):      # the check room's solid sides (full lines on the Sanborn)
        ln = math.hypot(x1 - x0, z1 - z0); n = round(ln / .8)
        for i in range(n):
            p = lambda t: (x0 + (x1 - x0) * t / n, z0 + (z1 - z0) * t / n); (a0, a1), (b0, b1) = p(i + .03), p(i + .97); m.box('board', a0 - .05, b0 + .05, 0, EY - 1.7, a1 - .05, b1 + .05)      # noqa: E731
    for i in range(6): m.box('board', C - 3.4, C + 3.4, -.55 * (i + 1) - .1, -.55 * i - .12, -1.0 * (i + 1), -1.0 * i + .05)      # west steps (assumed)
    frame(m); floor(m); m.parts = {k: v for k, v in m.parts.items() if v[0]}; return m


SPOTS = [(-9, -25, 77.5), (2, -25, 76.8), (20, -25, 74.9), (40, -25, 73.0), (60, -25, 71.4), (81, -25, 69.4), (-9, -14, 77.6), (20, -14, 75.0), (40, -14, 73.0), (60, -14, 71.4), (81, -14, 69.8), (-9, -7, 77.6), (0, -4, 77.2), (10, -4, 76.3), (20.8, -4, 75.2), (30, -4, 74.3), (45, -5, 72.6), (52, -9, 71.6), (62, -4, 71.2), (81, -4, 70.3), (90, -4, 69.8), (0, 2, 77.0), (0, 20, 76.6), (0, 40, 76.2), (-9, 44, 77.8), (12, 48, 74.0), (16, 75, 73.6), (16, 105, 73.4), (16, 142, 73.2),
         (86, 15, 69.8), (86, 40, 69.8), (86, 75, 69.9), (86, 110, 70.2), (86, 142, 70.6), (30, 20, 72.2), (50, 20, 71.0), (50, 70, 71.4), (30, 100, 72.4), (70, 100, 70.8), (50, 142, 72.0), (30, 142, 72.8), (70, 142, 71.2)]


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out/dancing.glb', 0., 'dancing', 'dancing-model/build_dancing.py'))
    w = lambda *p: [round(c, 2) for c in plan.to_world(*p)]      # noqa: E731
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1], 'origin_note': "GLB origin = plan (u 0, v 0): the check room's south-west corner, at the dance floor",
               'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2), 'glb_axes': 'GLB +X = plan u (north), +Y up, +Z = plan v (east). Metres.', 'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'spot_surfaces_2913': [{'ring': [w(*p) for p in ((-10, -27), (91, -27), (91, 144), (12, 144), (12, 46), (-10, 46))], 'spots': [w(u, v) + [z] for u, v, z in SPOTS], 'pins': [], 'feather_ft': 14}], 'grade_order': 4, 'grade_ft': FLOOR,
               'grade_note': "dance floor (city datum): the curtains' foot in JWpic-000112 and JWpic-000113, about 1 ft either way", 'heights_ft_above_grade': {'eave': EY, 'ridge': RY}, 'plan_source': 'Sanborn June 1905 sheet 1 (scripts/plan.py); feature 78'}, open(ROOT / 'out/placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        review_ground(m, plan, FLOOR, ROOT / 'out/placement.json', (-90, 170), (-110, 190)); write_glb(m, ROOT / 'out/dancing_review.glb', 0., 'dancing', 'dancing-model/build_dancing.py')


if __name__ == '__main__': main()

"""The stairway from the head of the Trail up to Centennial Park, with booth f189, and the ground of the road junction at its foot.
Feet: x east, y up (city datum), z south from ORIGIN. -> out/stairway.glb, out/placement.json

Line: the author's trace (qgis/walks.gpkg, 'stairway'). Everything else from UO PH037 b216 00022 (group portrait on the stair): 20 log risers in
the lower flight (counted), 0.62 ft each, 12.4 ft to the landing; six lamps in pairs 44, 30 and 20 ft apart, whose sizes give the depth; a
camera 4.8 ft up and about 77 ft in front. The upper flight is mostly hidden by people: 16 risers bring it to 55.3 ft (the 1902 survey reads 53 to 54.5 at the head of the trace).
Side stair (author, 2026-12-22): the small stair where the park walk drops to the lake road, from Portland Archives A2004-002.999: 9 risers, rails of
two spans, a lamp each side of its head. It stands on the author's trace of that walk, its foot at the road's edge.
Booth: Sanborn outline f189; its white wall, arch and flat overhanging roof are at the photo's left edge, where that outline projects."""
import json, math, sys  # noqa: E401
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Polygon
from shapely.ops import unary_union
R = Path(__file__).resolve().parents[1]; LC = R.parent; sys.path[:0] = [str(LC / 'building-kit'), str(LC / 'scripts'), str(LC / 'camps-model/scripts')]
from mesh import Mesh, write_glb  # noqa: E402
from furniture import cluster_lamp, sphere  # noqa: E402
import build_camps as C  # noqa: E402  (terrain reader)
E0, N0 = 7635650., 690150.
FOOT, HEAD = np.array((7635619., 690177.)), np.array((7635668., 690145.)); U = (HEAD - FOOT) / np.linalg.norm(HEAD - FOOT); L = np.array((-U[1], U[0]))      # s up the stair, t to its left (north-east)
RISE, TREAD, N1, N2, BASE, LAND = .62, 1.28, 20, 16, 33.0, 8.0; S1 = (N1 - 1) * TREAD; S2 = S1 + LAND; S3 = S2 + (N2 - 1) * TREAD; YL, YT = BASE + N1 * RISE, BASE + (N1 + N2) * RISE
W1, W2 = 14., 10.                                                 # half widths of the two flights
MATS = {'log': ([.46, .37, .26, 1], 1.), 'logend': ([.66, .55, .39, 1], 1.), 'tread': ([.74, .67, .54, 1], 1.), 'rock': ([.60, .57, .51, 1], 1.), 'shrub': ([.30, .42, .22, 1], 1.), 'shrub2': ([.42, .50, .27, 1], 1.),
        'lamp': ([.90, .89, .85, 1], .7), 'globe': ([.97, .96, .90, 1], .35), 'white': ([.90, .88, .82, 1], 1.), 'roof': ([.42, .39, .35, 1], 1.), 'dark': ([.12, .11, .10, 1], 1.)}
wld = lambda s, t: FOOT + U * s + L * t      # noqa: E731


A2, B2 = np.array((7635764.6, 690213.2)), np.array((7635767.8, 690191.7)); N3, W3 = 9, 7.2; Y2 = 32.4; S4 = (N3 - 1) * TREAD; YH = Y2 + N3 * RISE      # the side stair: foot, the walk's fork, risers, half width, levels


class side_frame:
    """wld() and P() along the side stair while inside."""
    def __enter__(self): global FOOT, U, L; self.k = FOOT, U, L; FOOT, U = A2, (B2 - A2) / np.linalg.norm(B2 - A2); L = np.array((-U[1], U[0]))
    def __exit__(self, *a): global FOOT, U, L; FOOT, U, L = self.k


def side_stair(m, gy):
    """Plank treads, dark risers, log rails with a brace in each of two spans (the photo); lamps just past its head posts."""
    for i in range(N3):
        s, y = i * TREAD, Y2 + i * RISE; run = TREAD if i < N3 - 1 else 3.
        m.poly('log', [P(s, -W3, y - .3), P(s, W3, y - .3), P(s, W3, y + RISE - .05), P(s, -W3, y + RISE - .05)], two_sided=True)
        for h in (0, -.14): m.poly('tread', [P(s - .08, -W3, y + RISE + h), P(s - .08, W3, y + RISE + h), P(s + run, W3, y + RISE + h), P(s + run, -W3, y + RISE + h)], two_sided=True)
        m.poly('tread', [P(s - .08, -W3, y + RISE), P(s - .08, W3, y + RISE), P(s - .08, W3, y + RISE - .14), P(s - .08, -W3, y + RISE - .14)], two_sided=True)
    rails(m, 0, Y2 + RISE, S4 + .6, YH + .28, W3); f = lambda s: Y2 + RISE + s * RISE / TREAD      # noqa: E731
    for t in (-W3 - .4, W3 + .4):
        h = (S4 + .6) / 2
        for a, b in ((.2, h - .2), (h + .2, 2 * h - .2)): log(m, P(a, t, f(a) - .3), P(b, t, f(b) + 2.4), .16, 6)
        lamp(m, S4 + 2.6, t + (2.2 if t > 0 else -2.2), gy(*wld(S4 + 2.6, t + (2.2 if t > 0 else -2.2))) + .3)


def P(s, t, y): e, n = wld(s, t); return (e - E0, y, N0 - n)


def line(s):
    """Level of the stair's nosing line at s."""
    return float(np.interp(s, [0, S1, S2, S3], [BASE + RISE, YL, YL + RISE, YT]))


def log(m, a, b, r, seg=8): m.cyl('log', a, b, r, seg=seg, cap='logend')


def flight(m, s0, y0, n, w):
    for i in range(n):
        s, y = s0 + i * TREAD, y0 + i * RISE; run = TREAD if i < n - 1 else (LAND if s0 == 0 else 6.)
        log(m, P(s + RISE / 2, -w, y + RISE / 2), P(s + RISE / 2, w, y + RISE / 2), RISE / 2 + .02, 7)
        q = [P(s + .3, -w, y + RISE - .03), P(s + .3, w, y + RISE - .03), P(s + run + .1, w, y + RISE - .03), P(s + run + .1, -w, y + RISE - .03)]; m.poly('tread', q, two_sided=True)


def rails(m, s0, y0, s1, y1, w):
    """Peeled-log balustrade each side: a heavy top log, two poles, posts; a log stringer on the ground."""
    n = max(2, round((s1 - s0) / 6)); f = lambda s: y0 + (y1 - y0) * (s - s0) / (s1 - s0)      # noqa: E731
    for t in (-w - .4, w + .4):
        log(m, P(s0 - 1.2, t, f(s0 - 1.2) + 2.7), P(s1, t, f(s1) + 2.7), .42, 9)
        for h in (.9, 1.75): log(m, P(s0 - .5, t, f(s0 - .5) + h), P(s1, t, f(s1) + h), .2, 6)
        log(m, P(s0 - .2, t, f(s0) - .75), P(s1, t, f(s1) - .55), .62, 8)
        for i in range(n + 1): s = s0 + (s1 - s0) * i / n; log(m, P(s, t, f(s) - 1.6), P(s, t, f(s) + 2.6), .3, 7)


def lamp(m, s, t, y):
    x, _, z = P(s, t, y); s_ = 1.69
    for a, b, r0 in ((-.8, .35, .95), (.35, .6, .75), (.6, 1.45, .85), (1.45, 1.75, .62), (1.75, 2.5, .38)): m.cyl('lamp', (x, y + a, z), (x, y + b, z), r0, seg=10, cap='lamp')
    cluster_lamp(m, x, z, y + 1., s_, rot=20, lod=1)              # the bandstand's cluster lamp, larger: globe 8.7 ft up, 4.9 ft across


def fence(m, pts, gy):
    """Rustic pole fence on the brow, both sides of the head."""
    ln = shapely.LineString(pts); n = max(2, round(ln.length / 8)); q = [np.array(ln.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; v = [(p[0] - E0, gy(*p), N0 - p[1]) for p in q]
    up = lambda a, h: (a[0], a[1] + h, a[2])      # noqa: E731
    for a in v: log(m, up(a, -1), up(a, 3.5), .22, 6)
    for a, b in zip(v, v[1:]):
        for h in (3.3, 1.2): log(m, up(a, h), up(b, h), .17, 6)
        log(m, up(a, 1.2), up(b, 3.3), .11, 5)


def rockery(m, gy):
    rng = np.random.default_rng(1905)
    for side in (1, -1):
        for k in range(150):
            s = rng.uniform(13, 47); w = W1 if s < S2 else W2; t = side * rng.uniform(w + 2.5, w + 14); e, n = wld(s, t); y = gy(e, n); c = (e - E0, y, N0 - n)
            if min(abs(s - S1 - 6), 99) < 2.5 and abs(abs(t) - 15) < 2.5: continue
            if k % 3 == 0: r = rng.uniform(.45, 1.1); sphere(m, 'rock', (c[0], y + .25 * r, c[2]), r, seg=5, rings=3)
            else: r = rng.uniform(.6, 1.5); sphere(m, 'shrub' if k % 2 else 'shrub2', (c[0], y + .45 * r, c[2]), r, seg=6, rings=4)


def booth(m, ring, y):
    """White stand, 13 ft square: arched openings, flat roof 8.7 ft up overhanging on rafters."""
    r = shapely.minimum_rotated_rectangle(ring); c = np.array(r.exterior.coords)[:4]; q = lambda p, h: (p[0] - E0, y + h, N0 - p[1]); H = 8.7; mid = c.mean(0)      # noqa: E731
    for a, b in zip(c, np.roll(c, -1, 0)):
        m.poly('white', [q(a, -2), q(b, -2), q(b, H), q(a, H)], two_sided=True); d = (b - a) / np.linalg.norm(b - a); o = (a + b) / 2 - mid; o /= np.linalg.norm(o); w = np.linalg.norm(b - a)
        if o @ np.array((.8, -.6)) > .5: continue                 # its back is to the bank
        n = 10; arc = [(w / 2 + 3.9 * math.cos(x), 4.0 + 3.4 * math.sin(x)) for x in np.linspace(0, math.pi, n)]; sill = 3.0
        for g, mt, sc in ((.05, 'roof', 1.07), (.10, 'dark', 1.)):
            pts = [(w / 2 + 3.9 * sc, sill), *[(w / 2 + (u - w / 2) * sc, 4 + (v - 4) * sc) for u, v in arc], (w / 2 - 3.9 * sc, sill)]; m.poly(mt, [q(a + d * u + o * g, v) for u, v in pts], two_sided=True)
        e = [a + o * .1 + d * .6, b + o * .1 - d * .6]; m.poly('white', [q(e[0], sill), q(e[1], sill), q(e[1] + o * 1.1, sill), q(e[0] + o * 1.1, sill)], two_sided=True)
    big = mid + (c - mid) * (1 + 3. / 6.4)
    for h in (H, H + .45): m.poly('white' if h == H else 'roof', [q(p, h) for p in big], two_sided=True)
    for a, b in zip(big, np.roll(big, -1, 0)): m.poly('white', [q(a, H), q(b, H), q(b, H + .45), q(a, H + .45)], two_sided=True)


def layers():
    """(bank ring, road polygon, stair polygon, booth ring) in EPSG:2913."""
    import build_ground_cover as GC, fair_rest as FR  # noqa: E401
    from pyogrio.raw import read
    from shapely import from_wkb
    road = next(g for g, r in GC.read_layer(FR.BASE, 'fair_ways') if r['kind'] == 'road')
    m, _, g, f = read(str(LC / 'qgis/walks.gpkg'), layer='walk_lines'); nm = list(m['fields']).index('name')
    ln = {f[nm][i]: shapely.force_2d(from_wkb(x)) for i, x in enumerate(g) if f[nm][i] in ('Astor Drive', 'Gray Boulevard')}
    win = shapely.box(7635440, 690016, 7635930, 690300).difference(Polygon([(7635588, 690082), (7635656, 690016), (7635590, 690000), (7635540, 690060)]))
    bank = Polygon([wld(*q) for q in ((0, -15), (11, -31), (56, -32), (56, 24), (19, 27), (0, 15))]); stair = Polygon([wld(*q) for q in ((-.6, -15), (S1 + LAND, -15), (S1 + LAND, -11), (S3 + 1, -11), (S3 + 1, 11), (S1 + LAND, 11), (S1 + LAND, 15), (-.6, 15))])
    with side_frame(): bank2 = Polygon([wld(*q) for q in ((0, -9), (3, -26), (27, -26), (27, 26), (3, 26), (0, 9))]); head2 = Polygon([wld(*q) for q in ((S4 + 2.4, -W3), (S4 + 5, -W3), (S4 + 11, -5), (S4 + 13, 0), (S4 + 11, 5), (S4 + 5, W3), (S4 + 2.4, W3))])
    m, _, g, f = read(str(FR.BASE), layer='structures'); k = list(m['fields']).index('id'); B = {f[k][i]: from_wkb(x) for i, x in enumerate(g) if from_wkb(x).intersects(win)}
    ways = unary_union([road.intersection(win), ln['Astor Drive'].buffer(12, cap_style='flat').intersection(win), ln['Gray Boulevard'].buffer(18, cap_style='flat').intersection(win), Polygon([wld(*q) for q in ((-34, -20), (1, -15), (1, 15), (-20, 34))])])
    ways = ways.buffer(14, join_style='mitre').buffer(-14, join_style='mitre').difference(bank).difference(bank2).difference(unary_union([B[i] for i in B if i not in ('f189',)]).buffer(.5))
    ways = max(shapely.get_parts(ways.buffer(-1.5).buffer(1.5)), key=lambda q: q.area).simplify(.4)
    head = Polygon([wld(*q) for q in ((S3, -W2), (S3 + 9, -W2), (S3 + 17, -4), (S3 + 17, 4), (S3 + 9, W2), (S3, W2))])
    return bank, bank2, head2, ways, head, B['f189'], unary_union([B[i] for i in B if i in ('f375', 'f234')])


def main():
    bank, bank2, head2, ways, head, b189, farm = layers(); rc = lambda q: [[round(v, 2) for v in c] for c in np.array(q.exterior.coords)[:, :2]]      # noqa: E731
    # the junction as one smooth surface: Trail deck 35, plaza 33 to 34 (the photo: deck boards flush with the gravel), Astor Drive up to the survey's 40, the lake road down to the survey's 24
    plaza = max(shapely.get_parts(ways.intersection(shapely.box(7635300, 690036, 7635780, 690300)).difference(farm.buffer(9))), key=lambda q: q.area)
    west = Polygon([(7635335, 690183), (7635445, 690195), (7635445, 690163), (7635335, 690150)])      # the ramp's lower half, beyond the redrawn road
    grade = max(shapely.get_parts(unary_union([plaza, west]).buffer(3).buffer(-3).difference(bank2)), key=lambda q: q.area)
    # drawn surface = these + 0.6 (build_walks COVER_LIFT)
    sp = [(5336, 168, 24.4), (5336, 182, 24.2), (5336, 152, 24.8), (5390, 158, 26.2), (5390, 185, 26.2), (5440, 165, 29.0), (5440, 192, 29.0), (5490, 170, 31.6), (5490, 200, 31.8), (5530, 170, 32.8), (5530, 205, 33.4), (5559, 209, 33.8), (5592, 216, 33.8), (5624, 222, 33.8), (5575, 232, 33.4), (5610, 238, 33.4), (5562, 196, 33.7), (5625, 209, 33.5), (5590, 190, 33.3),
          (5565, 165, 32.9), (5580, 150, 33.1), (5605, 160, 32.6), (5613, 185, 32.6), (5619, 177, 32.4), (5611, 164, 32.4), (5627, 190, 32.4), (5603, 118, 34.8), (5590, 110, 34.6), (5620, 122, 35.0), (5638, 75, 37.7), (5625, 68, 37.5), (5650, 82, 37.8), (5657, 45, 39.8), (5645, 42, 39.7),
          (5660, 205, 32.5), (5660, 232, 33.2), (5700, 205, 32.2), (5700, 238, 32.5), (5750, 212, 31.9), (5750, 250, 31.9), (5778, 215, 32.), (5778, 252, 31.8)]
    prof = [[0, line(0) - 1.7], [S1, YL - 1.6], [S2, YL - 1.3], [S3, YT - 1.6], [S3 + 3, YT - .75], [S3 + 8, YT - .6]]
    end = FOOT + U * (S3 + 8)
    prof2 = [[0, Y2 - .9], [1.5, Y2 - .9], [S4, YH - 1.7], [S4 + 2.5, YH - .75], [S4 + 9, YH - .3], [27, YH + 1.4]]
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': E0, 'origin_n': N0, 'origin_note': 'round point on the bank', 'rotation_ccw_deg': 0., 'glb_axes': 'GLB +X = east, +Y up, +Z = south. Metres.',
          'how_to_place': 'easting/northing = origin + (X_m, -Z_m) / 0.3048 in ft; elevation = grade + Y', 'grade_ft': 0., 'grade_note': 'heights are already city datum', 'grade_order': 4,
          'profile_polygons_2913': [{'ring': rc(bank), 'axis': [FOOT.tolist(), end.tolist()], 'profile': prof, 'feather_ft': 18.},
                                    {'ring': rc(bank2), 'axis': [A2.tolist(), (A2 + (B2 - A2) / np.linalg.norm(B2 - A2) * 27).tolist()], 'profile': prof2, 'feather_ft': 9., 'grade_order': 6}],
          'spot_surfaces_2913': [{'ring': rc(grade), 'spots': [[7630000. + e, 690000. + n, y] for e, n, y in sp], 'feather_ft': 9., 'grade_order': 5}],
          'roads_2913': [[rc(ways), *[[list(c[:2]) for c in h.coords] for h in ways.interiors]], [rc(head)], [rc(head2)]]}
    json.dump(pl, open(R / 'out/placement.json', 'w'), indent=1)
    x0, y1 = C.TF[4] - C.TF[0] / 2, C.TF[5] - C.TF[3] / 2; C.apply_cuts(C.DEM, x0, y1, C.TF[0]); gy = C.ground
    m = Mesh(MATS); flight(m, 0, BASE, N1, W1); flight(m, S2, YL, N2, W2)
    rails(m, 0, BASE + RISE, S1, YL, W1); rails(m, S2, YL + RISE, S3, YT, W2)
    for t in (-1, 1): log(m, P(S1, t * (W1 + .4), YL + 2.7), P(S1, t * (W1 + 4.), YL + 2.7), .36); log(m, P(S1, t * (W1 + 4.), YL - 1.5), P(S1, t * (W1 + 4.), YL + 2.9), .4); log(m, P(S1, t * (W1 + .4), YL + 2.5), P(S2, t * (W2 + .4), YL + 2.9), .3); log(m, P(S1, t * (W1 + .4), YL - .3), P(S2, t * (W2 + .4), YL - .1), .5)
    for s, t in ((2., 22.), (S1 + 6, 15.), (S3 + 1, 11.4)):
        for k in (-1, 1): lamp(m, s, k * t, max(gy(*wld(s, k * t)) + .3, 0))
    e1 = wld(S3, W2 + 1.); e2 = wld(S3, -W2 - 1.)
    fence(m, [e1, (7635684, 690159), (7635694, 690165), (7635712, 690175), (7635733, 690178)], gy); fence(m, [e2, (7635664, 690120), (7635665, 690103), (7635676, 690083)], gy)
    with side_frame(): side_stair(m, gy)
    rockery(m, gy); bc = b189.centroid; booth(m, b189, 32.8)
    print(write_glb(m, R / 'out/stairway.glb', 0., 'trail_stairway', 'trail-stairway-model/build_stairway.py'))
    print('stair', round(BASE, 1), 'landing', round(YL, 1), 'head', round(YT, 1), 'run', round(S3, 1), '| road sq ft', round(ways.area), '| ground at booth', gy(bc.x, bc.y), 'at lamps', [round(gy(*wld(s, k * t)), 1) for s, t in ((2., 22.), (S1 + 6, 15.), (S3 + 1, 11.4)) for k in (-1, 1)])


if __name__ == '__main__': main()

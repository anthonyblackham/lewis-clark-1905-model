"""The peninsula itself: lawns, walks, shore, seats, hatchery, grand stand, landings, totem poles, trees (the Bridge of Nations is bridge-model/). World offsets as in layout.py; y = city datum."""
from parts import *  # noqa: F403
import layout as K, grade  # noqa: E401
from shapely.geometry import Point
from shapely.ops import unary_union
LAKE = 18.
NORTH = [(5694, 2732), (5712, 2830), (5718, 2924), (5740, 3040), (5760, 3180), (5700, 3330), (5520, 3482), (5418, 3440), (5328, 3344), (5178, 3254), (5046, 3182), (4866, 3086), (4758, 3032), (4740, 2972), (4710, 2924), (4686, 2864), (4674, 2768), (4608, 2708), (4542, 2654), (4524, 2588)]      # Sanborn
WEST = [(4542, 2504), (4566, 2468), (4574, 2420), (4578, 2372), (4568, 2300), (4574, 2240), (4579, 2216), (4590, 2170), (4612, 2150), (4622, 2100), (4650, 2020), (4717, 1958), (4790, 1932), (4862, 1922), (4942, 1950), (5007, 1978), (5060, 1986), (5100, 2000), (5150, 2025), (5200, 2048)]      # Sanborn, then the slide at lake level
EAST = K.SHORE[K.SHORE.index((5248, 2067)):-2] + [(5558, 2476), (5615, 2575), (5650, 2640)]
def smooth(p): r = np.array(p, float); [r := np.vstack([r[:1], np.stack([.75 * r[:-1] + .25 * r[1:], .25 * r[:-1] + .75 * r[1:]], 1).reshape(-1, 2), r[-1:]]) for _ in range(2)]; return [tuple(v) for v in r]      # noqa: E302,E702
LAND = unary_union([Polygon(smooth(WEST) + smooth(EAST) + smooth(NORTH)).buffer(0)] + [Polygon(p).buffer(-5).buffer(5) for p in K.SHOREFILL]).buffer(3).buffer(-3); EDGE = LAND.exterior
ax = lambda a, b: (lambda d: d / np.linalg.norm(d))(np.subtract(b, a))      # noqa: E731

SF = LineString([(4573, 2481), (4581, 2448), (4590, 2410), (4586, 2361), (4583, 2348), (4574, 2316), (4566, 2286)]); SB = LineString([(4622, 2499), (4632, 2473), (4646, 2417), (4645, 2397), (4644, 2360), (4637, 2336), (4624, 2297)]); SEATS = Polygon(list(SF.coords) + list(SB.coords)[::-1]).buffer(3)


def height(e, n):
    """graded surface with a grass bank down to the lake"""
    e, n = np.atleast_1d(np.asarray(e, float)), np.atleast_1d(np.asarray(n, float)); p = shapely.points(e, n); d = shapely.distance(p, EDGE) * np.where(shapely.contains(LAND.buffer(.01), p), 1, -1)
    h = np.minimum(grade.surface(e + 7630000, n + 690000), LAKE + .15 + d * .42); s = shapely.contains(SEATS, p)      # the bank is cut to a slope under the raised seats
    if s.any(): a, b = shapely.distance(p[s], SF), shapely.distance(p[s], SB); h[s] = np.minimum(h[s], 18.7 + 6.3 * a / (a + b + 1e-6))
    import sys; sys.path.append(str(LC / 'scripts')); import joins      # noqa: E401,E702
    return joins.meet(np.c_[e, n], h, K.JOINS, -1.)      # the fair's cover lies 1 ft over this ground
Y = lambda e, n: float(height(e, n)[0])      # noqa: E731,E305


def sheet(m, mat, g, lift=0., step=12.):
    x0, y0, x1, y1 = g.bounds; X, Z = np.meshgrid(np.arange(math.floor(x0 / step) * step, x1, step), np.arange(math.floor(y0 / step) * step, y1, step)); b = shapely.box(X.ravel(), Z.ravel(), X.ravel() + step, Z.ravel() + step); shapely.prepare(g); c = shapely.intersection(b[shapely.intersects(g, b)], g)
    T = shapely.get_parts(shapely.constrained_delaunay_triangles(shapely.get_parts(c)[shapely.get_type_id(shapely.get_parts(c)) == 3])); T = T[shapely.area(T) > .01]; V = shapely.get_coordinates(T).reshape(-1, 4, 2)[:, :3]; h = height(V[..., 0].ravel(), V[..., 1].ravel()).reshape(-1, 3) + lift
    P = np.dstack([V[..., 0] - E0, h, -(V[..., 1] - N0)]); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); f = n[:, 1] < 0; P[f] = P[f][:, ::-1]; e = 1.
    hx, hy = [(height(V[..., 0].ravel() + dx, V[..., 1].ravel() + dy) - h.ravel() + lift).reshape(-1, 3) / e for dx, dy in ((e, 0), (0, e))]; N = np.dstack([-hx, np.ones_like(hx), hy]); N /= np.linalg.norm(N, axis=2, keepdims=True); N[f] = N[f][:, ::-1]
    m.add(mat, P.reshape(-1, 3), N.reshape(-1, 3), np.arange(len(P) * 3))


def footprints():
    import sys; sys.path.insert(0, str(Path(__file__).parent)); import geo  # noqa: E401,E702
    F = geo.features(); from shapely import transform
    return {k: transform(F[k][1], lambda q: q - np.array(K.O)) for k in ('360', '351', '358', '355', '363', '364', '362', '345', '342', '343', '349', '348', '341') if k in F}


def ground(m):
    g = K.gravel().intersection(LAND); pads = unary_union([Point(5190, 2160).buffer(1)]); lawn = LAND.difference(g); sheet(m, 'gravel', g, .06); sheet(m, 'lawn', lawn); del pads
    bed = LAND.buffer(60, join_style='round').difference(LAND)
    for t in tri(LAND.buffer(1100).difference(LAND.buffer(-3))): m.poly('water', [(x - E0, LAKE, -(y - N0)) for x, y in t][::1] if Polygon(t).exterior.is_ccw else [(x - E0, LAKE, -(y - N0)) for x, y in t][::-1])
    return bed


def lakeside_seats(m):
    """Raised Seats (f363): tiers in an arc over the shore, a shed roof on posts over the south half (slide 49-3)."""
    fr = np.array([(4573, 2481), (4581, 2448), (4590, 2410), (4586, 2361), (4583, 2348), (4574, 2316), (4566, 2286)], float); bk = np.array([(4622, 2499), (4632, 2473), (4646, 2417), (4645, 2397), (4644, 2360), (4637, 2336), (4624, 2297)], float); n = 11
    def res(a, k=25): d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(a, axis=0), axis=1))]; s = np.linspace(0, d[-1], k); return np.c_[np.interp(s, d, a[:, 0]), np.interp(s, d, a[:, 1])]      # noqa: E306
    f, b = res(fr), res(bk); W = lambda p, y: (p[0] - E0, y, -(p[1] - N0)); yb = 25.2; yf = 20.4      # noqa: E731
    for i in range(n):
        a, c = f + (b - f) * i / n, f + (b - f) * (i + .42) / n; y = yf + (yb + 1.4 - yf) * i / n + 1.4
        for j in range(24): m.poly('plank', [W(a[j], y), W(a[j + 1], y), W(c[j + 1], y), W(c[j], y)], two_sided=True); m.poly('plank', [W(a[j], y), W(a[j + 1], y), W(a[j + 1], y - .3), W(a[j], y - .3)], two_sided=True); e = f + (b - f) * (i + 1) / n; m.poly('wood', [W(c[j], y - 1.4), W(c[j + 1], y - 1.4), W(e[j + 1], y - 1.4), W(e[j], y - 1.4)], two_sided=True)
        for j in range(0, 25, 3): m.cyl('timber', W(c[j], y - 2.8), W(c[j], y), .16, seg=4, cap=None)
    for j in range(25):                                                       # rail along the shore, carried on to the station
        m.cyl('white', W(f[j] - (3, 0), 18.5), W(f[j] - (3, 0), 23.4), .16, seg=5, cap='white')
        if j: [m.cyl('white', W(f[j - 1] - (3, 0), y), W(f[j] - (3, 0), y), .1, seg=4, cap=None) for y in (21.6, 23.2)]
    r = range(12, 25); ov = 1.06; lo = lambda j: f[j] + (b[j] - f[j]) * -.04; hi = lambda j: f[j] + (b[j] - f[j]) * ov      # noqa: E731
    for j in r[1:]:
        p, q = j - 1, j; P = [W(lo(p), 31.), W(lo(q), 31.), W(hi(q), 37.5), W(hi(p), 37.5)]; m.poly('roof', P, two_sided=True); m.poly('wood', [(x, y - .3, z) for x, y, z in P], two_sided=True)
    for j in r[::2]:
        for t in (.02, .34, .67, 1.): p = f[j] + (b[j] - f[j]) * t; m.cyl('timber', W(p, 18.8 + 5 * t), W(p, 31.2 + 6 * t), .28, seg=6, cap=None)


def curved_gable(m, w, c, half, y0, eave, top):
    p = [(c - half, y0), (c + half, y0), (c + half, eave + .8), (c + half * .8, eave + 1.), (c + half * .72, eave + 2.6), (c + half * .55, eave + 3.2)] + [(c + half * .5 * math.cos(a), eave + 3.2 + (top - eave - 3.2) * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(c - half * .55, eave + 3.2), (c - half * .72, eave + 2.6), (c - half * .8, eave + 1.), (c - half, eave + .8)]
    w.solid('plaster', p, -.5, .5); w.face('dark', [(c + .9 * math.cos(a), eave + 4.3 + 1.25 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .54)


def hatchery():
    """Fish Hatchery (f355): x from its NW end to the SE gable; dark roof, white curved gable at the station end (slide 49-3, 00471). Height ratios from the slide; the rest assumed."""
    m = Mesh(MATS); L_, D_ = 59., 30.; h = 10.; r = 18.5
    for x in np.linspace(.6, L_ - 1, 7): m.box('plaster', x - .45, x + .45, 0, h, -1.2, -.3)                   # open front on white posts, toward the seats
    b = Wall(m, 'z', -D_, -1); b.face('plaster', rect(0, L_, 0, h)); i = Wall(m, 'z', -8., 1); wall(m, i, 'plaster', rect(0, L_, 0, h), [(rect(x, x + 5, 2.5, 8), 'glass') for x in (6, 17, 37, 48)] + [(rect(27, 32, 0.05, 8), 'dark')])
    for x, s in ((0., -1), (L_, 1)): w = Wall(m, 'x', x, s); curved_gable(m, w, -D_ / 2, D_ / 2, 0, h, 21.); w.face('door', rect(-D_ / 2 - 2.2, -D_ / 2 + 2.2, 0, 7.5), .54)
    slope(m, 'shake', [(.4, h, 1.8), (L_ - .4, h, 1.8), (L_ - .4, r, -D_ / 2), (.4, r, -D_ / 2)], .3); slope(m, 'shake', [(L_ - .4, h, -D_ - 1.8), (.4, h, -D_ - 1.8), (.4, r, -D_ / 2), (L_ - .4, r, -D_ / 2)], .3); m.poly('floor', [(0, .05, 0), (L_, .05, 0), (L_, .05, -D_), (0, .05, -D_)], two_sided=True); return m


def grandstand():
    """Grand Stand (f358, '1 = 1 1/2'): seats toward the lake under a light roof on posts (00471); inside arrangement assumed. x along the lake side, z toward the lake."""
    m = Mesh(MATS); s = 50.
    for i in range(12): z = -4 - i * 3.6; y = .6 + i * .75; m.box('plank', 1, s - 1, y + 1.2, y + 1.38, z - 1., z); m.box('wood', 1, s - 1, y - .15, y, z - 3.6, z)
    for x in np.linspace(.5, s - .5, 6):
        for z, h in ((-.5, 13.), (-25, 16.8), (-49.5, 13.)): m.cyl('timber', (x, -.5, z), (x, h, z), .28, seg=6, cap=None)
    slope(m, 'canvas', [(-1.5, 13, 1.5), (s + 1.5, 13, 1.5), (s + 1.5, 17, -25), (-1.5, 17, -25)], .2); slope(m, 'shake', [(s + 1.5, 13, -51.5), (-1.5, 13, -51.5), (-1.5, 17, -25), (s + 1.5, 17, -25)], .2); return m


def landing(m, ring, y, shore=0):
    P = [(e - E0, n - N0) for e, n in ring]; pts = [(x, y, -z) for x, z in P]; m.poly('plank', pts, two_sided=True); m.poly('timber', [(x, y - .8, z) for x, _, z in pts], two_sided=True); g = Polygon(P)
    for i, ((a, _, b), (c, _, d)) in enumerate(zip(pts, pts[1:] + pts[:1])):
        if i != shore: m.poly('timber', [(a, y + .5, b), (c, y + .5, d), (c, y - 1.4, d), (a, y - 1.4, b)], two_sided=True)
    for x in np.arange(g.bounds[0] + 3, g.bounds[2], 9):
        for z in np.arange(g.bounds[1] + 3, g.bounds[3], 9):
            if g.contains(Point(x, z)): m.cyl('timber', (x, 14, -z), (x, y - .8, -z), .4, seg=6, cap=None)


TREES = [(4884, 2498, 48, 15), (4866, 2337, 27, 12), (5017, 2306, 54, 20), (4824, 2722, 46, 19), (4562, 2258, 26, 8), (5392, 2698, 44, 18), (5512, 2814, 31, 9), (5517, 2765, 32, 14),      # slide 49-3 (the third: both views)
         (5363, 2454, 36, 17), (5331, 2434, 37, 14), (5311, 2421, 41, 16), (5296, 2396, 38, 10), (5294, 2371, 39, 12), (5270, 2342, 41, 13), (5265, 2304, 45, 14), (5268, 2273, 39, 12),      # the shore row, JWpic-000170
         (4700, 2835, 46, 16), (4690, 2800, 40, 13), (4650, 2720, 44, 15), (4590, 2670, 40, 14), (4560, 2590, 42, 15), (4552, 2530, 38, 13), (4640, 2560, 36, 12), (5639, 2682, 40, 14), (5645, 2742, 34, 11)]      # the last two stand behind the totem poles (JWpic-000146)


def build(m):
    F = footprints()
    lakeside_seats(m); a, b = (4694.8, 2410.9), (4667.4, 2463.8); place(m, hatchery(), b, ax(b, a), Y(4694, 2444) + .1)
    a, b = (4781., 2079.7), (4802.9, 2033.9); place(m, grandstand(), a, ax(a, b), Y(4815, 2068))
    landing(m, K.SMALL, 19.4); landing(m, K.UNDER[1], 20., 3)
    q = np.array(K.STAIR, float)
    for i in range(6): t0, t1 = i / 6, (i + 1) / 6; y = 25.6 - i * .95; P = [q[0] + (q[3] - q[0]) * t0, q[1] + (q[2] - q[1]) * t0, q[1] + (q[2] - q[1]) * t1, q[0] + (q[3] - q[0]) * t1]; m.poly('plank', [(p[0] - E0, y, -(p[1] - N0)) for p in P], two_sided=True); m.poly('timber', [(p[0] - E0, h, -(p[1] - N0)) for p, h in ((P[3], y), (P[2], y), (P[2], y - 1), (P[3], y - 1))], two_sided=True)
    for i, j in ((0, 3), (1, 2)):      # the steps' closed sides
        a, b = q[i], q[j]; m.poly('timber', [(a[0] - E0, 25.6, -(a[1] - N0)), (b[0] - E0, 20., -(b[1] - N0)), (b[0] - E0, 17., -(b[1] - N0)), (a[0] - E0, 17., -(a[1] - N0))], two_sided=True)
    m.box('white', 5312 - E0, 5317 - E0, 19.4, 26.6, -(2282 - N0), -(2277 - N0)); m.box('canvas', 5310.6 - E0, 5318.4 - E0, 26.6, 27., -(2283.4 - N0), -(2275.6 - N0)); m.box('dark', 5317 - E0, 5317.1 - E0, 22., 25., -(2281.4 - N0), -(2278 - N0))      # the landing's ticket booth (JWpic-000170)
    import totems; totems.build(m, Y)
    for i, (e, n, h, r) in enumerate(TREES): big_tree(m, e - E0, Y(e, n) - .2, -(n - N0), h, r, i + 1)
    for e, n in ():      # four placeholder standards until 2026-12-23; the court's lamps are in lamps-model now
        spray_lamp(m, e - E0, -(n - N0), Y(e, n), .55, lod=1)      # small standards at the plaza (one seen in JWpic-000170)

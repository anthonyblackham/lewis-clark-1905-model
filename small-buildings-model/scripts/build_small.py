"""The leftover small buildings of the fair, 1905. -> out/small.glb. Each function's note says what it rests on. Outlines: the Sanborn's
(qgis/expo-model.gpkg). AM00165 = UO PH037 b148 AM00165, the view over the plaza from a hall tower; 'hill' = LoC stereo 2022654047."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / 'scripts'))
from kit import *  # noqa: E402,F403
from shapely.geometry import LineString  # noqa: E402
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location('lf_frame', LC / 'lakefront-model/scripts/frame.py'); _F = importlib.util.module_from_spec(_s); _s.loader.exec_module(_F)
O = (7636300., 690000.)
MATS = {'white': ([.94, .93, .88, 1], .9), 'trim': ([.97, .96, .92, 1], .9), 'canvas': ([.95, .94, .89, 1], 1.), 'lap': ([.80, .78, .71, 1], 1.), 'shingle': ([.34, .29, .25, 1], .95), 'comp': ([.42, .41, .39, 1], 1.), 'under': ([.46, .39, .31, 1], 1.), 'lath': ([.42, .35, .27, 1], 1.),
        'board': ([.62, .57, .48, 1], 1.), 'dark': ([.11, .10, .09, 1], 1.), 'glass': ([.20, .24, .27, 1], .4), 'door': ([.30, .24, .18, 1], .9), 'plank': ([.60, .49, .36, 1], 1.), 'pile': ([.36, .28, .20, 1], 1.), 'stone': ([.84, .82, .76, 1], 1.), 'leaf': ([.25, .38, .17, 1], 1.),
        'red': ([.66, .13, .13, 1], .9), 'blue': ([.13, .18, .40, 1], .9), 'lamp': ([.93, .92, .88, 1], .8), 'globe': ([.98, .97, .92, 1], .3), 'water': ([.36, .47, .50, 1], .15), 'awn': ([.93, .91, .84, 1], 1.)}
_t = {}


def turf_z(e, n):
    """The ground as the viewer draws it (trees-model's raster of the finished terrain): the fair's DEM stops at Manufactures' north-east side."""
    if not _t:
        sys.path.insert(0, str(LC / 'trees-model/scripts'))
        from turf import rasters, B
        _t.update(Z=rasters()[1], B=B)
    v = float(_t['Z'][int(_t['B'][3] - n), int(e - _t['B'][0])]); return v if v > -900 else ground(e, n)


at = lambda e, n, br, y=None: At(O, e, n, br, ground(e, n) if y is None else y)      # noqa: E731


def base(m, Q, L, D, mat='plank', up=.35):
    lo = min(Q.gnd(s, t) for s in (-L / 2, L / 2) for t in (-D / 2, D / 2)); slab(m, mat, Q, -L / 2, L / 2, -D / 2, D / 2, min(lo, 0) - 1, up)


def counter(m, Q, L, D, h, mat='white', sides='nsew', back=()):
    """Open booth: corner posts are the caller's; a counter with a shelf round it, solid walls on the sides named in back."""
    for k, ax, c, sg, u in (('e', 's', L / 2, 1, D / 2), ('w', 's', L / 2, -1, D / 2), ('n', 't', D / 2, -1, L / 2), ('s', 't', D / 2, 1, L / 2)):
        f = Face(m, Q, ax, sg * c, sg)
        if k in back: continue
        if k in sides: f.box(mat, -u, u, 0, h, -.25, 0); f.box('trim', -u - .1, u + .1, h, h + .15, -.9, .5); f.box('trim', -u, u, .3, .95, 0, .08)


def posts(m, Q, L, D, y, w=.4, mat='trim', n=(1, 1)):
    for i in range(n[0] + 1):
        for j in range(n[1] + 1):
            if i in (0, n[0]) or j in (0, n[1]): s, t = -L / 2 + w / 2 + (L - w) * i / n[0], -D / 2 + w / 2 + (D - w) * j / n[1]; beam(m, mat, Q, (s, t, 0), (s, t, y), w)


def lath_roof(m, Q, L, D, o, y, rise):
    """The dark slatted hip roofs of the plaza booths (AM00165): hips, ridge and close laths, sky between them."""
    a, b = L / 2 + o, D / 2 + o; r = max(a - b, 0)
    for sx in (-1, 1):
        for sy in (-1, 1): beam(m, 'lath', Q, (sx * a, sy * b, y), (sx * r, 0, y + rise), .3)
    if r: beam(m, 'lath', Q, (-r, 0, y + rise), (r, 0, y + rise), .3)
    n = int(b / .62)
    for i in range(n + 1):
        k = i / (n + .01); x, z, h = a - (a - r) * k, b * (1 - k), y + rise * k
        if z > .1: [beam(m, 'lath', Q, (-x, s * z, h), (x, s * z, h), .34, .1) for s in (-1, 1)]; [beam(m, 'lath', Q, (s * x, -z, h), (s * x, z, h), .34, .1) for s in (-1, 1)]


def booth83(m):
    """Colonnade booth by the Auditorium: hip roof, fascia, short awning, counter, greenery along the eave: UO PH037 00865 (4 ft off the Sanborn, along the picture)."""
    _, br, L, D = rect(83); Q = at(7637086.7, 689583.1, br); base(m, Q, L, D); posts(m, Q, L, D, 8.5); counter(m, Q, L, D, 3.3); hip(m, 'shingle', Q, L, D, 2.4, 8.5, 3.6, 'under')
    for ax, c, u in (('s', L / 2, D / 2), ('t', D / 2, L / 2)):
        for sg in (-1, 1): f = Face(m, Q, ax, sg * c, sg); f.box('lap', -u, u, 7., 8.4, -.1, .1); m.poly('awn', [f.P(-u, 7., .1), f.P(u, 7., .1), f.P(u, 6.2, 1.8), f.P(-u, 6.2, 1.8)], two_sided=True)
    rng = np.random.default_rng(83)
    for i in range(150):
        k = i % 4; u = rng.uniform(-1, 1); a, b = L / 2 + 2.3, D / 2 + 2.3; p = np.array(Q(*((u * a, b), (u * a, -b), (a, u * b), (-a, u * b))[k], 8.4 - rng.uniform(0, 1.5))); d, e = rng.normal(size=(2, 3)) * .22; m.poly('leaf', [p - d, p - e, p + d, p + e], two_sided=True)


def wilhoit(m):
    """f113, Wilhoit Mineral Water (concession 56) under the Foreign Palace's corner tower: MCL JWpic-000128. Set where the picture has it, 13 ft south of the Sanborn's
    outline. Open front and one side with awnings and a lattice counter; two board walls; hip roof with a flag. Back walls assumed."""
    _, br, L, D = rect(113); L = D = 8.8; Q = at(7636677.5, 689566.4, 142.); base(m, Q, L, D); posts(m, Q, L, D, 9.8, .35)
    for ax, sg in (('s', -1), ('t', -1)):
        f = Face(m, Q, ax, sg * L / 2, sg); f.box('white', -L / 2, L / 2, 0, 9.8, -.2, 0); [f.box('lap', x - .03, x + .03, .1, 9.7, 0, .03) for x in np.arange(-L / 2 + .8, L / 2, .8)]
    for ax in 'st':
        f = Face(m, Q, ax, L / 2, 1); h = L / 2; f.box('trim', -h, h, 3.1, 3.35, -.6, .4); f.box('trim', -h, h, .35, .6, -.1, .1)
        for i in range(4):
            u0, u1 = -h + i * L / 4, -h + (i + 1) * L / 4; f.box('trim', u1 - .1, u1 + .1, .4, 3.2, -.1, .1); m_ = (u0 + u1) / 2
            for a, b in (((u0, .5), (u1, 3.1)), ((u0, 3.1), (u1, .5)), ((m_, .5), (m_, 3.1))): e = lambda p: (p[0], h, p[1]) if ax == 't' else (h, p[0], p[1]); beam(m, 'trim', Q, e(a), e(b), .16)      # noqa: E731
        w, y0, y1, o = h + .3, 9.7, 7.1, 3.1; m.poly('awn', [f.P(-w, y0, .1), f.P(w, y0, .1), f.P(w, y1 + 1.4, o), f.P(-w, y1 + 1.4, o)], two_sided=True); f.box('awn', -w, w, y1, y1 + 1.4, o, o + .05); text(f, 'WILHOIT', 0, y1 + .72, .95, o + .06, 'dark', 6.6, 'sans-serif', .04, f.dirn)
    hip(m, 'shingle', Q, L, D, 1.5, 9.8, 4.4, 'under'); f = Face(m, Q, 's', L / 2, 1); f.box('dark', -2.5, 2.5, 10.9, 12.3, .3, .5); text(f, 'WILHOIT', 0, 11.95, .4, .52, 'trim', 2.6, 'sans-serif', .03, f.dirn); text(f, 'MINERAL WATER', 0, 11.3, .42, .52, 'trim', 4.3, 'sans-serif', .03, f.dirn)
    m.cyl('trim', Q(0, 0, 14), Q(0, 0, 24.6), .13, seg=6, cap='trim')
    for i in range(7): m.poly('red' if i % 2 == 0 else 'trim', [Q(.1, 0, 24.2 - i * .4), Q(4.6, 1.2, 23.4 - i * .4), Q(4.6, 1.2, 23. - i * .4), Q(.1, 0, 23.8 - i * .4)], two_sided=True)
    for d in (-.04, .04): m.poly('blue', [Q(.1, d, 24.2), Q(1.9, .48 + d, 23.88), Q(1.9, .48 + d, 22.3), Q(.1, d, 22.6)], two_sided=True)


def block115(m):
    """f115, unlabelled: a plain white flat-roofed box with two slatted openings, in the Coos County photo (Oregon County views no. 87) at the Sanborn's place and
    width; it stands on a bank, foot at 112 ft in the picture (the 1902 survey ends here). What it was for is not known. Its unseen sides and door are assumed."""
    c, br, L, D = rect(115); Q = at(*c, br, 112.1); slab(m, 'stone', Q, -L / 2, L / 2, -D / 2, D / 2, -3, .1); n = 1 if Q.world(0, 1)[1] > c[1] else -1; H = 11.3; slab(m, 'white', Q, -L / 2, L / 2, -D / 2, D / 2, -1.5, H); slab(m, 'trim', Q, -L / 2 - .25, L / 2 + .25, -D / 2 - .25, D / 2 + .25, H, H + .35)
    f = Face(m, Q, 't', n * D / 2, n); f.dirn
    for u in (3.2, 6.8):
        u = u * (1 if Q.world(1, 0)[0] < c[0] else -1); f.box('dark', u - 1.1, u + 1.1, 4.7, 7., 0, .03); [f.box('lap', u - 1.1 + k * .37, u - .92 + k * .37, 4.7, 7., .03, .1) for k in range(6)]
    Face(m, Q, 't', -n * D / 2, -n).door(-5, 0, 7, 3)


def booth124(m):
    """f124, the plaza's north-east corner: a low open booth under a dark slatted roof (AM00165, small and part hidden)."""
    c, br, L, D = rect(124); Q = at(*c, br, 21.); posts(m, Q, 14, 12, 8., .35, 'lath'); lath_roof(m, Q, 14, 12, 2.8, 8., 2.4); counter(m, Q, L, D, 3.3, 'board')


def booth125(m):
    """f125, on Gray Boulevard: a white hip canopy, broad eaves, open above a panelled counter (AM00165, sharp)."""
    c, br, L, D = rect(125); Q = at(*c, br); base(m, Q, L, D); posts(m, Q, L, D, 8.6, .45); counter(m, Q, L, D, 3.5, 'lap'); hip(m, 'canvas', Q, L, D, 4.6, 8.6, 3.3, 'canvas', .15); [Face(m, Q, 't', k * D / 2, k).box('trim', -L / 2, L / 2, .1, 1., 0, .15) for k in (-1, 1)]


def booth141(m):
    """f141, beside it: a bigger open booth under a dark slatted roof (AM00165)."""
    c, br, L, D = rect(141); Q = at(*c, br); posts(m, Q, 18, 12, 8.4, .4, 'lath', (3, 1)); lath_roof(m, Q, 18, 12, 2.8, 8.4, 3.); counter(m, Q, L, D, 3.4, 'white')


def booth126(m):
    """f126, at the gardens' west side: white hip canopy, one closed panel with a small window, open beside it (OHS bb000403, UO PH037 b144 H00524); 7 ft off the Sanborn, as both have it."""
    c, br, L, D = rect(126); Q = at(c[0] - 6.2, c[1] + 3.3, br); base(m, Q, L, D); posts(m, Q, L, D, 8.3, .4); hip(m, 'canvas', Q, L, D, 2.4, 8.3, 4.2, 'canvas', .15); s = 1 if Q.world(0, 1)[1] > c[1] else -1; counter(m, Q, L, D, 3.4)
    f = Face(m, Q, 't', s * D / 2, s); f.box('white', -L / 2, 2.5, 0, 8.3, -.2, 0); f.window(-2, 4, 6.4, 3, 2, 1)


def booth99(m):
    """f99, off the Agricultural Building's corner: open on the Sanborn, in no photo: a plain hip-roofed booth, assumed."""
    c, br, L, D = rect(99); Q = at(*c, br); base(m, Q, L, D); posts(m, Q, L, D, 8.5); counter(m, Q, L, D, 3.4); hip(m, 'shingle', Q, L, D, 2., 8.5, 3.6, 'under')


def shelter139(m):
    """f139, over the water at the plaza's corner: an open shelter with a dark low hip roof on four posts and a railed deck on piles (AM00165, sharp)."""
    c, br, L, D = rect(139); Q = at(*c, br, 21.); a, b = L / 2 + 1.5, D / 2 + 1.; slab(m, 'plank', Q, -a, a, -b, b, -.9, .05); hip(m, 'shingle', Q, L - 2, D - 1, 3.6, 8.7, 2.6, 'under'); posts(m, Q, L - 2, D - 1, 8.7, .55, 'lath')
    for s in (-a + .5, 0, a - .5):
        for t in (-b + .4, b - .4): m.cyl('pile', Q(s, t, -.8), Q(s, t, -7), .5, seg=6, cap=None)
    s = 1 if Q.world(0, 1)[1] < c[1] else -1                                                     # rail on the water side and the ends; benches inside
    for p, q in (((-a, s * b), (a, s * b)), ((-a, s * b), (-a, 0)), ((a, s * b), (a, 0))): [beam(m, 'trim', Q, (*p, h), (*q, h), .2) for h in (3.2, 2.2)]; beam(m, 'white', Q, (*p, .9), (*q, .9), .12, 1.4)
    for x in np.linspace(-a, a, 6): beam(m, 'trim', Q, (x, s * b, 0), (x, s * b, 3.3), .3)
    slab(m, 'plank', Q, -a + 2, a - 2, *sorted((s * (b - 2.2), s * (b - .8))), 1.3, 1.5)


def fare_huts(m):
    """Two small booths beside the launch ticket office (f138, in lakefront-model): dark flat roofs, white below; AM00165. Not on the Sanborn."""
    for k, d in enumerate((11.5, 20.8)):
        Q = at(7636243. - .986 * d, 690679.4 - .165 * d, 80.5, 21.); w = 4.2; slab(m, 'white', Q, -w / 2, w / 2, -2, 2, 0, 3.4); slab(m, 'board', Q, -w / 2, w / 2, -2, 2, 3.4, 7.5)
        sheet(m, 'shingle', [Q(-3.6, 3.2, 7.4), Q(3.6, 3.2, 7.4), Q(3.6, -3.2, 8.5), Q(-3.6, -3.2, 8.5)], 'under', .4); Face(m, Q, 't', 2, 1).box('dark', -1.1, 1.1, 4., 6.4, 0, .05); Face(m, Q, 't', 2, 1).box('trim', -1.5, 1.5, 3.5, 3.7, 0, .7)


STEPS = ((7636148.0, 690672.9), (7636146.0, 690688.6), (7636345.7, 690725.0), (7636348.7, 690709.4))      # the author's trace of the landing, back to the Sanborn's top line


def landing(m):
    """Boat Landing (ground plan 47): the Sanborn's flight of five broad steps from the plaza's deck (21) to the lake (18). lakefront-model leaves this strip out of its deck."""
    a, b, c, d = (np.array(p) for p in STEPS); P = lambda u, w, y: (*(lambda q: (q[0] - O[0], y, O[1] - q[1]))((a + (d - a) * u) * (1 - w) + (b + (c - b) * u) * w),)      # noqa: E731
    n = 5; Y = [21 - .55 * (i + 1) for i in range(n)]
    for i, y in enumerate(Y):
        w0, w1 = i / n, (i + 1) / n; top = [P(0, w0, y), P(1, w0, y), P(1, w1, y), P(0, w1, y)]; sheet(m, 'plank', top, 'pile', .3); up = 21 if i == 0 else Y[i - 1]
        m.poly('pile', [P(0, w0, y - .05), P(1, w0, y - .05), P(1, w0, up - .02), P(0, w0, up - .02)], two_sided=True)
        for u in (0, 1): m.poly('pile', [P(u, w0, y), P(u, w1, y), P(u, w1, 17), P(u, w0, 17)], two_sided=True)
    m.poly('pile', [P(0, 1, 17), P(1, 1, 17), P(1, 1, Y[-1]), P(0, 1, Y[-1])], two_sided=True)
    for k in range(21): q = P(k / 20, 1.01, 0); m.cyl('pile', (q[0], 14, q[2]), (q[0], 19.6, q[2]), .45, seg=6, cap='pile')


def wc338(m):
    """f338, W.C. on the peninsula behind the mess house: the Sanborn's outline; look assumed."""
    c, br, L, D = rect(338); Q = at(*c, br); base(m, Q, L, D, 'board', .3); slab(m, 'board', Q, -L / 2, L / 2, -D / 2, D / 2, 0, 9)
    for t in (-1, 1):
        sheet(m, 'shingle', [Q(-L / 2 - 1, t * (D / 2 + 1), 8.6), Q(L / 2 + 1, t * (D / 2 + 1), 8.6), Q(L / 2 + 1, 0, 12.3), Q(-L / 2 - 1, 0, 12.3)], 'under'); f = Face(m, Q, 't', t * D / 2, t); [f.window(u, 6.3, 7.9, 2.4, 2, 1) for u in np.linspace(-17, 17, 7)]
        f = Face(m, Q, 's', t * L / 2, t); f.face('board', [(-D / 2, 8.9), (D / 2, 8.9), (0, 12.1)]); f.door(0, .3, 7.2, 3); f.box('lap', -3.2, 3.2, .3, 6.5, 3.4, 3.55)
    [Face(m, Q, 't', t * D / 2, t).box('trim', u - .06, u + .06, .3, 8.9, 0, .06) for t in (-1, 1) for u in np.arange(-L / 2 + 1.5, L / 2, 1.5)]


def health_food(m):
    """f30, Health-Food Restaurant and kitchen behind the Auditorium: the Sanborn has an open-sided dining room (51 ft) and a closed kitchen (20 ft) at its south end, frame, composition roof. In no photo: posts, rail, roof
    pitch and tables assumed."""
    c, br, L, D = rect(30); Q = at(*c, br, max(ground(*p) for p in ring(30)[0]) + .4); S = 1 if Q.world(1, 0)[1] > c[1] else -1; Q = at(*c, br if S > 0 else br + 180, Q.y); a, b = L / 2, D / 2; k = -a + 20; base(m, Q, L, D, 'plank', 0)
    slab(m, 'white', Q, -a, k, -b, b, 0, 11); f = Face(m, Q, 's', k, 1); f.door(-7, 0, 7.4, 4); f.box('dark', -1, 9, 3.6, 6.8, 0, .05); f.box('trim', -1.3, 9.3, 3.3, 3.6, 0, 1.2)
    for t in (-1, 1):
        f = Face(m, Q, 't', t * b, t); [f.window(u, 3.6, 7.6, 3.2, 2, 2) for u in (-a + 5, -a + 14)]; f.box('trim', k, a, 9.9, 11, -.3, .1); f.box('trim', k, a, 3.0, 3.25, -.2, .1)
        for u in np.linspace(k, a - .25, 7): beam(m, 'trim', Q, (u, t * (b - .25), 0), (u, t * (b - .25), 11), .5)
        for i in range(34):
            u = k + (a - k) * i / 34; beam(m, 'trim', Q, (u, t * (b - .1), .4), (u + 1.5, t * (b - .1), 3), .1); beam(m, 'trim', Q, (u + 1.5, t * (b - .1), .4), (u, t * (b - .1), 3), .1)
    f = Face(m, Q, 's', a, 1); f.box('trim', -b, b, 9.9, 11, -.3, .1); [beam(m, 'trim', Q, (a - .25, t, 0), (a - .25, t, 11), .5) for t in (-5, 5)]; [f.box('trim', *sorted((s * 5, s * b)), 3., 3.25, -.2, .1) for s in (-1, 1)]; f.box('board', -10, 10, 11.6, 14.2, .8, 1.); text(f, 'HEALTH-FOOD RESTAURANT', 0, 12.9, 1.05, 1., 'dark', 18, 'serif', .05, f.dirn)
    Face(m, Q, 's', -a, -1).door(5, 0, 7.4, 4); hip(m, 'comp', Q, L, D, 1.6, 11, 5.2, 'under', .3); m.cyl('dark', Q(-a + 8, 5, 13), Q(-a + 8, 5, 19.5), .45, seg=8, cap='dark')
    for s in np.linspace(k + 7, a - 6, 5):
        for t in (-9, 0, 9): slab(m, 'canvas', Q, s - 1.7, s + 1.7, t - 1.7, t + 1.7, 2.3, 2.5); beam(m, 'board', Q, (s, t, 0), (s, t, 2.3), .5)


def geo_sheds(m):
    """f27 and f37, 'Exhibits' by the Geological pavilion: open-sided frame sheds, f37 shingled, f27 composition roofed on the Sanborn. In no photo: assumed."""
    for i, mat, rise in ((37, 'shingle', 4.), (27, 'comp', 1.8)):
        c, br, L, D = rect(i); Q = at(*c, br); base(m, Q, L, D, 'plank', .2); posts(m, Q, L, D, 9., .45, 'trim', (2, 2)); hip(m, mat, Q, L, D, 1.5, 9., rise, 'under'); slab(m, 'board', Q, -L / 2 + 5, L / 2 - 5, -D / 2 + 5, D / 2 - 5, .2, 3.); slab(m, 'board', Q, -L / 2 + 6.5, L / 2 - 6.5, -D / 2 + 6.5, D / 2 - 6.5, 3., 4.6)


def fraternal(m):
    """f97, the Fraternal Building ('Fraternal Hall' on the sign in UO PH037 00671): the Sanborn's plastered one-storey hall, 50 x 25, a covered porch amid the lake front and an open terrace round the
    west and north sides. In no photo: heights, windows, porch columns and the low hip roof assumed."""
    sw, nw, se = np.array((7636829.8, 691013.8)), np.array((7636856.8, 691055.6)), np.array((7636851.5, 691000.7)); L, D = np.hypot(*(nw - sw)), np.hypot(*(se - sw)); c = (nw + se) / 2; br = math.degrees(math.atan2(*(nw - sw))); Q = at(*c, br, 38.4); a, b = L / 2, D / 2
    print('fraternal', c.round(1), round(br, 1), round(L, 1), round(D, 1), 'ground', [round(Q.gnd(s, t), 1) for s in (-a, a) for t in (-b - 8, -b, b)]); H = 12.5      # t is negative toward the lake
    slab(m, 'white', Q, -a, a, -b, b, -9, H); [slab(m, 'trim', Q, -a - k, a + k, -b - k, b + k, y0, y1) for k, y0, y1 in ((.3, -.2, .15), (.25, H - 1.6, H - 1.3), (.8, H - .2, H + .25))]; hip(m, 'comp', Q, L, D, 1.6, H + .25, 4.4, 'trim', .3)
    slab(m, 'plank', Q, -a, a + 8, -b - 8, -b, -.6, 0); slab(m, 'plank', Q, a, a + 8, -b, b - 5, -.6, 0)
    f = Face(m, Q, 't', -b, -1); f.door(0, 0, 8.2, 5.4); [f.window(u, 2.8, 8.4, 3.6, 2, 3) for u in (-20, -12, 12, 20)]; f = Face(m, Q, 't', b, 1); [f.window(u, 2.8, 8.4, 3.6, 2, 3) for u in (-20, -10, 0, 10, 20)]
    f = Face(m, Q, 's', a, 1); f.door(-4, 0, 8.2, 4); f.window(6, 2.8, 8.4, 3.6, 2, 3); f = Face(m, Q, 's', -a, -1); [f.window(u, 2.8, 8.4, 3.6, 2, 3) for u in (-6, 6)]
    for s in (-7, -2.6, 2.6, 7): m.cyl('trim', Q(s, -b - 6.6, 0), Q(s, -b - 6.6, 9.6), .5, seg=12, cap='trim')                          # the porch
    slab(m, 'white', Q, -8, 8, -b - 7.6, -b, 9.6, 11.2); slab(m, 'trim', Q, -8.5, 8.5, -b - 8.1, -b, 11.2, 11.6); f = Face(m, Q, 't', -b - 7.6, -1); text(f, 'FRATERNAL HALL', 0, 10.4, .8, 0, 'dark', 11.5, 'serif', .06, f.dirn)
    R_ = (((-a, -b - 8), (-7, -b - 8)), ((7, -b - 8), (a + 8, -b - 8)), ((a + 8, -b - 8), (a + 8, b - 5)), ((-a, -b - 8), (-a, -b)))
    for p, q in R_:
        n = max(1, round(math.dist(p, q) / 1.)); [beam(m, 'trim', Q, (*p, h), (*q, h), .25) for h in (2.9, .5)]; [beam(m, 'trim', Q, (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, 0), (p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, 2.9), .14 if i % 6 else .4) for i in range(n + 1)]
    for s in np.linspace(-a + .5, a + 7.5, 8):
        for t in (-b - 7.5, *(() if s < a else (-b + 4, b - 5.5))):
            y = Q.gnd(s, t)
            if y < -.7: beam(m, 'trim', Q, (s, t, y - .8), (s, t, -.5), .6)
    n = 0; y = 0.                                                                                                              # steps down to the lake walk
    while n < 24 and y > Q.gnd(0, -b - 8 - n) + .3: y -= .55; slab(m, 'plank', Q, -6.5, 6.5, -b - 9.05 - n, -b - 8 - n, y - .4, y); n += 1
    print('fraternal steps', n)


def pergola(m):
    """f237, beside the Emergency Hospital: 2 x 8 white columns on the Sanborn's outline, close cross rafters under lath strips; with the small gateway pergola the same photo shows by the
    fountain (within about 10 ft). The urns are in gardens-model."""
    c, br, L, D = rect(237); Q = at(*c, br); n = 8; a, b = L / 2 - 5, D / 2 - 2; top = max(Q.gnd(s, t) for s in (-a, a) for t in (-b, b)) + 10.6
    lev = lambda s: top - 2.2 * (s * (1 if Q.gnd(a, 0) < Q.gnd(-a, 0) else -1) + a) / (2 * a)      # noqa: E731  the roof falls with the garden
    def frame(Q, a, b, n, y, o, so, step):
        for i in range(n):
            s = -a + 2 * a * i / (n - 1)
            for t in (-b, b): g = Q.gnd(s, t); m.cyl('white', Q(s, t, g - .6), Q(s, t, y(s) - .5), .62, seg=14, cap='white'); slab(m, 'trim', Q, s - .8, s + .8, t - .8, t + .8, y(s) - .5, y(s) - .1)
        for t in (-b, b): beam(m, 'trim', Q, (-a - so, t, y(-a - so) + .35), (a + so, t, y(a + so) + .35), .7, .9)
        for s in np.arange(-a - so, a + so + .01, step): beam(m, 'trim', Q, (s, -b - o, y(s) + 1.1), (s, b + o, y(s) + 1.1), .32, .7)
        for t in np.linspace(-b - o + .4, b + o - .4, max(4, round((2 * b + 2 * o) / 1.7))): beam(m, 'trim', Q, (-a - so, t, y(-a - so) + 1.55), (a + so, t, y(a + so) + 1.55), .4, .2)
    frame(Q, a, b, n, lev, 2.6, 4.2, 1.5); print('pergola', round(L, 1), round(D, 1), 'top', round(top + Q.y, 1))
    S = At(O, 7635488.5, 689812., 70., 0.); S.y = ground(*S.world(0, 0)); frame(S, 8.2, 2.6, 2, lambda s: 10.4, 1.8, 3.6, 1.5)      # the gateway, before the fountain (camera re-solved 2026-12-23, gardens-model)


def gatehouse(m):
    """f327, the entrance on St. Helens Road by the American Inn: a white hip-roofed gatehouse open in bays on both long sides. The road side in LoC stereo 2022653994, the field side
    in UO PH037 00928 (sizes scaled from its Sanborn length). The passage inside is assumed."""
    c, br, L, D = rect(327); Q = at(*c, br, 40.6); H = 8.7; base(m, Q, L + 3, D + 3, 'plank', .1); a, b = L / 2, D / 2; field = 1 if Q.world(0, 1)[1] > c[1] else -1
    for s in (-1, 1): slab(m, 'white', Q, *sorted((s * a, s * (a - .3))), -b, b, 0, H)
    for t in (-1, 1):
        f = Face(m, Q, 't', t * b, t); f.box('white', -a, a, H - 1.3, H, -.3, 0); f.box('trim', -a, a, H - 1.4, H - 1.15, 0, .1)
        for u, w in ((-a + .9, 1.8), (-a + 7.6, .35), (-5.2, 2.4), (-1.2, 2.2), (a - 13.6, .35), (a - 7.5, .35), (a - .8, 1.6)) if t == field else [(u, .5) for u in np.linspace(-a + .25, a - .25, 8)]: f.box('white', u - w / 2, u + w / 2, 0, H - 1.2, -.3, 0)
    for u in (-9.5, 0, 9.5): slab(m, 'board', Q, u - .1, u + .1, -b + 2, b - 2, 0, 3.4)
    slab(m, 'dark', Q, -a + .4, a - .4, -b + .4, b - .4, H - .6, H - .5); hip(m, 'shingle', Q, L, D, 2.3, H, 4.5, 'under')


def road_stand(m):
    """f326 'Booth' beside the gatehouse: the refreshment stand of LoC stereo 2022653994, a counter under two canvas hoods and a flat canvas awning on poles beyond it. By eye."""
    c, br, L, D = rect(326); Q = at(*c, br); base(m, Q, L, D); counter(m, Q, L, D, 3.3, 'board'); posts(m, Q, L, D, 7.4, .3, 'trim', (3, 1)); e = 1 if Q.world(1, 0)[0] > c[0] else -1
    for s0, s1 in ((-L / 2 - 1, -1.), (1., L / 2 + 1)):
        P = [(-D / 2 - 2.6, 6.3), (-D / 2 - .8, 8.), (-1.6, 9.3), (1.6, 9.3), (D / 2 + .8, 8.), (D / 2 + 2.6, 6.3)]
        for (t0, y0), (t1, y1) in zip(P, P[1:]): sheet(m, 'canvas', [Q(s0, t0, y0), Q(s1, t0, y0), Q(s1, t1, y1), Q(s0, t1, y1)], t=.06)
    x0, x1 = L / 2 + 2, L / 2 + 28; g = lambda s, t: Q.gnd(e * s, t)      # noqa: E731
    for s in (x0, (x0 + x1) / 2, x1):
        for t in (-6, 6): m.cyl('board', Q(e * s, t, g(s, t) - .5), Q(e * s, t, 9.1 + g(s, 0) - (t > 0) * .8), .14, seg=6, cap=None)
    for u, v in ((x0, (x0 + x1) / 2), ((x0 + x1) / 2, x1)): sheet(m, 'canvas', [Q(e * u, -6.6, 9.1 + g(u, 0)), Q(e * v, -6.6, 9.1 + g(v, 0)), Q(e * v, 6.6, 8.3 + g(v, 0)), Q(e * u, 6.6, 8.3 + g(u, 0))], t=.06)


def inn_sheds(m):
    """f330, by the American Inn's far end, and f337, 'Fire Wks., to be removed' on the June sheet: plain board sheds on the Sanborn's outlines. In no photo: all assumed."""
    for i, H, rise in ((330, 8., 3.), (337, 8.5, 4.)):
        c, br, L, D = rect(i); Q = at(*c, br); base(m, Q, L, D, 'board', .3); slab(m, 'board', Q, -L / 2, L / 2, -D / 2, D / 2, 0, H)
        for t in (-1, 1):
            sheet(m, 'shingle', [Q(-L / 2 - .8, t * (D / 2 + .8), H - .3), Q(L / 2 + .8, t * (D / 2 + .8), H - .3), Q(L / 2 + .8, 0, H + rise), Q(-L / 2 - .8, 0, H + rise)], 'under'); f = Face(m, Q, 's', t * L / 2, t); f.face('board', [(-D / 2, H - .1), (D / 2, H - .1), (0, H + rise - .2)])
            f = Face(m, Q, 't', t * D / 2, t); [f.box('lap', u - .06, u + .06, .3, H - .4, 0, .05) for u in np.arange(-L / 2 + 1, L / 2, 1.2)]
        Face(m, Q, 's', L / 2, 1).door(0, .3, 7, 3.2)


LAMPS = ((7634637., 690392.), (7634651., 690352.), (7634629., 690308.), (7634677., 690319.), (7634674., 690300.))      # off LoC stereo 2022653994 through its solved camera, 10-15 ft either way
WALK = ((7634652., 690394.), (7634640., 690355.), (7634638., 690325.), (7634645., 690291.), (7634640., 690268.), (7634624., 690258.))      # its second walk, from the gatehouse to the inn's drive


def smooth(p, k=3):
    for _ in range(k): p = [p[0], *[(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(p, p[1:]) for t in (.25, .75)], p[-1]]
    return p


def inn_lamps(m):
    """The five bollard cluster lamps between the gatehouse and the inn (LoC stereo 2022653994): the Esplanade's lamp."""
    import furniture
    for e, n in LAMPS:
        Q = at(e, n, 0.); lo = min(Q.gnd(s, t) for s in (-1, 1) for t in (-1, 1)); p = Q(0, 0, 0); slab(m, 'trim', Q, -.62, .62, -.62, .62, lo - .8, 2.5); slab(m, 'trim', Q, -.45, .45, -.45, .45, 2.5, 3.2); furniture.cluster_lamp(m, p[0], p[2], Q.y + 3.2, lod=1)


def garden_fountain(m):
    """The fountain (ground plan 108) of the Experimental Gardens: the Sanborn's octagon beside the pergola; look from LoC stereo 2022654047: a flared white basin, two broad steps, planting in the middle.
    22 ft across by the photo (17.5 on the Sanborn). Water level assumed."""
    c = (7635477., 689857.); Q = at(*c, 20.); Q.y = max(ground(c[0] + 10 * math.cos(k), c[1] + 10 * math.sin(k)) for k in np.linspace(0, 6.28, 9)[:-1]); k = [(math.cos(math.pi * (i + .5) / 4), math.sin(math.pi * (i + .5) / 4)) for i in range(8)]
    prof = [(13.6, -3.), (13.6, .55), (12.2, .55), (12.2, 1.1), (10., 1.1), (9.6, 1.5), (10.9, 3.1), (11.3, 3.2), (11.3, 3.5), (10.2, 3.5), (9.2, 1.9)]
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for (a, b), (d, e) in zip(k, k[1:] + k[:1]): m.poly('trim', [Q(r0 * a, r0 * b, y0), Q(r0 * d, r0 * e, y0), Q(r1 * d, r1 * e, y1), Q(r1 * a, r1 * b, y1)], two_sided=True)
    top = [Q(10 * a, 10 * b, 2.8) for a, b in k]; m.poly('water', top, two_sided=True); m.cyl('stone', Q(0, 0, 1.5), Q(0, 0, 3.1), 2.6, seg=12, cap='stone'); m.cyl('trim', Q(0, 0, 3), Q(0, 0, 6.4), .12, seg=6, cap='trim'); rng = np.random.default_rng(108)
    for i in range(150): r, t = 2.5 * math.sqrt(rng.uniform()), rng.uniform(0, 6.28); p = np.array(Q(r * math.cos(t), r * math.sin(t), 3.1 + rng.uniform(0, 2.2) * (1 - r / 3.4))); d, e = rng.normal(size=(2, 3)) * .28; m.poly('leaf', [p - d, p - e, p + d, p + e], two_sided=True)


LF = lambda x, z: _F.to_world(x, z)      # noqa: E731  lakefront-model's frame: x north-east along the shore, z up the Grand Stairway, the bandstand at 0


def shell_boats(m):
    """The sculpture groups at the two ends of the Boat Landing (Philip Martiny's fountains, statues.marine_fountain: Venus on the west, Neptune with the trident on the east, each with a triton behind): AM00165 and UO PH037 b228 00002, placed within ~10 ft along the Esplanade's lake edge, just outside its rail."""
    import statues
    for (x0, z0), (x1, z1), d, who, back in (((-63., -142.), (-100., -158.5), 36., 'venus', 16.5), ((100., -60.7), (138.4, -42.1), 27., 'neptune', 14.)):
        u = np.array([x1 - x0, z1 - z0]) / math.hypot(x1 - x0, z1 - z0); n = np.array([u[1], -u[0]]); n = n if n[1] < 0 else -n; w = lambda a, b: LF(*(np.array([x0, z0]) + u * a + n * b))      # noqa: E731
        a, b = np.array(w(0, 0)), np.array(w(1, 0)); br = math.degrees(math.atan2(*(b - a))); Q = At(O, *w(d, 10.6), br, 20.9); slab(m, 'pile', Q, -7.5, 9.5, -5.4, 5.4, -1., 0)
        for s in (-6.5, -2, 3.5, 8.5): [m.cyl('pile', Q(s, t, -.9), Q(s, t, -7), .5, seg=6, cap=None) for t in (-4.7, 4.7)]
        T = At(O, *w(d - 2.8 - back, 9.), br, 20.9); slab(m, 'pile', T, -1.6, 1.6, -1.8, 1.8, -1, 0); m.cyl('pile', T(0, 0, -.9), T(0, 0, -7), .5, seg=6, cap=None)
        print('shell boat', [round(float(v), 1) for v in w(d - 2.8, 10.6)], who, statues.marine_fountain(m, 'trim', Q(-2.8, 0, 0), turn=180. - br, h=.2, who=who) + statues.triton(m, 'trim', T(0, 0, 0), turn=-br, h=.12, scale=1.25))


def dome_kiosk(m):
    """Refreshment kiosk on Gray Boulevard just east of the Grand Stairway's foot (b228 00002, AM00165, OHS bb000403): octagonal counter, posts, a flared eave and a dark ribbed dome with a finial.
    12 ft over the counter and 20 ft high, scaled from the people round it; placed by b225 00025's camera (lakefront-model/scripts/stair_tri3.py), +-5 ft."""
    e, n = LF(78., 167.); Q = At(O, e, n, 0., 0.); k8 = [(math.cos(math.pi * (i + .5) / 4), math.sin(math.pi * (i + .5) / 4)) for i in range(8)]; g = [ground(*Q.world(6.4 * a, 6.4 * b)) for a, b in k8]; Q.y = max(g) + .15; lo = min(g) - Q.y - 1
    def lathe(prof, mat, k=k8):      # noqa: E306
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            for (a, b), (c, d) in zip(k, k[1:] + k[:1]):
                q = [Q(r0 * a, r0 * b, y0), Q(r0 * c, r0 * d, y0), Q(r1 * c, r1 * d, y1), Q(r1 * a, r1 * b, y1)]; m.poly(mat, q[:2] + q[2:3] if r1 < .01 else q, two_sided=True)
    lathe([(6.6, lo), (6.6, .1), (0., .1)], 'plank'); lathe([(6.1, .1), (6.1, 3.7)], 'white'); lathe([(6.1, 3.7), (6.6, 3.7), (6.6, 3.95), (4.9, 3.95), (4.9, 3.7)], 'trim'); lathe([(6.14, .3), (6.14, .8)], 'trim')
    for a, b in k8: m.cyl('board', Q(5.8 * a, 5.8 * b, .1), Q(5.8 * a, 5.8 * b, 9.7), .24, seg=8, cap=None)
    lathe([(5.3, 9.3), (5.3, 9.9), (6.3, 9.9), (6.3, 9.3), (5.3, 9.3)], 'board'); lathe([(7.9, 9.1), (6.6, 9.9), (5.7, 10.7)], 'shingle'); lathe([(7.9, 9.0), (5.4, 9.8)], 'under')
    D = [(5.7 * math.cos(t) ** .62, 10.7 + 6.1 * math.sin(t) ** 1.1) for t in np.linspace(0, math.pi / 2, 9)]; D[-1] = (.0, 16.8); lathe(D, 'comp')
    for a, b in k8: P = [Q((r + .05) * a, (r + .05) * b, y + .03) for r, y in D]; [m.cyl('shingle', p, q, .1, seg=5, cap=None) for p, q in zip(P, P[1:])]
    for y0, y1, r in ((16.6, 17.1, .5), (17.1, 17.7, .2), (17.7, 18.2, .36), (18.2, 18.7, .14), (18.7, 19.6, .06)): m.cyl('shingle', Q(0, 0, y0), Q(0, 0, y1), r, seg=8, cap='shingle')


def folding_seats(m):
    """The audience's folding slat benches (b228 00002, AM00165; UO PH037 b216 00891 close up): six rows in an arc on the bandstand's stair side in three blocks, and three rows east of it by the lake.
    In 00891 a striped canopy covers some of them; both summer views show them in the open, as here. Row spacing and bench length by eye."""
    def seat(x, z, a, n=0):      # a: where the sitter looks, degrees in the lake-front frame      # noqa: E306
        e, no = LF(x, z); f = LF(x + math.sin(math.radians(a)), z + math.cos(math.radians(a))); br = math.degrees(math.atan2(f[0] - e, f[1] - no)); Q = At(O, e, no, br, 21.03 + _F.plaza_level(x, z)); w = 2.
        for s in (-.05, .33, .7): beam(m, 'door', Q, (s, -w, 1.45), (s, w, 1.45), .3, .07)
        for v in (1.95, 2.35, 2.75): beam(m, 'door', Q, (-.35 - (v - 1.45) * .28, -w, v), (-.35 - (v - 1.45) * .28, w, v), .07, .26)
        for t in (-w + .25, w - .25): beam(m, 'door', Q, (.8, t, 0), (-.72, t, 2.9), .09); beam(m, 'door', Q, (-.75, t, 0), (.72, t, 1.42), .09)
    count = 0
    for i in range(6):
        r = 31. + 3.5 * i; step = math.degrees(4.25 / r)
        for a0, a1 in ((-104., -66.), (-56., 22.), (30., 66.)):      # (a taller bandstand, so the arc starts farther out, 2026-12-23)
            k = int((a1 - a0) / step); off = (a1 - a0 - k * step) / 2
            for j in range(k): a = math.radians(a0 + off + (j + .5) * step); seat(-1.2 + r * math.sin(a), r * math.cos(a), math.degrees(a) + 180); count += 1
    for i in range(3):
        for j in range(4): seat(48. + 4.4 * j * .93, -34. + 4.4 * j * .37 - 4 * i, 201.); count += 1
    print('folding seats', count)


def garden_wc(m):
    """The W.C. at the south-west corner of Davenport's yard: on Sanborn sheet 2 and in LoC stereo 2022654047 (gardens-model's camera): a small white hut, a dark louvred band under the eaves, a low dark hip roof."""
    Q = at(7635395., 689938., 74.); L, D, H = 14., 12., 7.8; base(m, Q, L, D, 'board', .3); slab(m, 'white', Q, -L / 2, L / 2, -D / 2, D / 2, 0, H)
    for ax, c, u in (('s', L / 2, D / 2), ('t', D / 2, L / 2)):
        for sg in (-1, 1): f = Face(m, Q, ax, sg * c, sg); f.box('dark', -u + .5, u - .5, 6.3, 7.5, 0, .05); [f.box('lap', -u + .5, u - .5, y, y + .09, .05, .16) for y in (6.5, 6.8, 7.1, 7.4)]; f.box('trim', -u, u, 6., 6.25, 0, .12); [f.box('trim', *sorted((k * u, k * (u - .45))), .3, H, 0, .1) for k in (-1, 1)]
    hip(m, 'shingle', Q, L, D, 1.3, H, 2.4, 'under'); f = Face(m, Q, 't', -D / 2, -1); [f.door(u, .3, 6., 2.4) for u in (-4., 4.)]


RUSTIC = (7637489., 690128.)      # MCL JWpic-000129 through manufactures-model's camera, the distance from its counter's height


def rustic_kiosk(m):
    """The log kiosk at Manufactures' corner (MCL JWpic-000129): slab-sided counter with two signs, peeled log posts with braces, an open pole roof (not covered yet in the picture) and a tall mast.
    The signs' lettering can't be read, so they are blank."""
    e, n = RUSTIC; Q = At(O, e, n, 146.5, 0.); a = 3.7; Q.y = max(turf_z(*Q.world(s, t)) for s in (-a, a) for t in (-a, a)) + .1; slab(m, 'lath', Q, -a, a, -a, a, -2., 3.3); slab(m, 'board', Q, -a - .55, a + .55, -a - .55, a + .55, 3.3, 3.5)
    for ax in 'st':
        for sg in (-1, 1):
            f = Face(m, Q, ax, sg * a, sg); [f.box('under', u - .05, u + .05, -.3, 3.3, 0, .05) for u in np.arange(-a + .35, a, .62)]
            for u0, u1 in ((-3.4, -1.2), (-.1, 2.8)): f.box('trim', u0 - .1, u1 + .1, 1.65, 3.05, .05, .1); f.box('comp', u0, u1, 1.75, 2.95, .1, .13)
    b, top = 3.1, 8.6; P = [(s, t) for s in (-b, 0, b) for t in (-b, 0, b) if (s, t) != (0, 0)]
    for s, t in P: m.cyl('plank', Q(s, t, 3.4), Q(s, t, top), .25, seg=8, cap=None)
    for s in (-b, b): m.cyl('plank', Q(s, -b - .3, top), Q(s, b + .3, top), .24, seg=8, cap='plank'); m.cyl('plank', Q(-b - .3, s, top + .05), Q(b + .3, s, top + .05), .24, seg=8, cap='plank')
    for s, t in P:
        for ds, dt in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if abs(s + ds) <= b and abs(t + dt) <= b and (abs(s) == b and dt or abs(t) == b and ds): m.cyl('plank', Q(s, t, top - 1.3), Q(s + ds * 1.1, t + dt * 1.1, top - .1), .09, seg=5, cap=None)
    r, y0, y1 = 5.3, 7.9, 11.; C = [(-r, -r), (r, -r), (r, r), (-r, r)]
    for p, q in zip(C, C[1:] + C[:1]): m.cyl('plank', Q(*p, y0), Q(*q, y0), .13, seg=6, cap='plank'); m.cyl('plank', Q(*p, y0), Q(0, 0, y1), .15, seg=6, cap=None); c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); m.cyl('plank', Q(*c, y0), Q(0, 0, y1), .12, seg=6, cap=None)
    m.cyl('board', Q(0, 0, 9.4), Q(0, 0, 14.), .2, seg=8, cap='board'); m.cyl('board', Q(0, 0, 14.), Q(0, 0, 19.6), .1, seg=6, cap=None); m.cyl('board', Q(0, 0, 14.), Q(0, 0, 14.4), .24, seg=8, cap='board'); m.cyl('board', Q(0, 0, 19.6), Q(0, 0, 20.), .22, seg=8, cap='board')


def court_rails(m):
    """The low post-and-pole rail round the lawn's end and two long slatted benches east of Manufactures (JWpic-000129). The benches stand where the picture has them (~10 ft); the picture's lawn end lies
    about 50 ft west of the one drawn from the ground plan, so the rail follows the drawn lawn."""
    P = [(7637653., 690121.5), (7637650.5, 690128.), (7637656., 690140.5), (7637661.5, 690153.), (7637667., 690165.5), (7637671.5, 690174.5), (7637684., 690174.), (7637697., 690173.5)]; g = [turf_z(*p) for p in P]; X = [np.array([e - O[0], z, O[1] - n]) for (e, n), z in zip(P, g)]
    for x in X: m.cyl('plank', x + (0, -.6, 0), x + (0, 3.3, 0), .17, seg=6, cap='plank')
    for a, b in zip(X, X[1:]): m.cyl('plank', a + (0, 3.15, 0), b + (0, 3.15, 0), .09, seg=5, cap=None)
    for (e0, n0), (e1, n1) in (((7637512.2, 690201.3), (7637518.4, 690209.2)), ((7637518.8, 690211.), (7637524., 690218.))):
        c = ((e0 + e1) / 2, (n0 + n1) / 2); br = math.degrees(math.atan2(e1 - e0, n1 - n0)); Q = At(O, *c, br, 0.); Q.y = np.mean([turf_z(*Q.world(s, 0)) for s in (-4, 0, 4)]); w = 4.6
        for t in (.2, .62, 1.04): beam(m, 'door', Q, (-w, t, 1.45), (w, t, 1.45), .3, .1)
        for v in (1.95, 2.4, 2.85): beam(m, 'door', Q, (-w, -.1 - (v - 1.5) * .25, v), (w, -.1 - (v - 1.5) * .25, v), .09, .3)
        for s in (-w + .5, 0, w - .5): beam(m, 'dark', Q, (s, 1.1, -.4), (s, 1., 1.4), .12); beam(m, 'dark', Q, (s, .1, -.4), (s, -.48, 3.1), .12); beam(m, 'dark', Q, (s, -.05, 1.35), (s, 1.15, 1.35), .1)


def chained_lawn(m):
    """Burpee's second chained lawn, beside the Foreign Palace's south-east end: bollards, chain and the mask urn (UO PH037 b144 H00523, by a camera solved on the two palaces).
    The posts follow the author's traced lawn: in the picture the far side fits it within a few feet, the near corner lies about 35 ft further out. The urn is where the
    picture has it (+-15 ft along the view). The flower beds round it (cannas, staked plants) are left out."""
    from lawns import chained_posts, mask_urn
    from shapely.geometry import Point
    P = lambda e, n: (e - O[0], turf_z(e, n), O[1] - n)      # noqa: E731
    f = read(LC / 'qgis/walks.gpkg', layer='walk_areas'); kind = f[3][list(f[0]['fields']).index('kind')]
    lawn = next(g for g in (from_wkb(w) for w, k in zip(f[2], kind) if k == 'lawn') if g.contains(Point(LAWN_URN))).buffer(-.9).exterior
    k = round(lawn.length / 16.); chained_posts(m, [P(*lawn.interpolate(i / k, normalized=True).coords[0]) for i in range(k)], 'trim', 'dark')
    mask_urn(m, *P(*LAWN_URN), math.radians(56.2), 'trim', 'under')


LAWN_URN = (7636806., 689548.)
FID = (27, 30, 37, 83, 97, 99, 113, 115, 124, 125, 126, 139, 141, 237, 326, 327, 330, 337, 338)

if __name__ == '__main__':
    m = Mesh(MATS)
    for f in (booth83, wilhoit, block115, booth124, booth125, booth141, booth126, booth99, shelter139, fare_huts, landing, wc338, health_food, geo_sheds, fraternal, pergola, gatehouse, road_stand, inn_sheds, inn_lamps, garden_fountain, shell_boats, dome_kiosk, folding_seats, garden_wc, rustic_kiosk, court_rails, chained_lawn): f(m)
    print(write_glb(m, R / 'out/small.glb', 0., 'small-buildings', 'small-buildings-model/build_small.py')); place(R / 'out/placement.json', O, {'features': FID, 'roads_2913': [[[list(q) for q in LineString(smooth(WALK)).buffer(6.5, cap_style='flat').exterior.coords]]]})

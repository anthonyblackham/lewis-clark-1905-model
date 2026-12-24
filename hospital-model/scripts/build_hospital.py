"""The Exposition's Emergency Hospital, 1905 (feature 191, ground plan no. 156) with the open rustic shelter beside it (192).
Feet: x east from the front wall (0; the back wall is -29.86), z south from the north end (0 .. 62.6), y up from 75 ft city datum, the drive's
printed level. Openings, columns, railing and heights were read off Multnomah County Library JWpic-000164a through its solved camera
(scripts/camera_match.py). out/hospital.glb, out/hospital_review.glb (with ground), out/placement.json. --fast skips the review file."""
import sys, json, math; from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT.parent / 'building-kit'), str(ROOT.parent / 'scripts')]
import numpy as np, plan as P
from mesh import Mesh, write_glb
from detail import Wall, text, slope, review_ground
from furniture import cluster_lamp, sphere, tube
from matplotlib.path import Path as MP
MATS = {'plaster': ([.87, .85, .79, 1], .95), 'trim': ([.95, .94, .90, 1], .85), 'deck': ([.86, .85, .81, 1], .95), 'glass': ([.16, .20, .22, 1], .25), 'dark': ([.06, .06, .06, 1], .9), 'curtain': ([.90, .89, .84, 1], 1.), 'blind': ([.62, .61, .55, 1], 1.),
        'floor': ([.62, .57, .49, 1], .95), 'letter': ([.10, .09, .08, 1], .8), 'bench': ([.70, .67, .60, 1], .9), 'pole': ([.42, .32, .22, 1], 1.), 'pole2': ([.33, .25, .17, 1], 1.), 'board': ([.40, .33, .25, 1], 1.), 'shake': ([.45, .40, .33, 1], 1.),
        'leaf': ([.20, .32, .13, 1], 1.), 'leaf2': ([.29, .42, .18, 1], 1.), 'bloom': ([.80, .42, .40, 1], 1.), 'soil': ([.33, .26, .19, 1], 1.), 'walk': ([.80, .77, .69, 1], 1.), 'road': ([.72, .66, .54, 1], 1.), 'staff': ([.93, .92, .88, 1], .9), 'lamp': ([.80, .80, .76, 1], .6), 'globe': ([.98, .98, .96, 1], .35),
        'red': ([.68, .14, .16, 1], .9), 'white': ([.95, .95, .93, 1], .9), 'blue': ([.13, .18, .42, 1], .9)}
L, D = P.L, P.W; J = json.load(open(ROOT / 'data/cam.json'))['dims']
FL = .75; CT = 13.0; RT = 15.57; SOF = 12.15; PZ0, PZ1 = P.PZ; PX = 8.7; FOOT = -7.
RNG = np.random.default_rng(156)


def bar(m, mat, a, b, t=.13, d=None):
    """square stick from a to b"""
    a, b = np.array(a, float), np.array(b, float); ax = (b - a) / np.linalg.norm(b - a); r = np.array([0, 1., 0]) if abs(ax[1]) < .9 else np.array([1., 0, 0]); u = np.cross(ax, r); u /= np.linalg.norm(u); v = np.cross(u, ax); d = d or t
    q = [u * t / 2 + v * d / 2, -u * t / 2 + v * d / 2, -u * t / 2 - v * d / 2, u * t / 2 - v * d / 2]
    for i in range(4):
        f = [a + q[i], a + q[(i + 1) % 4], b + q[(i + 1) % 4], b + q[i]]; c = np.cross(f[1] - f[0], f[2] - f[0]); m.poly(mat, f if c @ (q[i] + q[(i + 1) % 4]) > 0 else f[::-1])


def window(m, w, s0, s1, y0, y1, curtain=1, drop=0., lift=0., cols=3, rows=2):
    """Double-hung sash in a plain casing with a sill; s0..s1, y0..y1 = casing outside. drop / lift = the sashes open that far."""
    c = .38; a, b, g0, g1 = s0 + c, s1 - c, y0 + c * .8, y1 - c; mid = (g0 + g1) / 2 + .15
    w.box('trim', s0, a, y0, y1, 0, .16); w.box('trim', b, s1, y0, y1, 0, .16); w.box('trim', s0 - .06, s1 + .06, g1, y1, 0, .2); w.box('trim', s0 - .28, s1 + .28, y0 - .16, y0 + .12, 0, .42)
    w.face('dark', [(a, g0), (b, g0), (b, g1), (a, g1)], .01)
    if curtain:
        lo, hi = (g0, mid) if curtain == 1 else (mid, g1); n = 14                      # gathered curtain in one sash
        for i in range(n): w.face('curtain' if i % 2 else 'blind', [(a + (b - a) * i / n, lo), (a + (b - a) * (i + 1) / n, lo), (a + (b - a) * (i + 1) / n, hi), (a + (b - a) * i / n, hi)], .025)
    def sash(p, q, o, bars, glass=True):
        f = .17
        w.box('trim', a, a + f, p, q, o - .05, o + .05); w.box('trim', b - f, b, p, q, o - .05, o + .05); w.box('trim', a, b, p, p + f, o - .05, o + .05); w.box('trim', a, b, q - f, q, o - .05, o + .05)
        if bars:
            for k in range(1, cols): s = a + f + (b - a - 2 * f) * k / cols; w.box('trim', s - .035, s + .035, p, q, o - .03, o + .03)
            for k in range(1, rows): y = p + f + (q - p - 2 * f) * k / rows; w.box('trim', a, b, y - .035, y + .035, o - .03, o + .03)
    sash(mid - .08 - drop, g1 - drop, .10, True); sash(g0 + lift, mid + .08 + lift, .06, False)


def column(m, x, z, y0, y1):
    m.box('trim', x - .85, x + .85, y0, y0 + .25, z - .85, z + .85); R = [(.80, y0 + .25), (.82, y0 + .42), (.72, y0 + .55), (.66, y0 + .6)]
    H = y1 - y0 - 1.25; R += [((.66 - .14 * (k / 8) ** 1.6), y0 + .6 + H * k / 8) for k in range(9)][1:]; R += [(.60, y1 - .6), (.60, y1 - .52), (.52, y1 - .48), (.54, y1 - .38), (.72, y1 - .26)]
    n = 20; pos, nor, idx = [], [], []
    for i, (r, y) in enumerate(R):
        for j in range(n): t = 2 * math.pi * j / n; pos.append((x + r * math.cos(t), y, z + r * math.sin(t))); nor.append((math.cos(t), 0, math.sin(t)))
    for i in range(len(R) - 1):
        for j in range(n): a, b = i * n + j, i * n + (j + 1) % n; idx += [a, a + n, b, b, a + n, b + n]
    m.add('trim', pos, nor, idx); m.box('trim', x - .75, x + .75, y1 - .26, y1, z - .75, z + .75)


def rail(m, a, b, bays, post=.95, ends=(1, 1)):
    """Roof railing from a to b (x, z): boxed posts, each bay an X panel, three flat rails, an X panel (as in the photo). bays = post positions 0..1 along it."""
    a, b = np.array(a, float), np.array(b, float); N = np.linalg.norm(b - a); e = (b - a) / N; Q = lambda s, y: (a[0] + e[0] * s, y, a[1] + e[1] * s)      # noqa: E731
    bar(m, 'trim', Q(0, RT - .13), Q(N, RT - .13), .42, .26); bar(m, 'trim', Q(0, CT + .32), Q(N, CT + .32), .22, .24); P0 = [t * N for t in bays]
    for i, s in enumerate(P0):
        if (i == 0 and not ends[0]) or (i == len(P0) - 1 and not ends[1]): continue
        x, _, z = Q(s, 0); h = post / 2; m.box('trim', x - h, x + h, CT, RT - .2, z - h, z + h)
    lo, hi = CT + .44, RT - .26
    for p, q in zip(P0, P0[1:]):
        p, q = p + post / 2, q - post / 2; g = q - p
        if g < .6: continue
        if g < 1.6: cuts = [(p, q, 0)]
        else: x = min(2.3, g * .31); cuts = [(p, p + x, 1), (p + x, q - x, 0), (q - x, q, 1)]
        for s, t, X in cuts:
            if X: bar(m, 'trim', Q(s, lo), Q(t, hi), .1, .13); bar(m, 'trim', Q(s, hi), Q(t, lo), .1, .13)
            else:
                for k in (1, 2): y = lo + (hi - lo) * k / 3; bar(m, 'trim', Q(s, y), Q(t, y), .1, .14)
            if t < q - .01: bar(m, 'trim', Q(t, lo), Q(t, hi), .16, .16)


def flag(m, x, y, z, fly=6.6, hoist=3.9):
    """Stars and stripes from a staff at (x, z), top y, flying south and sagging."""
    n = 9; S = lambda f, h: (x + .28 * math.sin(f * 7), y - h * hoist - 2.1 * f ** 1.3 + .12 * math.sin(f * 9), z + f * fly)      # noqa: E731
    for r in range(13):
        for i in range(n):
            f0, f1, h0, h1 = i / n, (i + 1) / n, r / 13, (r + 1) / 13; c = 'blue' if r < 7 and i < 4 else ('white' if r % 2 else 'red'); m.poly(c, [S(f0, h1), S(f1, h1), S(f1, h0), S(f0, h0)], two_sided=True)


def leaves(m, c, r, n, s=(.18, .34), bloom=0):
    for i in range(n):
        v = RNG.normal(size=3); v /= np.linalg.norm(v); p = np.array(c) + v * np.array(r) * RNG.uniform(.45, 1.05); a = RNG.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, RNG.normal(size=3)); b /= np.linalg.norm(b); k = RNG.uniform(*s)
        m.poly('bloom' if RNG.random() < bloom else ('leaf' if i % 3 else 'leaf2'), [p - a * k, p - b * k * .6, p + a * k, p + b * k * .6], two_sided=True)


def ground(x, z):
    """the ground at the walls, from the photo: level at the south-east corner, falling north and west"""
    return -.1 - 2.4 * max(0, min(1, (52 - z) / 52)) * (1 if z < PZ0 else .35) - 3.7 * max(0, min(1, -x / D)) ** 1.0 - (1.2 * max(0, -x / D) if z < 20 else 0)


def hospital(m):
    E, S, N, W_ = Wall(m, 'x', 0, 1), Wall(m, 'z', L, 1), Wall(m, 'z', 0, -1), Wall(m, 'x', -D, -1)
    dz = (27.1, 35.5); dh = 9.75                                              # entrance frame
    for a, b, y0, y1 in ((0, dz[0], FOOT, SOF), (dz[1], L, FOOT, SOF), (dz[0], dz[1], FOOT, FL), (dz[0], dz[1], dh, SOF)): E.face('plaster', [(a, y0), (b, y0), (b, y1), (a, y1)])
    for w, a, b in ((S, -D, 0), (N, -D, 0), (W_, 0, L)): w.face('plaster', [(a, FOOT), (b, FOOT), (b, SOF), (a, SOF)])
    # frieze band, soffit, dentils, cornice, following the portico
    ring = lambda o: [(-D - o, -o), (o, -o), (o, PZ0 - o), (PX + o, PZ0 - o), (PX + o, PZ1 + o), (o, PZ1 + o), (o, L + o), (-D - o, L + o)]      # noqa: E731
    def belt(mat, y0, y1, o0, o1, main=False):
        A, B = ([(-D - o, -o), (o, -o), (o, L + o), (-D - o, L + o)] if main else ring(o) for o in (o0, o1)); k = len(A)
        for i in range(k):
            j = (i + 1) % k; a0, a1, b0, b1 = A[i], A[j], B[i], B[j]; q = [(b0[0], y0, b0[1]), (b1[0], y0, b1[1]), (b1[0], y1, b1[1]), (b0[0], y1, b0[1])]
            for f in (q, [(a0[0], y0, a0[1]), (a1[0], y0, a1[1]), (b1[0], y0, b1[1]), (b0[0], y0, b0[1])], [(a0[0], y1, a0[1]), (a1[0], y1, a1[1]), (b1[0], y1, b1[1]), (b0[0], y1, b0[1])]): m.poly(mat, f, two_sided=True)
    for w, a, b in ((E, 0, PZ0), (E, PZ1, L), (S, -D, 0), (N, -D, 0), (W_, 0, L)): w.box('trim', a - .0, b, 10.5, 10.95, 0, .1); w.box('trim', a, b, 10.95, 11.05, 0, .16)
    belt('trim', SOF, 12.4, 0, .35); belt('trim', 12.4, 12.85, 0, 1.02); belt('trim', 12.85, CT, 0, 1.17)
    for w, a, b in ((E, -.4, PZ0 - .6), (E, PZ1 + .6, L + .4), (S, -D - .4, .4), (N, -D - .4, .4), (W_, -.4, L + .4)):
        k = int((b - a) / .85)
        for i in range(k): s = a + (b - a) * (i + .5) / k; w.box('trim', s - .17, s + .17, 12.12, 12.4, .3, .85)
    m.poly('deck', [(-D, CT + .02, 0), (-D, CT + .02, L), (0, CT + .02, L), (0, CT + .02, 0)]); m.poly('deck', [(0, CT + .02, PZ0), (0, CT + .02, PZ1), (PX, CT + .02, PZ1), (PX, CT + .02, PZ0)])
    for s0, s1, k, dr, li in ((52.76, 57.2, 1, .25, .35), (44.63, 49.25, 1, .3, 0), (13.35, 17.81, 2, 0, 2.4), (5.1, 9.41, 1, 0, 0)): window(m, E, s0, s1, 2.8, 8.93, k, dr, li)
    for c in (39.15, 23.5): window(m, E, c - 1.0, c + 1.0, 3.54, 7.92, 2, cols=2)
    for c in (-6.25, -14.5, -22.75): window(m, S, c - 2.15, c + 2.15, 2.85, 8.95, 1, .2)
    for c in (-6.25, -14.5, -22.75): window(m, N, c - 2.15, c + 2.15, 2.85, 8.95, 1)      # north and west: assumed
    for c in (7.5, 18, 31.3, 44.6, 55): window(m, W_, c - 2.2, c + 2.2, 2.85, 8.95, 1)
    for c in (18, 44.6): window(m, W_, c - 1.5, c + 1.5, -2.9, -.6, 0, rows=1)
    W_.box('trim', 29.3, 33.3, -5.3, 1.5, 0, .15); W_.face('bench', [(29.7, -5.2), (32.9, -5.2), (32.9, 1.1), (29.7, 1.1)], .17)
    # entrance: open door between sidelights under a transom
    a, b = dz; d0, d1 = 29.75, 32.85; m.box('floor', -9, 0, FL - .05, FL, a, b); m.box('dark', -9.1, -9, FL, dh, a, b); m.box('blind', -9, 0, dh, dh + .05, a, b)
    for z in (a, b): m.box('blind', -9, 0, FL, dh, z - .03, z + .03)
    for s0, s1 in ((a, a + .5), (d0 - .45, d0), (d1, d1 + .45), (b - .5, b)): E.box('trim', s0, s1, FL, dh, -.3, .12)
    E.box('trim', a, b, dh - .3, dh + .1, -.3, .16); E.box('trim', a, b, 7.72, 8.0, -.3, .14)
    for s0, s1 in ((a + .5, d0 - .45), (d1 + .45, b - .5)):
        E.box('trim', s0, s1, FL, 3.2, -.2, .02); E.box('bench', s0 + .2, s1 - .2, 1.2, 2.8, 0, .05); E.face('blind', [(s0, 3.2), (s1, 3.2), (s1, 7.72), (s0, 7.72)], -.1); E.box('trim', s0, s1, 5.4, 5.5, -.12, 0)
    for s0, s1 in ((a + .5, d0 - .45), (d0, d1), (d1 + .45, b - .5)): E.face('glass', [(s0, 8.0), (s1, 8.0), (s1, dh - .3), (s0, dh - .3)], -.1)
    for t in (.33, .67): s = d0 + (d1 - d0) * t; E.box('trim', s - .04, s + .04, 8, dh - .3, -.12, -.04)
    m.box('bench', -3.0, -.1, FL + .05, 7.65, d0 + .02, d0 + .16)                                   # the door leaf, swung in
    # portico
    m.box('trim', 0, PX + .6, FL - .22, FL, PZ0 - .3, PZ1 + .75); m.box('plaster', 0, PX + .35, -3.2, FL - .22, PZ0 - .05, PZ1 + .5); m.box('trim', PX + .35, PX + 1.5, -3.2, FL - .62, 27.8, 37.); m.box('floor', .02, PX + .4, FL, FL + .02, PZ0, PZ1 + .4)
    for z in (39.3, 37.15, 27.75, 25.6): column(m, PX - .75, z, FL, 10.55)
    for x0, x1, z0, z1 in ((0, PX, PZ0, PZ0 + 1.), (0, PX, PZ1 - 1., PZ1), (PX - 1.2, PX, PZ0, PZ1)): m.box('trim', x0, x1, 10.55, SOF, z0, z1)
    F = Wall(m, 'x', PX, 1); F.box('trim', PZ0 - .05, PZ1 + .05, 11.1, 11.2, 0, .07); m.poly('deck', [(0, 11.2, PZ0 + .9), (PX - 1.1, 11.2, PZ0 + .9), (PX - 1.1, 11.2, PZ1 - .9), (0, 11.2, PZ1 - .9)], two_sided=True); text(F, 'HOSPITAL', 32.45, 11.83, .66, .02, 'letter', wide=7.1)
    for z, sg in ((PZ0 + .15, 1), (PZ1 - .15, -1)):                                               # benches and hanging baskets
        za, zb = sorted((z, z + sg * 1.35)); m.box('bench', .6, 5.8, FL + 1.35, FL + 1.5, za, zb)
        for x in (.8, 3.2, 5.5): m.box('bench', x, x + .16, FL, FL + 1.35, za + .1, zb - .1); m.box('bench', x, x + .14, FL + 1.5, FL + 2.9, min(z, z + sg * .14), max(z, z + sg * .14))
        for y in (1.8, 2.25, 2.7): m.box('bench', .6, 5.8, FL + y, FL + y + .26, min(z + sg * .14, z + sg * .22), max(z + sg * .14, z + sg * .22))
    for z in (27.5, 37.6):
        x, y = 4.6, 7.1; m.cyl('dark', (x, y + .3, z), (x, 11.2, z), .025, seg=4, cap=None); sphere(m, 'soil', (x, y, z), .5, seg=10, rings=6); leaves(m, (x, y + .25, z), (.95, .6, .95), 130, (.12, .24))
    m.cyl('trim', (PX - .5, FL, 38.2), (PX - .5, 1.7, 38.2), .12, seg=8, cap='trim'); m.cyl('trim', (PX - .5, 1.7, 38.2), (PX - .5, 1.95, 38.2), .42, seg=12, cap='trim')       # a small white stand between the south columns
    # downspouts
    for z in (50.35, 10.9): g = ground(0, z); tube(m, 'trim', [(1.0, 12.4, z - .0), (.75, 11.9, z), (.2, 10.6, z + .15), (.2, 9.8, z + .15), (.2, g, z + .15)], .13, seg=8)
    # railing
    i = .45; f = lambda *z: [(v - i) / (L - 2 * i) for v in z]      # noqa: E731
    z0, z1 = i, L - i; X = PX - .45; seg = lambda A, B, pos: [(p - A) / (B - A) for p in pos]      # noqa: E731
    rail(m, (-i, z1), (-i, 38.5), seg(z1, 38.5, (z1, 54.0, 46.5, 38.5))); rail(m, (-i, 26.7), (-i, z0), seg(26.7, z0, (26.7, 16.0, 8.6, z0)))
    rail(m, (-i, 39.5), (X, 39.5), (0, 1), ends=(0, 1)); rail(m, (-i, PZ0 + .5), (X, PZ0 + .5), (0, 1), ends=(0, 1)); rail(m, (X, 39.5), (X, PZ0 + .5), seg(39.5, PZ0 + .5, (39.5, 37.5, 27.8, PZ0 + .5)), ends=(0, 0))
    rail(m, (-i, z1), (-D + i, z1), (0, .25, .5, .75, 1), post=.55, ends=(0, 1)); rail(m, (-i, z0), (-D + i, z0), (0, .25, .5, .75, 1), post=.55, ends=(0, 1)); rail(m, (-D + i, z1), (-D + i, z0), [k / 8 for k in range(9)], post=.8, ends=(0, 0))
    # flagstaff, a limp white flag, a trestle (all on the roof in the photo)
    x, z = -15, 32.4; m.box('trim', x - .8, x + .8, CT, CT + 1.6, z - .8, z + .8); m.cyl('trim', (x, CT + 1.6, z), (x, CT + 2.8, z), .62, seg=16, cap='trim'); sphere(m, 'trim', (x, CT + 2.85, z), .62, 14, 6); m.cyl('trim', (x, CT, z), (x, 28.2, z), .15, seg=8, cap='trim'); sphere(m, 'trim', (x, 28.4, z), .3, 10, 6); flag(m, x, 26.1, z)
    x, z = -5.5, 16.8; m.cyl('trim', (x, CT, z), (x, 19.4, z), .06, seg=6, cap='trim'); prof = [(19.2, .05), (18.4, .35), (17.5, .75), (17.0, .85), (16.7, .55), (15.4, .42), (14.6, .38)]; n = 10
    for (ya, ra), (yb, rb) in zip(prof, prof[1:]):
        for j in range(n):
            t0, t1 = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n; g = lambda r, t: (x + r * .5 * math.cos(t) * (1 + .3 * math.cos(3 * t)), z + r * .55 + r * .75 * math.sin(t) - .05)      # noqa: E731
            (a0, b0), (a1, b1), (c0, d0_), (c1, d1_) = g(ra, t0), g(ra, t1), g(rb, t0), g(rb, t1); m.poly('white', [(a0, ya, b0), (a1, ya, b1), (c1, yb, d1_), (c0, yb, d0_)], two_sided=True)
    bar(m, 'pole', (-22, 19.0, 59.0), (-22, 19.0, 54.1), .3, .4)
    for s in (58.6, 54.6):
        for dx, ds in ((-1.7, .5), (1.7, -.6)): bar(m, 'pole2', (-22, 18.9, s), (-22 + dx, CT, s + ds), .2)
    # planting along the front and south walls
    for a, b in ((41.8, 61.5), (.6, PZ0 - 1)):
        n = int((b - a) / 1.0)
        for k in range(n): z = a + (b - a) * (k + .5) / n; g = ground(0, z); leaves(m, (1.0, g + .45, z), (.75, .6, .65), 46, (.12, .26), .06)
    leaves(m, (-2.2, 1.6, L + 1.2), (1.5, 2.6, 1.0), 260); m.cyl('pole2', (-10.6, -2, L + .5), (-11.2, 4.2, L + .35), .16, seg=6, cap=None); leaves(m, (-20, 2.2, L + 1.8), (5.2, 4.2, 1.4), 700, (.2, .4)); leaves(m, (-26.5, 3.4, L + 2.4), (3.6, 5.2, 1.8), 520, (.2, .4))


def shelter(m):
    """Open rustic pavilion. Its outline is the Sanborn's; the photo puts it 3.4 ft nearer the hospital, and gives the gable, the poles and the wide eaves."""
    a, b = np.array(P.SHELTER[1]), np.array(P.SHELTER[2]); t = (b - a) / np.linalg.norm(b - a); n = np.array([t[1], -t[0]]); F = -2.4
    Q = lambda s, y, o=0.: (a[0] + t[0] * s + n[0] * o, y, a[1] + t[1] * s + n[1] * o)      # noqa: E731
    C, HP, DP, AP, SL = 2.63, 4.85, 9.6, 11.4, .365; S0, S1 = C - HP, C + HP; ST = [S0, 1.4, 3.86, S1]; c = lambda p, q, r, k=8, mt='pole': m.cyl(mt, p, q, r, seg=k, cap=mt)      # noqa: E731
    m.poly('soil', [Q(S0 - .6, F + .02, .6), Q(S1 + .6, F + .02, .6), Q(S1 + .6, F + .02, -DP - .6), Q(S0 - .6, F + .02, -DP - .6)][::-1], two_sided=True)
    def end(o):
        for s in ST: c(Q(s, F - 1.5, o), Q(s, 8.95, o), .24)
        c(Q(S0 - .7, 8.95, o), Q(S1 + .7, 8.95, o), .22); c(Q(S0, 7.75, o), Q(S1, 7.75, o), .15)
        for p, q in (((1.04, 8.85), (-1.7, 6.2)), ((-1.35, 8.85), (.95, 6.8)), ((3.9, 8.85), (1.6, 6.05)), ((2.24, 8.85), (.9, 7.2))):
            for g in (lambda s: s, lambda s: 2 * C - s): c(Q(g(p[0]), p[1], o), Q(g(q[0]), q[1], o), .11, 6)
        for s in (-.25, 2.86): c(Q(s, 7.75, o), Q(s, 8.95, o), .1, 6); c(Q(2 * C - s, 7.75, o), Q(2 * C - s, 8.95, o), .1, 6)
        m.poly('board', [Q(C - 6.6, 9.0, o), Q(C + 6.6, 9.0, o), Q(C, AP - .2, o)], two_sided=True)
        for k in range(1, 12): s = C - 6.6 + 1.1 * k; bar(m, 'pole2', Q(s, 9.0, o + (.04 if o == 0 else -.04)), Q(s, AP - .25 - abs(s - C) * SL, o + (.04 if o == 0 else -.04)), .05)
    end(0.); end(-DP)
    for s in (S0, S1):
        for o in (-DP / 3, -2 * DP / 3): c(Q(s, F - 1.5, o), Q(s, 8.95, o), .22)
        c(Q(s, 8.95, .5), Q(s, 8.95, -DP - .5), .2)
        for y in ((1.0,), (-.6,)): c(Q(s, y[0], 0), Q(s, y[0], -DP), .12, 6)
        for k in range(3): o0, o1 = -DP * k / 3, -DP * (k + 1) / 3; c(Q(s, -.6, o0), Q(s, 1.0, o1), .08, 6); c(Q(s, 1.0, o0), Q(s, -.6, o1), .08, 6)
        o = 1 if s == S0 else -1; m.poly('board', [Q(s + .35 * o, -.75, -.5), Q(s + 1.7 * o, -.75, -.5), Q(s + 1.7 * o, -.75, -DP + .5), Q(s + .35 * o, -.75, -DP + .5)], two_sided=True)
    for sg in (-1, 1): e = C + sg * 7.95; slope(m, 'shake', [Q(e, AP - 7.95 * SL, 1.1), Q(e, AP - 7.95 * SL, -DP - 1.1), Q(C, AP, -DP - 1.1), Q(C, AP, 1.1)], t=.22)
    for o in (1.05, -DP - 1.05):
        for sg in (-1, 1): bar(m, 'pole2', Q(C, AP - .12, o), Q(C + sg * 7.95, AP - .12 - 7.95 * SL, o), .14, .34)


def ground_at(U, V, Z):
    from scipy.interpolate import RegularGridInterpolator as RG
    G = RG((V[:, 0], U[0]), Z, bounds_error=False, fill_value=None); return lambda x, z: float(G((z, x)))


def lamps(m, H):
    """The two cluster lamps on the drive and the pedestal lamp by the walk, matched to JWpic-000164a (in the model itself since 2026-12-22, for night mode)."""
    cluster_lamp(m, 89.2, 79.7, 9.3, 1.); m.cyl('lamp', (89.2, H(89.2, 79.7) - .3, 79.7), (89.2, 9.4, 79.7), .11, seg=8, cap=None)
    cluster_lamp(m, 68.3, 45, 6.3, 1.); m.cyl('lamp', (68.3, H(68.3, 45) - .3, 45), (68.3, 6.4, 45), .11, seg=8, cap=None)
    x, z = 7.5, 67.7; y = H(x, z); m.box('staff', x - .75, x + .75, y, y + .3, z - .75, z + .75); m.cyl('staff', (x, y + .3, z), (x, y + 3.1, z), .5, seg=12, cap='staff'); m.cyl('staff', (x, y + 3.1, z), (x, y + 3.4, z), .62, seg=12, cap='staff'); m.cyl('staff', (x, y + 3.4, z), (x, y + 4.3, z), .25, seg=10, cap='staff'); m.cyl('lamp', (x, y + 4.3, z), (x, 9., z), .07, seg=8, cap=None); sphere(m, 'globe', (x, 9.5, z), .6)


def site(m, U, V, Z):
    """Review page only: the drive between the Sanborn's dashed lines, the walk and shrubs in the photo."""
    px = lambda q: [P.to_plan(7635560 + x * .15, 689560 - y * .15) for x, y in q]      # noqa: E731
    west = px([(808, 0), (815, 380)]) + [(9.5, 4), (9.8, 24), (10.4, 41), (13, 59.8), (16.5, 72), (21.5, 85), (34, 103), (52, 118)] + px([(1295, 1275), (1450, 1400), (1540, 1467)]); east = px([(1070, 0), (1075, 250)]) + [(36, 1), (36.9, 13.2), (53.4, 36.9), (61.8, 48.3)] + px([(1385, 970), (1460, 1045), (1555, 1140), (1640, 1220), (1760, 1330)])
    from scipy.interpolate import RegularGridInterpolator as RG
    G = RG((V[:, 0], U[0]), Z, bounds_error=False, fill_value=None); H = lambda x, z: float(G((z, x))); sheets = {'road': west + east[::-1], 'walk': [(12.8, 59.4), (3, 62.9), (-34, 66), (-34, 70), (4, 67), (11.5, 65.5)]}      # noqa: E731
    from shapely.geometry import Polygon, box as B
    import shapely
    for mat, ring in sheets.items():
        g = Polygon(ring).buffer(0); x0, z0, x1, z1 = g.bounds
        for x in np.arange(math.floor(x0 / 5) * 5, x1, 5):
            for z in np.arange(math.floor(z0 / 5) * 5, z1, 5):
                for q in getattr(g.intersection(B(x, z, x + 5, z + 5)), 'geoms', [g.intersection(B(x, z, x + 5, z + 5))]):
                    if q.geom_type != 'Polygon' or q.area < .05: continue
                    for T in shapely.constrained_delaunay_triangles(q).geoms: c = list(T.exterior.coords)[:3]; p = [(u, H(u, v) + (.3 if mat == 'road' else .36), v) for u, v in c]; m.poly(mat, p, two_sided=True)
    for x, z, r, h in ((-6, 82, 5, 5), (0, 92, 6, 5.5), (-3, 74.5, 3, 3.4), (8, 98, 5, 4.5), (-24, -9, 5, 7), (-14, -14, 6, 7), (-4, -12, 5, 6), (-36, 8, 5, 6), (-38, 30, 5, 6)): leaves(m, (x, H(x, z) + h * .55, z), (r, h * .62, r), int(150 * r), (.25, .5))


SPOTS = [(3, 62.6, 75.), (3, 50, 75.), (10, 41, 74.7), (10, 26, 74.3), (3, 12, 73.4), (3, 0, 72.5), (12, 5, 73.4), (14, 58, 75.), (14, 70, 75.1), (3, 72, 74.9), (-15, 63.5, 73.1), (-30.5, 63.5, 71.2), (-31, 45, 70.2), (-31, 20, 69.4), (-31, -1, 69.), (-15, -1, 70.8), (-20, 78, 72.6), (-28, 78, 72.), (-12, 84, 72.9), (-8, 70, 73.4), (-32, 72, 71.4), (24, 30, 74.8), (24, 50, 75.), (22, 5, 74.4), (26, 68, 75.2), (-15, 30, 72), (20, 82, 75.2)]


def main():
    m = Mesh(dict(MATS)); hospital(m); shelter(m); lamps(m, ground_at(*review_ground(Mesh(dict(MATS)), type('PL', (), {'O': P.O, 'to_world': staticmethod(P.to_world)}), P.GRADE, ROOT / 'out/placement.json', (-130, 170), (-110, 190), step=3.))); m.parts = {k: v for k, v in m.parts.items()}; print('triangles, bytes', write_glb(m, ROOT / 'out/hospital.glb', L / 2, 'hospital', 'hospital-model/build_hospital.py')); w = lambda *p: [round(c, 2) for c in P.to_world(*p)]      # noqa: E731
    o = w(0, L / 2)
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': o[0], 'origin_n': o[1], 'origin_note': 'GLB origin = middle of the front (east) wall, at the drive', 'rotation_ccw_deg': P.ROT, 'glb_axes': 'GLB +X = plan x (east), +Y up, +Z = plan z (south). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y', 'spot_surfaces_2913': [{'ring': [w(*p) for p in ((26, -4), (26, 76), (20, 86), (-32, 86), (-33, -4))], 'spots': [w(u, v) + [z] for u, v, z in SPOTS], 'pins': [], 'feather_ft': 12}], 'grade_order': 4,
               'grade_ft': P.GRADE, 'grade_note': "city datum: the Sanborn's 75 ft on the drive beside it; photo camera height agrees with the 1902 survey", 'heights_ft_above_grade': {'cornice': CT, 'railing': RT, 'flagstaff': 28.6}, 'plan_source': 'Sanborn June 1905 sheet 2 (scripts/plan.py); features 191 and 192'}, open(ROOT / 'out/placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        class PL: O = P.O; to_world = staticmethod(P.to_world)
        U, V, Z = review_ground(m, PL, P.GRADE, ROOT / 'out/placement.json', (-130, 170), (-110, 190), step=3.); site(m, U, V, Z); m.parts = {k: v for k, v in m.parts.items()}; print('review', write_glb(m, ROOT / 'out/hospital_review.glb', L / 2, 'hospital', 'hospital-model/build_hospital.py'))


if __name__ == '__main__': main()

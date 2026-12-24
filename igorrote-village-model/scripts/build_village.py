"""The Igorrote Village, September-October 1905 -> out/village.glb, out/placement.json. Feet: x east, y up (city datum), z south from ORIGIN.

Plan: LoC stereoview 2022654047 through gardens-model's camera (scripts/photo.py there); every position below is a reading from it unless
marked. Hut walls, platform, post and canvas: MCL JWpic-000149, UW AWC2305 and AWC2307, UO PH037 b228 00917. README.md lists what is assumed."""
import math, random, sys  # noqa: E401
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; LC = R.parent; sys.path[:0] = [str(LC / 'small-buildings-model/scripts')]
import kit  # noqa: E402
from kit import At, Face, Mesh, beam, place, slab, text, write_glb  # noqa: E402
ground = lambda e, n: kit.ground(e, n) + .6      # noqa: E731  (the lawn is drawn 0.6 ft over the graded ground)
O = (7635560., 689960.); rnd = random.Random(1905)
MATS = {'thatch': ([.62, .54, .38, 1], 1.), 'thatch2': ([.585, .505, .352, 1], 1.), 'thatch3': ([.50, .43, .30, 1], 1.), 'canvas': ([.90, .87, .79, 1], 1.), 'canvas2': ([.79, .76, .68, 1], 1.), 'stripe_r': ([.60, .16, .14, 1], 1.), 'stripe_w': ([.90, .88, .82, 1], 1.),
        'stripe_b': ([.33, .40, .56, 1], 1.), 'board': ([.56, .50, .41, 1], 1.), 'board2': ([.49, .43, .35, 1], 1.), 'roof': ([.32, .28, .24, 1], 1.), 'dark': ([.09, .08, .07, 1], 1.), 'pole': ([.45, .37, .27, 1], 1.), 'stone': ([.50, .48, .44, 1], 1.), 'stone2': ([.41, .39, .36, 1], 1.),
        'slab': ([.72, .69, .62, 1], 1.), 'earth': ([.47, .41, .31, 1], 1.), 'iron': ([.13, .13, .13, 1], .7), 'flag': ([.80, .76, .68, 1], 1.), 'sign': ([.93, .91, .85, 1], 1.), 'letter': ([.16, .15, .14, 1], 1.), 'faint': ([.66, .64, .59, 1], 1.), 'bulb': ([1., .96, .85, 1], .4), 'wire': ([.12, .11, .10, 1], 1.), 'logend': ([.55, .46, .33, 1], 1.)}
W = lambda e, n, y: (e - O[0], y, O[1] - n)      # noqa: E731
at = lambda e, n, br=0.: At(O, e, n, br, ground(e, n))      # noqa: E731


def hut(m, e, n, br, w, apex, eave=4.6, over=1.6, wall=True):
    """Square hut, front to +s: rough stone walls, a steep shaggy pyramid of thatch in courses with a short ridge."""
    Q = at(e, n, br); h = w / 2; k = h - over
    if wall:
        for s, t in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            for i in range(int(2 * k / 1.5)):
                a = -k + i * 1.5
                for j in range(4):
                    mat = rnd.choice(('stone', 'stone2')); g = rnd.uniform(0, .14); y = -.6 + j * 1.3
                    if s == 1 and abs(a + .75) < 1.5: continue                       # the doorway
                    (slab(m, mat, Q, *sorted((s * (k - .7), s * (k + g))), a, a + 1.42, y, y + 1.24) if s else slab(m, mat, Q, a, a + 1.42, *sorted((t * (k - .7), t * (k + g))), y, y + 1.24))
        m.poly('dark', [Q(k - .6, -1.6, 0), Q(k - .6, 1.6, 0), Q(k - .6, 1.6, eave), Q(k - .6, -1.6, eave)], two_sided=True)
    C, N = 6, 22; r = lambda f: h * (1 - f) ** .92 + .55 * f      # noqa: E731
    cor = ((1, -1), (1, 1), (-1, 1), (-1, -1))
    for c in range(C):
        f0, f1 = c / C, (c + 1) / C; a, b = r(f0) + (.22 if c else 0), r(f1); y0, y1 = eave + (apex - eave) * f0 - (.3 if c else 0), eave + (apex - eave) * f1
        for i in range(4):
            (s0, t0), (s1, t1) = cor[i], cor[(i + 1) % 4]; L, U = [], []
            for q in range(N + 1):
                g = q / N; s, t = s0 + (s1 - s0) * g, t0 + (t1 - t0) * g; z = 1 - .05 * (2 * abs(g - .5)) ** 4      # corners a little rounded
                L.append(Q(s * a * z, t * a * z, y0 - (rnd.uniform(0, .6) if 0 < q < N else .1))); U.append(Q(s * b * z, t * b * z, y1))
            for q in range(N): m.poly(rnd.choice(('thatch', 'thatch', 'thatch2') if c else ('thatch2', 'thatch2', 'thatch3')), [L[q], L[q + 1], U[q + 1], U[q]], two_sided=True)
    m.poly('thatch2', [Q(s * r(1), t * r(1), apex) for s, t in cor], two_sided=True)


def marquee(m, e, n, rad, eave, apex):
    Q = at(e, n); k = 14; p = lambda i, f, y: Q(rad * f * math.cos(2 * math.pi * i / k), rad * f * math.sin(2 * math.pi * i / k), y)      # noqa: E731
    prof = [(1., eave), (.62, eave + (apex - eave) * .29), (.30, eave + (apex - eave) * .60), (.03, apex)]      # the canvas sags between eave and peak
    for i in range(k):
        for (f0, y0), (f1, y1) in zip(prof, prof[1:]): m.poly('canvas' if i % 2 else 'canvas2', [p(i, f0, y0), p(i + 1, f0, y0), p(i + 1, f1, y1), p(i, f1, y1)], two_sided=True)
        m.poly('canvas2', [p(i, 1, eave - .7), p(i + 1, 1, eave - .7), p(i + 1, 1, eave), p(i, 1, eave)], two_sided=True); beam(m, 'pole', Q, (rad * .97 * math.cos(2 * math.pi * i / k), rad * .97 * math.sin(2 * math.pi * i / k), -.6), (rad * .97 * math.cos(2 * math.pi * i / k), rad * .97 * math.sin(2 * math.pi * i / k), eave), .22)
    beam(m, 'pole', Q, (0, 0, -.6), (0, 0, apex), .4); beam(m, 'pole', Q, (0, 0, apex - .3), (.3, -1.4, apex + 7.8), .16)      # the staff leans in the picture
    m.poly('flag', [Q(.3, -1.3, apex + 7.6), Q(1.6, 1.6, apex + 5.6), Q(.25, -1., apex + 5.)], two_sided=True)


def leanto(m):
    """The long lean-to: high at the back, open under a low front eave toward the gardens."""
    Q = at(7635584, 689897, 77.); L, D, lo, hi = 32., 18., 7.5, 14.3; Q0 = lambda s, t, v: Q(s, -t, v)      # noqa: E731  (t back from the front)
    y = lambda t: lo + (hi - lo) * t / D      # noqa: E731
    for i in range(int(L)): m.poly('board' if i % 3 else 'board2', [Q0(i, D, -1), Q0(min(i + 1, L), D, -1), Q0(min(i + 1, L), D, hi), Q0(i, D, hi)], two_sided=True)
    for s in (0, L):
        for i in range(int(D)): m.poly('board2' if i % 3 else 'board', [Q0(s, i, -1), Q0(s, i + 1, -1), Q0(s, i + 1, y(i + 1)), Q0(s, i, y(i))], two_sided=True)
    m.poly('dark', [Q0(-.08, 3.5, 0), Q0(-.08, 7, 0), Q0(-.08, 7, 6.6), Q0(-.08, 3.5, 6.6)], two_sided=True)
    for v, mat in ((.25, 'roof'), (0, 'dark')): m.poly(mat, [Q0(-.8, -1, y(-1) + v), Q0(L + .8, -1, y(-1) + v), Q0(L + .8, D + .8, y(D + .8) + v), Q0(-.8, D + .8, y(D + .8) + v)], two_sided=True)
    m.poly('dark', [Q0(0, 2, -1), Q0(L, 2, -1), Q0(L, 2, y(2)), Q0(0, 2, y(2))], two_sided=True)
    for i in range(6): s = .2 + i * (L - .4) / 5; beam(m, 'pole', Q0, (s, .2, -1), (s, .2, lo), .35)


def fence(m, pts, h=8.3):
    """Upright boards; the posts stand on the yard side."""
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b); u = ((c - a) / L, (d - b) / L); k = int(L)
        for i in range(k):
            p, q = [(a + u[0] * L * j / k, b + u[1] * L * j / k) for j in (i, i + .97)]; y0, y1 = ground(*p), ground(*q); t = h + rnd.uniform(-.08, .08)
            m.poly(rnd.choice(('board', 'board', 'board2')), [W(*p, y0 - 1), W(*q, y1 - 1), W(*q, y1 + t), W(*p, y0 + t)], two_sided=True)
        for i in range(0, k, 8): e, n = a + u[0] * i - u[1] * .3, b + u[1] * i + u[0] * .3; y = ground(e, n); m.cyl('pole', W(e, n, y - 1), W(e, n, y + h - .2), .22, 6)


def screen(m, pts, h=13., bands=6, lift=0.):
    """Striped canvas slung between tall poles, sagging in each bay. pts: e, n, height of the pole above the canvas."""
    col = ('stripe_b', 'stripe_w', 'stripe_r')
    for e, n, x in pts: y = ground(e, n); m.cyl('pole', W(e, n, y - 1), W(e, n, y + lift + h + x), .2, 6)
    for (a, b, _), (c, d, _) in zip(pts, pts[1:]):
        k = max(4, int(math.hypot(c - a, d - b) / 2.5)); ya, yb = ground(a, b) + h + lift, ground(c, d) + h + lift
        P = [(a + (c - a) * i / k, b + (d - b) * i / k, ya + (yb - ya) * i / k - 1.1 * 4 * i / k * (1 - i / k)) for i in range(k + 1)]
        for i in range(k):
            for j in range(bands):
                p, q = P[i], P[i + 1]; t = h / bands; m.poly(col[j % 3], [W(p[0], p[1], p[2] - t * (j + 1)), W(q[0], q[1], q[2] - t * (j + 1)), W(q[0], q[1], q[2] - t * j), W(p[0], p[1], p[2] - t * j)], two_sided=True)


def string(m, a, b, sag=1.6, step=3.):
    """Bulbs on a wire between two points (e, n, y)."""
    a, b = np.array(a, float), np.array(b, float); k = max(2, int(np.linalg.norm(b - a) / step)); P = [a + (b - a) * i / k - [0, 0, sag * 4 * i / k * (1 - i / k)] for i in range(k + 1)]
    for p, q in zip(P, P[1:]): m.cyl('wire', W(*p), W(*q), .04, 4, cap=None)
    for p in P[1:-1]: x, y, z = W(*p); m.box('bulb', x - .13, x + .13, y - .36, y - .06, z - .13, z + .13)


def platform(m, e, n, rad=6.2, h=3.4):
    """The round council platform of rough stone with flat slabs on top, and the post hung with a straw cape."""
    Q = at(e, n); c = lambda r, a, v: Q(r * math.cos(a), r * math.sin(a), v)      # noqa: E731
    for j in range(4):
        k = 26; y0, y1 = (-.6 if j == 0 else h * .92 * j / 4), h * .92 * (j + 1) / 4
        for i in range(k):
            a0, a1 = 2 * math.pi * (i + .5 * (j % 2)) / k, 2 * math.pi * (i + .5 * (j % 2) + .93) / k; r = rad - .12 * j + rnd.uniform(-.15, .2); mat = rnd.choice(('stone', 'stone', 'stone2'))
            m.poly(mat, [c(r, a0, y0), c(r, a1, y0), c(r, a1, y1 - .06), c(r, a0, y1 - .06)], two_sided=True); m.poly(mat, [c(r, a0, y1 - .06), c(r, a1, y1 - .06), c(rad - 1, a1, y1 - .06), c(rad - 1, a0, y1 - .06)], two_sided=True)
    for i in range(26): m.poly('stone2', [c(rad - .7, 2 * math.pi * (i + p) / 26, y) for p, y in ((0, -.6), (1, -.6), (1, h * .9), (0, h * .9))], two_sided=True)
    m.poly('stone2', [c(rad - .7, 2 * math.pi * i / 26, h * .9) for i in range(26)], two_sided=True)
    for i in range(9):
        a0, a1 = 2 * math.pi * i / 9 + .04, 2 * math.pi * (i + 1) / 9 - .04; p = [c(rad + .3, a0, h), c(rad + .45, (a0 + a1) / 2, h), c(rad + .3, a1, h), c(rad - 2.6, a1, h), c(rad - 2.6, a0, h)]; m.poly('slab', p, two_sided=True)
        m.poly('slab', [c(rad + .3, a0, h - .3), c(rad + .3, a1, h - .3), p[2], p[0]], two_sided=True)
    m.cyl('pole', c(1.5, 2.4, 0), c(1.5, 2.4, 15.), .38, 8); X = c(1.5, 2.4, 0)
    for y, r0, r1 in ((9.4, 1.15, .75), (8.5, 1.3, 1.), (7.6, 1.35, 1.15)):
        for i in range(10): t0, t1 = 2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10; m.poly('thatch' if i % 2 else 'thatch2', [(X[0] + r * math.cos(t), X[1] + v, X[2] + r * math.sin(t)) for r, t, v in ((r0, t0, y - 1.1), (r0, t1, y - 1.1), (r1, t1, y), (r1, t0, y))], two_sided=True)


def fire(m, e, n):
    """An iron kettle on three stones (UO 00917)."""
    Q = at(e, n); pr = [(0, .9), (1.1, 1.), (1.6, 1.7), (1.65, 2.5), (1.45, 3.)]
    for (r0, y0), (r1, y1) in zip(pr, pr[1:]):
        for i in range(12): a, b = math.pi * i / 6, math.pi * (i + 1) / 6; m.poly('iron', [Q(r0 * math.cos(a), r0 * math.sin(a), y0), Q(r0 * math.cos(b), r0 * math.sin(b), y0), Q(r1 * math.cos(b), r1 * math.sin(b), y1), Q(r1 * math.cos(a), r1 * math.sin(a), y1)][(1 if r0 == 0 else 0):], two_sided=True)
    for i in range(3): a = 2.1 * i; slab(m, 'stone', Q, 1.2 * math.cos(a) - .6, 1.2 * math.cos(a) + .6, 1.2 * math.sin(a) - .5, 1.2 * math.sin(a) + .5, -.3, 1.1)


def entrance(m):
    """Steps down from the lamp-lined road beside a striped booth, under a white awning."""
    a, b = (7635617., 690070.), (7635608., 690053.); ya, yb = ground(*a), ground(*b); L = math.hypot(a[0] - b[0], a[1] - b[1]); Q = At(O, *b, math.degrees(math.atan2(a[0] - b[0], a[1] - b[1])), yb); k = max(3, round((ya - yb) / .6))
    H = [max((ya - yb) * (i + 1) / k, max(ground(*Q.world(L * (i + j) / k, t)) for j in (0, 1) for t in (-2.4, 0, 2.4)) - yb + .6) for i in range(k)]; f_ = lambda s: H[min(k - 1, int(s / L * k))]      # noqa: E731  (over the bulging bank)
    for i in range(k): slab(m, 'board', Q, L * i / k, L * (i + 1) / k + .1, -2.4, 2.4, H[i] - .9, H[i] + .1)
    for t in (-2.5, 2.5):
        beam(m, 'pole', Q, (0, t, H[0] + 3.), (L / 2, t, f_(L / 2) + 3.), .2); beam(m, 'pole', Q, (L / 2, t, f_(L / 2) + 3.), (L, t, H[-1] + 3.), .2)
        for f in (0, .5, 1): beam(m, 'pole', Q, (L * f, t, f_(L * f) - 2.), (L * f, t, f_(L * f) + 3.), .2)
    B = At(O, 7635597., 690051., 66., ground(7635597, 690051)); col = ('stripe_w', 'stripe_r', 'stripe_b')
    for j in range(4):
        y0, y1 = -.8 if j == 0 else 2.25 * j, 2.25 * (j + 1)
        for p, q in (((-7.5, -3), (7.5, -3)), ((7.5, -3), (7.5, 3)), ((7.5, 3), (-7.5, 3)), ((-7.5, 3), (-7.5, -3))): m.poly(col[(4 - j) % 3], [B(*p, y0), B(*q, y0), B(*q, y1), B(*p, y1)], two_sided=True)
    m.poly('canvas', [B(-8.3, 4, 9), B(8.3, 4, 9), B(8.3, -3.5, 11.2), B(-8.3, -3.5, 11.2)], two_sided=True); m.poly('canvas', [Q(2, -4.5, 13.), Q(2, 4.5, 13.), Q(L, 4.5, ya - yb + 8.5), Q(L, -4.5, ya - yb + 8.5)], two_sided=True)
    for s, t, v in ((2, -4.5, 13.), (2, 4.5, 13.), (L, 4.5, ya - yb + 8.5), (L, -4.5, ya - yb + 8.5)): beam(m, 'pole', Q, (s, t, (ya - yb) * s / L - 1), (s, t, v), .2)


def sign(m):
    """The board at the end of the Trail, facing up the street: UO PH037 b216 00474, camera solved on the Klondike front (README). Only what can be
    read is lettered; grey strips stand for the lines that cannot."""
    e, n = 7635606.2, 690077.8; Q = At(O, e, n, 90 - 11.27 + 180, ground(e, n)); f = Face(m, Q, 't', 0., 1 if Q(0, 1, 0)[2] < Q(0, 0, 0)[2] else -1); w = 5.3; y0, y1 = .45, 7.75
    f.box('sign', -w, w, y0, y1, 0, .15); [f.box('board', a, b, c, d, 0, .22) for a, b, c, d in ((-w, w, y1 - .12, y1), (-w, w, y0, y0 + .12), (-w, -w + .12, y0, y1), (w - .12, w, y0, y1))]
    f.box('faint', -w + .3, w - .3, 3.98, 4.04, .15, .17); at_ = lambda s: s * f.dirn      # noqa: E731
    text(f, 'IGORROTE', at_(-2.45), 5.35, 1.65, .17, 'letter', wide=4.7, dirn=f.dirn); text(f, 'VILLAGE', at_(2.55), 5.4, 1.85, .17, 'letter', wide=4.6, dirn=f.dirn); text(f, '40', at_(-3.55), 2.75, 1.4, .17, 'letter', wide=1.9, dirn=f.dirn); text(f, '40', at_(3.55), 2.75, 1.4, .17, 'letter', wide=1.9, dirn=f.dirn)
    for a, b, y, h in ((-4., 3.2, 7.05, .3), (-1.8, 1.9, 3.3, .3), (-1.8, 1.9, 2.5, .5), (-4.4, 4.2, 1.3, .42)): f.box('faint', *sorted((at_(a), at_(b))), y - h / 2, y + h / 2, .15, .165)
    for s in (-w + .5, w - .5): f.box('pole', s - .15, s + .15, -1.5, y1 - .4, -.3, 0)


FENCE = [(7635492.5, 689961.5), (7635528, 689939), (7635552, 689868.5), (7635585, 689877), (7635633, 689888)]
NORTH = [(7635512, 690033, 3), (7635528, 690039, 9), (7635543, 690046, 9), (7635559, 690053, 9), (7635575, 690060, 9), (7635584, 690064, 3), (7635602, 690070, 2)]      # in front of the bakery
EAST = [(7635619, 690066, 2), (7635625, 690046, 2), (7635636, 690020, 2), (7635638, 689985, 2), (7635636, 689940, 2), (7635633, 689888, 2)]      # beyond 7635625 out of the picture
INNER = [(7635613, 689938, 1), (7635619, 689952, 1), (7635627, 689968, 1), (7635638, 689985, 0)]


def earth(m):
    """Trodden earth over the yard, draped on the graded ground."""
    from shapely.geometry import Point, Polygon, box
    Y = Polygon([*FENCE, *[p[:2] for p in EAST[::-1][1:]], *[p[:2] for p in NORTH[::-1]]]).buffer(-2.).intersection(Point(7635572, 689968).buffer(62)); s = 4.; x0, y0, x1, y1 = Y.bounds
    for e in np.arange(x0, x1, s):
        for n in np.arange(y0, y1, s):
            c = Y.intersection(box(e, n, e + s, n + s))
            for g in getattr(c, 'geoms', [c]):
                if g.area > .05 and g.geom_type == 'Polygon': m.poly('earth', [W(a, b, ground(a, b) + .14) for a, b in list(g.exterior.coords)[:-1]], two_sided=True)


def lights(m):
    top = lambda p, k: (p[0], p[1], ground(*p[:2]) + k)      # noqa: E731
    for a, b in zip(NORTH[1:], NORTH[2:6]): string(m, top(a, 11.), top(b, 11.))
    P = [(7635538, 689958), (7635544, 689950)]                     # two bare poles before the tent
    for p in P: y = ground(*p); m.cyl('pole', W(*p, y - 1), W(*p, y + 17), .2, 6)
    string(m, top((7635528, 689939), 9.), top(P[0], 12.)); string(m, top(P[0], 12.), top(P[1], 12.), .4); string(m, top(P[1], 12.), top((7635584, 689913), 13.5)); string(m, top(NORTH[4], 12.), top((7635589, 690046), 9.6), 2.5)


if __name__ == '__main__':
    m = Mesh(MATS); earth(m); fence(m, FENCE); screen(m, NORTH); screen(m, EAST, 12.); screen(m, INNER, 10.8, 5); entrance(m); sign(m); leanto(m); marquee(m, 7635552., 689976., 19.5, 8., 21.)
    hut(m, 7635551.5, 689912, 194, 17., 12.8); hut(m, 7635569, 689893, 191, 18., 12.8); hut(m, 7635513, 689978, 197, 15.5, 13.); hut(m, 7635573.5, 690030, 200, 19., 13.5); hut(m, 7635520, 689957.5, 150, 9., 6.4, 2.6, 1.)
    platform(m, 7635532, 689950); fire(m, 7635577, 689915); lights(m)
    print(write_glb(m, R / 'out/village.glb', 0., 'igorrote_village', 'igorrote-village-model/build_village.py')); place(R / 'out/placement.json', O)

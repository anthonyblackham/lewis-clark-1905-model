"""The terrace's east corner by the Agricultural Building: the great flagstaff, the domed stand and the flower bed round the Buffalo Dance (2026-12-24).

Three photographs solved together (data/cams_east_corner.json): UO PH037 b229 00460 (from the lawn below, flags at half-staff), UO PH037 b144 H00522 (from the
lake) and LoC 2022653980 (stereograph). Places good to about 5 ft, heights to about 3. All three pictures are later than A2004-002.781 (June 1905), which does not show the staff.
Read off them: the staff's place, height, thickness and slight lean; the stand's place, eight sides, dome in two tones, eave, finial and striped awning; the bed's flowers and small palms.
Assumed: every colour, the back of the stand, its counter, the bed's outline (an oval as long as the stereograph has it).
"""
import math

import numpy as np

import stairway as ST

GRADE = ST.GRADE
STAFF = (345.0, 87.0, 531.0), (341.5, 267.0, 534.5)      # foot and truck: x, level, z
STAND = (396.0, 87.0, 539.0)
BED = (306.0, 453.0), (28.0, 18.0), (-.3136, -.9496)     # middle, half length and width, the long way (the pedestal's)
MATS = {'mast': ([.66, .54, .38, 1], .8), 'band': ([.20, .17, .14, 1], .9), 'flagred': ([.70, .16, .17, 1], .9), 'flagwhite': ([.94, .93, .90, 1], .9), 'flagblue': ([.15, .19, .40, 1], .9),
        'stand': ([.93, .92, .88, 1], .8), 'gore_dark': ([.36, .17, .14, 1], .7), 'gore_light': ([.66, .52, .38, 1], .7), 'awn': ([.62, .24, .20, 1], .9), 'shade': ([.24, .21, .18, 1], 1.0),
        'petal': ([.95, .93, .90, 1], 1.0), 'palm': ([.33, .45, .23, 1], 1.0)}


def _tube(m, mat, a, b, ra, rb, n=10):
    a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 2 * math.pi, n + 1)
    c = lambda p, r, u: (p[0] + r * math.cos(u), p[1] - GRADE, p[2] + r * math.sin(u))      # noqa: E731
    for u, v in zip(t, t[1:]): m.poly(mat, [c(a, ra, u), c(b, rb, u), c(b, rb, v), c(a, ra, v)])


def flagstaff(m):
    a, b = (np.array(p) for p in STAFF); at = lambda f: a + (b - a) * f      # noqa: E731
    r = lambda f: 1.1 - .78 * f      # noqa: E731  (2.2 ft at the foot, .064 ft a pixel in 00460)
    for f, g in ((-.01, .3), (.3, .62), (.62, 1.)): _tube(m, 'mast', at(f), at(g), r(f), r(g))
    h = (b - a)[1]; _tube(m, 'band', at(5.2 / h), at(7.4 / h), 1.13, 1.12); _tube(m, 'flagwhite', b, b + [0, .5, 0], .1, .6, 8); _tube(m, 'flagwhite', b + [0, .5, 0], b + [0, 1.1, 0], .6, .05, 8)
    H, L, d, n = 10., 17., np.array([-.5551, .8319]), 6; top = b[1] - 1.2 - GRADE; x0, z0 = b[0], b[2]
    P = lambda s, y: (x0 + d[0] * s - d[1] * .7 * math.sin(s * .55), top - y - .16 * s, z0 + d[1] * s + d[0] * .7 * math.sin(s * .55))      # noqa: E731  (a gentle wave)
    for k in range(13):
        for i in range(n):
            s0, s1 = L * i / n, L * (i + 1) / n; y0, y1 = H * k / 13, H * (k + 1) / 13; m.poly('flagblue' if k < 7 and s1 <= L * .5 else 'flagred' if k % 2 == 0 else 'flagwhite', [P(s0, y1), P(s1, y1), P(s1, y0), P(s0, y0)], True)


def stand(m):
    x, y0, z = STAND; a = [math.pi / 8 + k * math.pi / 4 for k in range(9)]; V = lambda r, y, u: (x + r * math.cos(u), y0 + y - GRADE, z + r * math.sin(u))      # noqa: E731
    def ring(mat, r, y, q, k, alt=None):
        for i, (u, v) in enumerate(zip(a, a[1:])): m.poly(alt if alt and i % 2 else mat, [V(r, y, u), V(q, k, u), V(q, k, v), V(r, y, v)])
    ring('stand', 5.7, -1.2, 5.7, .5); ring('stand', 5.7, .5, 5.2, .5); ring('stand', 5.2, .5, 5.2, 3.4); ring('stand', 5.2, 3.4, 5.5, 3.5); ring('stand', 5.5, 3.5, 5.5, 3.8); ring('stand', 5.5, 3.8, 3.6, 3.8)      # base, counter
    ring('shade', 3.6, 3.8, 3.6, 8.6)
    for u in a[:-1]: _tube(m, 'stand', V(4.95, 3.8 + GRADE, u), V(4.95, 8.7 + GRADE, u), .28, .28, 6)
    for u, v in zip(a, a[1:]):                              # the striped awning, hung from the eave
        p, q = np.array(V(5.15, 0, u)), np.array(V(5.15, 0, v)); n = 9
        for i in range(n):
            s, t = p + (q - p) * i / n, p + (q - p) * (i + 1) / n; m.poly('awn' if i % 2 == 0 else 'stand', [s + [0, 5.7, 0], t + [0, 5.7, 0], t + [0, 8.6, 0], s + [0, 8.6, 0]], True)
    ring('shade', 4.9, 8.6, 6.7, 8.6); ring('stand', 6.7, 8.6, 6.7, 8.9); ring('gore_dark', 6.7, 8.9, 4.9, 9.6); ring('stand', 4.9, 9.6, 4.9, 10.0)
    c = [(4.75 * math.cos(t) ** .8, 10.0 + 5.4 * math.sin(t)) for t in np.linspace(0, math.radians(84), 8)]
    for (r, y), (q, k) in zip(c, c[1:]): ring('gore_dark', r, y, q, k, 'gore_light')
    r, y = c[-1]; ring('gore_dark', r, y, .15, y + .35); T = lambda h: (x, y0 + h, z)      # noqa: E731
    for h, r in ((15.9, .38), (16.6, .3), (17.2, .22)): _tube(m, 'band', T(h - r), T(h), .08, r, 8); _tube(m, 'band', T(h), T(h + r), r, .08, 8)
    _tube(m, 'band', T(15.3), T(18.4), .09, .03, 5)


def _palm(m, x, z, y, g):
    for k in range(9):
        u = 2 * math.pi * k / 9 + g.uniform(-.2, .2); r = g.uniform(1.7, 2.6); h = g.uniform(1.6, 2.6); c, s = math.cos(u), math.sin(u); b = np.array([x, y - GRADE, z]); e = np.array([-s, 0, c]) * .2
        mid, tip = b + [c * r * .55, h, s * r * .55], b + [c * r, h * .72, s * r]; m.poly('palm', [b - e * .4, b + e * .4, mid + e, mid - e], True); m.poly('palm', [mid - e, mid + e, tip], True)


def flower_bed(m, lawn, bush):
    """Low white flowers among green, a ring of small palms, clear of the pedestal's gravel margin."""
    (x0, z0), (a, b), d = BED; g = np.random.default_rng(1905); d = np.array(d); n = np.array([-d[1], d[0]])
    for s in np.arange(-a, a + .1, 2.3):
        for t in np.arange(-b, b + .1, 2.3):
            p, q = s + g.uniform(-.7, .7), t + g.uniform(-.7, .7)
            if (p / a) ** 2 + (q / b) ** 2 > 1 or abs(p) < 13.5 and abs(q) < 8: continue
            x, z = np.array([x0, z0]) + d * p + n * q; bush(m, 'petal' if g.random() < .5 else 'bush', x, z, lawn(x, z), g.uniform(.7, 1.1), g.uniform(.7, 1.2), int(g.integers(1e6)))
    for k in range(8):
        u = 2 * math.pi * (k + .5) / 8; x, z = np.array([x0, z0]) + d * (a * .74 * math.cos(u)) + n * (b * .74 * math.sin(u)); _palm(m, x, z, lawn(x, z), g)


def build(m, lawn, bush):
    m.mats.update(MATS)
    for k in MATS: m.parts.setdefault(k, ([], [], []))
    flagstaff(m); stand(m); flower_bed(m, lawn, bush)

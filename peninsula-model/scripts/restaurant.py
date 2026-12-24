"""Piehl's Peninsula Restaurant (f351). x = west along the long north front from the NE column, z toward the north, y above the veranda floor. UO PH037 00484 (N, E), 00471 (S signs), lantern slide 49-3 (S, W)."""
import json
from parts import *  # noqa: F403
Q = json.load(open(Path(__file__).resolve().parents[1] / 'data/dims.json'))['restaurant']; B, SB, H, V, EV, SG, G = (Q[k] for k in 'B S H V EV SG G'.split()); LX, LZ = 9 * B, 5 * SB; RX0, RX1, RZ0, RZ1 = 12.5, LX + .6, -55., -16.2


def chair(m, x, y, z, a):
    c, s = math.cos(a), math.sin(a); P = lambda u, v, h: (x + u * c - v * s, y + h, z + u * s + v * c)      # noqa: E731
    m.poly('wood', [P(-.65, -.65, 1.45), P(.65, -.65, 1.45), P(.65, .65, 1.45), P(-.65, .65, 1.45)], two_sided=True); m.poly('wood', [P(-.65, .65, 2.6), P(.65, .65, 2.6), P(.65, .7, 2.95), P(-.65, .7, 2.95)], two_sided=True)
    for u in (-.6, .6): m.cyl('wood', P(u, -.6, 0), P(u, -.6, 1.45), .07, seg=4, cap=None); m.cyl('wood', P(u, .6, 0), P(u, .7, 2.8), .07, seg=4, cap=None)
    for u in (-.3, 0, .3): m.cyl('wood', P(u, .62, 1.45), P(u, .66, 2.6), .04, seg=4, cap=None)
def table(m, x, y, z, seed):      # noqa: E302
    r = np.random.default_rng(seed); a0 = r.uniform(0, 1.5); m.box('wood', x - 1.25, x + 1.25, y + 2.4, y + 2.5, z - 1.25, z + 1.25)
    for u in (-1.1, 1.1):
        for v in (-1.1, 1.1): m.cyl('wood', (x + u, y, z + v), (x + u, y + 2.4, z + v), .08, seg=4, cap=None)
    for i in range(4): a = a0 + i * math.pi / 2; chair(m, x + 2.3 * math.sin(a), y, z - 2.3 * math.cos(a) * -1, -a + math.pi * 0)


def sign(m, w, s0, s1, lines, dirn, bg='signred'):
    w.box(bg, s0, s1, 14.95, 17.6, .1, .3); [w.box('trim', s0, s1, y, y + .12, .3, .36) for y in (14.95, 17.48)]; [w.box('trim', s, s + .12, 14.95, 17.6, .3, .36) for s in (s0, s1 - .12)]
    for words, f0, f1, y, h in lines: a, b = s0 + (s1 - s0) * f0, s0 + (s1 - s0) * f1; text(w, words, (a + b) / 2, y, h, .3, 'letter', wide=b - a, dirn=dirn)


def steps(m, w, s0, s1, n=6):
    for i in range(n): w.box('floor', s0, s1, -G - .3, -G * (i + 1) / n, .8 + i * 1.05, .8 + (i + 1) * 1.05 + .1)


def build():
    m = Mesh(MATS); N, E, S, W = Wall(m, 'z', 0., 1), Wall(m, 'x', 0., -1), Wall(m, 'z', -LZ, -1), Wall(m, 'x', LX, 1)
    m.box('plaster', -.8, LX + .8, -G - 1.5, -.25, -LZ - .8, .8); m.box('floor', -1., LX + 1., -.25, 0, -LZ - 1., 1.)
    for i in range(10):
        for z in (0, -LZ): column(m, 'cream', i * B, z, 0, H)
    for j in range(1, 5): column(m, 'cream', 0, -j * SB, 0, H)
    m.box('cream', -.75, LX + .75, H, EV - .3, -.75, .75); m.box('cream', -.75, LX + .75, H, EV - .3, -LZ - .75, -LZ + .75); m.box('cream', -.75, .75, H, EV - .3, -LZ, 0); m.box('cream', LX - .75, LX + .75, H, EV - .3, -LZ, 0)
    m.box('cream', -.6, LX + .6, EV - .5, EV - .3, -LZ - .6, .6)                             # veranda ceiling; the roof deck over it
    e = [(-V, EV, V), (LX + V, EV, V), (LX + V, EV, -LZ - V), (-V, EV, -LZ - V)]; q = [(-.9, 14.95, .9), (LX + .9, 14.95, .9), (LX + .9, 14.95, -LZ - .9), (-.9, 14.95, -LZ - .9)]
    for i in range(4): j = (i + 1) % 4; slope(m, 'roof', [e[i], e[j], q[j], q[i]], .15)
    m.poly('roof', q, two_sided=True)
    for w, a, b in ((N, -2.6, LX + 2.6), (S, -2.6, LX + 2.6), (E, -LZ - 2.6, 2.6), (W, -LZ - 2.6, 2.6)):      # rafter tails, and the bulbs along the eaves
        for s in np.arange(a, b + .1, 2.05): w.box('timber', s - .14, s + .14, EV - .62, EV - .14, .7, V - .1)
        for s in np.arange(a, b + .1, 2.05): sphere(m, 'bulb', w.P(s + 1., EV - .5, V + .02), .17, seg=5, rings=3)
    for w, a, b in ((N, -1.8, LX + 1.8), (S, -1.8, LX + 1.8), (E, -LZ - 1.8, 1.8), (W, -LZ - 1.8, 1.8)):      # roof railing: open rails and crossed panels by turns
        n = round((b - a) / 5.6); p = (b - a) / n
        for y in (15.35, 17.0): w.box('white', a, b, y, y + .22, -.05, .12)
        for i in range(n + 1): w.box('white', a + p * i - .13, a + p * i + .13, 14.6, 17.25, -.08, .15)
        for i in range(n):
            s = a + p * i
            if i % 3 == 1: [w.quad('white', [(s, y0, .06), (s + p, y1, .06), (s + p, y1 + .25, .06), (s, y0 + .25, .06)]) for y0, y1 in ((15.4, 16.9), (16.9, 15.4))]; w.quad
            else: w.box('white', s, s + p, 16.15, 16.33, -.02, .1)
    for w, d in ((N, 1), (S, -1), (E, 1), (W, -1)): w.c += w.sign * 1.75
    bl = [('BLANKES', .04, .44, 16.45, 1.25), ('FAUST', .47, .6, 16.95, .5), ('BLEND', .47, .6, 16.15, .45), ('COFFEE', .63, .96, 16.45, 1.25), ('SERVED HERE', .3, .72, 15.3, .42)]; pn = [('PENINSULAR RESTAURANT', .04, .96, 16.6, 1.1), ("WEINHARD'S BEER", .22, .78, 15.5, .6)]
    # on N x runs west = the viewer's right; on E the viewer reads from the south end (z = -LZ) to the north
    sign(m, N, 34.7, 68.1, pn, 1); sign(m, E, -15.9, 1.9, bl, 1, 'signgrey'); sign(m, E, -50.2, -15.9, pn, 1); sign(m, E, -LZ - 1.9, -50.2, bl, 1, 'signgrey')
    th = (LX + 3.6) / 3; pc = [("BLANKE'S COFFEE", .05, .95, 16.3, 1.35)]; sign(m, S, -1.8, -1.8 + th * .95, pc, -1); sign(m, S, -1.8 + th * .95, -1.8 + th * 2.05, [('PENINSULAR CAFE', .05, .95, 16.3, 1.35)], -1, 'signgrey'); sign(m, S, -1.8 + th * 2.05, LX + 1.8, pc, -1)
    for w in (N, S, E, W): w.c -= w.sign * 1.75
    for x in (36.5, 72.):
        for z in (-2., -LZ + 2.): m.cyl('white', (x, 14.8, z), (x, 31.6, z), .17, seg=8, cap='white'); sphere(m, 'white', (x, 31.8, z), .34, seg=8, rings=5); flag(m, x, 31, z, 6.5, 3.8, (.75, .66))
    # the room
    RN, RE, RS, RW = Wall(m, 'z', RZ1, 1), Wall(m, 'x', RX0, -1), Wall(m, 'z', RZ0, -1), Wall(m, 'x', RX1, 1); top = EV - .4; dn = [(31.3, 38.), (44.2, 50.4), (57.4, 63.4)]; de = [(-22.6, -17.2), (-34.8, -30.), (-45.4, -40.6)]; ds = [(24., 30.), (44., 50.), (64., 70.)]
    wall(m, RN, 'plaster', rect(RX0, RX1, 0, top), [*[(rect(a, b, .05, 10.6), 'open') for a, b in dn], (rect(86.6, 89.4, 6., 10.6), 'glass')], deep=.6)
    wall(m, RE, 'plaster', rect(RZ0, RZ1, 0, top), [(rect(a, b, .05, 10.6), 'open') for a, b in de], deep=.6); wall(m, RS, 'plaster', rect(RX0, RX1, 0, top), [(rect(a, b, .05, 10.6), 'open') for a, b in ds], deep=.6)
    wall(m, RW, 'plaster', rect(RZ0, RZ1, 0, top), [(rect(-22., -18.5, 3.2, 9.5), 'glass'), (rect(-34., -31., 5., 9.), 'glass')], deep=.4); m.box('plaster', RX1 - 61.5, RX1 - 61.1, 0, top, RZ0 + .5, RZ1 - .5) if 0 else None
    m.box('plaster2', RX0 + 59.6, RX0 + 60., 0, top, RZ0 + .5, RZ1 - .5)                              # Sanborn's partition (28 ft from the west end)
    for w, L_ in ((RN, dn), (RE, de), (RS, ds)):
        for a, b in L_:
            for s0, s1, y0, y1 in ((a, a + .35, 0, 10.6), (b - .35, b, 0, 10.6), (a, b, 10.25, 10.6), (a, b, 7.4, 7.7)): w.box('timber', s0, s1, y0, y1, -.4, .1)
            w.face('glass', rect(a, b, 7.7, 10.25), -.3); [w.box('timber', s - .06, s + .06, 7.7, 10.25, -.35, -.2) for s in np.linspace(a, b, 5)[1:-1]]; w.box('timber', a, b, 8.9, 9.02, -.35, -.2)
            for s, k in ((a, -1), (b, 1)):                                                      # French doors folded back against the wall
                c, d = sorted((s, s + k * (b - a) / 2)); w.box('timber', c, d, .1, 7.3, .1, .22); [w.face('glass', rect(c + .3 + (d - c - .5) * i / 2, c + .2 + (d - c - .5) * (i + 1) / 2, y, y + 1.1), .24) for i in range(2) for y in (3.0, 4.35, 5.7)]
    for w, s, y0, y1, h in ((RN, 18.9, 7.2, 10., 1.4), (RN, 24., 7., 10.2, 1.6), (RN, 41., 6.8, 9.8, 1.4), (RN, 54., 6.8, 9.8, 1.4), (RN, 73.8, 7., 10.2, 1.6), (RE, -26.4, 7., 10.2, 1.5), (RE, -37.6, 7., 10.2, 1.5)):
        w.box('dark', s - h, s + h, y0, y1, 0, .12); w.face('white', rect(s - h + .18, s + h - .18, y0 + .18, y1 - .18), .14); [w.face('iron', rect(s - h * .65, s + h * .65, y, y + .1), .16) for y in np.arange(y0 + .5, y1 - .4, .38)]
    # prices painted on the columns
    n0 = Wall(m, 'x', -.9, -1); text(n0, 'BEER', 0, 2.75, .5, 0, 'dark', wide=1.3, dirn=1); text(n0, '5¢', 0, 2.05, .6, 0, 'dark', wide=.7, dirn=1); n0.box('cream', -.72, .72, 1.3, 3., -.5, 0)
    for z in (-2 * SB, -3 * SB): w = Wall(m, 'x', -.85, -1); w.box('cream', z - .7, z + .7, 1.2, 3.1, -.4, 0); text(w, 'HAM', z, 2.95, .4, 0, 'dark', wide=.9, dirn=1); text(w, 'SANDWICH', z, 2.4, .36, 0, 'dark', wide=1.25, dirn=1); text(w, '10¢', z, 1.8, .45, 0, 'dark', wide=.8, dirn=1)
    steps(m, N, 33.6, 44.4); steps(m, N, 78.2, 89.); steps(m, E, -39.2, -26.4); [Wall(m, 'x', 0., -1).box('white', -5 * SB + .8, -4 * SB - .8, y, y + .2, -.1, .1) for y in (.4, 3.)]; wx = Wall(m, 'x', 0., -1); [wx.quad('white', [(-5 * SB + .8, a, .1), (-4 * SB - .8, b, .1), (-4 * SB - .8, b + .2, .1), (-5 * SB + .8, a + .2, .1)]) for a, b in ((.5, 3.), (3., .5))]
    # west lean-to with its outside stair (Sanborn, slide 49-3)
    m.box('plaster', RX1, RX1 + 7.5, -G - 1, 8.2, -43.5, -29.5); slope(m, 'roof', [(RX1 + 8.2, 8., -28.9), (RX1 + 8.2, 8., -44.1), (RX1, 9.8, -44.1), (RX1, 9.8, -28.9)], .2); w = Wall(m, 'x', RX1 + 7.5, 1); w.face('glass', rect(-38, -35, 3.5, 6.8), .03); w = Wall(m, 'z', -43.5, -1); w.face('door', rect(RX1 + 2, RX1 + 5, .1, 6.8), .04)
    for i in range(5): m.box('floor', RX1 + 1.4, RX1 + 5.6, -G - .2, -G * i / 5, -43.5 - (i + 1) * 1.1 - 2, -43.5 - i * 1.1 - (2 if i else 0))
    # glass-case stand under its canopy, tables and chairs
    g = -G; m.box('floor', 5.5, 21., g, g + .35, 1.2, 8.); m.box('white', 10., 17.4, g + .35, g + 1.6, 2.6, 6.2); m.box('glass', 10., 17.4, g + 1.6, g + 4., 2.6, 6.2); m.box('white', 9.8, 17.6, g + 4., g + 4.15, 2.4, 6.4)
    for x, z in ((8.4, 1.9), (19.6, 1.9), (8.4, 7.2), (19.6, 7.2)): m.cyl('timber', (x, g + .35, z), (x, g + 7.3, z), .1, seg=6, cap=None)
    m.prism('canvas', [(6.4, g + 7.2), (21.6, g + 7.2), (21., g + 7.6), (14., g + 7.95), (7., g + 7.6)], 'z', 1., 8.4); k = 0
    for x, z in ((24, 5), (29, 9), (48, 5), (53, 9), (59, 5), (65, 8), (71, 5), (94, 5), (99, 8)): k += 1; table(m, x, g, z, k)
    for x, z in ((-6, -4), (-10, -10), (-6, -16), (-10, -22), (-6, -45), (-11, -50), (-7, -57)): k += 1; table(m, x, g, z, k)
    for x in range(8, 100, 9):
        for z in (-8., -LZ + 6.5): k += 1; table(m, x, 0, z, k) if not (x > 85 and z > -20) else None
    for z in (-19, -28, -37, -46): k += 1; table(m, 6., 0, z, k)
    for x in (22, 34, 46, 58): k += 1; table(m, x, 0, -38, k)
    return m

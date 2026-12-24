"""U. S. Life Saving Station (f360). x right along the land front (0 = N corner, the building runs to -x), z toward the land viewer, y above its floor. Sizes: data/dims.json (photo fit)."""
import json
from parts import *  # noqa: F403
S = json.load(open(Path(__file__).resolve().parents[1] / 'data/dims.json'))['station']; L, DP, W2, O, E2, R2, E1, R1, RU, TU, TW = (S[k] for k in 'L DP W2 O E2 R2 E1 R1 RU TU TW'.split())
T0, T1, TZ0, TZ1 = -(TU + TW), -TU, -DP, -DP + TW


def bracket(m, w, s, y, o=2.1): w.box('timber', s - .28, s + .28, y - .55, y, 0, o); w.box('timber', s - .28, s + .28, y - 1.05, y - .55, 0, o * .55)
def window(m, w, s0, s1, y0, y1, frame=.75, lights=2, sill=True):      # noqa: E302
    """surround and casements over an opening already cut in the wall"""
    for a, b, c, d in ((s0 - frame, s0, y0, y1 + frame), (s1, s1 + frame, y0, y1 + frame), (s0, s1, y1, y1 + frame)): w.box('trim', a, b, c, d, 0, .16)
    if sill:
        w.box('trim', s0 - frame - .25, s1 + frame + .25, y0 - .45, y0, 0, .45)
        for s in (s0 - .3, s1 + .3): w.box('trim', s - .22, s + .22, y0 - .85, y0 - .45, 0, .32)
    for i in range(lights + 1): s = s0 + (s1 - s0) * i / lights; w.box('door', s - .09, s + .09, y0, y1, -.6, -.45)
    for y in (y0 + .08, (y0 + y1) / 2, y1 - .08): w.box('door', s0, s1, y - .07, y + .07, -.6, -.45)


def keyhole(w, s, y, r=.42):
    from detail import np as _n
    w.face('dark', [(s + r * math.cos(a), y + r * math.sin(a)) for a in _n.linspace(0, 2 * math.pi, 12)[:-1]], .03); w.face('dark', rect(s - .14, s + .14, y - .85, y + .8), .035)


def build():
    m = Mesh(MATS); F = Wall(m, 'z', 0., 1); B = Wall(m, 'z', -DP, -1); N = Wall(m, 'x', 0., 1); E = Wall(m, 'x', -L, -1); C = Wall(m, 'x', -W2, -1)
    # land front: boat bays, window, arched door
    d1, d2 = rect(-63.6, -52.7, .1, 9.1), rect(-50.4, -39.8, .1, 9.1); win = rect(-31.6, -27.1, 2.7, 9.); slits = [rect(-18.95, -18.25, 3.8, 7.1), rect(-6., -5.3, 3.8, 7.1)]; door = arch(-12.35, 2., 0., 5.4); up = [rect(-19.7, -17.4, 12.3, 15.9), rect(-6.75, -4.45, 12.3, 15.9)]
    out = [(-L, 0), (0, 0), (0, E2 + .5), (-W2, E2 + .5), (-W2, E1 + .5), (-L, E1 + .5)]
    wall(m, F, 'plaster', out, [(d1, 'open'), (d2, 'open'), (win, 'glass'), *[(s, 'dark') for s in slits], (door, 'dark'), *[(u, 'glass') for u in up]])
    for s0, s1 in ((-63.6, -52.7), (-50.4, -39.8)):                             # timber frames; the left pair shut, the right open
        for a, b, c, d in ((s0, s0 + .45, .1, 9.1), (s1 - .45, s1, .1, 9.1), (s0, s1, 8.65, 9.1)): F.box('timber', a, b, c, d, -.7, -.1)
    mid = -58.15
    for a, b in ((-63.15, mid - .06), (mid + .06, -53.15)):
        F.box('door', a, b, .15, 8.65, -.65, -.4)
        for i in range(7):
            y = 1.1 + i * 1.12; F.box('iron', a + .25, b - .25, y - .04, y + .04, -.4, -.36)
            for j in range(4): s = a + .35 + (b - a - .7) * j / 3; F.box('iron', s - .13, s + .13, y - .13, y + .13, -.4, -.3)
    F.box('door', -39.9, -39.75, .15, 8.65, -5.4, -.7); F.box('door', -50.55, -50.4, .15, 8.65, -5.4, -.7)
    window(m, F, -31.6, -27.1, 2.7, 9., frame=.3, lights=2, sill=False); F.box('trim', -32.1, -26.6, 2.25, 2.7, 0, .4)
    for y in (4.8, 6.9): F.box('door', -31.6, -27.1, y - .06, y + .06, -.6, -.45)
    for u in up: window(m, F, u[0][0], u[1][0], 12.3, 15.9)
    # rusticated arch
    c, r = -12.35, 2.; ring = [arch(c, r, 0, 5.4)[i] for i in range(2, 13)]; ro = [(c + 3.35 * math.cos(math.pi * i / 10), 5.4 + 3.0 * math.sin(math.pi * i / 10)) for i in range(11)]
    for i in range(10): F.solid('trim', [ring[i], ro[i], ro[i + 1], ring[i + 1]], 0, .42 if i % 2 else .3)
    for sg in (-1, 1):
        for y0, y1, o in ((0, 2.6, .35), (2.6, 2.95, .55), (2.95, 5.05, .35), (5.05, 5.4, .55)): a, b = sorted((c + sg * r, c + sg * 3.35)); F.box('trim', a, b, y0, y1, 0, o)
        F.solid('trim', [(c + sg * 2.1, 7.4), (c + sg * 3.3, 8.35), (c + sg * 3.05, 8.75), (c + sg * 1.9, 7.85)], 0, .6)
    F.box('stone', c - 2.4, c + 2.4, -.5, .02, 0, 1.6); m.box('door', c + 1.15, c + 1.95, 0, 6.6, -1.5, -.75)
    # the Service's cartouche over the door
    for y, w_, h, o in ((9.9, 1.25, 1.55, .35), (10., .8, 1.05, .55), (11.7, .85, .75, .5), (12.45, .6, .45, .6), (8.6, .7, .4, .5)):
        F.solid('trim', [(c + w_ * math.cos(a), y + h * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], 0, o)
    for sg in (-1, 1):
        for y, q in ((8.9, .38), (10.9, .42), (11.5, .32)): F.solid('trim', [(c + sg * 1.15 + q * math.cos(a), y + q * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], 0, .5)
    # NW end (UO PH037 00826): four windows over a slit and two tall openings
    zs = [(-8.45, -5.4), (-17.2, -13.8), (-26.4, -23.1), (-35.6, -32.0)]; hi = [rect(a, b, 12.2, 15.8) for a, b in zs]; lo = [rect(-6.5, -5.6, 3.8, 7.3), rect(-16.6, -12.2, 1.6, 8.9), rect(-33.9, -29.4, 1.6, 8.9)]
    wall(m, N, 'plaster', rect(-DP, 0, 0, E2 + .5), [*[(h, 'glass') for h in hi], (lo[0], 'dark'), (lo[1], 'glass'), (lo[2], 'glass')])
    for a, b in zs: window(m, N, a, b, 12.2, 15.8, frame=.6)
    for h in lo[1:]: window(m, N, h[0][0], h[1][0], 1.6, 8.9, frame=.01, sill=False)
    # lake side (lantern slide 49-3): two windows over two tall openings; two boat doors; small windows in the tower
    bu = [rect(-19.2, -16.6, 12.3, 15.9), rect(-7.6, -5., 12.3, 15.9)]; bl = [rect(-20., -15.9, .6, 8.8), rect(-8.3, -4.2, .6, 8.8)]; bd = [(d1, 'open'), (d2[:], 'open')]; bd[1] = (rect(-50.4, -39.8, .1, 9.1), 'open')
    wall(m, B, 'plaster', [(-L, 0), (0, 0), (0, E2 + .5), (-W2, E2 + .5), (-W2, 0 + E1 + .5), (-L, E1 + .5)], [*[(h, 'glass') for h in bu + bl], *bd])
    for h in bu: window(m, B, h[0][0], h[1][0], 12.3, 15.9, frame=.5)
    for h in bl: window(m, B, h[0][0], h[1][0], .6, 8.8, frame=.01, sill=False)
    wall(m, E, 'plaster', rect(-DP, 0, 0, E1 + .5), [(rect(z - .55, z + .55, 6.2, 7.5), 'dark') for z in (-6., -14.7, -23.6, -32.6)])
    C.face('plaster', rect(-DP, 0, E1, E2 + .5)); m.poly('floor', [(-L, .05, 0), (0, .05, 0), (0, .05, -DP), (-L, .05, -DP)], two_sided=True); m.box('plaster2', -L - .02, .02, -5.8, 0, -DP - .02, .02)
    m.box('dark', -W2 - .1, -W2, 0, E1, -DP + .1, -.1); m.poly('timber', [(-L, E1 + .4, 0), (-W2, E1 + .4, 0), (-W2, E1 + .4, -DP), (-L, E1 + .4, -DP)], two_sided=True)
    m.box('white', -61, -56, 1.4, 3., -31, -7); m.box('white', -48, -43.2, 1.4, 3.2, -33, -5)      # surfboat and lifeboat on their ways (assumed)
    for x in (-60.5, -57.5, -47, -44): m.box('timber', x - .2, x + .2, .05, 1.4, -33, -5)
    pl = lambda w, a, b: w.box('plaster2', a, b, 0, 2.1, 0, .22)      # noqa: E731
    for a, b in ((-L, -63.6), (-52.7, -50.4), (-39.8, -15.8), (-8.9, 0)): pl(F, a, b)
    pl(E, -DP, 0); [pl(N, a, b) for a, b in ((-DP, -33.9), (-29.4, -16.6), (-12.2, 0))]
    # roofs
    a, b, h = -W2 - O, O, W2 / 2; ap = [(-h, R2, -h), (-h, R2, -DP + h)]; e = [(a, E2, O), (b, E2, O), (b, E2, -DP - O), (a, E2, -DP - O)]
    for q in ([e[0], e[1], ap[0]], [e[1], e[2], ap[1], ap[0]], [e[2], e[3], ap[1]], [e[3], e[0], ap[0], ap[1]]): tiles(m, q)
    zc = -DP / 2; x0 = -L - O; k = (R1 - E1) / (O - zc); yw = lambda z: E1 + k * (O - z)      # noqa: E731
    tiles(m, [(x0, E1, O), (-W2 + 2.2, E1, O), (-W2, yw(0) - .02, 0), (-W2, R1, zc), (-RU, R1, zc)]); tiles(m, [(x0, E1, -DP - O), (x0, E1, O), (-RU, R1, zc)])
    tiles(m, [(T0, E1, -DP - O), (x0, E1, -DP - O), (-RU, R1, zc), (T0, R1, zc)]); tiles(m, [(-W2, E1 + k * (O + DP + TZ1 * 1 + 0), TZ1), (T0, E1 + k * (TZ1 + DP + O), TZ1), (T0, R1, zc), (-W2, R1, zc)])
    for s in (-25.8 + W2 - 23.4, -16.8, -7.4, -1.): bracket(m, F, max(s, -W2 + .5), E2)
    for s in (-68.8, -65.2, -51.6, -38., -33.2, -25.3, -23.8): bracket(m, F, s, E1)
    for z in (-1., -10.8, -20., -29., -38.): bracket(m, N, z, E2)
    for z in (-1., -8., -16., -24., -32., -38.): bracket(m, E, z, E1)
    for s in (-22.5, -12., -1.): bracket(m, B, s, E2)
    for s in (-68., -61., -51.5, -45., -38.): bracket(m, B, s, E1)
    # tower: shaft, corner blocks with their guns and spears, belfry, tiled cap
    TS = 35.4; W = {'f': Wall(m, 'z', TZ1, 1), 'b': Wall(m, 'z', TZ0 - .05, -1), 'l': Wall(m, 'x', T0, -1), 'r': Wall(m, 'x', T1, 1)}
    for k_, w in W.items():
        s0, s1 = (T0, T1) if k_ in 'fb' else (TZ0 - .05, TZ1); w.face('plaster', rect(s0, s1, 0, TS)); c0 = (s0 + s1) / 2
        for ds, y in ((2.6, 30.8), (-2.6, 26.), (0, 20.4)): keyhole(w, c0 + ds * (1 if k_ in 'fl' else -1), y)
        P0, P1 = w.P(c0, 33.4, 0), w.P(c0, 33.1, 1.1); m.cyl('timber', P0, P1, .2, seg=7, cap='timber'); w.box('timber', s0, s1, TS - .15, TS + .12, 0, .25)
    W['b'].face('glass', rect(-31.2, -29.2, 13., 16.4), .04); W['l'].face('glass', rect(-35., -33.2, 18.4, 20.6), .04)
    m.poly('plaster2', [(T0, TS, TZ1), (T1, TS, TZ1), (T1, TS, TZ0), (T0, TS, TZ0)], two_sided=True); bx0, bx1 = T0 + 2.2, T1 - 2.2; bz0, bz1 = TZ0 + 2.2, TZ1 - 2.2; cx, cz = (bx0 + bx1) / 2, (bz0 + bz1) / 2
    for sx in (-1, 1):
        for sz in (-1, 1):
            X, Z = (T1 if sx > 0 else T0), (TZ1 if sz > 0 else TZ0); m.box('plaster', X - sx * 3.1, X, TS, 37.2, Z - sz * 3.1, Z); m.box('trim', X - sx * 3.2, X + sx * .12, 37.2, 37.45, Z - sz * 3.2, Z + sz * .12)
            p = np.array([X - sx * 1.7, 37.9, Z - sz * 1.7]); d = np.array([sx, .75, sz]) / math.sqrt(2.56); m.cyl('trim', p - d * .6, p + d * 1.7, .72, seg=12, cap='dark'); m.cyl('trim', p + d * 1.45, p + d * 1.75, .85, seg=12, cap=None); q = (X - sx * 2.2, 37.4, Z - sz * 2.2)
            m.cyl('iron', q, (q[0], 45., q[2]), .11, seg=6, cap='iron'); sphere(m, 'iron', (q[0], 41.4, q[2]), .28, seg=6, rings=4); [m.poly('iron', [(q[0] - .3 * u, 45., q[2] - .3 * v), (q[0] + .3 * u, 45., q[2] + .3 * v), (q[0], 46.3, q[2])], two_sided=True) for u, v in ((1, 0), (0, 1))]
    for ax, c1, sg, s0, s1 in (('z', bz1, 1, bx0, bx1), ('z', bz0, -1, bx0, bx1), ('x', bx0, -1, bz0, bz1), ('x', bx1, 1, bz0, bz1)):
        w = Wall(m, ax, c1, sg); c0 = (s0 + s1) / 2; wall(m, w, 'plaster', rect(s0, s1, TS, 46.8), [(arch(c0, 1.4, 36.2, 39.8), 'open')], deep=.7)
        for i in range(8):
            a = math.pi * i / 4; q = .78 if i % 2 == 0 else .55; w.solid('trim', [(c0 + .95 * math.cos(a) + q * math.cos(t), 43.9 + .95 * math.sin(a) + q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)[:-1]], 0, .22)
        w.face('dark', rect(c0 - .62, c0 + .62, 43.28, 44.52), .25)
    te, ty, tt = 5.5, 46.5, 51.6; cc = [(cx - te, ty, cz + te), (cx + te, ty, cz + te), (cx + te, ty, cz - te), (cx - te, ty, cz - te)]
    for i in range(4): tiles(m, [cc[i], cc[(i + 1) % 4], (cx, tt, cz)], rib=.9)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box('timber', cx + sx * 4.1 - .25, cx + sx * 4.1 + .25, 45.6, 46.5, cz + sz * 1.5, cz + sz * 5.); m.box('timber', cx + sx * 1.5, cx + sx * 5., 45.6, 46.5, cz + sz * 4.1 - .25, cz + sz * 4.1 + .25)
    m.cyl('trim', (cx, 51.4, cz), (cx, 52.2, cz), .3, seg=8, cap=None); sphere(m, 'trim', (cx, 52.6, cz), .62, seg=12, rings=8); px, pz = cx + 2.6, cz - 1.
    m.cyl('white', (px, 46, pz), (px, 60.4, pz), .15, seg=8, cap='white'); sphere(m, 'white', (px, 60.6, pz), .3, seg=8, rings=5); flag(m, px, 60, pz, 5, 3, (.8, .6))
    q = (-7.7, -11.4); C_ = lambda mt, a, b, r, cap=None: m.cyl(mt, (q[0], a, q[1]), (q[0], b, q[1]), r, seg=8, cap=cap)      # chimney, placed from both photos
    C_('plaster2', 20, 27., 1.45); C_('plaster2', 27., 27.7, 1.85, 'plaster2'); C_('plaster2', 27.7, 28.2, 1.75); C_('plaster2', 28.2, 28.9, 1.2, 'dark'); C_('iron', 28.9, 30.1, .2, 'iron')
    for i in range(8): m.box('dark', q[0] + 1.4 * math.cos(i * .785) - .1, q[0] + 1.4 * math.cos(i * .785) + .1, 25.2, 26.7, q[1] + 1.4 * math.sin(i * .785) - .1, q[1] + 1.4 * math.sin(i * .785) + .1)
    # incline to the lake and the platform (Sanborn)
    for a, b in ((-63.8, -52.5), (-50.6, -39.6)): m.poly('plank', [(a, .02, -DP), (b, .02, -DP), (b, -6.6, -DP - 27), (a, -6.6, -DP - 27)], two_sided=True); [m.poly('timber', [(x - .25, .22, -DP), (x + .25, .22, -DP), (x + .25, -6.4, -DP - 27), (x - .25, -6.4, -DP - 27)], two_sided=True) for x in (a + 3, b - 3)]
    for x in (-L, -51.5, -37.): m.poly('plaster2', [(x, .05, -DP), (x, -5.9, -DP - 24), (x, -7, -DP - 24), (x, -7, -DP)], two_sided=True)
    m.box('plank', -34, 6., -3.4, -3., -DP - 28, -DP - 6)
    for x in range(-33, 7, 6): [m.cyl('timber', (x, -8, z), (x, -3.4, z), .35, seg=7, cap=None) for z in (-DP - 27, -DP - 17, -DP - 7)]
    m.box('timber', -34, 6, -3., -2.6, -DP - 28, -DP - 27.6); m.poly('plank', [(-20, -.3, -DP), (-16, -.3, -DP), (-16, -3., -DP - 6), (-20, -3., -DP - 6)], two_sided=True)
    return m

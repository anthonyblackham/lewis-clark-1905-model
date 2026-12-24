"""Olympia Brewing Company's Swiss Chalet (feature 322, ground plan 33), H. J. Hefty, architect. -> out/chalet.glb
Plan: the Sanborn (body 56 x 30, side stairs, the large dashed platform). Heights and overhangs: Hefty's own cross-section, Feb. 1905 (Olympia
Tumwater Foundation; read at 15.2 px to the foot off its written 7'-6", 9'-9" and 8'-9"). East front: the Official Guide's p. 56 plate.
Assumed: the west gable, inside, the north planter's look, colours (brown and cream from a later postcard and the plate's tones)."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R.parent / 'small-buildings-model/scripts'))
from kit import *  # noqa: E402,F403
O = (7635100., 690100.); FLOOR = 35.6
C, BR = (7635127.6, 690096.6), 85.9; L, W = 55.6, 29.4; H2, TOP, RIDGE, OUT, BAL = 10.7, 19.8, 26.2, 5.3, 4.9; K = (RIDGE - 17.6) / (W / 2 + OUT)
PF = (-37.5, 36.5, -33., 23.)        # platform: s west, east; t north, south
MATS = {'log': ([.45, .29, .17, 1], .95), 'seam': ([.29, .18, .10, 1], 1.), 'cream': ([.88, .82, .67, 1], .9), 'panel': ([.80, .71, .53, 1], .9), 'roof': ([.36, .27, .21, 1], .95), 'under': ([.50, .35, .22, 1], 1.), 'glass': ([.20, .24, .27, 1], .4), 'door': ([.27, .17, .10, 1], .9),
        'dark': ([.10, .08, .07, 1], 1.), 'plank': ([.60, .49, .36, 1], 1.), 'post': ([.62, .55, .44, 1], 1.), 'earth': ([.35, .43, .22, 1], 1.), 'pole': ([.92, .90, .84, 1], .8), 'red': ([.66, .13, .13, 1], .9), 'blue': ([.13, .18, .40, 1], .9)}


def logs(f, u0, u1, y0, top):
    """Squared-log wall: courses a foot high with a dark seam, up to top(u) (the gable)."""
    y = y0
    while True:
        us = [u for u in np.linspace(u0, u1, 121) if top(u) > y + .05]
        if len(us) < 2: break
        y += 1.
        f.box('seam', us[0], us[-1], y - 1.05, y - .95, 0, .05)


def balustrade(m, Q, a, b, y, h, cut):
    """A solid cream parapet of boards with cut-out crosses (balcony), or turned flat balusters (platform)."""
    n = np.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(n / (2.1 if cut else .55))); d = ((b[0] - a[0]) / n, (b[1] - a[1]) / n); at = lambda u, v: (a[0] + d[0] * u, a[1] + d[1] * u, v)      # noqa: E731
    beam(m, 'cream', Q, at(0, y + h), at(n, y + h), .45, .3)
    if cut:
        beam(m, 'panel', Q, at(0, y + h / 2), at(n, y + h / 2), .14, h - .1); beam(m, 'cream', Q, at(0, y + .1), at(n, y + .1), .4, .3)
        for i in range(k):
            u = (i + .5) * n / k
            for p, q in ((at(u, y + h * .28), at(u, y + h * .78)), (at(u - .42, y + h * .55), at(u + .42, y + h * .55))): beam(m, 'dark', Q, p, q, .2, .2)
            beam(m, 'cream', Q, at(u + n / k / 2, y + .2), at(u + n / k / 2, y + h - .1), .2, .1)
    else:
        beam(m, 'cream', Q, at(0, y + .35), at(n, y + .35), .3, .2)
        for i in range(k): u = (i + .5) * n / k; beam(m, 'cream', Q, at(u, y + .4), at(u, y + h - .1), .12, .3 if i % 2 else .2)
        for i in range(max(2, round(n / 9) + 1)): u = n * i / max(1, round(n / 9)); beam(m, 'cream', Q, at(u, y - .2), at(u, y + h + .15), .5)


def corbel(m, Q, s, t, ds, dt, y, n, reach, h):
    """Stepped log ends carrying a balcony or an eave: n courses, each longer than the one below."""
    for i in range(n): r = reach * (i + 1) / n; beam(m, 'log' if i % 2 else 'under', Q, (s, t, y - h * (n - i - .5) / n), (s + ds * r, t + dt * r, y - h * (n - i - .5) / n), .75, h / n)


def main():
    m = Mesh(MATS); Q = At(O, *C, BR, FLOOR); a, b = L / 2, W / 2; roof = lambda t: RIDGE - K * abs(t)      # noqa: E731
    gz = {(s, t): Q.gnd(s, t) for s in (PF[0], -a, 0, a, PF[1]) for t in (PF[2], -b - 8, -b, b, PF[3])}; print('ground under it', {k: round(v, 1) for k, v in gz.items()})
    for t in (-1, 1):
        f = Face(m, Q, 't', t * b, t); f.face('log', [(-a, -1), (a, -1), (a, TOP), (-a, TOP)]); logs(f, -a, a, 0, lambda u: TOP)
        for u, w in ((22, 0), (13.5, 1), (4, 1), (-6, 0), (-17, 0)):                                   # ground floor: doors with arched heads by the front, windows behind (plate: dark openings)
            f.door(u, 0, 8, 4.4, 'cream') if w else f.window(u, 3, 7.6, 4.2, 4, 3, 'cream')
        for u in (-20, -7, 7, 20): f.box('dark', u - 5.4, u + 5.4, H2 + 2.6, TOP - .9, 0, .04); [f.box('cream', x - .22, x + .22, H2, TOP, 0, .3) for x in (u - 5.5, u + 5.5)]      # the section's 'openings' on to the balcony
        balustrade(m, Q, (-a + 22, t * (b + BAL)), (a + BAL, t * (b + BAL)), H2 - .3, 2.8, True); slab(m, 'plank', Q, -a + 22, a + BAL, *sorted((t * b, t * (b + BAL))), H2 - .75, H2 - .3)
        balustrade(m, Q, (-a + 22, t * b), (-a + 22, t * (b + .6)), H2 - .3, 2.8, True)
        n = 17; s0 = -a + .5; run = 21.5                                                             # the outside stair up to the balcony (Sanborn, plate)
        for i in range(n): s = s0 + run * i / n; y = (H2 - .3) * (i + 1) / n; slab(m, 'plank', Q, s, s + run / n + .15, *sorted((t * (b + .5), t * (b + BAL - .3))), y - .22, y)
        for tt in (b + .4, b + BAL - .2): beam(m, 'cream', Q, (s0, t * tt, -.1), (s0 + run, t * tt, H2 - .6), .25, .9); beam(m, 'cream', Q, (s0, t * tt, 2.9), (s0 + run, t * tt, H2 + 2.5), .2, .3)
        for s in (-a + 22.5, -3, 8, 18, a): corbel(m, Q, s, t * b, 0, t, H2 - .75, 6, BAL - .3, 4.2); corbel(m, Q, s, t * b, 0, t, roof(b) - .6, 5, OUT - .9, 3.)
        corbel(m, Q, -a, t * b, 0, t, roof(b) - .6, 5, OUT - .9, 3.); corbel(m, Q, -a + 11, t * b, 0, t, roof(b) - .6, 5, OUT - .9, 3.)
        sheet(m, 'roof', [Q(-a - OUT, t * (b + OUT), roof(b + OUT)), Q(a + OUT, t * (b + OUT), roof(b + OUT)), Q(a + OUT, 0, RIDGE), Q(-a - OUT, 0, RIDGE)], 'under', .5)
        for i in range(1, 22): r = (b + OUT) * i / 22; beam(m, 'seam', Q, (-a - OUT, t * r, roof(r) + .03), (a + OUT, t * r, roof(r) + .03), .16, .06)
    for sg in (1, -1):
        f = Face(m, Q, 's', sg * a, sg); f.face('log', [(-b, -1), (b, -1), (b, roof(b)), (0, RIDGE - .4), (-b, roof(b))]); logs(f, -b, b, 0, lambda u: roof(u) - .6)
        for u in (-b + .3, -7.2, 0, 7.2, b - .3): f.box('log', u - .45, u + .45, -.2, min(roof(u) - .6, 21), 0, .55)
        for u in (-10.9, 10.9): f.window(u, 3.2, 7.6, 5.2, 4, 3, 'cream'); balusters = [f.box('cream', u - 2.6 + j * .65, u - 2.3 + j * .65, 1.1, 2.7, .1, .25) for j in range(9)]      # noqa: F841
        for u in (-3.6, 3.6): f.door(u, 0, 8.2, 5.4, 'cream')
        f.box('log', -b, b, H2 - 1.1, H2 - .3, 0, .5)
        for u in (-10.9, -3.6, 3.6, 10.9): f.window(u, H2 + 2.9, H2 + 5.6, 5.4, 4, 2, 'cream')
        for u in (-10.9, 10.9):                                                                       # tall panels with cut-out crosses over the outer windows
            h = roof(abs(u) + 2.6) - 1.4 - (H2 + 6.3)
            if h > .8: f.box('panel', u - 2.7, u + 2.7, H2 + 6.2, H2 + 6.2 + h, 0, .3); [(f.box('dark', u + d - .12, u + d + .12, H2 + 6.4, H2 + 6 + h, .3, .34), f.box('dark', u + d - .45, u + d + .45, H2 + 6.1 + h / 2, H2 + 6.35 + h / 2, .3, .34)) for d in (-1.35, 1.35)]
        if sg > 0:
            f.box('panel', -7.4, 7.4, H2 + 6.3, H2 + 9., 0, .5); f.box('cream', -7.6, 7.6, H2 + 9., H2 + 9.3, 0, .7); f.box('log', -7.6, 7.6, H2 + 5.95, H2 + 6.3, 0, .7); [f.box('dark', u - .13, u + .13, H2 + 6.8, H2 + 8.6, .5, .54) for k in (-3.7, 3.7) for u in k + np.arange(-2.7, 2.8, .9)]      # the plate's slotted parapet
        for u in (-3.3, 3.3): f.window(u, H2 + 10., H2 + 12.6, 4.4, 4, 2, 'cream')
        beam(m, 'panel', Q, (sg * (a + BAL), 0, 0), (sg * (a + BAL), 0, .01), .01); balustrade(m, Q, (sg * (a + BAL), -b - BAL), (sg * (a + BAL), b + BAL), H2 - .3, 2.8, True) if sg > 0 else None
        if sg > 0: slab(m, 'plank', Q, a, a + BAL, -b - BAL, b + BAL, H2 - .75, H2 - .3); [corbel(m, Q, a, u, 1, 0, H2 - .75, 6, BAL - .3, 4.2) for u in (-b + .3, -7.2, 0, 7.2, b - .3)]
        for u in (-b + .3, -7.2, 7.2, b - .3): corbel(m, Q, sg * a, u, sg, 0, roof(u) - .6, 5, OUT - .8, 3.)
        for t in (-1, 1):                                                                             # scalloped bargeboard
            beam(m, 'cream', Q, (sg * (a + OUT), 0, RIDGE - .35), (sg * (a + OUT), t * (b + OUT), roof(b + OUT) - .35), .22, .9)
            for i in range(26): r = (b + OUT) * (i + .5) / 26; beam(m, 'cream', Q, (sg * (a + OUT), t * r, roof(r) - .8), (sg * (a + OUT), t * r, roof(r) - 1.25), .5, .2)
        s = sg * (a + OUT - .6); top = 12.2 if sg > 0 else 9.                                         # carved finial and flagstaff at each end of the ridge
        for i, (w, h) in enumerate(((2.6, .8), (1.9, 1.7), (1.1, 2.8))): beam(m, 'cream', Q, (s, -w / 2, RIDGE + h - .4), (s, w / 2, RIDGE + h - .4), .3, .8)
        m.cyl('pole', Q(s, 0, RIDGE - .3), Q(s, 0, RIDGE + top), .16, seg=8, cap='pole')
    p = Q(a + OUT - .6, 0, RIDGE + 11.6)
    for i in range(7): m.poly('red' if i % 2 == 0 else 'pole', [(p[0], p[1] - i * .45, p[2]), (p[0] + 5.6, p[1] - i * .45 - .3, p[2] + 1), (p[0] + 5.6, p[1] - (i + 1) * .45 - .3, p[2] + 1), (p[0], p[1] - (i + 1) * .45, p[2])], two_sided=True)
    q = (p[0], p[1] + .01, p[2]); m.poly('blue', [(q[0], q[1], q[2] + .03), (q[0] + 2.3, q[1] - .12, q[2] + .44), (q[0] + 2.3, q[1] - 1.8, q[2] + .44), (q[0], q[1] - 1.7, q[2] + .03)], two_sided=True); m.poly('blue', [(q[0], q[1], q[2] - .03), (q[0] + 2.3, q[1] - .12, q[2] + .38), (q[0] + 2.3, q[1] - 1.8, q[2] + .38), (q[0], q[1] - 1.7, q[2] - .03)], two_sided=True)
    s0, s1, t0, t1 = PF; tn = -b - 7.9                                                               # platform; its north 17 ft is a planter 'filled with garden earth'
    slab(m, 'plank', Q, s0, s1, tn, t1, -.7, -.02); slab(m, 'plank', Q, s0, s1, t0, tn, -1.4, -.6); slab(m, 'earth', Q, s0 + .4, s1 - .4, t0 + .4, tn - .2, -.6, -.12)
    for p, q in (((s1, t0), (s1, t1)), ((s1, t1), (s0, t1)), ((s0, t0), (s1, t0)), ((s0, t0), (s0, tn - 2)), ((s0, 8), (s0, t1))): balustrade(m, Q, p, q, 0, 2.7, False); beam(m, 'cream', Q, (*p, -.6), (*q, -.6), .35, 1.2)      # the west edge is open where the ground meets it
    for s in np.linspace(s0 + .5, s1 - .5, 7):
        for t in (t0 + .5, tn, -b, 0, b, t1 - .5):
            y = Q.gnd(s, t)
            if y < -1.2: beam(m, 'post', Q, (s, t, y - .8), (s, t, -.6), .8)
    for k in range(int((t1 - t0) / .8)):                                                              # brush screen hung under the east edge and the south side (plate)
        t = t0 + .4 + k * .8; y = Q.gnd(s1 - 3, t)
        if y < -1.5: beam(m, 'seam', Q, (s1 - 3, t, y - .3), (s1 - 3, t, -.8), .22)
    for k in range(int((s1 - s0) / .8)):
        s = s0 + .4 + k * .8; y = Q.gnd(s, t1 - 3)
        if y < -1.5: beam(m, 'seam', Q, (s, t1 - 3, y - .3), (s, t1 - 3, -.8), .22)
    print(write_glb(m, R / 'out/chalet.glb', 0., 'swiss-chalet', 'chalet-model/build_chalet.py'))
    r = [Q.world(*p) for p in ((s0 - 6, t0), (s0 + 14, t0), (s0 + 14, t1), (s0 - 6, t1))]
    place(R / 'out/placement.json', O, {'floor_ft': FLOOR, 'profile_polygons_2913': [{'ring': [[round(c, 2) for c in p] for p in r], 'axis': [[round(c, 2) for c in Q.world(s0 - 6, 0)], [round(c, 2) for c in Q.world(s0 + 14, 0)]],
          'profile': [[0., FLOOR - .1], [6., FLOOR - .2], [7., FLOOR - 1.3], [20., FLOOR - 2.5]], 'what': 'the bank at the west end, trimmed to meet the platform'}], 'heights_ft_above_floor': {'second floor': H2, 'ridge': RIDGE}})


if __name__ == '__main__': main()

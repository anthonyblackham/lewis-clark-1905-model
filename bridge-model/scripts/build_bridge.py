"""Bridge of Nations (ground plan 77), the Trail to the Government peninsula. out/bridge.glb + placement.json.

Frame: the Trail's (trail-model/scripts/frame.py): u along the bridge toward the Trail (south), v west, feet; heights are elevations (city datum).
Plan: Sanborn June 1905, sheet 2 and its peninsula inset: faces at v -5.5 and -55.5, north end u -1699 with the west side flared, the Trail's pier at u -487, deck 30, lake 18.
Arcade: JWpic-000171 solved in world feet (solve_171.py): 28 bays of 37.28 ft from the shore line (u -1540.6), openings 26 ft; bays 15 and 16 hidden behind the landings.
Section: 2022654017 (west side by day), 2022654027 (east side by night). Landings and their groups: those two, JWpic-000147, 000170, OHS bb000385."""
import json, math, sys  # noqa: E401
from pathlib import Path
R0 = Path(__file__).resolve().parents[1]; LC = R0.parent; sys.path[:0] = [str(LC / 'trail-model/scripts'), str(LC / 'building-kit')]
import numpy as np
from shapely.geometry import Polygon
import frame as F, statues  # noqa: E401
from mesh import Mesh, write_glb
from detail import Wall, text
from furniture import spray_lamp

LAKE, DECK = 18., 30.
U0, BAY, NB, HALF = -1540.6, 37.28, 28, 13.          # shore line, bay, number of bays, half opening
VW, VE = -5.5, -55.5                                # outer faces
SPRING, CROWN, CORN, TOP = 21.8, 26.3, 30.2, 33.5    # 2022654027: crown .53, string course .81 of the parapet's height over the water
END_N, END_S = -1699., -487.
L0, L1 = U0 + 13.95 * BAY, U0 + 16.05 * BAY          # the landings: two bays
MATS = {'plaster': ([.90, .88, .81, 1], .95), 'plaster2': ([.80, .77, .69, 1], .95), 'trim': ([.95, .93, .88, 1], .85), 'plank': ([.60, .53, .43, 1], 1.), 'plank2': ([.53, .46, .37, 1], 1.), 'timber': ([.34, .28, .21, 1], 1.), 'stain': ([.52, .49, .42, 1], 1.),
        'staff': ([.95, .94, .90, 1], .85), 'lamp': ([.86, .86, .83, 1], .5), 'globe': ([.98, .98, .96, 1], .35), 'canvas': ([.86, .82, .72, 1], 1.), 'ink': ([.12, .11, .10, 1], 1.), 'dark': ([.18, .16, .14, 1], 1.)}
pier = lambda k: U0 + k * BAY      # noqa: E731  centre of the pier north of bay k


_L = {}


def lamp(m, u, y, v, s=.75):
    """the fair's spray lamp without its garden pedestal: it stands on the parapet's own block"""
    if not _L:
        t = Mesh(MATS); spray_lamp(t, 0, 0, -4.1 * s, s, lod=2)
        for k, (P, N, I) in t.parts.items():
            if not P: continue
            cut = 24 if k == 'staff' else 0; off = sum(len(p) for p in P[:cut]); _L[k] = (np.vstack(P[cut:]), np.vstack(N[cut:]), np.concatenate(I[cut:]) - off)
    for k, (P, N, I) in _L.items(): m.add(k, P + (u, y, v), N, I)


def flat(m, mat, pts, y): m.poly(mat, [(u, y, v) for u, v in (pts if Polygon(pts).exterior.is_ccw else pts[::-1])][::-1])


def arcade(m, v, s):
    """one face, outward normal s*v: a pierced plaster screen 7 ft deep, the string course with its bulbs, parapet"""
    D = 7.; zi = v - s * D
    def quad(mat, pts): m.poly(mat, pts, two_sided=True)      # noqa: E306
    A = [(HALF * math.cos(math.radians(a)), a) for a in np.linspace(180, 0, 13)]; r = CROWN - SPRING; R = (HALF ** 2 + r ** 2) / (2 * r); arc = [(x, SPRING + math.sqrt(R * R - x * x) - (R - r)) for x, _ in A]
    for k in range(NB):
        a, b, c = pier(k), pier(k + 1), pier(k) + BAY / 2
        if k in (14, 15): quad('plaster', [(a, 16, v), (b, 16, v), (b, CORN, v), (a, CORN, v)]); continue
        out = [(a, 16), (c - HALF, 16)] + [(c + x, y) for x, y in arc] + [(c + HALF, 16), (b, 16), (b, CORN), (a, CORN)]; quad('plaster', [(u, y, v) for u, y in out])
        rim = [(c - HALF, 16)] + [(c + x, y) for x, y in arc] + [(c + HALF, 16)]
        for (u0, y0), (u1, y1) in zip(rim, rim[1:]): quad('plaster2', [(u0, y0, v), (u1, y1, v), (u1, y1, zi), (u0, y0, zi)])
        for x, y in [(HALF * .985 * math.cos(math.radians(t)), t) for t in np.linspace(168, 12, 15)]: y = SPRING + math.sqrt(R * R - x * x) - (R - r) - .22; m.box('globe', c + x - .13, c + x + .13, y - .13, y + .13, v, v + s * .28)
    for k in range(NB + 1):      # plinth course at the water, dark with wet
        a, b = pier(k) - (BAY / 2 - HALF) - .25, pier(k) + BAY / 2 - HALF + .25
        if k == 0: a = pier(0) - 6
        if k == NB: b = END_S
        if k != 15: m.box('stain', a, b, 16.5, LAKE + .75, *sorted((v + s * .3, zi)))
    n = END_N if s < 0 else -1622.                                   # solid wall beyond the shore line; the west side turns out at -1622 (Sanborn)
    for a, b in ((n, U0), (pier(NB), END_S)): quad('plaster', [(a, 16, v), (b, 16, v), (b, CORN, v), (a, CORN, v)])
    parapet(m, (n, v), (END_S, v), s, gap=(L0 + 15, L1 - 15)); x = n + 1.
    while x < END_S - 1:
        if not L0 < x < L1: m.box('globe', x - .12, x + .12, CORN - .62, CORN - .36, v, v + s * .3)
        x += 1.6


def parapet(m, a, b, s, gap=None, deck=DECK, along='u'):
    """parapet on a straight run a -> b (plan), outer side s"""
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); L = np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * s; h = deck - DECK
    def bar(mat, t0, t1, y0, y1, o0, o1):
        P = [a + d * t + n * o for t, o in ((t0, o0), (t1, o0), (t1, o1), (t0, o1))]; P = P if Polygon(P).exterior.is_ccw else P[::-1]
        m.poly(mat, [(p[0], y1 + h, p[1]) for p in P][::-1]); m.poly(mat, [(p[0], y0 + h, p[1]) for p in P])
        for p, q in zip(P, P[1:] + P[:1]): m.poly(mat, [(p[0], y0 + h, p[1]), (p[0], y1 + h, p[1]), (q[0], y1 + h, q[1]), (q[0], y0 + h, q[1])], two_sided=True)
    runs = [(0, L)] if not gap else [(0, gap[0] - a[0]), (gap[1] - a[0], L)]
    for t0, t1 in runs: bar('plaster', t0, t1, CORN, TOP - .4, -1.5, -.35); bar('trim', t0, t1, TOP - .4, TOP, -1.85, 0.); bar('plank2', t0, t1, DECK, TOP - .4, -1.56, -1.5)
    for t0, t1 in ([(0, L)] if not gap else [(0, L0 - a[0]), (L1 - a[0], L)]): bar('trim', t0, t1, CORN - .35, CORN + .25, -.6, .75)
    return bar


def pedestal(m, u, v, s, bracket=True, deck=DECK):
    h = deck - DECK; w = 2.45; a, b = sorted((v + s * .85, v - s * 2.7)); m.box('plaster', u - w, u + w, DECK + h, TOP + .15 + h, a, b); m.box('trim', u - w - .3, u + w + .3, TOP + .15 + h, TOP + .6 + h, a - .3, b + .3); m.box('trim', u - w - .35, u + w + .35, CORN - .35 + h, CORN + .25 + h, *sorted((v, v + s * 1.5)))
    if bracket:                                                      # the scrolled console under each lamp (2022654017)
        for i, (y0, y1, o, q) in enumerate(((29.0, 29.85, 1.2, 1.5), (28.0, 29.0, .95, 1.15), (27.1, 28.0, .7, .8), (26.4, 27.1, .45, .5))): m.box('trim', u - q, u + q, y0, y1, *sorted((v, v + s * o)))
        for q in (-1.05, 1.05): m.cyl('trim', (u + q, 28.9, v + s * .2), (u + q, 28.9, v + s * 1.25), .5, seg=8, cap='trim')
    lamp(m, u, TOP + .6 + h, v - s * .9)


def turned(m, a, b, make):
    """make(t) builds in a frame whose x runs from a toward b (plan) and whose z points out of the bridge on the west side; set down with x 0 at a"""
    t = Mesh(MATS); make(t); d = np.subtract(b, a) / math.dist(a, b); M = np.array([[d[0], 0, d[1]], [0, 1, 0], [-d[1], 0, d[0]]])
    for k, (P, N, I) in t.parts.items():
        if P: m.add(k, np.vstack(P) @ M + (a[0], 0, a[1]), np.vstack(N) @ M, np.concatenate(I))


def end_post(m, s):
    """the post that ends the parapet on the peninsula, with a spray lamp (JWpic-000136); x 0 = the wall's end, outer side s"""
    a, b = sorted((s * .45, -s * 2.55)); m.box('plaster', 0, 2.5, 28.5, TOP, a, b); m.box('plaster', -.12, 2.62, 28.5, DECK + .75, a - .12, b + .12); m.box('trim', -.25, 2.75, TOP, TOP + .45, a - .25, b + .25); lamp(m, 1.25, TOP + .45, -s * 1.05)


def landing(m, v, s):
    """A stair landing on the lake: high block level with the deck, broad flight down through it, lower platform with rail and lamps, steps to a raft with the group. Offsets o run out from the bridge's face."""
    V = lambda o: v + s * o; c = (L0 + L1) / 2; H, MID, ST, RA = 13.5, 35., 48., 68. if s > 0 else 71.; YM, YR = 23.8, 19.6; S0, S1 = L0 + 15, L1 - 15      # noqa: E731,E702
    bx = lambda mat, a, b, y0, y1, o0, o1: m.box(mat, a, b, y0, y1, *sorted((V(o0), V(o1))))      # noqa: E731
    for a, b in ((L0, S0), (S1, L1)): bx('plaster', a, b, 16, DECK, 0, H)
    bx('plank', L0 + .2, S0, DECK, DECK + .06, -1.8, H - .2); bx('plank', S1, L1 - .2, DECK, DECK + .06, -1.8, H - .2); n = 12
    for i in range(n): bx('plank' if i % 2 else 'plank2', S0, S1, 16, DECK - (i + 1) * (DECK - YM) / (n + 1), i * 1.05 + .6, (i + 1) * 1.05 + .6)
    bx('plank', S0, S1, 16, DECK + .05, -1.8, .6); bx('plaster', S0, S1, 16, YM, 13.2, H)
    for a, b in ((L0, L0 + 1.2), (L1 - 1.2, L1), (S0 - 1.2, S0), (S1, S1 + 1.2)): bx('plaster', a, b, DECK, TOP - .4, -.3, H); bx('trim', a - .3, b + .3, TOP - .4, TOP, -.3, H + .3)
    for a, b in ((L0, S0), (S1, L1)): bx('plaster', a, b, DECK, TOP - .4, H - 1.2, H); bx('trim', a - .3, b + .3, TOP - .4, TOP, H - 1.5, H + .3); bx('trim', a - .5, b + .5, CORN - .35, CORN + .25, 0, H + .6)
    for u in (L0 + 1.6, S0 - 1.6, S1 + 1.6, L1 - 1.6): bx('plaster', u - 1.9, u + 1.9, YM, TOP + .3, H - 2.2, H + .8); bx('trim', u - 2.2, u + 2.2, TOP + .3, TOP + .75, H - 2.5, H + 1.1); lamp(m, u, TOP + .75, V(H - .7))
    bx('plaster', L0, L1, 16, YM, H, MID); bx('trim', L0 - .4, L1 + .4, YM - .1, YM + .5, H, MID + .4); bx('plank', L0 + 1, L1 - 1, YM + .5, YM + .56, H, MID - .6); bx('stain', L0 - .3, L1 + .3, 16.5, LAKE + .7, 0, ST + .3)
    for a, b in ((L0 + .5, L0 + .5), (L1 - .5, L1 - .5)):
        for y in (YM + 2., YM + 3.4): m.cyl('trim', (a, y, V(H + .8)), (b, y, V(MID - .6)), .11, seg=5, cap=None)
        for o in np.linspace(H + 5, MID - .6, 4): m.cyl('trim', (a, YM + .5, V(o)), (a, YM + 3.5, V(o)), .14, seg=5, cap=None)
    for u in (L0 + 1.5, L1 - 1.5): bx('plaster', u - 1.4, u + 1.4, YM, YM + 2.6, MID - 2.8, MID); lamp(m, u, YM + 2.6, V(MID - 1.4), .62)
    n = 6
    for i in range(n): bx('plank' if i % 2 else 'plank2', L0, L1, 16, YM - (i + 1) * (YM - YR) / (n + 1) + .3, MID + i * 1.1, MID + (i + 1) * 1.1)
    bx('timber', L0, L1, 17, YR - .1, MID, ST); bx('plank', L0, L1, YR - .1, YR, MID, ST); w = 13. if s > 0 else 21.; bx('timber', c - w, c + w, 17, YR - .5, ST, RA); bx('plank', c - w, c + w, YR - .5, YR - .4, ST, RA)
    if s < 0:                                                        # east: Martiny's Venus and Neptune side by side, facing the lake. 2022654027 looks along the bridge from ~690 ft: figures ~4 ft apart outward, horses ~6, the tritons ~5 behind. No shell can be made out there. Their distance out (+-5 ft) and spacing along the bridge is assumed
        g = sum(statues.marine_fountain(m, 'staff', (c + d, YR - .4, V(o)), 180, h=.2, who=w) + statues.triton(m, 'staff', (c + d, YR, V(o - 6.4)), 0, h=.12, scale=1.1) for d, o, w in ((9.6, 52., 'venus'), (-9.6, 56., 'neptune')))
    else: g = statues.river_group(m, 'staff', (c, YR - .5, V(58.5)), 1.9, 0, h=.15)
    return g


def awning(m, u, v, l, w, hi=9.2, lo=7.4):
    """a canvas stall on the deck (2022654017, JWpic-000170)"""
    U = np.linspace(u - l / 2, u + l / 2, 5); sag = [.0, -.45, 0, -.45, 0]
    for i in range(4):
        for q, (va, ya, vb, yb) in enumerate(((v - w / 2, lo, v, hi), (v, hi, v + w / 2, lo))): m.poly('canvas', [(U[i], DECK + ya + sag[i], va), (U[i + 1], DECK + ya + sag[i + 1], va), (U[i + 1], DECK + yb + sag[i + 1], vb), (U[i], DECK + yb + sag[i], vb)], two_sided=True)
    for x in U[::2]:
        for z in (v - w / 2 + .4, v + w / 2 - .4): m.cyl('timber', (x, DECK, z), (x, DECK + lo, z), .1, seg=5, cap=None)
    m.box('timber', u - l / 2 + 1, u + l / 2 - 1, DECK, DECK + 3.1, v - .9, v + .9); m.box('plank', u - l / 2 + .8, u + l / 2 - .8, DECK + 3.1, DECK + 3.25, v - 1.3, v + 1.3)


def build(m, ends=True):
    DK = [(END_N, VE + 1), (END_S, VE + 1), (END_S, VW - 1), (-1622, VW - 1), (-1684, 15.5)]      # straight across from post to post, flush with the plaza
    flat(m, 'plank', DK, DECK); m.poly('timber', [(u, 28.7, v) for u, v in ((U0, VE + 1), (END_S, VE + 1), (END_S, VW - 1), (U0, VW - 1))])
    for u in np.arange(-1500., END_S, 74.56): m.box('plank2', u, u + 1.1, DECK, DECK + .03, VE + 1.7, VW - 1.7)
    for v, s in ((VW, 1), (VE, -1)): arcade(m, v, s)
    for k in range(NB + 1):                                          # piers run right across, planked above the springing
        a, b = pier(k) - (BAY / 2 - HALF), pier(k) + BAY / 2 - HALF
        if k == NB: b = END_S
        m.box('plaster2', a, b, 16, SPRING, VE + 7, VW - 7); m.box('timber', a + .5, b - .5, SPRING, 28.7, VE + 7, VW - 7)
    # north end, west side: the wall flares out to the Sanborn's corner
    a, b = (-1622., VW), (-1684., 16.); m.poly('plaster', [(a[0], 16, a[1]), (b[0], 16, b[1]), (b[0], CORN, b[1]), (a[0], CORN, a[1])], two_sided=True); parapet(m, b, a, 1)
    g = [landing(m, VW, 1), landing(m, VE, -1)]
    west = [k for k in range(-2, NB + 1, 2) if k != 14 and k != 16]; east = [k for k in range(-3, NB + 1, 2) if k != 15]      # the two rows stand a bay apart (JWpic-000171)
    for k in west: pedestal(m, pier(k), VW, 1, k >= 0)
    for k in east: pedestal(m, pier(k), VE, -1, k >= 0)
    for v, s in ((VW, 1), (VE, -1)):                                 # end piers at the Trail (2022654017)
        z0, z1 = sorted((v + s * .9, v - s * 3.1)); m.box('plaster', END_S - 5.2, END_S - .3, 28, 35.2, z0, z1); m.box('trim', END_S - 5.6, END_S + .1, 35.2, 35.7, z0 - .4, z1 + .4)
    w = Wall(m, 'x', END_S - .3, 1); z = VW - 1.1; m.box('trim', END_S - .32, END_S - .24, 31.4, 33.9, z - 1.6, z + 1.6); text(w, 'LOST AND FOUND', z, 33.1, .36, .1, 'ink', wide=2.9)
    for q in range(4): w.box('ink', z - 1.2, z + 1.2, 32.6 - .28 * q, 32.66 - .28 * q, .05, .09)
    awning(m, -513, VW - 8.5, 15, 9); awning(m, L0 - 12, VW - 7, 14, 8); awning(m, -1672, VE + 8.5, 9, 9)
    # the peninsula end (JWpic-000136, 000170): posts with lamps on both walls' ends, a plain box on the east wall beside its post (use unknown), the long awning inside the flare
    end_e, end_w, turn = (END_N, VE), (-1684., 16.), (-1622., VW)
    if ends: turned(m, end_e, (END_S, VE), lambda t: (end_post(t, -1), t.box('plaster', 3.1, 4.7, TOP, TOP + 3.8, -.1, 1.6), t.box('trim', 3., 4.8, TOP + 3.8, TOP + 3.95, -.2, 1.7), t.box('timber', 4.8, 5.15, TOP, TOP + 4.9, .5, .85)))
    if ends: turned(m, end_w, turn, lambda t: (end_post(t, 1), awning(t, 39., -6.6, 58., 9.)))
    print('groups', g, 'lamps', len(west) + len(east) + 14)


def outline(): return [(END_N, VE), (END_S, VE), (END_S, VW), (-1622, VW), (-1684, 16)]


if __name__ == '__main__':
    m = Mesh(MATS); build(m, False); write_glb(m, R0 / 'out/bridge_no_ends.glb', 0., 'BridgeOfNations', 'bridge-model/build_bridge.py')      # for the public archive, whose peninsula model still carries the end lamps
    m = Mesh(MATS); build(m); r = write_glb(m, R0 / 'out/bridge.glb', 0., 'BridgeOfNations', 'bridge-model/build_bridge.py'); print(r)
    land = [(END_N, VE), (-1552, VE), (-1541, VW), (-1622, VW), (-1684, 16)]; st = [F.to_world(0, 0), F.to_world(100, 0)]; W = lambda q: [[round(x, 2) for x in F.to_world(*p)] for p in q]      # noqa: E731
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': F.O[0], 'origin_n': F.O[1], 'origin_note': "the Trail's frame: u 0, v 0, y 0 = the city datum's zero", 'rotation_ccw_deg': round(90 - 168.73, 2), 'glb_axes': 'GLB +X = u (south along the bridge), +Y up, +Z = v (west). Metres.',
               'grade_ft': 0., 'grade_note': 'heights in the GLB are elevations (Sanborn: deck 30, lake 18)', 'plan_source': 'Sanborn June 1905 sheet 2 and peninsula inset; arcade from MCL JWpic-000171', 'outline_2913': W(outline()), 'open_below_2913': [W(outline())]}, open(R0 / 'out/placement.json', 'w'), indent=1)

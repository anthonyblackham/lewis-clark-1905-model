"""Majestic Range exhibit (expo feature 79, ground plan no. 120), Majestic Mfg. Co., St. Louis. Plan: June 1905 Sanborn ("plaster & staff", one storey).
Measured from UO PH037 b216 00008 (south-west), MCL JWpic-000109 and Sights and Scenes p. 58 (behind the Y.W.C.A.).
Frame (feet): x = plan u (north), y up from the floor, z = plan v (east).     python scripts/build_majestic.py [--fast]"""
import json, math, sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts'), str(ROOT.parent / 'scripts'), str(ROOT.parent / 'trail-model/scripts')]
import plan, kit as K  # noqa: E402
from mesh import Mesh, write_glb  # noqa: E402
from detail import Wall, review_ground  # noqa: E402
FLOOR = 84.0                                                # city datum
W, D = plan.W, plan.D
SGN, BAY, PEAK, PIER, CAP = 16.8, 19.0, 25.6, 19.3, 21.1    # parapet over the signs, over the middle bays, gable crest, pier shoulder, ball cap
M0, HW, POLE = 11.3, 10.4, 33.0                             # moulding under the sign panels; the curved gables' half width; flagstaff tops
P0, P1 = 1.1, 21.3                                         # pier centres from the corner
MATS = {'staff': ([.92, .90, .84, 1], .9), 'trim': ([.96, .94, .88, 1], .85), 'inner': ([.38, .32, .26, 1], .95), 'letter': ([.62, .50, .30, 1], .8), 'shade': ([.42, .33, .22, 1], .8), 'glass': ([.13, .15, .16, 1], .25), 'dark': ([.09, .08, .07, 1], .9), 'roof': ([.24, .22, .20, 1], 1.),
        'board': ([.52, .44, .33, 1], .95), 'leaf': ([.30, .40, .22, 1], 1.), 'leaf2': ([.42, .50, .30, 1], 1.), 'pole': ([.93, .92, .87, 1], .7), 'red': ([.66, .17, .16, 1], .9), 'blue': ([.14, .19, .38, 1], .9), 'door': ([.34, .23, .15, 1], .7), 'iron': ([.35, .34, .33, 1], .6), 'inside': ([.70, .62, .50, 1], .95)}
GR = {'s': -2.0, 'w': -4.6, 'n': -6.2, 'e': -5.0}


def crown(c): return [(c + HW * math.cos(math.pi * i / 28), BAY + (PEAK - BAY) * math.sin(math.pi * i / 28)) for i in range(29)]


def wall(m, w, ln, sign, k, dirn, openings=True, door=False):
    """One side: end piers, sign panels (long sides), and the middle bay with its curved gable, planted hood and arched openings."""
    c = ln / 2; a, b = (P1, ln - P1) if sign else (P0, ln - P0); body = Polygon([(0, 0), (ln, 0), (ln, SGN), (0, SGN)])
    if sign: body = unary_union([body, K.rect(a, b, 0, BAY)])
    else: body = K.rect(0, ln, 0, BAY)
    body = unary_union([body, Polygon(crown(c))]); holes = []; R, SP, st = (2.0, 5.4, 6.4) if sign else (2.75, 4.75, 11.6); pc = [c - st, c, c + st]      # west: three close windows seen through the Y.W.C.A. porch
    if openings:
        for i, s in enumerate(pc): holes.append(K.arch(s, R, 0 if door and i == 1 else 2.6, SP))
        if sign:
            for s0 in (0, ln): holes += [K.rect(abs(s0 - x) - 2, abs(s0 - x) + 2, 1.95, 7.4) for x in (7.55, 12.5, 17.45)]
    K.panel(w, 'staff', body, holes, thick=.7, reveal='trim', back='inner'); w.box('board', 0, ln, GR[k] - 2, 0, -.6, -.05)
    if openings:
        for i, s in enumerate(pc):
            if door and i == 1:
                for q in (-1, 1): w.box('door', s + q * 2.75, s + q * 2.6, 0, 4.6, -3.2, -.6)
                continue
            w.box('dark', s - R, s + R, 2.6, SP + R, -.66, -.62)
            for x in np.arange(-R - 5.2, R, .8):                 # diagonal lattice
                for q in (1, -1):
                    p = [(t, 2.6 + (t - x if q > 0 else x + 2 * R + 5.2 - R - t)) for t in np.linspace(-R, R, 9)]; p = [(t, y) for t, y in p if 2.6 <= y <= SP + math.sqrt(max(0, R * R - t * t))]
                    if len(p) > 1: (t0, y0), (t1, y1) = p[0], p[-1]; w.face('trim', [(s + t0, y0 - .06), (s + t1, y1 - .06), (s + t1, y1 + .06), (s + t0, y0 + .06)], -.56)
            w.box('trim', s - R - .45, s + R + .45, 2.3, 2.6, 0, .35)
        for i, s in enumerate(pc): K.ring(w, 'trim', s, R, SP, 0, .22, wd=.4, a0=-18, a1=198)
        if sign:
            for s0 in (0, ln):
                for x in (7.55, 12.5, 17.45):
                    s = abs(s0 - x); w.box('glass', s - 2, s + 2, 1.95, 7.4, -.5, -.42)
                    for j in (1, 2): w.box('trim', s - 2 + 4 * j / 3 - .06, s - 2 + 4 * j / 3 + .06, 1.95, 7.4, -.42, -.3)
                    for j in (1, 2, 3): w.box('trim', s - 2, s + 2, 1.95 + 5.45 * j / 4 - .06, 1.95 + 5.45 * j / 4 + .06, -.42, -.3)
                    w.box('trim', s - 2.15, s + 2.15, 7.4, 7.55, 0, .12)
                s = abs(s0 - 12.5); w.box('trim', s - 7.9, s + 7.9, 1.55, 1.8, 0, .3)
    if sign:                                                # MAJESTIC RANGES. on both sign panels
        for s0 in (0, ln):
            q = sorted((abs(s0 - P0 - 1.2), abs(s0 - P1 + 1.2))); mid = sum(q) / 2
            w.box('trim', *q, SGN - .35, SGN + .1, -.8, .28); w.box('trim', *q, M0, M0 + .25, 0, .45); w.box('trim', *q, M0 - .35, M0, 0, .28)
            if openings:
                for t, y, wd in (('MAJESTIC', 14.95, 11.2), ('RANGES.', 12.85, 9.6)):
                    K.line(w, t, mid - dirn * .1, y - .09, 1.5, .03, 'shade', wide=wd, dirn=dirn, face='serif'); K.line(w, t, mid, y, 1.5, .07, 'letter', wide=wd, dirn=dirn, face='serif')
    # the gable: a lip along its curve, a crest for the staff, the framed panel and its bracket
    cr = crown(c)
    for p, q in zip(cr, cr[1:]):
        f = lambda v, e: (c + (v[0] - c) * (1 + e / HW), v[1] + e * (v[1] - BAY) / (PEAK - BAY)); w.solid('trim', [f(p, -.05), f(p, .32), f(q, .32), f(q, -.05)], -.95, .25)      # noqa: E731
    for q in ((a + 1.2, c - HW), (c + HW, b - 1.2)): w.box('trim', *q, BAY - .3, BAY + .1, -.8, .28)
    K.lathe(m, 'trim', w.P(c, 0, -.35)[::2], [(1.7, PEAK + .2), (1.1, PEAK + .75), (.5, PEAK + 1.1), (.22, PEAK + 1.9), (0, PEAK + 1.9)], 12)
    m.cyl('pole', w.P(c, PEAK + 1, -.35), w.P(c, PEAK + 13.5, -.35), .16, seg=7, cap=None)
    if openings:
        w.box('trim', c - 1.95, c + 1.95, 18.4, 23.2, 0, .3); w.box('iron', c - 1.6, c + 1.6, 18.75, 22.85, .3, .34); w.solid('staff', [(c + .75 * math.cos(t) - .1, 20.7 + 1.6 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]], .34, .5)
        w.solid('trim', [(c - 1.5, 18.4), (c - .9, 16.9), (c, 16.2), (c + .9, 16.9), (c + 1.5, 18.4)], 0, .7)
    if openings:                                            # hood on posts, planted along its top
        h0, h1 = c - 15.4 if not sign else a + 1.6, c + 15.4 if not sign else b - 1.6; dp = 4.0 if door else 2.2
        w.box('trim', h0, h1, 9.9, 10.6, 0, dp); w.box('trim', h0 - .25, h1 + .25, 10.6, 11.0, 0, dp + .25); w.box('staff', h0 - .4, h1 + .4, 11.0, 11.35, 0, dp + .4); rng = np.random.default_rng(len(k) + int(ln))
        for s in np.arange(h0 + .3, h1 - .2, .42):
            for _ in range(3):
                x, r, y, o = s + rng.uniform(-.2, .2), rng.uniform(.28, .5), 11.4 + rng.uniform(.1, 1.7), rng.uniform(.3, dp - .3); A = rng.uniform(0, 6.3); f = [w.P(x + r * math.cos(A + j * 2.09), y + r * math.sin(A + j * 2.09) * .9, o + rng.uniform(-.35, .35)) for j in range(3)]; m.poly('leaf' if rng.random() < .65 else 'leaf2', f, two_sided=True)
        if door:
            for s in (h0 + .5, c - 5.8, c + 5.8, h1 - .5):
                w.box('trim', s - .32, s + .32, GR[k] - .5, 9.9, dp - .8, dp - .16); w.box('trim', s - .5, s + .5, GR[k] - .5, .4, dp - .98, dp + .02)
                for g in (-1, 1): w.solid('trim', [(s + g * .3, 8.4), (s + g * 1.5, 9.9), (s + g * .3, 9.9)], dp - .6, dp - .36)
            w.box('inside', h0, h1, -.35, 0, 0, dp); w.box('board', h0, h1, GR[k] - 1, -.35, 0, dp - .1)
            for i in range(3): w.box('trim', c - 4.5, c + 4.5, -.55 * (i + 1) - .5, -.55 * (i + 1), dp - .1, dp + 1.05 * (i + 1))
            for s0, s1 in ((h0 + .8, c - 6.1), (c + 6.1, h1 - .8)): K.rail(w, s0, s1, 0, 2.7, dp - .48)


def piers(m):
    for x, z in {(x, z) for x in (P0, P1, W - P1, W - P0) for z in (P0, D - P0)} | {(x, z) for x in (P0, W - P0) for z in (P0, D - P0)}:
        r = 1.25; m.box('staff', x - r, x + r, -7, PIER - .5, z - r, z + r); m.box('trim', x - r - .3, x + r + .3, PIER - .5, PIER, z - r - .3, z + r + .3); m.box('trim', x - r - .12, x + r + .12, 0, .6, z - r - .12, z + r + .12)
        K.lathe(m, 'trim', (x, z), [(1.5, PIER), (1.55, PIER + .35), (1.2, PIER + .95), (.62, PIER + 1.35), (.42, CAP - .2), (.62, CAP + .15), (.62, CAP + .4), (0, CAP + .5)], 14)
        fl = (x, z) in ((P1, P0), (P0, P0)); K.pole(m, (x, z), CAP, POLE, flag=fl, mat='pole', L=6.)


def build():
    m = Mesh(MATS)
    wall(m, Wall(m, 'z', 0, -1), W, True, 'w', -1); wall(m, Wall(m, 'x', 0, -1), D, False, 's', 1, door=True); wall(m, Wall(m, 'z', D, 1), W, True, 'e', 1, openings=False); wall(m, Wall(m, 'x', W, 1), D, False, 'n', -1, openings=False)
    piers(m); m.box('roof', .7, W - .7, 13.2, 13.5, .7, D - .7); m.box('inside', .6, W - .6, -.3, 0, .6, D - .6); m.poly('inside', [(.7, 13.1, .7), (W - .7, 13.1, .7), (W - .7, 13.1, D - .7), (.7, 13.1, D - .7)])
    m.cyl('iron', (22, 13.4, 33), (22, 23.6, 33), .75, seg=14, cap='iron'); K.lathe(m, 'iron', (22, 33), [(.75, 23.3), (1.05, 23.7), (1.05, 24.1), (.8, 24.3), (0, 24.3)], 14)
    for i, (x, z) in enumerate([(12, 20), (22, 20), (32, 20), (44, 20), (56, 20)]):      # steel ranges on show (assumed; the catalogue lists steel ranges)
        m.box('iron', x - 2.2, x + 2.2, .5, 2.9, z - 1.2, z + 1.2); m.box('dark', x - 2.3, x + 2.3, 2.9, 3.05, z - 1.3, z + 1.3); m.box('iron', x - 2.2, x + 2.2, 3.05, 5.2, z + .95, z + 1.15); m.box('dark', x - 2.2, x + 2.2, 4.6, 5.2, z + .3, z + 1.15); m.cyl('dark', (x, 5.2, z + .8), (x, 13.1, z + .8), .27, seg=8, cap=None)
        for a in (-2, 1.8):
            for b in (-1, .85): m.box('trim', x + a, x + a + .2, 0, .5, z + b, z + b + .2)
        for a in (-1.2, .8): m.box('dark', x + a - .75, x + a + .75, 1., 2.4, z - 1.26, z - 1.2)
    m.parts = {k: v for k, v in m.parts.items() if v[0]}; return m


SPOTS = [(-22, -10, 81.6), (-22, 20, 81.7), (-22, 48, 81.6), (-9, -6, 81.8), (-9, 10, 82.0), (-9, 20, 82.0), (-9, 30, 82.0), (-9, 47, 81.6), (0, -5, 81.7), (15, -5, 81.2), (30, -5, 80.3), (45, -5, 79.4), (60, -5, 78.7), (78, -5, 77.4), (0, 45, 81.4), (15, 45, 81.0), (30, 45, 80.3), (45, 45, 79.4), (60, 45, 78.6), (78, 45, 76.8), (78, 20, 77.2), (20, 20, 80.8), (50, 20, 79.0)]


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out/majestic.glb', 0., 'majestic', 'majestic-model/build_majestic.py'))
    w = lambda *p: [round(c, 2) for c in plan.to_world(*p)]      # noqa: E731
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1], 'origin_note': 'GLB origin = plan (u 0, v 0): the south-west corner, at the floor',
               'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2), 'glb_axes': 'GLB +X = plan u (north), +Y up, +Z = plan v (east). Metres.', 'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'spot_surfaces_2913': [{'ring': [w(*p) for p in ((-22, -10), (-22, 48), (78, 48), (78, -6), (0, -6))], 'spots': [w(u, v) + [z] for u, v, z in SPOTS], 'pins': [], 'feather_ft': 12}], 'grade_order': 4, 'grade_ft': FLOOR,
               'grade_note': "floor (city datum): the wall's foot in Sights and Scenes p. 58 and UO PH037 00008, about 1 ft either way", 'heights_ft_above_grade': {'sign_parapet': SGN, 'gable_crest': PEAK, 'flagstaffs': POLE}, 'plan_source': 'Sanborn June 1905 sheet 1 (scripts/plan.py); feature 79'}, open(ROOT / 'out/placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        review_ground(m, plan, FLOOR, ROOT / 'out/placement.json', (-110, 160), (-120, 130)); write_glb(m, ROOT / 'out/majestic_review.glb', 0., 'majestic', 'majestic-model/build_majestic.py')


if __name__ == '__main__': main()

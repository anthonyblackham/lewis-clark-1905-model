"""Forestry and Irrigation Building (feature 341, ground plan 150), behind the Government Building's east colonnade. -> out/irrigation.glb
Plan: the Sanborn outline (99.0 x 61.0). Heights, bays and openings: Sights and Scenes p. 29, camera solved on the outline's corners from the
south (reprojects within about 10 px of 2,296). The photo shows the south-west and south-east sides; the other two are mirrored: assumed."""
import sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R.parent / 'small-buildings-model/scripts'))
from kit import *  # noqa: E402,F403
O = (7635400., 693200.); FLOOR = 26.7
WALL, EAVE, RIDGE, OUT, PLINTH = 24.4, 25.7, 41.4, 4.86, 5.5
MATS = {'staff': ([.93, .91, .85, 1], .95), 'trim': ([.96, .95, .91, 1], .9), 'roof': ([.66, .24, .14, 1], .8), 'rib': ([.52, .18, .11, 1], .85), 'soffit': ([.24, .19, .15, 1], 1.), 'glass': ([.20, .24, .27, 1], .4), 'sash': ([.30, .27, .23, 1], .9),
        'door': ([.25, .17, .12, 1], .9), 'stone': ([.70, .68, .63, 1], 1.)}


def side(f, half, wins, dw, ow, meds, ww):
    f.box('staff', -half, half, -2.5, .9, 0, .55); f.box('trim', -half, half, PLINTH - .25, PLINTH + .15, 0, .22)
    for u in wins: f.window(u, 6.4, 14.8, ww, 4 if ww > 6 else 3, 5, 'sash', bar=.14, cas=.2); f.window(u, 16.3, 23.3, ww, 4 if ww > 6 else 3, 4, 'sash', bar=.14, cas=.2)
    f.disc('glass', 0, 20.2, 1.45, 2.3, .06); f.ringd('trim', 0, 20.2, 1.4, 2.35, 1.4, 0, .4); f.box('sash', -.07, .07, 18, 22.4, .06, .14); f.box('sash', -1.4, 1.4, 20.13, 20.27, .06, .14)
    for u in meds: f.ringd('trim', u, 19.9, .85, 1.65, 1.05, 0, .3, 16)
    f.door(0, .5, 12.4, dw, 'trim', cas=.9); f.box('trim', -dw / 2 - 2.6, dw / 2 + 2.6, 14.9, 16.3, 0, 2.1); f.box('trim', -dw / 2 - 1.7, dw / 2 + 1.7, 13.4, 14.9, 0, .9)
    f.box('door', -.08, .08, .5, 12.4, .06, .2); f.box('stone', -dw / 2 - 1.5, dw / 2 + 1.5, -2, .5, 0, 3.6)


def main():
    m = Mesh(MATS); c, br, L, D = rect(341); Q = At(O, c[0], c[1], br, FLOOR); a, b = L / 2, D / 2; print('plan', c.round(1), round(br, 1), round(L, 1), round(D, 1), 'ground', [round(Q.gnd(s, t), 1) for s in (-a, a) for t in (-b, b)])
    for t in (-1, 1):
        f = Face(m, Q, 't', t * b, t); f.face('staff', [(-a, -2.5), (a, -2.5), (a, WALL), (-a, WALL)]); side(f, a + .5, (-38, -25, -12, 12, 25, 38), 8, 3, (-44.6, -31.5, -18.5, -6, 6, 18.5, 31.5, 44.6), 5.4)
        f = Face(m, Q, 's', t * a, t); f.face('staff', [(-b, -2.5), (b, -2.5), (b, WALL), (-b, WALL)]); side(f, b + .5, (-17, 17), 10, 3, (-24, -10, 10, 24), 6.7)
    hip(m, 'roof', Q, L, D, OUT, EAVE, RIDGE - EAVE, 'soffit', .45); slab(m, 'soffit', Q, -a - .3, a + .3, -b - .3, b + .3, WALL - .05, WALL + .5)
    k = (RIDGE - EAVE) / (b + OUT)                                                       # brackets under the eaves, tile ribs above
    for i in range(23):
        s = -a + (i + .5) * L / 23
        for t in (-1, 1): beam(m, 'soffit', Q, (s, t * b, WALL + .6), (s, t * (b + OUT - .5), WALL + .75), .5, .9)
    for i in range(14):
        t = -b + (i + .5) * D / 14
        for s in (-1, 1): beam(m, 'soffit', Q, (s * a, t, WALL + .6), (s * (a + OUT - .5), t, WALL + .75), .5, .9)
    A, B, r = a + OUT, b + OUT, a - b
    for sx in (-1, 1):
        for sy in (-1, 1): beam(m, 'rib', Q, (sx * A, sy * B, EAVE + .1), (sx * r, 0, RIDGE + .1), .6, .4)
    beam(m, 'rib', Q, (-r, 0, RIDGE + .15), (r, 0, RIDGE + .15), .7, .5)
    for i in range(1, int(2 * A / 1.6)):
        s = -A + i * 1.6; e = min(B, A - abs(s))
        for sy in (-1, 1): beam(m, 'rib', Q, (s, sy * B, EAVE + .06), (s, sy * (B - e), EAVE + .06 + k * e), .16, .12)
    for i in range(1, int(2 * B / 1.6)):
        t = -B + i * 1.6; e = B - abs(t)
        for sx in (-1, 1): beam(m, 'rib', Q, (sx * A, t, EAVE + .06), (sx * (A - e), t, EAVE + .06 + k * e), .16, .12)
    print(write_glb(m, R / 'out/irrigation.glb', 0., 'irrigation', 'irrigation-model/build_irrigation.py')); place(R / 'out/placement.json', O, {'heights_ft_above_floor': {'wall': WALL, 'eave': EAVE, 'ridge': RIDGE}, 'floor_ft': FLOOR})


if __name__ == '__main__': main()

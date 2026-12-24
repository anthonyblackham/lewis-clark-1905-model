"""A camel for the Streets of Cairo: the one the viewer walks round the inner court. Whimsy, but not invention: the concession kept dromedaries,
and "Camel Parade, Streets of Cairo" (LoC stereograph 2022653981) shows them there, dark-coated, under patterned saddle cloths. No rider.
    python build_camel.py            out/camel.glb and out/placement.json
Feet; x forward, y up, z to its right. Every part that moves is its own set of materials, <part>_<colour>, drawn about its own joint, so the
viewer can turn it (rigWalk in scripts/viewer_template.html): body, neck, tail, u0-u3 (upper legs) and l0-l3 (lower legs)."""
import sys, json, math
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(H.parent / 'building-kit'), str(H.parent / 'trail-model/scripts')]
from mesh import Mesh, write_glb
import frame as F

COL = dict(fur=(.40, .28, .17), wool=(.25, .165, .10), dark=(.07, .055, .05), rug=(.52, .11, .09), gold=(.80, .60, .22), blue=(.13, .22, .38))
PARTS = ['body', 'neck', 'tail'] + [f'{a}{i}' for a in 'ul' for i in range(4)]
m = Mesh({f'{p}_{k}': ([*v, 1.], .92) for p in PARTS for k, v in COL.items()})


def loft(mat, sec, seg=14, arc=(0., 360.), out=0.):
    """A skin over ovals: sec = (x, y, z, half width across, half height along the bend)."""
    s = np.array(sec, float); C = s[:, :3]; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    a = np.radians(np.linspace(*arc, seg + 1)); side = np.array([0, 0, 1.]); P = []
    for c, t, w, h in zip(C, T, s[:, 3], s[:, 4]):
        up = np.cross(side, t); up /= np.linalg.norm(up); P.append([c + side * math.sin(q) * (w + out) + up * math.cos(q) * (h + out) for q in a])
    P = np.array(P); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
    if arc[1] - arc[0] >= 360: dv[:, 0] = dv[:, -1] = P[:, 1] - P[:, -2]
    N = np.cross(du, dv); flip = np.sign(np.sum(N * (P - C[:, None]), axis=2).sum()); N *= flip; N /= np.linalg.norm(N, axis=2)[:, :, None] + 1e-9
    k = seg + 1; I = []
    for i in range(len(P) - 1):
        for j in range(seg):
            q = i * k + j; tri = [q, q + k, q + 1, q + 1, q + k, q + k + 1]; I += tri if flip > 0 else [tri[0], tri[2], tri[1], tri[3], tri[5], tri[4]]
    m.add(mat, P.reshape(-1, 3), N.reshape(-1, 3), I)


# the barrel, deep at the chest and tucked up behind, and the one hump
B = [(-2.75, 4.95, 0, .05, .08), (-2.6, 4.95, 0, .5, .62), (-2.1, 5.0, 0, .86, 1.0), (-1.2, 4.95, 0, 1.08, 1.18), (-.2, 4.85, 0, 1.22, 1.32), (.9, 4.75, 0, 1.2, 1.4),
     (1.8, 4.75, 0, 1.0, 1.32), (2.4, 4.8, 0, .72, 1.0), (2.75, 4.85, 0, .4, .6), (2.9, 4.85, 0, .05, .08)]
loft('body_fur', B)
HUMP = [(-1.75, 5.7, 0, .1, .1), (-1.35, 5.85, 0, .62, .62), (-.8, 6.05, 0, .84, 1.0), (-.2, 6.15, 0, .9, 1.22), (.4, 6.05, 0, .82, 1.05), (.95, 5.85, 0, .6, .66), (1.35, 5.7, 0, .1, .1)]
loft('body_wool', HUMP)
RUG = [(x, y - .25, 0, w * 1.42, h * 1.18 + .25) for x, y, _, w, h in HUMP[1:-1]]                                      # the saddle cloth and its bands
loft('body_rug', RUG, 18, (-108, 108), .04)
for i, (mt, a) in enumerate((('gold', -100), ('blue', -78), ('gold', -56), ('gold', 56), ('blue', 78), ('gold', 100))): loft('body_' + mt, RUG, 2, (a - 4, a + 4), .08)
for x, r in ((-1.05, .3), (.62, .3)): loft('body_wool', [(x + d, 7.2 if x < 0 else 7.0, 0, .72, q) for d, q in ((-.3, .03), (-.18, .2), (0, r), (.18, .2), (.3, .03))], 10)     # the pad's two rolls
for s in (-1, 1):
    for x in np.linspace(-1.2, .8, 9): m.cyl('body_gold', (x, 5.18, s * 1.27), (x, 4.75, s * 1.29), .05, seg=5, cap='body_gold')                      # fringe

# neck and head about the neck's root (2.45, 4.9)
NK = [(-.2, .1, 0, .55, .85), (.45, -.12, 0, .48, .66), (1.1, .0, 0, .40, .52), (1.65, .45, 0, .34, .43), (2.0, 1.1, 0, .30, .37), (2.18, 1.8, 0, .28, .33), (2.25, 2.35, 0, .27, .30), (2.28, 2.6, 0, .1, .1)]
loft('neck_fur', NK); loft('neck_wool', [(x + .02, y - .05, 0, w * .8, h * 1.12) for x, y, _, w, h in NK[1:-2]], 8, (110, 250), .06)                       # the throat's long hair
loft('neck_fur', [(1.85, 2.5, 0, .05, .05), (1.95, 2.52, 0, .28, .3), (2.3, 2.52, 0, .36, .4), (2.75, 2.4, 0, .3, .33), (3.15, 2.24, 0, .24, .25), (3.45, 2.12, 0, .24, .24), (3.62, 2.06, 0, .15, .15), (3.67, 2.05, 0, .03, .03)], 12)
loft('neck_rug', [(3.0, 2.3, 0, .27, .29), (3.1, 2.26, 0, .27, .28)], 12, out=.03); loft('neck_rug', [(2.2, 2.5, 0, .37, .41), (2.3, 2.5, 0, .37, .41)], 12, out=.03)     # halter
for s in (-1, 1):
    m.cyl('neck_dark', (2.62, 2.58, s * .27), (2.62, 2.58, s * .33), .06, seg=8, cap='neck_dark'); m.cyl('neck_dark', (3.55, 2.16, s * .1), (3.6, 2.16, s * .17), .035, seg=6, cap='neck_dark')
    loft('neck_wool', [(1.98, 2.76, s * .24, .05, .06), (1.95, 2.95, s * .29, .09, .06), (1.9, 3.1, s * .31, .02, .02)], 6)                          # ears
loft('tail_fur', [(0, 0, 0, .1, .1), (-.18, -.4, 0, .07, .07), (-.24, -1.1, 0, .05, .05), (-.25, -1.6, 0, .05, .05)], 6); loft('tail_wool', [(-.25, -1.45, 0, .06, .06), (-.26, -1.8, 0, .13, .13), (-.25, -2.25, 0, .02, .02)], 6)

UP, KNEE = 4.45, 2.2
for i in range(4):               # 0, 1 = right and left fore; 2, 3 = right and left hind
    hind = i > 1
    loft(f'u{i}_fur', [(0, .45, 0, .2, .3), (0, .1, 0, .38, .62 if hind else .5), (-.02, -.7, 0, .33, .5 if hind else .38), (0, -1.5, 0, .22, .26), (0, KNEE - UP + .05, 0, .2, .23), (0, KNEE - UP - .12, 0, .1, .1)], 10)
    loft(f'l{i}_wool', [(.02, .22, 0, .12, .14), (.02, .02, 0, .22, .25), (0, -.25, 0, .17, .18)], 10)
    loft(f'l{i}_fur', [(0, -.1, 0, .17, .19), (0, -.9, 0, .13, .15), (0, -1.65, 0, .14, .16), (.03, -1.95, 0, .2, .2)], 10)
    m.cyl(f'l{i}_wool', (.1, -KNEE + .26, 0), (.1, -KNEE, 0), .36, seg=12, cap=f'l{i}_wool')
t, b = write_glb(m, H / 'out/camel.glb', 0, 'camel', 'camel-model/scripts/build_camel.py'); print('camel', t, 'triangles', b, 'bytes')

# its round of the inner court, on the boards (u, v of the Trail's frame): between the theatre and restaurant on the north and the bazaar on the south
RING = [(-31, -88), (-22, -96), (-19, -120), (-20, -150), (-22, -178), (-30, -194), (-40, -190), (-44, -170), (-45, -145), (-44, -118), (-41, -96)]
DECK = 30.
ft = .3048
(H / 'out/placement.json').write_text(json.dumps(dict(crs='EPSG:2913 (NAD83(HARN) / Oregon North, ft)', path_2913=[[round(c, 2) for c in F.to_world(*p)] for p in RING], deck_ft=DECK,
    pivots_m={k: [round(c * ft, 4) for c in v] for k, v in dict(body=(0, 0, 0), neck=(2.45, 4.9, 0), tail=(-2.68, 5.2, 0), **{f'u{i}': (1.75 if i < 2 else -1.85, UP, .68 if i % 2 == 0 else -.68) for i in range(4)}, l=(0, KNEE - UP, 0)).items()},
    speed_m_s=.9, note='The camels are in LoC stereograph 2022653981; this one\'s round, pace and colours are made up'), indent=1))

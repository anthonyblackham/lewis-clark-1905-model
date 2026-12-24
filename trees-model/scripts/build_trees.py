"""The fair's trees as one light GLB: reads data/trees_1905.csv (made by plant.py), writes out/trees.glb + placement.json.
Kinds: fir, cedar, snag (tall ragged conifer), oldfir, young / broad / old (broadleaf), birch, shrub, clip (clipped conifer), cone, palm."""
import csv, json, math, sys  # noqa: E401
from pathlib import Path
import numpy as np
LC = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(LC / 'building-kit'))
from mesh import Mesh, write_glb  # noqa: E402
E0, N0, G0 = 7636400., 689800., 0.
MATS = {'bark': ([.20, .15, .11, 1], 1.), 'pale': ([.55, .53, .47, 1], 1.), 'needle': ([.030, .058, .030, 1], 1.), 'needle2': ([.048, .085, .042, 1], 1.), 'cedar': ([.075, .12, .048, 1], 1.),
        'leaf': ([.070, .120, .038, 1], 1.), 'leaf2': ([.105, .165, .055, 1], 1.), 'light': ([.17, .235, .095, 1], 1.), 'bush': ([.055, .095, .033, 1], 1.), 'palm': ([.20, .28, .14, 1], 1.)}


def quads(m, mat, Q, N):
    """k four-point cards, seen from both sides, all lit by N (so a crown shades as one mass)."""
    Q = np.asarray(Q, float); k = len(Q)
    if not k: return
    b = np.arange(k)[:, None] * 4; f = np.array([0, 1, 2, 0, 2, 3, 0, 2, 1, 0, 3, 2]); N = N / np.linalg.norm(N, axis=1, keepdims=True); m.add(mat, Q.reshape(-1, 3), np.repeat(N, 4, 0), (b + f).ravel())


def trunk(m, mat, a, b, r0, r1, seg=6):
    a, b = np.asarray(a, float), np.asarray(b, float); t = np.arange(seg) * 2 * math.pi / seg; c = np.stack([np.cos(t), 0 * t, np.sin(t)], 1); i = np.arange(seg); j = (i + 1) % seg
    m.add(mat, np.vstack([a + c * r0, b + c * r1]), np.vstack([c, c]), np.stack([i, i + seg, j + seg, i, j + seg, j], 1).ravel())


def conifer(m, p, h, r, g, mats, bare=.08, droop=.32, full=1., gap=0., power=.9):
    """Whorls of drooping boughs round a tapering stem."""
    trunk(m, 'bark', p - [0, 1.2, 0], p + [0, h * .96, 0], .014 * h + .12, .05); n = int(np.clip(6 + h * .42, 9, 44)); Q, N, w = [], [], []
    for i in range(n):
        u = i / (n - 1); y = h * (bare + (1 - bare) * u) ; R = r * ((1 - u) ** power * .96 + .04) * g.uniform(.86, 1.1); k = int(np.clip(5 + R * .8, 6, 12) * full)
        for a in np.linspace(0, 2 * math.pi, k, endpoint=False) + g.uniform(0, 6):
            if g.random() < gap: continue
            L = R * g.uniform(.72, 1.12); d = np.array([math.cos(a), 0, math.sin(a)]); s = np.array([-d[2], 0, d[0]]); wd = max(L * g.uniform(.3, .5), .25); q = p + [0, y + g.uniform(-.5, .5) * h * (1 - bare) / n, 0]; dy = -L * droop
            Q.append([q, q + d * L * .62 + s * wd + [0, dy * .45, 0], q + d * L + [0, dy, 0], q + d * L * .62 - s * wd + [0, dy * .45, 0]]); N.append(d * .8 + [0, .75, 0]); w.append(g.random())
    top = p + [0, h, 0]; e = h * .05 + .3
    for a in (0, 1.05, 2.1): s = np.array([math.cos(a), 0, math.sin(a)]) * e * .28; Q.append([top + [0, .2, 0], top - [0, e * 1.4, 0] + s, top - [0, e * 1.6, 0], top - [0, e * 1.4, 0] - s]); N.append(np.array([0, 1., 0])); w.append(0)
    Q, N, w = np.array(Q), np.array(N), np.array(w); quads(m, mats[0], Q[w < .6], N[w < .6]); quads(m, mats[1], Q[w >= .6], N[w >= .6])


def crown(m, c, R, H, g, n, mats, size):
    """Leaf clumps through an ellipsoid of a few lobes."""
    lob = np.array([[g.normal() * R * .38, g.uniform(-.5, .5) * H, g.normal() * R * .38] for _ in range(7)]); v = g.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1, keepdims=True); q = lob[np.arange(n) % 7] + v * (g.uniform(.45, 1, (n, 1)) ** .5) * [R * .58, H * .52, R * .58]
    k = np.maximum(np.sqrt((q[:, 0] ** 2 + q[:, 2] ** 2) / R ** 2 + q[:, 1] ** 2 / H ** 2), 1); q /= k[:, None]; a = g.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, g.normal(size=(n, 3))); b /= np.linalg.norm(b, axis=1, keepdims=True); s = size * g.uniform(.7, 1.3, (n, 1)); P = c + q
    Q = np.stack([P - a * s, P - b * s * .75, P + a * s, P + b * s * .75], 1); N = q / [R, H, R] + v * .35 + [0, .45, 0]; w = g.random(n)
    quads(m, mats[0], Q[w < .6], N[w < .6]); quads(m, mats[1], Q[w >= .6], N[w >= .6])


def broad(m, p, h, r, g, mats, stems=1, clear=.28, n=None, bark='bark'):
    H = h * (1 - clear) / 2; c = p + [0, h - H, 0]
    for i in range(stems):
        d = g.normal(size=2) * r * (.32 if stems > 1 else .08); trunk(m, bark, p + [d[0] * .2, -1.2, d[1] * .2], p + [d[0], h * .82, d[1]], (.013 * h + .07) / math.sqrt(stems), .06)
    crown(m, c, r, H, g, n or int(np.clip(110 + r * h * 1.1, 160, 900)), mats, np.clip(.42 + .035 * r + .006 * h, .45, 1.25))


def tree(m, t, g):
    p = np.array([float(t['e']) - E0, float(t['z']) - G0, -(float(t['n']) - N0)]); h, r, k = float(t['h']), float(t['r']), t['kind']; ND, LF = ('needle', 'needle2'), ('leaf', 'leaf2')
    if k == 'fir': conifer(m, p, h, r, g, ND, .05 if h < 40 else .16, power=.95 if h < 40 else .75, gap=0 if h < 40 else .08)
    elif k == 'cedar': conifer(m, p, h, r, g, ('cedar', 'needle2'), .05, .55, 1.15)
    elif k == 'snag': conifer(m, p, h, r * .8, g, ND, .3, .12, .75, .35, .45)
    elif k == 'oldfir': conifer(m, p, h, r, g, ND, .22, .3, 1.5, 0, .5)
    elif k in ('clip', 'cone'):
        conifer(m, p, h, r * 1.05, g, ND, .02, .5, 1.7, 0, .55 if k == 'clip' else .8)
    elif k == 'birch': broad(m, p, h, r, g, ('light', 'leaf2'), 1, .3, 150, 'pale')
    elif k == 'shrub': crown(m, p + [0, h * .46, 0], r, h * .52, g, int(np.clip(50 + r * h * 1.6, 70, 260)), ('bush', 'leaf'), .42)
    elif k == 'old': broad(m, p, h, r, g, LF, 4 if h < 30 else 1, .2)
    elif k == 'palm':
        for a in g.uniform(0, 6.3, 20): e = g.uniform(.1, 1.3); d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); s = np.array([-math.sin(a), 0, math.cos(a)]) * .22; q = p + [0, h * .25, 0]; quads(m, 'palm', [[q - s * .5, q + d * r * .6 - s, q + d * r - [0, r * .1, 0], q + d * r * .6 + s]], np.array([d + [0, .6, 0]]))
        trunk(m, 'bark', p - [0, .5, 0], p + [0, h * .3, 0], .3, .35)
    else: broad(m, p, h, r, g, LF if g.random() < .7 else ('leaf2', 'light'), 1 if g.random() < .75 else 3, .12 if k == 'young' else .2)


def main():
    T = list(csv.DictReader(open(LC / 'trees-model/data/trees_1905.csv', encoding='utf8'))); m = Mesh(MATS)
    for i, t in enumerate(T): tree(m, t, np.random.default_rng(1000 + i))
    out = LC / 'trees-model/out'; out.mkdir(exist_ok=True); n = write_glb(m, out / 'trees.glb', 0., 'Trees1905', 'lewis-clark-1905/trees-model/scripts/build_trees.py'); from collections import Counter
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': E0, 'origin_n': N0, 'origin_note': 'round point', 'rotation_ccw_deg': 0., 'glb_axes': 'GLB +X = east, +Y up, +Z = south. Metres.',
               'how_to_place': 'easting/northing = origin + (X_m, -Z_m) / 0.3048 in ft; elevation = grade + Y', 'grade_ft': G0, 'grade_note': 'heights are already city datum', 'counts': Counter(t['basis'] for t in T)}, open(out / 'placement.json', 'w'), indent=1); print(len(T), 'trees', n)


if __name__ == '__main__': main()

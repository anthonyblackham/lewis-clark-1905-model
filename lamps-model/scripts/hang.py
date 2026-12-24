"""Hangs the slope's globes in the leaves (2026-12-23, author: "Move them").
The two night photos give a globe's direction well and its distance only to 30 ft or so, and the park's young trees are themselves assumed. So
each globe slides along its sight line from the porch (up to 32 ft, and up to 7 ft aside) into the nearest broadleaf crown; the author's layer is not changed.
A globe with no crown in reach is reported; trees for those are in trees-model/data/park_scatter.csv ("holds a night globe")."""
import csv, json, math  # noqa: E401
from pathlib import Path
import numpy as np
LC = Path(__file__).resolve().parents[2]
CAM = np.array(json.load(open(LC / 'lamps-model/data/slope_camera.json'))['pos_2913'])
CLEAR = {'young': .12, 'broad': .2, 'old': .2, 'birch': .3}      # bare share of the stem, as build_trees.py draws them
UP, ALONG, ASIDE = 10., 32., 7.


def crowns(rows=None):
    """[(centre e n z, radius, half height, ground z)] of the broadleaf trees"""
    rows = rows if rows is not None else csv.DictReader(open(LC / 'trees-model/data/trees_1905.csv', encoding='utf8')); out = []
    for t in rows:
        if t['kind'] in CLEAR: h = float(t['h']); H = h * (1 - CLEAR[t['kind']]) / 2; z = float(t['z']); out.append((np.array([float(t['e']), float(t['n']), z + h - H]), float(t['r']), H, z))
    return out


def hang(points, ground, trees):
    """points [(e, n)] -> [(globe e n z, the tree) or None], the easiest globes first"""
    out, taken = {}, []; s = np.arange(-ALONG, ALONG + .1, 1.); a = np.arange(-ASIDE, ASIDE + .1, 1.); s, a = (v.ravel() for v in np.meshgrid(s, a)); cost = np.abs(s) + 3 * np.abs(a)
    opts = []
    for i, (e, n) in enumerate(points):
        P = np.array([e, n, ground(e, n) + UP]); d = P - CAM; D = np.hypot(d[0], d[1]); d = d / D; side = np.array([-d[1], d[0], 0]); q = P + s[:, None] * d + a[:, None] * side; o = []
        for c, R, H, z in trees:
            if math.dist(c[:2], P[:2]) > ALONG + ASIDE + R: continue
            u = np.sqrt(((q[:, 0] - c[0]) ** 2 + (q[:, 1] - c[1]) ** 2) / R ** 2 + (q[:, 2] - c[2]) ** 2 / H ** 2); ok = (u > .4) & (u < .85) & (q[:, 2] > z + 6) & (q[:, 2] < z + 17)
            o += [(float(cost[k]), tuple(q[k]), (c, R, H, z)) for k in np.nonzero(ok)[0]]
        opts.append(sorted(o, key=lambda t: t[0]))
    for i in sorted(range(len(points)), key=lambda i: opts[i][0][0] if opts[i] else 1e9):
        out[i] = next(((np.array(p), t, c) for c, p, t in opts[i] if all(math.dist(p, k) > 3.5 for k in taken)), None)
        if out[i]: taken.append(tuple(out[i][0]))
    return [out[i] for i in range(len(points))]

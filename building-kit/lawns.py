"""Burpee's chained lawns by the main entrance: whitewashed bollards with a sagging chain, and the big urn with a mask on each side.
Two lawns had the pair: south-east of the Agricultural Building (agricultural-model) and beside the Foreign Palace (small-buildings-model)."""
import math

import numpy as np


def _face(m, mat, pts, out):
    pts = [tuple(map(float, p)) for p in pts]; q = np.array(pts); n = np.cross(q[1] - q[0], q[2] - q[0]) + np.cross(q[2] - q[0], q[-1] - q[0])
    m.poly(mat, pts[::-1] if np.dot(n, out) < 0 else pts, two_sided=False)


def _dome(m, mat, c, r, rise, seg, rings):
    P = [[(c[0] + r * math.cos(p) * math.cos(t), c[1] + rise * math.sin(p), c[2] + r * math.cos(p) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, seg, endpoint=False)] for p in np.linspace(0, math.pi / 2, rings + 1)]
    for i in range(rings):
        for j in range(seg):
            k = (j + 1) % seg; q = [P[i][j], P[i][k], P[i + 1][k], P[i + 1][j]]; q = q[:3] if i == rings - 1 else q; _face(m, mat, q, np.mean(q, 0) - np.array(c) + (0, .01, 0))


def chained_posts(m, pts, white='trim', chain='glass', h=2.3):
    """pts: (x, y, z) of each bollard's foot, in order round the lawn. h: the shaft, under a half-foot rounded top."""
    tops = []
    for x, y, z in pts: m.cyl(white, (x, y - 1.5, z), (x, y + h, z), .62, seg=10, cap=None); _dome(m, white, (x, y + h, z), .62, .5, 10, 3); tops.append((x, y + h - .2, z))
    for a, b in zip(tops, tops[1:] + tops[:1]):
        c = [tuple(np.array(a) + (np.array(b) - a) * t - np.array([0, 3.4 * t * (1 - t), 0])) for t in (0, .25, .5, .75, 1)]
        for p, q in zip(c, c[1:]): m.cyl(chain, p, q, .06, seg=4, cap=None)


def mask_urn(m, x, y, z, turn=0., white='trim', earth='plinth'):
    """The urn on its stepped plinth, 9.4 ft high; turn = the plinth's angle in the x-z plane, radians."""
    c, s = math.cos(turn), math.sin(turn); R = lambda a, b: (x + a * c - b * s, z + a * s + b * c)      # noqa: E731
    for v0, q0, v1, q1 in ((-1, 3.9, .5, 3.8), (.5, 3.6, 2.5, 3.3)):
        lo, hi = ([(R(a * q, b * q)[0], y + v, R(a * q, b * q)[1]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for v, q in ((v0, q0), (v1, q1)))
        _face(m, white, hi, (0, 1, 0))
        for i in range(4): j = (i + 1) % 4; f = [lo[i], lo[j], hi[j], hi[i]]; _face(m, white, f, np.mean(f, 0) - (x, y + (v0 + v1) / 2, z))
    pr = ((2.2, 2.5), (2.3, 3.), (1.3, 3.5), (1.5, 3.9), (2.1, 4.8), (2.25, 6.2), (2.2, 7.6), (2.5, 8.6), (3.0, 8.9), (3.0, 9.4), (2.5, 9.4)); A = np.linspace(0, 2 * math.pi, 17)
    for (a, u), (b, v) in zip(pr, pr[1:]):
        for t, w in zip(A, A[1:]): _face(m, white, [(x + a * math.cos(t), y + u, z + a * math.sin(t)), (x + a * math.cos(w), y + u, z + a * math.sin(w)), (x + b * math.cos(w), y + v, z + b * math.sin(w)), (x + b * math.cos(t), y + v, z + b * math.sin(t))], (math.cos((t + w) / 2), .3, math.sin((t + w) / 2)))
    m.cyl(earth, (x, y + 9.2, z), (x, y + 9.35, z), 2.5, seg=16, cap=earth)
    for k in range(4):                                       # a mask on each side
        t = turn + math.pi / 2 * k
        for v, r, h in ((5.7, .85, .9), (5.0, .7, .8)): _dome(m, white, (x + 1.9 * math.cos(t), y + v, z + 1.9 * math.sin(t)), r, h, 8, 3)

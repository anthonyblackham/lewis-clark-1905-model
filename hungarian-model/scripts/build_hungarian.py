"""Parametric model of the Csarda, "Little Hungary Restaurant" (expo feature 109, Ground Plan 20 "Hungarian Chalet").

Plan: Sanborn June 1905 sheet 1 (scripts/plan.py). Heights and tower sizes: data/fit.json, two photos solved together
(scripts/camera_match.py). Seen in OHS bb000403 (NE end and the deck) and MCL JWpic-000103 (SW end and the land side):
a plastered gabled hall lettered on both ends; a deck on posts; four dark timber towers with jettied, arcaded tops and
shingled spires; a curved, shingled bar joining each outer pair; a gate and a gangway to the Esplanade, whose side is
lettered RESTAURANT. The towers repeat each other in the photos, so one shape serves all four, mirrored about u = 59.75.
Frame (feet): x = u along the hall toward the SW, z = v toward the lake, y up from the deck floor (GRADE).
"""
import json, math, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(ROOT / 'scripts')]
from mesh import Mesh, write_glb  # noqa: E402
import plan  # noqa: E402

F = json.load(open(ROOT / 'data' / 'fit.json'))['dims']
L, HW, DL, DW, MID = 110.0, 36.6, 119.8, 36.6, 59.75
EH, RH = round(F['EH'], 2), round(F['RH'], 2)
OV, OE = 2.4, 1.9
A, B, C, S = F['a'], F['b'], F['c'], F['s']
H1, H2, H3, H4, H5, POLE = F['h1'], F['h2'], F['h3'], F['h4'], F['h5'], 42.4
IN = ((F['u1'] + 2 * MID - F['u3']) / 2, (F['v1'] + F['v3']) / 2)       # hall-side towers (mean of the mirrored pair)
OUT = ((F['u2'] + 2 * MID - F['u4']) / 2, (F['v2'] + F['v4']) / 2)      # lake-side towers
GRADE = 24.0            # deck floor, city datum: the Esplanade (21) reads 2.6-2.8 ft below it in bb000403
WATER = 18.0 - GRADE
FOOT = WATER - 1.5

MATS = {
    'plaster': ([0.93, 0.92, 0.88, 1], 0.9), 'roof': ([0.60, 0.59, 0.55, 1], 0.8), 'dark': ([0.13, 0.11, 0.09, 1], 0.9),
    'wood': ([0.150, 0.098, 0.068, 1], 0.85), 'batten': ([0.115, 0.075, 0.052, 1], 0.85), 'shingle': ([0.27, 0.205, 0.15, 1], 0.9),
    'plank': ([0.58, 0.50, 0.39, 1], 0.9), 'floor': ([0.84, 0.81, 0.74, 1], 0.9), 'white': ([0.95, 0.94, 0.91, 1], 0.8),
    'glass': ([0.15, 0.16, 0.17, 1], 0.3), 'brick': ([0.45, 0.24, 0.18, 1], 0.9), 'metal': ([0.20, 0.20, 0.20, 1], 0.6),
    'text': ([0.07, 0.07, 0.07, 1], 0.9), 'red': ([0.72, 0.13, 0.13, 1], 0.8), 'green': ([0.13, 0.42, 0.24, 1], 0.8), 'blue': ([0.13, 0.18, 0.42, 1], 0.8),
}
G = {'C': [(1, .85, .75, 1), (.75, 1, .25, 1), (.25, 1, 0, .75), (0, .75, 0, .25), (0, .25, .25, 0), (.25, 0, .75, 0), (.75, 0, 1, .15)],
     'S': [(1, .85, .75, 1), (.75, 1, .25, 1), (.25, 1, 0, .78), (0, .78, .2, .55), (.2, .55, .8, .45), (.8, .45, 1, .22), (1, .22, .75, 0), (.75, 0, .25, 0), (.25, 0, 0, .15)],
     'A': [(0, 0, .5, 1), (.5, 1, 1, 0), (.22, .38, .78, .38)], 'D': [(0, 0, 0, 1), (0, 1, .6, 1), (.6, 1, 1, .7), (1, .7, 1, .3), (1, .3, .6, 0), (.6, 0, 0, 0)],
     'R': [(0, 0, 0, 1), (0, 1, .8, 1), (.8, 1, 1, .85), (1, .85, 1, .62), (1, .62, .8, .48), (.8, .48, 0, .48), (.5, .48, 1, 0)],
     'L': [(0, 1, 0, 0), (0, 0, 1, 0)], 'I': [(.5, 0, .5, 1)], 'T': [(0, 1, 1, 1), (.5, 1, .5, 0)], 'E': [(0, 0, 0, 1), (0, 1, 1, 1), (0, .52, .8, .52), (0, 0, 1, 0)],
     'H': [(0, 0, 0, 1), (1, 0, 1, 1), (0, .52, 1, .52)], 'U': [(0, 1, 0, .25), (0, .25, .25, 0), (.25, 0, .75, 0), (.75, 0, 1, .25), (1, .25, 1, 1)],
     'N': [(0, 0, 0, 1), (0, 1, 1, 0), (1, 0, 1, 1)], 'G': [(1, .85, .75, 1), (.75, 1, .25, 1), (.25, 1, 0, .75), (0, .75, 0, .25), (0, .25, .25, 0), (.25, 0, 1, 0), (1, 0, 1, .45), (1, .45, .55, .45)],
     'Y': [(0, 1, .5, .5), (1, 1, .5, .5), (.5, .5, .5, 0)], '.': [(.4, .06, .6, .06)]}


def face(m, mat, pts, out):
    """A polygon wound to face the direction out."""
    p = np.asarray(pts, float); n = np.zeros(3)
    for i in range(len(p)): n += np.cross(p[i], p[(i + 1) % len(p)])
    m.poly(mat, p if n @ np.asarray(out, float) > 0 else p[::-1])


def frustum(m, mat, cx, cz, r0, y0, r1, y1, cap=False, under=None):
    q = lambda r, y: [(cx - r, y, cz - r), (cx + r, y, cz - r), (cx + r, y, cz + r), (cx - r, y, cz + r)]
    a, b = q(r0, y0), q(r1, y1)
    for i, n in enumerate(((0, 0, -1), (1, 0, 0), (0, 0, 1), (-1, 0, 0))):
        j = (i + 1) % 4; face(m, mat, [a[i], a[j], b[j], b[i]] if r1 > .01 else [a[i], a[j], b[j]], (n[0], .3, n[2]) if r1 <= r0 else n)
    if cap: face(m, mat, b, (0, 1, 0))
    if under: face(m, under, a, (0, -1, 0))


def spire(m, cx, cz, r0, y0, y1, n):
    """A square spire in shingle courses, each kicked out a little over the one below."""
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n; k0 = .07 if k else 0
        frustum(m, 'shingle', cx, cz, r0 * (1 - t0) + k0, y0 + (y1 - y0) * t0 - k0, max(r0 * (1 - t1), 0.0) if k < n - 1 else 0.0, y0 + (y1 - y0) * t1, under='dark' if k else None)


def plate(m, top, side, pts, t):
    """A thin roof slab: pts wound any way, thickness t straight down."""
    p = np.asarray(pts, float); q = p - [0, t, 0]; c = p.mean(0)
    face(m, top, p, (0, 1, 0)); face(m, side, q, (0, -1, 0))
    for i in range(len(p)):
        j = (i + 1) % len(p); mid = (p[i] + p[j]) / 2 - c; face(m, side, [p[i], p[j], q[j], q[i]], (mid[0], 0, mid[2]))


def write(m, text, u, d, z0, y0, w, h, pitch, st, arc=None, mat='text'):
    """Painted letters on the plane x = u facing d (-1 NE, +1 SW); z0 is the text's middle; arc: radius of an arched line."""
    n = len(text)
    for i, ch in enumerate(text):
        s = (i - (n - 1) / 2) * pitch
        for x0, a0, x1, a1 in G.get(ch, []) + ([(.4, 1.12, .75, 1.32)] if ch == 'A' and text == 'CSARDA' and i == 2 else []):
            p, q = np.array([(x0 - .5) * w, a0 * h]), np.array([(x1 - .5) * w, a1 * h]); e = (q - p) / (np.linalg.norm(q - p) or 1); f = np.array([-e[1], e[0]]) * st / 2; e = e * st / 2
            pts = []
            for c in (p - e - f, q + e - f, q + e + f, p - e + f):
                if arc:
                    th = s / arc; r = arc + c[1]; sx = r * math.sin(th) + c[0] * math.cos(th); sy = r * math.cos(th) - c[0] * math.sin(th) - arc
                else: sx, sy = s + c[0], c[1]
                pts.append((u + d * .06, y0 + sy, z0 - d * sx))
            face(m, mat, pts, (d, 0, 0))


def tower(m, cx, cz, d, bar_window=True):
    """d: the outward end (-1 NE, +1 SW)."""
    frustum(m, 'wood', cx, cz, A, 0, A, H1 - .7); frustum(m, 'wood', cx, cz, A, H1 - .7, B, H1, under=None)
    frustum(m, 'wood', cx, cz, B, H1, B, H2)
    for y, r in ((9.1, A), (3.0, A)): m.box('batten', cx - r - .1, cx + r + .1, y, y + .35, cz - r - .1, cz + r + .1)
    for (r, y0, y1) in ((A, 0, H1 - .7), (B, H1, H2)):                          # board and batten
        for k in range(9):
            s = -r + .1 + (2 * r - .2) * k / 8
            for g in (-1, 1):
                m.box('batten', cx + s - .07, cx + s + .07, y0, y1, cz + g * r, cz + g * (r + .08)); m.box('batten', cx + g * r, cx + g * (r + .08), y0, y1, cz + s - .07, cz + s + .07)
    m.box('batten', cx - B - .35, cx + B + .35, H2 - .12, H2 + .08, cz - B - .35, cz + B + .35)            # sill, and the lookout's floor
    top, spr = H3 - .15, H2 + 1.55
    w = 2 * B / 3; r = w / 2 - .28
    for f in range(4):                                                            # the arcaded lookout: three arches a side
        ex, ez = ((1, 0), (0, 1), (-1, 0), (0, -1))[f]; nx, nz = ez, -ex
        P = lambda s, y, o=0: (cx + ex * s + nx * (B - o), y, cz + ez * s + nz * (B - o))
        for k in range(3):
            c = (k - 1) * w
            pts = [P(c - w / 2, spr), P(c - r, spr)] + [P(c - r * math.cos(math.pi * i / 8), spr + r * .75 * math.sin(math.pi * i / 8)) for i in range(1, 8)] + [P(c + r, spr), P(c + w / 2, spr), P(c + w / 2, top), P(c - w / 2, top)]
            m.poly('wood', pts, two_sided=True)
            for i in range(4): m.cyl('wood', P(c + (i - 1.5) * .55, H2, .15), P(c + (i - 1.5) * .55, H2 + 1.0, .15), .09, seg=4, cap=None)
        a, b = P(-B, H2 + 1.0, .15), P(B, H2 + 1.0, .15); m.cyl('wood', a, b, .13, seg=4, cap=None)
        for k in range(4):
            a = P((k - 1.5) * w * (.965 if k in (0, 3) else 1), H2, .15); m.box('wood', a[0] - .2, a[0] + .2, H2, top, a[2] - .2, a[2] + .2)
    frustum(m, 'batten', cx, cz, C, H3 - .3, C, H3, under='dark'); frustum(m, 'shingle', cx, cz, C + .05, H3, S * .97, H4)
    spire(m, cx, cz, S, H4 - .05, H5, 17)
    m.cyl('dark', (cx, H5 - .5, cz), (cx, H5 + .15, cz), .28, seg=8, cap='dark'); m.cyl('dark', (cx, H5, cz), (cx, POLE, cz), .09, seg=6, cap='dark')
    for gx in (-1, 1):
        for gz in (-1, 1):
            x, z = cx + gx * 4.0, cz + gz * 4.0
            m.box('wood', x - .62, x + .62, H3 + .3, 21.6, z - .62, z + .62); frustum(m, 'shingle', x, z, 1.4, 21.5, .72, 21.95, under='dark')
            spire(m, x, z, .74, 21.9, 26.5, 7); m.cyl('dark', (x, 26.2, z), (x, 27.1, z), .07, seg=5, cap='dark')
    # outward face: curtained window, and the painted arms (three small white panels)
    x = cx + d * (A + .1); q = lambda mat, y0, y1, z0, z1, e=0, r=None: m.box(mat, (cx + d * r if r else x) + 0, (cx + d * r if r else x) + d * (.06 + e), y0, y1, z0, z1)
    q('batten', 4.4, 8.8, cz - 1.6, cz + 1.6, .02); q('white', 4.7, 8.5, cz - 1.3, cz + 1.3, .06); q('glass', 4.7, 8.2, cz - .85, cz + .85, .10)
    for z0, z1, mat in ((-1.45, -.5, 'white'), (.5, 1.45, 'white')): q(mat, 13.3, 14.7, cz + z0, cz + z1, .04, B + .08)
    for k, mat in enumerate(('red', 'white', 'red', 'white', 'red')): q(mat, 13.2 + k * .3, 13.5 + k * .3, cz - .42, cz + .42, .05, B + .08)
    q('dark', 0, 7, cz - 1.5, cz + 1.5, .0, -(A + .2))                             # a door on the inner side (assumed)


def flag(m, cx, cz, kind):
    y1, h, w = POLE - 1.2, 5.6, 9.0; n = 8
    f = lambda t, y: (cx + .15 + t * w * .55, y - t * 1.0, cz - t * w * .83 + .35 * math.sin(t * 7))    # the wind is off the lake, toward the hall
    def strip(mat, a, b, t0=0.0, t1=1.0, o=0.0):
        for i in range(n):
            u0, u1 = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
            for g in ((-1, 1) if o else (0,)):
                p = [np.add(f(u, y1 - h * k), (g * o * .83, 0, g * o * .55)) for u, k in ((u0, a), (u1, a), (u1, b), (u0, b))]; m.poly(mat, p, two_sided=True)
    if kind == 'us':
        for k in range(13): strip('white' if k % 2 else 'red', k / 13, (k + 1) / 13)
        strip('blue', 0, 7 / 13, 0, .42, .04)
    else:
        for k, c in enumerate(('red', 'white', 'green')): strip(c, k / 3, (k + 1) / 3)


def ring(m, mat, c, sx, R0, y0, R1, y1, t0, t1, out, n=14):
    """A swept strip round the bar's centre c; sx mirrors it to the SW end. out: 'r', '-r', 'up' or 'dn'."""
    P = lambda R, y, t: (c[0] - sx * R * math.cos(t), y, c[1] + R * math.sin(t))
    for i in range(n):
        a, b = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n; mt = (a + b) / 2; rr = (-sx * math.cos(mt), 0, math.sin(mt))
        o = {'r': rr, '-r': (-rr[0], 0, -rr[2]), 'up': (0, 1, 0), 'dn': (0, -1, 0)}[out]
        face(m, mat, [P(R0, y0, a), P(R0, y0, b), P(R1, y1, b), P(R1, y1, a)], o)
    return P


def bar(m, sx):
    c = (22.2 if sx > 0 else 2 * MID - 22.2, 21.9); t0, t1 = -.06, math.pi / 2
    ring(m, 'wood', c, sx, 15, 0, 15, 3.1, t0, t1, 'r'); ring(m, 'wood', c, sx, 14.8, 0, 14.8, 3.1, t0, t1, '-r')
    ring(m, 'white', c, sx, 14.2, 3.3, 15.6, 3.3, t0, t1, 'up'); ring(m, 'batten', c, sx, 15.6, 3.05, 15.6, 3.3, t0, t1, 'r'); ring(m, 'batten', c, sx, 14.2, 3.05, 15.6, 3.05, t0, t1, 'dn')
    ring(m, 'batten', c, sx, 14.2, 3.05, 14.2, 3.3, t0, t1, '-r')
    N = 7; R = lambda k: 17.2 - 6.0 * k / N; Y = lambda k: 8.9 + 2.8 * (k / N) ** .85
    for k in range(N): ring(m, 'shingle', c, sx, R(k) + (.1 if k else 0), Y(k) + (.12 if k else 0), R(k + 1), Y(k + 1) + .02, t0, t1, 'up'); ring(m, 'dark', c, sx, R(k) + .1, Y(k) - .02, R(k) + .1, Y(k) + .13, t0, t1, 'r')
    ring(m, 'batten', c, sx, 17.2, 8.55, 17.2, 8.9, t0, t1, 'r'); P = ring(m, 'dark', c, sx, 11.2, 11.3, 17.2, 8.55, t0, t1, 'dn')
    ring(m, 'wood', c, sx, 14.95, 8.7, 14.95, 9.5, t0, t1, 'r'); ring(m, 'wood', c, sx, 14.7, 8.7, 14.7, 9.5, t0, t1, '-r')
    for t in (.03, .55, 1.06, 1.53):
        p = P(14.8, 0, t); m.box('wood', p[0] - .25, p[0] + .25, 0, 9.4, p[2] - .25, p[2] + .25)
    for i in range(26):                                                            # the counter's boards
        p = P(15.04, 0, t0 + (t1 - t0) * (i + .5) / 26); m.cyl('batten', (p[0], 0, p[2]), (p[0], 3.05, p[2]), .07, seg=4, cap=None)


def hall(m):
    mz = -HW / 2; base = -4.0; pitch = (RH - EH) / (HW / 2); eave = EH - OV * pitch
    for u, d in ((0, -1), (L, 1)):
        face(m, 'plaster', [(u, base, -HW), (u, base, 0), (u, EH, 0), (u, RH - .05, mz), (u, EH, -HW)], (d, 0, 0))
        w = lambda t, y0, h, wd, pt, st, z=mz, **k: write(m, t, u, d, z, y0, wd, h, pt, st, **k)
        k = -d                                                                   # +1 where left to right runs toward the lake
        if d < 0: w('CSARDA', 18.0, 1.95, 1.15, 1.75, .34, z=mz - k * .1, arc=8.6)
        if d < 0: w('LITTLE', 13.65, 1.95, 1.0, 1.42, .34, z=mz + k * -6.25); w('HUNGARY', 13.65, 1.95, 1.05, 1.42, .34, z=mz + k * 7.0)
        if d < 0: w('RESTAURANT', 12.15, 1.2, .9, 1.22, .26)
        else:                                                                    # larger and lower on this end (JWpic-000103)
            w('CSARDA', 17.6, 2.2, 1.5, 2.2, .42, z=-18.1, arc=11); w('LITTLE', 12.0, 2.8, 1.05, 1.47, .40, z=-11.5); w('HUNGARY', 12.0, 2.8, 1.1, 1.62, .40, z=-26.1)
            w('RESTAURANT', 10.0, 1.4, 1.1, 1.65, .30, z=-17.8)
            m.box('text', u, u + .05, 13.1, 16.4, -19.8, -16.3); m.box('white', u, u + .08, 13.4, 16.1, -17.4, -16.5); m.box('white', u, u + .08, 13.4, 16.1, -19.6, -18.7)
            for j in range(5): m.box('white' if j % 2 else 'red', u, u + .1, 13.3 + j * .56, 13.86 + j * .56, -18.55, -17.55)
            continue
        for z0, z1, mat, y0, y1 in ((-1.5, -.55, 'white', 14.6, 16.0), (.55, 1.5, 'white', 14.6, 16.0), (-1.55, 1.55, 'text', 14.5, 16.1), (-.5, .5, 'red', 14.6, 16.1), (-.3, .3, 'text', 16.1, 16.7)):
            m.box(mat, u + d * .02, u + d * (.05 if mat == 'text' else .08), y0, y1, mz + z0, mz + z1)
        for j in range(2): m.box('white', u, u + d * .1, 14.9 + j * .6, 15.2 + j * .6, mz - .5, mz + .5)
    def opening(u, d, z0, z1, y0, y1, bars=1, mat='glass'):
        m.box('dark', u, u + d * .1, y0 - .2, y1 + .2, z0 - .2, z1 + .2); m.box(mat, u, u + d * .13, y0, y1, z0, z1)
        for i in range(1, bars): z = z0 + (z1 - z0) * i / bars; m.box('dark', u, u + d * .17, y0, y1, z - .06, z + .06)
    opening(0, -1, -35.6, -33.2, 1.6, 8.2, mat='metal'); m.box('dark', -.16, 0, 4.2, 4.5, -35.6, -33.2)
    opening(0, -1, -17.0, -15.1, 7.8, 11.8); m.box('white', -.2, 0, 9.6, 9.8, -17, -15.1); opening(0, -1, -8.8, -4.9, 9.9, 11.9, 3)
    opening(L, 1, -28, -25, 1.6, 8.4, mat='metal'); opening(L, 1, -10.2, -7.6, 5.0, 8.6, 2)
    face(m, 'plaster', [(0, base, -HW), (L, base, -HW), (L, EH, -HW), (0, EH, -HW)], (0, 0, -1))
    for u0 in (15, 33, 51, 69, 87):                                                # land side: one pair of shutters shows; the rest repeat it
        m.box('dark', u0 - 2.4, u0 + 2.4, 5.3, 9.9, -HW - .12, -HW); m.box('wood', u0 - 2.2, u0 - .08, 5.5, 9.7, -HW - .18, -HW); m.box('wood', u0 + .08, u0 + 2.2, 5.5, 9.7, -HW - .18, -HW)
    # lake side: dark and open to the deck behind stacked chairs in the photo; posts and wide openings assumed
    face(m, 'wood', [(0, base, 0), (L, base, 0), (L, EH, 0), (0, EH, 0)], (0, 0, 1))
    for i in range(12):
        x = L * i / 11; m.box('batten', max(0, x - .3), min(L, x + .3), 0, EH, 0, .3)
        if i < 11: m.box('dark', x + 1.2, x + L / 11 - 1.2, 0, 8.6, 0, .1)
    m.box('batten', 0, L, 8.6, 9.0, 0, .32)
    # roof: two pale slopes, purlin ends under the rakes, and a dark raised strip along the ridge
    for z, e in ((OV, 0.0), (-HW - OV, -HW)):
        plate(m, 'roof', 'dark', [(-OE, eave, z), (L + OE, eave, z), (L + OE, RH, mz), (-OE, RH, mz)], .25)
        for k in range(1, 5):
            t = k / 5; zz = z + (mz - z) * t; y = eave + (RH - eave) * t
            for u0, u1 in ((-OE + .1, 0), (L, L + OE - .1)): m.box('dark', u0, u1, y - .75, y - .25, zz - .15, zz + .15)
    c = [(-OE - .6, L + OE + .6)][0]
    for g in (-1, 1): plate(m, 'dark', 'dark', [(c[0], RH - .75, mz + g * 1.5), (c[1], RH - .75, mz + g * 1.5), (c[1], RH + .75, mz), (c[0], RH + .75, mz)], .2)
    m.box('brick', 26.1, 27.8, EH - 1, 19.8, -36.4, -34.7); m.box('brick', 26.0, 27.9, 19.4, 19.8, -36.5, -34.6); m.cyl('metal', (26.95, 19.8, -35.55), (26.95, 40.7, -35.55), .42, seg=10, cap='metal')
    m.box('brick', 85.6, 87.2, RH - .5, 29, mz - .8, mz + .8)


def deck(m):
    m.box('plank', 0, DL, -.45, 0, 0, DW); m.box('floor', 7, DL - 7, 0, .03, 5, 30)
    m.box('white', -.12, 0, FOOT, .05, 0, DW + .1); m.box('white', DL, DL + .12, FOOT, .05, 0, DW + .1)      # boarded ends (NE in the photo)
    m.box('plank', L, DL, -.45, 0, -.6, 0); m.box('batten', 0, DL, -1.3, -.45, DW - .4, DW)
    for i in range(16):
        for z in (DW - .5, DW * .5, .8): x = .6 + (DL - 1.2) * i / 15; m.cyl('wood', (x, FOOT, z), (x, -.45, z), .4, seg=6, cap=None)
    for k in range(3): m.box('plank', -1.0 * (k + 1), -1.0 * k, -.9 - .7 * k, -.7 - .7 * k, .3, 3.1)          # steps down at the hall's corner


def gangway(m):
    u0, u1, z1, z2, y2 = 49.9, 70.2, 57.5, 68.2, 21 - GRADE + .1
    m.box('floor', u0, u1, -.3, 0, DW, z1); s = [(u0, 0, z1), (u1, 0, z1), (u1, y2, z2), (u0, y2, z2)]; plate(m, 'floor', 'wood', s, .3)
    for u, d in ((u0, -1), (u1, 1)):
        m.box('wood', u, u + d * .25, -1.0, 1.1, DW, z1); m.box('white', u + d * .02, u + d * .22, -4.3, -1.0, 40.2, 60.4)
        g = u + d * .22; write(m, 'RESTAURANT.', g, d, 50.9, -4.05, 1.2, 2.8, 1.72, .42)
        P = lambda t, h: (u + d * .1, y2 * t + h, z1 + (z2 - z1) * t)
        m.cyl('dark', P(0, 3.4), P(1, 3.4), .14, seg=4, cap=None); m.cyl('dark', P(0, .1), P(1, .1), .16, seg=4, cap=None)
        for k in range(4): m.cyl('dark', P(k / 3, 0), P(k / 3, 3.5), .14, seg=4, cap='dark')
        for k in range(3): m.cyl('dark', P(k / 3, .1), P((k + 1) / 3, 3.4), .08, seg=4, cap=None); m.cyl('dark', P(k / 3, 3.4), P((k + 1) / 3, .1), .08, seg=4, cap=None)
        for z in (42, 50, 57): m.cyl('wood', (u - d * .5, FOOT, z), (u - d * .5, -.3, z), .4, seg=6, cap=None)
    # the gate between the lake-side towers (JWpic-000103): two boarded piers, a pointed arch, a small shingled roof
    c, w, r, sp, cr, top, z = 58.6, 7.6, 3.5, 5.6, 9.6, 10.6, 34.4; n = 8
    arc = [(c - r * (1 - i / n), sp + (cr - sp) * math.sin(i / n * math.pi / 2) ** .8) for i in range(n + 1)]; arc += [(2 * c - x, y) for x, y in arc[-2::-1]]
    for zz, o in ((z - .9, -1), (z + .9, 1)):
        left = [(c - w, 0), (c - r, 0)] + arc[:n + 1] + [(c, top), (c - w, top)]; right = [(2 * c - x, y) for x, y in left]
        for p in (left, right): face(m, 'wood', [(x, y, zz) for x, y in p], (0, 0, o))
        for g in (-1, 1): m.box('white', c + g * 5.6 - .45, c + g * 5.6 + .45, 5.2, 6.8, zz, zz + o * .08)
    e = [(c - r, 0)] + arc + [(c + r, 0)]
    for a, b in zip(e, e[1:]): m.poly('wood', [(a[0], a[1], z - .9), (b[0], b[1], z - .9), (b[0], b[1], z + .9), (a[0], a[1], z + .9)], two_sided=True)
    for g in (-1, 1): face(m, 'wood', [(c + g * w, 0, z - .9), (c + g * w, 0, z + .9), (c + g * w, top, z + .9), (c + g * w, top, z - .9)], (g, 0, 0))
    for g in (-1, 1): plate(m, 'shingle', 'batten', [(c - w - .75, top - .1, z + g * 2.4), (c + w + .75, top - .1, z + g * 2.4), (c + w + .3, top + 1.9, z), (c - w - .3, top + 1.9, z)], .3)


def furniture(m):
    """Tables and chairs between the towers, as crowded as the photo; the exact places are not surveyed."""
    for i, u in enumerate(np.arange(20, 101, 8.8)):
        for j, v in enumerate((7.5, 13.5, 19.5)):
            if 47 < u < 72 and j == 2: continue
            m.box('white', u - 1.5, u + 1.5, 2.35, 2.5, v - 1.2, v + 1.2); m.box('wood', u - .15, u + .15, 0, 2.35, v - .15, v + .15)
            for g in (-1, 1):
                x = u + g * 2.3; m.box('wood', x - .65, x + .65, 1.4, 1.5, v - .65, v + .65); m.box('wood', x + g * .6, x + g * .7, 1.5, 3.0, v - .6, v + .6)
                for a in (-.55, .55):
                    for b in (-.55, .55): m.box('wood', x + a - .06, x + a + .06, 0, 1.4, v + b - .06, v + b + .06)


def build():
    m = Mesh(MATS); hall(m); deck(m); gangway(m); furniture(m)
    for (cu, cv), kind in ((IN, ('hu', 'hu')), (OUT, ('us', 'hu'))):
        for sx, k in ((1, kind[0]), (-1, kind[1])):
            u = cu if sx > 0 else 2 * MID - cu; tower(m, u, cv, -sx); flag(m, u, cv, k)
    for sx in (1, -1): bar(m, sx)
    return m


def ground():
    """spot_surfaces_2913: the shelf cut for the hall and the bank behind it. Heights (city datum) from sightlines in
    bb000403 (gable foot; two people behind the hall, 188 ft off by their size, on ground near 32) and JWpic-000103;
    the 1902 survey has 41 there. The 1902 ground holds along the pins."""
    W = lambda pts: [[round(c, 2) for c in plan.to_world(*p[:2])] + list(p[2:]) for p in pts]
    spots = [(0, -38, 24.6), (55, -38, 24.4), (110, -38, 24.0), (15, -47, 32), (41, -46, 32), (90, -48, 30), (122, -48, 27.5),
             (-12, -39, 27), (-10, -18, 24.5), (-6, 0, 22), (-6, 20, 19.8), (-8, 34, 18.7), (-55, -23, 37), (-40, 5, 28), (-40, 34, 21),
             (0, -18, 23.2), (55, -18, 23.2), (110, -18, 23.2), (10, 6, 21.6), (60, 6, 21.6), (110, 6, 21.6), (20, 22, 20), (60, 22, 20),
             (100, 22, 20), (126, 8, 22.4), (126, -18, 23.8), (126, 28, 20.4)]
    ring = [(-85, -85), (180, -85), (180, 40), (120, 44), (0, 44), (-85, 40)]
    return [{'ring': W(ring), 'spots': W(spots), 'pins': [W([(-85, 40), (-85, -85), (180, -85), (180, 40)])], 'feather_ft': 14}]


def main():
    tris, n = write_glb(build(), ROOT / 'out' / 'hungarian.glb', 0.0, 'hungarian', 'hungarian-model/build_hungarian.py'); print('triangles', tris, 'bytes', n, 'towers', np.round((IN, OUT), 2).tolist())
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(plan.O[0], 3), 'origin_n': round(plan.O[1], 3),
               'origin_note': "GLB origin = plan (u 0, v 0): the hall's NE end, lake-side wall, at the deck floor (GRADE)",
               'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 3), 'glb_axes': 'GLB +X = plan u (SW along the hall), +Y up, +Z = plan v (toward the lake). Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'grade_ft': GRADE, 'grade_note': 'deck floor = Esplanade 21 + ~3 ft (bb000403)', 'heights_ft_above_grade': {'hall_eave': EH, 'hall_ridge': RH, 'tower_eave': round(H3, 2), 'spire_tip': round(H5, 2), 'poles': POLE},
               'spot_surfaces_2913': ground(), 'water_polygons_2913': [[[round(c, 2) for c in p] for p in r] for r in (plan.LAGOON, plan.LAKESIDE)],
               'open_below_2913': [[[round(c, 2) for c in plan.to_world(*p)] for p in ((-1, 0), (DL + 1, 0), (DL + 1, DW + 2), (-1, DW + 2))]],
               'water_note': 'the inlet between the shore and the Esplanade, and the lake along its outer edge (Sanborn sheet 1; bb000403), water at 18',
               'plan_source': 'Sanborn June 1905 sheet 1 (scripts/plan.py); feature 109'}, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

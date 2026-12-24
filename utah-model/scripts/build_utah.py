"""Parametric model of the Utah Building (expo feature 91, ground plan no. 21), fair-time.

Plan: the June 1905 Sanborn (scripts/plan.py). Everything on the front and the south side is measured from three
camera-matched photos (scripts/camera_match.py -> data/fitted_dims.json, heights above the porch floor):
  MCL JWpic-000117            the front on or about Utah Day (UW AWC2816 is the same moment, wider)
  Official Photographic 0022  the front and the south side, earlier in the season
  Sights & Scenes p. 54       from the south-west, before the UTAH letters and the south deck
MCL JWpic-000118 shows the roof over the south parapet from the Idaho Building's porch: a low hip with a louvred gablet.
The commissioners' report (JWpic-001192) gives the skylight, the mill annex and the "broad veranda across three sides".

Assumed (no photo): the north side (the south's mirror), the back wall's windows, how far back the side decks run, the
skylight's size, and everything about the rooms behind and the Concentrating Mill except their Sanborn outlines.

Frame (feet): x = plan u (along the front, north), y up from the ground at the porch, z = plan v (to the back).
Writes ../out/utah.glb and ../out/placement.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere  # noqa: E402
import plan  # noqa: E402

D = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
GRADE = 50.0                       # the lawn: the Sanborn's circled 50 off the north front corner (city datum)
# The bench the building stands on, plan (u, v). The survey under the fair DEM falls from 55 ft at the south end to 37 at the
# north, but the photos show level lawn and the commissioners say the point was cut down several feet. Its edges are read
# from the photos (level lawn 45 ft out in front at the south end; the steep turf bank behind the Utah Literature booth) and
# otherwise drawn just clear of the building; terrain_cuts.py runs the banks out over 30 ft.
BENCH = [(-14, -46), (-.5, -48.5), (15, -48), (32, -46), (50, -42), (68, -36.5), (86, -29.5), (102.6, -20), (117, -8.5), (126, 2), (129, 24), (129, 50), (117, 64), (108, 76), (82, 122), (12, 122), (-14, 76)]      # out to the road round the knoll (lakefront-model terraces.BOWL_TOP)
FL = 1.2                           # the porch floor above the lawn (JWpic-000117: two low steps)
W, PD = plan.W, D['PD']
E = PD + D['DEP']                  # the main block's back wall
Y = lambda h: FL + h               # noqa: E731  a height above the porch floor
CT, CN, RT, CO = Y(D['CT']), Y(D['CN']), Y(D['RT']), D['CO']
HC = D['HC']                       # half a column
STEP = (W - 2 * D['CE']) / 7
COLS = [D['CE'] + i * STEP for i in range(8)]                # from the south
FRONT_W = [D['C1'], D['C2'], D['C3'], W - D['C3'], W - D['C2'], W - D['C1']]
SIDE_W = [25.0, 38.5, 52.0]        # the side windows' centres (Official Photographic 0022, Sights & Scenes)
SIDE_P = [D['S2'], D['S3'], D['S4'], D['S5'], E - 0.6]      # the side parapet's posts
DECK = 12.0                        # the side decks' width (0022: the corner pedestal, u -10.4 to -12.0)

MATS = {
    'wall':   ([0.90, 0.88, 0.82, 1], 0.95),   # white plaster
    'trim':   ([0.95, 0.94, 0.90, 1], 0.8),
    'shade':  ([0.80, 0.78, 0.72, 1], 0.9),    # recessed panels
    'glass':  ([0.13, 0.15, 0.17, 1], 0.25),
    'sky':    ([0.50, 0.58, 0.62, 1], 0.2),    # the skylight's glazing
    'dark':   ([0.20, 0.19, 0.18, 1], 0.8),
    'roof':   ([0.40, 0.39, 0.37, 1], 0.95),
    'step':   ([0.70, 0.66, 0.58, 1], 0.9),    # the porch's boards
    'pole':   ([0.94, 0.94, 0.91, 1], 0.6),
    'bulb':   ([0.99, 0.97, 0.88, 1], 0.3),
    'tub':    ([0.42, 0.33, 0.24, 1], 0.9),
    'leaf':   ([0.27, 0.40, 0.20, 1], 1.0),
    'flag':   ([0.70, 0.16, 0.18, 1], 0.9),
    'flagw':  ([0.93, 0.92, 0.88, 1], 0.9),
    'flagb':  ([0.18, 0.22, 0.45, 1], 0.9),
    'mill':   ([0.84, 0.82, 0.76, 1], 0.95),   # the annex and mill: painted boards (assumed)
}


class Wall:
    """A wall plane: axis 'z' faces -z (sign -1) or +z at z = c; axis 'x' faces -x or +x at x = c. s runs along it."""
    def __init__(self, m, axis, c, sign):
        self.m, self.axis, self.c, self.sign = m, axis, c, sign

    def box(self, mat, s0, s1, y0, y1, o0, o1):
        a, b = sorted((self.c + self.sign * o0, self.c + self.sign * o1))
        if self.axis == 'z':
            self.m.box(mat, s0, s1, y0, y1, a, b)
        else:
            self.m.box(mat, a, b, y0, y1, s0, s1)

    def bar(self, mat, p, q, w, o0, o1):
        """A straight strip of width w between (s, y) points, standing o0..o1 off the wall."""
        p, q = np.array(p, float), np.array(q, float)
        t = (q - p) / np.linalg.norm(q - p); n = np.array([-t[1], t[0]]) * w / 2
        c = [p - n, q - n, q + n, p + n]
        P = lambda k, o: ((k[0], k[1], self.c + self.sign * o) if self.axis == 'z' else (self.c + self.sign * o, k[1], k[0]))
        want = np.array([0, 0, self.sign]) if self.axis == 'z' else np.array([self.sign, 0, 0])
        for o, d in ((o1, 1), (o0, -1)):
            f = [P(k, o) for k in c]
            if np.dot(np.cross(np.subtract(f[1], f[0]), np.subtract(f[2], f[0])), want * d) < 0:
                f = f[::-1]
            self.m.poly(mat, f)
        for i in range(4):
            a, b = c[i], c[(i + 1) % 4]
            self.m.poly(mat, [P(a, o0), P(b, o0), P(b, o1), P(a, o1)], two_sided=True)


def lower_window(w, s, base=FL):
    """Casement pair under a transom light, in a wide casing with a moulded hood (all three photos)."""
    hw, sill = D['HW'], base + D['YS']
    top = base + 9.9
    w.box('trim', s - hw, s + hw, sill, top, 0, 0.14)
    w.box('glass', s - hw + .55, s + hw - .55, sill + .45, base + 7.35, 0, 0.17)
    w.box('glass', s - hw + .55, s + hw - .55, base + 7.75, top - .5, 0, 0.17)
    w.box('trim', s - .16, s + .16, sill + .45, base + 7.35, 0, 0.24)
    for a in (-1, 1):                                                    # the casements' own frames
        c = s + a * (hw - .55) / 2; q = (hw - .55) / 2 - .16
        for x in (c - q, c + q):
            w.box('trim', x - .1, x + .1, sill + .45, base + 7.35, 0, 0.21)
        w.box('trim', c - q, c + q, sill + .45, sill + .68, 0, 0.21); w.box('trim', c - q, c + q, base + 7.12, base + 7.35, 0, 0.21)
    w.box('trim', s - hw - .1, s + hw + .1, top, top + .5, 0, 0.2)
    w.box('trim', s - hw - .3, s + hw + .3, top + .5, top + .72, 0, 0.42)
    w.box('trim', s - hw - .5, s + hw + .5, top + .72, top + 1.0, 0, 0.62)
    w.box('trim', s - hw - .2, s + hw + .2, sill - .25, sill, 0, 0.35)


def upper_window(w, s):
    y0, y1 = Y(D['US']), Y(D['US'] + 5.55)
    w.box('trim', s - 2.65, s + 2.65, y0, y1 + .1, 0, 0.12)
    w.box('glass', s - 2.25, s + 2.25, y0 + .25, y1 - .2, 0, 0.15)
    w.box('trim', s - .14, s + .14, y0 + .25, y1 - .2, 0, 0.22)
    for x in (-2.15, 2.15):
        w.box('trim', s + x - .1, s + x + .1, y0 + .25, y1 - .2, 0, 0.19)
    w.box('trim', s - 2.9, s + 2.9, y0 - .3, y0, 0, 0.4)


def panel(w, s0, s1, y0, y1, o):
    """A sunk panel shown as a thin moulding round a slightly darker field."""
    w.box('shade', s0, s1, y0, y1, 0, o)
    for a, b, c, d in ((s0, s0 + .09, y0, y1), (s1 - .09, s1, y0, y1), (s0, s1, y0, y0 + .09), (s0, s1, y1 - .09, y1)):
        w.box('trim', a, b, c, d, 0, o + .05)


def column(m, x):
    z0, z1 = 0.0, 2 * HC
    c = (z0 + z1) / 2
    def sq(mat, h, a, b):
        m.box(mat, x - h, x + h, a, b, c - h, c + h)
    sq('trim', HC + .28, FL, FL + .55); sq('trim', HC + .14, FL + .55, FL + .85)
    sq('trim', HC, FL + .85, CT - 1.5)
    sq('trim', HC + .1, CT - 1.5, CT - 1.32); sq('trim', HC, CT - 1.32, CT - .72)
    sq('trim', HC + .16, CT - .72, CT - .45); sq('trim', HC + .3, CT - .45, CT - .22); sq('trim', HC + .42, CT - .22, CT)
    for w, s in ((Wall(m, 'z', z0, -1), x), (Wall(m, 'z', z1, 1), x), (Wall(m, 'x', x - HC, -1), c), (Wall(m, 'x', x + HC, 1), c)):
        panel(w, s - HC + .3, s + HC - .3, FL + 1.3, CT - 1.9, 0.02)


def entablature(m):
    """Architrave, frieze, dentils and cornice round the front and both sides (and, assumed, the back)."""
    x0, x1, z0, z1 = -0.4, W + 0.4, -0.1, E + 0.4
    def ring(mat, y0, y1, o, t=1.6):
        for a in ((x0 - o, x1 + o, z0 - o, z0 + t), (x0 - o, x1 + o, z1 - t, z1 + o), (x0 - o, x0 + t, z0 + t, z1 - t), (x1 - t, x1 + o, z0 + t, z1 - t)):
            m.box(mat, a[0], a[1], y0, y1, a[2], a[3])
    ring('trim', CT, CT + .55, 0.0, 2.2); ring('trim', CT + .55, CT + 1.5, 0.06, 2.2)
    ring('trim', CT + 1.5, CT + 1.65, 0.16)
    ring('trim', CT + 1.65, CT + 2.3, 0.10)
    ring('trim', CT + 2.3, CT + 2.55, CO - 0.9)
    ring('trim', CT + 2.55, CN - .45, CO - 0.4)
    ring('trim', CN - .45, CN - .2, CO - 0.2); ring('trim', CN - .2, CN, CO - 0.1)
    yd0, yd1 = CT + 1.75, CT + 2.3
    for w, a, b in ((Wall(m, 'z', z0, -1), x0, x1), (Wall(m, 'x', x0, -1), z0, z1), (Wall(m, 'x', x1, 1), z0, z1)):
        n = int((b - a) / 0.36)
        for i in range(n):                                               # dentils, about three to a lamp (117)
            s = a + (b - a) * (i + .5) / n
            w.box('trim', s - .1, s + .1, yd0, yd1, 0.1, 0.42)
        n = round((b - a) / (STEP / 11))                                 # eleven lamps to a bay (117)
        for i in range(n):
            s = a + (b - a) * (i + .5) / n
            p = (s, CT + 1.98, w.c + w.sign * 1.0) if w.axis == 'z' else (w.c + w.sign * 1.0, CT + 1.98, s)
            sphere(m, 'bulb', p, 0.13, seg=6, rings=4)
            q = (p[0], CT + 2.3, p[2])
            m.cyl('dark', (p[0], CT + 2.1, p[2]), q, 0.05, seg=4, cap=None)


def rail_bay(w, s0, s1, y0, y1, off):
    """One bay of the roof's railing: slats, an X in an elongated hexagon in the middle third, slats (117)."""
    w.box('trim', s0, s1, y1 - .22, y1, off - .22, off + .06); w.box('trim', s0, s1, y0, y0 + .22, off - .2, off)
    L = s1 - s0; a, b = s0 + L * .34, s0 + L * .66
    lo, hi = y0 + .22, y1 - .22
    for p, q in ((s0, a), (b, s1)):
        n = max(2, round((q - p) / .34))
        for i in range(n + 1):
            x = p + (q - p) * i / n
            w.box('trim', x - .075, x + .075, lo, hi, off - .13, off - .05)
    P = lambda u, v: (a + (b - a) * u, lo + (hi - lo) * v)
    for x in (a, b):
        w.box('trim', x - .09, x + .09, lo, hi, off - .16, off)
    hexa = [(0, .5), (.25, .8), (.75, .8), (1, .5), (.75, .2), (.25, .2)]
    for u, v in [((0, 0), (1, 1)), ((0, 1), (1, 0))] + list(zip(hexa, hexa[1:] + hexa[:1])):
        w.bar('trim', P(*u), P(*v), .13, off - .14, off - .04)


def post(m, x, z, h=0.95):
    m.box('trim', x - h, x + h, CN, RT - .22, z - h, z + h)
    m.box('trim', x - h - .14, x + h + .14, RT - .22, RT, z - h - .14, z + h + .14)
    for w, s in ((Wall(m, 'z', z - h, -1), x), (Wall(m, 'x', x - h, -1), z), (Wall(m, 'x', x + h, 1), z)):
        panel(w, s - h + .32, s + h - .32, CN + .45, RT - .6, 0.02)


def x_rail(w, s0, s1, y0, off=0.0, n=4):
    """The porch railing: broad top rail, thin bottom rail, a row of X's between them, small feet (117, 0022)."""
    top = y0 + 2.5
    w.box('trim', s0, s1, top - .28, top, off - .22, off + .22); w.box('trim', s0, s1, y0 + .15, y0 + .32, off - .1, off + .1)
    lo, hi = y0 + .3, top - .26
    for i in range(n):
        a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
        w.bar('trim', (a, lo), (b, hi), .17, off - .08, off + .08); w.bar('trim', (a, hi), (b, lo), .17, off - .08, off + .08)
        w.box('trim', b - .1, b + .1, y0, y0 + .2, off - .1, off + .1) if i < n - 1 else None


def fronds(m, x, y, z, r, n, seed, lift=0.9):
    rng = np.random.default_rng(seed)
    for k in range(n):
        a = 2 * math.pi * (k + rng.uniform(-.25, .25)) / n; rr = r * rng.uniform(.8, 1.1); up = lift * r * rng.uniform(.6, 1.2)
        d = np.array([math.cos(a), math.sin(a)]); s = np.array([-d[1], d[0]]) * r * .11
        pts = [(0.0, 0.0), (.45 * rr, up), (rr, up * .55)]
        for (r0, h0), (r1, h1), w0, w1 in ((pts[0], pts[1], .4, 1.0), (pts[1], pts[2], 1.0, .1)):
            A, B = np.array([x, z]) + d * r0, np.array([x, z]) + d * r1
            m.poly('leaf', [(A[0] - s[0] * w0, y + h0, A[1] - s[1] * w0), (B[0] - s[0] * w1, y + h1, B[1] - s[1] * w1),
                            (B[0] + s[0] * w1, y + h1, B[1] + s[1] * w1), (A[0] + s[0] * w0, y + h0, A[1] + s[1] * w0)], two_sided=True)


def tub(m, x, z, seed):
    """A square flared tub with a palm on a parapet post (117)."""
    a, b, h = .52, .68, 1.15
    lo = [(x - a, RT, z - a), (x + a, RT, z - a), (x + a, RT, z + a), (x - a, RT, z + a)]
    hi = [(x - b, RT + h, z - b), (x + b, RT + h, z - b), (x + b, RT + h, z + b), (x - b, RT + h, z + b)]
    for i in range(4):
        j = (i + 1) % 4
        m.poly('tub', [lo[i], lo[j], hi[j], hi[i]], two_sided=True)
    m.poly('leaf', hi[::-1])
    m.cyl('tub', (x, RT + h, z), (x, RT + h + .7, z), .1, seg=5, cap=None)
    fronds(m, x, RT + h + .7, z, 1.7, 11, seed)


def urn(m, x, z, seed):
    """The big white garden urns either side of the steps, planted (117, 0022)."""
    m.box('trim', x - 1.15, x + 1.15, 0, FL - .05, z - 1.15, z + 1.15)
    prof = [(.72, 0), (.72, .18), (.42, .35), (.32, .75), (.55, 1.0), (1.0, 1.35), (1.12, 1.85), (1.02, 2.05), (1.32, 2.2), (1.32, 2.4)]
    n = 18; y0 = FL - .05
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for k in range(n):
            a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            m.poly('trim', [(x + r0 * math.cos(a), y0 + h0, z + r0 * math.sin(a)), (x + r1 * math.cos(a), y0 + h1, z + r1 * math.sin(a)),
                            (x + r1 * math.cos(b), y0 + h1, z + r1 * math.sin(b)), (x + r0 * math.cos(b), y0 + h0, z + r0 * math.sin(b))])
    top = y0 + 2.4
    m.poly('leaf', [(x + 1.25 * math.cos(-2 * math.pi * k / n), top - .05, z + 1.25 * math.sin(-2 * math.pi * k / n)) for k in range(n)])
    rng = np.random.default_rng(seed)
    for k in range(9):
        a = 2 * math.pi * k / 9
        sphere(m, 'leaf', (x + .8 * math.cos(a), top + rng.uniform(.05, .3), z + .8 * math.sin(a)), .42, seg=6, rings=4)
    fronds(m, x, top + .4, z, 2.6, 6, seed, lift=1.1)


LETTERS = {   # centre-line strokes in a unit box, x to the reader's right (JWpic-000117)
    'U': [((0, 1), (0, .2)), ((0, .2), (.28, 0)), ((.28, 0), (.72, 0)), ((.72, 0), (1, .2)), ((1, .2), (1, 1))],
    'T': [((0, 1), (1, 1)), ((.5, 1), (.5, 0))],
    'A': [((0, 0), (.4, 1)), ((.4, 1), (.6, 1)), ((.6, 1), (1, 0)), ((.17, .3), (.83, .3))],
    'H': [((0, 0), (0, 1)), ((1, 0), (1, 1)), ((0, .52), (1, .52))],
}


def letters(m):
    """UTAH in lamp-studded letters on the centre panel: 4.2 ft high, u 52.4 to 37.9 (probed in 117)."""
    w = Wall(m, 'z', 0.45, -1)
    st, y0, y1 = .68, RT + .02, RT + 4.25
    left, right = 52.1, 38.2
    lw = 2.75; pitch = (left - right - lw) / 3
    for i, ch in enumerate('UTAH'):
        x0 = left - i * pitch - st / 2; ww = lw - st
        P = lambda p: np.array([x0 - p[0] * ww, y0 + st / 2 + p[1] * (y1 - y0 - st)])
        for j, (a, b) in enumerate(LETTERS[ch]):
            p, q = P(a), P(b); L = np.linalg.norm(q - p); t = (q - p) / L
            w.bar('trim', p - t * st / 2, q + t * st / 2, st, -.12, .12 + .004 * j)
            n = max(1, round(L / .56))
            for k in range(n + 1):
                c = p + (q - p) * k / n
                sphere(m, 'bulb', (c[0], c[1], .45 - .25), .1, seg=6, rings=4)
    for i in range(4):                                                   # the stays behind
        x = left - lw / 2 - i * pitch
        m.cyl('dark', (x, RT + 3.2, .6), (x, CN, 4.0), .06, seg=5, cap=None)


def flagstaff(m, x, z):
    top = Y(43.3)
    m.box('trim', x - .7, x + .7, RT, RT + .35, z - .7, z + .7)
    m.box('trim', x - .42, x + .42, RT + .35, RT + 1.7, z - .42, z + .42)
    m.cyl('pole', (x, RT + 1.7, z), (x, top, z), .13, seg=8, cap='pole'); sphere(m, 'pole', (x, top + .2, z), .24, seg=8, rings=5)
    # the flag hanging limp along its staff (117)
    f0, drop, wide = top - 1.2, 9.0, 1.7
    for k in range(7):
        a, b = wide * k / 7, wide * (k + 1) / 7
        zz = lambda q: z - .15 - .25 * math.sin(q * 6)
        m.poly('flag' if k % 2 == 0 else 'flagw', [(x - .15 - a * .5, f0 - a * 1.1, zz(a)), (x - .15 - b * .5, f0 - b * 1.1, zz(b)),
               (x - .15 - b, f0 - drop - b * .4, zz(b) - .3), (x - .15 - a, f0 - drop - a * .4, zz(a) - .3)], two_sided=True)
    m.poly('flagb', [(x - .16, f0, z - .5), (x - .9, f0 - 1.5, z - .5), (x - 1.1, f0 - 4.6, z - .6), (x - .16, f0 - 3.6, z - .6)], two_sided=True)


def hip_roof(m):
    """The low hip behind the parapet, its louvred gablets and the skylight along its ridge (118; the report)."""
    x0, x1, z0, z1 = 1.2, W - 1.2, PD + .8, E - 1.0
    y0, y1 = CN - .1, CN + 7.6
    zc, run = (z0 + z1) / 2, (z1 - z0) / 2
    f = .80                                                              # the hips stop here; the gablet stands above
    hx, hz, hy = run * f, run * f, y0 + (y1 - y0) * f
    A, B = x0 + hx, x1 - hx
    q = lambda *p: m.poly('roof', list(p), two_sided=True)
    q((x0, y0, z0), (A, hy, z0 + hz), (B, hy, z0 + hz), (x1, y0, z0)); q((x1, y0, z1), (B, hy, z1 - hz), (A, hy, z1 - hz), (x0, y0, z1))
    q((x0, y0, z1), (A, hy, z1 - hz), (A, hy, z0 + hz), (x0, y0, z0)); q((x1, y0, z0), (B, hy, z0 + hz), (B, hy, z1 - hz), (x1, y0, z1))
    a, b = A - .6, B + .6
    q((a, hy, z0 + hz), (a, y1, zc), (b, y1, zc), (b, hy, z0 + hz)); q((b, hy, z1 - hz), (b, y1, zc), (a, y1, zc), (a, hy, z1 - hz))
    for x, s in ((A, -1), (B, 1)):
        m.poly('wall', [(x, hy, z0 + hz), (x, hy, z1 - hz), (x, y1, zc)], two_sided=True)
        m.poly('dark', [(x + s * .06, hy + .25, zc - 2.4), (x + s * .06, hy + .25, zc + 2.4), (x + s * .06, y1 - .55, zc)], two_sided=True)
    sl = lambda z: y0 + (y1 - y0) * (1 - abs(z - zc) / run)
    for sgn in (-1, 1):                                                  # skylight: glazed panels either side of the ridge
        p0, p1 = zc + sgn * .5, zc + sgn * 9.0
        for k in range(8):
            s0, s1 = 30 + (W - 60) * k / 8 + .12, 30 + (W - 60) * (k + 1) / 8 - .12
            m.poly('sky', [(s0, sl(p0) + .14, p0), (s1, sl(p0) + .14, p0), (s1, sl(p1) + .14, p1), (s0, sl(p1) + .14, p1)], two_sided=True)
        for k in range(9):
            s = 30 + (W - 60) * k / 8
            m.cyl('trim', (s, sl(p0) + .1, p0), (s, sl(p1) + .1, p1), .13, seg=5, cap='trim')


def door(m, w):
    """Double doors between sidelights under a barred transom and one long hood (0022)."""
    c, h = W / 2, 5.75
    w.box('trim', c - h, c + h, FL, Y(9.9), 0, .16)
    for a, b in ((-5.2, -3.45), (3.45, 5.2)):
        w.box('glass', c + a, c + b, Y(2.3), Y(7.3), 0, .2); w.box('glass', c + a, c + b, Y(7.75), Y(9.4), 0, .2)
        panel(w, c + a, c + b, Y(.4), Y(2.0), .18)
    for a, b in ((-3.0, -.08), (.08, 3.0)):
        w.box('glass', c + a, c + b, Y(7.75), Y(9.4), 0, .2)
        w.box('shade', c + a, c + b, FL, Y(7.3), 0, .2)
        w.box('glass', c + a + .55, c + b - .55, Y(2.5), Y(6.8), 0, .23)
    w.box('trim', c - h - .1, c + h + .1, Y(9.9), Y(10.4), 0, .22); w.box('trim', c - h - .3, c + h + .3, Y(10.4), Y(10.62), 0, .44)
    w.box('trim', c - h - .5, c + h + .5, Y(10.62), Y(10.9), 0, .64)


def annex(m):
    """The one-storey rooms behind, the passage and the Concentrating Mill: Sanborn outlines, heights assumed."""
    def block(u0, u1, v0, v1, h, rise, along='u'):
        m.box('mill', u0, u1, -2, h, v0, v1)
        o = .7
        if rise == 0:
            m.box('roof', u0 - .3, u1 + .3, h, h + .3, v0, v1 + .3); return
        vc = (v0 + v1) / 2
        m.poly('roof', [(u0 - o, h, v0 - o), (u0 - o, h + rise, vc), (u1 + o, h + rise, vc), (u1 + o, h, v0 - o)], two_sided=True)
        m.poly('roof', [(u1 + o, h, v1 + o), (u1 + o, h + rise, vc), (u0 - o, h + rise, vc), (u0 - o, h, v1 + o)], two_sided=True)
        for u in (u0, u1):
            m.poly('mill', [(u, h, v0), (u, h, v1), (u, h + rise, vc)], two_sided=True)
    block(25.8, 68.5, E, 78.4, 11.5, 0); block(40.8, 53.9, 78.4, 86.6, 10.5, 0); block(23.1, 70.8, 86.4, 116.2, 19.0, 4.5)
    def win(w, s, y0, y1, h=1.6):
        w.box('trim', s - h - .3, s + h + .3, y0 - .3, y1 + .3, 0, .12); w.box('glass', s - h, s + h, y0, y1, 0, .16)
        w.box('trim', s - .08, s + .08, y0, y1, 0, .2); w.box('trim', s - h, s + h, (y0 + y1) / 2 - .08, (y0 + y1) / 2 + .08, 0, .2)
    for c, s in ((25.8, -1), (68.5, 1)):
        win(Wall(m, 'x', c, s), 73.0, 4, 8.5)
    b = Wall(m, 'z', 116.2, 1)
    for s in (31, 39, 55, 63):
        win(b, s, 4, 8.5); win(b, s, 12, 16)
    b.box('trim', 43.4, 50.6, 0, 9.4, 0, .12); b.box('shade', 44, 50, 0, 9, 0, .16); b.box('trim', 46.9, 47.1, 0, 9, 0, .2)
    for c, s in ((23.1, -1), (70.8, 1)):
        for v in (93, 101.3, 109.6):
            win(Wall(m, 'x', c, s), v, 4, 8.5); win(Wall(m, 'x', c, s), v, 12, 16)


def build():
    m = Mesh(MATS)
    # ---- the main block, the porch floor and the side decks
    m.box('wall', 0, W, -3, CT + 1.6, PD, E)
    m.box('trim', -.12, W + .12, FL, FL + .7, PD - .12, E + .12)
    m.box('step', -DECK, W + DECK, FL - .2, FL, -.45, PD); m.box('trim', -DECK + .2, W + DECK - .2, -3, FL - .2, -.2, PD)
    for a, b in ((-DECK, 0), (W, W + DECK)):
        m.box('step', a, b, FL - .2, FL, PD, E); m.box('trim', a + .2, b - .2, -3, FL - .2, PD, E)
    s0, s1 = COLS[3] + .2, COLS[4] - .2
    m.box('step', s0, s1, -1, .92, -1.7, -.2); m.box('step', s0, s1, -1, .64, -3.0, -1.7)      # clear of the drawn lawn, which lies .35 up
    front, south, north, back = Wall(m, 'z', PD, -1), Wall(m, 'x', 0, -1), Wall(m, 'x', W, 1), Wall(m, 'z', E, 1)
    for s in FRONT_W:
        lower_window(front, s); upper_window(front, s)
    upper_window(front, W / 2); door(m, front)
    for w in (south, north):
        for s in SIDE_W:
            lower_window(w, s); upper_window(w, s)
    for s in (9, 19, 47, 72.5, 82.5):
        upper_window(back, s)
    for s in (9, 19, 82.5):
        lower_window(back, s)
    # ---- the porch: columns, ceiling, the frieze board under it
    for x in COLS:
        column(m, x)
    m.box('trim', 1.6, W - 1.6, CT + 1.2, CT + 1.4, 1.5, PD)
    m.box('trim', 0, W, CT, CT + 1.2, PD - .1, PD)
    entablature(m)
    m.box('roof', -.4 - CO + .4, W + .4 + CO - .4, CN - .12, CN + .03, -.1 - CO + .4, E + .4 + CO - .4)
    # ---- the parapet: posts over the columns, railing between, a solid panel under the letters
    pz = .95
    for i, x in enumerate(COLS):
        post(m, x, pz)
        if i < 7:
            a, b = x + .95, COLS[i + 1] - .95
            w = Wall(m, 'z', pz, -1)
            if i == 3:
                w.box('trim', a, b, CN, RT - .12, -.2, .55); w.box('trim', a, b, RT - .22, RT, -.3, .75)
                panel(Wall(m, 'z', pz - .55, -1), a + .5, b - .5, CN + .5, RT - .75, 0.03)
            else:
                rail_bay(w, a, b, CN + .05, RT - .12, .3)
    for x, sgn in ((COLS[0], -1), (COLS[7], 1)):
        prev = pz
        for z in SIDE_P:
            post(m, x, z); rail_bay(Wall(m, 'x', x, sgn), prev + .95, z - .95, CN + .05, RT - .12, .3); prev = z
    letters(m); hip_roof(m)
    for i in (2, 5):
        flagstaff(m, COLS[i], pz)
    for k, i in enumerate((0, 1, 6, 7)):
        tub(m, COLS[i], pz, k)
    tub(m, COLS[0], SIDE_P[0], 9)
    # ---- the railings: seven bays less the steps, the side decks and their corner pedestals
    w = Wall(m, 'z', .55, -1)
    for i in range(7):
        if i != 3:
            x_rail(w, COLS[i] + HC, COLS[i + 1] - HC, FL)
    for sgn, edge in ((-1, 0.0), (1, W)):
        px = edge + sgn * (DECK - .8)
        for z in (.55, E - .8):
            m.box('trim', px - .95, px + .95, FL, FL + .5, z - .95, z + .95); m.box('trim', px - .8, px + .8, FL + .5, FL + 2.7, z - .8, z + .8)
            m.box('trim', px - 1.0, px + 1.0, FL + 2.7, FL + 3.0, z - 1.0, z + 1.0)
        panel(Wall(m, 'z', .55 - .8, -1), px - .5, px + .5, FL + .8, FL + 2.4, .03)
        end = COLS[0] - HC if sgn < 0 else COLS[7] + HC
        a, b = sorted((px - sgn * .8, end)); x_rail(w, a, b, FL, n=4)
        x_rail(Wall(m, 'x', px, sgn), .55 + .8, E - 1.6, FL, n=24)
        a, b = sorted((px - sgn * .8, edge)); x_rail(Wall(m, 'z', E - .8, 1), a, b, FL, n=4)
        x = edge + sgn * .22                                             # the downpipe by the porch, cranked out to the gutter
        m.cyl('trim', (x, FL, PD + .7), (x, CT, PD + .7), .17, seg=8, cap=None)
        m.cyl('trim', (x, CT, PD + .7), (edge + sgn * 1.6, CT + 2.5, PD + 2.0), .17, seg=8, cap=None)
    for k, x in enumerate((s0 - .6, s1 + .6)):
        urn(m, x, -1.75, 20 + k)
    annex(m)
    return m


def main():
    m = build()
    tris, nbytes = write_glb(m, ROOT / 'out' / 'utah.glb', 0.0, 'utah', 'utah-model/build_utah.py')
    print('triangles', tris, 'bytes', nbytes)
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': "GLB origin = plan (u 0, v 0): the south wall's line at the columns' front faces, at GRADE",
            'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2),
            'glb_axes': 'GLB +X = plan u (along the front, north), +Y up, +Z = plan v (toward the back, east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': "the lawn in front (Sanborn sheet 1, circled 50 beside the building; city datum)",
            'grade_polygons_2913': [[[round(c, 2) for c in plan.to_world(*p)] for p in BENCH]],
            'heights_ft_above_grade': {'porch_floor': FL, 'capitals': round(CT, 2), 'cornice': round(CN, 2), 'parapet_posts': round(RT, 2),
                                       'letters_top': round(RT + 4.25, 2), 'flagstaffs': round(Y(43.3), 2)},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 91 (June 1905 Sanborn sheet 1)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

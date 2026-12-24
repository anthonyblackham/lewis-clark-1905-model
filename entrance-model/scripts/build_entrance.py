"""Parametric model of the 1905 main entrance group (Lewis and Clark Exposition): the curved Ionic colonnade round the
entrance plaza, lettered WESTWARD THE COURSE OF EMPIRE TAKES ITS WAY, with its balustrade, urns and flags; the
Administration Building at its south-west end; the Administration Restaurant beside it; the entrance row (fire station,
photo gallery, express office) with its lookout tower at the north-east end; and the main gate's row of turnstile and
ticket booths with its gate house.

Plan: scripts/plan.py (the June 1905 Sanborn: features 369, 370, 84, 101, 68). Heights: a joint camera match of the
1905 Sights and Scenes view and MCL JWpic-000122 (scripts/camera_match.py) for the Administration Building and the
columns; the rest read against them from PDX768 and UO PH037 b228_00010. See README.md.
Writes ../out/entrance.glb and ../out/placement.json.

Frame (feet): x east, z south, y up from GRADE, origin at the centre of the colonnade's arc. GLB in metres.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, newell, signed_area, write_glb  # noqa: E402
import plan  # noqa: E402

GRADE = 93.1                 # the plaza at the origin (1896 city datum): a plane fitted to the fair model's ground
SLOPE_X, SLOPE_Z = -0.0226, 0.0313   # its fall: down to the east and to the north (about 8 ft over the plaza)
COL_W = 18.0                 # the colonnade's depth (Sanborn 370, median 18.0)
ROW_IN = 2.2                 # each column row's centre in from the colonnade's faces
BAY = 10.5                   # column spacing along the centreline (GP013, PDX768)
END = 4.0                    # the end piers
CH = 19.0                    # the columns, base to the top of the capitals (camera match 17-20; GP013)
AE = 24.0                    # the Administration Building's wall top (camera match 22.7-27.5)
A_PITCH = 0.7                # its roof: about 14 ft of rise over 20 (ridge about 38; camera match 40-44)
REST_BASE = 106.0 - GRADE    # the restaurant on its lawn (fair model ground, key 154)
RE = 23.0                    # its wall top
R_PITCH = 0.55
GATE_D = 8.0                 # the gate row's depth (Sanborn 369)

MATS = {
    'stucco':  ([0.93, 0.92, 0.88, 1], 0.9),
    'trim':    ([0.97, 0.96, 0.93, 1], 0.8),
    'plinth':  ([0.80, 0.78, 0.73, 1], 0.9),
    'shade':   ([0.62, 0.61, 0.58, 1], 0.9),
    'ceiling': ([0.85, 0.84, 0.80, 1], 0.9),
    'leads':   ([0.55, 0.55, 0.53, 1], 0.9),
    'letter':  ([0.45, 0.43, 0.40, 1], 0.9),
    'roof':    ([0.62, 0.63, 0.62, 1], 0.6),    # grey standing-seam metal (photos)
    'roofdark': ([0.30, 0.29, 0.28, 1], 0.8),
    'roofadmin': ([0.25, 0.27, 0.24, 1], 0.75),  # the Administration Building's dark roof (colour panorama, author)
    'roofred': ([0.62, 0.22, 0.15, 1], 0.7),    # the fire station and its tower (author, colour views)   # the restaurant's dark roof (PDX768)
    'ridge':   ([0.50, 0.50, 0.49, 1], 0.6),
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'dark':    ([0.16, 0.15, 0.14, 1], 1.0),
    'post':    ([0.25, 0.24, 0.22, 1], 0.8),
    'awnred':  ([0.66, 0.18, 0.16, 1], 0.9),
    'awnwhite': ([0.94, 0.92, 0.86, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'flagred': ([0.70, 0.13, 0.15, 1], 0.9),
    'flagwhite': ([0.95, 0.95, 0.93, 1], 0.9),
    'flagblue': ([0.14, 0.18, 0.42, 1], 0.9),
    'grass':   ([0.33, 0.42, 0.24, 1], 1.0),
    'ground':  ([0.62, 0.58, 0.50, 1], 1.0),
}


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    q = []
    for p in pts:                                   # drop repeated corners (a square hip's ridge is one point)
        if not q or max(abs(a - b) for a, b in zip(p, q[-1])) > 1e-6:
            q.append(p)
    if len(q) > 1 and max(abs(a - b) for a, b in zip(q[0], q[-1])) <= 1e-6:
        q.pop()
    if len(q) < 3:
        return
    pts = q
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts, two_sided=two)


class Wall:
    """A vertical wall face from a to b (plan x, z) with outward normal n."""
    def __init__(self, a, b, n):
        self.a = np.array(a, float); self.b = np.array(b, float)
        self.len = float(np.linalg.norm(self.b - self.a)); self.t = (self.b - self.a) / self.len
        self.n = np.array(n, float) / np.linalg.norm(n)

    def P(self, s, y, d=0.0):
        p = self.a + self.t * s + self.n * d
        return (p[0], y, p[1])

    def out3(self):
        return np.array([self.n[0], 0, self.n[1]])

    def panel(self, m, mat, sy, d=0.06):
        face(m, mat, [self.P(s, y, d) for s, y in sy], self.out3())

    def block(self, m, mat, s0, s1, y0, y1, d0, d1):
        c = np.array([self.P(s0, y0, d0), self.P(s1, y0, d0), self.P(s1, y0, d1), self.P(s0, y0, d1),
                      self.P(s0, y1, d0), self.P(s1, y1, d0), self.P(s1, y1, d1), self.P(s0, y1, d1)])
        ctr = c.mean(0)
        for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            q = c[list(f)]
            face(m, mat, q, q.mean(0) - ctr)


def rect(m, wall, sc, y0, y1, w, mat='glass', d=0.06):
    wall.panel(m, mat, [(sc - w / 2, y0), (sc + w / 2, y0), (sc + w / 2, y1), (sc - w / 2, y1)], d)


def arch_pts(sc, half, spring, n=12):
    return [(sc + half * math.cos(t), spring + half * math.sin(t)) for t in np.linspace(0, math.pi, n)]


def arched(m, wall, sc, sill, spring, w, mat='glass', d=0.06):
    h = w / 2
    wall.panel(m, mat, [(sc - h, sill), (sc + h, sill)] + arch_pts(sc, h, spring)[1:-1], d)


def bell(m, wall, s, y):
    """A bell hanging in a belfry opening, at its spring."""
    p0 = wall.P(s, y - 0.4, -0.6); p1 = wall.P(s, y - 2.4, -0.6)
    m.cyl('bronze', p0, p1, 0.9, seg=10, cap='bronze')
    m.cyl('bronze', p1, wall.P(s, y - 2.9, -0.6), 1.25, seg=10, cap='bronze')


def dedupe(pts, tol=0.01):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


_GLYPHS = {}


def lettering(m, wall, sc, y0, height, text='CALIFORNIA', mat='plinth', d=0.06, depth=0.25, cols=None):
    """Raised capitals on a wall: the text rasterised with a bold serif face, each pixel row merged into runs."""
    from PIL import Image, ImageDraw, ImageFont
    key = (text, 24)
    if key not in _GLYPHS:
        f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / 'building-kit' / 'fonts' / 'STIXGeneralBol.ttf'), 24)
        l, t, r, b = f.getbbox(text)
        im = Image.new('L', (r - l + 2, b - t + 2), 0)
        ImageDraw.Draw(im).text((1 - l, 1 - t), text, font=f, fill=255)
        _GLYPHS[key] = np.array(im) > 110
    a = _GLYPHS[key]
    h, w = a.shape
    px = height / h
    s0 = sc - w * px / 2
    for r in range(h):
        row = a[r]; c = 0
        while c < w:
            if row[c]:
                e = c
                while e < w and row[e]:
                    e += 1
                y = y0 + (h - 1 - r) * px
                wall.block(m, mat, s0 + c * px, s0 + e * px, y, y + px, d, d + depth)
                c = e
            else:
                c += 1


def dome(m, mat, cx, cz, r, y0, top, n=16, rings=7):
    hgt = top - y0
    az = np.linspace(0, 2 * math.pi, n + 1)
    el = np.linspace(0, math.pi / 2, rings + 1)
    for i in range(n):
        for j in range(rings):
            q = []
            for a, e in ((az[i], el[j]), (az[i + 1], el[j]), (az[i + 1], el[j + 1]), (az[i], el[j + 1])):
                q.append((cx + r * math.cos(e) * math.cos(a), y0 + hgt * math.sin(e), cz + r * math.cos(e) * math.sin(a)))
            if j == rings - 1:
                q = q[:3]
            face(m, mat, q, np.mean(np.array(q), 0) - np.array([cx, y0, cz]))


# ---------------------------------------------------------------- the Oregon Building

def awning(m, w, s, y, wd):
    """A striped canvas awning over a window: a sloping hood and a valance, red and white."""
    n = 9
    for k in range(n):
        s0 = s - wd / 2 + k * wd / n; s1 = s0 + wd / n
        mat = 'awnred' if k % 2 == 0 else 'awnwhite'
        w.panel(m, mat, [(s0, y + 2.0), (s1, y + 2.0), (s1, y - 1.0), (s0, y - 1.0)], 0.1) if False else None
        face(m, mat, [w.P(s0, y + 2.0, 0.1), w.P(s1, y + 2.0, 0.1), w.P(s1, y - 0.6, 3.2), w.P(s0, y - 0.6, 3.2)],
             w.out3() + np.array([0, 1.0, 0]))
        face(m, mat, [w.P(s0, y - 0.6, 3.2), w.P(s1, y - 0.6, 3.2), w.P(s1, y - 1.6, 3.2), w.P(s0, y - 1.6, 3.2)], w.out3())
    for s0 in (s - wd / 2, s + wd / 2):
        face(m, 'awnred', [w.P(s0, y + 2.0, 0.1), w.P(s0, y - 0.6, 3.2), w.P(s0, y - 1.6, 3.2)], np.array([w.t[0], 0, w.t[1]]) * (1 if s0 > s else -1))


def window(m, w, s, y0, y1, wd=4.4, aw=True, hood=False):
    rect(m, w, s, y0 - 0.6, y1 + 0.6, wd + 1.4, 'trim', 0.06)
    rect(m, w, s, y0, y1, wd, 'glass', 0.12)
    rect(m, w, s, (y0 + y1) / 2 - 0.12, (y0 + y1) / 2 + 0.12, wd, 'trim', 0.16)
    rect(m, w, s, y0, y1, 0.25, 'trim', 0.16)
    w.block(m, 'trim', s - wd / 2 - 1.0, s + wd / 2 + 1.0, y0 - 1.1, y0 - 0.5, 0, 0.5)
    if hood:
        w.block(m, 'trim', s - wd / 2 - 1.3, s + wd / 2 + 1.3, y1 + 0.9, y1 + 1.7, 0, 0.9)
    if aw:
        awning(m, w, s, y1 + 0.4, wd + 1.6)


# ---------------------------------------------------------------- shared pieces

def Y(x, z):
    """The plaza's ground at (x, z), above GRADE: a plane fitted to the fair model's ground under the group."""
    return SLOPE_X * x + SLOPE_Z * z


def hiproof(m, c, u, a, b, y, pitch, mat='roof', ov=1.5, cap=None):
    """A hip roof over the rectangle centre c (x, z), long axis u (unit), half-lengths a (along u) and b (across),
    eaves at y; returns the ridge height."""
    u = np.array(u, float) / np.linalg.norm(u); v = np.array([-u[1], u[0]])
    a += ov; b += ov
    c = np.array(c, float)
    P = lambda p, h: (p[0], h, p[1])
    k = [c - a * u - b * v, c + a * u - b * v, c + a * u + b * v, c - a * u + b * v]
    top = y + b * pitch
    if a < b:                                          # square-ish: a pyramid
        r0 = r1 = c
        top = y + a * pitch
    else:
        r0, r1 = c - (a - b) * u, c + (a - b) * u
    face(m, mat, [P(k[0], y), P(k[1], y), P(r1, top), P(r0, top)], (-v[0], 1, -v[1]))
    face(m, mat, [P(k[2], y), P(k[3], y), P(r0, top), P(r1, top)], (v[0], 1, v[1]))
    face(m, mat, [P(k[3], y), P(k[0], y), P(r0, top)], (-u[0], 1, -u[1]))
    face(m, mat, [P(k[1], y), P(k[2], y), P(r1, top)], (u[0], 1, u[1]))
    face(m, 'trim', [P(p, y - 0.05) for p in k], (0, -1, 0))
    for p, r in ((k[0], r0), (k[1], r1), (k[2], r1), (k[3], r0)):
        m.cyl('ridge', P(p, y), P(r, top), 0.25, seg=4, cap=None)
    if a >= b and np.linalg.norm(r1 - r0) > 0.1:
        m.cyl('ridge', P(r0, top), P(r1, top), 0.3, seg=4, cap=None)
    return top


def rect_walls(m, c, u, a, b, y0, y1, mat='stucco'):
    """Four walls of a rectangle (centre c, long axis u, half-lengths a, b) from y0 to y1; returns the Walls,
    each running counter-clockwise seen from above with its outward normal."""
    u = np.array(u, float) / np.linalg.norm(u); v = np.array([-u[1], u[0]]); c = np.array(c, float)
    k = [c - a * u - b * v, c + a * u - b * v, c + a * u + b * v, c - a * u + b * v]
    ns = [-v, u, v, -u]
    walls = []
    for i in range(4):
        w = Wall(tuple(k[i]), tuple(k[(i + 1) % 4]), tuple(ns[i]))
        face(m, mat, [w.P(0, y0), w.P(w.len, y0), w.P(w.len, y1), w.P(0, y1)], w.out3())
        walls.append(w)
    face(m, 'leads', [(p[0], y1 - 0.3, p[1]) for p in k], (0, 1, 0))
    return walls


def flag(m, base, h, sz=4.0, dirn=(1, 0)):
    """A flagpole with a small US flag: red and white stripes, a blue canton."""
    x, y, z = base
    m.cyl('pole', (x, y, z), (x, y + h, z), 0.12, seg=5, cap='pole')
    d = np.array(dirn, float) / np.linalg.norm(dirn)
    L, H = sz * 1.6, sz
    for k in range(7):
        y1 = y + h - 0.2 - k * H / 7; y0 = y1 - H / 7
        p0 = (x, y0, z); p1 = (x + d[0] * L, y0, z + d[1] * L)
        face(m, 'flagred' if k % 2 == 0 else 'flagwhite',
             [p0, p1, (p1[0], y1, p1[2]), (x, y1, z)], (-d[1], 0, d[0]), two=True)
    face(m, 'flagblue', [(x, y + h - 0.2 - H * 4 / 7, z), (x + d[0] * L * .45, y + h - 0.2 - H * 4 / 7, z + d[1] * L * .45),
                         (x + d[0] * L * .45, y + h - 0.15, z + d[1] * L * .45), (x, y + h - 0.15, z)], (-d[1], 0, d[0]), two=True)


def bay_windows(m, w, n, s0, s1, y0, y1, wd, arched_top=False, aw=True, skip=()):
    """n windows evenly along a wall from s0 to s1."""
    for i in range(n):
        if i in skip:
            continue
        s = s0 + (i + 0.5) * (s1 - s0) / n
        rect(m, w, s, y0 - 0.5, y1 + 0.5, wd + 1.0, 'trim', 0.05)
        if arched_top:
            arched(m, w, s, y0, y1 - wd / 2, wd, 'glass', 0.1)
        else:
            rect(m, w, s, y0, y1, wd, 'glass', 0.1)
        if aw:
            awning(m, w, s, y1 + 0.3, wd + 1.2)


# ---------------------------------------------------------------- the colonnade

def centreline():
    d = json.load(open(ROOT / 'data' / 'colonnade_centreline.json'))
    c = np.array(d['centre_xz'], float)
    t = np.linspace(0, 1, len(c))
    px, pz = np.polyfit(t, c[:, 0], 3), np.polyfit(t, c[:, 1], 3)
    tt = np.linspace(0, 1, 400)
    pts = np.c_[np.polyval(px, tt), np.polyval(pz, tt)]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]
    return pts, s


class Path2:
    """Arc-length lookups along the colonnade's centreline: point, tangent and the normal toward the plaza."""
    def __init__(self):
        self.p, self.s = centreline()
        self.L = self.s[-1]

    def at(self, s):
        s = min(max(s, 0), self.L)
        x = np.interp(s, self.s, self.p[:, 0]); z = np.interp(s, self.s, self.p[:, 1])
        i = min(np.searchsorted(self.s, s), len(self.s) - 1); i = max(i, 1)
        t = self.p[i] - self.p[i - 1]; t /= np.linalg.norm(t)
        n = np.array([-t[1], t[0]])
        if np.dot(n, -np.array([x, z])) < 0:          # toward the plaza (the arc's centre side)
            n = -n
        return np.array([x, z]), t, n


def colonnade(m):
    P = Path2()
    L = P.L
    half = COL_W / 2
    n_bay = int(round((L - 2 * END) / BAY))
    bay = (L - 2 * END) / n_bay
    stations = [END + i * bay for i in range(n_bay + 1)]
    top_col = CH
    for s in stations:                                # two rows of columns, the plaza row and the back row
        c, t, n = P.at(s)
        for off in (half - ROW_IN, -(half - ROW_IN)):
            x, z = c + n * off
            y0 = Y(x, z)
            m.box('trim', x - 1.6, x + 1.6, y0 - 1.0, y0 + 1.6, z - 1.6, z + 1.6)                       # plinth
            m.cyl('trim', (x, y0 + 1.6, z), (x, y0 + 2.3, z), 1.45, seg=14, cap='trim')                # torus
            m.cyl('stucco', (x, y0 + 2.3, z), (x, y0 + top_col - 2.6, z), 1.15, seg=14, cap=None)       # shaft
            m.cyl('trim', (x, y0 + top_col - 2.6, z), (x, y0 + top_col - 0.6, z), 1.5, seg=10, cap='trim')  # capital
            m.box('trim', x - 1.75, x + 1.75, y0 + top_col - 0.6, y0 + top_col, z - 1.75, z + 1.75)   # abacus
    # entablature, deck, balustrades, in short straight segments
    seg = np.linspace(0, L, int(L / 3.0) + 1)
    for a, b in zip(seg[:-1], seg[1:]):
        ca, ta, na = P.at(a); cb, tb, nb = P.at(b)
        ya, yb = Y(*ca), Y(*cb)
        for (o0, o1, h0, h1, mat) in ((-half, half, CH, CH + 2.0, 'trim'),          # architrave
                                     (-half, half, CH + 2.0, CH + 4.2, 'stucco'),     # frieze
                                     (-half - 1.4, half + 1.4, CH + 4.2, CH + 5.4, 'trim')):  # cornice
            quadbox(m, mat, ca, na, ya, cb, nb, yb, o0, o1, h0, h1)
        for side in (1, -1):                          # dentils under the cornice, both faces
            pa = ca + na * side * (half + 0.6); pb = cb + nb * side * (half + 0.6)
            mid = (pa + pb) / 2; y = (ya + yb) / 2
            m.box('shade', mid[0] - 0.3, mid[0] + 0.3, y + CH + 3.75, y + CH + 4.2, mid[1] - 0.3, mid[1] + 0.3)
        quadbox(m, 'leads', ca, na, ya, cb, nb, yb, -half + 0.6, half - 0.6, CH + 5.3, CH + 5.45)
        quadbox(m, 'ceiling', ca, na, ya, cb, nb, yb, -half + 0.4, half - 0.4, CH - 0.05, CH)
        for side in (1, -1):                          # the balustrade: plinth course, balusters, rail
            o = side * (half - 0.4)
            quadbox(m, 'trim', ca, na, ya, cb, nb, yb, o - 0.6, o + 0.6, CH + 5.4, CH + 5.9)
            quadbox(m, 'trim', ca, na, ya, cb, nb, yb, o - 0.7, o + 0.7, CH + 8.9, CH + 9.5)
            for f in (0.25, 0.75):
                p = ca + (cb - ca) * f + na * o; y = ya + (yb - ya) * f
                m.box('trim', p[0] - 0.3, p[0] + 0.3, y + CH + 5.9, y + CH + 8.9, p[1] - 0.3, p[1] + 0.3)
    for i, s in enumerate(stations):                 # pedestals over the columns, urns on them, flags on every other
        c, t, n = P.at(s)
        for side in (1, -1):
            p = c + n * side * (half - 0.4); y = Y(*p)
            m.box('trim', p[0] - 1.2, p[0] + 1.2, y + CH + 5.4, y + CH + 10.0, p[1] - 1.2, p[1] + 1.2)
            m.cyl('trim', (p[0], y + CH + 10.0, p[1]), (p[0], y + CH + 10.8, p[1]), 0.9, seg=8, cap='trim')
            dome(m, 'trim', p[0], p[1], 0.9, y + CH + 10.8, y + CH + 12.4, n=8, rings=3)
            if side < 0 and i % 2 == 0:
                flag(m, (p[0], y + CH + 12.4, p[1]), 12.0, 3.5, dirn=t)
    for s, tsgn in ((0.0, 1), (L, -1)):              # end piers
        c, t, n = P.at(s); c = c + t * tsgn * 1.5
        quadbox(m, 'stucco', c - t * 1.6, n, Y(*c), c + t * 1.6, n, Y(*c), -half, half, -1.0, CH)
    inscription(m, P, 'WESTWARD THE COURSE OF EMPIRE TAKES ITS WAY')


def quadbox(m, mat, ca, na, ya, cb, nb, yb, o0, o1, h0, h1):
    """A box swept between two cross-sections of the path: offsets o0..o1 across, heights h0..h1 above the ground."""
    A = [ca + na * o0, ca + na * o1]; B = [cb + nb * o0, cb + nb * o1]
    P = lambda p, y: (p[0], y, p[1])
    lo = [P(A[0], ya + h0), P(A[1], ya + h0), P(B[1], yb + h0), P(B[0], yb + h0)]
    hi = [P(A[0], ya + h1), P(A[1], ya + h1), P(B[1], yb + h1), P(B[0], yb + h1)]
    ctr = np.mean(np.array(lo + hi), 0)
    face(m, mat, hi, (0, 1, 0)); face(m, mat, lo[::-1], (0, -1, 0))
    for i in range(4):
        j = (i + 1) % 4
        q = [lo[i], lo[j], hi[j], hi[i]]
        face(m, mat, q, np.mean(np.array(q), 0) - ctr)


def inscription(m, P, text):
    """The frieze's motto on the plaza face (JW121, JW122), raised capitals following the curve."""
    from PIL import Image, ImageDraw, ImageFont
    f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / 'building-kit' / 'fonts' / 'STIXGeneralBol.ttf'), 24)
    l, t, r, b = f.getbbox(text)
    im = Image.new('L', (r - l + 2, b - t + 2), 0)
    ImageDraw.Draw(im).text((1 - l, 1 - t), text, font=f, fill=255)
    a = np.array(im) > 110
    h, w = a.shape
    px = 1.6 / h
    s0 = P.L / 2 - w * px / 2
    for col in range(w):
        runs = []
        r0 = None
        for r in range(h + 1):
            on = r < h and a[r, col]
            if on and r0 is None:
                r0 = r
            if not on and r0 is not None:
                runs.append((r0, r)); r0 = None
        if not runs:
            continue
        c, t, n = P.at(s0 + col * px)
        p = c + n * (COL_W / 2 + 0.02); y = Y(*c)
        for r0, r1 in runs:
            yb = y + CH + 2.3 + (h - r1) * px; yt = y + CH + 2.3 + (h - r0) * px
            q = [p - t * px / 2, p + t * px / 2]
            pts = [(q[0][0], yb, q[0][1]), (q[1][0], yb, q[1][1]), (q[1][0], yt, q[1][1]), (q[0][0], yt, q[0][1])]
            face(m, 'letter', [(x + n[0] * 0.15, yy, z + n[1] * 0.15) for x, yy, z in pts], (n[0], 0, n[1]))


# ---------------------------------------------------------------- the buildings

def admin(m):
    """The Administration Building (Sanborn 84; GP013, JW122): two storeys of white staff under a grey hip roof,
    arched upper windows and square lower ones with striped awnings, a glazed porch on the plaza face."""
    x0, x1, z0, z1 = -170.0, -129.4, -3.3, 142.0
    c = ((x0 + x1) / 2, (z0 + z1) / 2); y0 = Y(*c)
    walls = rect_walls(m, c, (0, 1), (z1 - z0) / 2, (x1 - x0) / 2, y0 - 3.0, y0 + AE)
    for w in walls:
        w.block(m, 'trim', -0.3, w.len + 0.3, y0 - 3.0, y0 + 1.0, 0, 0.4)
        w.block(m, 'trim', -0.3, w.len + 0.3, y0 + 12.0, y0 + 12.6, 0, 0.3)
        w.block(m, 'trim', -0.5, w.len + 0.5, y0 + AE - 1.2, y0 + AE, 0, 0.6)
        n = max(2, int(round(w.len / 10.5)))
        plaza = w.n[0] > 0.5
        mid = n // 2
        bay_windows(m, w, n, 0, w.len, y0 + 15.0, y0 + 21.5, 4.2, arched_top=True, aw=plaza or w.len < 60)
        bay_windows(m, w, n, 0, w.len, y0 + 3.0, y0 + 9.5, 4.2, aw=True, skip=(mid,) if plaza else ())
        if plaza:                                          # the porch at the middle bay
            s = (mid + 0.5) * w.len / n
            rect(m, w, s, y0 + 0.5, y0 + 9.5, 7.0, 'trim', 0.05)
            rect(m, w, s, y0 + 0.5, y0 + 9.0, 5.6, 'door', 0.1)
            for sx in (-1, 1):
                p = w.P(s + sx * 4.5, y0, 7.0)
                m.cyl('trim', p, (p[0], y0 + 10.0, p[2]), 0.25, seg=6, cap=None)
            a = np.array(w.P(s, 0, 0)); a = np.array([a[0], a[2]])
            hiproof(m, a + w.n * 3.5, w.t, 5.5, 3.5, y0 + 10.0, 0.35, mat='roofadmin', ov=0.3)
    hiproof(m, c, (0, 1), (z1 - z0) / 2, (x1 - x0) / 2, y0 + AE, A_PITCH, mat='roofadmin', ov=2.0)
    m.cyl('trim', (-150, y0 + AE, 40), (-150, y0 + AE + 18, 40), 0.9, seg=6, cap='trim')   # a chimney


PLAZA = 95.5                   # the plaza's grade at the main entrance end (author)
OREGON_FOOT = 105.3            # ... and at the foot of the Oregon Building's front stair (its model's base)


def court_terrace():
    """The plaza and the raised bed north-west of the Administration Building (author, 2026-12-19). Two profile polygons
    for terrain_cuts.py (city datum ft), applied in this order:
    1. The plaza between the bed and Pacific Court, with the whole Pacific Court lawn on it: graded from the main
       entrance's level (PLAZA) at the Administration end, rising evenly to the foot of the Oregon Building's front
       stair (OREGON_FOOT), so the stair lands on it with no bank; blended back to the surveyed ground over 40 ft.
    2. The raised bed the Administration Restaurant and the Coos County Building stand on (UO PH037 b225_00925 shows
       the fill going in, the Coos photos its bank), and the Oregon mound's ground at its base. Its bank top follows
       the author's line in front of the restaurant and the Coos steps; the top rises from the restaurant's north-east
       corner (near the surveyed ground, so the walk to the Administration Building stays easy) to 105.5 in front of
       it and the Coos pad (107), then Oregon's base. Its bank falls to the plaza over feather_ft, its foot on the
       author's line. It stops at the restaurant's east wall: from there to the Administration Building the ground is the
       survey. The Coos pad keeps its own level (cut out)."""
    import json as _j, math
    from shapely.geometry import LineString, Polygon, box
    from shapely.ops import unary_union
    top = [(7636876, 689432), (7636860, 689425), (7636828, 689412), (7636795, 689392), (7636770, 689378),
           (7636752, 689388), (7636731, 689422), (7636712, 689458), (7636692, 689487)]
    prof = [[0, 100.5], [30, 103.5], [65, 105.5], [95, 106.2], [110, 107.0], [125, 107.0], [150, OREGON_FOOT], [300, OREGON_FOOT]]
    BANK = 12.0
    # the Oregon Building's mound, to its foot (its model draws the mound; the ground under it at its base)
    o, a = (7636675.829, 689387.806), math.radians(121.85)
    w = lambda X, Z: (o[0] + X * math.cos(a) + Z * math.sin(a), o[1] + X * math.sin(a) - Z * math.cos(a))
    mound = Polygon([w(-76, -62), w(76, -62), w(76, 64), w(-76, 64)])
    bed = unary_union([Polygon(top + [(7636667, 689307), (7636700, 689284), (7636876, 689284)]), mound]).buffer(0)
    bed = bed.intersection(box(7636500, 689200, 7636876, 689700))            # stop at the restaurant's east wall
    coos = _j.load(open(ROOT.parent / 'coos-model' / 'out' / 'placement.json'))['grade_polygons_2913'][0]
    bed = bed.difference(Polygon(coos))
    bed = max(getattr(bed, 'geoms', [bed]), key=lambda g: g.area)
    lawn = Polygon([(7636725, 689484), (7636854, 689484), (7636854, 689602), (7636725, 689602)])   # Pacific Court lawn (author lawn 8) bounds
    plaza = unary_union([Polygon([(7636640, 689520), (7636700, 689540), (7636830, 689535), (7636905, 689495),
                                  (7636935, 689460), (7636897, 689440), (7636700, 689440)]), lawn.buffer(8.0)])
    plaza = plaza.difference(bed.buffer(BANK))
    plaza = max(getattr(plaza, 'geoms', [plaza]), key=lambda g: g.area)
    ring = lambda g: [[round(x, 2), round(y, 2)] for x, y in g.exterior.coords[:-1]]
    return [{'ring': ring(plaza), 'axis': [[7636905, 689470], [7636720, 689445]],
             'profile': [[0, PLAZA], [40, PLAZA + 0.5], [100, PLAZA + 3.8], [150, OREGON_FOOT - 1.2], [185, OREGON_FOOT]],
             'feather_ft': 40.0},
            {'ring': ring(bed), 'axis': [list(p) for p in top], 'profile': prof, 'feather_ft': BANK,
             'grass_bank': True}]   # grass over the bank to its toe (author)


def restaurant(m):
    """The Administration Restaurant (Sanborn 101: two storeys, OPEN 2nd, a two-storey kitchen at the south end; PDX768
    and its sharper print). Its front is the angled north-west face: glazed below under a band lettered QUICK LUNCH,
    ICE CREAM, SOFT DRINKS, an open gallery above with striped awnings, the sign board ADMINISTRATION RESTAURANT on the
    cornice with flags, a little gable at its east end; the same treatment wraps the west face. A grey hip roof rises
    behind the sign. (The big hip-roofed block left of it in the photographs is the Administration Building.)"""
    y0 = REST_BASE
    P1, P2, P3 = np.array([-263.7, 63.6]), np.array([-218.5, 42.6]), np.array([-203.4, 42.8])
    P4, P5 = np.array([-203.8, 113.0]), np.array([-263.3, 113.0])   # the kitchen's line (Sanborn)
    LT = 23.0                                               # cornice
    def nrm(a, b):                                          # outward normal of an edge of the ccw-from-above outline
        t = (b - a) / np.linalg.norm(b - a)
        return (t[1], -t[0])
    front = Wall(tuple(P2), tuple(P1), nrm(P1, P2) if False else (-0.42, -0.91))   # reads left to right from the NW
    west = Wall(tuple(P1), tuple(P5), (-1, 0))
    north = Wall(tuple(P3), tuple(P2), (0.013, -1))
    east = Wall(tuple(P4), tuple(P3), (1, 0.006))
    south = Wall(tuple(P5), tuple(P4), (0, 1))             # against the kitchen, above the kitchen's roof
    walls = (front, west, north, east)
    face(m, 'stucco', [south.P(0, y0 + 1.0), south.P(south.len, y0 + 1.0), south.P(south.len, y0 + LT), south.P(0, y0 + LT)], south.out3())
    south.block(m, 'trim', -0.3, south.len + 0.3, y0 + LT - 1.0, y0 + LT, 0, 0.5)
    for w in walls:                                         # the raised base on its lawn
        face(m, 'trim', [w.P(0, y0 - 6.0), w.P(w.len, y0 - 6.0), w.P(w.len, y0 + 1.0), w.P(0, y0 + 1.0)], w.out3())
    for w in (north, east):                                 # plain two-storey walls with awninged windows
        face(m, 'stucco', [w.P(0, y0 + 1.0), w.P(w.len, y0 + 1.0), w.P(w.len, y0 + LT), w.P(0, y0 + LT)], w.out3())
        w.block(m, 'trim', -0.3, w.len + 0.3, y0 + 11.5, y0 + 12.1, 0, 0.3)
        n = max(1, int(round(w.len / 11)))
        bay_windows(m, w, n, 0, w.len, y0 + 14.0, y0 + 19.5, 4.2)
        bay_windows(m, w, n, 0, w.len, y0 + 3.0, y0 + 9.5, 4.2)
    for w, n in ((front, 4), (west, 4)):                    # the open fronts
        bw = w.len / n
        for i in range(n):
            s0 = i * bw
            w.block(m, 'glass', s0 + 1.0, s0 + bw - 1.0, y0 + 1.0, y0 + 10.5, -0.6, 0.0)
            for k in (1, 2):
                sm = s0 + k * bw / 3
                w.block(m, 'trim', sm - 0.2, sm + 0.2, y0 + 1.0, y0 + 10.5, -0.5, 0.1)
            back = [w.P(s0, y0 + 14.2, -6.0), w.P(s0 + bw, y0 + 14.2, -6.0), w.P(s0 + bw, y0 + LT, -6.0), w.P(s0, y0 + LT, -6.0)]
            face(m, 'stucco', back, w.out3())
            rect(m, Wall(tuple(np.array(w.P(0, 0, -6.0))[[0, 2]]), tuple(np.array(w.P(w.len, 0, -6.0))[[0, 2]]), tuple(w.n)),
                 s0 + bw / 2, y0 + 15.0, y0 + 20.5, 4.0, 'glass', 0.05)
            awning(m, w, s0 + bw / 2, y0 + 20.8, bw - 3.0)
        for i in range(n + 1):
            s0 = i * bw
            w.block(m, 'trim', s0 - 1.2, s0 + 1.2, y0, y0 + LT, 0, 1.2)
            w.block(m, 'dark', s0 - 0.6, s0 + 0.6, y0 + 1.5, y0 + 10.0, 1.2, 1.3)
        w.block(m, 'trim', -0.5, w.len + 0.5, y0 + 10.5, y0 + 13.5, 0, 0.8)          # the lettered band
        w.block(m, 'trim', -1.0, w.len + 1.0, y0 + 13.5, y0 + 14.2, -6.0, 0.6)        # the gallery floor
        for i in range(n * 4 + 1):                          # the gallery railing
            q = w.P(i * w.len / (n * 4), 0, 0.6)
            m.box('trim', q[0] - 0.15, q[0] + 0.15, y0 + 14.2, y0 + 17.2, q[2] - 0.15, q[2] + 0.15)
        w.block(m, 'trim', 0, w.len, y0 + 17.0, y0 + 17.4, 0.3, 0.9)
        w.block(m, 'trim', -1.0, w.len + 1.0, y0 + LT, y0 + LT + 1.2, -6.5, 1.5)      # the cornice
    face(m, 'ceiling', [(p[0], y0 + LT - 0.05, p[1]) for p in (P1, P2, P3, P4, P5)][::-1], (0, -1, 0))
    face(m, 'leads', [(p[0], y0 + LT + 0.1, p[1]) for p in (P1, P2, P3, P4, P5)], (0, 1, 0))
    for w in (north, east, south):                          # a flat roof behind a cornice all round (colour aerial)
        w.block(m, 'trim', -1.0, w.len + 1.0, y0 + LT, y0 + LT + 1.2, -0.5, 1.5)
    # the south side's banner over the kitchen: ADMINISTRATION RESTAURANT again (colour aerial from the south-west)
    for w in (front, west, north, east, south):            # the banner rim: one band all round the roofline (colour aerial)
        w.block(m, 'trim', -1.0, w.len + 1.0, y0 + LT + 1.2, y0 + LT + 5.5, 0.6, 1.0)
        w.block(m, 'trim', -1.1, w.len + 1.1, y0 + LT + 5.5, y0 + LT + 5.9, 0.4, 1.2)
    lettering(m, south, south.len / 2, y0 + LT + 2.3, 2.2, text='ADMINISTRATION RESTAURANT.', mat='dark', d=1.0, depth=0.1)
    lettering(m, front, front.len / 2, y0 + LT + 2.3, 2.2, text='ADMINISTRATION RESTAURANT.', mat='dark', d=1.0, depth=0.1)
    g = np.array(front.P(1.5, 0, -2.5))                     # the little gable at its east end
    hiproof(m, (g[0], g[2]), (1, 0), 3.5, 3.5, y0 + LT + 1.2, 0.9, ov=0.4)
    for w, n in ((front, 6), (west, 6), (south, 6), (east, 6), (north, 1)):   # flags all round the roofline
        for i in range(n):
            sf = w.len / 2 if n == 1 else 4 + i * (w.len - 8) / (n - 1)
            flag(m, w.P(sf, y0 + LT + 1.2, -2.0 if w in (front, south) else -0.6), 12.0, 2.8, dirn=(0, -1))
    # the kitchen: two storeys across the south end, a lower hip roof
    kc = ((-263.3 + -203.8) / 2, (113.0 + 132.0) / 2)
    KH = 11.5                                              # one storey, about half the restaurant (colour aerial)
    kw = rect_walls(m, kc, (1, 0), 29.75, 9.5, y0 - 6.0, y0 + KH)
    face(m, 'leads', [(-263.3, y0 + KH - 0.2, 113.0), (-203.8, y0 + KH - 0.2, 113.0), (-203.8, y0 + KH - 0.2, 132.0), (-263.3, y0 + KH - 0.2, 132.0)], (0, 1, 0))
    for w in kw:
        w.block(m, 'trim', -0.5, w.len + 0.5, y0 + KH - 0.8, y0 + KH + 0.4, 0, 0.8)
        if w.len > 30 and w.n[1] > 0.5:
            bay_windows(m, w, 5, 0, w.len, y0 + 2.0, y0 + 8.0, 3.6, aw=False)
    m.cyl('trim', (-210.0, y0 + KH, 126.0), (-210.0, y0 + KH + 14.0, 126.0), 1.0, seg=6, cap='trim')   # kitchen chimney
    # its lawn is the terrain now: the raised bed (court_terrace) graded under it, grassed by the landscape fit (author)


def pent(m, w, s0, s1, y, depth=4.0, drop=2.0):
    """A metal pent awning along a wall at height y: a sloping roof, a fascia and a scalloped valance (B228010)."""
    face(m, 'roofred', [w.P(s0, y, 0.0), w.P(s1, y, 0.0), w.P(s1, y - drop, depth), w.P(s0, y - drop, depth)],
         w.out3() + np.array([0, depth / drop, 0]), two=True)
    w.block(m, 'trim', s0, s1, y - drop - 0.8, y - drop, depth - 0.1, depth + 0.1)
    n = int((s1 - s0) / 1.5)
    for i in range(n):
        sm = s0 + (i + 0.5) * (s1 - s0) / n
        w.block(m, 'trim', sm - 0.2, sm + 0.2, y - drop - 1.3, y - drop - 0.8, depth - 0.05, depth + 0.05)


def pent_path(m, pts, y, depth=4.0, drop=2.0):
    """A pent awning along an open run of outer walls (plan points in order, the building on the right-hand side
    walking along them), mitred at every corner so it runs round them without gaps."""
    P = [np.array(p, float) for p in pts]
    ctr = np.mean(P, 0)
    normals = []
    for a, b in zip(P[:-1], P[1:]):
        t = (b - a) / np.linalg.norm(b - a)
        n = np.array([-t[1], t[0]])
        if np.dot(n, (a + b) / 2 - ctr) < 0:
            n = -n
        normals.append(n)
    outer = []
    for i, p in enumerate(P):
        if i == 0:
            nv = normals[0]; k = 1.0
        elif i == len(P) - 1:
            nv = normals[-1]; k = 1.0
        else:
            nv = normals[i - 1] + normals[i]; nv /= np.linalg.norm(nv); k = 1.0 / max(np.dot(nv, normals[i]), 0.3)
        outer.append(p + nv * depth * k)
    V = lambda q, h: (q[0], h, q[1])
    for i in range(len(P) - 1):
        a, b, oa, ob, n = P[i], P[i + 1], outer[i], outer[i + 1], normals[i]
        face(m, 'roofred', [V(a, y), V(b, y), V(ob, y - drop), V(oa, y - drop)], (n[0] * drop, depth, n[1] * drop), two=True)
        face(m, 'trim', [V(oa, y - drop), V(ob, y - drop), V(ob, y - drop - 0.8), V(oa, y - drop - 0.8)], (n[0], 0, n[1]), two=True)
        L = np.linalg.norm(ob - oa); u = (ob - oa) / L
        for j in range(int(L / 1.5)):
            q = oa + u * (j + 0.5) * L / int(L / 1.5)
            m.box('trim', q[0] - 0.2, q[0] + 0.2, y - drop - 1.3, y - drop - 0.8, q[1] - 0.2, q[1] + 0.2)


def entrance_row(m):
    """The entrance row down N. 26th (Sanborn sheet: Fire Dept. Station, Photo Gallery, Express Office, Photos, Check
    Room; the traced outline 68 has only the fire station). The two-storey fire station closes the colonnade's east end,
    a two-storey hip-roofed range runs south from it to the gate, with the 55 ft lookout tower on its street side, and a
    one-storey check room with a flat deck and a pent roof meets the gate line (B228010, Sights and Scenes view of the
    gate). Sanborn read off the georeferenced sheet: the range's plaza face at x 64.5 to z -51, then angled to x 83.5
    at z -18; the check room to z 6."""
    X1 = 99.0
    def two_storey(x0, x1, z0, z1, eave=24.0, pitch=0.5, win=True, flat=False, mat='roof'):
        c = ((x0 + x1) / 2, (z0 + z1) / 2); y0 = Y(*c)
        u = (1, 0) if x1 - x0 >= z1 - z0 else (0, 1)
        a, b = ((x1 - x0) / 2, (z1 - z0) / 2) if u == (1, 0) else ((z1 - z0) / 2, (x1 - x0) / 2)
        walls = rect_walls(m, c, u, a, b, y0 - 3.0, y0 + eave)
        for w in walls:
            if not flat:                                   # (the flat-roofed range has the check room's plain top)
                w.block(m, 'trim', -0.4, w.len + 0.4, y0 + eave - 1.0, y0 + eave, 0, 0.5)
            w.block(m, 'trim', -0.2, w.len + 0.2, y0 - 3.0, y0 + 3.0, 0, 0.15)
            if win and w.len > 8:
                n = max(1, int(round(w.len / 11)))
                bay_windows(m, w, n, 0, w.len, y0 + 0.57 * eave, y0 + 0.81 * eave, 3.4, aw=False)
                bay_windows(m, w, n, 0, w.len, y0 + 0.15 * eave, y0 + 0.40 * eave, 3.4, aw=False)
        if flat:                                           # a flat roof behind a plain parapet, flush with the walls (B228010)
            for w in walls:                                # a plain rim round a grey roof, like the check room's;
                if w.n[1] > 0.5:                           # none on the south, where it runs on into the check room
                    continue
                w.block(m, 'trim', -0.2, w.len + 0.2, y0 + eave, y0 + eave + 1.5, 0, 0.2)
        else:
            hiproof(m, c, u, a, b, y0 + eave, pitch, mat=mat, ov=2.0)
        return y0
    yf = two_storey(48.6, X1, -193.0, -122.4, mat='roofred')              # the fire station
    # the range: its top a few feet below the fire station's eaves (author; the ground falls away behind it - the Sanborn's
    # "2B", two storeys and basement)
    yr0 = Y((70.0 + X1) / 2, (-122.4 - 18.0) / 2)
    ER = yf + 24.0 - 3.5 - yr0
    yr = two_storey(70.0, X1, -122.4, -18.0, eave=ER, flat=True)                   # photo gallery, express office, photos: one long hip roof
    # the check room: a one-storey triangle between the range's south end and the gate line, its long face carrying on
    # the gate's curve with four doorways, a flat roof; a tiled pent roof on the range's south wall above it (Sanborn
    # sheet: Check Rm; the Sights and Scenes view of the gate)
    A, B, C = np.array([70.0, -18.0]), np.array([X1, -18.0]), np.array([97.0, 6.0])
    yc = Y(*((A + B + C) / 3)); H = yr + ER - yc          # its top flush with the range north of it (colour aerial)
    hyp = Wall(tuple(C), tuple(A), (-0.68, 0.73))          # faces the plaza (south-west)
    street = Wall(tuple(B), tuple(C), (0.99, 0.08))
    for w in (hyp, street):
        face(m, 'stucco', [w.P(0, yc - 2.0), w.P(w.len, yc - 2.0), w.P(w.len, yc + H), w.P(0, yc + H)], w.out3())
        w.block(m, 'trim', -0.2, w.len + 0.2, yc + H, yc + H + 1.5, 0, 0.2)        # the same plain parapet
        w.block(m, 'trim', -0.1, w.len + 0.1, yc - 2.0, yc + 1.5, 0, 0.12)
    for i in range(3):
        sd = (i + 0.5) * hyp.len / 3
        rect(m, hyp, sd, yc, yc + 8.0, 3.0, 'dark', 0.08)
        rect(m, hyp, sd, yr + 0.57 * ER, yr + 0.79 * ER, 3.0, 'glass', 0.08)
    # one roof over the range and the check room together, no seam (author)
    face(m, 'leads', [(70.0, yr + ER - 0.1, -122.4), (X1, yr + ER - 0.1, -122.4), (X1, yr + ER - 0.1, -18.0), (C[0], yr + ER - 0.1, C[1]),
                      (A[0], yr + ER - 0.1, A[1])], (0, 1, 0))
    # the tiled pent roof across its long face, over the gate row's end (the Sights and Scenes view of the gate)
    # the red pent awning, one continuous run with mitred corners round the range and the check room, from the fire
    # station on the plaza side to the fire station on the street side, above the upper windows (B228010; author)
    pent_path(m, [(70.0, -122.4), (70.0, -18.0), tuple(C), (X1, -18.0), (X1, -122.4)], yr + ER)
    # the lookout tower on the street side, where the fire station meets the range (Sanborn: TOWER 55')
    tx, tz = X1 - 7.0, -126.0
    yt = Y(tx, tz)
    tw = rect_walls(m, (tx, tz), (1, 0), 5.5, 5.5, yt + 20.0, yt + 47.0)
    for w in tw:
        for k in (-2.0, 0, 2.0):
            rect(m, w, w.len / 2 + k, yt + 42.5, yt + 45.5, 1.2, 'dark', 0.06)
    hiproof(m, (tx, tz), (1, 0), 5.5, 5.5, yt + 47.0, 0.6, mat='roofred', ov=1.8)
    flag(m, (tx, yt + 54.0, tz), 9.0, 3.5)


def rail(m, pa, pb, y, h=3.0):
    """A plain railing from pa to pb (x, z) on a deck at y: posts every 4 ft and a top rail."""
    pa, pb = np.array(pa, float), np.array(pb, float)
    L = np.linalg.norm(pb - pa); n = max(1, int(L / 4))
    for i in range(n + 1):
        p = pa + (pb - pa) * i / n
        m.box('trim', p[0] - 0.2, p[0] + 0.2, y, y + h, p[1] - 0.2, p[1] + 0.2)
    m.cyl('trim', (pa[0], y + h, pa[1]), (pb[0], y + h, pb[1]), 0.18, seg=4, cap='trim')


def press_offices(m):
    """The press offices (Sanborn sheet): a one-storey strip along the plaza's south side from the Administration
    Building to the gate line's west end, with a short return north at its east end."""
    for (x0, x1, z0, z1) in ((-129.4, -39.1, 125.3, 140.9), (-54.6, -39.1, 108.0, 125.3)):
        c = ((x0 + x1) / 2, (z0 + z1) / 2); y0 = Y(*c)
        u = (1, 0) if x1 - x0 >= z1 - z0 else (0, 1)
        a, b = ((x1 - x0) / 2, (z1 - z0) / 2) if u == (1, 0) else ((z1 - z0) / 2, (x1 - x0) / 2)
        walls = rect_walls(m, c, u, a, b, y0 - 2.0, y0 + 12.0)
        for w in walls:
            w.block(m, 'trim', -0.3, w.len + 0.3, y0 + 11.3, y0 + 12.0, 0, 0.4)
            n = max(1, int(round(w.len / 9)))
            bay_windows(m, w, n, 0, w.len, y0 + 2.0, y0 + 8.5, 3.0, aw=False)
        hiproof(m, c, u, a, b, y0 + 12.0, 0.4, ov=1.5)


def gate(m):
    """The main gate (Sanborn 369; B228010, B228001): a long low row of turnstile and ticket booths with flat roofs,
    a central hip-roofed gate house over the way in, and free-standing ticket booths outside."""
    G = [np.array(plan.from_world(*p)) for p in plan.GATE]
    GH = 72.0                                              # the gate house's place along the first run (the Sanborn's notches)
    GH_HALF = 14.0
    for k, (a, b) in enumerate(zip(G[:-1], G[1:])):
        u = b - a; L = np.linalg.norm(u); u /= L
        v = np.array([-u[1], u[0]])
        if np.dot(v, -(a + b) / 2) > 0:                    # v points out of the fair (away from the plaza)
            v = -v
        y0 = Y(*((a + b) / 2))
        hd = GATE_D / 2
        box = lambda s0, s1, h0, h1, mat='stucco', o0=-hd, o1=hd: quadbox(m, mat, a + u * s0, v, y0, a + u * s1, v, y0, o0, o1, h0, h1)
        runs = [(0.0, GH - GH_HALF), (GH + GH_HALF, L)] if k == 0 else [(0.0, L)]
        for r0, r1 in runs:
            # the turnstile passages: open right through the row, a pier between each (B228010)
            n = max(1, int(round((r1 - r0 - 3.6) / 7.0)))
            pw = 3.6                                       # pier width (wider than the openings, B228010)
            ow = (r1 - r0 - pw * (n + 1)) / n              # opening width
            for i in range(n + 1):
                s0 = r0 + i * (pw + ow)
                box(s0, s0 + pw, -2.0, 7.5)
            box(r0, r1, 7.5, 10.0)                         # lintel and wall over the passages
            box(r0 - 0.3, r1 + 0.3, 9.4, 10.6, 'trim', -hd - 0.8, hd + 0.8)   # the cornice band
            box(r0, r1, 10.0, 10.35, 'leads', -hd + 0.2, hd - 0.2)            # the flat roof
            for i in range(n):                             # door frames in each passage
                s0 = r0 + pw + i * (pw + ow)
                box(s0, s0 + ow, 7.2, 7.5, 'trim', -hd - 0.1, hd + 0.1)
    a, b = G[0], G[1]
    u = (b - a) / np.linalg.norm(b - a); v = np.array([-u[1], u[0]])
    if np.dot(v, -(a + b) / 2) > 0:
        v = -v
    gc = a + u * GH                                        # the gate house: two rooms either side of one wide open way in
    y0 = Y(*gc)
    for sx in (-1, 1):
        rw = rect_walls(m, gc + u * sx * 10.5, u, 3.5, 6.0, y0 - 2.0, y0 + 13.0)
        for w in rw:
            if abs(np.dot(w.n, v)) > 0.5:
                rect(m, w, w.len / 2, y0 + 3.5, y0 + 9.0, 2.6, 'glass', 0.06)
    for sgn, o0, o1, h0, h1, mat in ((1, -6.0, 6.0, 13.0, 17.0, 'stucco'), (1, -6.0, 6.0, 12.7, 13.0, 'ceiling')):
        quadbox(m, mat, gc - u * 14.0, v, y0, gc + u * 14.0, v, y0, o0, o1, h0, h1)
    for i in range(9):                                     # the lattice gate folded back to each side of the way in
        for sx in (-1, 1):
            p = gc + u * sx * (5.2 + 0.25 * (i % 2)) + v * (-4.5 + i * 1.1)
            m.box('post', p[0] - 0.08, p[0] + 0.08, y0, y0 + 8.0, p[1] - 0.08, p[1] + 0.08)
    hiproof(m, gc, u, 14.0, 9.0, y0 + 17.0, 0.45, mat='roofred', ov=1.5)
    for off in (-50.0, 50.0):                              # a square hip-roofed pavilion over the row either side of the
        pc = a + u * (GH + off)                            # gate house, roughly mirrored (B228010; the view out from the plaza)
        yp = Y(*((a + b) / 2))                             # the row's own floor, so both sit alike on it
        hiproof(m, pc, u, 7.0, 7.0, yp + 10.6, 0.5, mat='roofred', ov=1.5)   # straight on the row's cornice, no riser
    for bc in (np.array([75.0, 67.6]), np.array([4.0, 118.0])):   # the free-standing ticket booths outside (Sanborn)
        yb = Y(*bc)
        bw = rect_walls(m, bc, u, 4.5, 4.0, yb - 1.0, yb + 9.0)
        for w in bw:
            rect(m, w, w.len / 2, yb + 4.0, yb + 7.0, 2.4, 'glass', 0.06)
        hiproof(m, bc, u, 4.5, 4.0, yb + 9.0, 0.55, mat='roofred', ov=1.5)


def plaza(m):
    """The plaza's ground (a pad the fair viewers drop: their terrain is here) and its central lawn with bollards."""
    g = [(-300, -230), (160, -230), (160, 180), (-300, 180)]
    face(m, 'ground', [(x, Y(x, z) - 0.05, z) for x, z in g], (0, 1, 0))


def build():
    m = Mesh(MATS)
    plaza(m)
    colonnade(m)
    admin(m)
    restaurant(m)
    entrance_row(m)
    press_offices(m)
    gate(m)
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'entrance.glb', 0.0, 'MainEntrance1905', 'entrance-model/build_entrance.py')
    print(f'entrance.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    oe, on = plan.ORIGIN
    fits = {}
    for fid in (84, 101, 68, 369, 370):
        _, name, g = place.sanborn(fid)
        fits[fid] = name
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': oe, 'origin_n': on,
          'origin_note': "GLB origin = the centre of the colonnade's arc, at grade",
          'rotation_ccw_deg': 0.0,
          'glb_axes': 'GLB +X = east, +Y up, +Z = south. Metres.',
          'how_to_place': 'easting/northing = origin + (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'features': fits,
          'sanborn_sheet_note': 'the entrance row south of the fire station and the press offices are read off the georeferenced sheet (not in the traced outlines)',
          'grade_ft': GRADE,
          'grade_note': "the plaza's ground at the origin: a plane fitted to the fair model's ground under the group (it falls about 8 ft to the north-east)",
          'profile_polygons_2913': court_terrace(),
          # the Pacific Court lawn and 35 ft round it stay on the plaza: Columbia Court's level (the Sunken Gardens) is
          # cut back so its bank falls beyond the lawn (author)
          'grade_clear_2913': [[[round(x, 2), round(y, 2)] for x, y in __import__('shapely.geometry', fromlist=['Polygon']).Polygon(
              [(7636733, 689550), (7636812, 689602), (7636826, 689597), (7636854, 689553), (7636848, 689537), (7636767, 689484),
               (7636750, 689492), (7636725, 689533)]).buffer(35.0, quad_segs=4).exterior.coords[:-1]]]}
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    print('ok')

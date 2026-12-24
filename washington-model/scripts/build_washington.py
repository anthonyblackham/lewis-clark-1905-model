"""Parametric model of the 1905 Washington State Building (expo feature 150, ground plan no. 11), fair-time state:
a white staff block of two storeys with banded walls and a dentilled cornice; a long two-storey porch of ten fluted
Ionic columns across each long face between pedimented corner pavilions, the north frieze lettered THE STATE OF
WASHINGTON, a lattice attic with arched-top posts over it; an end wing on each end with two pediments and a short
two-column porch lettered WASHINGTON; a balustraded flat roof ringed with flagpoles; a plain white base down
to the sloping ground (washington_ground.py), with a flight of steps to every porch.

Plan: scripts/plan.py (the June 1905 Sanborn, feature 150). Heights: a joint camera match of OHS bb000381 (the north
front and west end), MCL JWpic-000119 (the east end from above) and UO PH037 b216_00075 (the west end):
scripts/camera_match.py; see README.md.
Writes ../out/washington.glb, ../out/placement.json and ../out/washington_model_footprint_2913.geojson.

Frame (feet): see plan.py. X west along the north front, Z north (out of the front), Y up from the walks round the
building. GLB in metres.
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
import washington_ground as GR  # noqa: E402
from plan import HX, HZ, PX, PD1, PD2, PCX, WX, WZ, EP  # noqa: E402

# heights from the camera match (fit datum + 4.0: the walks at the stair feet probe 3-4 ft below the fit's 0)
FL = 7.5             # the porch floors (the end stair has ten steps: JW119)
PADY = 7.0           # the top of the plain base under the banded walls (fit 7.1)
CAP = 23.3           # the columns, base to the top of the capitals
WC = 36.7            # the walls up to the cornice
CT = WC + 2.0        # the top of the cornice (the roof deck and the pediments' base)
PA = 45.6            # the pediments' apex (Sanborn: 40 ft)
AT = 47.3            # the lattice attics over the porches, top of the posts
PH = 3.0             # the balustrade round the rest of the roof
COLZ = HZ - 1.85     # the long porches' column line
NG = -8.0            # the ground along the north front (BB381: 43 ft from the cornice to the foot of the wall; the 1902 survey has 92-96 ft there)
GRADE = 105.5        # fair model ground on the Sanborn block (portland-base fair_model model_info.json, key 11)

MATS = {
    'stucco':  ([0.93, 0.92, 0.88, 1], 0.9),     # white staff
    'plinth':  ([0.80, 0.78, 0.73, 1], 0.9),
    'band':    ([0.84, 0.83, 0.79, 1], 0.9),     # the wall banding's shadow lines
    'trim':    ([0.97, 0.96, 0.93, 1], 0.8),
    'shade':   ([0.62, 0.61, 0.58, 1], 0.9),
    'leads':   ([0.55, 0.55, 0.53, 1], 0.9),
    'glass':   ([0.10, 0.11, 0.12, 1], 0.3),
    'door':    ([0.30, 0.24, 0.18, 1], 0.8),
    'rail':    ([0.42, 0.36, 0.29, 1], 0.9),
    'pole':    ([0.95, 0.95, 0.93, 1], 0.6),
    'flagred': ([0.70, 0.13, 0.15, 1], 0.9),
    'flagwhite': ([0.95, 0.95, 0.93, 1], 0.9),
    'flagblue': ([0.14, 0.18, 0.42, 1], 0.9),
    'grass':   ([0.33, 0.42, 0.24, 1], 1.0),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
    'walk':    ([0.72, 0.69, 0.62, 1], 1.0),
}


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    q = []
    for p in pts:
        if not q or max(abs(a - b) for a, b in zip(p, q[-1])) > 1e-6:
            q.append(p)
    if len(q) > 1 and max(abs(a - b) for a, b in zip(q[0], q[-1])) <= 1e-6:
        q.pop()
    if len(q) < 3:
        return
    if np.dot(newell(np.array(q)), out) < 0:
        q = q[::-1]
    m.poly(mat, q, two_sided=two)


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


_GLYPHS = {}


def lettering(m, wall, sc, y0, height, text, mat='plinth', d=0.06, depth=0.25):
    """Raised capitals on a wall: the text rasterised with a bold serif face, each pixel row merged into runs."""
    from PIL import Image, ImageDraw, ImageFont
    if text not in _GLYPHS:
        f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / 'building-kit' / 'fonts' / 'STIXGeneralBol.ttf'), 24)
        l, t, r, b = f.getbbox(text)
        im = Image.new('L', (r - l + 2, b - t + 2), 0)
        ImageDraw.Draw(im).text((1 - l, 1 - t), text, font=f, fill=255)
        _GLYPHS[text] = np.array(im) > 110
    a = _GLYPHS[text]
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


def flag(m, base, h, sz=3.0, dirn=(1, 0)):
    """A flagpole with a small US flag: red and white stripes, a blue canton."""
    x, y, z = base
    m.cyl('pole', (x, y, z), (x, y + h, z), 0.15, seg=5, cap='pole')
    d = np.array(dirn, float) / np.linalg.norm(dirn)
    L, H = sz * 1.6, sz
    for k in range(7):
        y1 = y + h - 0.2 - k * H / 7; y0 = y1 - H / 7
        p0 = (x, y0, z); p1 = (x + d[0] * L, y0, z + d[1] * L)
        face(m, 'flagred' if k % 2 == 0 else 'flagwhite', [p0, p1, (p1[0], y1, p1[2]), (x, y1, z)], (-d[1], 0, d[0]), two=True)
    face(m, 'flagblue', [(x, y + h - 0.2 - H * 4 / 7, z), (x + d[0] * L * .45, y + h - 0.2 - H * 4 / 7, z + d[1] * L * .45),
                         (x + d[0] * L * .45, y + h - 0.15, z + d[1] * L * .45), (x, y + h - 0.15, z)], (-d[1], 0, d[0]), two=True)


# ---------------------------------------------------------------- details

def latwin(m, w, s, y0, y1, wd, n=4, sill=True):
    """A broad window of n lights, each crossed by lattice glazing bars (the photos' star patterns, simplified)."""
    rect(m, w, s, y0 - 0.5, y1 + 0.5, wd + 1.0, 'trim', 0.05)
    rect(m, w, s, y0, y1, wd, 'glass', 0.1)
    lw = wd / n
    for k in range(n):
        a = s - wd / 2 + k * lw
        if k:
            rect(m, w, a, y0, y1, 0.35, 'trim', 0.16)
        for (s0, ya), (s1, yb) in (((a + 0.2, y0 + 0.2), (a + lw - 0.2, y1 - 0.2)), ((a + 0.2, y1 - 0.2), (a + lw - 0.2, y0 + 0.2))):
            m.cyl('trim', w.P(s0, ya, 0.14), w.P(s1, yb, 0.14), 0.07, seg=4, cap=None)
    if sill:
        w.block(m, 'trim', s - wd / 2 - 0.9, s + wd / 2 + 0.9, y0 - 1.0, y0 - 0.4, 0, 0.6)


def hood(m, w, s, y0, wd):
    """The segmental pediment between a bay's two windows."""
    w.block(m, 'trim', s - wd / 2, s + wd / 2, y0, y0 + 0.6, 0, 0.7)
    rise = 2.6; half = wd / 2 - 0.4
    R = (half ** 2 + rise ** 2) / (2 * rise); yc = y0 + 0.6 + rise - R
    th = math.asin(half / R)
    pts = [(s + R * math.sin(t), yc + R * math.cos(t)) for t in np.linspace(-th, th, 13)]
    w.panel(m, 'trim', [(s - half, y0 + 0.6), (s + half, y0 + 0.6)] + pts[::-1], 0.4)
    w.panel(m, 'shade', [(s - half + 0.8, y0 + 0.6), (s + half - 0.8, y0 + 0.6)] +
            [(s + (p[0] - s) * 0.85, y0 + 0.6 + (p[1] - y0 - 0.6) * 0.75) for p in pts[::-1]], 0.45)


def roundel(m, w, s, y):
    """The wreathed roundels beside the pavilions' upper windows."""
    m.cyl('trim', w.P(s, y, 0.0), w.P(s, y, 0.35), 1.3, seg=14, cap='trim')
    m.cyl('shade', w.P(s, y, 0.3), w.P(s, y, 0.42), 0.75, seg=12, cap='stucco')


def bay(m, w, s, wd=12.0):
    """A pavilion bay (BB381, JW119): a low broad window, the segmental hood, the tall upper window, two roundels."""
    latwin(m, w, s, FL + 3.2, FL + 6.8, wd)
    hood(m, w, s, FL + 7.6, wd + 1.0)
    latwin(m, w, s, FL + 12.6, FL + 19.4, wd)
    for k in (-1, 1):
        roundel(m, w, s + k * (wd / 2 + 2.6), FL + 16.0)


def pediment(m, w, s0, s1, yb, ya, dep=3.0):
    """A pediment over a wall from s0 to s1: the tympanum and its raking cornices, closed at the back."""
    sc = (s0 + s1) / 2
    face(m, 'stucco', [w.P(s0, yb, 0.2), w.P(s1, yb, 0.2), w.P(sc, ya, 0.2)], w.out3())
    face(m, 'stucco', [w.P(s0, yb, -dep), w.P(s1, yb, -dep), w.P(sc, ya, -dep)], -w.out3())
    for e0, e1 in (((s0 - 1.5, yb), (sc, ya)), ((s1 + 1.5, yb), (sc, ya))):
        lo0, lo1 = e0, e1
        up0, up1 = (e0[0], e0[1] + 1.4), (e1[0], e1[1] + 1.4)
        face(m, 'trim', [w.P(*lo0, 1.6), w.P(*lo1, 1.6), w.P(*up1, 1.6), w.P(*up0, 1.6)], w.out3())
        face(m, 'trim', [w.P(*up0, 1.6), w.P(*up1, 1.6), w.P(*up1, -dep), w.P(*up0, -dep)], (0, 1, 0))
        face(m, 'shade', [w.P(*lo0, 1.6), w.P(*lo1, 1.6), w.P(*lo1, 0.2), w.P(*lo0, 0.2)], (0, -1, 0))
        face(m, 'trim', [w.P(e0[0], yb, 1.6), w.P(*up0, 1.6), w.P(*up0, -dep), w.P(e0[0], yb, -dep)],
             np.array([w.t[0], 0, w.t[1]]) * (-1 if e0[0] < sc else 1))
    m.cyl('trim', w.P(sc, yb + (ya - yb) * 0.42, 0.2), w.P(sc, yb + (ya - yb) * 0.42, 0.55), 1.1, seg=14, cap='trim')


def ionic(m, x, z, base, top, r=1.45, face_n=(0, 1)):
    """A fluted Ionic column: plinth, torus, a slightly tapering shaft, echinus, volutes and abacus."""
    m.box('trim', x - r - 0.4, x + r + 0.4, base, base + 0.6, z - r - 0.4, z + r + 0.4)
    m.cyl('trim', (x, base + 0.6, z), (x, base + 1.2, z), r + 0.25, seg=16, cap='trim')
    sh0, sh1 = base + 1.2, top - 1.8
    n = 20; a = np.linspace(0, 2 * math.pi, n + 1)
    for k in range(3):
        y0 = sh0 + (sh1 - sh0) * k / 3; y1 = sh0 + (sh1 - sh0) * (k + 1) / 3
        r0 = r - 0.22 * (k / 3) ** 1.5; r1 = r - 0.22 * ((k + 1) / 3) ** 1.5
        for i in range(n):
            q = [(x + rr * math.cos(t), y, z + rr * math.sin(t)) for rr, y, t in
                 ((r0, y0, a[i]), (r0, y0, a[i + 1]), (r1, y1, a[i + 1]), (r1, y1, a[i]))]
            am = (a[i] + a[i + 1]) / 2
            face(m, 'stucco' if i % 2 else 'trim', q, (math.cos(am), 0, math.sin(am)))
    m.cyl('trim', (x, top - 1.8, z), (x, top - 1.0, z), r + 0.15, seg=16, cap='trim')
    fx, fz = face_n
    for sx in (-1, 1):                                                   # volutes, their eyes facing out
        cx, cz = x + sx * (r + 0.2) * fz, z + sx * (r + 0.2) * fx
        m.cyl('trim', (cx - fx * 1.5, top - 1.3, cz - fz * 1.5), (cx + fx * 1.5, top - 1.3, cz + fz * 1.5), 0.8, seg=12, cap='trim')
    m.box('trim', x - r - 0.6, x + r + 0.6, top - 0.5, top, z - r - 0.6, z + r + 0.6)


def banding(m, w, s0, s1, y0, y1):
    """The walls' banded staff (BB381): a shadow line every 1.7 ft."""
    for y in np.arange(y0 + 1.7, y1 - 0.5, 1.7):
        w.block(m, 'band', s0, s1, y, y + 0.22, 0.0, 0.05)


def wall_face(m, w, y0, y1, s0=0.0, s1=None):
    s1 = w.len if s1 is None else s1
    face(m, 'stucco', [w.P(s0, y0), w.P(s1, y0), w.P(s1, y1), w.P(s0, y1)], w.out3())


# ---------------------------------------------------------------- the building

def M(p, sx, sz):
    return (p[0] * sx, p[1] * sz)


def W(a, b, n, sx, sz):
    return Wall(M(a, sx, sz), M(b, sx, sz), (n[0] * sx, n[1] * sz))


def quadrant(m, sx, sz):
    """One quarter of the building's walls (sx 1 = the west half, sz 1 = the north half)."""
    # the corner pavilion's long face, with its bay and pediment
    A = W((PX, HZ), (HX, HZ), (0, 1), sx, sz)
    wall_face(m, A, PADY, WC); banding(m, A, 0, A.len, PADY, WC - 1.5)
    A.block(m, 'plinth', -0.2, A.len + 0.2, PADY, PADY + 1.4, 0, 0.5)
    bay(m, A, A.len / 2)
    pediment(m, A, 0, A.len, CT, PA)
    # its end side, set back from the wing
    B = W((HX, HZ), (HX, WZ), (1, 0), sx, sz)
    wall_face(m, B, PADY, WC); banding(m, B, 0, B.len, PADY, WC - 1.5)
    B.block(m, 'plinth', -0.2, B.len + 0.2, PADY, PADY + 1.4, 0, 0.5)
    latwin(m, B, B.len / 2, FL + 3.2, FL + 6.8, 6.0, n=2)
    latwin(m, B, B.len / 2, FL + 12.6, FL + 19.4, 6.0, n=2)
    # the wing's return and its half face, with a bay and a pediment
    C = W((HX, WZ), (WX, WZ), (0, 1), sx, sz)
    wall_face(m, C, PADY, WC); banding(m, C, 0, C.len, PADY, WC - 1.5)
    C.block(m, 'plinth', -0.2, C.len + 0.2, PADY, PADY + 1.4, 0, 0.5)
    D = W((WX, WZ), (WX, EP), (1, 0), sx, sz)
    wall_face(m, D, PADY, WC); banding(m, D, 0, D.len, PADY, WC - 1.5)
    D.block(m, 'plinth', -0.2, D.len + 0.2, PADY, PADY + 1.4, 0, 0.5)
    bay(m, D, D.len / 2, wd=11.0)
    pediment(m, D, 0, D.len, CT, PA)
    D.block(m, 'trim', D.len - 1.2, D.len + 0.6, FL, FL + CAP, 0, 0.5)            # the anta at the end porch
    # the end porch: its side wall and back wall
    E = W((WX, EP), (HX, EP), (0, -1), sx, sz)
    wall_face(m, E, PADY, FL + CAP)
    F = W((HX, EP), (HX, 0), (1, 0), sx, sz)
    wall_face(m, F, PADY, FL + CAP)
    # the long porch: side wall, back walls, the deeper centre
    G = W((PX, HZ), (PX, HZ - PD1), (-1, 0), sx, sz)
    wall_face(m, G, PADY, FL + CAP)
    H = W((PX, HZ - PD1), (PCX, HZ - PD1), (0, 1), sx, sz)
    wall_face(m, H, PADY, FL + CAP)
    I = W((PCX, HZ - PD1), (PCX, HZ - PD2), (-1, 0), sx, sz)
    wall_face(m, I, PADY, FL + CAP)
    J = W((PCX, HZ - PD2), (0, HZ - PD2), (0, 1), sx, sz)
    wall_face(m, J, PADY, FL + CAP)
    A.block(m, 'trim', -0.6, 1.2, FL, FL + CAP, 0, 0.5)                             # the anta at the long porch
    xs = plan.cols()                                                                  # openings behind each bay
    mids = [(a + b) / 2 for a, b in zip(xs, xs[1:])] + [xs[-1] + 4.0]
    for xm in mids:
        if xm <= 0:
            continue
        w_, s = (H, abs(PX - xm)) if xm > PCX else (J, abs(PCX - xm))
        rect(m, w_, s, FL, FL + 9.5, 5.5, 'trim', 0.05); rect(m, w_, s, FL, FL + 9.0, 4.5, 'door', 0.1)
        rect(m, w_, s, FL + 14.6, FL + 21.0, 5.0, 'trim', 0.05); rect(m, w_, s, FL + 15.0, FL + 20.6, 4.0, 'glass', 0.1)
    if sz > 0:
        rect(m, F, EP - 0.2, FL, FL + 10.5, 6.2, 'trim', 0.05)                       # the end door, centred
        rect(m, F, EP - 0.2, FL, FL + 10.0, 5.0, 'door', 0.1)
        rect(m, F, EP - 0.2, FL + 15.0, FL + 20.6, 5.0, 'glass', 0.1)


def long_porch(m, sz):
    """A long porch (sz 1 north): floor, ten columns, the gallery, the ceiling, the lettered entablature."""
    zf = sz * HZ
    for x0, x1, z0, z1 in ((-PX, PX, HZ - PD1, HZ), (-PCX, PCX, HZ - PD2, HZ - PD1)):
        m.box('plinth', x0, x1, PADY, FL, *sorted((sz * z0, sz * z1)))
    for x in plan.cols():
        ionic(m, x, sz * COLZ, FL, FL + CAP, face_n=(0, sz))
    za, zb = sorted((sz * (HZ - PD1), sz * (HZ - 5.0)))                              # the gallery and its front band
    m.box('plinth', -PX, PX, FL + 11.0, FL + 11.8, za, zb)
    m.box('stucco', -PX, PX, FL + 11.8, FL + 14.2, *sorted((sz * (HZ - 5.0), sz * (HZ - 5.6))))
    m.box('trim', -PX, PX, FL + 14.2, FL + 14.6, *sorted((sz * (HZ - 4.9), sz * (HZ - 5.7))))
    ceil = [(PX, HZ), (-PX, HZ), (-PX, HZ - PD1), (-PCX, HZ - PD1), (-PCX, HZ - PD2), (PCX, HZ - PD2), (PCX, HZ - PD1), (PX, HZ - PD1)]
    face(m, 'plinth', [(x, FL + CAP, sz * z) for x, z in ceil], (0, -1, 0))
    w = Wall((-sz * PX, zf), (sz * PX, zf), (0, sz))                                 # the entablature over the columns
    w.block(m, 'trim', 0, w.len, FL + CAP, FL + CAP + 1.6, -3.6, 0.3)
    wall_face(m, w, FL + CAP + 1.6, WC)
    if sz > 0:
        lettering(m, w, w.len / 2, FL + CAP + 2.5, 2.0, 'THE  STATE  OF  WASHINGTON', mat='plinth', d=0.05, depth=0.2)
    attic(m, w)


def end_porch(m, sx):
    """An end porch (sx 1 west): floor, two columns in antis, a gallery, the ceiling and the lettered frieze."""
    xa, xb = sorted((sx * HX, sx * WX))
    m.box('plinth', xa, xb, PADY, FL, -EP, EP)
    for z in (-5.0, 5.0):
        ionic(m, sx * (WX - 1.5), z, FL, FL + CAP, face_n=(sx, 0))
    g0, g1 = sorted((sx * HX, sx * (WX - 5.0)))
    m.box('plinth', g0, g1, FL + 11.0, FL + 11.8, -EP, EP)
    m.box('stucco', *sorted((sx * (WX - 5.0), sx * (WX - 5.6))), FL + 11.8, FL + 14.2, -EP, EP)
    face(m, 'plinth', [(xa, FL + CAP, -EP), (xb, FL + CAP, -EP), (xb, FL + CAP, EP), (xa, FL + CAP, EP)], (0, -1, 0))
    w = Wall((sx * WX, sx * EP), (sx * WX, -sx * EP), (sx, 0))
    w.block(m, 'trim', 0, w.len, FL + CAP, FL + CAP + 1.6, -3.0, 0.3)
    wall_face(m, w, FL + CAP + 1.6, WC)
    lettering(m, w, w.len / 2, FL + CAP + 2.5, 2.0, 'WASHINGTON', mat='plinth', d=0.05, depth=0.2)
    attic(m, w, n=3)


def attic(m, w, n=None):
    """The lattice attic over a porch (BB381, JW119): arched-top posts and lattice panels on a plinth, set on the cornice."""
    n = n or max(3, round(w.len / 9.0))
    w.block(m, 'stucco', 0, w.len, CT, CT + 0.8, -1.4, 0.0)
    w.block(m, 'trim', 0, w.len, AT - 2.6, AT - 2.0, -1.4, 0.1)
    for k in range(n + 1):
        s = w.len * k / n
        w.block(m, 'stucco', s - 0.7, s + 0.7, CT, AT - 0.7, -1.4, 0.15)
        m.cyl('trim', w.P(s, AT - 0.7, -1.4), w.P(s, AT - 0.7, 0.15), 0.7, seg=10, cap='trim')
    for k in range(n):
        a, b = w.len * k / n + 0.7, w.len * (k + 1) / n - 0.7
        y0, y1 = CT + 0.8, AT - 2.6
        w.panel(m, 'stucco', [(a, y0), (b, y0), (b, y1), (a, y1)], -0.7)
        sc, yc = (a + b) / 2, (y0 + y1) / 2
        for ang in np.linspace(0, math.pi, 4, endpoint=False):                       # the star in each panel
            ca, sa = math.cos(ang), math.sin(ang)
            rr = min(b - a, y1 - y0) / 2 - 0.25
            m.cyl('trim', w.P(sc - ca * rr, yc - sa * rr, -0.5), w.P(sc + ca * rr, yc + sa * rr, -0.5), 0.12, seg=4, cap=None)
        face(m, 'shade', [w.P(a, y0, -0.72), w.P(b, y0, -0.72), w.P(b, y1, -0.72), w.P(a, y1, -0.72)], -w.out3())


def outline_walls(m):
    """Round every outer edge: the frieze band, the dentilled cornice; the balustrade where no attic or pediment stands."""
    o = plan.outline()
    ccw = signed_area(o) > 0
    poles = []
    for i in range(len(o)):
        a, b = o[i], o[(i + 1) % len(o)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = (dz, -dx) if ccw else (-dz, dx)
        w = Wall(a, b, n)
        w.block(m, 'trim', -0.3, w.len + 0.3, WC - 1.4, WC, 0, 0.5)                   # frieze band
        w.block(m, 'trim', -1.6, w.len + 1.6, WC, WC + 0.7, 0, 1.2)                    # dentil course
        for s in np.arange(0.4, w.len, 1.1):
            w.block(m, 'shade', s - 0.25, s + 0.25, WC + 0.05, WC + 0.6, 1.2, 1.4)
        w.block(m, 'trim', -2.2, w.len + 2.2, CT - 1.3, CT, 0, 2.0)                    # cornice
        # the balustrade, skipping the porches' attics
        long_edge = abs(dz) < 1e-6 and abs(a[1]) > HZ - 1
        end_edge = abs(dx) < 1e-6 and abs(a[0]) > WX - 1
        runs = [(0.0, w.len)]
        if long_edge:
            runs = [(0.0, HX - PX), (HX + PX, w.len)]
        elif end_edge:
            runs = [(0.0, WZ - EP), (WZ + EP, w.len)]
        for s0, s1 in runs:
            w.block(m, 'stucco', s0, s1, CT, CT + PH, -1.0, -0.2)
            w.block(m, 'trim', s0 - 0.2, s1 + 0.2, CT + PH - 0.4, CT + PH, -1.2, 0.0)
            k = max(1, round((s1 - s0) / 7.0))
            for j in range(k + 1):
                s = s0 + (s1 - s0) * j / k
                w.block(m, 'trim', s - 0.5, s + 0.5, CT, CT + PH + 0.4, -1.1, -0.1)
                m.cyl('trim', w.P(s, CT + PH + 0.4, -0.6), w.P(s, CT + PH + 1.4, -0.6), 0.4, seg=8, cap='trim')
                poles.append(w.P(s, CT + PH + 0.4, -0.6))
    face(m, 'leads', [(x, CT - 0.3, z) for x, z in o], (0, 1, 0))
    return poles


def flags(m, posts):
    """Flagpoles ringing the roof (BB381, JW119): one on every second balustrade post, the lot about 24."""
    keep = []
    for p in posts:
        if all(math.hypot(p[0] - q[0], p[2] - q[2]) > 18.0 for q in keep):
            keep.append(p)
    for sz in (-1, 1):                                    # behind the long attics too (BB381)
        for x in (-40.0, -20.0, 0.0, 20.0, 40.0):
            keep.append((x, CT - 0.3, sz * (HZ - 6.0)))
    for x, y, z in keep:
        flag(m, (x, y + 1.0, z), 24.0, 3.0, (1, 0.3))


def offset(poly, d):
    """Offset a rectilinear polygon outward by d (each corner moves along the sum of its two edges' normals)."""
    ccw = signed_area(poly) > 0
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        ns = []
        for a, b in ((p0, p1), (p1, p2)):
            dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz)
            ns.append(((dz, -dx) if ccw else (-dz, dx)))
            ns[-1] = (ns[-1][0] / L, ns[-1][1] / L)
        out.append((p1[0] + d * (ns[0][0] + ns[1][0]), p1[1] + d * (ns[0][1] + ns[1][1])))
    return out


CHEEK = 1.4


def base(m):
    """The plain white base every wall stands on, down into the ground (JW119, PH75, BB381). The ground is washington_ground.py's."""
    for x0, x1, z in ((-HX, HX, HZ), (-WX, -HX, WZ), (HX, WX, WZ)):
        m.box('stucco', x0, x1, NG - 5.0, PADY, -z, z)


def north_front(m):
    """BB381: no bank here. A plain white base runs from the banded walls down to the ground, and the broad flight goes down with it
    between sloping cheeks."""
    m.box('stucco', -HX, HX, NG - 5.0, PADY, HZ - 1.0, HZ)
    n, run, half = 26, 0.85, 36.0
    rise = FL - NG
    for i in range(n):
        m.box('plinth', -half, half, NG - 4.0, FL - rise * i / n, HZ - 0.3, HZ + (i + 1) * run)
    end = n * run
    poly = [(HZ - 0.5, FL + 1.0), (HZ + 1.5, FL + 1.0), (HZ + end + 0.6, NG + 1.2), (HZ + end + 0.6, NG - 4.0), (HZ - 0.5, NG - 4.0)]
    for k in (-1, 1):
        m.prism('stucco', poly, 'x', *sorted((k * half, k * (half + CHEEK))))


def end_stair(m, sgn, foot):
    """An end porch's flight between stepped cheeks (PH75, JW119: a tall block at the porch, a low one to the foot)."""
    half, n = 11.0, round((FL - foot) / 0.54); run = 18.8 / 19 * n
    X = lambda u: sgn * (WX + u)      # noqa: E731
    for i in range(n):
        m.box('plinth', *sorted((X(-0.3), X((i + 1) * run / n))), foot - 3.0, FL - (FL - foot) * i / n, -half, half)
    for k in (-1, 1):
        z = sorted((k * half, k * 13.4))
        for u0, u1, top in ((-0.3, 7.3, FL + 0.9), (7.3, run - 0.7, foot + 4.4)):
            m.box('stucco', *sorted((X(u0), X(u1))), foot - 3.0, top - 0.5, *z)
            m.box('trim', *sorted((X(u0), X(u1 + 0.25))), top - 0.5, top, *sorted((k * (half - 0.2), k * 13.65)))


def south_steps(m):
    """JW119: a few low steps the whole length of the south porch, off the road."""
    n = 4
    for i in range(n):
        m.box('plinth', -PX, PX, GR.SOUTH_FOOT - 4.0, FL - (FL - GR.SOUTH_FOOT) * i / n, -HZ - (i + 1) * 1.2, -HZ + 0.3)


def rail(m):
    """The rail along the outer edge of the north walk (BB381, JW119): posts and three boards."""
    from shapely.geometry import LineString
    ln = LineString([p[:2] for p in GR.NORTH_WALK if -100 < p[0] < 96]).offset_curve(GR.WALK_W / 2 - 0.4)
    if ln.centroid.y < 88:
        ln = LineString([p[:2] for p in GR.NORTH_WALK if -100 < p[0] < 96]).offset_curve(-GR.WALK_W / 2 + 0.4)
    n = round(ln.length / 8.0); P = [ln.interpolate(k / n, normalized=True).coords[0] for k in range(n + 1)]
    Q = [(x, GR.level(x, z) + 0.6, z) for x, z in P]
    for x, y, z in Q:
        m.box('rail', x - 0.18, x + 0.18, y - 2.5, y + 3.1, z - 0.18, z + 0.18)
    for a, b in zip(Q, Q[1:]):
        for h in (1.0, 1.9, 2.8):
            m.cyl('rail', (a[0], a[1] + h, a[2]), (b[0], b[1] + h, b[2]), 0.13, seg=4, cap='rail')


def build():
    m = Mesh(MATS)
    face(m, 'ground', [(-150, -0.05, -120), (150, -0.05, -120), (150, -0.05, 120), (-150, -0.05, 120)], (0, 1, 0))
    base(m); north_front(m); south_steps(m); rail(m)
    for sx in (-1, 1):
        for sz in (-1, 1):
            quadrant(m, sx, sz)
    for sz in (-1, 1):
        long_porch(m, sz)
    for sx in (-1, 1):
        end_porch(m, sx)
    posts = outline_walls(m)
    flags(m, posts)
    end_stair(m, -1, GR.EAST_FOOT); end_stair(m, 1, GR.WEST_FOOT)
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'washington.glb', 0.0, 'WashingtonBuilding1905', 'washington-model/build_washington.py')
    print(f'washington.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    fid, name, san = place.sanborn(150)
    g = Polygon([plan.to_world(x, z) for x, z in plan.outline()])
    oe, on = plan.ORIGIN
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(oe, 3), 'origin_n': round(on, 3),
          'origin_note': 'GLB origin = model (x 0, z 0) at grade (the Sanborn footprint centre)',
          'rotation_ccw_deg': plan.ROT, 'plan_top_bearing_deg': round((90 - (plan.ROT + 90)) % 360, 1),
          'glb_axes': 'GLB +X = model X (west along the north front), +Y up, +Z = north (out of the front). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                  'iou': round(g.intersection(san).area / g.union(san).area, 4),
                  'hausdorff_ft': round(g.exterior.hausdorff_distance(san.exterior), 1),
                  'note': "read from the Sanborn in the building's own axes and made symmetric, not fitted",
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(g.area)},
          'grade_ft': GRADE, 'grade_note': 'the fair model ground on the Sanborn block (portland-base fair_model model_info.json)'}
    pl.update(GR.placement(GRADE))
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_id': 150},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}}]},
              open(out / 'washington_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

"""Parametric model of the Illinois Rest Pavilion (expo feature 94, ground plan no. 22 with the Lincoln Homestead), fair-time.

One storey, white staff: Ionic columns on three sides, an enclosed room across the back, a low hipped roof.
Position and size: June 1905 Sanborn, refined with four photos (scripts/camera_match.py), which share their cameras with the homestead.

Assumed (no photo): the back and the room inside, the outer walls of the room, the back wall below 6 ft, colours.
Left out: people, the crates and bundles inside the fence, the striped tent to the south.

GLB frame (feet) = the homestead's: x = its plan u, y up from its floor line, z = its plan v. The pavilion's own frame starts at its south-west column.
    python scripts/build_pavilion.py [--fast]     (--fast skips the review ground and the homestead beside it)
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT.parent / 'homestead-model'
sys.path[:0] = [str(ROOT.parent / 'building-kit'), str(HOME / 'scripts'), str(ROOT.parent / 'scripts')]
import plan  # noqa: E402  (the homestead's frame)
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere  # noqa: E402
from detail import Wall, review_ground, slope, text  # noqa: E402

d = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
FLOOR = round(d['F'], 1)
L, CO, AH, AY, CY, RY, RH, SV = (d[k] for k in ('PL', 'CO', 'AH', 'AY', 'CY', 'RY', 'RH', 'SV'))
PD = 29.7                                   # depth to the back wall
WV = 2 * SV + 1.0                           # the room's front wall, just behind the third side column
FY = d['FY'] + .05                          # the platform floor

MATS = {
    'staff': ([0.94, 0.92, 0.86, 1], .9), 'shade': ([0.84, 0.81, 0.74, 1], .9), 'flute': ([0.80, 0.77, 0.70, 1], .95), 'deck': ([0.70, 0.66, 0.57, 1], .95), 'ceiling': ([0.80, 0.77, 0.69, 1], .95), 'wall': ([0.66, 0.60, 0.50, 1], .95),
    'shingle': ([0.40, 0.37, 0.33, 1], .95), 'dark': ([0.08, 0.07, 0.06, 1], .9), 'trim': ([0.33, 0.30, 0.27, 1], .95), 'glass': ([0.16, 0.18, 0.18, 1], .25), 'sash': ([0.30, 0.22, 0.15, 1], .8), 'door': ([0.32, 0.22, 0.14, 1], .7),
    'sign': ([0.14, 0.15, 0.13, 1], .8), 'letter': ([0.95, 0.93, 0.86, 1], .8), 'chair': ([0.55, 0.40, 0.25, 1], .8), 'globe': ([0.98, 0.96, 0.90, 1], .3),
}


def lathe(m, mat, x, z, prof, seg=24):
    a = np.linspace(0, 2 * math.pi, seg + 1)
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        for p, q in zip(a, a[1:]):
            f = lambda r, y, t: (x + r * math.cos(t), y, z + r * math.sin(t))      # noqa: E731
            m.poly(mat, [f(r0, y0, p), f(r1, y1, p), f(r1, y1, q), f(r0, y0, q)] if r0 > 1e-6 else [f(r0, y0, p), f(r1, y1, p), f(r1, y1, q)])


def volute(m, w, s, y, r, o):
    """A scroll on a wall-like face: a spiral ribbon."""
    n = 26; P = lambda t, k: (s + (r * (1 - .72 * t) - k) * math.cos(-t * 4.4 * math.pi + math.pi / 2), y + (r * (1 - .72 * t) - k) * math.sin(-t * 4.4 * math.pi + math.pi / 2))      # noqa: E731
    w.face('shade', [(s + r * .97 * math.cos(a), y + r * .97 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], o)
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n; a, b, c, e = P(t0, 0), P(t1, 0), P(t1, r * .13), P(t0, r * .13); w.face('staff', [a, b, c, e], o + .07)
    w.face('staff', [(s + r * .2 * math.cos(a), y + r * .2 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], o + .09)


def column(m, x, z, corner=False, side=False):
    """Fluted Ionic: plinth, base, tapered shaft, capital with scrolls on all faces at the corners, else front and back."""
    r0, r1 = .66, .55; y0, yc = FY, AY - .92
    m.box('staff', x - .98, x + .98, y0, y0 + .3, z - .98, z + .98); lathe(m, 'staff', x, z, [(.94, y0 + .3), (.98, y0 + .42), (.9, y0 + .55), (.78, y0 + .62), (.84, y0 + .72), (.78, y0 + .84), (r0 + .03, y0 + .92)])
    n = 20; a = np.arange(n) * 2 * math.pi / n; H = [y0 + .92, y0 + (yc - y0) * .35, y0 + (yc - y0) * .7, yc]; R = [r0, r0 * .985, r0 * .93, r1]
    for k in range(3):
        for t in a:
            q = 2 * math.pi / n; f = lambda r, y, u: (x + r * math.cos(u), y, z + r * math.sin(u))      # noqa: E731
            for u0, u1, s0, s1, mat in ((t - q * .16, t + q * .16, 1, 1, 'staff'), (t + q * .16, t + q * .5, 1, .925, 'flute'), (t + q * .5, t + q * .84, .925, 1, 'flute')):
                m.poly(mat, [f(R[k] * s0, H[k], u0), f(R[k + 1] * s0, H[k + 1], u0), f(R[k + 1] * s1, H[k + 1], u1), f(R[k] * s1, H[k], u1)])
    lathe(m, 'staff', x, z, [(r1, yc), (r1 + .08, yc + .05), (r1 + .05, yc + .12), (r1 + .22, yc + .3), (r1 + .24, yc + .42)])
    b = .72; yv = AY - .53; rv = .40
    m.box('staff', x - b, x + b, AY - .42, AY - .16, z - b, z + b); m.box('staff', x - .86, x + .86, AY - .16, AY, z - .86, z + .86)
    faces = (['z'] if not side else ['x']) + (['z', 'x'] if corner else [])
    for ax in dict.fromkeys(faces):
        for sg in (-1, 1):
            w = Wall(m, ax, (z if ax == 'z' else x) + sg * .66, sg); c = x if ax == 'z' else z
            for e in (-1, 1):
                volute(m, w, c + e * .74, yv, rv, .02)
        if not corner:
            for e in (-1, 1):                                                 # the rolls between the scrolls
                p, q = ((x + e * .74, yv, z - .66), (x + e * .74, yv, z + .66)) if ax == 'z' else ((x - .66, yv, z + e * .74), (x + .66, yv, z + e * .74)); m.cyl('staff', p, q, .33, seg=14, cap=None)


def ring(m, mat, o0, o1, y0, y1):
    """A band round the building between offsets o0 (inner) and o1 (outer) from the column axes."""
    for x0, x1, z0, z1 in ((-o1, L + o1, -o1, -o0), (-o1, L + o1, PD + o0, PD + o1), (-o1, -o0, -o0, PD + o0), (L + o0, L + o1, -o0, PD + o0)):
        m.box(mat, x0, x1, y0, y1, z0, z1)


def pavilion(m):
    # platform and steps on the three open sides
    m.box('deck', -1.1, L + 1.1, FY - .3, FY, -1.1, PD + .9)
    for k, o in enumerate((1.25, 1.95, d['SF'] + .05)):
        y = FY - .62 * k; ring(m, 'staff', o - .95 if k else .6, o, y - (.62 if k < 2 else 3.5), y - (.02 if k == 0 else 0))
    # columns: four across the front, two more behind each corner
    for k in range(4):
        column(m, L * k / 3, 0, corner=k in (0, 3))
    for x in (0, L):
        for k in (1, 2):
            column(m, x, SV * k, side=True)
    # entablature
    ring(m, 'staff', -AH, AH - .1, AY, AY + .27); ring(m, 'staff', -AH, AH - .04, AY + .27, AY + .56); ring(m, 'staff', -AH, AH + .06, AY + .56, AY + .68); ring(m, 'staff', -AH, AH, AY + .68, 11.42); ring(m, 'staff', 0, AH + .1, 11.42, 11.55)
    ring(m, 'shade', 0, AH + .08, 11.55, 11.95); ring(m, 'staff', 0, CO - .22, 12.13, 12.32); ring(m, 'staff', 0, CO - .1, 12.32, CY - .1); ring(m, 'staff', 0, CO, CY - .1, CY); ring(m, 'staff', 0, AH + .22, 11.95, 12.13)
    f, b, s, n = Wall(m, 'z', -AH, -1), Wall(m, 'z', PD + AH, 1), Wall(m, 'x', -AH, -1), Wall(m, 'x', L + AH, 1)
    for w, a, e in ((f, -AH, L + AH), (b, -AH, L + AH), (s, -AH, PD + AH), (n, -AH, PD + AH)):
        k = int((e - a) / .36)
        for i in range(k):
            c = a + (e - a) * (i + .5) / k; w.box('staff', c - .11, c + .11, 11.6, 11.93, .05, .26)
        k = int((e - a + 1.4) / 1.35)
        for i in range(k + 1):
            c = a - .7 + (e - a + 1.4) * i / k; w.box('staff', c - .22, c + .22, 11.96, 12.14, .1, CO - AH - .28)
    # ILLINOIS in raised letters between two small flags, and the hanging board
    c = 19.35; text(f, 'ILLINOIS', c - .05, 10.82, .84, 0, 'trim', wide=4.1, depth=.03); text(f, 'ILLINOIS', c, 10.86, .84, 0, 'staff', wide=4.1, depth=.13); f.box('shade', c - 2.95, c + 2.95, 10.36, 10.42, 0, .04)
    for sg in (-1, 1):
        x = c + sg * 2.72; f.box('trim', x - .42, x + .36, 10.38, 11.24, 0, .03); f.solid('staff', [(x - .38, 11.28), (x + .38, 11.28), (x + .38, 10.44), (x - .38, 10.44), (x - .1 * sg - .05, 10.86)] if sg > 0 else [(x + .38, 11.28), (x - .38, 11.28), (x - .38, 10.44), (x + .38, 10.44), (x + .15, 10.86)], 0, .1)
    h = Wall(m, 'z', 1.0, -1); x0, x1 = 17.05, 22.5; h.box('sign', x0, x1, 7.95, 9.15, -.05, .05); text(h, 'REST PAVILION', (x0 + x1) / 2, 8.55, .62, .05, 'letter', wide=4.8, face='sans-serif', depth=.02)
    for p, q, r, t in ((x0, x1, 7.95, 8.03), (x0, x1, 9.07, 9.15), (x0, x0 + .08, 7.95, 9.15), (x1 - .08, x1, 7.95, 9.15)):
        h.box('letter', p, q, r, t, 0, .08)
    for x in (x0 + .3, x1 - .3):
        m.cyl('dark', (x, 9.1, 1.0), (x, 10, 1.0), .03, seg=5, cap=None)
    # roof
    e = [(-CO, CY, -CO), (L + CO, CY, -CO), (L + CO, CY, PD + CO), (-CO, CY, PD + CO)]; r0, r1 = (L / 2 - RH, RY, PD / 2), (L / 2 + RH, RY, PD / 2)
    for pts in ([e[0], e[1], r1, r0], [e[3], e[2], r1, r0], [e[1], e[2], r1], [e[0], e[3], r0]):
        slope(m, 'shingle', pts, .1, .75)
    for a, c_ in ((e[0], r0), (e[3], r0), (e[1], r1), (e[2], r1), (r0, r1)):
        m.cyl('trim', a, c_, .09, seg=6, cap=None)
    # ceiling with beams from the columns
    m.box('ceiling', 0, L, 10.35, 10.45, 0, WV)
    for k in (1, 2):
        m.box('ceiling', L * k / 3 - .4, L * k / 3 + .4, AY + .05, 10.36, 0, WV); m.box('ceiling', 0, L, AY + .05, 10.36, SV * k - .4, SV * k + .4)
    # the room behind: plastered walls, crossed panes, the double door
    w = Wall(m, 'z', WV, -1); w.face('wall', [(0, FY), (L, FY), (L, 10.4), (0, 10.4)]); w.box('sash', 0, L, FY, FY + .5, 0, .08); w.box('sash', 0, L, 5.8, 5.95, 0, .07)
    for c_, k in ((35.4, 2), (31.6, 2), (28.9, 2), (10.0, 2), (7.3, 2), (4.4, 2)):
        window(w, c_ - 1.05, c_ + 1.05, 2.9, 9.25, k)
    a, e_ = 17.2, 21.8; w.box('sash', a - .35, e_ + .35, FY, 7.75, 0, .14); w.box('door', a, e_, FY, 5.95, 0, .17)
    for p, q in ((a, (a + e_) / 2 - .05), ((a + e_) / 2 + .05, e_)):
        w.box('dark', p + .3, q - .3, FY + .9, 5.5, 0, .19); panes(w, p + .1, q - .1, 6.1, 7.5, 1, 1)
    for ax, c_, sg, p, q in (('x', -.35, -1, WV, PD), ('x', L + .35, 1, WV, PD), ('z', PD + .35, 1, -.35, L + .35)):
        v = Wall(m, ax, c_, sg); v.face('staff', [(p, -4), (q, -4), (q, AY + .1), (p, AY + .1)]); v.box('staff', p, q, FY - .1, FY + .6, 0, .12)
        for t in ([p + .35, q - .35] if ax == 'x' else [p + .35, L / 3, 2 * L / 3, q - .35]):
            v.box('staff', t - .5, t + .5, FY, AY - .5, 0, .18); v.box('staff', t - .62, t + .62, AY - .5, AY, 0, .3)
        for t in ([(p + q) / 2] if ax == 'x' else [L / 6, L / 2, 5 * L / 6]):
            window(v, t - 1.3, t + 1.3, 3.2, 8.2, 2)
    m.box('staff', 0, L, FY, 10.4, WV + .02, WV + .3)
    # hanging globes, rocking chairs
    for k in range(3):
        x = L * (k + .5) / 3
        for z in (SV * .5, SV * 1.5):
            m.cyl('dark', (x, 10.3, z), (x, 8.9, z), .025, seg=4, cap=None); sphere(m, 'globe', (x, 8.65, z), .3, seg=10, rings=7)
    for k in range(4):
        z = -.2; x = L * (k + .5) / 3 if k < 3 else None
        if x is not None:
            sphere(m, 'globe', (x, AY - .28, .0), .2, seg=8, rings=6)
    rng = np.random.default_rng(4)
    for x, z in ((36, 3.2), (33.2, 3.5), (31, 3.4), (28.5, 3.0), (24.2, 3.4), (22, 3.0), (16.4, 3.2), (13.8, 3.6), (9.5, 3.0), (6.5, 3.4), (3.4, 4.2), (3.2, 7.6), (34, 8.5), (28, 9), (20, 9.4), (12, 9), (7, 9.5), (30, 14), (22.5, 14.2), (10, 14)):
        rocker(m, x, z, rng.normal() * .5 + (math.pi if z > 12 else 0))


def panes(w, a, b, y0, y1, nx, ny, o=.18):
    """Panes each crossed corner to corner."""
    w.box('glass', a, b, y0, y1, 0, o)
    for i in range(nx):
        for j in range(ny):
            p, q, r, t = a + (b - a) * i / nx, a + (b - a) * (i + 1) / nx, y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            for (s0, t0), (s1, t1) in (((p, r), (q, t)), ((p, t), (q, r))):
                k = .045; dx, dy = s1 - s0, t1 - t0; g = math.hypot(dx, dy); nx_, ny_ = -dy / g * k, dx / g * k
                w.quad('sash', [(s0 - nx_, t0 - ny_, o + .02), (s1 - nx_, t1 - ny_, o + .02), (s1 + nx_, t1 + ny_, o + .02), (s0 + nx_, t0 + ny_, o + .02)])
    for i in range(nx + 1):
        s = a + (b - a) * i / nx; w.box('sash', s - .07, s + .07, y0, y1, 0, o + .05)
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny; w.box('sash', a, b, y - .07, y + .07, 0, o + .05)


def window(w, a, b, y0, y1, nx):
    w.box('sash', a - .25, b + .25, y0 - .25, y1 + .25, 0, .12); w.box('sash', a - .35, b + .35, y0 - .3, y0 - .12, 0, .28); panes(w, a, b, y0, y1, nx, 5)


def rocker(m, x, z, a):
    ca, sa = math.cos(a), math.sin(a); T = lambda u, y, v: (x + u * ca - v * sa, FY + y, z + u * sa + v * ca)      # noqa: E731
    for u in (-.8, .8):
        pts = [T(u, .02 + .22 * (v / 1.5) ** 2, v) for v in np.linspace(-1.35, 1.5, 7)]
        for p, q in zip(pts, pts[1:]):
            m.cyl('chair', p, q, .07, seg=5, cap=None)
        m.cyl('chair', T(u, .12, -.75), T(u, 2.15, -.75), .07, seg=5, cap=None); m.cyl('chair', T(u, .12, .7), T(u, 3.9, 1.25), .07, seg=5, cap=None); m.cyl('chair', T(u, 2.15, -.9), T(u, 2.2, .95), .09, seg=5, cap=None)
    m.poly('chair', [T(-.8, 1.4, -.8), T(.8, 1.4, -.8), T(.8, 1.3, .8), T(-.8, 1.3, .8)], two_sided=True); m.cyl('chair', T(-.85, 3.8, 1.23), T(.85, 3.8, 1.23), .1, seg=5, cap=None); m.cyl('chair', T(-.8, 1.9, .9), T(.8, 1.9, .9), .06, seg=5, cap=None)
    for k in range(6):
        u = -.6 + k * .24; m.cyl('chair', T(u, 1.9, .9), T(u, 3.8, 1.22), .045, seg=4, cap=None)


# ---------------------------------------------------------------- placing
_a = math.radians(d['PA']); _c, _s = math.cos(_a), math.sin(_a)


def home(u, v): return (d['PQ'] + u * _c - v * _s, d['PF'] + u * _s + v * _c)


def build():
    k = Mesh(MATS); pavilion(k); m = Mesh(MATS); R = np.array([[_c, 0, _s], [0, 1, 0], [-_s, 0, _c]]); merge(m, k, R, np.array([d['PQ'], 0, d['PF']])); return m


def merge(m, k, R=np.eye(3), T=np.zeros(3), prefix=''):
    for mat, (P, N, I) in k.parts.items():
        if prefix and P:
            m.mats[prefix + mat] = k.mats[mat]; m.parts.setdefault(prefix + mat, ([], [], []))
        base = 0
        for p, n, i in zip(P, N, I):
            m.add(prefix + mat, p @ R + T, n @ R, np.asarray(i) - base); base += len(p)
    m.parts = {q: v for q, v in m.parts.items() if v[0]}


def ground():
    """The steps' foot on three sides (UW PH Coll 105.20, Sights and Scenes p. 51), level behind."""
    q = [(-3.4, -3.4, -2.5), (10, -3.4, -2.5), (22, -3.4, -2.5), (34, -3.4, -2.5), (L + 3.4, -3.4, -2.45), (-3.4, 6, -2.4), (-3.4, 15, -2.3), (-3.4, 24, -2.1), (-3, PD + 3, -1.9), (12, PD + 3, -1.8), (26, PD + 3, -1.7), (L + 3, PD + 3, -1.6), (L + 3.2, 4, -2.35), (L + 3.2, 14, -2.1), (L + 3.2, 22, -1.8), (8, 10, -2.4), (30, 10, -2.4), (8, 24, -2.2), (30, 24, -2.1)]
    W = lambda u, v: [round(c, 2) for c in plan.to_world(*home(u, v))]      # noqa: E731
    return [{'ring': [W(-5, -5), W(L + 4.5, -5), W(L + 4.5, PD + 5), W(-5, PD + 5)], 'spots': [W(u, v) + [round(FLOOR + h, 2)] for u, v, h in q], 'pins': [], 'feather_ft': 6}]


def main():
    m = build(); print('triangles, bytes', write_glb(m, ROOT / 'out' / 'pavilion.glb', 0.0, 'pavilion', 'illinois-pavilion-model/build_pavilion.py'))
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1], 'origin_note': "GLB origin = the Lincoln Homestead's (homestead-model/scripts/plan.py): its south-west corner at its floor line",
               'rotation_ccw_deg': round(math.degrees(math.atan2(plan.EU[1], plan.EU[0])), 2), 'glb_axes': "GLB +X = the homestead's plan u (north along the front), +Y up, +Z = plan v (east). Metres.",
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y', 'spot_surfaces_2913': ground(), 'grade_order': 2, 'grade_ft': FLOOR,
               'grade_note': "the homestead's floor line (city datum); the pavilion's floor is 0.6 ft below it", 'footprint_2913': [[round(c, 1) for c in plan.to_world(*home(*p))] for p in ((-1.2, -1.2), (L + 1.2, -1.2), (L + 1.2, PD + .4), (-1.2, PD + .4))],
               'heights_ft_above_grade': {'floor': round(FY, 2), 'column_top': round(AY, 2), 'eave': round(CY, 2), 'ridge': round(RY, 2)}, 'plan_source': 'Sanborn June 1905 sheet 1 (Pavilion), refined with photos'}, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    if '--fast' not in sys.argv:
        sp = importlib.util.spec_from_file_location('bh', HOME / 'scripts' / 'build_homestead.py'); bh = importlib.util.module_from_spec(sp); sp.loader.exec_module(bh)
        h = Mesh(bh.MATS); bh.homestead(h); bh.fence(h); merge(m, h, prefix='h_'); review_ground(m, plan, FLOOR, ROOT / 'out' / 'placement.json', (-150, 120), (-110, 120)); write_glb(m, ROOT / 'out' / 'pavilion_review.glb', 0.0, 'pavilion', 'illinois-pavilion-model/build_pavilion.py')


if __name__ == '__main__':
    main()

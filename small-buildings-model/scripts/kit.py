"""Shared pieces for the leftover small buildings, the Swiss Chalet and the Irrigation Building (2026-12-22).
Feet: x east, y up (city datum), z south from a round world origin. Local frame At: s along the bearing, t to its right, v up."""
import json, math, sys  # noqa: E401
from pathlib import Path
import cv2, numpy as np  # noqa: E401
from pyogrio.raw import read
from shapely import from_wkb
LC = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(LC / 'building-kit'), str(LC / 'scripts')]
from mesh import Mesh, write_glb  # noqa: E402,F401
from terrain_cuts import apply_cuts  # noqa: E402
from detail import Wall, text  # noqa: E402
_g = {}


def ground(e, n):
    """The fair's graded ground, city datum ft (this model's own grading excepted on a first build)."""
    if 'D' not in _g:
        D = cv2.imread(str(LC / 'qgis/terrain/combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32); T = [float(v) for v in (LC / 'qgis/terrain/combined_dem.tfw').read_text().split()]
        raw = D > -900; near = cv2.dilate((~raw).astype(np.uint8), np.ones((41, 41), np.uint8)) > 0      # within 40 ft of missing terrain the grading's blend is garbage (it raised f37 250 ft)
        R = D.copy(); apply_cuts(D, T[4] - T[0] / 2, T[5] - T[3] / 2, T[0]); D = np.where(near & raw & (abs(D - R) > 12), R, D); _g.update(D=D, T=T)
    D, T = _g['D'], _g['T']; i, j = int(round((n - T[5]) / T[3])), int(round((e - T[4]) / T[0])); v = float(D[i, j])
    if v < -900:                                                     # no terrain here: the nearest that there is
        W = D[max(i - 60, 0):i + 61, max(j - 60, 0):j + 61]; y, x = np.nonzero(W > -900); assert len(y), f'no terrain near {e:.0f}, {n:.0f}'; k = np.argmin((y - min(i, 60)) ** 2 + (x - min(j, 60)) ** 2); v = float(W[y[k], x[k]])
    return v


def ring(fid):
    """A Sanborn outline by feature id (qgis/expo-model.gpkg buildings, read only)."""
    if 'b' not in _g:
        m, _, g, d = read(LC / 'qgis/expo-model.gpkg', layer='buildings'); i = list(m['fields']).index('feature_id'); _g['b'] = {int(f): from_wkb(w) for f, w in zip(d[i], g) if f not in (None, '') and f == f}
    p = _g['b'][fid]; p = max(getattr(p, 'geoms', [p]), key=lambda q: q.area); return np.array([c[:2] for c in p.minimum_rotated_rectangle.exterior.coords][:-1]), np.array([p.centroid.x, p.centroid.y])


def rect(fid):
    """Centre, bearing of the long side, length and width of an outline's rectangle."""
    r, _ = ring(fid); a, b = r[1] - r[0], r[2] - r[1]
    if np.hypot(*b) > np.hypot(*a): a, b = b, a
    return r.mean(0), math.degrees(math.atan2(a[0], a[1])) % 180, float(np.hypot(*a)), float(np.hypot(*b))


class At:
    def __init__(s, O, e, n, br, y):
        s.o = (e - O[0], O[1] - n); b = math.radians(br); s.f = (math.sin(b), -math.cos(b)); s.r = (math.cos(b), math.sin(b)); s.y = y; s.O = O

    def __call__(s, a, t, v): return (s.o[0] + s.f[0] * a + s.r[0] * t, s.y + v, s.o[1] + s.f[1] * a + s.r[1] * t)
    def world(s, a, t): p = s(a, t, 0); return (s.O[0] + p[0], s.O[1] - p[2])
    def gnd(s, a, t): return ground(*s.world(a, t)) - s.y


class Face(Wall):
    """detail.Wall on a local frame: the plane s = c or t = c, outward by sign; u runs along it."""
    def __init__(self, m, Q, axis, c, sign):
        self.m, self.Q, self.ax, self.c, self.sign = m, Q, axis, c, sign; self.n = np.subtract(self.P(0, 0, 1), self.P(0, 0, 0)); self.dirn = 1 if (axis == 't') == (sign < 0) else -1
        a, b, e = self.P(0, 0, 0), self.P(1, 0, 0), self.P(0, 1, 0); self.dirn = 1 if np.cross(np.subtract(b, a), np.subtract(e, a)) @ self.n > 0 else -1      # capitals read this way along u

    def P(self, u, y, o): return self.Q(u, self.c + self.sign * o, y) if self.ax == 't' else self.Q(self.c + self.sign * o, u, y)

    def box(self, mat, u0, u1, y0, y1, o0, o1): self.solid(mat, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], o0, o1); self.face(mat, [(u0, y0), (u1, y0), (u1, y1), (u0, y1)], o0)

    def window(self, u, y0, y1, w, cols=2, rows=2, trim='trim', glass='glass', bar=.12, cas=.35, o=0.):
        h = w / 2; self.face(glass, [(u - h, y0), (u + h, y0), (u + h, y1), (u - h, y1)], o + .05)
        for a, b, c, d in ((u - h - cas, u - h, y0 - cas, y1 + cas), (u + h, u + h + cas, y0 - cas, y1 + cas), (u - h, u + h, y1, y1 + cas), (u - h - .1, u + h + .1, y0 - cas, y0)): self.box(trim, a, b, c, d, o, o + .22)
        for i in range(1, cols): x = u - h + w * i / cols; self.box(trim, x - bar / 2, x + bar / 2, y0, y1, o + .05, o + .13)
        for i in range(1, rows): y = y0 + (y1 - y0) * i / rows; self.box(trim, u - h, u + h, y - bar / 2, y + bar / 2, o + .05, o + .13)

    def door(self, u, y0, y1, w, trim='trim', mat='door', cas=.4, o=0.):
        h = w / 2; self.face(mat, [(u - h, y0), (u + h, y0), (u + h, y1), (u - h, y1)], o + .06)
        for a, b, c, d in ((u - h - cas, u - h, y0, y1 + cas), (u + h, u + h + cas, y0, y1 + cas), (u - h, u + h, y1, y1 + cas)): self.box(trim, a, b, c, d, o, o + .22)

    def disc(self, mat, u, y, ru, ry, o, n=20): self.face(mat, [(u + ru * math.cos(2 * math.pi * i / n), y + ry * math.sin(2 * math.pi * i / n)) for i in range(n)], o)

    def ringd(self, mat, u, y, r0, r1, k, o0, o1, n=20):
        """An oval ring (k = height over width), standing proud of the wall."""
        c = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
        for (a, b), (e, f) in zip(c, c[1:] + c[:1]): self.solid(mat, [(u + r0 * a, y + r0 * k * b), (u + r1 * a, y + r1 * k * b), (u + r1 * e, y + r1 * k * f), (u + r0 * e, y + r0 * k * f)], o0, o1)


def slab(m, mat, Q, s0, s1, t0, t1, v0, v1):
    c = [Q(s, t, v) for v in (v0, v1) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]; mid = np.mean(c, 0)
    for i in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        p = [np.array(c[k]) for k in i]; m.poly(mat, p if np.cross(p[1] - p[0], p[2] - p[0]) @ (np.mean(p, 0) - mid) > 0 else p[::-1])


def beam(m, mat, Q, a, b, w, h=None):
    """A square bar between two local points (s, t, v)."""
    h = h or w; p, q = np.array(Q(*a)), np.array(Q(*b)); d = (q - p) / np.linalg.norm(q - p); x = np.cross(d, [0, 1, 0]); x = np.array([1., 0, 0]) if np.linalg.norm(x) < 1e-3 else x / np.linalg.norm(x); y = np.cross(x, d)
    c = [(x * i * w + y * j * h) / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; mid = (p + q) / 2
    for i in range(4):
        r = [p + c[i], q + c[i], q + c[(i + 1) % 4], p + c[(i + 1) % 4]]; m.poly(mat, r if np.cross(r[1] - r[0], r[2] - r[0]) @ (np.mean(r, 0) - mid) > 0 else r[::-1])
    for e, s in ((p, -1), (q, 1)):
        r = [e + k for k in c]; m.poly(mat, r if np.cross(r[1] - r[0], r[2] - r[0]) @ d * s > 0 else r[::-1])


def sheet(m, mat, pts, under=None, t=.25):
    """A roof plane seen from both sides, with a thin edge."""
    p = np.array(pts, float); n = np.cross(p[1] - p[0], p[2] - p[0]); p = p if n[1] > 0 else p[::-1]; q = p - [0, t, 0]; m.poly(mat, p); m.poly(under or mat, q[::-1])
    for i in range(len(p)): j = (i + 1) % len(p); m.poly(mat, [p[i], p[j], q[j], q[i]], two_sided=True)


def hip(m, mat, Q, L, D, o, y, rise, under=None, t=.25, run=None):
    """Hip roof over L (s) by D (t): eaves at height y, o outside the walls. run = how far in the ridge ends start (default: equal pitch)."""
    a, b = L / 2 + o, D / 2 + o; r = max(a - (run if run is not None else b), 0.)
    if a < b: a, b, S = b, a, (lambda s, t_, v: Q(t_, s, v)); r = max(a - (run if run is not None else b), 0.)
    else: S = Q
    e = [S(-a, -b, y), S(a, -b, y), S(a, b, y), S(-a, b, y)]; g = [S(-r, 0, y + rise), S(r, 0, y + rise)]
    for q in (([e[0], e[1], g[1], g[0]], [e[2], e[3], g[0], g[1]]) if r > .01 else ([e[0], e[1], g[0]], [e[2], e[3], g[0]])): sheet(m, mat, q, under, t)
    for q in ([e[1], e[2], g[1]], [e[3], e[0], g[0]]): sheet(m, mat, q, under, t)


def place(path, O, extra=None):
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': O[0], 'origin_n': O[1], 'origin_note': 'round point', 'rotation_ccw_deg': 0., 'glb_axes': 'GLB +X = east, +Y up, +Z = south. Metres.',
               'how_to_place': 'easting/northing = origin + (X_m, -Z_m) / 0.3048 in ft; elevation = grade + Y', 'grade_ft': 0., 'grade_note': 'heights are already city datum', **(extra or {})}, open(path, 'w'), indent=1)

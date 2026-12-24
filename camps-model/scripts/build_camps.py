"""The fair's two soldiers' camps, 1905. out/camps.glb, out/placement.json. Feet: x east, y up (city datum), z south from ORIGIN.

Exposition Guards' camp (ground plan 25): west of the pergola (f237) on the garden slope, from LoC stereoview 2022654047 through the
re-solved camera for it (gardens-model/data, 2026-12-23; the rows' ends to about 5 ft). Three rows of
wall tents, the right-hand row counted at 16, the middle one at 12 or 13; the third is mostly hidden, its count a guess.
U.S. Military Camp (84), peninsula: tents from UO PH037 AM00165 (solve_165.py, 50-100 ft along the line of sight); mess house (f339), stage
(f340), W.C. (f338) on the Sanborn's outlines. Their fronts are in no photo: plain board buildings, assumed."""
import json, math, sys  # noqa: E401
from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[1]; LC = R.parent; sys.path[:0] = [str(LC / 'building-kit'), str(LC / 'scripts')]
from mesh import Mesh, write_glb  # noqa: E402
from terrain_cuts import apply_cuts  # noqa: E402
E0, N0 = 7635500., 691500.
MATS = {'canvas': ([.93, .92, .87, 1], 1.), 'canvas2': ([.80, .78, .71, 1], 1.), 'seam': ([.55, .53, .47, 1], 1.), 'door': ([.20, .18, .15, 1], 1.), 'board': ([.62, .57, .48, 1], 1.), 'trim': ([.86, .84, .78, 1], 1.), 'roof': ([.33, .30, .27, 1], 1.), 'deck': ([.66, .58, .45, 1], 1.),
        'dark': ([.09, .08, .07, 1], 1.), 'pole': ([.50, .42, .31, 1], 1.), 'glass': ([.20, .24, .27, 1], .5)}
DEM = cv2.imread(str(LC / 'qgis/terrain/combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32); TF = [float(v) for v in (LC / 'qgis/terrain/combined_dem.tfw').read_text().split()]


def ground(e, n): return float(DEM[int(round((n - TF[5]) / TF[3])), int(round((e - TF[4]) / TF[0]))])


class At:
    """Local frame at a world point: s along the bearing, t to its right, v up from the ground (or a given level)."""
    def __init__(s, e, n, br, y=None): s.o = (e - E0, N0 - n); b = math.radians(br); s.f = (math.sin(b), -math.cos(b)); s.r = (math.cos(b), math.sin(b)); s.y = ground(e, n) if y is None else y
    def __call__(s, a, t, v): return (s.o[0] + s.f[0] * a + s.r[0] * t, s.y + v, s.o[1] + s.f[1] * a + s.r[1] * t)


def slab(m, mat, Q, s0, s1, t0, t1, v0, v1):
    c = [Q(s, t, v) for v in (v0, v1) for s, t in ((s0, t0), (s1, t0), (s1, t1), (s0, t1))]
    for i in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): m.poly(mat, [c[k] for k in i], two_sided=True)


def wall_tent(m, Q, w, l, eave, ridge, door=1, fly=False):
    """Ridge along s, front at +s (door = 0: closed); w across, l long. Eaves a little outside the walls; the skirt runs into the ground."""
    h, k = w / 2, l / 2; o = .45; ye = eave - (ridge - eave) * o / h
    for t in (-1, 1):
        m.poly('canvas', [Q(-k, t * (h + o), ye), Q(k, t * (h + o), ye), Q(k, 0, ridge), Q(-k, 0, ridge)], two_sided=True)
        g = .45; yg = ridge - (ridge - eave) * g / h; m.poly('seam', [Q(-k, t * g, yg + .03), Q(k, t * g, yg + .03), Q(k, 0, ridge + .03), Q(-k, 0, ridge + .03)], two_sided=True)      # the ridge pole's line: sets the packed tents apart
        m.poly('canvas2', [Q(-k, t * h, -.6), Q(k, t * h, -.6), Q(k, t * h, eave), Q(-k, t * h, eave)], two_sided=True)
        if fly: m.poly('canvas', [Q(-k - .8, t * (h + 1.6), eave - .5), Q(k + .8, t * (h + 1.6), eave - .5), Q(k + .8, 0, ridge + .5), Q(-k - .8, 0, ridge + .5)], two_sided=True)
    for s in (-k, k): m.poly('canvas', [Q(s, -h, -.6), Q(s, h, -.6), Q(s, h, eave), Q(s, 0, ridge), Q(s, -h, eave)], two_sided=True)
    if door: m.poly('door', [Q(k + .06, -.12 * w, 0), Q(k + .06, .12 * w, 0), Q(k + .06, .02 * w, ridge * .8), Q(k + .06, -.02 * w, ridge * .8)], two_sided=True)


def bell_tent(m, Q, w, h):
    """The square pyramidal tent of the lake camp: low wall, pointed top, door at +s."""
    k = w / 2; e = 2.2; c = [(k, -k), (k, k), (-k, k), (-k, -k)]
    for (a, b), (g, d) in zip(c, c[1:] + c[:1]):
        m.poly('canvas2', [Q(a, b, -.6), Q(g, d, -.6), Q(g, d, e), Q(a, b, e)], two_sided=True); m.poly('canvas', [Q(a * 1.05, b * 1.05, e - .25), Q(g * 1.05, d * 1.05, e - .25), Q(0, 0, h)], two_sided=True)
    f = lambda v: k * 1.05 * (1 - (v - e + .25) / (h - e + .25)) + .08      # noqa: E731
    m.poly('door', [Q(k + .08, -1.2, 0), Q(k + .08, 1.2, 0), Q(k * 1.05 + .08, 1.2, e - .25), Q(k * 1.05 + .08, -1.2, e - .25)], two_sided=True); m.poly('door', [Q(k * 1.05 + .08, -1.2, e - .25), Q(k * 1.05 + .08, 1.2, e - .25), Q(f(5.6), .5, 5.6), Q(f(5.6), -.5, 5.6)], two_sided=True)


def guards(m):
    rows = (((7635513, 689512.5), (7635460.5, 689651.5), 16), ((7635484.5, 689525), (7635440.8, 689641.6), 13), ((7635476, 689527), (7635433.7, 689639), 13)); side = (-1, 1, -1)
    for ((e0, n0), (e1, n1), k), d in zip(rows, side):
        br = math.degrees(math.atan2(e1 - e0, n1 - n0)); step = math.hypot(e1 - e0, n1 - n0) / (k - 1)
        for i in range(k): wall_tent(m, At(e0 + (e1 - e0) * i / (k - 1), n0 + (n1 - n0) * i / (k - 1), br + 90 * d), min(7.4, step - 1.7), 6.9, 3.0, 7.9)
    a, b, c, d = (np.array(p, float) for p in (*rows[0][:2], *rows[1][:2])); p0, p1 = (a + c) / 2, (b + d) / 2; br = math.degrees(math.atan2(*(p1 - p0)))      # duckboards of the street between them
    for i in range(15): slab(m, 'deck', At(*(p0 + (p1 - p0) * (i + .3) / 15), br), -.6, .6, -7.5, 7.5, -.2, .14)
    wall_tent(m, At(7635444, 689668, 156), 11, 10, 3.6, 9.2); wall_tent(m, At(7635502, 689488, -114), 16, 22, 5.5, 12, fly=True); wall_tent(m, At(7635474, 689478, -114), 26, 34, 5.8, 16)      # the street's end; the two large ones at its head


def shed(m, Q, L, D, h0, h1, wall='board', roof='roof', open_front=False, windows=0):
    """Long building, ridge along s: walls h0, ridge h1; front at +t."""
    k, d, o = L / 2, D / 2, 1.0
    for t in (-1, 1):
        if not (open_front and t > 0): m.poly(wall, [Q(-k, t * d, -1), Q(k, t * d, -1), Q(k, t * d, h0), Q(-k, t * d, h0)], two_sided=True)
        y = h0 - (h1 - h0) * o / d; m.poly(roof, [Q(-k - o, t * (d + o), y), Q(k + o, t * (d + o), y), Q(k + o, 0, h1), Q(-k - o, 0, h1)], two_sided=True)
    for s in (-k, k): m.poly(wall, [Q(s, -d, -1), Q(s, d, -1), Q(s, d, h0), Q(s, 0, h1), Q(s, -d, h0)], two_sided=True)
    if open_front:
        for i in range(int(L / 10) + 1): s = -k + i * L / int(L / 10); slab(m, 'pole', Q, s - .25, s + .25, d - .5, d, -.5, h0)
    for i in range(windows):
        s = -k + (i + .5) * L / windows
        for t in (-1, 1): e = t * (d + .06); dr = i == windows // 2; m.poly('door' if dr else 'glass', [Q(s - 1.6, e, 0 if dr else 3.2), Q(s + 1.6, e, 0 if dr else 3.2), Q(s + 1.6, e, 7), Q(s - 1.6, e, 7)], two_sided=True)


def lake_camp(m):
    J = json.load(open(R / 'data/cam_165.json')); T, cam = J['tents_e_n_width'], J['camera_world']; to = lambda e, n: math.degrees(math.atan2(cam[0] - e, cam[1] - n)) % 360      # noqa: E731
    seen = []
    def put(e, n):                                                  # keep off the bank the ray's end may fall on
        y = ground(e, n)
        while y < 23.5: e -= 4.; y = ground(e, n)
        seen.append((round(e), round(n), round(y, 1))); return e, n
    for e, n, w in T['bell']: bell_tent(m, At(*put(e, n), to(e, n)), min(max(w, 12.), 16.), .66 * min(max(w, 12.), 16.))
    for e, n, w in T['wall']: Q = At(*put(e, n), to(e, n) + 90); wall_tent(m, Q, 14, w, 4.5, 11.5, door=0)
    for e, n, w in T['fly']:                                        # dark board or canvas fronts, flat topped, in front of the tents
        Q = At(*put(e, n), to(e, n)); slab(m, 'board', Q, -5, 5, -w / 2, w / 2, -.6, 7.6); slab(m, 'canvas2', Q, -5.6, 5.8, -w / 2 - .5, w / 2 + .5, 7.6, 7.9); [slab(m, 'door', Q, 5.0, 5.08, t - 1.2, t + 1.2, 0, 6.3) for t in (-w / 4, w / 4)]
    e, n, w = T['shed'][0]; shed(m, At(*put(e, n), to(e, n) - 90), w, 18, 7.5, 11.5, open_front=True)
    print('lake camp', seen)
    a, b = np.array((7635435.6, 693321.3)), np.array((7635529.9, 693372.1)); c = np.array((7635447.4, 693299.4)); mid = (a + b + 2 * c + (b - a)) / 4 + 0.; mid = ((a + b) / 2 + (c + (b - a) / 2)) / 2; L, D = float(np.hypot(*(b - a))), float(np.hypot(*(c - a)))
    shed(m, At(*mid, math.degrees(math.atan2(*(b - a)))), L, D, 9.5, 15.5, windows=9)                                   # mess house: one storey on the Sanborn
    a, b, c = np.array((7635317.4, 693345.7)), np.array((7635349.4, 693369.1)), np.array((7635326.6, 693333.1)); mid = (b + c) / 2; L, D = float(np.hypot(*(b - a))), float(np.hypot(*(c - a)))
    Q = At(*mid, math.degrees(math.atan2(*(b - a)))); Q.y = max(Q.y, 24.); slab(m, 'board', Q, -L / 2, L / 2, -D / 2, D / 2, -4, 3.4); slab(m, 'deck', Q, -L / 2 - .4, L / 2 + .4, -D / 2 - .4, D / 2 + .4, 3.4, 3.7)      # the stage: a platform with a back wall and a sloping roof
    slab(m, 'board', Q, -L / 2, L / 2, -D / 2, -D / 2 + .4, 3.7, 13); [slab(m, 'board', Q, s, s + .4, -D / 2, D / 2, 3.7, 12.6) for s in (-L / 2, L / 2 - .4)]; m.poly('roof', [Q(-L / 2 - 1, -D / 2 - 1, 12.6), Q(L / 2 + 1, -D / 2 - 1, 12.6), Q(L / 2 + 1, D / 2 + 1.5, 15.5), Q(-L / 2 - 1, D / 2 + 1.5, 15.5)], two_sided=True)
    [slab(m, 'trim', Q, s - .3, s + .3, D / 2 - .5, D / 2, 3.7, 14.8) for s in (-L / 2 + .3, L / 2 - .3)]; slab(m, 'trim', Q, -L / 2, L / 2, D / 2 - .5, D / 2, 12.8, 15)


if __name__ == '__main__':
    x0, y1 = TF[4] - TF[0] / 2, TF[5] - TF[3] / 2; apply_cuts(DEM, x0, y1, TF[0], **({'datum': 0.} if 'datum' in apply_cuts.__code__.co_varnames[:apply_cuts.__code__.co_argcount] else {}))
    m = Mesh(MATS); guards(m); lake_camp(m); print(write_glb(m, R / 'out/camps.glb', 0., 'camps', 'camps-model/build_camps.py'))
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': E0, 'origin_n': N0, 'origin_note': 'round point between the two camps', 'rotation_ccw_deg': 0., 'glb_axes': 'GLB +X = east, +Y up, +Z = south. Metres.',
               'how_to_place': 'easting/northing = origin + (X_m, -Z_m) / 0.3048 in ft; elevation = grade + Y', 'grade_ft': 0., 'grade_note': 'heights are already city datum'}, open(R / 'out/placement.json', 'w'), indent=1)

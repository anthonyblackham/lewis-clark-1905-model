"""Streetcars to the Main Entrance: an open and a closed car, the Fair loop's track, and passengers who get off at the gate. Whimsy, with sources (README.md).
    python build_streetcar.py       out/car_open.glb, car_closed.glb, passengers.glb, line.glb and placement.json
Cars in feet: x forward, y up from the rail, z to the right, the origin midway between the trucks. t0_* and t1_* are the front and rear
trucks, drawn about their own pivots; the viewer turns them (rigTram in scripts/viewer_template.html)."""
import csv, json, math, struct, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union
H = Path(__file__).resolve().parents[1]; ROOT = H.parent; sys.path[:0] = [str(ROOT / 'building-kit'), str(ROOT / 'scripts')]
from mesh import Mesh, write_glb
import backdrop
from fair_rest import drape
FT = .3048; GEN = 'streetcar-model/scripts/build_streetcar.py'; OUT = H / 'out'

# ---- the cars, scaled from the two blueprints (31 ft over all, 30 in wheels: 0.01702 ft a pixel)
RED, CREAM, ROOFC, IRON, WOOD, GLASS = (.36, .075, .06), (.80, .71, .50), (.42, .41, .38), (.07, .07, .075), (.42, .26, .13), (.10, .13, .15)
SUITS = [(.09, .09, .11), (.22, .17, .13), (.17, .19, .24), (.33, .31, .28), (.72, .69, .62), (.30, .12, .13), (.20, .27, .36), (.62, .55, .42)]
SKIN, STRAW = (.72, .52, .40), (.80, .70, .46)
TRUCK, WB, GAUGE, HALF = 7.03, 3.95, 3.5, 4.0       # truck centres from the middle, wheelbase; gauge and half width are not on the drawings


def new():
    c = dict(red=RED, cream=CREAM, roof=ROOFC, iron=IRON, wood=WOOD, pane=GLASS, bulb_pane=GLASS, skin=SKIN, straw=STRAW, bulb=(1., .93, .75), **{f'suit{i}': s for i, s in enumerate(SUITS)})
    return Mesh({**{k: ([*v, 1.], .85 if k != 'pane' else .25) for k, v in c.items()}, **{f't{i}_iron': ([*IRON, 1.], .6) for i in (0, 1)}})


def trucks(m):
    for i in (0, 1):
        k = f't{i}_iron'
        for x in (-WB / 2, WB / 2):
            for z in (-GAUGE / 2, GAUGE / 2): m.cyl(k, (x, 1.25, z - .16), (x, 1.25, z + .16), 1.25, 18, k)
            m.cyl(k, (x, 1.25, -GAUGE / 2), (x, 1.25, GAUGE / 2), .16, 6, None)
        for z in (-GAUGE / 2 - .5, GAUGE / 2 + .35):
            m.box(k, -4.7, 4.7, .75, 1.05, z, z + .15); m.box(k, -1.6, 1.6, 1.45, 1.9, z, z + .15)
        m.box(k, -.9, .9, .7, 1.8, -GAUGE / 2 + .25, GAUGE / 2 - .25)                                    # the motors


def roof(m, eave, base, top, body, over, end, w):
    """The low roof with its curved hoods, and the raised middle with its small windows."""
    X = np.r_[-end, -end * .97, np.linspace(-end * .9, -body, 5), np.linspace(body, end * .9, 5), end * .97, end]; n = 11; W = np.linspace(-1, 1, n); P = []
    for x in X:
        d = max(0, (abs(x) - body) / (end - body)); rise = (base + .3 - eave) * (1 - d ** 1.8); hw = w * (1 - .38 * d ** 3)
        P.append([(x, eave + rise * (1 - abs(u) ** 2.4) + .02, u * hw) for u in W])
    P = np.array(P); du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(dv, du); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; N *= np.sign(N[..., 1:2] + 1e-9)
    I = [k for i in range(len(X) - 1) for j in range(n - 1) for a in [i * n + j] for k in (a, a + 1, a + n, a + 1, a + n + 1, a + n)]
    m.add('roof', P.reshape(-1, 3), N.reshape(-1, 3), I); m.add('cream', P.reshape(-1, 3) - [0, .12, 0], -N.reshape(-1, 3), np.array(I).reshape(-1, 3)[:, ::-1].ravel())
    for s in (-1, 1): m.box('cream', -body - .6, body + .6, eave - .16, eave + .1, s * (w - .12), s * (w + .02))
    m.box('cream', -body, body, base - .25, top - .32, -2.0, 2.0)
    for s in (-1, 1):
        for a, b in zip(np.linspace(-body + .1, body, 10)[:-1], np.linspace(-body + .1, body, 10)[1:]): m.box('pane', a, b - .25, base + .1, top - .42, s * 2.0, s * 2.04)
    m.prism('roof', [(-2.45, top - .32), (2.45, top - .32), (2.3, top - .12), (1.2, top), (-1.2, top), (-2.3, top - .12)], 'x', -over, over)
    m.cyl('iron', (-.8, top + .55, 0), (-10.5, 18.0, 0), .07, 6, 'iron'); m.box('iron', -2, .6, top, top + .55, -.35, .35)      # the trolley pole, trailing up to the wire


def sign(m, x, y):
    m.box('iron', x, x + .25, y, y + .85, -1.7, 1.7); m.box('cream', x + .25, x + .29, y + .12, y + .73, -1.55, 1.55)


def rider(m, x, y, z, k, hat):
    m.cyl(f'suit{k}', (x, y, z), (x, y + 1.75, z), .46, 7, f'suit{k}'); m.box(f'suit{(k + 3) % 8}', x, x + 1.3, y - .05, y + .4, z - .4, z + .4)
    m.cyl('skin', (x, y + 1.8, z), (x, y + 2.45, z), .27, 7, 'skin'); m.cyl('straw' if hat else 'suit0', (x, y + 2.4, z), (x, y + 2.5, z), .62 if hat else .45, 9, 'straw' if hat else 'suit0')
    m.cyl('straw' if hat else 'suit0', (x, y + 2.5, z), (x, y + 2.8, z), .31, 7, 'straw' if hat else 'suit0')


def closed():
    m = new(); trucks(m); b, w = 11.7, HALF
    m.box('red', -b, b, 2.2, 5.26, -w + .25, w - .25); m.box('red', -b, b, 3.55, 5.26, -w, w); m.box('cream', -b, b, 3.5, 3.62, -w - .03, w + .03); m.box('cream', -b, b, 5.2, 5.36, -w - .05, w + .05)
    m.box('cream', -b, b, 8.1, 8.6, -w, w)                                                                # the letter board, bare: no lettering can be read
    for s in (-1, 1):
        m.box('bulb_pane', -b + .1, b - .1, 5.3, 8.15, s * (w - .16), s * (w - .1))
        for x in np.linspace(-b + .12, b - .12, 9): m.box('cream', x - .18, x + .18, 5.3, 8.2, s * (w - .12), s * w)
    for e in (-1, 1):
        m.box('red', e * b, e * (b - .12), 2.2, 8.6, -w + .1, w - .1); m.box('pane', e * (b + .02), e * (b + .05), 5.3, 8.0, -2.8, 2.8)
        m.box('wood', e * b, e * 14.6, 2.05, 2.3, -3.6, 3.6)
        F = [(b, 3.75), (13.9, 3.45), (15.0, 2.5), (15.35, 1.2), (15.35, -1.2), (15.0, -2.5), (13.9, -3.45), (b, -3.75)]      # platform enclosed, as in the gate photograph (open on the drawing)
        for i, (p, q) in enumerate(zip(F, F[1:])):
            for mt, y0, y1 in (('red', 1.8, 5.1), ('bulb_pane', 5.1, 7.95), ('cream', 7.95, 8.5)):
                if i in (0, 6) and mt == 'red': continue                                                 # the steps' side
                Q = [(e * p[0], y0, p[1]), (e * q[0], y0, q[1]), (e * q[0], y1, q[1]), (e * p[0], y1, p[1])]
                if i in (0, 6) and mt == 'bulb_pane': continue
                m.poly(mt, Q); m.poly(mt, Q[::-1])
        for x, z in F[1:-1]: m.cyl('cream', (e * x, 1.8, z), (e * x, 8.5, z), .1, 6, None)
        for s in (-1, 1): m.box('wood', e * 11.9, e * 13.7, 1.2, 1.35, s * 3.0, s * 4.1)
        m.cyl('bulb', (e * 15.36, 4.2, 0), (e * 15.6, 4.2, 0), .32, 10, 'bulb')
    roof(m, 8.6, 9.4, 10.5, b, 12.5, 15.5, w + .15); sign(m, 13.1, 9.45)
    return m


def opened():
    m = new(); trucks(m); w = HALF; posts = [-11.4, -8.34, -5.94, -3.56, -1.21, 1.24, 3.54, 5.94, 8.34, 11.4]; rng = np.random.default_rng(5)
    m.box('wood', -14.2, 14.2, 2.45, 2.76, -w, w); m.box('red', -14.2, 14.2, 2.3, 2.78, -w - .03, -w + .1); m.box('red', -14.2, 14.2, 2.3, 2.78, w - .1, w + .03)
    for s in (-1, 1):
        m.box('wood', -14.2, 14.2, 1.35, 1.5, s * (w + .02), s * (w + .85))                                 # the running board
        for x in np.linspace(-13, 13, 8): m.box('iron', x, x + .12, 1.4, 2.5, s * (w - .02), s * (w + .1))
        for x in posts: m.box('cream', x - .11, x + .11, 2.76, 8.3, s * (w - .25), s * w)
    for i, x in enumerate(posts):
        half = 1.25 if i in (0, 9) else .62
        m.box('wood', x - half, x + half, 3.95, 4.2, -w + .1, w - .1)
        for z in (-w + .1, w - .2): m.box('red', x - half * .7, x + half * .7, 2.76, 3.95, z, z + .1)
        bx = x if i in (0, 9) else x - .5
        m.box('wood', bx - .08, bx + .08, 4.2, 5.55, -w + .1, w - .1)
        for z in (-2.9, -1.45, 0, 1.45, 2.9):
            if rng.random() < .55 and i < 9: rider(m, bx + .55, 4.2, z, int(rng.integers(0, 8)), rng.random() < .5)
    for e in (-1, 1):
        m.box('cream', e * 11.3, e * 11.4, 4.2, 8.3, -w + .2, w - .2); m.box('pane', e * 11.27, e * 11.43, 5.7, 7.8, -w + .6, w - .6)
        m.prism('red', [(3.4, 2.45), (3.4, 5.4), (-3.4, 5.4), (-3.4, 2.45)], 'x', e * 14.9, e * 15.1)
        for z in (-3.5, 3.5): m.cyl('cream', (e * 14.45, 2.7, z), (e * 14.45, 8.4, z), .09, 6, None)
        m.cyl('bulb', (e * 15.1, 4.3, 0), (e * 15.35, 4.3, 0), .32, 10, 'bulb')
    for x in np.linspace(-9.6, 9.6, 5): m.cyl('bulb', (x, 8.3, 0), (x, 8.6, 0), .14, 7, 'bulb')                 # lamps under the roof
    roof(m, 8.37, 9.14, 10.2, 11.4, 12.3, 15.2, w + .3); sign(m, 12.9, 9.25)
    return m


sizes = {}
for n, f in (('car_open', opened), ('car_closed', closed)): sizes[n] = write_glb(f(), OUT / f'{n}.glb', 0, n, GEN)

# ---- the ground the viewer draws, in 3 ft cells round the loop: the surveys, the walks and lawns, and the backdrop
t = [float(v) for v in (ROOT / 'qgis/terrain/combined_dem.tfw').read_text().split()]
import cv2
gh, gw = cv2.imread(str(ROOT / 'qgis/terrain/combined_dem.tif'), cv2.IMREAD_UNCHANGED).shape
E0, N0 = t[4] - t[0] / 2 + gw * t[0] / 2, t[5] + t[0] / 2 - gh * t[0] / 2
way = np.array([[float(r['e']), float(r['n'])] for r in csv.DictReader(open(H / 'data/loop_1905.csv', encoding='utf-8'))])
EAST = 7639500.; C = 3.; X0, X1, Y0, Y1 = 7636560., EAST + 60, 688880., 689560.
Z = np.full((int((Y1 - Y0) / C) + 1, int((X1 - X0) / C) + 1), -999.)


def lay(P, F):
    """Rasterise triangles (world ft) into Z, the highest kept."""
    q = P[np.unique(F)]; q = q[(q[:, 0] > X0) & (q[:, 0] < X1 - C) & (q[:, 1] > Y0) & (q[:, 1] < Y1 - C)]            # corners too: slivers fall between the cells
    np.maximum.at(Z, (np.rint((q[:, 1] - Y0) / C).astype(int), np.rint((q[:, 0] - X0) / C).astype(int)), q[:, 2])
    T = P[F]; lo, hi = T[..., :2].min(1), T[..., :2].max(1)
    for a, b, c in T[(hi[:, 0] > X0) & (lo[:, 0] < X1) & (hi[:, 1] > Y0) & (lo[:, 1] < Y1)]:
        j0, j1 = (max(0, math.ceil((min(a[0], b[0], c[0]) - X0) / C)), min(Z.shape[1] - 1, math.floor((max(a[0], b[0], c[0]) - X0) / C)))
        i0, i1 = (max(0, math.ceil((min(a[1], b[1], c[1]) - Y0) / C)), min(Z.shape[0] - 1, math.floor((max(a[1], b[1], c[1]) - Y0) / C)))
        if j1 < j0 or i1 < i0: continue
        x, y = np.meshgrid(X0 + np.arange(j0, j1 + 1) * C, Y0 + np.arange(i0, i1 + 1) * C); D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-6: continue
        v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / D; w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / D
        z = np.where((v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6), a[2] + v * (b[2] - a[2]) + w * (c[2] - a[2]), -999.); q = Z[i0:i1 + 1, j0:j1 + 1]; np.maximum(q, z, out=q)


def prims(path, want):
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 28 + n
    def arr(i, dt, k):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(b, dt, a['count'] * k, o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for i, p in enumerate(j['meshes'][0]['primitives']):
        if want(i, j['materials'][p['material']].get('name', '')): yield arr(p['attributes']['POSITION'], '<f4', 3).astype(float), arr(p['indices'], {5125: '<u4', 5123: '<u2'}[j['accessors'][p['indices']]['componentType']], 1).reshape(-1, 3)


world = lambda P, e, n, g=0.: np.c_[P[:, 0] / FT + e, -P[:, 2] / FT + n, P[:, 1] / FT + g]
for P, F in prims(ROOT / 'qgis/terrain/combined_block_model.glb', lambda i, n: i == 0): lay(world(P, E0, N0), F)
pl = json.loads((ROOT / 'walks-model/out/placement.json').read_text())
for P, F in prims(ROOT / 'walks-model/out/walks.glb', lambda i, n: n in ('walk', 'walk_draft', 'grass')): lay(world(P, pl['origin_e'], pl['origin_n'], pl['grade_ft']), F)
m_, h_, survey, fine, *_ = backdrop.heights(); p_, f_ = backdrop.mesh(m_, h_, survey, fine)
lay(np.c_[m_['x0'] + p_[:, 1] * m_['cell_ft'], m_['y0'] - p_[:, 0] * m_['cell_ft'], h_[p_[:, 0], p_[:, 1]]], f_)
assert (Z > -900).all(), ('no ground under', int((Z < -900).sum()))
S = gaussian_filter(Z, 4); S += gaussian_filter(maximum_filter(np.maximum(Z - S, 0), 9), 3)          # smooth, and nowhere under the ground drawn
ROAD = .3; road = lambda p: map_coordinates(S, [(np.asarray(p)[:, 1] - Y0) / C, (np.asarray(p)[:, 0] - X0) / C], order=1, mode='nearest') + ROAD

# ---- the line: street, rails, poles and wire. It fades out to the east with the backdrop
i0, i1 = np.flatnonzero(way[:, 0] < EAST)[[0, -1]]          # the loop crosses itself leaving 25th St.: cut by order, not by shape
edge = lambda a, b: a + (b - a) * (EAST - a[0]) / (b[0] - a[0])
inn = LineString([edge(way[i0], way[i0 - 1]), *way[i0:i1 + 1], edge(way[i1], way[i1 + 1])])
Q = np.array(inn.coords)[:, :2]
gate = Polygon([(7637036, 689280), (7637176, 689280), (7637176, 689409), (7637041, 689316)])
street = unary_union([inn.buffer(17, join_style=2), box(7636690, 689224, 7637176, 689283), gate]).buffer(0)
STEPS = 5; FADE = [(X0, EAST - 750, 1.)] + [(EAST - 750 + 150 * i, EAST - 600 + 150 * i, 1 - (i + .5) / STEPS) for i in range(STEPS)]
mats = {}
for i, (*_, a) in enumerate(FADE): mats.update({f'road{i}': ([.44, .39, .31, a], .97), f'rail{i}': ([.20, .19, .19, a], .5)})
mats['pole'] = ([.17, .12, .08, 1.], .9); mats['wire'] = ([.09, .09, .09, 1.], .7); L = Mesh(mats); OE, ON = 7637100., 689250.
s = np.arange(0, inn.length, 6.); pt = np.array([inn.interpolate(a).coords[0][:2] for a in s]); d = np.gradient(pt, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; nr = np.c_[-d[:, 1], d[:, 0]]; y = road(pt)
at = lambda p, h: np.c_[p[:, 0] - OE, h, -(p[:, 1] - ON)]


def bar(mat, i0, i1, off, lo, hi, half):
    """A strip with a top and two sides along the loop, off ft to its left."""
    k = slice(i0, i1 + 1); a, b = at(pt[k] + nr[k] * (off + half), y[k]), at(pt[k] + nr[k] * (off - half), y[k]); n = len(a); R = np.arange(n - 1); up = np.tile([0, 1., 0], (n, 1)); sd = np.c_[nr[k][:, 0], np.zeros(n), -nr[k][:, 1]]
    quad = lambda P, Qq, N: L.add(mat, np.r_[P, Qq], np.r_[N, N], np.c_[R, R + n, R + 1, R + 1, R + n, R + n + 1].ravel())
    quad(a + [0, hi, 0], b + [0, hi, 0], up); quad(a + [0, lo, 0], a + [0, hi, 0], sd); quad(b + [0, hi, 0], b + [0, lo, 0], -sd)


band = lambda x: next(i for i, (a, b, _) in enumerate(FADE) if x < b or i == STEPS)
for i, (a, b, _) in enumerate(FADE): drape(L, f'road{i}', street.intersection(box(a, Y0, b, Y1)), road, OE, ON, 6.)
bands = [band(x) for x in pt[:, 0]]; cut = [0] + [i for i in range(1, len(pt)) if bands[i] != bands[i - 1]] + [len(pt) - 1]
for a, b in zip(cut, cut[1:]):
    for g in (-GAUGE / 2, GAUGE / 2): bar(f'rail{bands[a]}', a, b, g, 0, .14, .11)
solid = [i for i in range(len(pt)) if bands[i] == 0]; runs = np.split(solid, np.where(np.diff(solid) > 1)[0] + 1)
for r in runs:
    r = [int(r[0]), int(r[-1])]; bar('wire', *r, 0, 17.95, 18.0, .035)
    for i in range(r[0] + 6, r[1], 18):                                 # every 108 ft, at the right hand: clear of the gate
        x, z = (at(pt[i:i + 1] - nr[i:i + 1] * 13.5, y[i:i + 1])[0][[0, 2]]); cx, cz = at(pt[i:i + 1] + nr[i:i + 1], y[i:i + 1])[0][[0, 2]]
        L.cyl('pole', (x, y[i] - 1, z), (x, y[i] + 24, z), .36, 7, 'pole'); L.cyl('wire', (x, y[i] + 19.3, z), (cx, y[i] + 18.6, cz), .08, 5, None)
sizes['line'] = write_glb(L, OUT / 'line.glb', 0, 'streetcar line', GEN)

# ---- the timetable: 12 mph, slower round the corners, a stop at the gate; four cars share it a quarter apart
arc = np.arange(0, inn.length, 2.); xy = np.array([inn.interpolate(a).coords[0][:2] for a in arc]); hd = np.unwrap(np.arctan2(*np.gradient(xy, axis=0).T[::-1])); bend = gaussian_filter(np.abs(np.gradient(hd, 2.)), 4)
from shapely.geometry import Point
STOP = float(inn.project(Point(7637095, 689251)))                   # on Upshur, before the gate
TOP, ACC = 17.6, 2.6; v = np.minimum(TOP, np.sqrt(1.6 / np.maximum(bend, 1e-5))); v[int(round(STOP / 2))] = .3
for i in range(1, len(v)): v[i] = min(v[i], math.sqrt(v[i - 1] ** 2 + 2 * ACC * 2.))
for i in range(len(v) - 2, -1, -1): v[i] = min(v[i], math.sqrt(v[i + 1] ** 2 + 2 * ACC * 2.))
tm = np.r_[0, np.cumsum(2. / ((v[1:] + v[:-1]) / 2))]; ks = int(round(STOP / 2)); DWELL = 20.; arrive = tm[ks]; tm[ks + 1:] += DWELL
tt, ss = np.r_[tm[:ks + 1], arrive + DWELL, tm[ks + 1:]], np.r_[arc[:ks + 1], arc[ks], arc[ks + 1:]]
N = 4; T = math.ceil((tt[-1] + 2) / N) * N; when = np.interp(np.arange(0, T + 1), tt, ss, right=arc[-1])
M = lambda e, n, h: [round((e - E0) * FT, 2), round(h * FT, 2), round(-(n - N0) * FT, 2)]
hz = road(xy) + .14; path = [M(*p, h) for p, h in zip(xy[::3], hz[::3])]

# ---- passengers: some step off at the gate and walk in, a few come out and get on
W = Mesh({f'{a}{i}_{c}': ([*q, 1.], .9) for i in range(12) for a in 'pab' for c, q in dict(skin=SKIN, coat=SUITS[(i * 3 + 1) % 8], dress=[(.80, .77, .70), (.24, .28, .40), (.42, .20, .22), (.33, .31, .28)][i % 4], hat=STRAW if i % 3 else (.10, .09, .09), dark=(.09, .08, .08)).items()})
for i in range(12):
    p, lady = f'p{i}_', i % 2 == 0
    if lady:
        R_ = [(math.cos(k * math.tau / 10), math.sin(k * math.tau / 10)) for k in range(11)]
        for (x0, z0), (x1, z1) in zip(R_, R_[1:]): W.poly(p + 'dress', [(x0 * .85, .1, z0 * .85), (x0 * .4, 3.2, z0 * .4), (x1 * .4, 3.2, z1 * .4), (x1 * .85, .1, z1 * .85)])       # a skirt to the ground
        W.cyl(p + 'coat', (0, 3.1, 0), (0, 4.45, 0), .42, 8, p + 'coat')
    else:
        for a, z in (('a', .22), ('b', -.22)): W.cyl(f'{a}{i}_dark', (0, 0, z), (0, -2.75, z), .19, 6, f'{a}{i}_dark'); W.box(f'{a}{i}_dark', -.18, .4, -2.8, -2.6, z - .15, z + .15)
        W.cyl(p + 'coat', (0, 2.45, 0), (0, 4.7, 0), .47, 8, p + 'coat')
    for z in (-.55, .55): W.cyl(p + 'coat', (0, 4.35, z * .85), (.12, 2.7, z), .13, 5, p + 'coat')
    W.cyl(p + 'skin', (0, 4.6, 0), (0, 5.35, 0), .27, 8, p + 'skin'); W.cyl(p + 'hat', (0, 5.3, 0), (0, 5.38, 0), .8 if lady else .55, 10, p + 'hat'); W.cyl(p + 'hat', (0, 5.38, 0), (0, 5.72, 0), .34, 8, p + 'hat')
sizes['passengers'] = write_glb(W, OUT / 'passengers.glb', 0, 'passengers', GEN)
sx, sy = inn.interpolate(ks * 2.).coords[0][:2]; rng = np.random.default_rng(1905); walks = []; PER = T / N
for i in range(12):
    off = i < 8; x = sx + (-9 + 18 * (i % 8) / 7 if off else (-6, -2, 3, 7)[i - 8]); j = rng.uniform(-6, 6)
    pts = [(x, sy + 4.6, 1.3), (x, sy + 6.5, 0), (7637112 + j * 2 + (x - sx) * .5, 689318 + j, 0), (7637113 + j * .6, 689354 + j * .3, 0), (7637097 + j * .6, 689379, 0), (7637060 + j * 5, 689432 + rng.uniform(-8, 12), 0)]
    if not off: pts = pts[::-1]
    sp = rng.uniform(4.0, 5.0); L_ = np.r_[0, np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:])])] / sp
    t0 = arrive + 1.5 + .9 * rng.permutation(8)[0] + .4 * i if off else arrive + 8 + (i - 8) * 1.6 - L_[-1]          # those getting on reach the car while it stands
    row = []
    for (e, n, up), a in zip(pts, L_): row.append([round(t0 + a, 2), *M(e, n, float(road([(e, n)])[0]) + up)])
    fine_ = []                                                           # a point every few feet, on the ground
    for (a, b) in zip(row, row[1:]):
        k = max(1, int((b[0] - a[0]) / 1.5)); fine_ += [[round(a[c] + (b[c] - a[c]) * q / k, 2) for c in range(4)] for q in range(k)]
    fine_.append(row[-1])
    for r in fine_[2:-2]:
        e, n = r[1] / FT + E0, -r[3] / FT + N0; r[2] = round(float(road([(e, n)])[0]) * FT, 2)
    walks.append(fine_); assert fine_[-1][0] - fine_[0][0] < PER, (i, fine_[-1][0] - fine_[0][0], PER)
(OUT / 'placement.json').write_text(json.dumps(dict(crs='EPSG:2913 (NAD83(HARN) / Oregon North, ft)', origin_e=OE, origin_n=ON, rotation_ccw_deg=0., grade_ft=0., glb_axes='line.glb: +X east, +Y up (city datum), +Z south. Metres.',
    tram=dict(path=path, when=[round(float(a) * FT, 2) for a in when], period=T, cars=N, arrive=round(float(arrive), 2), truck=round(TRUCK * FT, 3), fade=round(150 * STEPS * FT, 1), walks=walks, hip=round(2.8 * FT, 3)),
    note='path, when and walks are in the viewer\'s metres (centred on the combined terrain); when = metres along the path at each second'), separators=(',', ':')))
print(sizes, 'loop', round(inn.length), 'ft; period', T, 's; arrive', round(arrive), 's; stop at', round(sx), round(sy), 'rail heights', hz.min().round(1), hz.max().round(1), 'grade max %', round(100 * np.abs(np.gradient(hz, 2.)).max(), 1), 'street over the ground drawn, ft:', (lambda q: q.round(1).tolist())(np.percentile([road([(x, y)])[0] - Z[int(round((y - Y0) / C)), int(round((x - X0) / C))] for x in np.arange(X0, EAST, 15) for y in np.arange(Y0, Y1, 9) if street.contains(Point(x, y))], [0, 5, 50, 95, 100])))

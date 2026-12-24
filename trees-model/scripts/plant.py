"""Where every tree stands: survey trees kept into 1905, trees picked off photos, and assumed planting in Centennial Park.
Writes data/trees_1905.csv; each row says what it rests on."""
import csv, json, math, sys  # noqa: E401
from pathlib import Path
import cv2, numpy as np  # noqa: E401
from pyogrio.raw import read
from shapely import from_wkb
LC = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(LC / 'small-buildings-model/scripts'), str(Path(__file__).parent)]
from kit import ground  # noqa: E402
from survey_trees import trees  # noqa: E402
from turf import rasters, B  # noqa: E402
M, Z = rasters(); G = (M['grass'] > 0) & (M['walk'] == 0) & (M['walk_draft'] == 0); BLD = np.zeros(G.shape, np.uint8)
for w in read(LC / 'qgis/expo-model.gpkg', layer='buildings')[2]:      # no tree inside a building (the turf sheet runs on under some)
    p = from_wkb(w)
    for q in getattr(p, 'geoms', [p]): cv2.fillPoly(BLD, [np.array([(c[0] - B[0], B[3] - c[1]) for c in q.exterior.coords]).round().astype(np.int32)], 1)
G &= cv2.dilate(BLD, np.ones((5, 5), np.uint8)) == 0; EDGE = cv2.distanceTransform(G.astype(np.uint8), cv2.DIST_L2, 5)
# 1902 trees seen in 1905 photos: id -> (height the photo gives, or None, where)
SEEN = {1: (None, 'A2004-002.999: the tree inside the round bench'), 22: (100, 'JW119, by California\'s tower'), 38: (150, 'JW116, over the dome; a traced walk circles it'), 44: (125, 'JW116'), 37: (112, 'JW116'), 41: (125, 'JW116; the 30-inch fir, per the author\'s reading'), 36: (120, 'JW116'),
        66: (98, 'JW116'), 84: (66, 'A2004-002.999'), 85: (58, 'A2004-002.999'), 114: (64, 'LoC 2022653988 and 2022653997')}
for i in range(8, 18): SEEN[i] = (None, 'JW119: the low trees by the avenue')
GONE = {86: 'A2004-002.781 and UO b225 00025: no fir there; the one in A2004-002.999 stands about 65 ft west (photo_picks fixed)', 82: 'A2004-002.781: open lawn there', 26: 'JW116 skyline', 28: 'JW116 skyline', 29: 'JW116 skyline', 30: 'JW116 skyline', 32: 'JW116 skyline', 33: 'JW116 skyline', 34: 'JW116 skyline', 18: 'JW119 skyline', 19: 'JW119 skyline', 20: 'JW119 skyline', 21: 'JW119 skyline', 23: 'JW119 skyline',
        74: 'UO PH037 00904: no tall fir beside the Forestry Building',
        89: 'JW119: open lawn there', 90: 'JW119: open lawn there', 83: 'A2004-002.999', 3: 'on the walk', 4: 'taken as the fir in A2004-002.999', 5: 'on the walk',
        **{i: 'J164: only the picked trees stand there' for i in range(102, 114)}}


WIDE = {84: 13., 85: 12.}      # crown radius read off A2004-002.781 and UO b225 00025


def rc(e, n): return min(max(int(B[3] - n), 0), G.shape[0] - 1), min(max(int(e - B[0]), 0), G.shape[1] - 1)
def z(e, n): v = Z[rc(e, n)]; return float(v) if v > -900 else ground(e, n)


def snap(e, n, r=8, m=2.):
    """Nearest turf within r ft, m ft clear of its edge; None if there is none."""
    i, j = rc(e, n)
    if EDGE[i, j] >= m: return e, n
    w = EDGE[i - r:i + r + 1, j - r:j + r + 1]; y, x = np.nonzero(w >= m)
    if not len(y): return None
    k = np.argmin((y - r) ** 2 + (x - r) ** 2); return e + float(x[k] - r), n - float(y[k] - r)


SIZES = json.load(open(LC / 'trees-model/data/photo_sizes.json'))        # px, width and height of each matched photo (the photos are not in the repository)


def camera(key, W):
    own = LC / f"trees-model/data/camera_{key.split(':')[-1]}.json"
    if own.exists():
        c = json.load(open(own)); y, p, r = np.radians(c['yaw_pitch_roll_deg']); L = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)]); R = np.array([math.cos(y), -math.sin(y), 0]); V = np.cross(R, L)
        return np.array(c['pos_2913']), L, R * math.cos(r) + V * math.sin(r), V * math.cos(r) - R * math.sin(r), c['f_px'], c.get('centre_px', (900, 628))
    mod, k = key.split(':'); D = LC / f'{mod}-model'; q = json.load(open(D / 'viewer/cams.json'))[k]; pl = json.load(open(D / 'out/placement.json')); w, h = SIZES[key]; a = math.radians(pl.get('rotation_ccw_deg', 0))
    T = lambda v: np.array([v[0] * math.cos(a) + v[2] * math.sin(a), v[0] * math.sin(a) - v[2] * math.cos(a), v[1]])      # noqa: E731
    P = np.array(q['pos'], float); L = np.array(q['look'], float) - P; L /= np.linalg.norm(L); R = np.cross(L, q.get('up', [0, 1, 0])); R /= np.linalg.norm(R); U = np.cross(R, L); s = W / w; sh = q.get('shift') or [0, 0]
    return T(P) / .3048 + [pl['origin_e'], pl['origin_n'], pl.get('grade_ft', 0)], T(L), T(R), T(U), h * s / 2 / math.tan(math.radians(q['fov']) / 2), (W * (.5 + sh[0]), h * s * .5 + W * sh[1])


def pick(cam, p, opt):
    P, L, R, U, f, c = cam; ray = lambda x, y: (lambda v: v / np.hypot(v[0], v[1]))(L + R * (x - c[0]) / f - U * (y - c[1]) / f)      # noqa: E731
    v = ray(p[0], p[1]); d0 = p[6] if len(p) > 6 else opt.get('turf')
    if d0 and d0 < 0: opt = {'at': -d0}
    elif d0: opt = {'at': next((d for d in range(d0, d0 + 90) if B[0] < P[0] + v[0] * d < B[2] and EDGE[rc(*(P + v * d)[:2])] >= 2), d0)}
    d = opt.get('at', opt.get('min', 15.))
    while d < 1500 and 'at' not in opt:
        q = P + v * d
        if q[2] <= z(q[0], q[1]): break
        d += 1.
    else:
        if 'at' not in opt: return None
    q = P + v * d; t = ray(p[2], p[3]); return q[0], q[1], float((t[2] - v[2]) * d), float(p[4] * d * math.hypot(1, v[2]) / f / abs((v @ L) / math.hypot(1, v[2]) or 1) * 1.), d


def open_views():
    """Photos whose foreground is plainly open: (camera, px width, height, ft kept clear). Nothing assumed may stand there."""
    return [(camera(k, W), W, H, d) for k, W, H, d in (('forestry:00904', 1600, 1200, 112), ('california:JW116', 1600, 1200, 170), ('washington:JW119', 1600, 1200, 290), ('hospital:hospital', 1400, 982, 120))]


def in_view(views, e, n, r):
    for (P, L, R, U, f, c), W, H, dmax in views:
        v = np.array([e, n, 0]) - [P[0], P[1], 0]; d = v @ L
        if 0 < d < dmax and -.12 * W < c[0] + f * (v @ R) / d < 1.12 * W: return True
    return False


def main():
    views = open_views()
    J = json.load(open(LC / 'trees-model/data/photo_picks.json', encoding='utf8')); out = []
    def put(e, n, h, r, kind, basis, why, r0=8):
        s = snap(e, n, r0)
        if s is None: print('  no turf', kind, round(e), round(n), why[:60]); return False
        if basis == 'photo' and any(math.hypot(s[0] - o['e'], s[1] - o['n']) < 3.5 for o in out): print('  same spot as another', kind, why[:40]); return False
        out.append(dict(e=round(s[0], 1), n=round(s[1], 1), z=round(z(*s), 1), h=round(h, 1), r=round(r, 1), kind=kind, basis=basis, why=why)); return True
    for e, n, h, r, k, why in J['fixed']: put(e, n, h, r, k, 'photo', why, 26)
    for t in trees():
        i, h = t['id'], t['height_ft'] or 10; k = 'fir' if t['species'] == 'fir' else 'cedar' if t['species'] == 'cedar' else 'birch' if t['species'] == 'birch' else 'broad'; r = h * (.13 if k in ('fir', 'cedar') else .3 if h > 30 else .36)
        if i in SEEN: h = SEEN[i][0] or h; put(t['e'], t['n'], h, WIDE.get(i, min(h * .14, 17)) if k == 'fir' else r, k, 'survey + photo', f"1902 no. {i} ({t['species']}): {SEEN[i][1]}", 16)
        elif t.get('status', '').startswith('gone') and i not in GONE and not BLD[rc(t['e'], t['n'])]: print('  gone per the layer: survey no.', i)
        elif in_view(views, t['e'], t['n'], 0): print('  open in a photo: survey no.', i)
        elif i in GONE or BLD[rc(t['e'], t['n'])]: continue
        elif snap(t['e'], t['n'], 3, 1.) and t['height_ft']: put(t['e'], t['n'], h, min(r, 16), k, 'survey', f"1902 no. {i} ({t['species']}): assumed kept, no photo shows the spot", 4)
    for key, (W, L) in J['picks'].items():
        c = camera(key, W); opt = J['distance'].get(key, {})
        for p in L:
            q = pick(c, p, opt)
            if q is None: print('  no ground', key, p[:2]); continue
            e, n, h, r, d = q
            if any(math.hypot(e - o['e'], n - o['n']) < (9 if p[5] not in ('clip', 'cone', 'shrub', 'palm') else 4) for o in out): continue
            print(key, p[5], round(e), round(n), 'h', round(h), 'r', round(r, 1), 'd', round(d)); put(e, n, h, r, p[5], 'photo', key, opt.get('snap', 10))
    # Centennial Park: the photos show it thickly planted with young trees; the ones no photo separates are assumed
    g = np.random.default_rng(1905); zones = [([(5775, 90185), (5880, 90215), (5985, 90175), (6120, 90110), (6135, 90070), (6080, 89990), (5985, 89985), (5985, 89900), (5930, 89850), (5850, 89940), (5740, 89985), (5715, 90075)], 17.5, .80, 'thick'),
                                              ([(5740, 89980), (5830, 89960), (5900, 89880), (5975, 89790), (5960, 89700), (5985, 89570), (6040, 89440), (5990, 89370), (5860, 89390), (5790, 89480), (5750, 89600), (5735, 89800)], 25., .75, 'open')]
    # the scatter is kept once drawn (data/park_scatter.csv; delete it to draw afresh), so grading elsewhere does not reshuffle the park
    kept = LC / 'trees-model/data/park_scatter.csv'
    if kept.exists():
        for t in csv.DictReader(open(kept, encoding='utf8')):
            e, n = float(t['e']), float(t['n'])
            if in_view(views, e, n, 0) or any((e - o['e']) ** 2 + (n - o['n']) ** 2 < 36 for o in out): continue
            put(e, n, float(t['h']), float(t['r']), t['kind'], 'assumed', t['why'], 4)
        zones = []
    for poly, gap, keep, nm in zones:
        q = np.array(poly) - [0, 0]; q = np.stack([q[:, 0] + 7630000 - B[0], B[3] - (q[:, 1] + 600000)], -1).astype(np.int32); K = np.zeros(G.shape, np.uint8); cv2.fillPoly(K, [q], 1); y, x = np.nonzero((K > 0) & (EDGE >= 5)); o = g.permutation(len(y)); k0 = len(out)
        for i in o:
            e, n = float(B[0] + x[i]), float(B[3] - y[i])
            if in_view(views, e, n, 0): continue
            if any((e - a) ** 2 + (n - b) ** 2 < c * c for a, b, c in J['open_lawns']): continue
            if any((e - t['e']) ** 2 + (n - t['n']) ** 2 < (gap * (1.15 if t['r'] > 9 else 1)) ** 2 for t in out): continue
            u = g.random()
            if u > keep: out.append(dict(e=e, n=n, z=0, h=0, r=0, kind='none', basis='', why='')); continue
            w = g.random(); kind = 'fir' if w < .17 else 'shrub' if w < .30 else 'young'; h = g.uniform(17, 32) if kind == 'fir' else g.uniform(4.5, 8) if kind == 'shrub' else g.uniform(17, 29)
            put(e, n, h, h * .19 if kind == 'fir' else h * .6 if kind == 'shrub' else h * g.uniform(.28, .36), kind, 'assumed', f'Centennial Park, {nm} planting')
        print(nm, sum(t['kind'] != 'none' for t in out[k0:]))
    out = [t for t in out if t['kind'] != 'none']
    with open(LC / 'trees-model/data/trees_1905.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, out[0].keys()); w.writeheader(); w.writerows(out)
    from collections import Counter; print(Counter(t['basis'] for t in out), Counter(t['kind'] for t in out)); return out


if __name__ == '__main__': main()

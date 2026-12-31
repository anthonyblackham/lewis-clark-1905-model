"""Night lights of the 1905 fair: every lamp and bulb as a point -> out/lights.csv (EPSG:2913 ft, city datum) for the viewer's night mode.

    python night-lights/scripts/build_lights.py

Two sources: the globes and bulbs already modelled (material 'globe' or 'bulb' in each model's GLB, one light per globe), and bulb
lines written here from the night pictures (the Government group, the bandstand, the Foreign Palace, the Agricultural and Forestry Buildings, the main entrance, the garden fountain, the Bismarck Cafe), which are not in the GLBs.
basis: night = seen lit in a night picture; model = a globe or bulb modelled from a day picture; day = a bulb seen unlit in a day photo (stage 2, day_sweep.py); assumed = carried round to a side no picture shows.
cp = candlepower, a guess within the 1904 PGE contract's lamp sizes (notes/lighting_pge_contract_1904.md): 8 for outline bulbs, 16-24 for lamp globes.
Bulb spacing 2.25 ft on the Government Building: peak counts on JWpic-000136 (shaft edges, ledge, front cornice: 2.2-2.4 ft)."""
import csv, json, math, struct, sys  # noqa: E401
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
R0 = Path(__file__).resolve().parents[1]; LC = R0.parent; FT = .3048
sys.path[:0] = [str(LC / 'building-kit'), str(LC / 'government-model/scripts')]
NIGHT_SEEN = {'bridge-model', 'lakefront-model'}      # their lamps show lit in the night pictures
MODELS = {'bridge-model': 'bridge', 'lakefront-model': 'lakefront', 'peninsula-model': 'peninsula', 'sunken-gardens-model': 'sunken_gardens', 'trail-model': 'trail_fair', 'trail-stairway-model': 'stairway',
          'oriental-model': 'oriental', 'newyork-model': 'newyork', 'utah-model': 'utah', 'idaho-model': 'idaho', 'davenport-model': 'davenport', 'igorrote-village-model': 'village', 'illinois-pavilion-model': 'pavilion', 'hospital-model': 'hospital', 'small-buildings-model': 'small', 'lamps-model': 'lamps'}


# ------------------------------------------------------------------ globes in the models
def prims(path):
    b = path.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); body = b[28 + n:]; T = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    def acc(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(body, T[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for me in g['meshes']:
        for q in me['primitives']:
            if g['materials'][q['material']]['name'].split('.')[0] in ('globe', 'bulb'):
                P = acc(q['attributes']['POSITION']).astype(float); yield P, (acc(q['indices']).ravel().astype(int) if 'indices' in q else np.arange(len(P)))


def globes(path):
    """(centre in GLB metres, diameter ft) of each globe: connected pieces, pieces of one globe merged"""
    C, S = [], []
    for P, I in prims(path):
        u, inv = np.unique(np.round(P, 3), axis=0, return_inverse=True); J = inv.ravel()[I].reshape(-1, 3)
        n, l = connected_components(coo_matrix((np.ones(2 * len(J)), (np.r_[J[:, 0], J[:, 1]], np.r_[J[:, 1], J[:, 2]])), (len(u), len(u))), False)
        lo = np.full((n, 3), 1e9); hi = -lo; np.minimum.at(lo, l, u); np.maximum.at(hi, l, u); C.append((lo + hi) / 2); S.append(np.median((hi - lo) / FT, 1))
    if not C: return np.zeros((0, 3)), np.zeros(0)
    C, S = np.vstack(C), np.concatenate(S); pr = cKDTree(C).query_pairs(.62 * FT, output_type='ndarray'); pr = pr[np.linalg.norm(C[pr[:, 0]] - C[pr[:, 1]], axis=1) < .62 * FT * np.maximum(S[pr[:, 0]], S[pr[:, 1]]).clip(.5, 1)]
    n, l = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(C), len(C))), False)
    return np.stack([np.bincount(l, C[:, k]) / np.bincount(l) for k in range(3)], 1), np.array([S[l == i].max() for i in range(n)])


# ------------------------------------------------------------------ bulb lines
class Set:
    def __init__(s): s.rows = []
    def pt(s, p, cp=8, d=.3, basis='night', part=''): s.rows.append((*map(float, p), cp, d, basis, part))
    def line(s, pts, step, part, basis='night', cp=8, d=.3, closed=False):
        """bulbs every ~step ft along a polyline (x, y, z), ends included"""
        P = np.array(list(pts) + ([pts[0]] if closed else []), float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(L[-1] / step))
        for t in np.linspace(0, L[-1], n + 1)[:n if closed else None]: s.pt([np.interp(t, L, P[:, k]) for k in range(3)], cp, d, basis, part)


def government():
    import build_government as G, plan as p      # noqa: E401
    S = Set(); st = 2.25; F, L, X, TWH = G.F, G.L, G.X, G.TWH; o = .35
    arch = lambda c, h, sp, n=18: [(c + h * math.cos(t), sp + h * math.sin(t)) for t in np.linspace(math.pi, 0, n)]      # noqa: E731
    a0, a1 = p.TOWER_C + TWH, L - p.TOWER_C - TWH; zc, ze = F + 1.6 + o, F + 2.2 + o; tw = (p.TOWER_C, L - p.TOWER_C)
    # front: cornice over the arcade (stepping out round the tower bases), main eave, ridge, five arches
    for u0, u1 in ((G.FE - 1, tw[0] - TWH - 1.3), (a0 + 1.3, a1 - 1.3), (tw[1] + TWH + 1.3, L - G.FE + 1)): S.line([(X(u0), G.CORN - .8, zc), (X(u1), G.CORN - .8, zc)], st, 'front cornice')
    for u0, u1 in ((G.FE - 1, tw[0] - TWH - o), (a0 + o, a1 - o), (tw[1] + TWH + o, L - G.FE + 1)): S.line([(X(u0), G.EAVE - 1, ze), (X(u1), G.EAVE - 1, ze)], st, 'main eave')
    for u0, u1, y in ((G.END - 2, a0 + 25, .5), (a0 + 27, a1 - 27, 5.), (a1 - 25, L - G.END + 2, .5)): S.line([(X(u0), G.RIDGE + y, G.RIDGE_W + (5.3 if y > 1 else 0)), (X(u1), G.RIDGE + y, G.RIDGE_W + (5.3 if y > 1 else 0))], st, 'ridge')
    bay = (a1 - a0) / 5
    for i in range(5): S.line([(X(x), y, F + o) for x, y in arch(a0 + bay * (i + .5), 13.9, 32.5)], st, 'arcade arches')
    k = (G.RIDGE - G.EAVE) / G.RIDGE_W
    for ue, sx in ((G.END, -1), (L - G.END, 1)):
        x = X(ue) + sx * 2.4
        S.line([(x, G.EAVE + 1, F + 2), (x, G.RIDGE + 1, G.RIDGE_W)], st, 'end gable, front rake'); S.line([(x, G.EAVE + 1, p.BACK - 2), (x, G.RIDGE + 1, G.RIDGE_W)], st, 'end gable, back rake', 'assumed')
        S.line([(X(ue if sx < 0 else ue), 6, G.plan.FRONT_END_W + o), (X(ue), G.EAVE - 4, G.plan.FRONT_END_W + o)], st, 'corner verticals')
        # apse: cornice ring, ribs of the half dome, clusters at the rib feet, a ring round the crown
        A = (math.pi / 2, 3 * math.pi / 2) if sx < 0 else (-math.pi / 2, math.pi / 2); P = lambda r, y, a: (X(ue) + r * math.cos(a), y, G.APSE_C + r * math.sin(a)); sp = G.DT - G.APSE_R; R = G.APSE_R - 1      # noqa: E731,B023
        S.line([P(G.APSE_R + 1.9, G.APSE_TOP - .8, a) for a in np.linspace(*A, 40)], st, 'apse cornice')
        for a in np.linspace(*A, 9)[1:-1]:
            S.line([P((R + 1.3) * math.cos(e), sp + (G.DT - sp + 1.3) * math.sin(e), a) for e in np.linspace(.06, 1.36, 16)], st, 'apse dome ribs'); S.pt(P(R + 2.2, G.APSE_TOP + 1.5, a), 40, .8, 'night', 'apse clusters')
        S.line([P((R + 1.6) * math.cos(1.38), sp + (G.DT - sp + 1.6) * math.sin(1.38) + .4, a) for a in np.linspace(*A, 14)], 1.6, 'apse crown')
    for tc in tw:
        cx, cz = X(tc), F - TWH; q = lambda h, y: [(cx - h, y, cz + h), (cx + h, y, cz + h), (cx + h, y, cz - h), (cx - h, y, cz - h)]      # noqa: E731,B023
        def ring(h, y, part, step=st):      # front and sides as seen; the back assumed
            c = q(h, y); S.line([c[3], c[0], c[1], c[2]], step, part); S.line([c[2], c[3]], step, part, 'assumed')      # noqa: B023
        w = TWH + o
        for j, (x, _, z) in enumerate(q(w, 0)): S.line([(x, 73, z), (x, G.TB - 4, z)], st, 'tower shaft edges', 'night' if j < 2 else 'assumed')
        for x, _, z in q(w + 1, 0)[:2]: S.line([(x, 1.5, z), (x, G.CORN - 4, z)], st, 'tower base edges')
        c = q(TWH + 1.4, G.CORN - .8); S.line([c[0], c[1]], st, 'tower base cornice'); c = q(w, 72); S.line([c[0], c[1]], st, 'tower base line')
        ring(TWH + 2.4, G.TB + .6, 'tower ledge'); h = TWH - 3; ring(h + 1.9, G.TU + 1.2, 'belfry cornice')
        for j, (x, _, z) in enumerate(q(h + o, 0)): S.line([(x, G.TB + 3, z), (x, G.TU - 1, z)], st, 'belfry corners', 'night' if j < 2 else 'assumed')
        for j, (dx, dz) in enumerate(((0, 1), (1, 0), (-1, 0), (0, -1))):      # the four faces: quatrefoil, belfry arch, a pair of clusters under the ledge
            f = lambda s, y, d: (cx + dx * d + (dz if dz else 0) * s, y, cz + dz * d + (dx if dx else 0) * s); b = 'assumed' if dz < 0 else 'night'      # noqa: E731,B023
            r = G.QF_R; S.line([f((r * 1.02 + .24 * r * math.cos(4 * t)) * math.cos(t), G.QF_Y + (r * 1.02 + .24 * r * math.cos(4 * t)) * math.sin(t), w) for t in np.linspace(0, 2 * math.pi, 49)[:-1]], 1.5, 'tower quatrefoils', b, closed=True)
            S.line([f(s, y, h + o) for s, y in arch(0, 4.6, 191)], 1.4, 'belfry arches', b)
            for s in (-14.5, 14.5): S.pt(f(s, G.TB - 5.5, w + 1.2), 48, .9, b, 'clusters under the ledge')
        S.line([(x, y, F + .4) for x, y in arch(cx, 8.4, 26)], 1.7, 'tower niche')
        for sx in (-1, 1):
            for sz in (-1, 1): S.pt((cx + sx * (h - 1), G.TU + 10, cz + sz * (h - 1)), 60, 1.1, 'night', 'tower corner clusters'); S.pt((cx + sx * (h - 1), G.TU + 6.5, cz + sz * (h - 1)), 24, .7, 'night', 'tower corner clusters')
        o8 = lambda r, y: [(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in np.arange(8) * math.pi / 4 + math.pi / 8]; ly0, ly1 = G.TU + 2.5, G.TT - 15      # noqa: E731,B023
        S.line(o8(11.9, ly0 + 3.2), 1.7, 'lantern base', closed=True); S.line(o8(12, ly1 + 1), 1.7, 'lantern cornice', closed=True)
        for lo, hi in zip(o8(11.5, ly0 + 5), o8(11.5, ly1 - 1)): S.line([lo, hi], 2.25, 'lantern columns')
        for a in np.arange(8) * math.pi / 4 + math.pi / 8: S.line([(cx + 10.4 * math.cos(e) * math.cos(a), ly1 + 2 + (G.TT - 5 - ly1) * math.sin(e), cz + 10.4 * math.cos(e) * math.sin(a)) for e in np.linspace(.12, 1.4, 9)], 2., 'lantern dome')
        S.pt((cx, G.TT + .6, cz), 40, .9, 'night', 'lantern finial'); S.pt((cx, G.TT - 2, cz + 1.8), 24, .7, 'night', 'lantern finial')
    # peristyles: the entablature on the court side, a cluster over every pair of columns
    r0 = p.PER_R[0]
    for side in (1, -1):
        cu = G.UC + side * p.PER_C[0]; P = lambda r, y, a: (X(cu + side * r * math.cos(a)), y, p.PER_C[1] + r * math.sin(a)); a0_, a1_ = map(math.radians, p.PER_A)      # noqa: E731,B023
        S.line([P(r0 - 1.4, 26.6, a) for a in np.linspace(a0_, a1_, 50)], st, 'peristyle entablature')
        for a in np.linspace(a0_, a1_, 9)[1:]: S.pt(P(r0 + .5, G.PER_TOP + 1, a), 60, 1.1, 'night', 'peristyle clusters')
    # pavilions, lake side (AWC2799): wing eave and ridge, corner verticals, the block's gable outline
    for side in (1, -1):
        (b0, b1, bw0, bw1), (g0, g1, gw0, gw1) = p.pav_parts(side); z = gw1 + 1.9; wc = (gw0 + gw1) / 2; out = g1 if side > 0 else g0
        S.line([(X(g0), G.PE - 1, z), (X(g1), G.PE - 1, z)], st, 'pavilion eave'); S.line([(X(g0), G.PRIDGE + .5, wc), (X(g1), G.PRIDGE + .5, wc)], st, 'pavilion ridge'); S.line([(X(out), 2, gw1 + .5), (X(out), G.PEG - 26, gw1 + .5)], st, 'pavilion corner')
        bc, bh = (b0 + b1) / 2, (b1 - b0) / 2; zb = bw1 + 3.6; pr = [(s, y) for s, y in G.scroll_gable(G.SHOULDER, G.PFG, bh + 1.5, 15.) if y >= G.SHOULDER]
        S.line([(X(bc + s), y + .4, zb) for s, y in pr], st, 'pavilion gable')
        for u in (b0, b1): S.line([(X(u), 2, bw1 + 2.1), (X(u), G.SHOULDER - 5, bw1 + 2.1)], st, 'pavilion block corners')
        S.line([(X(b0 - 1), G.SHOULDER - 1.5, zb), (X(b1 + 1), G.SHOULDER - 1.5, zb)], st, 'pavilion block cornice')
    return [((x * FT, y * FT, (z - F / 2) * FT), *r) for x, y, z, *r in S.rows]


def bandstand():
    """AWC2799 and 2022654029: eave edge, a double row round the attic, the eave's hips, the eight ribs, the finial"""
    S = Set(); cx, cz = -1.2, 0.; R = 1 / math.cos(math.pi / 8) / 2; o = lambda af, y: [(cx + af * R * math.cos(a), y, cz + af * R * math.sin(a)) for a in np.radians(22.5 + 45 * np.arange(8))]      # noqa: E731
    B = 3.75      # its foot above the model's 21 (frame.plaza_level); sizes from build_lakefront.bandstand, 2026-12-23
    S.line(o(57.6, B + 23.6), 1.8, 'bandstand eave', closed=True); S.line(o(46.6, B + 28.6), 1.5, 'bandstand attic', closed=True); S.line(o(46., B + 27.2), 1.5, 'bandstand attic', closed=True)
    for a, b in zip(o(57, B + 24.6), o(46, B + 27)): S.line([a, b], 1.6, 'bandstand hips')
    for k, a in enumerate(np.radians(22.5 + 45 * np.arange(8))):
        S.line([(cx + 45. * math.cos(t) * R * math.cos(a), B + 29.4 + 13.3 * math.sin(t), cz + 45. * math.cos(t) * R * math.sin(a)) for t in np.linspace(.1, 1.45, 18)], 1.6, 'bandstand ribs')
        S.pt((cx + 45.4 * R * math.cos(a), B + 31.2, cz + 45.4 * R * math.sin(a)), 16, .5, 'night', 'bandstand rib feet')
    for y, r, n in ((43., 2.4, 8), (46.8, 1.9, 6), (48.7, 1.4, 5), (50.2, .4, 3)):
        for t in np.arange(n) * 2 * math.pi / n: S.pt((cx + r * math.cos(t), B + y, cz + r * math.sin(t)), 8, .35, 'night', 'bandstand finial')
    return [((x * FT, y * FT, z * FT), *r) for x, y, z, *r in S.rows]


def model(folder, name):
    """a model's build script as a module, with its own plan.py (several folders have one)"""
    import importlib
    keep = sys.modules.pop('plan', None); sys.path.insert(0, str(LC / folder / 'scripts'))
    try: return importlib.import_module(name)
    finally:
        sys.path.pop(0); sys.modules.pop('plan', None)
        if keep: sys.modules['plan'] = keep


sq = lambda cx, cz, h, y: [(cx - h, y, cz - h), (cx + h, y, cz - h), (cx + h, y, cz + h), (cx - h, y, cz + h)]      # noqa: E731
arcp = lambda r, n=24: [(r * math.cos(t), r * math.sin(t)) for t in np.linspace(math.pi, 0, n)]      # noqa: E731


def foreign():
    """UO PH037 b228 Z01530 and UW AWC2801 (the portal), Z01529 (north corner, north-west end), LoC 2022654028, b228 00136 (from the lake:
    the north-west end and the south-west portal). The south-west hall eave and the south-east end are carried round."""
    G = model('foreign-model', 'build_foreign'); S = Set(); st = 2.25; o = .4; L, W, X = G.L, G.W, G.X
    def tower(cx, cz, h, y0, y1, cap, apex, ov, basis):      # belvedere corners, eave, hips
        for x, _, z in sq(cx, cz, h + o, 0): S.line([(x, y0, z), (x, y1 - 1, z)], st, 'belvedere corners', basis)
        c = sq(cx, cz, h + ov - .4, cap - .5); S.line(c, st, 'tower eaves', basis, closed=True)
        for x, y, z in sq(cx, cz, h + ov, cap): S.line([(x, y + .5, z), (cx + (x - cx) * .05, apex + .3, cz + (z - cz) * .05)], st, 'tower hips', basis)
    for cu in (0, 1):
        for cw in (0, 1):
            b = 'night' if cu == 0 or cw == 0 else 'assumed'; cx = X(G.CT / 2 if cu == 0 else L - G.CT / 2); cz = G.CT / 2 if cw == 0 else W - G.CT / 2; h = G.CT / 2
            tower(cx, cz, h - 1, G.TC + 1, G.BELV + 2, G.BELV + 2, G.TAP, G.CAP_OV, b); S.line(sq(cx, cz, h + 1.2, G.TC - .4), st, 'corner tower ledge', b, closed=True)
            for x, _, z in sq(cx, cz, h + o, 0):
                inner = (x - cx) * (1 if cu == 0 else -1) > 0 and (z - cz) * (1 if cw == 0 else -1) > 0
                if not inner: S.line([(x, 14, z), (x, G.TC - 3, z)], st, 'corner tower edges', b)
    for i, w in enumerate(G.long_walls()):
        S.line([w.P(-0 + .8, G.EAVE - .9, G.OV - .3), w.P(w.len - .8, G.EAVE - .9, G.OV - .3)], st, 'hall eave', 'night' if i < 2 else 'assumed')
    for uf, sg, b in ((0, -1, 'night'), (L, 1, 'assumed')): S.line([(X(uf) + sg * 1.8, G.LE - .7, G.CT + .8), (X(uf) + sg * 1.8, G.LE - .7, W - G.CT - .8)], st, 'loggia eave', b)
    u0, u1, T = G.X0 - G.PH, G.X0 + G.PH, G.PTW; CU = G.PTOP - 6.2; fw = G.plan.PAV_MW
    for side, b in ((0, 'night'), (1, 'night')):
        w = G.Wall((u0, fw), (u1, fw), (0, -1)) if side == 0 else G.Wall((u1, W - fw), (u0, W - fw), (0, 1)); mid = w.len / 2; q = lambda pts, d: [w.P(mid + s, y, d) for s, y in pts]; xs = G.PH - T      # noqa: E731,B023
        S.line(q([(-xs, CU), (xs, CU)], 1.9), st, 'portal upper cornice', b); S.line(q([(-xs, G.C1 - .4), (xs, G.C1 - .4)], 2.0), st, 'portal lower cornice', b)
        S.line(q([(s, G.AY + y) for s, y in arcp(G.AR[2] - .5, 40)], -3.2), 1.7, 'great arch', b)
        for e in (-1, 1): S.line(q([(e * (G.AR[2] - .5), 5), (e * (G.AR[2] - .5), G.AY)], -3.2), 1.7, 'great arch', b)
        for k in (-1, 0, 1):
            S.line(q([(13.4 * k - 6.3, 17)] + [(13.4 * k + s, 21.6 + y) for s, y in arcp(6.3)] + [(13.4 * k + 6.3, 17)], -G.REC + .7), 1.3, 'doorway arches', b); S.line(q([(13.4 * k - 4.6, 18.4), (13.4 * k + 4.6, 18.4)], -G.REC + 1.2), 1.5, 'doorway lamps', b, 16, .5)
        for su in (u0, u1 - T):
            cx, cz = X(su + T / 2), (G.plan.PAV_TW + T / 2 if side == 0 else W - G.plan.PAV_TW - T / 2); h = T / 2; n = -1 if side == 0 else 1; out = -1 if su == u0 else 1
            tower(cx, cz, h - .5, G.PTOP + 1.5, G.PTOP + 13, G.PTOP + 13, G.PTAP, 4., b)
            for sx in (-1, 1): S.line([(cx + sx * (h + o), 6, cz + n * (h + o)), (cx + sx * (h + o), G.PTOP, cz + n * (h + o))], st, 'portal tower edges', b)
            S.line([(cx + out * (h + o), G.EAVE + 8, cz - n * (h + o)), (cx + out * (h + o), G.PTOP, cz - n * (h + o))], st, 'portal tower edges', b)
            for y, d in ((CU - .2, 1.1), (G.C1 - 1.8, 1.3)):
                c = [(cx - out * (h + d), y, cz + n * (h + d)), (cx + out * (h + d), y, cz + n * (h + d)), (cx + out * (h + d), y, cz - n * h)]
                if y > 70: S.line([c[0], (cx - out * 6.3, y, c[0][2])], st, 'tower cornices', b); S.line([(cx + out * 6.3, y, c[0][2]), *c[1:]], st, 'tower cornices', b)
                else: S.line(c, st, 'tower cornices', b)
            S.line([(cx + s, G.HY + y, cz + n * (h + 1.4)) for s, y in arcp(G.HOOD - .2)], 1.6, 'tower hoods', b)
    for u, sg, b in ((u0, -1, 'night'), (u1, 1, 'assumed')):      # the cornices round the transept's sides, broken by the monitor roof
        x = X(u) + sg * 1.5; z0, z1 = G.plan.PAV_TW + T, W - G.plan.PAV_TW - T
        S.line([(x, CU, z0), (x, CU, z1)], st, 'transept side cornice', b)
        for a, c in ((z0, W / 2 - G.MON_HW - 1.5), (W / 2 + G.MON_HW + 1.5, z1)): S.line([(x, G.C1 - .4, a), (x, G.C1 - .4, c)], st, 'transept side cornice', b)
    return [((x * FT, y * FT, (z - W / 2) * FT), *r) for x, y, z, *r in S.rows]


def agricultural():
    """LoC 2022654031 and 2022654032 (from the entrance: the south-east end, the garden side, the dome), b228 00136 (from the lake: the north-west end and
    the garden side). The north-east side is carried round."""
    G = model('agricultural-model', 'build_agricultural'); S = Set(); st = 2.25; L, W, X = G.L, G.W, G.X; c0 = W / 2
    side = lambda z: 'night' if z < c0 + 60 else 'assumed'      # noqa: E731
    # dome: a double row up each rib, rings at its foot and round the lantern
    R, H = G.DOME_R + .9, G.DC - G.DOME_BASE + .9
    for k in range(G.RIB_N):
        t = 2 * math.pi * (k + G.RIB_PH) / G.RIB_N
        for e in (-.65, .65): S.line([(R * math.cos(p) * math.cos(t) - e * math.sin(t), G.DOME_BASE + H * math.sin(p), c0 + R * math.cos(p) * math.sin(t) + e * math.cos(t)) for p in np.linspace(.03, 1.33, 26)], st, 'dome ribs', cp=3)      # dimmer: the glass between stays dark in both pictures
    ring = lambda r, y, n=48: [(r * math.cos(t), y, c0 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]      # noqa: E731
    S.line(ring(G.DOME_R + 2.5, G.DOME_BASE - .9, 80), st, 'dome foot', closed=True)
    for r, v in G.LANT[::1]: S.line(ring(r + .4, G.DC - 1 + v + .3, 24), 1.5, 'lantern', closed=True)
    for r, y in ((2.2, G.LT - 2), (1.5, G.LT - .6)): S.line(ring(r, y, 12), 1.3, 'lantern', closed=True)
    S.pt((0, G.LT + .4, c0), 16, .5, 'night', 'lantern')
    # roof: hips and the deck's edge; the eave between the blocks
    lw, ew = G.plan.LONG_WALL, G.plan.END_WALL; run = (G.DECK - G.EAVE) / math.tan(math.radians(G.PITCH))
    e = [(X(ew) - G.OV, lw - G.OV), (X(L - ew) + G.OV, lw - G.OV), (X(L - ew) + G.OV, W - lw + G.OV), (X(ew) - G.OV, W - lw + G.OV)]; sg = ((1, 1), (-1, 1), (-1, -1), (1, -1)); d = [(x + a * run, z + b * run) for (x, z), (a, b) in zip(e, sg)]
    for i in range(4):
        j = (i + 1) % 4; S.line([(d[i][0], G.DECK + .9, d[i][1]), (d[j][0], G.DECK + .9, d[j][1])], st, 'deck edge', 'assumed' if i == 2 else 'night')
        k = 26 / run; S.line([(e[i][0] + (d[i][0] - e[i][0]) * k, G.EAVE + (G.DECK - G.EAVE) * k + 1.1, e[i][1] + (d[i][1] - e[i][1]) * k), (d[i][0], G.DECK + 1.1, d[i][1])], st, 'hips', side(e[i][1]))
    for w in G.main_walls(): a, b = w.P(1, G.EAVE - .8, G.OV - .3), w.P(w.len - 1, G.EAVE - .8, G.OV - .3); S.line([a, b], st, 'main eave', side((a[2] + b[2]) / 2 if abs(a[2] - b[2]) < 1 else 0))
    # corner blocks: cornice broken by the arched gable, the gable's outline, the edges
    f, m = G.plan.CB_FACE, 2.9
    for cu in (0, L):
        for cw in (0, W):
            su = 1 if cu == 0 else -1; sw = 1 if cw == 0 else -1; U = lambda t: cu + su * t; V = lambda t: cw + sw * t; b = 'night' if cw == 0 else 'assumed'; be = 'night'      # noqa: E731,B023
            wl = G.Wall((min(U(f), U(G.plan.CB_U)), V(f)), (max(U(f), U(G.plan.CB_U)), V(f)), (0, -sw)); we = G.Wall((U(f), min(V(f), V(G.plan.CB_W))), (U(f), max(V(f), V(G.plan.CB_W))), (-su, 0))
            for w, bb in ((wl, b), (we, be)):
                sc = w.len / 2; r = 12.; yc = G.GAB - r
                for a, c in ((-1.5, sc - 12.6), (sc + 12.6, w.len + 1.5)): S.line([w.P(a, G.CBC - 2, m), w.P(c, G.CBC - 2, m)], st, 'corner block cornice', bb)
                S.line([w.P(sc + s * 1.0, yc + y, 3.5) for s, y in arcp(r - .3)], 1.7, 'corner block gables', bb)
                for s in (.0, w.len): S.line([w.P(s, 9, .5), w.P(s, G.CBC - 8, .5)], st, 'corner block edges', bb)
    # garden pavilions: cornice and pier edges; a lamp in each open cupola and in the temple
    for sd in (0, 1):
        wf = G.plan.PAV_OUT if sd == 0 else W - G.plan.PAV_OUT; n = -1 if sd == 0 else 1; w = G.Wall((G.X0 - G.plan.PAV_HALF, wf), (G.X0 + G.plan.PAV_HALF, wf), (0, n)); b = 'night' if sd == 0 else 'assumed'; mid = w.len / 2; pier = G.PIER
        for a, c in ((-.6, pier + .6), (w.len - pier - .6, w.len + .6)): S.line([w.P(a, G.PCOR - 2, 4.6), w.P(c, G.PCOR - 2, 4.6)], st, 'pavilion cornice', b)
        for s in (0, pier, w.len - pier, w.len): S.line([w.P(s, 8, .5), w.P(s, G.PCOR - 4, .5)], st, 'pavilion pier edges', b)
        for sx in (0, w.len): S.line([w.P(sx, G.PCOR - 2, 0), w.P(sx, G.PCOR - 2, -13)], st, 'pavilion cornice', b)
        S.line([w.P(mid + s, 30.9 + y, 1.1 - G.RECESS) for s, y in arcp(10.9 + .7)], 1.7, 'pavilion doorway', b)
        for sc in (pier / 2, w.len - pier / 2): S.pt(w.P(sc, 79., -pier / 2), 60, .9, b, 'cupola lamps')
    return [((x * FT, y * FT, (z - W / 2) * FT), *r) for x, y, z, *r in S.rows]


def forestry():
    """UW AWC2800 (one end and one long side at night); UO PH037 b228 00113 (by day: bare bulbs hung under the rakes, the sill and the ledge, and on poles up
    the log corners). Seen: the plan's bottom (south-east) end and right (north-east) side, taken
    from the road and lawn in the foreground, which fit that corner and not the opposite one; the other two are carried round."""
    G = model('forestry-model', 'build_forestry'); D = G.D; S = Set(); st = 2.; L = G.L; gt = D['gable_top_half']; yt = G.roof_y(gt); zr = D['jerkin_ridge_z']; sp, cz = D['arch_spring_z'], D['arch_crown_z']; J = D['end_gable_jetty']
    cw, cr, cv = D['cross_half_width'], D['cross_ridge'], D['cross_verge_half']; cs = (cr - G.EAVE) / cw; zc = (G.VD + G.BN) / 2; ey = lambda x: G.roof_y(x)      # noqa: E731
    S.line([(0, G.RIDGE + 1.5, zr), (0, G.RIDGE + 1.5, L - zr)], st, 'main ridge')
    for Z, be in ((lambda z: z, 'assumed'), (lambda z: L - z, 'night')):
        zv = -G.OVER + .5; xe = (G.RIDGE - sp) / G.TAN
        S.line([(-G.EAVE_X, ey(G.EAVE_X) - .5, Z(zv)), (-gt, yt - .5, Z(zv)), (gt, yt - .5, Z(zv)), (G.EAVE_X, ey(G.EAVE_X) - .5, Z(zv))], st, 'end gable rakes', be)
        S.line([(-xe, sp - 1.3, Z(-2.5 - J)), (xe, sp - 1.3, Z(-2.5 - J))], st, 'end gable sill', be); S.line([(s * .97, sp + (cz - sp) / 24 * y * .97, Z(-2.6 - J)) for s, y in arcp(24., 40)], 1.7, 'end gable arch', be)
        S.line([(-24, G.LOGTOP - 1.1, Z(D['end_ledge_z'] - .3)), (24, G.LOGTOP - 1.1, Z(D['end_ledge_z'] - .3))], st, 'end ledge', be)
        for s, bs in ((1, 'night'), (-1, 'assumed')):
            b = 'night' if be == bs == 'night' else 'assumed'
            S.line([(s * gt, yt + 1.5, Z(-G.OVER)), (0, G.RIDGE + 1.5, Z(zr))], st, 'end hips', be)
            S.line([(s * (G.VW + 2.4), 3.5, Z(-2.4)), (s * (G.VW + 2.4), G.LOGTOP - .8, Z(-2.4))], st, 'log corners', b); S.line([(s * (G.HW + .5), G.LOGTOP, Z(-2.4)), (s * (G.HW + .5), 29, Z(-2.4))], st, 'log corners', b)
            for z in (G.VD - 2.3, G.BN + 2.3): S.line([(s * (G.HW + 2.3), 3.5, Z(z)), (s * (G.HW + 2.3), G.LOGTOP + .5, Z(z))], st, 'log corners', b); S.line([(s * (G.HW + .6), G.LOGTOP + 1, Z(z - math.copysign(2, z - 20))), (s * (G.HW + .6), 29, Z(z - math.copysign(2, z - 20)))], st, 'log corners', b)
            x = s * (cv - .5); S.line([(x, cr - (cw + 2) * cs - .5, Z(zc - cw - 2)), (x, cr - .5, Z(zc)), (x, cr - (cw + 2) * cs - .5, Z(zc + cw + 2))], st, 'cross gable rakes', b)
            yb = G.roof_y(G.HW); bw = (cr - yb) / cs; x = s * (G.HW + D['cross_gable_jetty'] + .6); S.line([(x, yb - 1.3, Z(zc - bw + 1)), (x, yb - 1.3, Z(zc + bw - 1))], st, 'cross gable sill', b)
            xi = (G.RIDGE - cr) / G.TAN; S.line([(s * (xi + 1), cr + 1.5, Z(zc)), (s * cv, cr + 1.5, Z(zc))], st, 'cross ridge', b)
    for s, b in ((1, 'night'), (-1, 'assumed')): S.line([(s * (G.EAVE_X - .3), ey(G.EAVE_X) - .7, zc + cw + 3), (s * (G.EAVE_X - .3), ey(G.EAVE_X) - .7, L - zc - cw - 3)], st, 'porch eave', b)
    return [((x * FT, y * FT, (z - L / 2) * FT), *r) for x, y, z, *r in S.rows]


def entrance():
    """LoC 2022654031 and 2022654032 (over the gate into the plaza): colonnade, fire station and tower, the range, the gate row and its booths. The
    Administration Building is in no night close-up and is outlined like the fire station (assumed, but for the eave on its west and north sides); the press offices and the restaurant are in day_sweep.press()."""
    G = model('entrance-model', 'build_entrance'); S = Set(); st = 2.; Y = G.Y
    def hip(c, u, a, b, y, pitch, ov, part, basis='night', hips=True, step=st, cp=8, d=.3, sides=None):
        """eave and hips of G.hiproof"""
        u = np.array(u, float) / np.linalg.norm(u); v = np.array([-u[1], u[0]]); a += ov; b += ov; c = np.array(c, float); k = [c - a * u - b * v, c + a * u - b * v, c + a * u + b * v, c - a * u + b * v]
        top = y + min(a, b) * pitch; r0, r1 = (c, c) if a < b else (c - (a - b) * u, c + (a - b) * u)
        E = [(p[0], y - .4, p[1]) for p in k]
        if sides:
            for i, b_ in enumerate(sides): S.line([E[i], E[(i + 1) % 4]], step, part + ' eave', b_, cp, d)
        else: S.line(E, step, part + ' eave', basis, cp, d, closed=True)
        if hips:
            for p, r in zip(k, (r0, r1, r1, r0)): S.line([(p[0], y + .6, p[1]), (r[0], top + .6, r[1])], st, part + ' hips', basis)
            if np.linalg.norm(r1 - r0) > 2: S.line([(r0[0], top + .7, r0[1]), (r1[0], top + .7, r1[1])], st, part + ' ridge', basis)
    def edges(x0, x1, z0, z1, y0, y1, part, basis='night', skip=()):
        for i, (x, z) in enumerate(((x0 - .4, z0 - .4), (x1 + .4, z0 - .4), (x1 + .4, z1 + .4), (x0 - .4, z1 + .4))):
            if i not in skip: S.line([(x, y0, z), (x, y1, z)], st, part + ' corners', basis)
    # colonnade: a close row under the cornice and one hung along the bottom edge, seen on the plaza side; the same bottom row on the garden side
    P = G.Path2(); half = G.COL_W / 2; ss = np.linspace(1, P.L - 1, 160)
    def run(off, h, step, part, basis):
        q = []
        for s_ in ss: c, _, n = P.at(s_); p = c + n * off; q.append((p[0], Y(*c) + h, p[1]))
        S.line(q, step, part, basis)
    run(half + 1.0, G.CH + 3.9, 1.5, 'colonnade cornice', 'night'); run(half + .3, G.CH - .3, 1.35, 'colonnade lower edge', 'night'); run(-half - .3, G.CH - .3, 1.35, 'colonnade lower edge', 'assumed'); run(-half - 1.0, G.CH + 3.9, 1.5, 'colonnade cornice', 'assumed')
    # fire station (its corner by the colonnade's end is lit to the ground), tower
    x0, x1, z0, z1 = 48.6, 99., -193., -122.4; c = ((x0 + x1) / 2, (z0 + z1) / 2); yf = Y(*c)
    hip(c, (0, 1), (z1 - z0) / 2, (x1 - x0) / 2, yf + 24, .5, 2., 'fire station'); edges(x0, x1, z0, z1, yf + 2, yf + 22.5, 'fire station')
    tx, tz = 92., -126.; yt = Y(tx, tz); hip((tx, tz), (1, 0), 5.5, 5.5, yt + 47, .6, 1.8, 'tower', step=1.5); edges(tx - 5.5, tx + 5.5, tz - 5.5, tz + 5.5, yt + 30, yt + 46, 'tower')
    # the range and check room: under the pent roof all round, the corners below it
    top = yf + 20.5; q = [(70. - 4.2, top - 3.1, -122.4), (70. - 4.2, top - 3.1, -20.), (97. - 1.5, top - 3.1, 9.8), (103.2, top - 3.1, -18.), (103.2, top - 3.1, -122.4)]
    S.line(q[:4], st, 'range eave'); S.line(q[3:], st, 'range eave', 'assumed')
    for x, z in ((69.6, -121.), (69.6, -18.), (97., 6.6)): S.line([(x, Y(x, z) + 2, z), (x, top - 4, z)], st, 'range corners')
    # gate: under the row's cornice on both faces, the gate house's and pavilions' eaves; the free-standing booths
    W = [np.array(G.plan.from_world(*p)) for p in G.plan.GATE]
    for k, (a, b) in enumerate(zip(W[:-1], W[1:])):
        u = b - a; Lg = np.linalg.norm(u); u /= Lg; v = np.array([-u[1], u[0]]); y0 = Y(*((a + b) / 2)); hd = G.GATE_D / 2 + 1.1
        for r0, r1 in ([(0, 57.), (87., Lg)] if k == 0 else [(0, Lg)]):
            for sd in (-1, 1):
                p, q_ = a + u * r0 + v * sd * hd, a + u * r1 + v * sd * hd; out = np.dot(v * sd, (a + b) / 2) > 0; S.line([(p[0], y0 + 9.2, p[1]), (q_[0], y0 + 9.2, q_[1])], st, 'gate row', 'night' if out else 'assumed')
        if k == 0:
            gc = a + u * 72; hip(gc, u, 14, 9, Y(*gc) + 17, .45, 1.5, 'gate house', hips=False, cp=16, d=.45)
            for off in (-50, 50): hip(a + u * (72 + off), u, 7, 7, y0 + 10.6, .5, 1.5, 'gate pavilion', hips=False)
            for i, bc in enumerate(((75., 67.6), (4., 118.))): hip(bc, u, 4.5, 4, Y(*bc) + 9, .55, 1.5, 'ticket booth', hips=False, cp=16, d=.45)
    # Administration Building: its eave drops show in PDX A2004-002.768
    c = ((-170 - 129.4) / 2, (142 - 3.3) / 2); y0 = Y(*c); hip(c, (0, 1), 72.65, 20.3, y0 + G.AE, G.A_PITCH, 2., 'Administration Building', 'assumed', sides=('assumed', 'assumed', 'day', 'day')); edges(-170, -129.4, -3.3, 142, y0 + 3, y0 + G.AE - 2, 'Administration Building', 'assumed')
    return [((x * FT, y * FT, z * FT), *r) for x, y, z, *r in S.rows]


def fountain():
    """UO PH037 b228 Z01530: a hidden ring of bulbs under the bowl's rim and another under the inner tier's"""
    G = model('sunken-gardens-model', 'build_gardens'); S = Set(); R = G.plan.FOUNTAIN_R; o = [G.plan.from_world(*p) for p in list(G.plan._F.exterior.coords)[:-1]]; r = G.FT_TIER + .28
    S.line([(x * r / R, G.FT_TIER_Y - .55, z * r / R) for x, z in o], .8, 'fountain, inner tier', cp=8, d=0, closed=True)
    S.line([(2.45 * math.cos(t), G.FT_BOWL_Y - .3, 2.45 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .7, 'fountain, bowl', cp=8, d=0, closed=True)
    return [((x * FT, y * FT, z * FT), *r_) for x, y, z, *r_ in S.rows]


def bismarck():
    """UO PH037 b228 00134 (night) and 00111 (the same bulbs unlit by day), the Trail's north end. Trail plan feet: u south, y elevation, v west.
    Counted: 11-12 bulbs a dome rib, 7 a post, 8 a veranda bay on the cornice, about 10 on the lit west end of the kitchen's north eave."""
    S = Set(); N, W, E, So, C, Rf, KT = -452.6, -63.2, -164.8, -385.1, 43.5, 45.2, 57.6; st = 1.7; n = 'Bismarck Cafe, '
    for v0 in (-149.8, -79.1):
        c = (-435., v0); A = np.pi / 8 + np.pi / 4 * np.arange(8); P = lambda r, y, a: (c[0] + r * math.cos(a), y, c[1] + r * math.sin(a))      # noqa: E731,B023
        for a in A:
            S.line([P(r + .3, y + .3, a) for r, y in ((9.7, 62.), (8.2, 63.7), (7.3, 66.3), (6.7, 69.3), (5.7, 72.5), (4., 75.2), (1.8, 76.7))], st, n + 'dome ribs')
            S.line([P(7.85, 49.4, a), P(7.85, 58.6, a)], st - .1, n + 'turret posts')
        S.line([P(8., 60.2, a) for a in A], st - .1, n + 'turret frieze', closed=True); S.pt(P(0, 58.2, 0), 24, .4, 'night', n + 'turret ceiling lamp')
    y = 44.45; o = 1.05
    for a, b, bs in (((N - o, y, E - 1), (N - o, y, W + o), 'night'), ((N - o, y, W + o), (So, y, W + o), 'night'), ((N - 1, y, E - o), (So, y, E - o), 'assumed')): S.line([a, b], st, n + 'veranda cornice', bs)
    S.line([(N - 2.2, Rf + .5, -125.2), (N - 2.2, 51.4, -114.65), (N - 2.2, Rf + .5, -104.1)], st, n + 'gable')
    q = [(-422.1 - 2.3, -136.8 - 2.3), (-398.6 + 2.3, -136.8 - 2.3), (-398.6 + 2.3, -93.3 + 2.3), (-422.1 - 2.3, -93.3 + 2.3)]; e = [(a, 57., b) for a, b in q]
    S.line([e[1], e[0], e[3], e[2]], 1.35, n + 'raised middle, eave'); S.line([e[1], e[2]], 1.35, n + 'raised middle, eave', 'assumed')
    S.line([(So - 1.2, KT - 1.2, -78.), (So - 1.2, KT - 1.2, W + 1.2)], st, n + 'kitchen eave'); S.line([(So - 1.2, KT - 1.2, W + 1.2), (-361., KT - 1.2, W + 1.2)], st, n + 'kitchen eave')
    # a shaded lamp hanging in each bay of the veranda
    nv = [-164.2, -151.7, -137.4, -122.7, -106.6, -91.3, -77.1, -63.8]; wu = [N + .6, -439., -425.7, -412.5, -399.7, -385.8]
    for a, b in zip(nv, nv[1:]): S.pt((N + 5.5, 40.8, (a + b) / 2), 32, .5, 'night', n + 'veranda lamps')
    for a, b in zip(wu, wu[1:]): S.pt(((a + b) / 2, 40.8, W - 5.5), 32, .5, 'night', n + 'veranda lamps'); S.pt(((a + b) / 2, 40.8, E + 5.5), 32, .5, 'assumed', n + 'veranda lamps')
    # the beer garden: its arcade's eave, and bulbs on wires overhead (seen through the veranda; how the wires ran is a guess)
    S.line([(N - .8, 44.6, -207.6), (N - .8, 44.6, -166.)], st, n + 'beer garden arcade')
    for u in np.arange(N + 9, So, 11.): S.line([(u, 40.6, -205.), (u, 39.6, -186.), (u, 40.6, -167.)], 4., n + 'beer garden wires', 'assumed', 16, .35)
    return [((x * FT, y_ * FT, z * FT), *r) for x, y_, z, *r in S.rows]


def main():
    rows = []
    def place(folder, items):
        pl = json.loads((LC / folder / 'out/placement.json').read_text()); a = math.radians(pl['rotation_ccw_deg']); c, s = math.cos(a), math.sin(a)
        for (x, y, z), cp, d, basis, part in items:
            x, n = x / FT, -z / FT; rows.append([folder, part, round(pl['origin_e'] + x * c - n * s, 2), round(pl['origin_n'] + x * s + n * c, 2), round(pl['grade_ft'] + y / FT, 2), cp, round(d, 2), basis])
    for folder, glb in MODELS.items():
        C, D = globes(LC / folder / 'out' / f'{glb}.glb'); place(folder, [(c, 8 if d < .45 else 16 if d < .6 else 24, d, 'night' if folder in NIGHT_SEEN else 'model', 'bulb' if d < .45 else 'globe') for c, d in zip(C, D)])
    place('government-model', government()); place('lakefront-model', bandstand())
    place('foreign-model', foreign()); place('agricultural-model', agricultural()); place('forestry-model', forestry()); place('entrance-model', entrance()); place('sunken-gardens-model', fountain()); place('trail-model', bismarck())
    place('lighthouse-model', [((0, 58.2 * FT, 1.6 * FT), 60, 2.6, 'night', 'searchlight')])
    import day_sweep
    for folder, items in day_sweep.sweep(): place(folder, items)
    with open(R0 / 'out/lights.csv', 'w', newline='', encoding='utf-8') as f: w = csv.writer(f); w.writerow('model part e n elev_ft cp globe_ft basis'.split()); w.writerows(rows)
    from collections import Counter
    print(len(rows), 'lights', dict(Counter(r[0] for r in rows)), dict(Counter(r[7] for r in rows)))


if __name__ == '__main__': main()

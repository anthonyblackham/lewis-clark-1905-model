"""Stage 2 of the night lights: bulbs seen unlit in DAY photos, on buildings no close night picture shows. Used by build_lights.py.

basis: day = on a side one of the building's matched day photos looks at; assumed = the same line carried round to a side they do not.
Spacing is counted in the photos against something of known size in the model (a bay, a roof seam, a dentil, a pediment): the table is in README.md.
Every line is written in the model's own plan frame, ft; `Z0` is the plan z its GLB is centred on."""
import importlib, json, math, sys      # noqa: E401
from pathlib import Path
import numpy as np
LC = Path(__file__).resolve().parents[2]; FT = .3048


def load(name, folder=None):
    """A model's build script and its plan, imported alone (every model calls its plan `plan`)."""
    sys.modules.pop('plan', None); old = sys.path[:]; sys.path[:0] = [str(LC / f'{folder or name}-model/scripts'), str(LC / 'building-kit'), str(LC / 'scripts')]
    try: b = importlib.import_module(f'build_{name}'); return b, sys.modules.pop('plan', None)
    finally: sys.path[:] = old


class Day:
    """Rows (x, y, z, cp, d, basis, part), each line marked day or assumed by whether its face looks toward a photo's camera."""
    def __init__(s, name, cams, z0=0.):
        c = json.loads((LC / f'{name}-model/viewer/cams.json').read_text()); s.z0 = z0; s.rows = []
        s.cams = [np.array([c[k]['pos'][0] / FT, c[k]['pos'][2] / FT + z0]) for k in cams]
    def seen(s, p, n): return any((c - np.array(p)) @ np.array(n) > 0 for c in s.cams)
    def pt(s, p, part, basis='day', cp=8, d=.3): s.rows.append((p[0], p[1], p[2] - s.z0, cp, d, basis, part))
    def line(s, pts, step, part, basis='day', cp=8, d=.3, first=True, last=True):
        P = np.array(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(1, round(L[-1] / step)); T = np.linspace(0, L[-1], n + 1)
        for t in T[(0 if first else 1):(None if last else -1)]: s.pt([np.interp(t, L, P[:, k]) for k in range(3)], part, basis, cp, d)
    def ring(s, poly, out, y, step, part, skip=lambda x, z: False, closed=True, **k):
        """a horizontal line `out` ft outside a plan polygon; skip(x, z) leaves bulbs out"""
        P = np.array(poly, float); P = P[np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > 1e-6]]
        if closed and np.linalg.norm(P[0] - P[-1]) < 1e-6: P = P[:-1]
        n = len(P); a2 = sum(P[i, 0] * P[(i + 1) % n, 1] - P[(i + 1) % n, 0] * P[i, 1] for i in range(n)); g = 1 if a2 > 0 else -1
        E = [(P[(i + 1) % n] - P[i]) for i in range(n if closed else n - 1)]; N = [g * np.array([e[1], -e[0]]) / np.linalg.norm(e) for e in E]; Q = []
        for i in range(n):
            a, b = (N[i - 1], N[i]) if closed else (N[max(i - 1, 0)], N[min(i, n - 2)]); m = a + b; Q.append(P[i] + m * out * 2 / max(m @ m, .5))
        # one even run right round, so curved corners keep the spacing
        R = np.array(Q + ([Q[0]] if closed else [])); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; c = max(1, round(L[-1] / step))
        for t in np.linspace(0, L[-1], c + 1)[:c if closed else None]:
            i = min(int(np.searchsorted(L, t, 'right')) - 1, len(E) - 1); q = R[i] + (R[i + 1] - R[i]) * (t - L[i]) / (L[i + 1] - L[i])
            if not skip(*q): s.pt((q[0], y, q[1]), part, 'day' if s.seen(P[i], N[i]) else 'assumed', **k)
    def corners(s, poly, out, y0, y1, step, part, convex=False):
        """vertical strings on a plan polygon's corners"""
        P = [np.array(p, float) for p in poly]; n = len(P); g = 1 if sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)) > 0 else -1
        for i in range(n):
            a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]; N = [g * np.array([e[1], -e[0]]) / np.linalg.norm(e) for e in (a, b)]
            if convex and g * (a[0] * b[1] - a[1] * b[0]) < 0: continue
            q = P[i] + (N[0] + N[1]) * out; s.line([(q[0], y0, q[1]), (q[0], y1, q[1])], step, part, 'day' if any(s.seen(P[i], k) for k in N) else 'assumed')


def manufactures():      # 00126, JWpic-000129: a wire of bulbs under the canopy's edge, two strings up every rounded corner
    B, p = load('manufactures'); S = Day('manufactures', ('JW129', 'U126'), B.D / 2); w = [tuple(q) for q in p.wall_outline(8)]; f = p.FRONT
    S.ring(w, B.CANOPY_OUT, B.CANOPY_TOP - 3.6, 1.3, 'canopy edge', lambda x, z: z > B.D - 3 and min(f['x0'], f['x1']) - 1 < x < max(f['x0'], f['x1']) + 1)
    c = np.mean(w, 0)
    for k in range(4):
        for i in (k * 9, k * 9 + 8):
            q = np.array(w[i]); m = np.array(w[k * 9 + 4]) - (np.array(w[k * 9]) + np.array(w[k * 9 + 8])) / 2; m /= np.linalg.norm(m); q = q + m * .5
            S.line([(q[0], 4, q[1]), (q[0], B.BRACKET - 1, q[1])], 1.3, 'corner strings', 'day' if S.seen(q, m) else 'assumed')
    return S


def machinery():      # 00107, JWpic-000125: the curved gable's whole outline, its star window, the hood, the main eave, the wings' court corners and cornices
    B, p = load('machinery'); S = Day('machinery', ('JW125',), B.WING_Z / 2 if hasattr(B, 'WING_Z') else p.WING_Z / 2); D, CX, E, OV = B.D, B.CX, B.EAVE, B.OV
    y = E - (B.RT - E) / (D / 2 - B.FW) * OV - .4; x0, x1 = p.MAIN_N, p.MAIN_S; (n0, n1), (s0, s1) = p.WING_N, p.WING_S; z = D + OV + .1
    for a, b in ((x0 - OV, n0 - 1.5), (n1 + 1.5, CX - 33.5), (CX + 33.5, s0 - 1.5), (s1 + 1.5, x1 + OV)):
        if b - a > 4: S.line([(a, y, z), (b, y, z)], 1.4, 'main eave')
    S.line([(x1 + OV, y, D + OV), (x1 + OV, y, -OV)], 1.4, 'main eave', 'assumed'); S.line([(x1 + OV, y, -OV), (x0 - OV, y, -OV)], 1.4, 'main eave', 'assumed'); S.line([(x0 - OV, y, -OV), (x0 - OV, y, D + OV)], 1.4, 'main eave', 'assumed')
    h0, h1 = D, D + 7 + 9 + 1.5; hy = E - 1 - 6.5 / 9 * 1.5 - .4; S.line([(CX - 33.6, hy, h0), (CX - 33.6, hy, h1), (CX + 33.6, hy, h1), (CX + 33.6, hy, h0)], 1.6, 'entrance hood')
    r, hc = 8.6 - .5, B.GT - 8.6; L = [(-21, E + 6), (-21, 39.9)] + [(-21 + 9 * q, 39.9 + 7.8 * (1 - math.cos(q * math.pi / 2))) for q in np.linspace(0, 1, 8)[1:]] + [(-12, 49.6), (-r, 49.6), (-r, hc)]      # .5 ft inside the gable's edge
    L += [(r * math.cos(a), hc + r * math.sin(a)) for a in np.linspace(math.pi, math.pi / 2, 9)[1:]]; g = L + [(-x, y_) for x, y_ in L[::-1][1:]]; zf = D + .3 + 2 + .3; S.line([(CX + x, y_, zf) for x, y_ in g], 1.7, 'gable outline')
    st = [(rr * math.cos(a), 50.5 + rr * math.sin(a)) for rr, a in ((1.32 * (5. if i % 2 == 0 else 3.4), math.pi / 2 + i * math.pi / 8) for i in range(17))]; S.line([(CX + x, y_, zf + .2) for x, y_ in st], 1.35, 'star window', last=False)
    for (a, b), sx in ((p.WING_N, 1), (p.WING_S, -1)):
        x = (b if sx > 0 else a) + .35 * sx; S.line([(x, 4, p.WING_Z + .35), (x, B.WH - 5, p.WING_Z + .35)], 1.5, "wings' court corners"); x = (a if sx > 0 else b) - .35 * sx; S.line([(x, 4, p.WING_Z + .35), (x, B.WH - 5, p.WING_Z + .35)], 1.5, "wings' outer corners", 'assumed')
    # under the wings' cornice, west ends and court sides: 1.3 ft apart in JWpic-000125; the north wing's west end is lit in LoC 2022653978. The outer sides are on no photo and stay dark
    y = B.WH - 4.8; o = 1.1; z0, z1 = D + OV + 1, p.WING_Z + o
    for (a, b), sx in ((p.WING_N, 1), (p.WING_S, -1)):
        S.line([(a - o, y, z1), (b + o, y, z1)], 1.3, "wings' cornice", 'night' if sx > 0 else 'day'); x = b + o if sx > 0 else a - o; S.line([(x, y, z1), (x, y, z0)], 1.3, "wings' cornice", first=False)
    # LoC 2022653978 (night): the main roof's hips and the edge of its flat top; that view shows only the end at x0
    k = (B.RT - E) / (D / 2 - B.FW); r = D / 2 - B.FW; T = lambda x, z, h: (x, h + .5, z); W_ = 1
    for x, s in ((x0, 1), (x1, -1)):
        for z, u in ((0, 1), (D, -1)): S.line([T(x - s * OV, z - u * OV, E - k * OV), T(x + s * r, z + u * r, B.RT)], 1.7, 'hips', 'night' if s == W_ else 'assumed', first=False, last=False)
        S.line([T(x + s * r, B.D / 2 - B.FW, B.RT), T(x + s * r, B.D / 2 + B.FW, B.RT)], 1.7, 'top edge', 'night' if s == W_ else 'assumed')
    for z in (D / 2 - B.FW, D / 2 + B.FW): S.line([T(x0 + r, z, B.RT), T(x1 - r, z, B.RT)], 1.7, 'top edge', 'assumed', first=False, last=False)
    return S


def mining():      # 00106, JWpic-000124: the eave, the hips, both edges of the corner strips
    B, _ = load('mining'); S = Day('mining', ('M864', 'JW124', 'CAT'), B.D / 2); W, D, V = B.W2, B.D, B.OV; box = [(-W, 0), (W, 0), (W, D), (-W, D)]
    S.ring(box, V, B.SOFFIT - .35, 1.7, 'eave')
    for sx in (-1, 1):
        for sz in (0, 1):
            z = D if sz else 0; oz = 1 if sz else -1; b = 'day' if S.seen((sx * W, z), (sx, 0)) or S.seen((sx * W, z), (0, oz)) else 'assumed'
            q = lambda r: (sx * (W + V - r * (W + V - B.RL)), float(np.interp(r, [0, B.BRK, 1], [B.EAVE, B.EAVE + B.BRK * (B.RIDGE - B.EAVE) - B.SAG, B.RIDGE])) + .5, D / 2 + oz * (D / 2 + V - r * (D / 2 + V - B.DZ)))
            S.line([q(0), q(B.BRK), q(1)], 1.7, 'hips', 'night' if (sx, sz) != (1, 0) else b, first=False)
            for dx, dz in ((3.2, 0), (0, 3.2)): x, zz = sx * (W - dx) + (sx * .35 if dx == 0 else 0), z - oz * dz + (oz * .35 if dz == 0 else 0); S.line([(x, 4, zz), (x, B.SOFFIT - 2, zz)], 1.7, 'corner strips', b)
    _mining_deck(S, B)
    return S


def _mining_deck(S, B):      # LoC 2022653977 and 978 (night): the flat deck's edges; the entrance's cross hips show their bulbs in JWpic-000124
    m, z, y = B.D / 2, B.DZ, B.RIDGE + .5; c = [(-B.RL, y, m - z), (B.RL, y, m - z), (B.RL, y, m + z), (-B.RL, y, m + z)]
    for a, b in zip(c, c[1:] + c[:1]): S.line([a, b], 1.7, 'deck edge', 'night', last=False)
    for q in B.cross_hips(): S.line([(x, y_ + .4, z_) for x, y_, z_ in q], 1.7, 'cross hips', 'day')


def oriental():      # OHS bb000411: ribs of the small towers' domes, strings on the towers' corners
    B, p = load('oriental'); S = Day('oriental', ('BB411', 'JW127')); h = B.TS + .3
    for x in (*p.PAV_TOWERS, *p.TR_TOWERS):
        for sz in (-1, 1):
            z = sz * p.TOWER_Z; H = B.TD - 63.4
            for ax in (-1, 1):
                for az in (-1, 1):
                    a = math.atan2(az, ax); b = 'day' if S.seen((x, z), (ax, 0)) or S.seen((x, z), (0, az)) else 'assumed'; b = b if sz > 0 else 'assumed'
                    S.line([(x + 6 * math.cos(e) * math.cos(a), 63.6 + (H + .4) * math.sin(e), z + 6 * math.cos(e) * math.sin(a)) for e in np.linspace(.03, 1.35, 12)], 1.7, 'tower domes', b)
                    S.line([(x + ax * h, B.BT, z + az * h), (x + ax * h, 55.4, z + az * h)], 1.7, 'tower corners', b)
    # LoC 2022653977, 978 and 654054 (night): the main cornice, strings on the pavilions' corners, the entrance's great arch and the smaller one in it,
    # and a line low on each flank of the vault. The apse end is on no night view.
    o = p.outline(); n0 = len(S.rows); S.ring(o, 1.6, B.CB + 1.1, 1.7, 'main cornice'); S.rows[n0:] = [(*r[:5], 'night' if r[0] < 60 else 'assumed', r[6]) for r in S.rows[n0:]]
    for x, s in ((p.PAV[0], -1), (p.PAV[1], 1), (p.TR[0], -1), (p.TR[1], 1)):
        for sz in (-1, 1): S.line([(x + s * .5, B.FL + 1, sz * (p.PW + .5)), (x + s * .5, B.CB - 1, sz * (p.PW + .5))], 1.7, "pavilions' corners", 'night' if x < 100 else 'assumed')
    a_ = np.linspace(0, math.pi, 40); S.line([(B.VE - .8, B.VS + (B.VC - B.VS) * 1.02 * math.sin(a), B.VW * 1.03 * math.cos(a)) for a in a_], 1.5, 'great arch', 'night')
    S.line([(p.EP - .5, 38. + (p.PV[0] + .4) * math.sin(a), (p.PV[0] + .4) * math.cos(a)) for a in a_], 1.5, 'entrance arch', 'night')
    for sz in (-1, 1): S.line([(-117., 60.4, sz * 30.8), (100., 60.4, sz * 30.8)], 1.7, "vault's flank", 'night')
    return S


def auditorium():      # JWpic-000123, UO b225 Z01265: under the cornice among the dentils, strings on every corner, the re-entrant ones too
    from shapely.geometry import Polygon
    B, p = load('auditorium'); S = Day('auditorium', ('A123', 'Z1265')); r = list(Polygon(p.HALL).union(Polygon(p.AISLE_W)).union(Polygon(p.AISLE_E)).simplify(.05).exterior.coords)[:-1]
    S.ring(r, B.CP - .25, B.CT - 1.25, 2., 'main cornice'); S.corners(r, 1.15, B.PORCH + 1, B.FRIEZE - .6, 1.9, 'corner strings')
    return S


def oregon():      # OHS ba020847, JWpic-000120: a bulb to every second dentil, strings on the corners
    B, p = load('oregon'); S = Day('oregon', ('JW120', 'BA847')); box = [(-p.HX, -p.HZ), (p.HX, -p.HZ), (p.HX, p.HZ), (-p.HX, p.HZ)]
    S.ring(box, 1.7, B.WC + .35, 2.2, 'cornice', lambda x, z: abs(x) < p.CX + 1 and abs(z) > p.HZ); S.corners(box, .35, B.FL + 2, B.WC - 2, 1.75, 'corner strings'); t = B.FL + B.CAP + 4.25; x, z = p.CX + 1.9, p.PZ + 1.7
    for sz, b in ((1, 'day'), (-1, 'assumed')): S.line([(-x, t, sz * (p.HZ + 2)), (-x, t, sz * z), (x, t, sz * z), (x, t, sz * (p.HZ + 2))], 2.2, "porticoes' cornice", b)
    return S


def massachusetts():      # Olmsted 24, OSU 49-8, 00096: inside the pediment, over the motto, under the block's cornice; the globe clusters at the stair's foot
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    B, p = load('massachusetts'); S = Day('massachusetts', ('O24', 'U96')); T, CU = B.TER, B.CU; u0, u1 = p.PORTICO[0][0], p.PORTICO[1][0]; u0, u1 = min(u0, u1), max(u0, u1); h = (u1 - u0) / 2 + 1.4
    q = lambda k: (CU + k * (h - 2.2), T + B.PB + .35 + (1 - abs(k)) * (B.PA - B.PB) * (h - 2.2) / h, -1.45)      # noqa: E731
    S.line([q(-1), q(0), q(1)], 1.6, 'pediment'); S.line([(u0 - 1.2, T + B.PB - 1.2, -.95), (u1 + 1.2, T + B.PB - 1.2, -.95)], 1.5, 'over the motto')
    g = unary_union([Polygon(p.MAIN), Polygon(p.CENTRE)]); S.ring(list(g.exterior.coords), .8, T + B.CM - 1.25, 1.5, 'cornice', lambda x, z: u0 - 1 < x < u1 + 1 and z < 8)
    zb = B.HEAD - 15 * 1.05
    for x in (CU - B.STAIR_W / 2 - 1, CU + B.STAIR_W / 2 + 1):
        S.pt((x, 8.1, zb), "stair's globe clusters", cp=24, d=1.1)
        for k in range(5): S.pt((x + .95 * math.cos(2 * math.pi * k / 5), 6.9, zb + .95 * math.sin(2 * math.pi * k / 5)), "stair's globe clusters", cp=16, d=.8)
    return S


def missouri():      # JWpic-000114, 00110: the curved portico, the main cornice, round the corner pavilions' little arches
    from shapely.geometry import Polygon
    B, p = load('missouri'); S = Day('missouri', ('M110', 'M114')); r = B.RC + 1.4 + .75
    S.line([(B.PCX + r * math.cos(a), B.EN - 1.75, B.PCZ - r * math.sin(a)) for a in np.linspace(.02, math.pi - .02, 49)], 1.8, 'portico')
    S.ring(list(Polygon(p.MAIN).exterior.coords), 1.3, B.CT - 1., 2.5, 'main cornice', lambda x, z: p.PAV_W + 1.5 < x < 59 and z < p.FRONT + 1)
    for a, b in ((0., p.PAV_W), (60.6, 75.5)):
        y = B.AT + 2; k = (B.PAV_AT - y) / 5; S.line([((a + b) / 2 + 4.55 * math.cos(t), y + k * 4.55 * math.sin(t), p.PAV_V - .4) for t in np.linspace(.12, math.pi - .12, 25)], 1.85, "pavilions' arches")
    return S


def newyork():      # JWpic-000112, OHS ba020846: under the cornice all round and round both bowed porticos
    B, p = load('newyork'); S = Day('newyork', ('J112', 'BA46')); S.ring(B.OUTLINE, B.CO * .8 - .1, B.AB + .72 * (B.CT - B.AB), 1.78, 'cornice')
    # LoC 2022653977 (night): the hips, the main corners from the portico floors to the eave, the lower east wing's edge
    y0 = B.CT + .3; c = B.CO
    for (x, z), (u, v) in (((-c, -c), (B.CM - B.RH, B.D / 2)), ((B.W + c, -c), (B.CM + B.RH, B.D / 2)), ((B.W + c, B.D + c), (B.CM + B.RH, B.D / 2)), ((-c, B.D + c), (B.CM - B.RH, B.D / 2))):
        b = 'night' if x > 0 else 'assumed'; S.line([(x, y0, z), (u, B.RY + .4, v)], 1.78, 'hips', b, first=False); q = (min(max(x, -.35), B.W + .35), min(max(z, -.35), B.D + .35)); S.line([(q[0], 1, q[1]), (q[0], B.AB, q[1])], 1.78, 'corners', b)
    S.line([(x, 11.7, z) for x, z in B.wing(.5) + B.wing(.5)[:1]], 1.78, 'east wing', 'night', last=False)
    # the terrace's lakeside wall, sockets hanging under the coping: JWpic-000112 (measured, 1.53 ft), also ba020846 and A2004-002.789, which shows none on the north end or the grand stair
    z = B.TV - .35; S.line([(B.TN - .8, -1.98, z), (102.6, -1.98, z), (B.SU, 2.13, z), (B.T0 + .4, 2.13, z)], 1.53, 'terrace wall', first=True); S.line([(B.T0 - .6, -.6, z), (17.8, -.6, z)], 1.53, 'terrace wall')
    # its east wall (LoC 2022654010): their shadows hang under the coping near the corner, about as far apart; up to the cellar steps' hood. The sloped and low end is behind trees: as on the lake side
    z = B.TE + .35; y = 2.0 - (B.TC - 2.13); S.line([(B.SU, y, z), (76.5, y, z)], 1.53, 'terrace wall, east'); S.line([(B.SU, y, z), (102.6, -1.98, z), (B.TN - .8, -1.98, z)], 1.53, 'terrace wall, east', 'assumed', first=False)
    return S


def _solo(name):
    B, p = load(name); S = Day.__new__(Day); S.rows = []; S.z0 = 0.; S.cams = []; return B, p, S


def idaho():      # LoC 2022653977 (night): the north gable's outline, the ridge, the twin peaks over the front, the porch eave; the rest assumed
    B, p, S = _solo('idaho'); Y = B.Y; T = lambda x, v, y: (x, Y(y) + .45, v); x0, x1 = -B.GO, B.W + B.GO; st = 1.8
    for x, b in ((x1, 'night'), (x0, 'assumed')): S.line([T(x, -B.PO, B.PE), T(x, B.KV, B.KY), T(x, B.RV, B.RY), T(x, B.D + B.BO, B.BE)], st, 'gable rakes', b)
    S.line([T(x0, B.RV, B.RY), T(x1, B.RV, B.RY)], st, 'ridge', 'night', first=False, last=False); S.line([T(x0, B.D + B.BO, B.BE), T(x1, B.D + B.BO, B.BE)], st, 'back eave', 'assumed', first=False, last=False)
    a, b = B.CB0 - B.CO, B.CB1 + B.CO; vh = -B.CO + (B.HM - B.CE) / B.SC; vp = B.roof_v(B.PY)
    for e, k, f, q in ((a, B.PS, B.F0, 'night'), (b, B.PN, B.F1, 'night')):
        S.line([T(e, -B.CO, B.CE), T(k, B.PV, B.PY), T(k, vp, B.PY)], st, 'twin peaks', q); S.line([T(k, B.PV, B.PY), T(f, vh, B.HM)], st, 'twin peaks', q, first=False)
        s = -1 if e == a else 1; S.line([T(e + s, -B.PO, B.PE), T(x0 if s < 0 else x1, -B.PO, B.PE)], st, 'porch eave', q, last=False)
    S.line([T(a, -B.CO, B.CE), T(b, -B.CO, B.CE)], st, 'centre eave', 'night', first=False, last=False)
    return S


def washington():      # LoC 2022653977 and 654054 (night): under the cornice all round, strings on the corners. The south side shows on neither
    B, p, S = _solo('washington'); o = p.outline(); n0 = len(S.rows); S.ring(o, 2.1, B.CT - 1.6, 1.5, 'cornice'); S.rows[n0:] = [(*r[:5], 'night' if r[2] > -40 else 'assumed', r[6]) for r in S.rows[n0:]]
    for x, z in o: 
        if abs(z) == p.HZ or abs(x) == p.WX: sx, sz = np.sign(x), np.sign(z); S.line([(x + sx * .5, B.PADY + 2, z + sz * .5), (x + sx * .5, B.WC - 1.8, z + sz * .5)], 1.5, 'corners', 'night' if z > 0 else 'assumed')
    return S


def chutes(S):      # LoC 2022654054 (night): the eave of the lift house at the top of the chute and the platform's edge under it
    c = [(60., -328.5), (143., -328.5), (143., -275.), (60., -275.)]
    for (a, b), (d, e) in zip(c, c[1:] + c[:1]): S.line([(a, 91.6, b), (d, 91.6, e)], 1.9, 'Chutes, lift house eave', 'night', last=False)
    S.line([(136.4, 86.2, -321.), (136.4, 86.2, -280.)], 2.6, 'Chutes, platform rail', 'night'); S.line([(62., 86.2, -280.), (136., 86.2, -280.)], 2.6, 'Chutes, platform rail', 'night')


def grotto(S):      # LoC 2022654030 (night): the Blue Grotto's front blazed: crest, cornice, shoulders and a broad band round the arch. Rows and spacing by eye
    c, n = 22.4, 'Blue Grotto front'; at = lambda s, y, o=.9: (331. + o, y, -323. - s); a_ = np.linspace(0, math.pi, 30)      # noqa: E731
    S.line([at(c - 12.8, 67.2, 1.8), at(c + 12.8, 67.2, 1.8)], 1.1, n, 'night')
    for g in (-1, 1):
        S.line([at(c + g * 2.3 + 1.7 * math.cos(a), 72.3 + 3.4 * math.sin(a), .6) for a in np.linspace(0, 2 * math.pi, 25)], 1.1, n, 'night', last=False)
        S.line([at(c + g * 9.4, 63.)] + [at(c + g * (9. + 7.6 * (1 - math.sin(q))), 53.8 + 8.2 * (1 - math.cos(q))) for q in np.linspace(math.pi / 2, 0, 9)], 1.1, n, 'night')
    for r in (8.4, 9.9): S.line([at(c + r * math.cos(a), 50.3 + r * math.sin(a)) for a in a_], 1.1, n, 'night')


def colorado():      # JWpic-000115: nine on wires in the pediment, a few over the name
    B, p = load('colorado'); S = Day('colorado', ('J115',)); q = -B.PD; w = B.F / 2 - 1.8; k = (B.PA - B.PE) / (B.F / 2)
    for t in np.linspace(-1, 1, 9): S.pt((B.FC + t * w, B.PE + .15 + (1 - abs(t)) * w * k, q - .75), 'pediment')
    S.line([(1.2, B.PE - 1.3, q - .75), (B.F - 1.2, B.PE - 1.3, q - .75)], 3.3, 'over the name')
    return S


def ywca():      # JWpic-000109: large globes hung under the veranda's eave
    B, p = load('ywca'); S = Day('ywca', ('J109', 'SS58')); W, D, X = B.W, B.D, B.PX; q = X - (B.PL - B.CH) - .6
    S.ring([(-q, -X), (W + q, -X), (W + X, -q), (W + X, D + q), (W + q, D + X), (-q, D + X), (-X, D + q), (-X, -q)], -.5, B.PE - .75, 3.8, "veranda's globes", cp=16, d=.65)
    return S


def ncr():      # UO b216 00905 (the later state): under the colonnade's cornice, the small dome's ribs and foot, N C R in bulbs on the flagpole
    B, p = load('ncr'); S = Day('ncr', ('N905', 'N597')); S.line([(*[B.ell(t, 1.65)[0]], B.CR - .85, B.ell(t, 1.65)[1]) for t in np.linspace(1, 179, 60)], 1.7, 'colonnade'); r = B.SR + .3; H = B.ST - B.LT2; o = [math.pi / 8 + k * math.pi / 4 for k in range(8)]
    for k, a in enumerate(o):
        b = 'day' if math.sin(a) < .5 else 'assumed'; S.line([(B.DU + r * math.cos(e) * math.cos(a), B.LT2 + .5 + (H + .3) * math.sin(e), B.VC + r * math.cos(e) * math.sin(a)) for e in np.linspace(.1, 1.2, 10)], 1.25, 'small dome', b)
        P = lambda c: (B.DU + (B.LR + .5) * math.cos(c), B.LT2 + .2, B.VC + (B.LR + .5) * math.sin(c)); S.line([P(a), P(a + math.pi / 4)], 1.6, 'small dome', b, last=False)      # noqa: E731,B023
    G = {'N': [[(0, 0), (0, 1)], [(0, 1), (1, 0)], [(1, 0), (1, 1)]], 'C': [[(1, .78), (1, .85), (.75, 1), (.25, 1), (0, .8), (0, .2), (.25, 0), (.75, 0), (1, .15), (1, .22)]], 'R': [[(0, 0), (0, 1), (.75, 1), (1, .85), (1, .62), (.75, .48), (0, .48)], [(.62, .48), (1, 0)]]}
    w, h, y0 = 3.4, 5.2, 50.
    for i, c in enumerate('NCR'):      # read from the front, so along -u; 12.4 ft over all, sized against the small dome
        for st in G[c]: S.line([(B.DU + 6.2 - i * 4.5 - x * w, y0 + y * h, B.VC - .4) for x, y in st], .72, 'N C R on the flagpole')
    return S


def police_row():      # UO PH037 b216 00865: ridge, hips and under the eave, 1.5 ft apart (measured: 14.5 and 14.8 px to a 128 px bay)
    B, p = load('police_row', 'police-row'); S = Day('police-row', ('U865',)); W, D, o = B.W, B.D, B.OVER; y0, yr = B.EH + .8, B.RH
    S.ring([(0, 0), (W, 0), (W, D), (0, D)], o - .1, B.EH, 1.5, 'eave')
    a, b, c = (D / 2, yr + .4, D / 2), (W * .45, yr + .4, D / 2), (W - D / 2, yr + .4, D / 2); S.line([a, b], 1.5, 'ridge'); S.line([b, c], 1.5, 'ridge', 'assumed', first=False)      # the north part is white on white sky
    for x, r, k in ((-o, a, 'day'), (W + o, c, 'assumed')):
        for z in (-o, D + o): S.line([(x, y0 + .4, z), r], 1.5, 'hips', k, last=False)
    return S


def hanging(P0, P1, OT):
    """Twelve bulbs to a bay, hung under the beam between the brackets (UO PH037 00653, 00652)."""
    return [(u, OT - .45, .3) for u in np.linspace(P0 + .55 + 1.2, P1 - .55 - 1.2, 12)]


def beef_trail():      # in the Trail model's frame, set in as fronts_west2.beef() does
    B, p = load('roast_beef', 'roast-beef'); S = Day('roast-beef', ('F653',))
    for a, b in zip(B.POSTS, B.POSTS[1:]):
        for x, y, z in hanging(a, b, B.OT): S.pt((x * 50.9 / 51.3 - .4, y + 30.2, z + .7), 'roast beef stand')
    chutes(S); grotto(S)
    return S


def press():      # UW AWC2782: under the eave on the court side, 2.1 ft apart; the backs are not shown and stay dark
    B, p = load('entrance'); S = Day('entrance', ('JW122',)); o = 1.4
    for (x0, z0), (x1, z1), c in (((-129.4, 125.3), (-54.6, 125.3), (-84.25, 133.1)), ((-54.6, 125.3), (-54.6, 108.), (-46.85, 116.65)), ((-54.6, 108.), (-39.1, 108.), (-46.85, 116.65))):
        y = B.Y(*c) + 12 - .4 * o - .45; S.line([(x0 - (o if x0 == x1 or x0 == -54.6 else 0), y, z0 - o), (x1 - (o if x1 == -54.6 else -o), y, z1 - o)], 2.1, 'press offices', first=x0 != x1)
    # Administration Restaurant (PDX A2004-002.768): 30 bulbs under the front's cornice, eight 2 ft apart down each inner pier
    W, y0, LT = B.Wall, B.REST_BASE, 23.; P1, P2, P3, P4, P5 = (-263.7, 63.6), (-218.5, 42.6), (-203.4, 42.8), (-203.8, 113.), (-263.3, 113.); q = 'Administration Restaurant'
    for w, k, piers in ((W(P2, P1, (-.42, -.91)), 'day', 1), (W(P1, P5, (-1, 0)), 'assumed', 1), (W(P3, P2, (.013, -1)), 'assumed', 0), (W(P4, P3, (1, .006)), 'assumed', 0)):
        S.line([w.P(0, y0 + LT - .25, 1.35), w.P(w.len, y0 + LT - .25, 1.35)], 1.66, q + ' cornice', k)
        for i in (1, 2, 3) if piers else ():
            for j in range(8): S.pt(w.P(i * w.len / 4, y0 + 20.6 - 1.97 * j, 1.5), q + ' piers', k)
    return S


def peninsular():      # b216 00484: a bulb on a drop cord in each bay of the veranda; the eave's bulbs are in the model
    sys.modules.pop('plan', None); old = sys.path[:]; sys.path[:0] = [str(LC / 'peninsula-model/scripts'), str(LC / 'building-kit'), str(LC / 'scripts')]
    try: R = importlib.import_module('restaurant'); import plan as P
    finally: sys.path[:] = old; sys.modules.pop('plan', None)
    pl = json.loads((LC / 'peninsula-model/out/placement.json').read_text()); S = Day.__new__(Day); S.rows = []; S.z0 = 0; FR = 24.4 + R.G; y = R.EV - .5 - 4.3
    def at(x, z, b): e, n = P.rs(.35 + x, .35 - z); S.pt((e - pl['origin_e'], FR + y - pl['grade_ft'], pl['origin_n'] - n), 'veranda drop bulbs', b, 16, .35)
    for i in range(9): at((i + .5) * R.B, R.RZ1 / 2, 'day'); at((i + .5) * R.B, (R.RZ0 - R.LZ) / 2, 'assumed')
    for j in range(1, 4): at(R.RX0 / 2, -(j + .5) * R.SB, 'day')
    return S


def lake_wall():      # LoC 2022653978 (night): one unbroken line near the foot of the tall wall in the lake, with its reflection. Too close together to count: 2.5 ft by eye
    b, _ = load('lake_wall', 'lake-wall'); S = Day.__new__(Day); S.rows = []; S.z0 = 0
    S.line([b.at(0, b.BULB, .6), b.at(b.LIT, b.BULB, .6)], 2.5, 'foot of the lake wall', 'night'); return S


def thurman_gate():      # LoC 2022653978 (night): under the eaves of the two gate booths and the frame entrance by the Museum of Art; about 2 ft apart where two bulbs show
    b, p = load('fine_arts', 'fine-arts'); S = Day.__new__(Day); S.rows = []; S.z0 = 0; P = lambda *q: np.array(p.to_plan(*q))      # noqa: E731
    w = [P(7636176.1, 689076.8), P(7636201.1, 689094.5), P(7636205.7, 689086.4), P(7636181.5, 689069.3)]; k = [P(7636190., 689059.2), P(7636195.1, 689051.7), P(7636203., 689057.1), P(7636197.9, 689064.6)]
    FT_ = max(b.ground(*q) for q in w) + .6; d = lambda a, c: float(np.linalg.norm(np.subtract(a, c)))      # noqa: E731
    def eave(c, ud, hl, hw, y, ov, part, basis=('night',) * 4):      # the same rectangle as build_fine_arts.hiproof
        ud = np.array(ud, float) / np.linalg.norm(ud); vd = np.array([-ud[1], ud[0]]); L, W = hl + ov, hw + ov; q = [np.array(c) + ud * s * L + vd * t * W for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for i in range(4): S.line([(q[i][0], y - .3, q[i][1]), (q[(i + 1) % 4][0], y - .3, q[(i + 1) % 4][1])], 2., part, basis[i], last=False)
    eave(sum(w) / 4, w[1] - w[0], d(w[0], w[1]) / 2, d(w[0], w[3]) / 2, FT_ + 9., 1.5, 'gate porch building eave')
    eave(sum(k) / 4, k[1] - k[0], d(k[0], k[1]) / 2, d(k[0], k[3]) / 2, FT_ + 8.5, 1.5, 'gate ticket booth eave')
    y = b.FL + 9.5 - .3; n = 'frame entrance eave'      # 381, along its two roofs' edges on the west and south; the north side is not seen
    S.line([(-.3, y, 171.5), (-.3, y, 138.5), (-7., y, 138.5), (-7., y, 127.)], 2., n, 'night'); S.line([(-7., y, 127.), (10.2, y, 127.)], 2., n, 'assumed', first=False)
    return S


def american_inn():
    """UO PH037 b228 00052 and 00054, b216 00930 (day, unlit): bulbs standing on the pavilions' hips (about 2.1 ft apart), drops under their eaves (3.7) and under
    the range cornice (1.7) and portico cornices (1.6), under the gables' rakes and foot (3.9), sockets up the pavilions' corners above the veranda (1.3). The veranda's
    edge shows no bulbs by day but a bright line at night (UW AWC2841, the lit building at its left edge, taken as the Inn): 2 ft by eye. West side and back assumed."""
    from shapely.geometry import box
    from shapely.ops import unary_union
    B, p = load('american_inn', 'american-inn'); S = Day('american-inn', ('B930', 'B053')); parts = {f: g for f, _, _, g in p.user_parts()}; main = parts[60]; por = {f: parts[f] for f in (62, 64, 66)}
    PV = []
    for q in p.PAV.values(): r = B.rect_of(q); b = box(r[0], r[2], r[1], r[3]).intersection(main.buffer(2., join_style=2)).bounds; PV.append((b[0], b[2], b[1], b[3]))
    pav = unary_union([box(u0, v0, u1, v1) for u0, u1, v0, v1 in PV]); day = lambda q, n: 'day' if S.seen(q, n) and not (q[0] < -100 and q[1] > 100) else 'assumed'      # noqa: E731
    mu = main.bounds; mid = ((mu[0] + mu[2]) / 2, (mu[1] + mu[3]) / 2)
    for u0, u1, v0, v1 in PV:
        e = [(u0 - 4, v0 - 4), (u1 + 4, v0 - 4), (u1 + 4, v1 + 4), (u0 - 4, v1 + 4)]; hu, hv = (u1 - u0) / 2 + 4, (v1 - v0) / 2 + 4; r = min(hu, hv); cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
        k = len(S.rows); S.ring(e, .1, B.EP - 1.5, 3.7, 'pavilion eaves'); S.rows[k:] = [(*q[:5], 'assumed', q[6]) if cu < -100 and cv > 100 else q for q in S.rows[k:]]
        for a, b in e:
            su, sv = (1 if a > cu else -1), (1 if b > cv else -1); t = (cu + su * (hu - r), cv + sv * (hv - r)); S.line([(a, B.EP + .4, b), (t[0], B.HA + .4, t[1])], 2.1, 'pavilion hips', day((a, b), (su, 0) if S.seen((a, b), (su, 0)) else (0, sv)))
        if hu != hv: S.line([(cu - max(hu - r, 0), B.HA + .4, cv - max(hv - r, 0)), (cu + max(hu - r, 0), B.HA + .4, cv + max(hv - r, 0))], 2.1, 'pavilion hips', 'assumed', first=False, last=False)
        ou, ov = (1 if cu > mid[0] else -1), (1 if cv > mid[1] else -1)
        for a in (u0, u1):
            for b in (v0, v1):
                su, sv = (1 if a > cu else -1), (1 if b > cv else -1)
                if su != ou and sv != ov: continue      # this corner stands inside the block
                q = (a + su * 1.6, b) if sv == ov else (a, b + sv * 1.6); n = (0, ov) if sv == ov else (ou, 0); S.line([(q[0], B.VRAIL + .5, q[1]), (q[0], B.EP - 2, q[1])], 1.3, 'pavilion corners', day((a, b), n))
    bays = []
    for g in por.values():
        segs = list(B.edges(g, skip=main)); a, b, n = max(segs, key=lambda s: math.dist(s[0], s[1])); L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        sw = min((x - a[0]) * n[0] + (y - a[1]) * n[1] for x, y in max(getattr(g, 'geoms', [g]), key=lambda q: q.area).exterior.coords); top = B.ER + B.BAYUP; ap = top + B.PITCH * L / 2
        P = lambda s_, t_, y: (a[0] + d[0] * s_ + n[0] * (sw + t_), y, a[1] + d[1] * s_ + n[1] * (sw + t_)); w = day(P(L / 2, 0, 0)[::2], n)      # noqa: E731
        S.line([P(-1.5, 1.5, top - .4), P(L / 2, 1.5, ap - .4), P(L + 1.5, 1.5, top - .4)], 3.9, 'gable rakes', w); S.line([P(-1, 1.2, top - 2.2), P(L + 1, 1.2, top - 2.2)], 3.9, 'gable foot', w)
        for a2, b2, n2 in segs: S.line([(a2[0] + n2[0] * 1.2, B.PC + 2.9, a2[1] + n2[1] * 1.2), (b2[0] + n2[0] * 1.2, B.PC + 2.9, b2[1] + n2[1] * 1.2)], 1.6, 'portico cornices', day(a2, n2), last=False)
        bays.append(box(*(min(P(0, -3, 0)[0], P(L, 3, 0)[0]), min(P(0, -3, 0)[2], P(L, 3, 0)[2]), max(P(0, -3, 0)[0], P(L, 3, 0)[0]), max(P(0, -3, 0)[2], P(L, 3, 0)[2]))))
    from shapely.geometry import Point
    hide = unary_union([pav.buffer(5., join_style=2), *bays]); S.ring(list(max(getattr(main, 'geoms', [main]), key=lambda q: q.area).exterior.coords), 1.2, B.ER - 2.1, 1.7, 'range cornice', lambda x, z: hide.contains(Point(x, z)))
    body = unary_union([main, *por.values()])
    for f in (61, 63, 65, 67):
        for a, b, n in B.edges(parts[f], skip=body): S.line([(a[0] + n[0] * .2, B.VR - .2, a[1] + n[1] * .2), (b[0] + n[0] * .2, B.VR - .2, b[1] + n[1] * .2)], 2., 'veranda edge', 'night' if n[1] < -.9 else 'assumed', last=False)
    return S


def california():
    """UO PH037 b228 00878 (day): no outline bulbs anywhere on the front; one shaded lamp on a chain before each of the three entrance arches, placed at the lamps the model has. Size by eye. One more at each side door: north in JWpic-000116, west in AWC2815, south assumed (author)."""
    B, p = load('california'); S = Day('california', ('JW116',)); w = B.Wall((B.ENTRY[0], B.FRONT_Z), (B.ENTRY[1], B.FRONT_Z), (0, -1))
    for c, _ in B.DOORS: S.pt(w.P(c, B.LAMP[2] - .3, B.LAMP[3]), 'doorway lamps', 'day', 16, .8)
    for w, c, at in B.side_doors(): S.pt(w.P(c, at[2] - .3, at[3]), 'doorway lamps', 'day', 16, .8)
    return S


BUILDINGS = {'police-row-model': police_row, 'lake-wall-model': lake_wall, 'fine-arts-model': thurman_gate, 'trail-model': beef_trail, 'entrance-model': press, 'peninsula-model': peninsular,
             'manufactures-model': manufactures, 'machinery-model': machinery, 'mining-model': mining, 'oriental-model': oriental, 'auditorium-model': auditorium, 'oregon-model': oregon, 'massachusetts-model': massachusetts,
             'missouri-model': missouri, 'newyork-model': newyork, 'colorado-model': colorado, 'idaho-model': idaho, 'washington-model': washington, 'ywca-model': ywca, 'ncr-model': ncr, 'american-inn-model': american_inn, 'california-model': california}


def sweep():
    for folder, f in BUILDINGS.items(): yield folder, [((x * FT, y * FT, z * FT), *r) for x, y, z, *r in f().rows]

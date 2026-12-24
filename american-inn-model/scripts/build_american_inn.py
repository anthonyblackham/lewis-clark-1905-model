"""Parametric model of the American Inn (expo feature 328, ground plan no. 39), fair-time state, first draft.

Plan: the author's own trace in qgis/expo-model.gpkg layer sanborn_structures, fids 60-75 (scripts/plan.py user_parts):
a three-storey main block with three light wells, four corner pavilions (from the Sanborn, plan.PAV), a pedimented
bay over each two-storey porch; one-storey verandahs on the front, east and back (none on the west, water side); two-storey
porches at the front, east and back centres; the dining room with two skylights, the kitchen, laundry and boiler
house, the lobby stair block and the L at the head of the east well.
Heights: a joint camera match of UO PH037 b216_00930 and b216_00053 (both: the east
side), MCL JWpic-000155 and 000171, data/fitted_dims.json, measured up from the verandah floor; the floor is put FL ft above the walk.

Frame (feet): x = plan u (east along the lake front), y up from the walk, z = plan v (south, toward the hill).
Writes ../out/american_inn.glb and ../out/placement.json. GLB in metres, origin = plan (0, 0) at the walk.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, newell, write_glb  # noqa: E402
import plan  # noqa: E402

# 2026-12-23: 00053 and 00930 show the EAST side, across the lagoon and from the field, not the lake front (its width in bollards, the deck's corner and the
# Esplanade at the right end). Every height was refitted with them on that side, together with MCL JWpic-000155 (data/photo_points.json), which reads finest;
# where the fit and that photo differ by a foot or two the value here is between them.
FL = 9.3                     # verandah floor above the walk (JWpic-000155: 30.3 ft; JWpic-000168 agrees)
DECK = 5.0                   # the deck along the east side, above the walk (lakefront-model/scripts/forecourt.py)
GRADE = 21.0                 # the Esplanade walk along the lake front, ft: the Sanborn's circled 21 (lakefront-model)
SKIRT = -4.5                 # skirting down to the low ground under the building (fair ground 16.5)
VR = FL + 14.2               # verandah roof's underside (its edge reads 15.4 to 15.6 at the top)
VRAIL = FL + 18.7            # top of the verandah-roof railing
ER = FL + 39.0               # range cornice (fit 38.6; JWpic-000155 39.4 to 40.2 at the top of it)
EP = FL + 42.5            # pavilion cornice
HA = FL + 58.6            # pavilion hip apex
PC = FL + 24.3            # porch columns to the top of the capitals
ROWS = [(FL + 2.0, FL + 11.0), (FL + 18.3, FL + 24.8), (FL + 27.7, FL + 34.7)]   # window sill/head per storey
STOREY = {1: 16.0, 1.5: 22.0}
BAYUP = 4.9                  # bays over the porches: wall top above the range cornice (fit 43.7 above the floor)
BAYD = 24.0                  # their depth back into the block
PITCH = 0.31                 # pediment rise per ft of half-width (00053, 000155)

MATS = {
    'wall':   ([0.80, 0.76, 0.66, 1], 0.9),     # buff siding
    'trim':   ([0.95, 0.94, 0.90, 1], 0.8),
    'roof':   ([0.30, 0.29, 0.28, 1], 0.9),
    'shingle': ([0.42, 0.36, 0.32, 1], 0.9),
    'glass':  ([0.12, 0.13, 0.14, 1], 0.3),
    'skirt':  ([0.35, 0.31, 0.26, 1], 1.0),
    'floor':  ([0.55, 0.50, 0.42, 1], 0.9),
    'sky':    ([0.55, 0.62, 0.66, 1], 0.3),
    'brick':  ([0.45, 0.25, 0.20, 1], 0.9),
    'pole':   ([0.95, 0.95, 0.93, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
}


def face(m, mat, pts, out, two=False):
    q = [tuple(map(float, p)) for p in pts]
    if np.dot(newell(np.array(q)), out) < 0:
        q = q[::-1]
    m.poly(mat, q, two_sided=two)


def flat(m, mat, g, y, up=True):
    """A horizontal face over a (multi)polygon with holes, by constrained triangulation."""
    for p in getattr(g, 'geoms', [g]):
        for t in shapely.constrained_delaunay_triangles(p).geoms:
            c = list(t.exterior.coords)[:3]
            face(m, mat, [(u, y, v) for u, v in c], (0, 1 if up else -1, 0))


def rings(g):
    for p in getattr(g, 'geoms', [g]):
        p = shapely.geometry.polygon.orient(p, 1.0)       # exterior CCW, holes CW (in u, v)
        yield p.exterior
        yield from p.interiors


def walls(m, mat, g, y0, y1):
    """Vertical faces round every ring of g; outward = right of the (u, v) ring direction for CCW exteriors."""
    for r in rings(g):
        c = list(r.coords)
        for (u0, v0), (u1, v1) in zip(c[:-1], c[1:]):
            if math.hypot(u1 - u0, v1 - v0) < 0.05:
                continue
            n = (v1 - v0, 0, -(u1 - u0))      # (u,v) CCW ring: outward normal is (dv, -du) -> in (x, z) frame
            face(m, mat, [(u0, y0, v0), (u1, y0, v1), (u1, y1, v1), (u0, y1, v0)], n)


def edges(g, skip=None, minlen=0.5):
    """Ring segments of g, with their outward normal, leaving out those lying along `skip`."""
    for r in rings(g):
        c = list(r.coords)
        for a, b in zip(c[:-1], c[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < minlen:
                continue
            if skip is not None and LineString([a, b]).difference(skip.buffer(1.5)).length < 0.3 * L:
                continue
            yield a, b, ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)


def windows(m, g, rows, step=11.0, w=4.0, skip=None):
    for (a, b, n) in edges(g, skip, minlen=8):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); k = int((L - 6) // step)
        if k < 1:
            continue
        d = (b[0] - a[0]) / L, (b[1] - a[1]) / L; s0 = (L - (k - 1) * step) / 2
        for i in range(k):
            s = s0 + i * step
            cu, cv = a[0] + d[0] * s + n[0] * 0.15, a[1] + d[1] * s + n[1] * 0.15
            for y0, y1 in rows:
                p = [(cu - d[0] * w / 2, y0, cv - d[1] * w / 2), (cu + d[0] * w / 2, y0, cv + d[1] * w / 2),
                     (cu + d[0] * w / 2, y1, cv + d[1] * w / 2), (cu - d[0] * w / 2, y1, cv - d[1] * w / 2)]
                face(m, 'glass', p, (n[0], 0, n[1]))
                face(m, 'trim', [(x + n[0] * 0.05, y0 - 0.6, z + n[1] * 0.05) for x, _, z in p[:2]] +
                     [(x + n[0] * 0.05, y0, z + n[1] * 0.05) for x, _, z in p[1::-1]], (n[0], 0, n[1]))


def slab(m, mat, g, y0, y1):
    flat(m, mat, g, y1); flat(m, mat, g, y0, up=False); walls(m, mat, g, y0, y1)


def hip(m, rect, y0, top, ov=3.5, mat='shingle', eave_mat='trim', deck=None):
    """Hip roof on an axis-aligned rectangle (u0,u1,v0,v1), overhang ov, apex/ridge at `top`;
    deck = the inset (ft) at which the slopes stop at a flat deck instead."""
    u0, u1, v0, v1 = rect
    u0, u1, v0, v1 = u0 - ov, u1 + ov, v0 - ov, v1 + ov
    hu, hv = (u1 - u0) / 2, (v1 - v0) / 2; r = min(hu, hv) if deck is None else deck
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
    iu0, iu1, iv0, iv1 = u0 + r, u1 - r, v0 + r, v1 - r
    if iu0 > iu1: iu0 = iu1 = cu
    if iv0 > iv1: iv0 = iv1 = cv
    E = [(u0, y0, v0), (u1, y0, v0), (u1, y0, v1), (u0, y0, v1)]
    T = [(iu0, top, iv0), (iu1, top, iv0), (iu1, top, iv1), (iu0, top, iv1)]
    for i, n in enumerate([(0, 1, -1), (1, 1, 0), (0, 1, 1), (-1, 1, 0)]):
        j = (i + 1) % 4
        q = [E[i], E[j], T[j], T[i]]
        q = [p for k, p in enumerate(q) if k < 2 or p != q[k - 1]]
        if len({tuple(p) for p in q}) >= 3:
            face(m, mat, list(dict.fromkeys(q)), n, two=True)
    if iu1 > iu0 and iv1 > iv0:
        face(m, mat, T, (0, 1, 0))
    m.box(eave_mat, u0, u1, y0 - 1.2, y0, v0, v0 + 0.4); m.box(eave_mat, u0, u1, y0 - 1.2, y0, v1 - 0.4, v1)
    m.box(eave_mat, u0, u0 + 0.4, y0 - 1.2, y0, v0, v1); m.box(eave_mat, u1 - 0.4, u1, y0 - 1.2, y0, v0, v1)
    return (iu0, iu1, iv0, iv1)


def rect_of(p):
    u = [a for a, _ in p]; v = [b for _, b in p]
    return (min(u), max(u), min(v), max(v))


def rail(m, a, b, y0, y1, step=5.0):
    """A lattice-ish railing: top and bottom rails with posts."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a)
    if L < 0.5:
        return
    d = (b - a) / L; n = np.array([-d[1], d[0]]) * 0.25
    for yy in (y0 + 0.3, y1):
        face(m, 'trim', [(a[0], yy - 0.5, a[1]), (b[0], yy - 0.5, b[1]), (b[0], yy, b[1]), (a[0], yy, a[1])],
             (n[0], 0, n[1]), two=True)
    for i in range(int(L // step) + 1):
        c = a + d * min(i * step, L)
        m.box('trim', c[0] - 0.25, c[0] + 0.25, y0, y1, c[1] - 0.25, c[1] + 0.25)
        if i * step < L:                                   # the X between posts
            e = a + d * min((i + 1) * step, L)
            for (p0, p1) in (((c, y0 + 0.4), (e, y1 - 0.5)), ((c, y1 - 0.5), (e, y0 + 0.4))):
                face(m, 'trim', [(p0[0][0], p0[1], p0[0][1]), (p1[0][0], p1[1], p1[0][1]),
                                 (p1[0][0], p1[1] + 0.35, p1[0][1]), (p0[0][0], p0[1] + 0.35, p0[0][1])],
                     (n[0], 0, n[1]), two=True)


def balustrade(m, a, b, y0, y1, step=0.9):
    """A turned balustrade: plinth, handrail, square balusters, a pedestal every 10 ft."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a)
    if L < 0.5:
        return
    d = (b - a) / L; n = np.array([-d[1], d[0]])
    def bar(p0, p1, ya, yb, hw):
        c = [p0 - n * hw, p1 - n * hw, p1 + n * hw, p0 + n * hw]
        u = [p[0] for p in c]; v = [p[1] for p in c]
        if abs(d[0]) > 0.99 or abs(d[1]) > 0.99:
            m.box('trim', min(u), max(u), ya, yb, min(v), max(v))
        else:
            for yy in (ya, yb):
                face(m, 'trim', [(p[0], yy, p[1]) for p in c], (0, 1 if yy == yb else -1, 0))
            for i in range(4):
                p, q = c[i], c[(i + 1) % 4]; nn = (q[1] - p[1], -(q[0] - p[0]))
                face(m, 'trim', [(p[0], ya, p[1]), (q[0], ya, q[1]), (q[0], yb, q[1]), (p[0], yb, p[1])], (nn[0], 0, nn[1]))
    bar(a, b, y0, y0 + 0.5, 0.45); bar(a, b, y1 - 0.5, y1, 0.5)
    k = max(1, int(L / step))
    for i in range(1, k):
        c = a + d * L * i / k
        bar(c - d * 0.17, c + d * 0.17, y0 + 0.5, y1 - 0.5, 0.17)
    for i in range(int(L // 10) + 1):
        c = a + d * min(i * 10.0, L)
        bar(c - d * 0.6, c + d * 0.6, y0, y1 + 0.3, 0.6)


def column(m, u, v, y0, y1, r=1.2):
    m.cyl('trim', (u, y0 + 1.0, v), (u, y1 - 1.2, v), r, seg=12, cap=None)
    m.box('trim', u - r - 0.4, u + r + 0.4, y0, y0 + 1.0, v - r - 0.4, v + r + 0.4)
    m.box('trim', u - r - 0.5, u + r + 0.5, y1 - 1.2, y1, v - r - 0.5, v + r + 0.5)


def flag(m, u, v, y, h=18.0):
    m.cyl('pole', (u, y, v), (u, y + h, v), 0.2, seg=6, cap=None)
    m.box('flag', u, u + 7.0, y + h - 4.5, y + h, v - 0.05, v + 0.05)


def build():
    m = Mesh(MATS)
    parts = {fid: (st, note, g) for fid, st, note, g in plan.user_parts()}
    main = parts[60][2]
    porches = {f: parts[f][2] for f in (62, 64, 66)}
    verandahs = {f: parts[f][2] for f in (61, 63, 65, 67)}
    lows = {f: parts[f] for f in (68, 69, 70, 71, 72, 75, 76)}
    skylights = [parts[f][2] for f in (73, 74)]

    # ---- the main block: skirting, walls, flat low roof, windows on every face
    walls(m, 'skirt', main, SKIRT, FL)
    walls(m, 'wall', main, FL, ER)
    flat(m, 'roof', main, ER + 0.6)
    flat(m, 'roof', main, ER, up=False)
    for r in rings(main):                                       # the cornice band
        c = list(r.coords)
        for a, b in zip(c[:-1], c[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.5:
                continue
            n = ((b[1] - a[1]) / L, -(b[0] - a[0]) / L)
            face(m, 'trim', [(a[0] + n[0], ER - 1.8, a[1] + n[1]), (b[0] + n[0], ER - 1.8, b[1] + n[1]),
                             (b[0] + n[0], ER + 0.6, b[1] + n[1]), (a[0] + n[0], ER + 0.6, a[1] + n[1])], (n[0], 0, n[1]))
    lowfoot = unary_union([g for _, _, g in lows.values()])
    windows(m, main, ROWS, skip=lowfoot)

    # ---- corner pavilions: raised to EP with a hip roof to HA; a flag on each
    for k, p in plan.PAV.items():
        r = rect_of(p)
        g = box(r[0], r[2], r[1], r[3]).intersection(main.buffer(2.0, join_style=2))
        rr = g.bounds; r = (rr[0], rr[2], rr[1], rr[3])
        walls(m, 'wall', box(r[0], r[2], r[1], r[3]), ER, EP)
        for a2, b2, n2 in edges(box(r[0], r[2], r[1], r[3])):    # the plain frieze under the eaves
            q0, q1 = [(c_[0] + n2[0] * .4, c_[1] + n2[1] * .4) for c_ in (a2, b2)]
            face(m, 'trim', [(q0[0], EP - 4.0, q0[1]), (q1[0], EP - 4.0, q1[1]), (q1[0], EP, q1[1]), (q0[0], EP, q0[1])], (n2[0], 0, n2[1]))
        for cu in (r[0], r[1]):                                 # corner pilasters
            for cv in (r[2], r[3]):
                m.box('trim', cu - 1.3, cu + 1.3, FL, EP, cv - 1.3, cv + 1.3)
        hip(m, r, EP, HA, ov=4.0)
        flag(m, (r[0] + r[1]) / 2, (r[2] + r[3]) / 2, HA - 0.5, h=16.0)

    # ---- the railing straight on the cornice of the lake-front, east and back ranges, between the pavilions and the bays (00053, 00930, 000155)
    pf, pe, pb = porches[66].bounds, porches[64].bounds, porches[62].bounds
    for a, b in (((-166., -141.5), (pf[0], -141.5)), ((pf[2], -141.5), (161., -141.5)), ((211.8, -98.), (211.8, pe[1])), ((211.8, pe[3]), (211.8, 123.)),
                 ((-166., 164.5), (pb[0], 164.5)), ((pb[2], 164.5), (160., 164.5))):
        rail(m, a, b, ER + 0.6, ER + 4.3, step=8.0)

    # ---- a pedimented bay over each two-storey porch (author, 2026-12-18, from 00930): set back on the main wall
    # behind the porch, the porch's own width; its wall rises BAYUP above the range cornice, with corner pilasters
    # and a low pediment (pitch from 00053) whose roof runs back BAYD into the block. No raised centre block.
    for f, g in porches.items():
        segs = list(edges(g, skip=main))
        a, b, n = max(segs, key=lambda s: math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        ext = shapely.geometry.polygon.orient(max(getattr(g, 'geoms', [g]), key=lambda q: q.area), 1.0).exterior.coords
        sw = min((x - a[0]) * n[0] + (y - a[1]) * n[1] for x, y in ext)      # the wall line, behind the porch
        P = lambda s_, t_, y: (a[0] + d[0] * s_ + n[0] * (sw + t_), y, a[1] + d[1] * s_ + n[1] * (sw + t_))
        top = ER + BAYUP; ap = top + PITCH * L / 2
        for (s0, s1, t0, t1, nn) in ((0, L, 0, 0, n), (0, 0, -BAYD, 0, (-d[0], -d[1])), (L, L, -BAYD, 0, d)):
            face(m, 'wall', [P(s0, t0, ER), P(s1, t1, ER), P(s1, t1, top), P(s0, t0, top)], (nn[0], 0, nn[1]))
        face(m, 'trim', [P(-1.0, 0.8, top - 2.0), P(L + 1.0, 0.8, top - 2.0), P(L + 1.0, 0.8, top), P(-1.0, 0.8, top)], (n[0], 0, n[1]))
        face(m, 'trim', [P(-1.5, 1.2, top), P(L + 1.5, 1.2, top), P(L / 2, 1.2, ap)], (n[0], 0, n[1]), two=True)
        face(m, 'trim', [P(0, -BAYD, top), P(L, -BAYD, top), P(L / 2, -BAYD, ap)], (-n[0], 0, -n[1]), two=True)
        for sgn, s_e in ((-1, -1.5), (1, L + 1.5)):                       # the two roof planes, ridge front to back
            face(m, 'shingle', [P(s_e, 1.2, top), P(s_e, -BAYD - 1.0, top), P(L / 2, -BAYD - 1.0, ap), P(L / 2, 1.2, ap)],
                 (sgn * d[0], 1, sgn * d[1]), two=True)
        for s_ in (0.0, L):                                               # corner pilasters
            x, _, z = P(s_, 0.6, 0)
            m.box('trim', x - 1.3, x + 1.3, FL, top, z - 1.3, z + 1.3)
        x, _, z = P(L / 2, 1.2, 0); flag(m, x, z, ap, h=20.0)          # a flag on each bay (author)

    # ---- one-storey verandahs: floor, posts round the outside, flat roof with a railed deck on top
    body = unary_union([main] + list(porches.values()))
    for f, g in verandahs.items():
        slab(m, 'floor', g, FL - 0.8, FL)
        walls(m, 'skirt', g, SKIRT, FL - 0.8)
        slab(m, 'roof', g, VR, VR + 1.2)
        for a, b, n in edges(g, skip=body):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); k = max(1, round(L / 11.0))
            for i in range(k + 1):
                u = a[0] + (b[0] - a[0]) * i / k - n[0] * 1.0; v = a[1] + (b[1] - a[1]) * i / k - n[1] * 1.0
                m.box('trim', u - 0.4, u + 0.4, FL, VR, v - 0.4, v + 0.4)
            rail(m, (a[0] - n[0] * 0.5, a[1] - n[1] * 0.5), (b[0] - n[0] * 0.5, b[1] - n[1] * 0.5), VR + 1.2, VRAIL)
            face(m, 'trim', [(a[0], VR - 1.5, a[1]), (b[0], VR - 1.5, b[1]), (b[0], VR + 1.2, b[1]), (a[0], VR + 1.2, a[1])],
                 (n[0], 0, n[1]))

    # ---- two-storey porches, all three alike (author, from 00930): four tall columns on the outer face from the floor
    # to an entablature lettered AMERICAN INN; the verandah-roof deck runs through between the columns with a turned
    # balustrade; a balustraded deck on the portico roof; square responds at the wall; a wide flight of steps
    for f, g in porches.items():
        slab(m, 'floor', g, FL - 0.8, FL)
        walls(m, 'skirt', g, SKIRT, FL - 0.8)
        slab(m, 'floor', g, VR, VR + 1.2)
        segs = list(edges(g, skip=main))
        a, b, n = max(segs, key=lambda s: math.hypot(s[1][0] - s[0][0], s[1][1] - s[0][1]))
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i in range(4):
            t = 0.04 + 0.92 * i / 3
            column(m, a[0] + (b[0] - a[0]) * t - n[0] * 1.8, a[1] + (b[1] - a[1]) * t - n[1] * 1.8, FL, PC, r=1.35)
        for s0 in (a, b):                                       # responds where the sides meet the wall
            for a2, b2, n2 in segs:
                for q in (a2, b2):
                    if math.hypot(q[0] - s0[0], q[1] - s0[1]) > 1.0 and LineString([q, q]).distance(main) < 2.0:
                        m.box('trim', q[0] - 1.2, q[0] + 1.2, FL, PC, q[1] - 1.2, q[1] + 1.2)
        for a2, b2, n2 in segs:                                 # entablature: architrave + frieze, cornice
            p0 = (a2[0] + n2[0] * 0.3, a2[1] + n2[1] * 0.3); p1 = (b2[0] + n2[0] * 0.3, b2[1] + n2[1] * 0.3)
            face(m, 'trim', [(p0[0], PC, p0[1]), (p1[0], PC, p1[1]), (p1[0], PC + 3.1, p1[1]), (p0[0], PC + 3.1, p0[1])],
                 (n2[0], 0, n2[1]))
            q0 = (a2[0] + n2[0] * 1.0, a2[1] + n2[1] * 1.0); q1 = (b2[0] + n2[0] * 1.0, b2[1] + n2[1] * 1.0)
            face(m, 'trim', [(q0[0], PC + 3.1, q0[1]), (q1[0], PC + 3.1, q1[1]), (q1[0], PC + 3.8, q1[1]), (q0[0], PC + 3.8, q0[1])],
                 (n2[0], 0, n2[1]))
            for y0, y1 in ((VR + 1.2, VRAIL - 1.0), (PC + 3.8, PC + 7.4)):
                balustrade(m, (a2[0] - n2[0] * 0.6, a2[1] - n2[1] * 0.6), (b2[0] - n2[0] * 0.6, b2[1] - n2[1] * 0.6), y0, y1)
        slab(m, 'roof', g.buffer(0.3, join_style=2), PC + 0.4, PC + 3.8)
        flat(m, 'trim', g, VR, up=False)                       # painted ceilings
        flat(m, 'trim', g, PC + 0.4, up=False)
        y0, nr, tr = (0.0, 14, 0.9) if f == 66 else (DECK, 7, 1.3)      # the flight of steps, full width, up from the walk or the deck
        for k in range(nr):
            w0 = tr * (nr - k); y = y0 + (FL - y0) * (k + 1) / nr
            u0, v0 = a[0] + n[0] * (w0 - tr), a[1] + n[1] * (w0 - tr)
            u1, v1 = b[0] + n[0] * w0, b[1] + n[1] * w0
            m.box('floor', min(u0, u1), max(u0, u1), y0, y, min(v0, v1), max(v0, v1))

    # ---- low buildings in the wells: dining room with skylights, kitchen, laundry and boiler stack, stair block, L
    for f, (st, note, g) in lows.items():
        h = FL + STOREY.get(st, 16.0)
        walls(m, 'skirt', g, SKIRT, FL)
        walls(m, 'wall', g, FL, h)
        flat(m, 'roof', g, h + 0.5); walls(m, 'trim', g, h, h + 0.5)
        windows(m, g, [(FL + 2.5, h - 4.0)], step=9.0, w=3.5, skip=main)
    for g in skylights:
        b = g.bounds
        hip(m, (b[0], b[2], b[1], b[3]), FL + 16.5, FL + 21.0, ov=0.0, mat='sky', eave_mat='trim')
    lb = lows[68][2].centroid                                  # boiler stack (00930: tall stack behind the east side)
    m.cyl('brick', (lb.x, FL, lb.y), (lb.x, FL + 80.0, lb.y), 3.0, seg=12, cap='brick')

    tris, nbytes = write_glb(m, ROOT / 'out' / 'american_inn.glb', 0.0, 'american_inn', 'american-inn-model/build_american_inn.py')
    print('triangles', tris, 'bytes', nbytes)

    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': 'GLB origin = plan (u 0, v 0) at the walk along the lake wall',
            'rotation_ccw_deg': round(rot, 2), 'plan_top_bearing_deg': 348.5,
            'glb_axes': 'GLB +X = plan u (east along the lake front), +Y up, +Z = plan v (south, toward the hill). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'the Esplanade walk, Sanborn 21 (as lakefront-model); fair lake 18.0; verandah floor FL ft above it',
            'heights_ft_above_walk': {'floor': FL, 'verandah_roof': VR, 'range_cornice': ER, 'pavilion_cornice': EP,
                                      'bay_wall_top': ER + BAYUP, 'pavilion_apex': HA, 'porch_columns': PC},
            'plan_source': 'qgis/expo-model.gpkg sanborn_structures fids 60-75 (author trace 2026-12-18) + plan.PAV (corner pavilions); pedimented bays over porches 62/64/66'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    build()

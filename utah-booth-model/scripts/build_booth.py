"""The Utah Literature booth (the "Mormonism" stand), expo feature 105, at the Esplanade's north-east end, fair-time.

One photo, UO PH037 b225 00671, solved for its camera (camera_match.py -> data/fitted_dims.json) on the Sanborn's 12.4 x 12.2 ft
booth. It stands on the Esplanade's planks (21 ft) with the lake on its left and the Utah Building's bank rising on its right,
which fixes how it is turned: BOOK OF MORMON faces south-west down the promenade, MORMONISM south-east to the bank.
Catalogue concession 33: "Utah souvenirs and Mormon church publications", Goddard & [...].

Seen in the photo: battered corner posts on square pedestals, arched braces, matchboard counters with their lettering, the
flared hip roof of shingles lettered UTAH LITERATURE on two sides, the wrapped mast, the boarded wall with a door behind, its short
return on the lake side, the glass case, the postcard rack and the FRATERNAL HALL sign under the eave.
Assumed: the lake side's counter, the outside of the back wall, no lettering on the two roof slopes out of sight, the
mast's top (it leaves the picture at 19 ft) and all colours. The merchandise is only blocked in.

Frame (ft): x, z about the booth's centre, y up from the planks. MORMONISM is the plane x = -A, BOOK OF MORMON z = -A.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere  # noqa: E402
import place  # noqa: E402

D = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
A, P, E, EH, AH, CH, Q, FB = (D[k] for k in ('A', 'P', 'E', 'EH', 'AH', 'CH', 'Q', 'FB'))
CP = A - D['IN']                 # the counters' faces
GRADE = 21.0                     # the Esplanade's deck (Sanborn sheet 1, circled 21)
PT = 7.45                        # the posts' tops, under the plate
MAST = 26.0                      # assumed: 19 ft is the last of it in the photo

MATS = {'white': ([0.93, 0.92, 0.87, 1], 0.85), 'board': ([0.88, 0.87, 0.81, 1], 0.9), 'groove': ([0.74, 0.72, 0.66, 1], 0.9),
        'shingle': ([0.19, 0.17, 0.15, 1], 0.95), 'letter': ([0.10, 0.10, 0.11, 1], 0.8), 'roofletter': ([0.90, 0.89, 0.84, 1], 0.9),
        'glass': ([0.62, 0.70, 0.72, 0.35], 0.1), 'dark': ([0.14, 0.13, 0.13, 1], 0.8), 'ceil': ([0.70, 0.68, 0.61, 1], 0.95),
        'mast': ([0.80, 0.77, 0.68, 1], 0.8), 'cards': ([0.72, 0.68, 0.58, 1], 0.9), 'books': ([0.45, 0.30, 0.22, 1], 0.9),
        'door': ([0.84, 0.82, 0.75, 1], 0.85)}
FONT = FontProperties(family='Arial', weight='bold')


def text_shape(s, w, h):
    """The words as a flat shape, x 0..w to the reader's right, y 0..h."""
    rings = [Polygon(p) for p in TextPath((0, 0), s, size=100, prop=FONT).to_polygons() if len(p) > 3]
    out = Polygon()
    for r in sorted((r.buffer(0) for r in rings), key=lambda r: -r.area):
        out = out.symmetric_difference(r)
    x0, y0, x1, y1 = out.bounds
    return shapely.affinity.scale(shapely.affinity.translate(out, -x0, -y0), w / (x1 - x0), h / (y1 - y0), origin=(0, 0))


def put(m, mat, shape, lift, want):
    """Triangulate a flat shape and carry each corner to 3D with lift(x, y); faces turned toward want."""
    for g in getattr(shape, 'geoms', [shape]):
        if g.geom_type != 'Polygon' or g.area < 1e-5:
            continue
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            p = [lift(*c) for c in list(t.exterior.coords)[:3]]
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
            m.poly(mat, p if np.dot(n, want) > 0 else p[::-1])


def wall_text(m, side, s, a, b, y0, y1):
    """Words painted on a counter: from a to b along it as the reader goes, y0 to y1 up."""
    shp = text_shape(s, abs(b - a), y1 - y0)
    if side == 'M':
        put(m, 'letter', shp, lambda x, y: (-CP - .02, y0 + y, a + x), (-1, 0, 0))
    else:
        put(m, 'letter', shp, lambda x, y: (a - x, y0 + y, -CP - .02), (0, 0, -1))


def roof_y(r):
    """The roof's flared slope: height at distance r out from the mast, square to the eave."""
    return EH + (AH - EH) * (1 - r / E) ** 1.35


def frustum(m, mat, cx, cz, h0, h1, y0, y1):
    """A square battered shaft; h = (west, east, north, south) half-widths either way at each end."""
    a, b = ([(cx - h[0], y, cz - h[2]), (cx + h[1], y, cz - h[2]), (cx + h[1], y, cz + h[3]), (cx - h[0], y, cz + h[3])] for h, y in ((h0, y0), (h1, y1)))
    for i in range(4):
        j = (i + 1) % 4
        m.poly(mat, [a[j], a[i], b[i], b[j]])
    m.poly(mat, b[::-1])


def build():
    m = Mesh(MATS)
    # ---- corner posts: pedestal, battered shaft swelling to its foot (outward and along the counters), square above
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1 = sorted((sx * (A + P), sx * (A - Q))); z0, z1 = sorted((sz * (A + P), sz * (A - Q)))
            m.box('white', x0, x1, 0, .62, z0, z1); m.box('white', x0 + .07, x1 - .07, .62, .72, z0 + .07, z1 - .07)
            cx, cz = sx * (A - .06), sz * (A - .06)
            w = lambda out, inn: ((out if sx < 0 else inn), (out if sx > 0 else inn), (out if sz < 0 else inn), (out if sz > 0 else inn))
            for (y0, o0, i0), (y1, o1, i1) in (((.72, .42, .62), (1.7, .30, .42)), ((1.7, .30, .42), (3.0, .22, .30)), ((3.0, .22, .30), (PT, .18, .26))):
                frustum(m, 'white', cx, cz, w(o0, i0), w(o1, i1), y0, y1)
    # ---- the plate and the arched braces under it, on all four sides
    n = 14; half = A - .3; ys, yc = 7.02, 7.52
    arch = [(half * (2 * k / n - 1), ys + (yc - ys) * math.sqrt(max(0, 1 - (2 * k / n - 1) ** 2))) for k in range(n + 1)]
    for c in (-A + .05, A - .05):
        for (s0, h0), (s1, h1) in zip(arch, arch[1:]):
            for ax in 'xz':
                f = lambda s, y, o: (c + o, y, s) if ax == 'x' else (s, y, c + o)
                for o in (-.11, .11):
                    m.poly('white', [f(s0, h0, o), f(s1, h1, o), f(s1, FB, o), f(s0, FB, o)], two_sided=True)
                m.poly('white', [f(s0, h0, -.11), f(s1, h1, -.11), f(s1, h1, .11), f(s0, h0, .11)], two_sided=True)
    # ---- counters: matchboard, base and shelf; the third (lake) side repeats them
    def counter(ax, sgn, a, b):
        c = sgn * CP
        def bx(mat, s0, s1, y0, y1, o0, o1):
            p, q = sorted((c + sgn * o0, c + sgn * o1))
            m.box(mat, *((p, q, y0, y1, s0, s1) if ax == 'x' else (s0, s1, y0, y1, p, q)))
        bx('board', a, b, 0, CH - .12, -.12, 0)
        bx('white', a, b, 0, D['SK'], 0, .16); bx('white', a, b, D['SK'], D['SK'] + .07, 0, .1)
        bx('white', a, b, CH - .12, CH, -1.7, .14)
        k = int((b - a) / .27)
        for i in range(1, k):
            s = a + (b - a) * i / k
            bx('groove', s - .012, s + .012, D['SK'] + .07, CH - .12, 0, .006)
    lim = A - .55
    counter('x', -1, -lim, lim); counter('z', -1, -lim, lim); counter('x', 1, -lim, 2.4)
    # ---- the back wall with its door, and its short return on the lake side
    m.box('board', -lim, A - .1, 0, 7.6, A - .22, A - .05); m.box('board', A - .22, A - .05, 0, 7.6, 2.4, lim)
    for y in np.arange(.75, 7.5, .75):
        m.box('groove', -lim, A - .22, y - .012, y + .012, A - .232, A - .22); m.box('groove', -lim, A - .1, y - .012, y + .012, A - .05, A - .038)
    for off, o in ((A - .32, A - .22), (A - .05, A + .03)):
        m.box('white', -.95, 2.55, 0, 6.85, off, o); m.box('door', -.7, 2.3, .1, 6.6, off - (.03 if off < A - .1 else 0), o + (.03 if off > A - .1 else 0))
    for y0, y1 in ((.5, 2.2), (2.6, 3.7), (4.1, 5.0), (5.4, 6.2)):
        for x0, x1 in ((-.4, .65), (.95, 2.0)):
            m.box('groove', x0, x1, y0, y1, A - .37, A - .345); m.box('groove', x0, x1, y0, y1, A + .055, A + .07)
    # ---- the roof: courses of shingles on the flared hip, fascia and soffit
    rs = np.linspace(E, 0.0, 23)
    for r0, r1 in zip(rs, rs[1:]):
        y0, y1 = roof_y(r0), roof_y(r1)
        for k in range(4):
            t = lambda p: [(p[0], p[1], p[2]), (-p[2], p[1], p[0]), (-p[0], p[1], -p[2]), (p[2], p[1], -p[0])][k]
            a, b, c, d = t((-r0, y0 + .07, -r0)), t((-r0, y0 + .07, r0)), t((-r1, y1, r1)), t((-r1, y1, -r1))
            m.poly('shingle', [a, b, c, d] if r1 > 0 else [a, b, c], two_sided=True)
            m.poly('shingle', [t((-r0, y0 - .03, -r0)), t((-r0, y0 - .03, r0)), b, a], two_sided=True)
    e = E - .12
    for i, (o0, y0, o1, y1) in enumerate(((e, EH - .02, e, EH - .22), (e, EH - .22, e - .22, EH - .42), (e - .22, EH - .42, e - .22, FB))):
        for k in range(4):
            t = lambda p: [(p[0], p[1], p[2]), (-p[2], p[1], p[0]), (-p[0], p[1], -p[2]), (p[2], p[1], -p[0])][k]
            m.poly('white', [t((-o0, y0, -o0)), t((-o0, y0, o0)), t((-o1, y1, o1)), t((-o1, y1, -o1))], two_sided=True)
    s = e - .22
    m.poly('ceil', [(-s, FB, -s), (s, FB, -s), (s, FB, s), (-s, FB, s)], two_sided=True)
    # the hips' cap boards
    for sx in (-1, 1):
        for sz in (-1, 1):
            for r0, r1 in zip(rs[:-1], rs[1:]):
                m.cyl('shingle', (sx * r0, roof_y(r0) + .05, sz * r0), (sx * r1, roof_y(r1) + .05, sz * r1), .09, seg=5, cap=None)
    # lettering painted on the two slopes the photo shows, following the courses
    def roof_text(word, s0, s1, rlo, rhi):
        shp = text_shape(word, s1 - s0, rlo - rhi)
        for r0, r1 in zip(rs, rs[1:]):
            if r1 >= rlo or r0 <= rhi:
                continue
            band = shp.intersection(box(-1, rlo - r0, s1 - s0 + 1, rlo - r1))
            h = lambda r: roof_y(r0) + .10 + (roof_y(r1) - roof_y(r0) - .07) * (r0 - r) / (r0 - r1)
            put(m, 'roofletter', band, lambda x, y: (-(rlo - y), h(rlo - y), s0 + x), (-.3, 1, 0))
            put(m, 'roofletter', band, lambda x, y: (-(s0 + x), h(rlo - y), -(rlo - y)), (0, 1, -.3))
    roof_text('UTAH', -4.05, 2.9, 6.63, 5.0); roof_text('LITERATURE', -6.9, 5.75, 9.24, 7.6)
    # ---- the mast, wrapped at its foot
    m.cyl('mast', (0, AH - .3, 0), (0, MAST, 0), .17, seg=10, cap='mast'); m.cyl('mast', (0, AH - .3, 0), (0, AH + 1.5, 0), .23, seg=10, cap='mast')
    for y in np.arange(AH + .7, AH + 1.5, .14):
        m.cyl('cards', (0, y, 0), (0, y + .05, 0), .26, seg=10, cap='cards')
    sphere(m, 'mast', (0, MAST + .15, 0), .24, seg=8, rings=5)
    # ---- the lettering on the counters
    wall_text(m, 'M', 'MORMONISM', -4.6, 3.75, 1.85, 2.54)
    wall_text(m, 'M', 'ITS ORIGIN AND HISTORY', -3.55, 1.7, 1.45, 1.71); wall_text(m, 'M', '10¢', 2.4, 2.95, 1.44, 1.72)
    wall_text(m, 'M', 'BY B. H. ROBERTS.', -1.75, .2, 1.14, 1.31)
    wall_text(m, 'B', 'ORIGIN OF AMERICAN INDIANS', 2.15, -3.85, 2.2, 2.42)
    wall_text(m, 'B', 'READ', 3.65, 2.85, 1.45, 1.85); wall_text(m, 'B', 'BOOK', 2.5, .15, 1.32, 2.0)
    wall_text(m, 'B', 'OF', -.1, -.75, 1.62, 1.95); wall_text(m, 'B', 'MORMON', -1.0, -4.75, 1.34, 2.05)
    # ---- the stock, blocked in: the glass case, the display boards, the rack, card strips on the near posts
    z0, z1 = -CP + .1, -CP + 1.55
    m.box('glass', -4.6, 4.3, CH, 3.85, z0, z1)
    for x in (-4.6, -.15, 4.3):
        for z in (z0, z1):
            m.box('dark', x - .03, x + .03, CH, 3.88, z - .03, z + .03)
    for z in (z0, z1):
        m.box('dark', -4.6, 4.3, 3.84, 3.9, z - .03, z + .03)
    rng = np.random.default_rng(3)
    for k in range(16):
        x = -4.3 + k * .53; m.box(('cards', 'books', 'white')[k % 3], x, x + .4, CH, CH + rng.uniform(.05, .3), z0 + .25, z0 + 1.0)
        z = -4.0 + k * .54; m.box(('books', 'white', 'cards')[k % 3], -CP + .2, -CP + 1.0, CH, CH + rng.uniform(.05, .28), z, z + .4)
    for k in range(6):
        for c in range(3):
            m.box('cards', -CP + 1.1 + .22 * c, -CP + 1.28 + .22 * c, CH + .1 + k * .38, CH + .42 + k * .38, 1.0, 1.06)
    m.cyl('dark', (-CP + 1.4, CH, 1.1), (-CP + 1.4, CH + 2.5, 1.1), .04, seg=5, cap='dark')
    for c in range(9):
        for r in range(5):
            x = -4.6 + c * .42 if c < 8 else 3.4
            m.box(('cards', 'dark', 'white')[(c + r) % 3], x, x + .3, 3.2 + r * .72, 3.62 + r * .72, A - .26, A - .24)
    for k in range(8):                                                   # postcards strung down the near post, both faces
        y = 2.2 + k * .42
        m.box('cards', -A - .30, -A - .26, y, y + .34, -A - .2, -A + .35); m.box('cards', -A - .2, -A + .35, y, y + .34, -A - .30, -A - .26)
    # ---- "THIS WAY TO THE FRATERNAL HALL", hung under the west corner of the eave, facing along the promenade
    z0, z1, x = -9.95, -7.5, E - .8
    m.box('letter', x - .05, x + .05, 6.7, FB, z0, z1)
    for w, a, b, y0, y1 in (('THIS WAY', -9.75, -8.6, 7.38, 7.52), ('TO THE', -9.5, -8.8, 7.19, 7.31), ('FRATERNAL HALL', -9.85, -7.6, 6.8, 7.1)):
        put(m, 'roofletter', text_shape(w, b - a, y1 - y0), lambda q, y: (x - .06, y0 + y, a + q), (-1, 0, 0))
    return m


def main():
    m = build()
    tris, nb = write_glb(m, ROOT / 'out' / 'utah_booth.glb', 0.0, 'utah_booth', 'utah-booth-model/build_booth.py')
    _, _, san = place.sanborn(105)
    c = np.array(list(san.exterior.coords)[:-1]); mid = c.mean(axis=0)
    south, east = c[np.argmin(c[:, 1])], c[np.argmax(c[:, 0])]
    rot = math.degrees(math.atan2(*(east - south)[::-1])) + 90            # local (0, -1) (GLB +Z) runs south corner to east corner
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': float(mid[0]), 'origin_n': float(mid[1]),
               'origin_note': "GLB origin = the Sanborn booth's centre on the Esplanade's planks", 'rotation_ccw_deg': round(rot, 2),
               'glb_axes': 'GLB +X = north-west (to the lake), +Y up, +Z = north-east. Metres.',
               'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'grade_ft': GRADE, 'grade_note': "the Esplanade's deck (Sanborn sheet 1, circled 21)",
               'plan_source': 'qgis/expo-model.gpkg buildings feature 105 (June 1905 Sanborn sheet 1); UO PH037 b225 00671'},
              open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    print('triangles', tris, 'bytes', nb, 'rotation', round(rot, 2))


if __name__ == '__main__':
    main()

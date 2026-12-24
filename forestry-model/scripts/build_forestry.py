"""Parametric model of the 1905 Forestry Building (Lewis and Clark Exposition).

Reads ../data/dimensions.csv (every number traced to the catalogue plan, Drawing No. 5 or the
M10009 location plat) and writes ../out/forestry.glb.

Working frame is feet: X across the building (plan left = -X), Y up from finished grade,
Z along the building from the north (plan-top) vestibule face. The GLB is written in metres,
centred on the footprint at grade, long axis along -Z (north = plan top), so placement only needs
one rotation + translation (see place step).
"""
import csv
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
from mesh import FT, Mesh, write_glb  # noqa: E402  (shared with the other fair building models)

# ---------------------------------------------------------------- dimensions
def load_dims():
    d = {}
    with open(ROOT / 'data' / 'dimensions.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            v = r['value_ft']
            try:
                d[r['key']] = float(v)
            except ValueError:
                d[r['key']] = v
    return d


D = load_dims()
K = D['plan_px_per_ft']
PX0_X, PX0_Y = 1144.5, 680.0          # plan centre line, north vestibule face


def fx(px):
    return (px - PX0_X) / K


def fz(px):
    return (px - PX0_Y) / K


def pxlist(key):
    return [float(v) for v in str(D[key]).split(',')]


L = D['length_overall']
HW = D['width_block'] / 2                     # 52.5
VW = D['vestibule_half_width']                # 44.9
VD = D['vestibule_depth']                     # 9.6
BN = D['block_n_end']                         # 60.3
BS = D['block_s_start']                       # 149.4
MW = D['middle_wall_half']                    # 31
FLOOR = D['grade_to_floor']
LOGTOP = D['log_wall_top']
LOGD = D['log_dia']
EAVE = D['eave_height']
RIDGE = D['ridge_height']
TAN = math.tan(math.radians(D['roof_pitch_deg']))
EAVE_X = D['roof_eave_half']
OVER = D['end_overhang']


BR_DROP, BR_REACH = 4.5, 3.6      # every jetty bracket: same drop and reach (author)
END_BAY = 45 / 8                   # end-wall window bay; end brackets sit between the windows


def end_bracket_xs(limit):
    k0 = math.ceil((-limit + 22.5) / END_BAY); k1 = math.floor((limit + 22.5) / END_BAY)
    return [-22.5 + k * END_BAY for k in range(k0, k1 + 1)]


def roof_y(x):
    """Underside of the main roof at half-width x."""
    return RIDGE - abs(x) * TAN

# ---------------------------------------------------------------- materials
MATS = {
    'log':     ([0.24, 0.20, 0.17, 1], 0.95),   # grey-brown bark (1960s colour postcard)
    'logend':  ([0.62, 0.50, 0.36, 1], 0.9),
    'shingle': ([0.30, 0.22, 0.16, 1], 0.95),   # brown bark shingles
    'roof':    ([0.36, 0.22, 0.20, 1], 0.95),   # reddish-brown shakes
    'glass':   ([0.70, 0.80, 0.85, 0.35], 0.1),
    'dark':    ([0.08, 0.07, 0.06, 1], 0.8),
    'floor':   ([0.62, 0.52, 0.38, 1], 0.9),
    'timber':  ([0.50, 0.40, 0.29, 1], 0.9),
    'ground':  ([0.40, 0.42, 0.33, 1], 1.0),
}


# ---------------------------------------------------------------- building parts
def mirror_x(fn):
    for s in (-1, 1):
        fn(s)


def mirror_ends(fn):
    """fn(zmap) for both end blocks; zmap converts a north-end z to the actual z."""
    fn(lambda z: z, 1)
    fn(lambda z: L - z, -1)


def log_wall(m, a, b, base=FLOOR, top=LOGTOP, ext=2.0):
    """Horizontal log courses from plan point a to b (x,z), extending past both ends (crib corners)."""
    a = np.array(a, float); b = np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = max(1, round((top - base) / LOGD))
    dia = (top - base) / n
    for i in range(n):
        y = base + dia * (i + 0.5)
        p0 = a - d * ext; p1 = b + d * ext
        m.cyl('log', (p0[0], y, p0[1]), (p1[0], y, p1[1]), dia / 2 * 1.02, seg=12)


def build():
    m = Mesh(MATS)

    # ---- ground pad and floor platforms
    m.box('ground', -95, 95, -0.4, 0, -45, L + 45)
    m.box('floor', -HW, HW, 0, FLOOR, VD, BN)
    m.box('floor', -VW, VW, 0, FLOOR, 0, VD)
    m.box('floor', -HW, HW, 0, FLOOR, BS, L - VD)
    m.box('floor', -VW, VW, 0, FLOOR, L - VD, L)
    m.box('floor', -D['porch_edge_half'], D['porch_edge_half'], 0, FLOOR, BN, BS)

    # ---- entrance platforms + steps (plan draws them without a roof)
    for z0, depth, sgn in ((0, 16.0, -1), (L, 14.7, 1)):
        zf = z0 + sgn * depth
        m.box('floor', -17, 17, 0, FLOOR, z0, zf)

    # ---- log walls, end blocks
    def end_block(Z, sg):
        log_wall(m, (-VW, Z(0)), (VW, Z(0)))                       # vestibule front
        for s in (-1, 1):
            log_wall(m, (s * VW, Z(0)), (s * VW, Z(VD)))           # vestibule return
            log_wall(m, (s * VW, Z(VD)), (s * HW, Z(VD)))          # block front return
            log_wall(m, (s * HW, Z(VD)), (s * HW, Z(BN)))          # block side
            log_wall(m, (s * HW, Z(BN)), (s * MW, Z(BN)))          # block back, under porch roof
    mirror_ends(end_block)
    for s in (-1, 1):
        log_wall(m, (s * MW, BN), (s * MW, BS), ext=0)              # middle walls

    # ---- upper (bark-shingle) walls
    t = 1.0
    def upper_block(Z, sg):
        for s in (-1, 1):
            # side wall between log top and eave
            # (runs on past the set-back block corner to the end wall: the upper storey covers the corner notch)
            m.box('shingle', s * HW, s * (HW - t), LOGTOP, roof_y(HW), Z(-2.0), Z(BN))
            # back wall facing the porch, up to the roof
            m.prism('shingle', [(s * MW, LOGTOP), (s * HW, LOGTOP), (s * HW, roof_y(HW)), (s * MW, roof_y(MW))],
                    'z', min(Z(BN), Z(BN) - sg * t), max(Z(BN), Z(BN) - sg * t))
        # end gable wall, jettied 2 ft over the vestibule
        zg = Z(-2.0)
        gt = D['gable_top_half']
        yt = roof_y(gt); zr = D['jerkin_ridge_z']
        yw = yt + (RIDGE - yt) * (-2.0 + OVER) / (zr + OVER)      # hip underside where it crosses the wall
        gable = [(-HW, LOGTOP), (HW, LOGTOP), (HW, roof_y(HW)), (gt, yt), (0, yw), (-gt, yt), (-HW, roof_y(HW))]
        m.prism('shingle', gable, 'z', min(zg, zg + sg * t), max(zg, zg + sg * t))
        # jerkinhead: the rakes stop at a short clipped top at the verge and a hip slopes back up to the ridge
        th = 1.0
        for dy in (0.0, th):
            m.poly('roof', [(-gt, yt + dy, Z(-OVER)), (gt, yt + dy, Z(-OVER)), (0, RIDGE + dy, Z(zr))], two_sided=True)
            for s in (-1, 1):
                m.poly('roof', [(s * gt, yt + dy, Z(-OVER)), (s * gt, yt + dy, Z(zr)), (0, RIDGE + dy, Z(zr))], two_sided=True)
        m.box('roof', -gt, gt, yt, yt + th, min(Z(-OVER), Z(-OVER + 0.3 * sg)), max(Z(-OVER), Z(-OVER + 0.3 * sg)))
        # soffit under the jetty, and the floor over the set-back block corners
        m.box('shingle', -HW, HW, LOGTOP - 0.5, LOGTOP, Z(-2.0), Z(0.5))
        for s in (-1, 1):
            xa, xb = sorted((s * VW, s * HW))
            m.box('shingle', xa, xb, LOGTOP - 0.5, LOGTOP, min(Z(0), Z(VD)), max(Z(0), Z(VD)))
        # strut-carried ledge across the end at the lower floor line, out as far as the balcony (photos)
        je = D['end_ledge_z']
        bh = 24.0                                   # only under the lower balcony (author)
        m.box('timber', -bh, bh, LOGTOP - 0.7, LOGTOP + 0.3, min(Z(-2.0), Z(je)), max(Z(-2.0), Z(je)))
        for x in end_bracket_xs(bh):
            m.cyl('timber', (x, LOGTOP - 0.7 - BR_DROP, Z(-LOGD / 2)), (x, LOGTOP - 0.7, Z(-LOGD / 2 - BR_REACH)), 0.3, seg=6, cap=None)
        # (no struts under the corner overhang: removed per author)
    mirror_ends(upper_block)
    for s in (-1, 1):
        m.prism('shingle', [(BN, LOGTOP), (BS, LOGTOP), (BS, roof_y(MW)), (BN, roof_y(MW))],
                'x', s * MW - (t if s > 0 else 0), s * MW + (0 if s > 0 else t))

    # ---- main roof: lower strips solid, upper strip glazed panels over the nave
    th = 1.0
    sky = D['skylight_half']
    z_lo, z_hi = -OVER, L + OVER
    for s in (-1, 1):
        def slab(x0, x1, za, zb, mat):
            p = [(s * x0, roof_y(x0)), (s * x1, roof_y(x1)), (s * x1, roof_y(x1) + th), (s * x0, roof_y(x0) + th)]
            m.prism(mat, p, 'z', za, zb)
        gt = D['gable_top_half']
        z_lo2, z_hi2 = D['jerkin_ridge_z'], L - D['jerkin_ridge_z']
        slab(gt, EAVE_X, z_lo, z_hi, 'roof')
        # inside the clipped-gable width the side planes stop where the end hips begin
        slab(sky, gt, z_lo2, z_hi2, 'roof')
        zc = z_lo2
        panels = []
        z = BN + 1
        while z + 11 <= BS - 1:
            panels.append((z, z + 11)); z += 13
        for za, zb in panels:
            slab(0, sky, zc, za, 'roof'); slab(0, sky, za, zb, 'glass'); zc = zb
        slab(0, sky, zc, z_hi2, 'roof')

    # ---- cross gables on both sides of each end block
    cw = D['cross_half_width']; cr = D['cross_ridge']; cv = D['cross_verge_half']
    cslope = (cr - EAVE) / cw
    def cross(Z, sg):
        zc = Z((VD + BN) / 2)
        x_in = (RIDGE - cr) / TAN
        for s in (-1, 1):
            for side in (-1, 1):
                za, zb = zc, zc + side * (cw + 2)
                ya, yb = cr, cr - (cw + 2) * cslope
                p = [(za, ya), (zb, yb), (zb, yb + th), (za, ya + th)]
                xa, xb = sorted((s * x_in, s * cv))
                m.prism('roof', p, 'x', xa, xb)
            # gable wall flush with the log wall below, spanning the block
            za, zb = sorted((Z(VD), Z(BN)))
            ye = cr - abs(zb - zc) * cslope
            pent = [(za, roof_y(HW)), (zb, roof_y(HW)), (zb, ye), (zc, cr), (za, ye)]
            # the gable triangle is jettied out over the belt course (author, photos)
            jx = HW + D['cross_gable_jetty']
            yb = roof_y(HW)
            # the whole gable triangle under the cross roof, rakes following the roof underside down to the sill
            bw = (cr - yb) / cslope
            tri = [(zc - bw, yb), (zc + bw, yb), (zc, cr)]
            xa, xb = sorted((s * HW, s * jx))             # solid: the triangle is the wall pushed out, not a skin
            m.prism('shingle', tri, 'x', xa, xb)
            za, zb = sorted((zc - bw, zc + bw))
            # slim timber sill under the jettied triangle, and brackets from the wall below
            m.prism('timber', [(za, yb), (zb, yb), (zb, yb - 0.9), (za, yb - 0.9)], 'x', *sorted((s * HW, s * (jx + 0.3))))
            for zz in [zc + k * 4.8 + 2.4 for k in range(-int(bw / 4.8), int(bw / 4.8)) if abs(k * 4.8 + 2.4) < bw - 1.0]:   # between the lower windows
                m.cyl('timber', (s * HW, yb - 0.9 - BR_DROP, zz), (s * (HW + BR_REACH), yb - 0.9, zz), 0.3, seg=6, cap=None)
            # two rows of gable windows
            # lower row: 5 windows on the side wall; upper row: 3 windows in the jettied gable (author)
            for (y0, y1, n, bay, xw) in ((EAVE - 6, EAVE - 1, 5, 4.8, HW), (EAVE + 5, EAVE + 11, 3, 5.4, jx)):
                for k in range(n):
                    c = zc + (k - (n - 1) / 2) * bay
                    m.box('dark', s * (xw + 0.15), s * xw, y0, y1, c - bay / 2 + 0.45, c + bay / 2 - 0.45)
            # brackets under the verge
            for dz in (-cw + 2, cw - 2):
                m.cyl('timber', (s * jx, EAVE - 0.5 - BR_DROP, zc + dz), (s * (jx + BR_REACH), EAVE - 0.5, zc + dz), 0.3, seg=6, cap=None)
    mirror_ends(cross)

    # ---- end gable: arched loggia, balconies, windows, doors
    def end_face(Z, sg):
        zf = Z(-2.0) - sg * 0.15                 # just proud of the gable wall
        def face(mat, pts, off=0.0):
            zz = zf - sg * off
            q = [(x, y, zz) for x, y in pts]
            if sg < 0:
                q = q[::-1]
            m.poly(mat, q)
        # arch recess (dark) and bark-shingle hood band
        sp, cz, half = D['arch_spring_z'], D['arch_crown_z'], 24.0
        arc = [(half * math.cos(a), sp + (cz - sp) * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
        face('dark', [(half, D['balcony_high_z'])] + arc + [(-half, D['balcony_high_z'])])
        # upper gable wall jettied out around the arch: from the springing line up to the roof (author)
        J = D['end_gable_jetty']
        gt = D['gable_top_half']; yt = roof_y(gt)
        xe = (RIDGE - sp) / TAN
        ring = [(-xe, sp), (-gt, yt), (gt, yt), (xe, sp)] + arc
        za_, zb_ = sorted((Z(-2.0), Z(-2.0 - J)))
        m.prism('shingle', ring, 'z', za_, zb_)
        m.box('timber', -xe, xe, sp - 0.9, sp, min(Z(-2.0), Z(-2.3 - J)), max(Z(-2.0), Z(-2.3 - J)))
        for x in end_bracket_xs(xe - 1.0):
            m.cyl('timber', (x, sp - 0.9 - BR_DROP, Z(-2.0)), (x, sp - 0.9, Z(-2.0 - BR_REACH)), 0.3, seg=6, cap=None)
        # smooth trim band round the arch on the new wall face
        zh = Z(-2.0 - J)
        outer = [((half + 1.4) * math.cos(a), sp + (cz - sp + 1.4) * math.sin(a)) for a in np.linspace(0, math.pi, 49)]
        inner = [(half * math.cos(a), sp + (cz - sp) * math.sin(a)) for a in np.linspace(0, math.pi, 49)]
        for k in range(48):
            quad = [inner[k], outer[k], outer[k + 1], inner[k + 1]]
            m.prism('timber', quad, 'z', min(zh, zh - sg * 0.4), max(zh, zh - sg * 0.4))
        # upper glazing inside the arch
        for i in range(6):
            x0 = -16 + i * 32 / 6
            face('glass', [(x0 + 0.4, 35), (x0 + 32 / 6 - 0.4, 35), (x0 + 32 / 6 - 0.4, 41.6), (x0 + 0.4, 41.6)], 0.05)
        # lower window row
        for i in range(8):
            x0 = -22.5 + i * 45 / 8
            face('dark', [(x0 + 0.5, 24), (x0 + 45 / 8 - 0.5, 24), (x0 + 45 / 8 - 0.5, 30.5), (x0 + 0.5, 30.5)], 0.05)
        # balconies: floor slab + rails
        for yb, half, depth in ((D['balcony_low_z'] - 1.5, 24.0, 4.0), (D['balcony_high_z'] - 1.0, 23.6, 3.0)):
            zo = zf - sg * depth
            m.box('timber', -half, half, yb - 0.6, yb, zf, zo)
            for yr in (yb + 1.0, yb + 3.4):
                m.cyl('timber', (-half, yr, zo), (half, yr, zo), 0.22, seg=6, cap=None)
            n = int(half * 2 / 4)
            for i in range(n):
                xa = -half + i * 4; xb = xa + 4
                m.cyl('timber', (xa, yb, zo), (xb, yb + 3.4, zo), 0.15, seg=5, cap=None)
                m.cyl('timber', (xb, yb, zo), (xa, yb + 3.4, zo), 0.15, seg=5, cap=None)
        # ground-storey openings on the vestibule face (z = 0)
        z0 = Z(0) - sg * (LOGD / 2 + 0.2)
        def opening(x0, x1, y0, y1):
            q = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
            m.poly('dark', q if sg > 0 else q[::-1])
            m.poly('dark', q[::-1] if sg > 0 else q)
        opening(-D['door_half'], D['door_half'], FLOOR, D['door_head'])
        for x in pxlist('end_window_x'):
            for s in (-1, 1):
                opening(s * x - 1.3, s * x + 1.3, D['window_sill'], D['window_head'])
    mirror_ends(end_face)

    # ---- long-side windows from the plan's wall openings
    side_win = {HW + LOGD / 2 + 0.2: [944, 1083, 1228, 1383, 2876, 3022, 3167, 3311],
                MW + LOGD / 2 + 0.2: [1584, 1769, 1944, 2312, 2494, 2669]}
    for xw, ys in side_win.items():
        for s in (-1, 1):
            for py in ys:
                z = fz(py)
                q = [(s * xw, D['window_sill'], z - 1.3), (s * xw, D['window_sill'], z + 1.3),
                     (s * xw, D['window_head'], z + 1.3), (s * xw, D['window_head'], z - 1.3)]
                m.poly('dark', q, two_sided=True)
    # upper-wall windows on the end-block sides (B00103: a row under the eave)
    def upper_side(Z, sg):
        zc = Z((VD + BN) / 2)
        for s in (-1, 1):
            for dz in (-30, -24, 24, 30):
                if VD + 2 < (VD + BN) / 2 + dz < BN - 2:
                    m.box('dark', s * (HW + 0.15), s * HW, LOGTOP + 3, LOGTOP + 8, zc + dz - 2, zc + dz + 2)
    mirror_ends(upper_side)

    # (the long eave brackets on the end-block sides were removed: the jettied cross-gable walls cover that stretch)

    # ---- side porches: log colonnade under the main roof
    pc = D['porch_col_half']; pp = D['porch_plate']; pg = D['porch_gallery_z']
    for s in (-1, 1):
        for py in pxlist('porch_col_y_px'):
            z = fz(py)
            m.cyl('log', (s * pc, FLOOR, z), (s * pc, pp, z), 2.0, seg=14)
            m.cyl('timber', (s * pc, pp, z), (s * pc, roof_y(pc) - 0.8, z), 0.6, seg=6, cap=None)
            m.cyl('timber', (s * pc, pp + 1, z), (s * (MW + 1), roof_y(MW + 1) - 0.8, z), 0.5, seg=6, cap=None)
        m.cyl('log', (s * pc, pp + 1.0, BN - 1), (s * pc, pp + 1.0, BS + 1), 1.1, seg=10)
        m.cyl('timber', (s * (EAVE_X - 1), roof_y(EAVE_X - 1) - 0.8, BN), (s * (EAVE_X - 1), roof_y(EAVE_X - 1) - 0.8, BS), 0.5, seg=6, cap=None)
        # upper porch gallery along the middle wall (B00103 rail; uncertain)
        xa, xb = sorted((s * MW, s * (MW + 6)))
        m.box('floor', xa, xb, pg - 0.8, pg, BN, BS)
        x6 = s * (MW + 6); y0 = pg
        for yr in (y0 + 0.4, y0 + 3.4):
            m.cyl('timber', (x6, yr, BN), (x6, yr, BS), 0.22, seg=6, cap=None)
        n = int((BS - BN) / 6)
        for i in range(n):
            za = BN + (BS - BN) * i / n; zb = BN + (BS - BN) * (i + 1) / n
            m.cyl('timber', (x6, y0 + 0.4, za), (x6, y0 + 3.4, zb), 0.15, seg=5, cap=None)
            m.cyl('timber', (x6, y0 + 0.4, zb), (x6, y0 + 3.4, za), 0.15, seg=5, cap=None)
        for py in pxlist('porch_col_y_px'):
            m.cyl('timber', (s * MW, pg - 1.2, fz(py)), (x6, pg - 1.2, fz(py)), 0.45, seg=6, cap=None)

    # ---- interior: nave colonnade, plates, ties, purlins
    nc = D['nave_col_half']; r = D['nave_col_dia'] / 2; top = D['column_top']
    zs = [fz(p) for p in pxlist('nave_col_y_px')]
    for s in (-1, 1):
        for z in zs:
            m.cyl('log', (s * nc, FLOOR, z), (s * nc, top, z), r, seg=16)
            m.box('timber', s * nc - 3.5, s * nc + 3.5, top, top + 1.8, z - 3.5, z + 3.5)
        m.cyl('log', (s * nc, top + 2.8, zs[0] - 12), (s * nc, top + 2.8, zs[-1] + 12), 1.4, seg=10)
    # entrance screens: four columns across the nave at each end
    for py in (844, 3424):
        for px in (872, 1050, 1231, 1411):
            x = fx(px)
            if abs(x) > 10:
                continue
            m.cyl('log', (x, FLOOR, fz(py)), (x, top, fz(py)), r * 0.9, seg=16)
    for z in zs + [fz(844), fz(3424)]:
        y = top + 2.8
        m.cyl('log', (-nc - 4, y, z), (nc + 4, y, z), 1.2, seg=10)               # tie beam
        m.cyl('log', (0, y, z), (0, RIDGE - 1.5, z), 0.8, seg=8, cap=None)        # king post
        for s in (-1, 1):
            m.cyl('log', (0, RIDGE - 1.3, z), (s * (EAVE_X - 3), roof_y(EAVE_X - 3) - 1.0, z), 0.8, seg=8, cap=None)
    for xp in (5, 16, 27, 38, 49):
        for s in (-1, 1):
            za = z_lo + 2
            gt = D['gable_top_half']
            if xp < gt:   # stop short of the end hips
                yt = roof_y(gt); zr = D['jerkin_ridge_z']
                za = -OVER + (roof_y(xp) - 1.5 - yt) / (RIDGE - yt) * (zr + OVER) + 1.5
            m.cyl('log', (s * xp, roof_y(xp) - 0.9, za), (s * xp, roof_y(xp) - 0.9, L - za), 0.5, seg=6, cap=None)

    # ---- galleries
    gz = D['gallery_z']; ge = nc + 1.5; wi = MW - 2.6
    def gal(x0, x1, z0, z1):
        m.box('floor', x0, x1, gz, gz + 0.8, z0, z1)
    def rail(a, b):
        a = np.array(a, float); b = np.array(b, float)
        y0 = gz + 0.8
        rt = D['gallery_rail_top'] - gz
        for yr in (y0 + 0.4, rt):
            m.cyl('timber', (a[0], gz + yr if yr == rt else yr, a[1]), (b[0], gz + yr if yr == rt else yr, b[1]), 0.22, seg=6, cap=None)
        n = max(1, int(np.linalg.norm(b - a) / 6))
        for i in range(n):
            p = a + (b - a) * i / n; q = a + (b - a) * (i + 1) / n
            m.cyl('timber', (p[0], y0 + 0.4, p[1]), (q[0], gz + rt, q[1]), 0.15, seg=5, cap=None)
            m.cyl('timber', (q[0], y0 + 0.4, q[1]), (p[0], gz + rt, p[1]), 0.15, seg=5, cap=None)
    gend = fz(844) - 1.5
    for s in (-1, 1):
        xa, xb = sorted((s * ge, s * (HW - 2.6)))
        gal(xa, xb, 1.5, BN - 1.5); gal(xa, xb, BS + 1.5, L - 1.5)
        xa, xb = sorted((s * ge, s * wi))
        gal(xa, xb, BN - 1.5, BS + 1.5)
        rail((s * ge, gend), (s * ge, L - gend))
    for zz in (gend, L - gend):
        gal(-ge, ge, 1.5 if zz < L / 2 else zz, zz if zz < L / 2 else L - 1.5)
        rail((-ge, zz), (ge, zz))
    # end-block aisle posts under the wide end galleries (plan booth columns; B00574)
    for px in pxlist('gallery_post_x_px'):
        x = fx(px)
        for py in pxlist('gallery_post_y_px'):
            z = fz(py)
            topy = roof_y(abs(x)) - 6.0
            m.cyl('log', (x, FLOOR, z), (x, topy, z), 1.6, seg=12)
            m.box('timber', x - 2.2, x + 2.2, topy, topy + 1.2, z - 2.2, z + 2.2)
            m.cyl('timber', (x, topy + 1.2, z), (x, roof_y(abs(x)) - 1.0, z), 0.5, seg=6, cap=None)
    # gallery joists bearing on the nave columns
    for s in (-1, 1):
        for z in zs:
            m.cyl('timber', (s * (nc - 1), gz - 0.6, z), (s * (HW - 2), gz - 0.6, z), 0.5, seg=6, cap=None)

    # ---- four stairs against the middle walls
    def stair(x0, x1, z_bot, z_top):
        n = 18
        for i in range(n):
            za = z_bot + (z_top - z_bot) * i / n; zb = z_bot + (z_top - z_bot) * (i + 1) / n
            m.box('timber', x0, x1, FLOOR, FLOOR + (gz + 0.8 - FLOOR) * (i + 1) / n, za, zb)
    for s in (-1, 1):
        xa, xb = sorted((s * wi, s * (wi - 3.7)))
        stair(xa, xb, fz(2045), fz(1810))
        stair(xa, xb, fz(2215), fz(2450))

    return m

# ---------------------------------------------------------------- GLB writer
if __name__ == '__main__':
    out = ROOT / 'out' / 'forestry.glb'
    mesh = build()
    tris, nbytes = write_glb(mesh, out, L / 2, 'ForestryBuilding1905', 'forestry-model/build_forestry.py')
    print(f'{out}  {tris:,} triangles  {nbytes/1e6:.1f} MB')

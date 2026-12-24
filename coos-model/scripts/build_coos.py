"""Parametric model of the 1905 Coos County Building (expo feature 103, ground plan no. 111), fair-time state:
a one-storey white clapboard pavilion on a low base; a bracketed, dentilled cornice all round; an open entrance bay on
the front (north, toward Columbia Court) with paired square columns at its corners, a turned-baluster rail between them,
side stairs down from the porch, and the frieze over it lettered COOS COUNTY. under a low pediment; groups of four
round-arched windows either side of the bay, five tall narrow arched windows down each flank; a balustrade along the
front of the flat roof between four pedestals with flagpoles; dark corner boards and sashes.

Plan: scripts/plan.py (the June 1905 Sanborn, feature 103). Heights: a joint camera match of UO PH037 b228 00132 (the front
and the east flank, fair time) and the Oregon Commission report's dedication-day plate (p. 87): scripts/camera_match.py.
Writes ../out/coos.glb, ../out/placement.json and ../out/coos_model_footprint_2913.geojson.

Frame (feet): see plan.py. X along the front toward the west, Z out of the front (north), Y up from grade. GLB in metres.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
from parts import Wall, face, rect, arch_pts, lettering  # noqa: E402
import plan  # noqa: E402

D = json.load(open(ROOT / 'data' / 'fitted_dims.json')) if (ROOT / 'data' / 'fitted_dims.json').exists() else {}
FL = D.get('FL', 3.0)       # the floor and the porch, above grade (the porch base and skirting, both photos)
WC = D.get('WC', 25.5)      # the clapboard walls' top (photo 25.5; about 53 courses of ~5 in siding)
CT = D.get('CT', 28.3)      # the cornice's top (photo; the Sanborn table's 20 ft is only its one-storey default)
CAP = D.get('CAP', 13.3)    # the porch columns, porch floor to the top of their caps
PH = D.get('PH', 1.2)       # the blocking course over the bay, above the cornice
BT = 31.1                   # the roof balustrade's top rail (photo probe)
PT, PT2 = 33.2, 35.5        # the pedestals' tops: the corner pair and the taller pair behind the bay (photo probes)
SILL, TOP = FL + 4.8, FL + 15.4   # the tall arched windows, front groups and flanks alike (photo probes)
GRADE = 107.0               # the pad: combined 1902-05 DEM 107.0 +- 0.5 over the footprint; fair model g 107.0
SIDEZ = [19.4, 9.7, 0.0, -9.7, -19.4]    # the flanks' five tall windows (b228 00132 probes 19.8, 9.8, 0.6, -9.7, -19.0)
HX, HZ, BX, BZ = plan.HX, plan.HZ, plan.BX, plan.BZ
ZF = HZ + BZ                # the bay's front

MATS = {
    'clap':     ([0.92, 0.91, 0.86, 1], 0.9),     # white clapboard
    'trim':     ([0.96, 0.95, 0.92, 1], 0.8),
    'shade':    ([0.66, 0.65, 0.61, 1], 0.9),
    'darktrim': ([0.27, 0.22, 0.17, 1], 0.8),     # corner boards and sashes
    'base':     ([0.80, 0.77, 0.70, 1], 0.9),
    'floor':    ([0.62, 0.55, 0.45, 1], 0.9),
    'step':     ([0.70, 0.66, 0.58, 1], 0.9),
    'glass':    ([0.10, 0.11, 0.12, 1], 0.3),
    'door':     ([0.25, 0.20, 0.15, 1], 0.8),
    'leads':    ([0.45, 0.45, 0.44, 1], 0.9),
    'pole':     ([0.95, 0.95, 0.93, 1], 0.6),
    'approach': ([0.74, 0.70, 0.60, 1], 1.0),     # gravel approach walks (the dedication photo)
    'ground':   ([0.40, 0.42, 0.33, 1], 1.0),
}


def walls():
    """The outline's edges as walls, counter-clockwise seen from above (outward normals)."""
    o = plan.outline(); out = []
    for i in range(len(o)):
        a, b = o[i], o[(i + 1) % len(o)]
        t = np.subtract(b, a); n = (t[1], -t[0])          # plan (x, z): outward is to the right walking a -> b
        out.append(Wall(a, b, n))
    return out


def arched_window(m, w, s, sill, top, wd):
    """A round-arched window: a dark sash frame, the glass, a transom bar at the spring and a centre mullion."""
    h = wd / 2; spring = top - h
    w.panel(m, 'darktrim', [(s - h - 0.35, sill - 0.2), (s + h + 0.35, sill - 0.2)] + arch_pts(s, h + 0.35, spring)[1:-1], 0.05)
    w.panel(m, 'glass', [(s - h, sill), (s + h, sill)] + arch_pts(s, h, spring)[1:-1], 0.09)
    rect(m, w, s, spring - 0.12, spring + 0.12, wd, 'darktrim', 0.12)
    rect(m, w, s, sill, spring, 0.18, 'darktrim', 0.12)
    rect(m, w, s, (sill + spring) / 2 - 0.08, (sill + spring) / 2 + 0.08, wd, 'darktrim', 0.12)


def window_group(m, w, sc, n, wd=3.4, pitch=3.75, sill=None, top=None):
    sill = SILL if sill is None else sill; top = TOP if top is None else top
    for k in range(n):
        arched_window(m, w, sc + (k - (n - 1) / 2) * pitch, sill, top, wd)
    w.block(m, 'darktrim', sc - n * pitch / 2 - 0.3, sc + n * pitch / 2 + 0.3, sill - 0.6, sill - 0.2, 0, 0.35)


def cornice(m, w, s0, s1):
    """Dentil band, the bracketed frieze and the corona, along one wall from s0 to s1."""
    w.block(m, 'trim', s0, s1, WC - 0.7, WC, 0, 0.35)                  # bed moulding
    for s in np.arange(s0 + 0.3, s1 - 0.2, 0.7):                       # dentils
        w.block(m, 'shade', s - 0.18, s + 0.18, WC - 0.6, WC - 0.1, 0.35, 0.5)
    fr = CT - 0.9
    w.block(m, 'trim', s0, s1, WC, fr, 0, 0.25)                         # frieze
    for s in np.arange(s0 + 1.0, s1 - 0.5, 2.3):                       # scrolled brackets (blocks stepping out)
        w.block(m, 'trim', s - 0.3, s + 0.3, WC + 0.2, fr, 0.25, 0.8)
        w.block(m, 'trim', s - 0.3, s + 0.3, fr - 1.2, fr, 0.8, 1.6)
    w.block(m, 'trim', s0 - 1.9, s1 + 1.9, fr, CT, -0.2, 1.9)          # corona


def body(m):
    W = walls()
    # the main block's walls; the bay is open below its frieze, so the front wall runs on behind it
    for w in W:
        if abs(w.n[1]) > 0.5 and w.a[1] > HZ + 1:                       # the bay's front: frieze only (below is the porch)
            continue
        if abs(w.n[0]) > 0.5 and abs(abs(w.a[0]) - BX) < 0.1:          # the bay's sides
            continue
        face(m, 'clap', [w.P(0, FL - 0.5), w.P(w.len, FL - 0.5), w.P(w.len, WC), w.P(0, WC)], w.out3())
        # the skirting below the floor and the water table over it: faces only, no flat tops (the ground cover reads
        # low flat faces outside the footprint as steps and porches)
        w.panel(m, 'base', [(-0.15, 0), (w.len + 0.15, 0), (w.len + 0.15, FL - 0.5), (-0.15, FL - 0.5)], 0.2)
        w.panel(m, 'trim', [(-0.1, FL - 0.5), (w.len + 0.1, FL - 0.5), (w.len + 0.1, FL - 0.1), (-0.1, FL - 0.1)], 0.25)
    front = Wall((-HX, HZ), (HX, HZ), (0, 1))                           # behind the bay: the wall continues
    face(m, 'clap', [front.P(HX - BX, FL), front.P(HX + BX, FL), front.P(HX + BX, WC), front.P(HX - BX, WC)], front.out3())
    for w in W:                                                         # cornice round the whole outline
        cornice(m, w, -0.25, w.len + 0.25)
    for x, z in ((-HX, -HZ), (HX, -HZ), (HX, HZ), (-HX, HZ)):           # dark corner boards
        m.box('darktrim', x - 0.45, x + 0.45, 0.0, WC - 0.7, z - 0.45, z + 0.45)
    face(m, 'leads', [(x, CT - 0.15, z) for x, z in plan.outline()], (0, 1, 0))
    # windows
    fw = Wall((-HX, HZ), (HX, HZ), (0, 1))
    for xc in (-19.7, 19.7):                                            # photo: frames -27.2 to -12.2, and to 27.6
        window_group(m, fw, xc + HX, 4)
    for w in W:
        if abs(w.n[0]) > 0.5 and abs(abs(w.a[0]) - HX) < 0.1:          # the flanks
            for z in SIDEZ:
                s = abs(z - w.a[1])
                arched_window(m, w, s, SILL, TOP, 2.6)
                w.block(m, 'darktrim', s - 1.7, s + 1.7, SILL - 0.6, SILL - 0.2, 0, 0.35)
        if abs(w.n[1]) > 0.5 and w.a[1] < 0:                            # the back: three pairs, a guess (no photo)
            for x in (-18.0, 0.0, 18.0):
                window_group(m, w, abs(x - w.a[0]), 2, wd=2.6, pitch=3.0)
    # the entrance: double doors and a transom in the front wall behind the porch, flanked by narrow lights
    s = HX
    rect(m, fw, s, FL, FL + 13.8, 7.4, 'darktrim', 0.06)                # photo: 6 ft wide, transom top FL + 13.8
    rect(m, fw, s, FL, FL + 10.6, 6.2, 'door', 0.1)
    rect(m, fw, s, FL + 10.9, FL + 13.5, 6.2, 'glass', 0.1)


def porch(m):
    """The open entrance bay: its base and floor, paired square columns at the front corners and pilasters against
    the wall, the beam and the lettered frieze above, a ceiling, the rail across the front, side stairs down."""
    m.box('base', -BX, BX, 0, FL - 0.25, HZ - 0.5, ZF)
    m.box('floor', -BX - 0.1, BX + 0.1, FL - 0.25, FL, HZ - 0.5, ZF)
    top = FL + CAP
    zc = ZF - 0.75
    for sx in (-1, 1):
        for xo in (0.75, 2.35):
            x = sx * (BX - xo)
            m.box('trim', x - 0.75, x + 0.75, FL, FL + 0.8, zc - 0.75, zc + 0.75)
            m.box('clap', x - 0.6, x + 0.6, FL + 0.8, top - 0.9, zc - 0.6, zc + 0.6)
            m.box('trim', x - 0.8, x + 0.8, top - 0.9, top, zc - 0.8, zc + 0.8)
            m.box('trim', x - 0.55, x + 0.55, FL, top, HZ, HZ + 0.4)        # pilaster on the wall behind
    bw = 1.3
    for x0, x1, z0, z1 in ((-BX, BX, ZF - bw, ZF), (-BX, -BX + bw, HZ, ZF), (BX - bw, BX, HZ, ZF)):
        m.box('trim', x0, x1, top, top + 1.1, z0, z1)                     # beam
    face(m, 'trim', [(-BX, top + 0.01, HZ), (BX, top + 0.01, HZ), (BX, top + 0.01, ZF), (-BX, top + 0.01, ZF)], (0, -1, 0))
    for w in walls():                                                   # the frieze walls over the porch
        if (abs(w.n[1]) > 0.5 and w.a[1] > HZ + 1) or (abs(w.n[0]) > 0.5 and abs(abs(w.a[0]) - BX) < 0.1):
            face(m, 'clap', [w.P(0, top + 1.1), w.P(w.len, top + 1.1), w.P(w.len, WC), w.P(0, WC)], w.out3())
            w.block(m, 'trim', -0.1, w.len + 0.1, top + 1.1, top + 3.6, 0, 0.3)     # fascia under the frieze panel
    lw = Wall((-BX, ZF), (BX, ZF), (0, 1))                               # left to right, seen from the front
    rect(m, lw, BX, top + 4.1, WC - 0.9, 2 * BX - 1.6, 'trim', 0.08)
    lettering(m, lw, BX, (top + 3.6 + WC) / 2 - 0.5, 1.1, text='COOS  COUNTY.', mat='shade', d=0.1, depth=0.12)
    # the dentilled blocking course over the bay (photo: flat, PH above the cornice)
    m.box('trim', -BX - 1.5, BX + 1.5, CT, CT + PH, HZ - 1.0, ZF + 1.4)
    m.box('trim', -BX - 1.7, BX + 1.7, CT + PH - 0.25, CT + PH, HZ - 1.2, ZF + 1.6)
    for x in np.arange(-BX - 1.2, BX + 1.3, 0.75):
        m.box('shade', x - 0.17, x + 0.17, CT + 0.35, CT + 0.8, ZF + 1.4, ZF + 1.55)
    # the rail across the front between the column pairs
    xa, xb = -BX + 3.2, BX - 3.2
    m.box('trim', xa, xb, FL, FL + 0.35, zc - 0.3, zc + 0.3)
    m.box('trim', xa, xb, FL + 2.7, FL + 3.1, zc - 0.4, zc + 0.4)
    for x in np.arange(xa + 0.45, xb - 0.2, 0.75):
        m.cyl('trim', (x, FL + 0.35, zc), (x, FL + 2.7, zc), 0.2, seg=6, cap=None)
    # side stairs, down from the porch toward each end, against the front wall
    n, r, run = 4, FL / 4, 1.0
    for sx in (-1, 1):
        for i in range(n):
            x0, x1 = sorted((sx * BX, sx * (BX + (i + 1) * run)))
            m.box('step', x0, x1, 0, FL - (i + 1) * r + r, ZF - 5.5, ZF - 0.2)
        # the gravel walk from the stair's foot out to the pad's front edge (the dedication photo: gravel walks in front,
        # grass between them and the building); level at grade, a hair above it so the viewer draws it over the ground
        xa, xb = sorted((sx * (BX + n * run), sx * (BX + n * run + 5.5)))
        face(m, 'approach', [(xa, 0.05, ZF - 5.5), (xb, 0.05, ZF - 5.5), (xb, 0.05, ZF + 17), (xa, 0.05, ZF + 17)], (0, 1, 0))
        xa, xb = sorted((sx * BX, sx * (BX + n * run)))
        face(m, 'approach', [(xa, 0.05, ZF - 0.2), (xb, 0.05, ZF - 0.2), (xb, 0.05, ZF + 17), (xa, 0.05, ZF + 17)], (0, 1, 0))


def roof(m):
    """A balustrade along the front of the roof between four pedestals with flagpoles."""
    zb = HZ - 1.0
    peds = [-HX + 1.5, -8.3, 8.3, HX - 1.5]                              # photo probes -29.7, -8.1, 8.3, 28.7
    for x in peds:
        t = PT if abs(x) > 20 else PT2
        m.box('trim', x - 1.3, x + 1.3, CT, t - 2.6, zb - 1.3, zb + 1.3)  # stepped: body, a narrower stage, the cap
        m.box('trim', x - 1.5, x + 1.5, t - 2.9, t - 2.6, zb - 1.5, zb + 1.5)
        m.box('trim', x - 0.9, x + 0.9, t - 2.6, t - 0.5, zb - 0.9, zb + 0.9)
        m.box('trim', x - 0.6, x + 0.6, t - 0.5, t, zb - 0.6, zb + 0.6)
        m.cyl('pole', (x, t, zb), (x, t + 22.0, zb), 0.14, seg=6, cap='pole')
        m.cyl('pole', (x, t + 22.0, zb), (x, t + 22.5, zb), 0.3, seg=6, cap='pole')
    for xa, xb in ((peds[0] + 1.3, peds[1] - 1.3), (peds[2] + 1.3, peds[3] - 1.3)):
        m.box('trim', xa, xb, CT, CT + 0.5, zb - 0.4, zb + 0.4)
        m.box('trim', xa, xb, BT - 0.45, BT, zb - 0.45, zb + 0.45)
        for x in np.arange(xa + 0.4, xb - 0.2, 0.8):
            m.cyl('trim', (x, CT + 0.5, zb), (x, BT - 0.45, zb), 0.2, seg=6, cap=None)


def build():
    m = Mesh(MATS)
    face(m, 'ground', [(-70, -0.05, -60), (70, -0.05, -60), (70, -0.05, 75), (-70, -0.05, 75)], (0, 1, 0))
    body(m)
    porch(m)
    roof(m)
    return m


if __name__ == '__main__':
    from shapely.geometry import Polygon
    import place
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    tris, nbytes = write_glb(mesh, out / 'coos.glb', 0.0, 'CoosCountyBuilding1905', 'coos-model/build_coos.py')
    print(f'coos.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    fid, name, san = place.sanborn(103)
    g = Polygon([plan.to_world(x, z) for x, z in plan.outline()])
    oe, on = plan.ORIGIN
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(oe, 3), 'origin_n': round(on, 3),
          'origin_note': 'GLB origin = model (x 0, z 0) at grade (the centre of the main block)',
          'rotation_ccw_deg': plan.ROT,
          'glb_axes': 'GLB +X = model X (along the front toward the west), +Y up, +Z = out of the front (north). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'fit': {'against': f'expo-model.gpkg buildings fid {fid} ({name})',
                  'iou': round(g.intersection(san).area / g.union(san).area, 4),
                  'hausdorff_ft': round(g.exterior.hausdorff_distance(san.exterior), 1),
                  'note': "read from the Sanborn in the building's own axes and made symmetric, not fitted",
                  'sanborn_area_sqft': round(san.area), 'model_ground_area_sqft': round(g.area)},
          'grade_ft': GRADE, 'grade_note': 'the pad: combined 1902-05 DEM over the footprint (107.0 +- 0.5); fair model g 107.0',
          'grade_polygons_2913': [[[round(v, 3) for v in plan.to_world(x, z)] for x, z in
                                   ((-HX - 10, -26.0), (HX + 10, -26.0), (HX + 10, ZF + 17), (-HX - 10, ZF + 17), (-HX - 10, -26.0))]],
          'grade_note2': ('the level pad round the building, out to the people standing in front of the porch in the dedication '
                          'photo (z 45-56); from its edge the ground falls to Pacific Court (b228 00132 was taken from below it)')}
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    json.dump({'type': 'FeatureCollection', 'crs': {'type': 'name', 'properties': {'name': 'urn:ogc:def:crs:EPSG::2913'}},
               'features': [{'type': 'Feature', 'properties': {'feature_id': 103},
                             'geometry': {'type': 'Polygon', 'coordinates': [[[round(v, 3) for v in c] for c in g.exterior.coords]]}}]},
              open(out / 'coos_model_footprint_2913.geojson', 'w'))
    print('placement', pl['fit'])

"""Parametric model of the Sunken Gardens in Columbia Court (ground plan 89) with the court's central fountain (91),
the two statue fountains at the gardens' inner ends, Sacagawea at the northwest end and the Remington group's round
lawn at the southeast end. Fair-time state, 1905.

Plan: scripts/plan.py, from the author's trace (qgis/walks.gpkg). Inside each half, as Z01503 shows it (not the
ground plan's beds): a gravel walk round the foot of the banks (the square), a circle walk at the centre, and walks
from the square's corners to the circle, on lawn. Flights down the long banks at mid-length (ground plan). Urn
pedestals joined by pipe rails round the rim (Z01553, Z01503); spray lamp standards at the corners (Z01553).
The octagonal stepped fountain (00761) in the middle; a bison-and-lynx statue fountain (00788, AWC2876) at each garden's
inner end, its basin at the garden floor, short flights either side (Z01503, 00761; author: not on the Sanborn or
the ground plan). Statues: building-kit/statues.py, from their photographs.

Heights: first estimates from the photos (people ~5.5 ft); see README.md. Writes ../out/sunken_gardens.glb and
../out/placement.json. Frame: plan.py (feet; Y up from the court round the gardens). GLB in metres.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import constrained_delaunay_triangles
from shapely.geometry import Point, Polygon, LineString, box as sbox
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, newell, signed_area, write_glb  # noqa: E402
from furniture import spray_lamp  # noqa: E402
import statues  # noqa: E402
import plan  # noqa: E402
import court  # noqa: E402

DEPTH = 5.7          # the garden floor below the court (joint match of Z01503 and b228 00072, 2026-12-22: 5.7 +-.5)
RUN = 13.3           # the banks' run, rim to toe (the same match)
WALK = 7.0           # the walk round the foot of the banks
CIRC_R = 24.0        # the centre circle walk (outer radius) and its width
CIRC_W = 6.0
CROSS_W = 10.0       # the walks on from the side flights' feet to the circle
AXIAL_W = 7.0        # the walks along the axis, circle to the ends
ZC = 133.0           # the side flights' centre from the fountain: mid-length (the same match, and the ground plan; Z01503 alone had given 167)
FLIGHT_HW = 6.0      # the side flights' half width
CHEEK = 1.2
PED = 2.4            # rim pedestals: square, height to the urn
PED_H = 3.0
PED_GAP = 24.0       # their spacing along the rim
RAIL_Y = 2.2
APRON = 18.0         # ft of court kept round the gardens in the viewers (terrain_cuts.py lowers their grid up to 17 ft out)
GRADE = court.LEVEL  # the court at the fountain; it slopes (court.py)

MATS = {
    'staff':   ([0.93, 0.92, 0.88, 1], 0.9),     # white staff: pedestals, urns, fountains, cheek walls
    'shade':   ([0.80, 0.78, 0.73, 1], 0.9),
    'statue':  ([0.95, 0.94, 0.90, 1], 0.7),
    'bronze': ([0.20, 0.17, 0.13, 1], 0.55),
    'rail':    ([0.90, 0.90, 0.87, 1], 0.6),
    'lamp':    ([0.86, 0.86, 0.83, 1], 0.5),     # the lamp standards' arms and sockets (painted light at fair time)
    'globe':   ([0.98, 0.98, 0.96, 1], 0.35),    # their frosted globes
    'water':   ([0.38, 0.50, 0.55, 1], 0.2),
    'grass':   ([0.30, 0.40, 0.22, 1], 1.0),
    'bank':    ([0.33, 0.43, 0.24, 1], 1.0),
    'bed':     ([0.36, 0.30, 0.24, 1], 1.0),     # flower beds (dark earth in March)
    'walk':    ([0.76, 0.72, 0.64, 1], 1.0),     # gravel
    'ground':  ([0.70, 0.66, 0.57, 1], 1.0),     # the court (viewers drop this: their terrain is here)
    'apron':   ([0.70, 0.66, 0.57, 1], 1.0),     # the court's edge round each garden: kept in the viewers, over the dip their
                                                 # coarse terrain makes there to stay under the banks (terrain_cuts.py)
}


def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    q = []
    for p in pts:
        if not q or max(abs(a - b) for a, b in zip(p, q[-1])) > 1e-6:
            q.append(p)
    if len(q) > 1 and max(abs(a - b) for a, b in zip(q[0], q[-1])) <= 1e-6:
        q.pop()
    if len(q) < 3:
        return
    if np.dot(newell(np.array(q)), out) < 0:
        q = q[::-1]
    m.poly(mat, q, two_sided=two)


def flat(m, mat, geom, y):
    """A level surface (shapely polygon, holes allowed) at height y, facing up."""
    if geom.is_empty:
        return
    for t in constrained_delaunay_triangles(geom).geoms:
        a, b, c = [np.array((x, y, z)) for x, z in list(t.exterior.coords)[:3]]
        if np.cross(b - a, c - a)[1] < 0:
            b, c = c, b
        m.add(mat, [a, b, c], [(0, 1, 0)] * 3, [0, 1, 2])


def parts(g):
    if g.is_empty:
        return []
    return [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']


def offset(poly, d):
    """Offset a polygon by d (outward > 0), each corner along the sum of its edges' unit normals (keeps the count)."""
    ccw = signed_area(poly) > 0
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        ns = []
        for a, b in ((p0, p1), (p1, p2)):
            dx, dz = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dz)
            ns.append(((dz, -dx) if ccw else (-dz, dx)))
            ns[-1] = (ns[-1][0] / L, ns[-1][1] / L)
        sx, sz = ns[0][0] + ns[1][0], ns[0][1] + ns[1][1]
        k = 2.0 / (sx * sx + sz * sz) if sx * sx + sz * sz > 1e-9 else 1.0        # a mitre: d off both edges
        out.append((p1[0] + d * sx * k, p1[1] + d * sz * k))
    return out


def clean(poly, tol=1.0):
    """Drop trace points closer than tol to the previous one."""
    out = []
    for p in poly:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > tol:
            out.append(p)
    return out


# ---------------------------------------------------------------- layout
def layout(sgn, rim):
    """The garden floor's pieces for one half (sgn +1 southeast, -1 northwest): a walk round the foot of the banks
    (the square), a circle walk between the two side flights (the ground plan's round bed sits between them), walks
    straight on from each flight's foot to the circle, and along the axis from the circle to each end (author: the
    paths line up with the stairs, Z01503)."""
    floor = Polygon(offset(rim, -RUN)).buffer(0)
    inner = floor.buffer(-WALK, join_style='mitre')
    cx, cz = 0.0, flights(sgn)[0][1]
    hole = Point(cx, cz).buffer(CIRC_R - CIRC_W, 64)
    circ = Point(cx, cz).buffer(CIRC_R, 64).difference(hole)
    cross = sbox(-plan.HW, cz - CROSS_W / 2, plan.HW, cz + CROSS_W / 2)           # on from the flights' feet
    axial = sbox(-AXIAL_W / 2, -plan.ZF - 10, AXIAL_W / 2, plan.ZF + 10)          # along the axis to both ends
    links = unary_union([cross, axial]).intersection(inner).difference(hole)
    walks = unary_union([floor.difference(inner), circ.intersection(inner), links])
    bed = Point(cx, cz).buffer(CIRC_R - CIRC_W - 3.0, 64)                    # the round bed inside the circle
    lawn = inner.difference(walks).difference(bed)
    return floor, walks, lawn, bed, (cx, cz)


def flights(sgn):
    """The side flights: (side sx, z centre) at mid-length of the long banks."""
    zc = sgn * ZC          # (measured on the southeast half; the northwest half the same)
    return [(sx, zc) for sx in (-1, 1)]


def notches(sgn):
    """Cuts in the banks: the side flights and the statue fountain at the inner end."""
    cuts = []
    for sx, zc in flights(sgn):
        w = FLIGHT_HW + CHEEK
        a, b = sorted((sx * (plan.HW + 2), sx * (plan.HW - RUN - 0.5)))
        cuts.append(sbox(a, zc - w, b, zc + w))
    a, b = sorted((sgn * (plan.RN - 3.0), sgn * (plan.RN + RUN + 0.5)))
    cuts.append(sbox(-SF_HW - 6.0, a, SF_HW + 6.0, b))                     # the statue fountain and its two little flights
    return unary_union(cuts)


def banks(m, rim, cut):
    """Grass banks between the rim (y 0) and the floor's edge (y -DEPTH), with the cuts left open."""
    low = offset(rim, -RUN)
    n = len(rim)
    for i in range(n):
        j = (i + 1) % n
        q = [rim[i], rim[j], low[j], low[i]]
        ex, ez = rim[j][0] - rim[i][0], rim[j][1] - rim[i][1]; L = math.hypot(ex, ez)
        if L < 1e-6:
            continue
        nx, nz = -ez / L, ex / L
        mx = (low[i][0] + low[j][0] - rim[i][0] - rim[j][0]) / 2
        mz = (low[i][1] + low[j][1] - rim[i][1] - rim[j][1]) / 2
        if nx * mx + nz * mz < 0:
            nx, nz = -nx, -nz
        depth = max(nx * mx + nz * mz, 1e-3)

        def h(x, z):
            s = min(max(((x - rim[i][0]) * nx + (z - rim[i][1]) * nz) / depth, 0.0), 1.0)
            return -DEPTH * s
        for g in parts(Polygon(q).buffer(0).difference(cut)):
            if g.area < 0.05:
                continue
            face(m, 'bank', [(x, h(x, z), z) for x, z in list(g.exterior.coords)[:-1]], (mx, 3.0, mz))


def stair(m, x0, x1, z0, z1, y_top, y_bot, along, n=None):
    """A straight flight in the box x0..x1, z0..z1 from y_top at the start of `along` ('+x','-x','+z','-z') down to y_bot."""
    n = n or max(2, int(round((y_top - y_bot) / 0.5)))
    rise = (y_top - y_bot) / n
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        top = y_top - rise * i
        if along in ('+x', '-x'):
            a = x0 + (x1 - x0) * (t0 if along == '+x' else 0)
            b = x0 + (x1 - x0) * (t1 if along == '+x' else 1 - t0)
            if along == '-x':
                a = x1 - (x1 - x0) * t1; b = x1 - (x1 - x0) * t0
            m.box('staff', a, b, y_bot - 0.05, top, z0, z1)
        else:
            if along == '+z':
                a = z0 + (z1 - z0) * t0; b = z0 + (z1 - z0) * t1
            else:
                a = z1 - (z1 - z0) * t1; b = z1 - (z1 - z0) * t0
            m.box('staff', x0, x1, y_bot - 0.05, top, a, b)


def side_flights(m, sgn):
    for sx, zc in flights(sgn):
        xa, xb = sorted((sx * plan.HW, sx * (plan.HW - RUN)))
        stair(m, xa, xb, zc - FLIGHT_HW, zc + FLIGHT_HW, 0.0, -DEPTH, '-x' if sx > 0 else '+x', n=10)
        for k in (-1, 1):                                                   # cheek walls, with a pedestal at the top
            za, zb = sorted((zc + k * FLIGHT_HW, zc + k * (FLIGHT_HW + CHEEK)))
            poly = [(sx * (plan.HW + 0.5), 0.9), (sx * (plan.HW - RUN - 0.3), 0.9 - DEPTH + 0.3),
                    (sx * (plan.HW - RUN - 0.3), -DEPTH), (sx * (plan.HW + 0.5), -DEPTH)]
            m.prism('staff', poly, 'z', za, zb)
            lamp(m, sx * (plan.HW + 2.9), zc + k * (FLIGHT_HW + CHEEK + 1.6), lod=1)   # a lamp either side (00761, b228 00072)


# ---------------------------------------------------------------- furniture
def urn(m, x, y, z, s=1.0):
    m.cyl('staff', (x, y, z), (x, y + 0.35 * s, z), 0.45 * s, seg=12, cap='staff')
    m.cyl('staff', (x, y + 0.35 * s, z), (x, y + 0.6 * s, z), 0.25 * s, seg=12, cap='staff')
    m.cyl('staff', (x, y + 0.6 * s, z), (x, y + 1.1 * s, z), 0.65 * s, seg=14, cap='staff')
    m.cyl('staff', (x, y + 1.1 * s, z), (x, y + 1.5 * s, z), 0.85 * s, seg=14, cap='staff')


def pedestal(m, x, z, w=PED, h=PED_H, with_urn=True):
    hw = w / 2
    m.box('staff', x - hw - 0.15, x + hw + 0.15, 0, 0.35, z - hw - 0.15, z + hw + 0.15)
    m.box('staff', x - hw, x + hw, 0.35, h - 0.3, z - hw, z + hw)
    m.box('staff', x - hw - 0.15, x + hw + 0.15, h - 0.3, h, z - hw - 0.15, z + hw + 0.15)
    if with_urn:
        urn(m, x, h, z, 1.2)


def lamp(m, x, z, lod=0):
    """A spray lamp standard: the shared one (building-kit/furniture.py)."""
    spray_lamp(m, x, z, lod=lod)


def rim_line(rim, cut, sgn):
    """Pedestal places round the rim (1.6 ft back from the edge), skipping the cuts; with the rail segments."""
    ring = offset(rim, 1.6)
    line = LineString(ring + ring[:1])
    L = line.length
    pts = []
    n = int(L // PED_GAP)
    for i in range(n):
        p = line.interpolate(i * L / n)
        if cut.buffer(2.5).contains(Point(p.x, p.y)):
            continue
        pts.append((p.x, p.y))
    return pts, ring


def rails(m, pts, ring, cut):
    line = LineString(ring + ring[:1])
    s = sorted(line.project(Point(p)) for p in pts)
    L = line.length
    for a, b in zip(s, s[1:] + [s[0] + L]):
        if b - a > PED_GAP * 1.6:            # a cut between: no rail across it
            continue
        pa = line.interpolate(a % L); pb = line.interpolate(b % L)
        for y in (RAIL_Y, 1.0):
            m.cyl('rail', (pa.x, y, pa.y), (pb.x, y, pb.y), 0.12, seg=5, cap=None)


SF_HW = 7.0          # the statue fountain's half width


def statue_fountain(m, sgn):
    """The bison-and-lynx statue fountain at a garden's inner end (00788, Z01503): a staff block set in the bank,
    a shell basin on its face at the floor, a scalloped pool, short flights up either side; the animals on top."""
    zr = sgn * plan.RN                       # the rim at the apex of the curved end
    zf = sgn * (plan.RN + RUN)               # the floor
    za, zb = sorted((zr - sgn * 2.0, zf))
    m.box('staff', -SF_HW, SF_HW, -DEPTH, 3.2, za, zb)                       # the block, its face at the bank's toe
    m.box('staff', -SF_HW - 0.3, SF_HW + 0.3, 3.2, 3.8, za - 0.3, zb + 0.3)
    m.box('shade', -1.8, 1.8, -DEPTH + 2.2, -DEPTH + 4.8, *sorted((zf, zf - sgn * 0.6)))   # the niche
    m.cyl('staff', (0, -DEPTH + 1.2, zf + sgn * 1.1), (0, -DEPTH + 2.4, zf + sgn * 1.1), 1.4, seg=14, cap='staff')  # the shell bowl
    pool = Point(0, zf).buffer(1.0, 40)                                         # the shell-shaped basin (00761): wide and
    from shapely import affinity                                                # reaching well out into the garden
    pool = affinity.scale(pool, 13.0, 16.0).intersection(sbox(-14, *sorted((zf, zf + sgn * 17)), 14))
    ring = pool.difference(pool.buffer(-1.0))
    for g in parts(ring):
        flat(m, 'staff', g, -DEPTH + 1.2)
    flat(m, 'water', pool.buffer(-1.0), -DEPTH + 0.8)
    cx = list(pool.exterior.coords)
    for (x0, z0), (x1, z1) in zip(cx, cx[1:]):                               # the pool's kerb
        if abs(z0 - zf) < 0.01 and abs(z1 - zf) < 0.01:
            continue
        face(m, 'staff', [(x0, -DEPTH, z0), (x1, -DEPTH, z1), (x1, -DEPTH + 1.2, z1), (x0, -DEPTH + 1.2, z0)],
             (x0 + x1, 0, (z0 + z1) / 2 - zf))
    for sx in (-1, 1):                                                         # the flights either side, up to the court
        xa, xb = sorted((sx * SF_HW, sx * (SF_HW + 5.0)))
        stair(m, xa, xb, *sorted((zr, zf)), 0.0, -DEPTH, '+z' if sgn > 0 else '-z', n=10)
        wa, wb = sorted((sx * (SF_HW + 5.0), sx * (SF_HW + 6.0)))
        poly = [(zr - sgn * 0.5, 0.9), (zf + sgn * 0.3, 0.9 - DEPTH + 0.3), (zf + sgn * 0.3, -DEPTH), (zr - sgn * 0.5, -DEPTH)]
        m.prism('staff', poly, 'x', wa, wb)
        pedestal(m, sx * (SF_HW + 5.5), zr - sgn * 1.0)
    # a different group on each, settled by Z01503, which shows both: southeast, the bison on one knee over a lynx (AWC2876), its head to the left as seen from the garden; northwest, the bison down under two lynxes (00788), its head to the right
    f, h = (statues.bison_lynx, .15) if sgn > 0 else (statues.bison_two_lynxes, .13)
    f(m, 'statue', (0, 3.8, (za + zb) / 2), 1.0, 0 if sgn > 0 else 180, h=h)


FT_BASIN, FT_TIER, FT_BOWL = 8.4, 5.1, 2.4       # radii: basin, inner tier, bowl, as shares of the outer steps (00761 by day, Z01530 at night)
FT_TIER_Y, FT_BOWL_Y = 3.9, 7.3                   # tops of the inner tier and the bowl over the court (Z01530)


def central_fountain(m):
    """The octagonal stepped fountain (00761, Z01530): three steps, an eight-sided basin, an eight-sided inner tier with an
    overhanging rim, a panelled pedestal and a shallow bowl. Both rims hide a ring of bulbs (night-lights/)."""
    oct_ = [plan.from_world(*p) for p in list(plan._F.exterior.coords)[:-1]]
    R = plan.FOUNTAIN_R
    def ring(r):
        return Polygon([(x * r / R, z * r / R) for x, z in oct_])
    def side(g, y0, y1, two=False):
        c = list(g.exterior.coords)
        for (x0, z0), (x1, z1) in zip(c, c[1:]):
            face(m, 'staff', [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], (x0 + x1, 0, z0 + z1), two=two)
    def tub(r, t, y0, y1, lip=0.0):                                             # a hollow eight-sided wall with an overhanging rim
        for g in (ring(r), ring(r - t)): side(g, y0, y1, True)
        flat(m, 'staff', ring(r + lip).difference(ring(r - t)), y1)
        if lip:
            side(ring(r + lip), y1 - .4, y1, True); c0, c1 = (list(ring(q).exterior.coords) for q in (r + lip, r))
            for i in range(len(c0) - 1): face(m, 'staff', [(p[0], y1 - .4, p[1]) for p in (c0[i], c0[i + 1], c1[i + 1], c1[i])], (0, -1, 0))
    for r, y0, y1 in ((R + 3.0, 0.0, 0.45), (R + 1.8, 0.45, 0.9), (R + .6, 0.9, 1.35)):   # three steps (00761)
        flat(m, 'staff', ring(r), y1); side(ring(r), y0, y1)
    tub(FT_BASIN, .9, 1.35, 2.6, .25)
    flat(m, 'water', ring(FT_BASIN - .9), 2.2)
    tub(FT_TIER, .6, 2.0, FT_TIER_Y, .45)
    flat(m, 'water', ring(FT_TIER - .6), FT_TIER_Y - .3)
    for r, y0, y1 in ((1.9, FT_TIER_Y - .4, FT_TIER_Y + .3), (1.5, FT_TIER_Y + .3, 5.9), (1.85, 5.9, 6.25)):   # the pedestal: foot, die, cap
        side(ring(r), y0, y1); flat(m, 'staff', ring(r), y1)
    m.cyl('staff', (0, 6.25, 0), (0, 6.6, 0), 0.8, seg=12, cap=None)
    for (r0, y0), (r1, y1) in zip(((.8, 6.5), (1.7, 6.7), (2.15, 7.0)), ((1.7, 6.7), (2.15, 7.0), (2.2, FT_BOWL_Y))):   # the bowl
        t = np.linspace(0, 2 * math.pi, 21)
        for u, v in zip(t, t[1:]): face(m, 'staff', [(r0 * math.cos(u), y0, r0 * math.sin(u)), (r0 * math.cos(v), y0, r0 * math.sin(v)), (r1 * math.cos(v), y1, r1 * math.sin(v)), (r1 * math.cos(u), y1, r1 * math.sin(u))], (math.cos((u + v) / 2), -.5, math.sin((u + v) / 2)), two=True)
    m.cyl('staff', (0, FT_BOWL_Y - .15, 0), (0, FT_BOWL_Y, 0), FT_BOWL + .2, seg=20, cap='staff'); m.cyl('water', (0, FT_BOWL_Y, 0), (0, FT_BOWL_Y + .03, 0), FT_BOWL - .2, seg=20, cap='water')
    for x, z in ring(R + 3.0).exterior.coords[:-1]:                             # round posts at the outer step's corners
        k = (R + 2.6) / (R + 3.0)
        m.cyl('staff', (x * k, 0, z * k), (x * k, 2.4, z * k), 0.55, seg=10, cap='staff')
        m.cyl('staff', (x * k, 2.4, z * k), (x * k, 2.8, z * k), 0.4, seg=10, cap='staff')


def sacagawea(m):
    """Sacagawea and Jean-Baptiste (Alice Cooper; unveiled July 6 1905) in bronze on a tall flared pedestal on a round lawn (the trace)."""
    x, z = plan.SACAGAWEA
    flat(m, 'grass', Point(x, z).buffer(plan.SACAGAWEA_R, 48), 0.25)
    c = list(Point(x, z).buffer(plan.SACAGAWEA_R, 48).exterior.coords)
    for (x0, z0), (x1, z1) in zip(c, c[1:]):
        face(m, 'staff', [(x0, 0, z0), (x1, 0, z1), (x1, 0.25, z1), (x0, 0.25, z0)], (x0 - x + x1 - x, 0, z0 - z + z1 - z))
    statues.flared(m, 'staff', x, .25, z, 9.6, 6.4, 10.3, foot=.9)              # LoC 2022653973, against the man beside it: about 11 ft
    m.box('staff', x - 2.4, x + 2.4, 10.55, 11.6, z - 2.4, z + 2.4)
    m.box('bronze', x - 1.2, x + 1.2, 8.1, 9.8, z - 3.32, z - 3.18)             # the plaque
    statues.sacagawea(m, 'bronze', (x, 12.0, z), 1.55, 180, h=.11)              # she faces the lake, the gardens behind her (JWpic-000141)


REMINGTON = (0.0, 337.0)    # on the axis beyond the southeast end: its lawn's bollards in Z01503 (r 45) and b228 00072 (r 34), 2026-12-22
REM_R = 41.0
COURT_END = 368.0           # the level court's southeast edge, the boulevard's side


def remington(m):
    """Remington's 'Coming Through the Rye' (four cowboys at the gallop) on a round lawn ringed by bollards and chain."""
    x, z = REMINGTON
    flat(m, 'grass', Point(x, z).buffer(REM_R, 64), 0.75)                    # over the draped walks (0.6 over the ground)
    N = 16                                                                      # about 17 ft apart, 3 ft high (Z01503)
    for k in range(N):
        a = 2 * math.pi * k / N
        bx, bz = x + (REM_R + 1.0) * math.cos(a), z + (REM_R + 1.0) * math.sin(a)
        m.cyl('staff', (bx, 0, bz), (bx, 3.2, bz), 0.62, seg=10, cap='staff')
        a2 = 2 * math.pi * (k + 1) / N
        cx2, cz2 = x + (REM_R + 1.0) * math.cos(a2), z + (REM_R + 1.0) * math.sin(a2)
        mx, mz = (bx + cx2) / 2, (bz + cz2) / 2                                  # the chain sags between them
        m.cyl('lamp', (bx, 2.9, bz), (mx, 2.0, mz), 0.06, seg=4, cap=None); m.cyl('lamp', (mx, 2.0, mz), (cx2, 2.9, cz2), 0.06, seg=4, cap=None)
    statues.flared(m, 'staff', x, .15, z, 16.6, 14.6, 5.9, 10.5, 8.7, foot=.7)   # LoC 2022654057; its size from Z01503 and b228 00072
    m.box('staff', x - 6.7, x + 6.7, 6.05, 7.3, z - 3.8, z + 3.8)
    statues.rye(m, 'statue', (x, 7.3, z + .6), 1.15, 0, h=.15)                   # galloping away from the gardens


# ---------------------------------------------------------------- build
def build():
    m = Mesh(MATS)
    G = {k: clean(v) for k, v in plan.gardens().items()}
    court = sbox(-plan.HW - 60, -plan.ZF - 70, plan.HW + 60, COURT_END)
    for g in G.values():
        court = court.difference(Polygon(g))
    flat(m, 'ground', court, -0.02)
    rims = unary_union([Polygon(g) for g in G.values()])
    # the walk round the gardens, a shade over the draped walks (0.6 ft over the ground), easing down to the rim
    inner = rims.buffer(4.0, join_style='mitre')
    flat(m, 'apron', rims.buffer(APRON, join_style='mitre').difference(inner), 0.64)
    for t in constrained_delaunay_triangles(inner.difference(rims)).geoms:
        p = [np.array((x, 0.03 if rims.distance(Point(x, z)) < 1.0 else 0.64, z)) for x, z in list(t.exterior.coords)[:3]]
        m.poly('apron', p if np.cross(p[1] - p[0], p[2] - p[0])[1] > 0 else p[::-1])
    for sgn, rim in G.items():
        floor, walks, lawn, bed, cc = layout(sgn, rim)
        flat(m, 'walk', walks, -DEPTH)
        flat(m, 'grass', lawn, -DEPTH)
        flat(m, 'bed', bed, -DEPTH + 0.15)
        cut = notches(sgn)
        banks(m, rim, cut)
        side_flights(m, sgn)
        statue_fountain(m, sgn)
        pts, ring = rim_line(rim, cut, sgn)
        lamps = [(sx * (plan.HW + 2.9), sgn * (plan.ZN + 1.5)) for sx in (-1, 1)] + [(sx * (plan.HW + 4.5), sgn * (plan.ZF + 1.0) + (-4.0 if sgn < 0 else 3.5)) for sx in (-1, 1)]   # the four corners (Z01530, Z01553)
        near = lamps + [(sx * (plan.HW + 2.9), zc + k * (FLIGHT_HW + CHEEK + 1.6)) for sx, zc in flights(sgn) for k in (-1, 1)]
        for x, z in pts:
            if min(math.hypot(x - a, z - b) for a, b in near) > 5.0:
                pedestal(m, x, z)
        rails(m, pts, ring, cut)
        for x, z in lamps:
            lamp(m, x, z)
    central_fountain(m)
    sacagawea(m)
    remington(m)
    return m


if __name__ == '__main__':
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh = build()
    for P, _, _ in mesh.parts.values():                   # the whole court lies on its slope (about 1 in 100)
        for p in P:
            p[:, 1] += court.SX * p[:, 0] + court.SZ * p[:, 2]
    tris, nbytes = write_glb(mesh, out / 'sunken_gardens.glb', 0.0, 'SunkenGardens1905', 'sunken-gardens-model/build_gardens.py')
    print(f'sunken_gardens.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')
    oe, on = plan.ORIGIN
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': oe, 'origin_n': on,
          'origin_note': 'GLB origin = model (x 0, z 0) at the court level: the centre of the traced fountain',
          'rotation_ccw_deg': plan.ROT,
          'glb_axes': 'GLB +X = model X (northeast, across the gardens), +Y up, +Z = model Z (southeast along the axis). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'grade_plane_2913': court.plane_2913(), 'grade_order': 3,
          'sunken_ft': DEPTH, 'bank_run_ft': RUN, 'apron_ft': APRON, 'grade_ft': GRADE,
          'grade_note': 'the court at the fountain; it slopes by grade_plane_2913 (sunken-gardens-model/scripts/court.py)',
          'grade_polygons_2913': [[[round(v, 2) for v in plan.to_world(x, z)] for x, z in [(-plan.HW - 60, -plan.ZF - 70), (plan.HW + 60, -plan.ZF - 70), (plan.HW + 60, COURT_END), (-plan.HW - 60, COURT_END)]],
                                  [[round(v, 2) for v in plan.to_world(REMINGTON[0] + (REM_R + 4) * math.cos(t), REMINGTON[1] + (REM_R + 4) * math.sin(t))] for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]],
          'grade_note2': 'the graded court: viewers level their (pre-fair) terrain to grade_ft here, feathered outside it',
          'cut_polygons_2913': [[[round(v, 2) for v in plan.to_world(x, z)] for x, z in clean(r)] for r in plan.gardens().values()]}
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    print('placement written')

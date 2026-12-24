"""The Grand Stairway from the bandstand plaza up to Lake View Terrace (ground plan 88 'Terrace Steps'), on the
Sunken Gardens' axis (model x = 0). Imported by build_lakefront.py; feet, model frame (frame.py), y above the plaza.

Read from (lakefront-model/README.md):
- the Official Ground Plan: the sequence of flights and landings and their order up the slope;
- Sanborn sheet 1: Gray Boulevard crossing the axis between z ~150 and ~195, circled 40; 'Terraced Slope for Seats'
  below it; Lake View Terrace at the top (the court graded at 85.5 for the Sunken Gardens);
- UO PH037 b216 00922 (from the bandstand, 4 Apr 1905):
  - the lower flight (about 26 steps) between solid cheek walls, urns on its foot pedestals, spray lamps at its head;
  - the curved staff parapets either side of its head, with lamps on their end pedestals;
  - the boulevard;
  - the semicircular balustraded front with twin curved flights round it, lamps at their feet and heads;
  - the upper flights between cheek walls with lamps at the landings.
- the author's lantern slide (summer 1905, from in front of the Utah Building): the upper flights and landings along the
  axis (2026-12-22; before that the upper half stood 30-60 ft too far down the slope, its landings' lengths assumed);
- 00870 (21 Mar 1905, from Government Island) and 00718 (2 Feb 1905) for the whole slope and the curved parapet.
Re-measured 2026-12-23 (scripts/stair_tri.py, stair_tri3.py, stair_road.py): 00922, b225 00025 and b228 00027 solved together, 1-2 px; the lamps
and urns are mirrored pairs whose x, level and z are free. The bandstand, left out, comes back at 0.999 of its size in 00027. Before that the
stair hung on a camera assumed to stand on the old bandstand's roof, and stood 29 ft too near the lake at its foot, 7 ft at the viewpoint.
- lower flight z 109-135, 12 in treads as before, ~29.6 wide; the court climbs 40 -> 42.2; parapet ends x 48.4, z 157.4;
- the viewpoint's front is a shallow arc (radius ~18), its floor at 48.8; the twin flights' lamps x 47.9, z 213.5;
- a flight of 14 up from it (urns at its foot, z 243; lamps at its head, z 260) to the ROAD, which crosses the stair at ~55 between z 260 and 298:
  the ground plan draws that order; it was modelled below the flight, at 48;
- urns at z 298, 19 risers to the platform at 64 (lamps z 323), then 15 and 32 as the slide has them, risers ~5 1/4 in throughout.
The upper half again, 2026-12-23 (scripts/stair_top.py): A2004-002.781 and 00922 solved together, with the Agricultural dome, the Foreign towers and the
lamps above as known points. Both make the platform ~58 ft long, not 28; everything above it stands ~33 ft farther up the slope, as the ground plan draws
it. Same counts of steps. The round landing's bays are half rounds open to it, from the front lamps back to a low end block (781, 922, 00799 and the ground
plan); the walks come in behind the blocks, and at the platform behind its two side walls.
Still assumed: the number of the twin flights' risers and their sweep.
"""
import math

import numpy as np

from mesh import newell

GRADE = 21.0
# ---- levels (ft, city datum) and positions along the axis (model z, ft)
Y_FORE0, Y_L0, Y_BLVD, Y_CT, Y_VIEW, Y_ROAD, Y_TERR = 25.5, 27.3, 40.0, 42.2, 48.8, 55.2, 85.5      # Y_CT: the court at the twin flights' feet; Y_ROAD: the road crossing
Z_PLAZA = 31.0                         # the plaza's back edge (the author's trace)
W_L, W_U, T = 29.6, 29.0, 2.0          # lower / upper flight widths between the cheek walls; wall thickness
N_L, TREAD_L = 26, 1.0                 # the lower flight (00922: 26 steps)
Z_L0 = 109.3                           # its foot
Z_L1 = Z_L0 + N_L * TREAD_L            # its head
PE = (48.4, 157.4)                     # the parapets' end lamps. The parapets run a little way along the flight's head,
X_PE = 22.0                            # then back in a quarter ellipse to them (the same curve in 00025 and 00922)
R_VP, Z_VC = 18.0, 223.5               # the viewpoint: an arc of this radius, between corner lamps at this z
Z_VP = Z_VC + 5.2                      # its centre
A_VP = math.acos(5.2 / R_VP)           # half the arc
X_VC = R_VP * math.sin(A_VP)           # its corners
N_SF = 14                              # the side flights' risers, 42.2 up to 48.8 (~14 from the spacing in 00922)
Z_FOOT = 212.5                         # wrapping from their feet back and in onto the upper level
SF_IN0, SF_IN1, SF_OUT, SF_OUT1, SF_L = 27.0, X_VC + .6, 45.5, 18.0, 29.5      # inner foot and head (x), outer foot and head (x), the outer wall's sweep back (z)
Z_U0 = 245.0                           # the first upper flight's foot
UPPER = [                              # (kind, z1, level at z1, risers)
    ('flight', 259.3, Y_ROAD, 14),
    ('landing', 298.5, 55.5, 0),           # the road crossing (gravel: surfaces.py)
    ('flight', 321.0, 63.9, 19),
    ('landing', 379.0, 64.3, 0),               # the platform, the walk crossing at its back
    ('flight', 396.5, 71.0, 15),
    ('landing', 446.5, 71.0, 0),               # the round landing, with side bays (00027 71; 00922 71-73)
    ('flight', 477.0, Y_TERR, 32),             # the top flight to Lake View Terrace
    ('landing', 493.0, Y_TERR, 0),             # the head on the terrace
]
J_CROSS, J_FIRST, J_ROUND, J_TOP = 1, 3, 5, 7
BAY = (400.0, 428.5)                   # the round landing's bays: from the front lamps to the end blocks
BLOCK = {3: 360.0, 5: 428.5}           # the blocks that end the side walls (781); the walks pass behind them
Z_HEAD = 477.0                         # the top flight's last riser
RAIL_R, RAIL_X, RAIL_OUT = 145.0, 17.0, 124.0   # the terrace balustrade: one arc from the stair's head to the statue (b225 00912: scaled from the people and the
                                       # pedestals on the level gravel, it starts within a foot of this head and swings back ~47-60 ft over ~120 ft of rail)


def rail_line(s, n=40, d=0.0):
    """The balustrade's line on side s, from the stair's cheek to the statue: [(x, z)]."""
    t = np.linspace(0, math.asin((RAIL_OUT - RAIL_X) / RAIL_R), n)
    return [(s * (RAIL_X + (RAIL_R - d) * math.sin(a)), Z_HEAD + 1.6 + RAIL_R - (RAIL_R - d) * math.cos(a)) for a in t]


def parapet(s):
    """The staff parapet either side of the lower flight's head: straight out, then a quarter ellipse back to its end lamp."""
    z0 = Z_L1 + 1.0; a, b = PE[0] - X_PE, PE[1] - z0
    return [(s * (W_L / 2 + T), z0)] + [(s * (X_PE + a * math.sin(math.pi / 2 * i / 12)), z0 + b - b * math.cos(math.pi / 2 * i / 12)) for i in range(13)]


def court_y(z):
    return float(np.interp(z, (Z_L1 + 1, Z_FOOT), (Y_BLVD, Y_CT)))


def vp_arc(r, n=18, a=None):
    """The viewpoint's front at radius r: [(x, z)]."""
    return [(r * math.sin(t), Z_VP - r * math.cos(t)) for t in np.linspace(-(a or A_VP), a or A_VP, n + 1)]


def inner(t):
    return SF_IN1 + (SF_IN0 - SF_IN1) * math.cos(t * math.pi / 2), Z_FOOT + (Z_VC + .5 - Z_FOOT) * math.sin(t * math.pi / 2)


def outer(t):
    return SF_OUT1 + (SF_OUT - SF_OUT1) * math.cos(t * math.pi / 2), Z_FOOT + SF_L * math.sin(t * math.pi / 2)


def layout():
    """The upper stair as [(kind, z0, z1, y0, y1)] in absolute levels."""
    out, z, y = [], Z_U0, Y_VIEW
    for kind, z1, y1, n in UPPER:
        out.append((kind, z, z1, y, y1)); z, y = z1, y1
    return out


def stair_profile():
    """The walking surface along the axis: [(z, level)] from the plaza to the terrace."""
    prof = [(Z_PLAZA, Y_FORE0), (Z_L0, Y_L0), (Z_L1, Y_BLVD), (Z_FOOT, Y_CT), (Z_VC + 1.0, Y_CT), (Z_VC + 10.0, Y_VIEW), (Z_U0, Y_VIEW)]
    for kind, z0, z1, y0, y1 in layout():
        prof.append((z1, y1))
    prof.append((prof[-1][0] + 20.0, Y_TERR))
    return prof


# ---------------------------------------------------------------- mesh helpers
def hexa(m, mat, bot, top):
    """A closed solid from a bottom quad and a top quad (4 (x, y, z) each, same order); faces turned outward."""
    P = [np.array(p, float) for p in list(bot) + list(top)]
    ctr = np.mean(P, axis=0)
    faces = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    for f in faces:
        q = np.array([P[i] for i in f])
        nv = newell(q)
        if np.linalg.norm(nv) < 1e-9:
            continue
        if np.dot(nv, q.mean(axis=0) - ctr) < 0:
            q = q[::-1]
        m.poly(mat, list(q))


def box(m, mat, x0, x1, y0, y1, z0, z1):
    hexa(m, mat, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
         [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)])


def slab(m, mat, a, b, w, ya0, ya1, yb0, yb1):
    """A wall along a->b (x, z) of thickness w, bottom/top ya0/ya1 at a and yb0/yb1 at b."""
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * w / 2
    p = [a - n, b - n, b + n, a + n]
    ys0, ys1 = [ya0, yb0, yb0, ya0], [ya1, yb1, yb1, ya1]
    hexa(m, mat, [(q[0], y, q[1]) for q, y in zip(p, ys0)], [(q[0], y, q[1]) for q, y in zip(p, ys1)])


def balustrade(m, path, ys, mat='wall', h=3.0, w=1.1, every=1.0):
    """A staff balustrade along a polyline path [(x, z)] with base levels ys: base course, balusters, rail."""
    for (a, b), (ya, yb) in zip(zip(path, path[1:]), zip(ys, ys[1:])):
        slab(m, mat, a, b, w, ya, ya + 0.6, yb, yb + 0.6)
        slab(m, mat, a, b, w * 1.05, ya + h - 0.45, ya + h, yb + h - 0.45, yb + h)
        L = math.dist(a, b)
        k = max(1, int(L / every))
        for i in range(k):
            t = (i + 0.5) / k
            x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            y = ya + (yb - ya) * t
            m.cyl(mat, (x, y + 0.6, z), (x, y + h - 0.45, z), 0.2, seg=5, cap=None)


def urn(m, x, z, y0, mat='wall', big=False):
    """A garden urn on a pedestal top: foot, bowl, lip. big: the two at the lower flight's foot, 4.6 ft across the lip (00922)."""
    P = ((0., .45, 1.05), (.45, 1.3, .6), (1.3, 2.1, 1.0), (2.1, 3.3, 1.5), (3.3, 3.6, 1.6), (3.6, 4.6, 1.2), (4.6, 5.0, 1.7), (5.0, 5.4, 2.3)) if big else \
        ((0.0, 0.35, 0.55), (0.35, 0.9, 0.3), (0.9, 1.5, 0.95), (1.5, 2.2, 1.25), (2.2, 2.45, 1.45))
    for (a, b, r) in P:
        m.cyl(mat, (x, y0 + a, z), (x, y0 + b, z), r, seg=14 if big else 10, cap=mat)


# ---------------------------------------------------------------- the parts
def flight(m, z0, z1, y0, y1, w, n, cheeks=True, mat='step'):
    """A straight flight up +z between cheek walls (y absolute)."""
    rz, ry = (z1 - z0) / n, (y1 - y0) / n
    base = y0 - 3.0 - GRADE
    for i in range(n):
        box(m, mat, -w / 2, w / 2, base, y0 + (i + 1) * ry - GRADE, z0 + i * rz, z0 + (i + 1) * rz)
    if cheeks:
        for s in (-1, 1):
            x = s * (w / 2 + T / 2)
            slab(m, 'wall', (x, z0), (x, z1), T, y0 - 4.0 - GRADE, y0 + 3.0 - GRADE, y1 - 4.0 - GRADE, y1 + 3.0 - GRADE)


def landing(m, z0, z1, y0, y1, w, mat='step', walls=None):
    """A landing, level or gently sloping, with cheek walls over the z ranges in walls (default: all of it)."""
    b = min(y0, y1) - 3.0 - GRADE; h = w / 2
    hexa(m, mat, [(-h, b, z0), (h, b, z0), (h, b, z1), (-h, b, z1)], [(-h, y0 - GRADE, z0), (h, y0 - GRADE, z0), (h, y1 - GRADE, z1), (-h, y1 - GRADE, z1)])
    for a, c in ([(z0, z1)] if walls is None else walls):
        ya, yc = (float(np.interp(v, (z0, z1), (y0, y1))) - GRADE for v in (a, c))
        for s in (-1, 1):
            x = s * (w / 2 + T / 2)
            slab(m, 'wall', (x, a), (x, c), T, ya - 4.0, ya + 3.0, yc - 4.0, yc + 3.0)


def pedestal(m, x, z, y, side=3.6, h=4.6):
    box(m, 'wall', x - side / 2, x + side / 2, y - 1.0 - GRADE, y + h - GRADE, z - side / 2, z + side / 2)
    box(m, 'wall', x - side / 2 - 0.3, x + side / 2 + 0.3, y + h - GRADE, y + h + 0.4 - GRADE, z - side / 2 - 0.3, z + side / 2 + 0.3)
    return y + h + 0.4


def build_stairway(m, lamp):
    """lamp(m, x, z, y_model) places a spray lamp standard. Returns the lamp spots."""
    spots = []
    # the lower flight, its foot pedestals with urns, its head
    flight(m, Z_L0, Z_L1, Y_L0, Y_BLVD, W_L, N_L)
    for s in (-1, 1):
        top = pedestal(m, s * 17.3, Z_L0 + 1.0, Y_L0, side=6.0, h=5.8); box(m, 'wall', s * 17.3 - 3.35, s * 17.3 + 3.35, Y_L0 - 1 - GRADE, Y_L0 + .9 - GRADE, Z_L0 - 2.35, Z_L0 + 4.35)
        urn(m, s * 17.3, Z_L0 + 1.0, top - GRADE, big=True)
        spots.append((s * 17.2, 134.9, Y_BLVD))
    # the parapets: straight out from the flight's head, then a quarter circle back to end pedestals with lamps
    for s in (-1, 1):
        pts = parapet(s)
        for a, b in zip(pts, pts[1:]):
            ya, yb = court_y(a[1]) - GRADE, court_y(b[1]) - GRADE
            slab(m, 'wall', a, b, 1.6, ya - 9.0, ya + 2.6, yb - 9.0, yb + 2.6)
            slab(m, 'wall', a, b, 2.0, ya + 2.6, ya + 3.0, yb + 2.6, yb + 3.0)
        spots.append((s * PE[0], PE[1], court_y(PE[1])))
    # the gravel round the stair (the foot's bay, the boulevard court, the cross road, the terrace) is drawn with the walks: surfaces.py.
    # Here only the floor behind the plinth
    fl = [(SF_IN0 * math.sin(t), Z_FOOT - 7.0 * math.cos(t) ** 2) for t in np.linspace(-math.pi / 2, math.pi / 2, 17)] + [(SF_IN0, Z_VC), (-SF_IN0, Z_VC)]
    for a, b in zip(fl, fl[1:] + fl[:1]):
        q = [np.array((x, Y_CT + .2 - GRADE, z)) for x, z in ((0.0, Z_FOOT + 4), a, b)]
        if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0: q[1], q[2] = q[2], q[1]
        m.add('gravel', q, [(0, 1, 0)] * 3, [0, 1, 2])
    # the viewpoint: a shallow arc jutting from the upper level (48.8) over the sunken court; a staff wall round it with
    # a base course, cornice and medallions (00922), a balustrade along its rim, corner pedestals where it meets the level
    arc = vp_arc(R_VP)
    for a, b in zip(arc, arc[1:]):
        for t, y0, y1 in ((1.6, Y_CT - 3, Y_VIEW), (2.2, Y_CT, Y_CT + .8), (2.2, Y_VIEW - .8, Y_VIEW)): slab(m, 'wall', a, b, t, y0 - GRADE, y1 - GRADE, y0 - GRADE, y1 - GRADE)
    for k in (-1, 1):
        ph = math.radians(30 * k)
        nrm = np.array([math.sin(ph), 0, -math.cos(ph)])
        c = np.array([(R_VP + 0.85) * math.sin(ph), Y_CT + 3.6 - GRADE, Z_VP - (R_VP + 0.85) * math.cos(ph)])
        m.cyl('wall', tuple(c - nrm * 0.05), tuple(c + nrm * 0.25), 1.4, seg=12, cap='wall')
    for a, b in zip(arc, arc[1:]):                                  # its floor
        q = [np.array((0.0, Y_VIEW + .16 - GRADE, Z_VC + .05)), np.array((a[0], Y_VIEW + .16 - GRADE, a[1])), np.array((b[0], Y_VIEW + .16 - GRADE, b[1]))]
        if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
            q[1], q[2] = q[2], q[1]
        m.add('gravel', q, [(0, 1, 0)] * 3, [0, 1, 2])
    rim = vp_arc(R_VP - .3, 14, A_VP - .1)
    balustrade(m, rim, [Y_VIEW - GRADE] * len(rim))
    for k in (-1, 1):
        spots.append((k * 16.5, Z_VC, Y_VIEW))                      # its corner lamps (AM00165; not up yet in 00922)
    # the sunken court round it at the court's level, closed in front by a low curved plinth between the
    # flights' inner feet
    plinth = [(SF_IN0 * math.sin(t), Z_FOOT - 7.0 * math.cos(t) ** 2) for t in np.linspace(-math.pi / 2, math.pi / 2, 17)]
    for a, b in zip(plinth, plinth[1:]):
        slab(m, 'wall', a, b, 1.4, Y_CT - 1.0 - GRADE, Y_CT + 1.7 - GRADE, Y_CT - 1.0 - GRADE, Y_CT + 1.7 - GRADE)
    # the twin flights: from their feet at the front, wrapping back and in onto the upper level beside the viewpoint;
    # each tread spans from the inner curve (balustrade) to the outer curve (wall), so they are walkable winders
    for s_ in (-1, 1):
        for i in range(N_SF):
            ta, tb = i / N_SF, (i + 1) / N_SF
            y = Y_CT + (i + 1) * (Y_VIEW - Y_CT) / N_SF - GRADE
            q = [inner(ta), outer(ta), outer(tb), inner(tb)]
            q = [(s_ * x, z) for x, z in q]
            hexa(m, 'step', [(x, Y_CT - 3 - GRADE, z) for x, z in q], [(x, y, z) for x, z in q])
        ts = np.linspace(0, 1, 13)
        lv = [Y_CT + (Y_VIEW - Y_CT) * t - GRADE for t in ts]
        ip = [(s_ * (inner(t)[0] - 0.6), inner(t)[1] - 0.3) for t in ts]
        balustrade(m, ip, lv)
        for (a, b), ya, yb in zip(zip(ip, ip[1:]), lv, lv[1:]):          # the wall under it, down to the court
            slab(m, 'wall', a, b, 1.0, Y_CT - 3 - GRADE, ya, Y_CT - 3 - GRADE, yb)
        pedestal(m, s_ * (SF_IN0 - 0.6), Z_FOOT, Y_CT, side=2.8, h=3.8)
        op = [(s_ * (outer(t)[0] + 0.8), outer(t)[1] + 0.2) for t in ts]
        for (a, b), ya, yb in zip(zip(op, op[1:]), lv, lv[1:]):
            slab(m, 'wall', a, b, 1.4, Y_CT - 3 - GRADE, ya + 2.6, Y_CT - 3 - GRADE, yb + 2.6)
        spots.append((s_ * 47.9, Z_FOOT + 1., Y_CT))        # the lamps on the outer foot pedestals
    # the upper level (48.8): behind the viewpoint between the flights' heads
    box(m, 'gravel', -SF_OUT1 - .1, SF_OUT1 + .1, Y_VIEW - 2.0 - GRADE, Y_VIEW + .16 - GRADE, Z_VC + 0.01, Z_U0 + .5)
    for s in (-1, 1):                                               # urns at the foot of the flight up to the road, and at the next one's across it (00025)
        for z, y in ((Z_U0 - 1.6, Y_VIEW), (UPPER[J_CROSS][1] - .8, UPPER[J_CROSS][2])): q = pedestal(m, s * 16.8, z, y, side=4.2, h=3.8); urn(m, s * 16.8, z, q - GRADE)
    # the upper flights and landings
    lay = layout()
    for j, (kind, z0, z1, y0, y1) in enumerate(lay):
        if j == J_CROSS: spots += [(s * 17.0, 260.1, Y_ROAD) for s in (-1, 1)]
        if j in (J_TOP, J_CROSS): continue                                             # the terrace itself, gravel to the top riser (surfaces.py)
        if kind == 'flight':
            flight(m, z0, z1, y0, y1, W_U, UPPER[j][3])
        else:
            landing(m, z0, z1, y0, y1, W_U, walls=[(z0, BLOCK[j])] if j == J_FIRST else [(z0, BAY[0])])
            spots += [(s * 17.0, 322.8, y0) for s in (-1, 1)] if j == J_FIRST else [(s * 18.0, zl, y0) for s in (-1, 1) for zl in (BAY[0] + 2.2, z1 + 0.5)]      # (three photos; 781)
            for s in (-1, 1):                                               # the low blocks that end the side walls, and those at the next flight's foot
                for z, yb in ((BLOCK[j], y0), *([(z1 + 1.0, y1)] if j == J_FIRST else [])): box(m, 'wall', *sorted((s * 14.3, s * 18.3)), yb - 4 - GRADE, yb + 3.6 - GRADE, z - 2.2, z + 2.2); box(m, 'wall', *sorted((s * 14.0, s * 18.6)), yb + 3.6 - GRADE, yb + 4.0 - GRADE, z - 2.5, z + 2.5)
            if j == J_ROUND:                                                # the round landing's side bays
                zc, rb, rz = sum(BAY) / 2, 13.5 - .8, (BAY[1] - BAY[0]) / 2
                for s in (-1, 1):
                    pts = [(s * (W_U / 2 + T + rb * math.sin(math.radians(a))), zc - rz * math.cos(math.radians(a)))
                           for a in range(0, 181, 15)]
                    for a, b in zip(pts, pts[1:]):
                        slab(m, 'wall', a, b, 1.6, y0 - 4 - GRADE, y0 + 3 - GRADE, y0 - 4 - GRADE, y0 + 3 - GRADE)
                    for a, b in zip(pts, pts[1:]):
                        q = [np.array((s * (W_U / 2), y0 - GRADE, zc)), np.array((a[0], y0 - GRADE, a[1])),
                             np.array((b[0], y0 - GRADE, b[1]))]
                        if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
                            q[1], q[2] = q[2], q[1]
                        m.add('step', q, [(0, 1, 0)] * 3, [0, 1, 2])
    # the terrace balustrade: a pedestal every ~17 ft, every other one with a lamp, from the stair's head to the statue (b225 00912)
    for s in (-1, 1):
        P = rail_line(s, 8); D = rail_line(s, 43); y = Y_TERR - GRADE
        slab(m, 'wall', (s * (W_U / 2 + T / 2), Z_HEAD - .5), D[0], T, y - 4, y + 3, y - 4, y + 3)
        balustrade(m, D, [y] * len(D), h=3.1, every=1.3)
        for a, b in zip(D, D[1:]): slab(m, 'wall', a, b, .9, y - 3.0, y + .1, y - 3.0, y + .1)      # its footing, down the bank
        spots += [(s * (abs(P[0][0]) + 1.6), P[0][1] + .2, Y_TERR)] + [(x, z, Y_TERR) for x, z in P[2:7:2]]
        for x, z in P[1:7:2]: pedestal(m, x, z, Y_TERR, side=3.0, h=3.3)
    for x, z, y in spots:
        lamp(m, x, z, y - GRADE)
    return spots

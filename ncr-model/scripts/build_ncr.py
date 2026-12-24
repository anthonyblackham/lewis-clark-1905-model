"""Parametric model of the National Cash Register Company's pavilion (expo feature 56, ground plan no. 112), fair-time.

Plan: the June 1905 Sanborn outline (scripts/plan.py, IoU 0.99): a block 45.8 x 38.7 ft, a strip 18.8 ft wide along
the north-east side running 12.9 ft past the back (the motion-picture room), and an open semicircular Ionic colonnade
on the front (north-west) side.
Heights: a joint camera match of UO PH037 b216_00597 (from the north-east) and b216_00905 (from the west),
data/fitted_dims.json, measured up from the floor; the floor is FLR ft above the ground. Checks: the dome springs
26.3 ft above the ground (Sanborn: 26 ft); the dome is 30 ft across and the louvred drum tops out 37 ft up, as the
standing building measures in today's lidar (dome 32.6 ft across, 37.4 ft; the small dome and lantern are gone).
Four columns, at 0, 60, 120 and 180 degrees round the colonnade (the match tried a fifth at 90; the author's reading of
00597 has the entrance bay open). A low boardwalk runs from the entrance steps out to the Louis and Clark Boulevard.

Frame (feet): x = plan u (along the front, toward the north-east), y up from the ground, z = plan v (toward the back).
Writes ../out/ncr.glb and ../out/placement.json. GLB in metres, origin = plan (0, 0) on the ground.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box
from shapely.geometry.polygon import orient

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
from furniture import sphere, tube  # noqa: E402
import plan  # noqa: E402

D = json.load(open(ROOT / 'data' / 'fitted_dims.json'))
GRADE = 85.8                 # city datum: the avenue at 88 (Sanborn), about 2 ft over the building's foot in 00597 and 00905
FLR = 2.5                    # floor above the ground (00597: about 2.5 ft of skirting under the plinth)
W, DB, US, DS = plan.W, plan.D, plan.STRIP[0], plan.DS
AF = FLR + 11.7              # architrave foot (probe, 00597)
CR = FLR + 14.2              # cornice crown
PP = FLR + D['PP']           # parapet top
RF = PP - 0.5                # roof inside the parapet
CC = FLR + D['CC']           # column capital tops
PT = FLR + D['PT']           # pedestal tops
CU, RA, RB = plan.ARC_C, D['RA'], D['RB']     # colonnade: column centres on a half-ellipse round (CU, 0)
COLS = [0, 60, 120, 180]                       # no column at 90: the entrance bay is open (author, 00597)
RAILED = [(0, 60), (120, 180)]                 # the end bays have the X railing; the middle two are the entrance
DU, VC = 23.4, 24.5                            # dome axis (camera_match FIXED)
AT = FLR + 23.0              # attic top
SPR = FLR + 23.8             # dome springing
DR, DT = 15.1, FLR + D['DT'] # dome radius at the springing; top of the dome (foot of the louvred drum)
LR, LT2 = 5.8, FLR + D['D2'] # louvred drum: corner radius, top
SR, ST = 5.0, FLR + D['D3']  # small dome radius, top (lantern foot)
NR, NT = 1.35, FLR + D['LT'] # lantern radius, top
POLE = FLR + 53.1            # flagpole top (probe)

MATS = {
    'wall':   ([0.86, 0.84, 0.78, 1], 0.9),     # staff, painted
    'trim':   ([0.94, 0.93, 0.89, 1], 0.8),
    'dome':   ([0.85, 0.84, 0.80, 1], 0.8),
    'roof':   ([0.42, 0.42, 0.40, 1], 0.9),
    'skirt':  ([0.76, 0.73, 0.66, 1], 1.0),
    'floor':  ([0.58, 0.53, 0.45, 1], 0.9),
    'dark':   ([0.10, 0.10, 0.10, 1], 0.6),
    'louvre': ([0.55, 0.53, 0.48, 1], 0.9),
    'door':   ([0.66, 0.62, 0.54, 1], 0.8),
    'awning': ([0.93, 0.91, 0.86, 1], 1.0),
    'stripe': ([0.55, 0.22, 0.19, 1], 1.0),     # colour unknown (sepia prints): a guess
    'pole':   ([0.95, 0.95, 0.93, 1], 0.6),
    'flag':   ([0.75, 0.15, 0.17, 1], 0.9),
}


# ---------------------------------------------------------------- helpers
def ring_of(g):
    """Exterior of a polygon, clockwise in (u, v): walls then face out and tops face up (mesh.poly / newell)."""
    return list(orient(g, -1.0).exterior.coords)[:-1]


def walls(m, mat, ring, y0, y1):
    n = len(ring)
    for i in range(n):
        (a, b), (c, d) = ring[i], ring[(i + 1) % n]
        m.poly(mat, [(a, y0, b), (c, y0, d), (c, y1, d), (a, y1, b)])


def flat(m, mat, ring, y, down=False):
    pts = [(u, y, v) for u, v in ring]
    m.poly(mat, pts[::-1] if down else pts)


def slab(m, mat, g, y0, y1, bottom=False):
    r = ring_of(g)
    walls(m, mat, r, y0, y1); flat(m, mat, r, y1)
    if bottom:
        flat(m, mat, r, y0, down=True)


def tris_out(m, mat, P, T, hint):
    """Add triangles T over points P, each turned to face along hint(centroid) (outward)."""
    P = np.asarray(P, float); idx = []
    nrm = np.zeros_like(P)
    for a, b, c in T:
        n = np.cross(P[b] - P[a], P[c] - P[a])
        if n @ hint((P[a] + P[b] + P[c]) / 3) < 0:
            b, c = c, b; n = -n
        idx += [a, b, c]; nrm[a] += n; nrm[b] += n; nrm[c] += n
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1)[:, None], 1e-9)
    m.add(mat, P, nrm, idx)


def revolve(m, mat, cx, cz, prof, seg=48, phase=0.0):
    """Smooth surface of revolution: prof = [(r, y)] bottom to top."""
    P, T = [], []
    for r, y in prof:
        for j in range(seg):
            a = phase + 2 * math.pi * j / seg
            P.append((cx + r * math.cos(a), y, cz + r * math.sin(a)))
    for k in range(len(prof) - 1):
        for j in range(seg):
            a, b = k * seg + j, k * seg + (j + 1) % seg
            T += [(a, b, b + seg), (a, b + seg, a + seg)]
    tris_out(m, mat, P, T, lambda c: np.array([c[0] - cx, 0.3, c[2] - cz]))


def octagon(cx, cz, rc, phase=math.pi / 8):
    from shapely.geometry import Polygon
    return Polygon([(cx + rc * math.cos(phase + k * math.pi / 4), cz + rc * math.sin(phase + k * math.pi / 4))
                    for k in range(8)])


def ell(t, da=0.0):
    """Point on the colonnade's half-ellipse at angle t (deg; 0 = by the north-east corner), da ft outside it."""
    r = math.radians(t)
    return (CU + (RA + da) * math.cos(r), -(RB + da) * math.sin(r))


def ell_ring(da, t0=0.0, t1=180.0, n=48):
    return [ell(t0 + (t1 - t0) * k / n, da) for k in range(n + 1)]


def band(m, mat, da, y0, y1, t0=0.0, t1=180.0, n=48, inward=False, da1=None):
    """A vertical (or, with da1 at the top, sloping) curved band along the half-ellipse."""
    lo = ell_ring(da, t0, t1, n); hi = ell_ring(da if da1 is None else da1, t0, t1, n)
    for i in range(n):
        q = [(lo[i][0], y0, lo[i][1]), (lo[i + 1][0], y0, lo[i + 1][1]), (hi[i + 1][0], y1, hi[i + 1][1]), (hi[i][0], y1, hi[i][1])]
        m.poly(mat, q[::-1] if inward else q)


def sector(m, mat, da0, da1, y, t0=0.0, t1=180.0, n=48, down=False):
    """Flat ring sector between da0 (inner, may be None = the centre line) and da1 (outer) at height y."""
    out = ell_ring(da1, t0, t1, n)
    inn = [(CU, 0.0)] if da0 is None else ell_ring(da0, t0, t1, n)[::-1]
    pts = [(u, y, v) for u, v in out + inn]
    m.poly(mat, pts[::-1] if down else pts)


def beam(m, mat, p0, p1, r=0.12):
    m.cyl(mat, p0, p1, r, seg=4, cap=mat)


class Face:
    """An axis-aligned wall face: origin (u, v) at s = 0, unit step along s, outward normal; all in plan."""
    def __init__(self, o, step, out):
        self.o, self.s, self.n = np.array(o, float), np.array(step, float), np.array(out, float)

    def at(self, s, y, off=0.0):
        p = self.o + self.s * s + self.n * off
        return (p[0], y, p[1])

    def box(self, m, mat, s0, s1, y0, y1, off0, off1):
        a = self.o + self.s * s0 + self.n * off0; b = self.o + self.s * s1 + self.n * off1
        m.box(mat, a[0], b[0], y0, y1, a[1], b[1])

    def quad(self, m, mat, s0, s1, y0, y1, off):
        p = [self.at(s0, y0, off), self.at(s1, y0, off), self.at(s1, y1, off), self.at(s0, y1, off)]
        # facing out: order so the newell normal is +n
        n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))
        if n[0] * self.n[0] + n[2] * self.n[1] < 0:
            p = p[::-1]
        m.poly(mat, p)

    def frame(self, m, mat, s0, s1, y0, y1, w=0.4, proud=0.15):
        for a, b, c, d in [(s0, s1, y0, y0 + w), (s0, s1, y1 - w, y1), (s0, s0 + w, y0, y1), (s1 - w, s1, y0, y1)]:
            self.box(m, mat, a, b, c, d, 0.0, proud)

    def louvre(self, m, s0, s1, y0, y1):
        self.quad(m, 'louvre', s0, s1, y0, y1, 0.05)
        k = 0; y = y0 + 0.25
        while y < y1 - 0.2:
            self.box(m, 'trim', s0, s1, y, y + 0.08, 0.05, 0.2); y += 0.32; k += 1

    def medallion(self, m, s, y, r=0.9):
        m.cyl('trim', self.at(s, y, 0.0), self.at(s, y, 0.25), r, seg=16, cap='trim')


def pilasters(m, f, stations, y0=FLR + 0.6, y1=AF, w=1.4):
    for s in stations:
        f.box(m, 'trim', s - w / 2, s + w / 2, y0, y1, 0.0, 0.3)


def side_bays(m, f, L):
    """A side wall: three bays (panel, door, panel) between pilasters, louvres under the panels."""
    b = L / 3
    pilasters(m, f, [0.7, b, 2 * b, L - 0.7])
    for k in (0, 2):
        s0, s1 = k * b + 1.6, (k + 1) * b - 1.6
        f.frame(m, 'trim', s0, s1, FLR + 3.6, AF - 1.4)
        f.louvre(m, s0 + 0.3, s1 - 0.3, FLR + 0.8, FLR + 3.0)
    c = 1.5 * b
    f.quad(m, 'door', c - 2.3, c + 2.3, FLR, FLR + 7.6, 0.06)
    f.box(m, 'trim', c - 0.05, c + 0.05, FLR, FLR + 7.6, 0.06, 0.12)
    f.frame(m, 'trim', c - 2.6, c + 2.6, FLR, FLR + 7.9, w=0.3)
    f.frame(m, 'trim', c - 2.3, c + 2.3, FLR + 8.4, AF - 0.6, w=0.3)
    f.medallion(m, c, FLR + 9.7)


def figure(m, x, y, z, face):
    """A winged figure on the attic corner (00597, 00905), as a plain block-out."""
    m.box('trim', x - 0.9, x + 0.9, y, y + 1.6, z - 0.9, z + 0.9)
    y += 1.6
    m.cyl('dome', (x, y, z), (x, y + 3.6, z), 0.55, seg=10, cap='dome')
    sphere(m, 'dome', (x, y + 4.1, z), 0.4, seg=10, rings=6)
    tube(m, 'dome', [(x, y + 3.2, z), (x + 0.3 * face[0], y + 4.4, z + 0.3 * face[1]), (x + 0.2 * face[0], y + 5.4, z + 0.2 * face[1])], 0.14, seg=6)


# ---------------------------------------------------------------- build
def build():
    m = Mesh(MATS)
    body = box(0, 0, W, DB).union(box(US, 0, W, DS))

    # platform and skirting, walls, entablature, parapet, roof
    slab(m, 'skirt', body, 0.0, FLR)
    walls(m, 'wall', ring_of(body), FLR, CR)
    walls(m, 'trim', ring_of(body.buffer(0.3, join_style=2)), AF, CR - 0.45)
    walls(m, 'trim', ring_of(body.buffer(1.2, join_style=2)), CR - 0.45, CR)
    flat(m, 'trim', ring_of(body.buffer(1.2, join_style=2)), CR - 0.45, down=True)
    flat(m, 'trim', ring_of(body.buffer(1.2, join_style=2)), CR)
    walls(m, 'wall', ring_of(body), CR, PP - 0.3)
    walls(m, 'trim', ring_of(body.buffer(0.35, join_style=2)), PP - 0.3, PP)
    flat(m, 'trim', ring_of(body.buffer(0.35, join_style=2)), PP)
    walls(m, 'wall', ring_of(body.buffer(-0.8, join_style=2))[::-1], RF, PP)   # parapet inner face
    flat(m, 'roof', ring_of(body.buffer(-0.8, join_style=2)), RF)
    walls(m, 'trim', ring_of(body.buffer(0.25, join_style=2)), FLR, FLR + 0.6)    # plinth

    # wall faces: sides with three bays, the two front stretches with an I-panel, the back plain
    side_bays(m, Face((0, DB), (0, -1), (-1, 0)), DB)                    # south-west side
    side_bays(m, Face((W, 0), (0, 1), (1, 0)), DS)                       # north-east side (the motion-picture strip)
    e0, e1 = ell(180, 0.9)[0], ell(0, 0.9)[0]
    for f, L in [(Face((e0, 0), (-1, 0), (0, -1)), e0), (Face((e1, 0), (1, 0), (0, -1)), W - e1)]:
        pilasters(m, f, [L - 0.7])
        f.frame(m, 'trim', 1.0, L - 1.9, FLR + 4.2, AF - 1.0)
        f.frame(m, 'trim', 2.0, L - 2.9, FLR + 5.2, AF - 2.0, w=0.3)
        f.frame(m, 'trim', 1.0, L - 1.9, FLR + 0.9, FLR + 3.4, w=0.3)
    for f, L, st in [(Face((US, DB), (-1, 0), (0, 1)), US, [0.7, US / 2]),
                     (Face((W, DS), (-1, 0), (0, 1)), W - US, [0.7, W - US - 0.7])]:
        pilasters(m, f, st)
    # the porch's back wall: three wide openings with gates (dark) between pilasters
    fp = Face((0, 0), (1, 0), (0, -1))
    xs = np.linspace(e0 + 2.5, e1 - 2.5, 4)
    pilasters(m, fp, list(xs), y1=CC)
    for a, b in zip(xs[:-1], xs[1:]):
        fp.quad(m, 'dark', a + 0.9, b - 0.9, FLR, FLR + 9.4, 0.05)

    # ---- the colonnade
    sector(m, 'floor', None, 1.6, FLR)
    band(m, 'skirt', 1.6, 0.0, FLR)
    band(m, 'trim', 1.6, FLR - 0.25, FLR + 0.05, da1=1.6)
    for t in COLS:
        u, v = ell(t)
        m.box('trim', u - 1.05, u + 1.05, FLR, PT, v - 1.05, v + 1.05)
        m.box('trim', u - 1.2, u + 1.2, PT - 0.3, PT, v - 1.2, v + 1.2)
        m.cyl('trim', (u, PT, v), (u, PT + 0.45, v), 0.95, seg=16, cap='trim')
        m.cyl('wall', (u, PT + 0.45, v), (u, CC - 0.7, v), 0.72, seg=16, cap=None)
        m.cyl('trim', (u, CC - 0.7, v), (u, CC - 0.45, v), 0.85, seg=16, cap='trim')
        m.box('trim', u - 1.0, u + 1.0, CC - 0.45, CC, v - 1.0, v + 1.0)
    band(m, 'wall', 0.9, CC, CR - 0.45)
    band(m, 'wall', -0.9, CC, CR - 0.45, inward=True)
    sector(m, 'trim', -0.9, 0.9, CC, down=True)
    sector(m, 'trim', None, -0.9, CC, down=True)                      # porch ceiling
    band(m, 'trim', 1.3, AF, CR - 0.45)
    band(m, 'trim', 1.9, CR - 0.45, CR)
    sector(m, 'trim', 1.3, 1.9, CR - 0.45, down=True)
    sector(m, 'trim', 0.9, 1.9, CR)
    band(m, 'wall', 0.9, CR, PP - 0.3)
    band(m, 'trim', 1.25, PP - 0.3, PP)
    sector(m, 'trim', 0.1, 1.25, PP)
    band(m, 'wall', 0.1, RF, PP, inward=True)
    sector(m, 'roof', None, 0.1, RF)
    # the striped awning, hung outside the columns from under the frieze (00597)
    n = 90
    for k in range(n):
        t0, t1 = 180 * k / n, 180 * (k + 1) / n
        mat = 'stripe' if k % 2 else 'awning'
        lo0, lo1, hi0, hi1 = ell(t0, 2.0), ell(t1, 2.0), ell(t0, 1.2), ell(t1, 1.2)
        q = [(lo0[0], FLR + 8.2, lo0[1]), (lo1[0], FLR + 8.2, lo1[1]), (hi1[0], CC - 0.1, hi1[1]), (hi0[0], CC - 0.1, hi0[1])]
        m.poly(mat, q, two_sided=True)
        mid = ell((t0 + t1) / 2, 2.05)
        m.poly(mat, [(lo0[0], FLR + 8.2, lo0[1]), (mid[0], FLR + 7.7, mid[1]), (lo1[0], FLR + 8.2, lo1[1])], two_sided=True)
    # X railings in the end bays, steps in the middle two
    for t0, t1 in RAILED:
        for a, b in [(t0 + 6, (t0 + t1) / 2), ((t0 + t1) / 2, t1 - 6)]:
            pa, pb = ell(a), ell(b)
            beam(m, 'trim', (pa[0], PT - 0.15, pa[1]), (pb[0], PT - 0.15, pb[1]), 0.15)
            beam(m, 'trim', (pa[0], FLR + 0.35, pa[1]), (pb[0], FLR + 0.35, pb[1]), 0.12)
            beam(m, 'trim', (pa[0], FLR + 0.35, pa[1]), (pb[0], PT - 0.15, pb[1]), 0.09)
            beam(m, 'trim', (pa[0], PT - 0.15, pa[1]), (pb[0], FLR + 0.35, pb[1]), 0.09)
            for p in (pa, pb):
                m.box('trim', p[0] - 0.2, p[0] + 0.2, FLR, PT - 0.1, p[1] - 0.2, p[1] + 0.2)
    for k in (1, 2):
        y = FLR * (3 - k) / 3
        sector(m, 'floor', 1.6 + (k - 1) * 1.1, 1.6 + k * 1.1, y, 60, 120, n=16)
        band(m, 'skirt', 1.6 + k * 1.1, 0.0, y, 60, 120, n=16)

    # ---- boardwalk from the entrance steps straight out to the edge of the Louis and Clark Boulevard (walks.gpkg
    # centre line, 40 ft wide: edge at v -41.7 on the colonnade's axis); planks on low sleepers (author, 00597)
    BW0, BW1, BWV, BWY = CU - 8.0, CU + 8.0, -41.7, 0.4
    m.box('floor', BW0, BW1, 0.0, BWY, BWV, -RB - 1.6 - 1.0)

    # ---- ramps: out of each side door, then along the wall toward the front, down to the ground (author, 00597)
    RW, RL = 4.5, 11.0                                   # ramp width; length of the slope
    for x0, sgn, vd in [(W, 1, DS / 2), (0.0, -1, DB / 2)]:
        xa, xb = x0 + sgn * 0.3, x0 + sgn * (0.3 + RW)
        v_top, v_land, v_end = vd + 2.6, vd - 2.6, vd - 2.6 - RL
        m.poly('floor', [(xa, FLR, v_top), (xb, FLR, v_top), (xb, FLR, v_land), (xa, FLR, v_land)], two_sided=True)
        m.poly('floor', [(xa, FLR, v_land), (xb, FLR, v_land), (xb, 0.05, v_end), (xa, 0.05, v_end)], two_sided=True)
        m.poly('skirt', [(xb, 0.0, v_top), (xb, FLR, v_top), (xb, FLR, v_land), (xb, 0.0, v_land)], two_sided=True)
        m.poly('skirt', [(xb, 0.0, v_land), (xb, FLR, v_land), (xb, 0.0, v_end)], two_sided=True)
        m.poly('skirt', [(xa, 0.0, v_top), (xb, 0.0, v_top), (xb, FLR, v_top), (xa, FLR, v_top)], two_sided=True)
        for x in (xa + sgn * 0.2, xb - sgn * 0.15):
            pts = [(v_top, FLR), (v_land, FLR), (v_end + 0.3, 0.05)]
            beam(m, 'trim', (x, FLR + 3.0, v_top), (x, FLR + 3.0, v_land), 0.1)
            beam(m, 'trim', (x, FLR + 3.0, v_land), (x, 3.0, v_end + 0.3), 0.1)
            beam(m, 'trim', (x, FLR + 1.5, v_land), (x, 1.5, v_end + 0.3), 0.06)
            for v, y in pts + [((v_land + v_end) / 2, FLR / 2)]:
                m.box('trim', x - 0.15, x + 0.15, y, y + 3.0, v - 0.15, v + 0.15)

    # ---- attic, dome, louvred drum, small dome, lantern
    att = octagon(DU, VC, 15.6)
    walls(m, 'wall', ring_of(att), RF, AT)
    slab(m, 'trim', att.buffer(0.6, join_style=2), AT - 0.6, AT, bottom=True)
    revolve(m, 'trim', DU, VC, [(15.5, AT), (15.5, SPR), (DR, SPR)])
    b = (DT - SPR) / math.sqrt(1 - (LR * 0.95 / DR) ** 2)
    prof = []
    for k in range(25):
        r = DR - (DR - LR * 0.95) * k / 24
        prof.append((r, SPR + b * math.sqrt(max(0.0, 1 - (r / DR) ** 2))))
    revolve(m, 'dome', DU, VC, prof, seg=64)
    for k in range(8):                                                   # ribs with garlands (as plain ribs)
        a = math.pi / 8 + k * math.pi / 4
        tube(m, 'trim', [(DU + (r + 0.15) * math.cos(a), y, VC + (r + 0.15) * math.sin(a)) for r, y in prof], 0.35, seg=6)
    for k in range(4):                                                   # corner figures on pedestals
        a = math.pi / 4 + k * math.pi / 2
        x, z = DU + 15.0 * math.cos(a), VC + 15.0 * math.sin(a)
        figure(m, x, AT, z, (math.cos(a), math.sin(a)))
    drum = octagon(DU, VC, LR)
    slab(m, 'trim', drum.buffer(0.6, join_style=2), DT - 0.3, DT + 0.5)
    walls(m, 'wall', ring_of(drum), DT + 0.5, LT2 - 0.6)
    slab(m, 'trim', drum.buffer(0.5, join_style=2), LT2 - 0.6, LT2, bottom=True)
    for k in range(8):                                                   # a louvred panel on each face
        a0, a1 = math.pi / 8 + k * math.pi / 4, math.pi / 8 + (k + 1) * math.pi / 4
        p0 = np.array([DU + LR * math.cos(a0), VC + LR * math.sin(a0)]); p1 = np.array([DU + LR * math.cos(a1), VC + LR * math.sin(a1)])
        d = p1 - p0; L = np.linalg.norm(d); d /= L; nrm = np.array([d[1], -d[0]])
        if nrm @ ((p0 + p1) / 2 - [DU, VC]) < 0:
            nrm = -nrm
        f = Face(p0, d, nrm)
        f.quad(m, 'louvre', 0.5, L - 0.5, DT + 1.0, LT2 - 1.1, 0.04)
        y = DT + 1.2
        while y < LT2 - 1.2:
            q0, q1 = f.at(0.5, y, 0.05), f.at(L - 0.5, y, 0.05)
            beam(m, 'trim', q0, q1, 0.07); y += 0.45
    sb = (ST - LT2) / math.sqrt(1 - (NR / SR) ** 2)
    prof2 = [(SR - (SR - NR) * k / 16, LT2 + sb * math.sqrt(max(0.0, 1 - ((SR - (SR - NR) * k / 16) / SR) ** 2))) for k in range(17)]
    revolve(m, 'dome', DU, VC, [(SR, LT2)] + prof2, seg=40)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        tube(m, 'trim', [(DU + (r + 0.08) * math.cos(a), y, VC + (r + 0.08) * math.sin(a)) for r, y in prof2], 0.16, seg=5)
    m.cyl('trim', (DU, ST, VC), (DU, NT - 0.6, VC), NR, seg=12, cap='trim')
    m.cyl('trim', (DU, NT - 0.6, VC), (DU, NT, VC), NR + 0.35, seg=12, cap='trim')
    m.cyl('pole', (DU, NT, VC), (DU, POLE, VC), 0.13, seg=8, cap='pole')
    sphere(m, 'pole', (DU, POLE + 0.2, VC), 0.3, seg=8, rings=5)
    m.poly('flag', [(DU, POLE - 0.4, VC), (DU, POLE - 3.2, VC), (DU + 6.5, POLE - 2.0, VC - 1.5)], two_sided=True)

    tris, nbytes = write_glb(m, ROOT / 'out' / 'ncr.glb', 0.0, 'ncr', 'ncr-model/build_ncr.py')
    print('triangles', tris, 'bytes', nbytes)

    rot = math.degrees(math.atan2(plan.EU[1], plan.EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': plan.O[0], 'origin_n': plan.O[1],
            'origin_note': 'GLB origin = plan (u 0, v 0): the west front corner of the block, on the ground',
            'rotation_ccw_deg': round(rot, 2), 'plan_top_bearing_deg': round((90 - rot + 270) % 360, 1),
            'glb_axes': 'GLB +X = plan u (along the front, north-east), +Y up, +Z = plan v (toward the back, south-east). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'Sanborn 88 on the avenue in front, about 2 ft over the foot by the 00597 and 00905 cameras; graded by manufactures-model/scripts/manuf_ground.py; floor FLR ft above it',
            'heights_ft_above_ground': {'floor': FLR, 'architrave_foot': AF, 'cornice': CR, 'parapet': round(PP, 2),
                                        'column_capitals': round(CC, 2), 'dome_springing': SPR, 'dome_top': round(DT, 2),
                                        'louvred_drum_top': round(LT2, 2), 'lantern_top': round(NT, 2), 'flagpole': POLE},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 56 (June 1905 Sanborn sheet 1), fitted in scripts/plan.py (IoU 0.99)'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    build()

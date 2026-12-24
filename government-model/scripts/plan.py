"""Plan of the U.S. Government group (Government Building, its two peristyles, the Alaska & Philippines Building and
the Fisheries Building), from the June 1905 Sanborn, sheet 2 inset (expo-model.gpkg features 345 main, 342 / 348
peristyles, 343 Alaska, 349 Fisheries), symmetrised about the main building's cross axis.

Frame (ft): u along the main building from its south-west apse tip (0) to the north-east one (453.8); w across from
its north-west (back) wall (0) to the south-east front (247.7), which faces the court and the lake. The court, the
peristyles and the pavilions lie at larger w. Model X = u - UC (+ north-east), Z = w, Y up; plan top (-Z) faces
north-west.
"""
import math

UC = 226.9                  # cross axis of symmetry (Sanborn ends 0.0 / 453.8)
L = 2 * UC
FRONT = 247.7               # south-east front (Sanborn 247.0-247.8)
BACK = 1.0                  # back wall of the tower blocks (Sanborn 0.0-2.1)
BACK_MID = 8.1              # back wall between them (Sanborn 7.7-8.5)
BLK = (60.5, 123.4)         # back corner blocks behind the towers (Sanborn 60.0-61.0 / 122.5-124.4)
CORNER = (45.8, 35.2)       # back corners stepped in (Sanborn u 44.4-46.3, w 34.2-36.1)
END = 45.8                  # end walls (Sanborn 44.4-46.3)
FRONT_END = 53.0            # front corner blocks (Sanborn 52.4-54.0), w 205.5 to the front
FRONT_END_W = 205.5
APSE = (121.8, 44.3)        # apse at each end: centre w and radius (Sanborn w 77.5-166.2, tip at u 0)
TOWER_C = 94.0              # tower centres from each end (Sanborn notches 67.6-73.4 / 114.8-120.5)
TOWER_W = 44.0              # tower shaft width (between the notches)

# peristyles: quarter-circle colonnades centred beyond the main front, from the main's front corners round to the
# pavilions (circle fits to the Sanborn outlines, rms 2.2 ft: N centre u 411.4 w 374.4, r 134.2 / 167.1;
# S centre u 49.9 w 380.9, r 139.6 / 172.9)
PER_C = (180.75, 377.6)     # centre: offset from UC, w
PER_R = (137.0, 170.0)      # inner and outer radius (33 ft deep)
PER_A = (-90.0, 3.0)        # sweep, degrees in the (u, w) plane, from the main round to the pavilion

# pavilions (Sanborn Alaska u 533.8-699.0 w 383.4-466.0; Fisheries u -241.0 to -75.2 w 387.5-469.3): a 2-storey
# block at the inner end, 56 ft along the building (Sanborn 56.7 / 55.5; author, 2026-12-14), a little deeper than the
# 1.5-storey wing that runs on to the outer end (Sanborn wing w 387.3-461.9 / 392.3-465.5)
PAV_CU = 387.3              # pavilion centre, offset from UC
PAV_L = 165.0
BLK_L = 56.0                # 2-storey inner block
PAV_W0, PAV_D = 385.5, 82.1 # the block's north-west side and depth
WING_W = (389.8, 463.7)     # the wing's sides


def half_main():
    """South-west half of the main building, from the middle of the back round the apse to the middle of the front."""
    pts = [(UC, BACK_MID), (BLK[1], BACK_MID), (BLK[1], BACK), (BLK[0], BACK), (BLK[0], CORNER[1]),
           (END, CORNER[1]), (END, APSE[0] - APSE[1])]
    for i in range(1, 12):
        t = math.pi * i / 12
        pts.append((END - APSE[1] * math.sin(t), APSE[0] - APSE[1] * math.cos(t)))
    pts += [(END, APSE[0] + APSE[1]), (END, FRONT_END_W), (FRONT_END, FRONT_END_W), (FRONT_END, FRONT), (UC, FRONT)]
    return pts


def main_uw():
    h = half_main()
    other = [(L - u, w) for u, w in reversed(h)][1:-1]
    return h + other


def per_arc(side, r, n=24):
    """Points along a peristyle arc; side +1 = north-east (to Alaska), -1 = south-west (to Fisheries)."""
    cu = UC + side * PER_C[0]
    out = []
    for i in range(n + 1):
        a = math.radians(PER_A[0] + (PER_A[1] - PER_A[0]) * i / n)
        out.append((cu + side * r * math.cos(a), PER_C[1] + r * math.sin(a)))
    return out


def per_uw(side):
    o = per_arc(side, PER_R[1]); i = per_arc(side, PER_R[0])
    return o + list(reversed(i))


def pav_parts(side):
    """(inner block, wing) as (u0, u1, w0, w1); side +1 = Alaska (north-east), -1 = Fisheries."""
    cu = UC + side * PAV_CU
    u0, u1 = cu - PAV_L / 2, cu + PAV_L / 2
    if side > 0:
        return (u0, u0 + BLK_L, PAV_W0, PAV_W0 + PAV_D), (u0 + BLK_L, u1) + WING_W
    return (u1 - BLK_L, u1, PAV_W0, PAV_W0 + PAV_D), (u0, u1 - BLK_L) + WING_W


def pav_uw(side):
    (b0, b1, bw0, bw1), (g0, g1, gw0, gw1) = pav_parts(side)
    if side > 0:
        return [(b0, bw0), (b1, bw0), (b1, gw0), (g1, gw0), (g1, gw1), (b1, gw1), (b1, bw1), (b0, bw1)]
    return [(g0, gw0), (b0, gw0), (b0, bw0), (b1, bw0), (b1, bw1), (b0, bw1), (b0, gw1), (g0, gw1)]


def xz(pts):
    return [(u - UC, w) for u, w in pts]


PARTS = {345: main_uw, 342: lambda: per_uw(1), 348: lambda: per_uw(-1), 343: lambda: pav_uw(1), 349: lambda: pav_uw(-1)}


if __name__ == '__main__':
    import sys
    from pathlib import Path
    from shapely.geometry import Polygon
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'building-kit'))
    import place
    pl, poly, san = place.fit(xz(main_uw()), FRONT / 2, 345, 'N')
    print('main', Polygon(main_uw()).area, pl['fit'], pl['rotation_ccw_deg'])

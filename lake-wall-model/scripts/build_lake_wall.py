"""The tall white board wall that stood in Guild's Lake at the east side of the fair: out/lake_wall.glb + placement.json.

    python lake-wall-model/scripts/build_lake_wall.py

Measured from two stereographs taken from almost the same spot on Willamette Heights (see README.md):
by day LoC 2022653974 (1s46393u.tif), by night LoC 2022653978 (1s46397u.tif). A and B are the line's ends."""
import json, math, sys
from pathlib import Path
import numpy as np
LC = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(LC / 'building-kit'), str(LC / 'scripts'), str(LC / 'lakefront-model' / 'scripts')]
WATER = 18.                                # the fair-time lake
A = np.array((7637039., 692450.))          # the free north end, out in the lake (day and night 80 ft apart along the line)
B = np.array((7637216., 691772.))          # the last point both photos show clear of the Foreign Palace's towers
C = np.array((7637269., 691569.))          # where the line meets the author's perimeter trace, near the shore; the day photo shows the wall that far
TOP, FOOT = 45., 19.                       # 27 ft above the water (day photo); the foot by eye
BULB = 23.5                                # half the gap between the bulbs and their reflection
BAY = 10.                                  # posts, assumed
U = (C - A) / np.linalg.norm(C - A); LEN = float(np.linalg.norm(C - A)); LIT = float((B - A) @ U)
W = np.array((-U[1], U[0])) * (1 if (np.array((-U[1], U[0])) @ (-1., 0.)) > 0 else -1)      # toward the fair (west)
MATS = {'board': ([0.90, 0.89, 0.85, 1], 0.9), 'post': ([0.55, 0.48, 0.38, 1], 0.95), 'pile': ([0.30, 0.25, 0.20, 1], 0.95)}


def at(t, y, o=0.):
    """t ft from A along the wall, o ft toward the fair -> model x, y, z (x east, z south, origin A)"""
    p = U * t + W * o; return (float(p[0]), y, float(-p[1]))


def main():
    from mesh import Mesh, write_glb
    from build_walks import ground
    G = ground(); m = Mesh(MATS)
    def bed(t):
        v = float(G(*(A + U * t))); return v if math.isfinite(v) else WATER - 8
    def bar(mat, t0, t1, y0, y1, o0, o1):
        c = [at(t, y, o) for t in (t0, t1) for y in (y0, y1) for o in (o0, o1)]
        for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): m.poly(mat, [c[i] for i in f], two_sided=True)
    n = round(LEN / BAY)
    for i in range(n): bar('board', LEN * i / n, LEN * (i + 1) / n, FOOT, TOP, 0., .12)
    for i in range(n + 1):
        t = LEN * i / n; b = bed(t) - 2
        bar('post', t - .3, t + .3, FOOT, TOP, -.7, -.05); bar('pile', t - .5, t + .5, b, FOOT, -.9, .1); bar('pile', t - .5, t + .5, b, FOOT, -11., -10.)
        m.poly('post', [at(t - .2, FOOT, -10.8), at(t - .2, FOOT, -10.), at(t - .2, TOP - 7, -.6), at(t - .2, TOP - 7.8, -.6)], two_sided=True)      # raking brace on the far side, assumed
        bar('post', t - .3, t + .3, FOOT - .8, FOOT, -11., -.1)
    for y in (FOOT + 1, (FOOT + TOP) / 2, TOP - 1): bar('post', 0, LEN, y - .3, y + .3, -.35, -.03)
    out = LC / 'lake-wall-model' / 'out'; tris, nb = write_glb(m, out / 'lake_wall.glb', 0., 'LakeWall1905', 'lewis-clark-1905/lake-wall-model/scripts/build_lake_wall.py')
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': A[0], 'origin_n': A[1], 'rotation_ccw_deg': 0., 'grade_ft': 0.,
               'glb_axes': 'GLB +X = east, +Y up (city datum, ft*0.3048), +Z = south. Metres.', 'length_ft': round(LEN), 'top_ft': TOP}, open(out / 'placement.json', 'w'), indent=1)
    print(f'{LEN:.0f} ft long, lit {LIT:.0f} ft; {tris:,} triangles, {nb / 1e6:.2f} MB')


if __name__ == '__main__': main()

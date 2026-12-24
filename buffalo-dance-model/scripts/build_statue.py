"""'The Buffalo Dance' (Solon H. Borglum) on its pedestal, near the New York Building.   python scripts/build_statue.py
Frame (ft): x = the chief's left, y up from the ground, z = the way he faces. Sources, the position and what is assumed: README.md."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
import statues  # noqa: E402
import numpy as np  # noqa: E402
from mesh import Mesh, write_glb  # noqa: E402

E0, N0, GRADE = 7636806.0, 690385.4, 71.8      # three photographs solved together (lakefront-model/data/cams_east_corner.json), +-6 ft
FACES = 142.0                                  # deg counterclockwise from east
K = 1.3                                        # ft per unit of the two-photo solve below, whose pedestal is 5.6 high; from A2004-002.781 (1.15 to 1.3)
W, L, H, SCALE = 6.21 * K, 14.63 * K, 5.6 * K, 1.9      # the pedestal's die and height; ft per unit of the group (the chief about 10.5 ft)
PLINTH, COVE = .58 * K, -.33 * K               # offsets from the die: the plinth's face, and the edge under the rock at the top
NARROW, FORWARD = .78, 2.0                     # the group is slimmer than statues.py makes it, and its middle stands forward of the pedestal's


def pedestal(m):
    """Plinth, cove, plain die, cove (UW AWC2871, City Archives AP/16793)."""
    cove = lambda a, b, u, v: [(b + (a - b) * (1 - math.sin(t)), u + (v - u) * (1 - math.cos(t))) for t in (i * math.pi / 8 for i in range(5))]      # noqa: E731
    pr = [(PLINTH, -3.), (PLINTH, 1.84 * K), *cove(PLINTH - .1, 0, 1.84 * K, 2.32 * K), (0, 5.04 * K), *cove(-.08, COVE, 5.04 * K, H)]
    ring = lambda o, y: [(-W / 2 - o, y, L / 2 + o), (W / 2 + o, y, L / 2 + o), (W / 2 + o, y, -L / 2 - o), (-W / 2 - o, y, -L / 2 - o)]      # noqa: E731
    for a, b in zip(pr, pr[1:]):
        if a == b: continue      # noqa: E701
        A, B = ring(*a), ring(*b)
        for i in range(4): m.poly('statue', [A[i], A[(i + 1) % 4], B[(i + 1) % 4], B[i]])      # noqa: E701
    m.poly('statue', ring(*pr[-1]))


def build():
    m = Mesh({'statue': ([0.93, 0.92, 0.89, 1], 0.7)}); pedestal(m)
    g = Mesh({'statue': ([0, 0, 0, 1], 1)}); n = statues.buffalo_dance(g, 'statue', (0, H + .8 * SCALE, 0), SCALE)
    end = L / 2 + COVE; zk = end / (5.5 * SCALE)      # the rock just covers the pedestal's top
    for P, N, I in zip(*g.parts['statue']):
        z = P[:, 2] * zk; b = np.clip(1 - (z / end) ** 2, 0, None); dz = zk * (1 - FORWARD * 2 * z / end ** 2 * (b > 0))
        base = np.clip((P[:, 1] - H) / (1.1 * SCALE), 0, 1); wide = (W / 2 + COVE) / (2.7 * SCALE); xk = wide + (NARROW - wide) * base
        N = np.c_[N[:, 0] / xk, N[:, 1], N[:, 2] / dz]; m.add('statue', np.c_[P[:, 0] * xk, P[:, 1], z + FORWARD * b], N / np.linalg.norm(N, axis=1)[:, None], I)
    return m, n


def world(x, z):
    f = math.radians(FACES); F = (math.cos(f), math.sin(f)); S = (-F[1], F[0]); return [round(E0 + F[0] * z + S[0] * x, 2), round(N0 + F[1] * z + S[1] * x, 2)]


def rect(o, o2=None):
    a, c = W / 2 + o, L / 2 + (o if o2 is None else o2); return [world(*p) for p in ((-a, -c), (a, -c), (a, c), (-a, c))]


if __name__ == '__main__':
    m, n = build(); print(n, write_glb(m, ROOT / 'out/buffalo_dance.glb', 0.0, 'buffalo-dance', 'buffalo-dance-model/build_statue.py'))
    r = rect(5.0)
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': E0, 'origin_n': N0, 'origin_note': "the pedestal's middle", 'rotation_ccw_deg': (FACES + 90) % 360,
               'glb_axes': "GLB +X = the chief's left, +Y up, +Z = the way he faces. Metres.", 'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'grade_ft': GRADE, 'grade_note': 'the lawn below the upper walk (lakefront-model slope1905.py), levelled under the pedestal',
               'spot_surfaces_2913': [{'ring': r, 'spots': [world(x, z) + [GRADE] for x in (-7, 0, 7) for z in (-11, 0, 11)], 'feather_ft': 12.0, 'grade_order': 4}],
               'roads_2913': [[rect(2.8)]]}, open(ROOT / 'out/placement.json', 'w'), indent=1)

"""'The Cowboy at Rest' (Solon H. Borglum) on its pedestal, on the wooded hillside of Centennial Park.   python scripts/build_statue.py
Frame (ft): z = the way the horse faces (downhill), x = its left, y up from the ground. Sources, the position and what is assumed: README.md."""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
import statues  # noqa: E402
from mesh import Mesh, write_glb  # noqa: E402

E0, N0, GRADE = 7635954.0, 690006.0, 90.3      # LoC stereograph 2022653985, +-20 ft
FACES = 106.0                                  # deg counterclockwise from east: head-on in the stereograph
BACK, FRONT = 1.5, -1.9                        # the natural bank at the pedestal's two ends, from GRADE
TOP = BACK + 2.0


def build():
    m = Mesh({'statue': ([0.93, 0.92, 0.89, 1], 0.7)}); lo = FRONT - 1.5
    statues.flared(m, 'statue', 0, lo, 0, 9.4, 7.4, TOP - lo - .7, 19.0, 17.0, foot=2.4); m.box('statue', -4.1, 4.1, TOP - .7, TOP, -8.9, 8.9)
    return m, statues.cowboy_at_rest(m, 'statue', (0, TOP, 0), 1.4, -90, h=.15)


def world(x, z):
    f = math.radians(FACES); F = (math.cos(f), math.sin(f)); S = (-F[1], F[0]); return [round(E0 + F[0] * z + S[0] * x, 2), round(N0 + F[1] * z + S[1] * x, 2)]


if __name__ == '__main__':
    m, n = build(); print(n, write_glb(m, ROOT / 'out/cowboy.glb', 0.0, 'cowboy-at-rest', 'cowboy-model/build_statue.py'))
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': E0, 'origin_n': N0, 'origin_note': "the pedestal's middle", 'rotation_ccw_deg': (FACES + 90) % 360,
               'glb_axes': "GLB +X = the horse's left, +Y up, +Z = the way it faces. Metres.", 'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
               'grade_ft': GRADE, 'grade_note': 'the 1902 survey on the bank, left as it slopes',
               'roads_2913': [[[world(*p) for p in ((-6.5, -11.5), (6.5, -11.5), (6.5, 11.5), (-6.5, 11.5))]]]}, open(ROOT / 'out/placement.json', 'w'), indent=1)

"""PLACEHOLDER model of the U.S. Geological Concentrating Pavilion (expo feature 28; ground plan no. 121), until a
photograph turns up.

From the June 1905 Sanborn, sheet 1 only: a frame building 101.6 x 50.5 ft, the outline dashed all round (open sides),
'1 = 1 1/2' (one storey, about a storey and a half tall), and ORE BINS across one short end, which the sheet's
orientation puts at the east end (the sheet's top points east here). The ground falls about 4 ft west to east
(fair DEM), so the floor is a level timber deck on posts, lowest-end bins.

Everything else is assumed: a gable roof with a ridge ventilator (usual for a mill shed), 16 ft eaves, posts on a
12.7 x 25 ft grid, and generic machinery (crusher, rolls, jigs, two shaking tables) standing for a small
ore-dressing plant.

Frame (feet): x = plan u (along the long side, east), y up from GRADE, z = plan v (south). Origin the NW corner.
Writes ../out/geological.glb and ../out/placement.json.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
from mesh import Mesh, write_glb  # noqa: E402

O = (7637665.873, 690431.353)                     # the Sanborn outline's NW corner
NE = (7637766.597, 690444.575)
_b = math.atan2(NE[0] - O[0], NE[1] - O[1])
EU = (math.sin(_b), math.cos(_b))
W, D = 101.6, 50.5
GRADE = 68.7                                      # the fair DEM at the west end; 64.9 at the east end
DROP = 3.8
FLOOR = 1.0
EH = 16.0                                         # eaves above the floor ('1 = 1 1/2')
PITCH = 0.5
RIDGE = EH + D / 2 * PITCH
BINS = 8.0                                        # the ore bins' depth across the east end (Sanborn strip)

MATS = {
    'timber': ([0.55, 0.47, 0.38, 1], 0.9),
    'board':  ([0.66, 0.60, 0.52, 1], 0.9),
    'roof':   ([0.40, 0.37, 0.34, 1], 0.9),
    'deck':   ([0.58, 0.52, 0.44, 1], 0.9),
    'iron':   ([0.22, 0.22, 0.23, 1], 0.6),
    'ore':    ([0.45, 0.38, 0.33, 1], 1.0),
    'paint':  ([0.36, 0.40, 0.30, 1], 0.7),
}


def ground(u):
    return -DROP * u / W


def build():
    m = Mesh(MATS)
    # the deck, level, on posts down to the falling ground
    m.box('deck', -0.5, W + 0.5, FLOOR - 0.4, FLOOR, -0.5, D + 0.5)
    for u in np.linspace(0, W, 9):
        for v in np.linspace(0, D, 5):
            m.box('timber', u - 0.4, u + 0.4, ground(u) - 0.3, FLOOR - 0.4, v - 0.4, v + 0.4)
    for v in (0.0, D):                                                   # skirt board on the long sides
        m.box('board', 0, W, FLOOR - 1.2, FLOOR - 0.4, v - 0.55, v - 0.45 if v == 0 else v + 0.55)
    # posts, plates and tie beams: open all round
    us = np.linspace(0, W, 9); vs = (0.0, D / 2, D)
    for u in us:
        for v in vs:
            if v == D / 2 and 0 < u < W - BINS:
                continue                                                 # a clear floor: no middle posts but at the ends
            m.box('timber', u - 0.35, u + 0.35, FLOOR, EH + FLOOR, v - 0.35, v + 0.35)
        m.box('timber', u - 0.3, u + 0.3, EH + FLOOR - 1.0, EH + FLOOR - 0.2, 0, D)          # tie beam
        for s in (-1, 1):                                                 # knee braces
            for v in (0.0, D):
                v1 = v + (3.0 if v == 0 else -3.0)
                m.poly('timber', [(u - 0.15, EH + FLOOR - 4.0, v), (u + 0.15, EH + FLOOR - 4.0, v),
                                  (u + 0.15, EH + FLOOR - 1.0, v1), (u - 0.15, EH + FLOOR - 1.0, v1)], two_sided=True)
    for v in (0.0, D):
        m.box('timber', -0.4, W + 0.4, EH + FLOOR - 0.6, EH + FLOOR, v - 0.4, v + 0.4)        # wall plate
    # gable roof, the ridge along the length, with a ridge ventilator
    ov = 2.0
    y0 = EH + FLOOR - ov * PITCH; yr = RIDGE + FLOOR
    for v0 in (-ov, D + ov):
        m.poly('roof', [(-1.5, y0, v0), (W + 1.5, y0, v0), (W + 1.5, yr, D / 2), (-1.5, yr, D / 2)], two_sided=True)
    for u0 in (0.0, W):                                                  # gable ends boarded above the tie beam
        m.poly('board', [(u0, EH + FLOOR - 1.0, 0), (u0, EH + FLOOR - 1.0, D), (u0, yr - 0.3, D / 2)], two_sided=True)
    mv0, mv1 = W * 0.2, W * 0.8
    m.box('board', mv0, mv1, yr - 0.5, yr + 3.0, D / 2 - 3.0, D / 2 + 3.0)
    for v0 in (D / 2 - 4.5, D / 2 + 4.5):
        m.poly('roof', [(mv0 - 0.8, yr + 2.8, v0), (mv1 + 0.8, yr + 2.8, v0), (mv1 + 0.8, yr + 4.3, D / 2), (mv0 - 0.8, yr + 4.3, D / 2)], two_sided=True)
    # the ore bins across the east end: a timber crib with hopper chutes to the floor
    u0 = W - BINS
    m.box('board', u0, W, FLOOR + 4.0, FLOOR + 13.0, 0.6, D - 0.6)
    m.box('ore', u0 + 0.5, W - 0.5, FLOOR + 13.0, FLOOR + 13.8, 1.0, D - 1.0)
    for v in np.linspace(5, D - 5, 5):
        m.poly('board', [(u0, FLOOR + 4.0, v - 2.0), (u0, FLOOR + 4.0, v + 2.0), (u0 - 2.5, FLOOR + 2.2, v + 0.8), (u0 - 2.5, FLOOR + 2.2, v - 0.8)], two_sided=True)
        m.box('timber', u0 - 0.3, u0, FLOOR, FLOOR + 4.0, v - 0.3, v + 0.3)
    # generic dressing plant, east to west: crusher, rolls, jigs, two shaking tables
    m.box('iron', u0 - 9, u0 - 4, FLOOR, FLOOR + 5.5, D / 2 - 3, D / 2 + 3)               # jaw crusher
    m.cyl('iron', (u0 - 6.5, FLOOR + 6.5, D / 2 - 4.5), (u0 - 6.5, FLOOR + 6.5, D / 2 + 4.5), 2.2, seg=16, cap='iron')   # flywheel shaft
    m.box('paint', u0 - 20, u0 - 14, FLOOR, FLOOR + 4.5, D / 2 - 3, D / 2 + 3)              # rolls
    for k in range(2):                                                    # jigs
        u = u0 - 32 - k * 9
        m.box('board', u - 3, u + 3, FLOOR, FLOOR + 4.0, D / 2 - 6, D / 2 + 6)
        m.box('ore', u - 2.6, u + 2.6, FLOOR + 4.0, FLOOR + 4.2, D / 2 - 5.6, D / 2 + 5.6)
    for v in (D * 0.28, D * 0.72):                                        # shaking tables, tilted decks
        u = 18.0
        m.box('timber', u - 7, u + 7, FLOOR, FLOOR + 2.6, v - 3, v + 3)
        m.poly('paint', [(u - 8, FLOOR + 3.2, v - 3.5), (u + 8, FLOOR + 3.2, v - 3.5), (u + 8, FLOOR + 2.7, v + 3.5), (u - 8, FLOOR + 2.7, v + 3.5)], two_sided=True)
    m.cyl('iron', (2.0, EH + FLOOR - 2.5, D / 2), (W - BINS - 2.0, EH + FLOOR - 2.5, D / 2), 0.2, seg=8, cap=None)   # line shaft
    # steps up to the deck at the west end
    for k in range(2):
        m.box('deck', -3.0 - k * 1.0, -0.5, -0.1, FLOOR - (k + 1) * FLOOR / 2 + 0.0, D / 2 - 5, D / 2 + 5)
    return m


def main():
    m = build()
    tris, nbytes = write_glb(m, ROOT / 'out' / 'geological.glb', 0.0, 'geological', 'geological-model/build_geological.py')
    print('triangles', tris, 'bytes', nbytes)
    rot = math.degrees(math.atan2(EU[1], EU[0]))
    info = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': O[0], 'origin_n': O[1],
            'origin_note': "GLB origin = the Sanborn outline's NW corner, at GRADE", 'rotation_ccw_deg': round(rot, 2),
            'glb_axes': 'GLB +X = plan u (east, along the long side), +Y up, +Z = plan v (south). Metres.',
            'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
            'grade_ft': GRADE, 'grade_note': 'the fair DEM at the west end; the ground falls 3.8 ft to the east',
            'heights_ft_above_grade': {'floor': FLOOR, 'eaves': EH + FLOOR, 'ridge': RIDGE + FLOOR},
            'plan_source': 'qgis/expo-model.gpkg buildings feature 28 (June 1905 Sanborn sheet 1)',
            'status': 'PLACEHOLDER: no photograph; roof, heights and machinery assumed'}
    json.dump(info, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

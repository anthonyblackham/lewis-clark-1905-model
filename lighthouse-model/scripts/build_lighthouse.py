"""The model lighthouse that stood in Guild's Lake off the neck of the peninsula: out/lighthouse.glb + placement.json.

    python lighthouse-model/scripts/build_lighthouse.py

Feet; x east, y up from the lake's surface (18 ft, city datum), z south. Where every number comes from is in README.md."""
import json, math, sys
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(H.parent / 'building-kit'))
from mesh import Mesh, write_glb
AT = (7636532., 693600.); WATER = 18.
# (height above the water, radius), read off the rooftop photo at 0.67 ft a pixel
SKIN = [(1.2, 10.4), (4., 9.6), (6.7, 8.), (9.3, 6.5), (12., 5.7), (14.7, 5.), (17.3, 4.6), (20., 4.2), (24., 3.7), (30., 3.35), (36., 3.1), (46., 2.9), (54.2, 2.8)]
BANDS = [('red_foot', 0, 3), ('rose_foot', 3, 5), ('tower', 5, len(SKIN) - 1)]      # rings; the glow at night fades from red to white up the foot
MATS = {'globe_pane_tower': ([.95, .94, .90, 1], .85), 'globe_pane_red_foot': ([.95, .94, .90, 1], .85), 'globe_pane_rose_foot': ([.95, .94, .90, 1], .85), 'white': ([.93, .92, .88, 1], .85), 'dark': ([.16, .16, .17, 1], .6),
        'globe_lens': ([.98, .97, .92, 1], .3), 'deck': ([.52, .46, .37, 1], .95), 'pile': ([.30, .25, .20, 1], .95)}      # globe_*: glows in night mode
SEG = 24


def turn(m, mat, i0, i1):
    P = np.array(SKIN, float); a = np.linspace(0, 2 * math.pi, SEG + 1); d = np.gradient(P, axis=0)[i0:i1 + 1]; P = P[i0:i1 + 1]; pos, nrm, idx = [], [], []
    for (y, r), (dy, dr) in zip(P, d):
        for t in a: n = np.array([dy * math.cos(t), -dr, dy * math.sin(t)]); pos.append((r * math.cos(t), y, r * math.sin(t))); nrm.append(n / np.linalg.norm(n))
    k = SEG + 1
    for i in range(len(P) - 1):
        for j in range(SEG): q = i * k + j; idx += [q, q + k, q + 1, q + 1, q + k, q + k + 1]
    m.add(mat, pos, nrm, idx)


def main():
    m = Mesh(MATS); C = lambda mat, y0, y1, r, cap=None, seg=SEG: m.cyl(mat, (0, y0, 0), (0, y1, 0), r, seg=seg, cap=cap or mat)      # noqa: E731
    for n, a, b in BANDS: turn(m, 'globe_pane_' + n, a, b)
    m.box('deck', -12.5, 17.5, .4, 1.2, -12.5, 12.5)                                          # the low platform, longer toward the east
    for x in (-11.5, -4, 4, 11.5, 16.5):
        for z in (-11.5, 0, 11.5): m.cyl('pile', (x, -9, z), (x, .4, z), .5, seg=8, cap='pile')
    C('white', 54.2, 55.4, 4.3)                                                                 # the gallery, its rail, the light
    for y in (57., 58.3):
        for i in range(SEG):
            p = [(4.1 * math.cos(t), y, 4.1 * math.sin(t)) for t in (2 * math.pi * i / SEG, 2 * math.pi * (i + 1) / SEG)]; m.cyl('white', *p, .07, seg=5, cap='white')
    for i in range(12): t = 2 * math.pi * i / 12; m.cyl('white', (4.1 * math.cos(t), 55.4, 4.1 * math.sin(t)), (4.1 * math.cos(t), 58.3, 4.1 * math.sin(t)), .1, seg=5, cap='white')
    C('dark', 55.4, 56.4, .9); m.cyl('dark', (0, 58.2, -1.3), (0, 58.2, 1.2), 1.6, seg=16, cap='dark'); m.cyl('globe_lens', (0, 58.2, 1.2), (0, 58.2, 1.35), 1.45, seg=16, cap='globe_lens')
    out = H / 'out'; t, b = write_glb(m, out / 'lighthouse.glb', 0., 'Lighthouse1905', 'lighthouse-model/scripts/build_lighthouse.py')
    (out / 'placement.json').write_text(json.dumps({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': AT[0], 'origin_n': AT[1], 'rotation_ccw_deg': 0., 'grade_ft': WATER,
        'glb_axes': "GLB +X = east, +Y up from the lake's surface, +Z = south. Metres.", 'top_ft': 59.8}, indent=1))
    print(t, 'triangles', b, 'bytes')


if __name__ == '__main__': main()

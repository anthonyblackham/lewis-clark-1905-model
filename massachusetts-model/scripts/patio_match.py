"""Where the front patio's balustrade stands: read from two front photos with different camera distances.

O24 (viewer/photos) and the author's front photo (data/front_user_2026-12-21.webp, 1941 x 905 px) are each fitted to the
model's known points; the same rail edges are then projected onto planes v = const. The right plane is the one where both
photos give the same height. Heights are ft above the terrace. Prints only; build_massachusetts.py holds the values used.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'scripts'), str(ROOT.parent / 'building-kit')]
import camera_match as M  # noqa: E402
import camfit  # noqa: E402

ns = dict(M.FIXED); ns.update(json.load(open(ROOT / 'data' / 'fitted_dims.json')))
pts = json.load(open(ROOT / 'data' / 'photo_points.json', encoding='utf-8'))['O24']['points']
USER = [(962, 205), (697, 322), (1228, 322), (420, 350), (1466, 350), (729, 377), (729, 672), (887, 377), (887, 672),
        (1041, 377), (1041, 672), (1192, 377), (1192, 672)]          # the same points as O24's, in order
photos = {'O24': {'pts': pts, 'w': 1600, 'h': 1221, 'mirrored': False, 'cam_uv': [40, -45]},
          'user': {'pts': [dict(p, px=list(q)) for p, q in zip(pts, USER)], 'w': 1941, 'h': 905, 'mirrored': False, 'cam_uv': [45, -70]}}
cam = {}
for n, ph in photos.items():
    _, c = M.fit_spot(ph, ns, [], sigma=60.0); cam[n] = c[:9]
    R = cv2.Rodrigues(c[:3])[0]
    print(n, 'camera u, y, v', (-R.T @ c[3:6]).round(1), 'rms', round(camfit.report(ph, c, ns)[0], 1), 'px')


def at(n, px, v):
    ph = photos[n]
    f = lambda q: (camfit.project(cam[n], np.array([[q[0], q[1], v]]), ph['w'], ph['h'])[0] - px)
    return least_squares(f, [48, 2]).x


for nm, a, b in (('rail top, NE', (400, 850), (640, 657)), ('rail base, NE', (400, 908), (640, 706)),
                 ('rail top, SW', (1215, 847), (1310, 642)), ('rail base, SW', (1215, 906), (1310, 690))):
    print(nm, ' '.join(f"v {v:+d}: {at('O24', a, v)[1]:.1f}/{at('user', b, v)[1]:.1f}" for v in (-8, -4, -2, 0, 1, 2, 3, 6)))
for v in (0, 1, 2, 3):
    print(f'rail ends at v {v}:', [at('user', q, v).round(1).tolist() for q in ((145, 660), (145, 757), (1735, 633))],
          '(u, y): NE top, NE lattice foot, SW top')

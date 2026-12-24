"""The traced photo (data/photo_2022654047.json) laid on the fair-time ground. hit(x, y, up) = where the ray through a pixel meets the
ground raised by `up` ft (EPSG:2913)."""
import json, math, sys  # noqa: E401
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; LC = R.parent; sys.path[:0] = [str(LC / 'small-buildings-model/scripts')]
from kit import ground  # noqa: E402
J = json.load(open(R / 'data/photo_2022654047.json')); C = J['camera']; O = np.array(C['e_n_z']); FP = C['focal_px']
_y, _p, _r = C['yaw_pitch_roll_rad']
AX = np.array([math.sin(_y) * math.cos(_p), math.cos(_y) * math.cos(_p), math.sin(_p)]); _a = np.array([math.cos(_y), -math.sin(_y), 0.]); _b = np.cross(_a, AX)
RT, UP = _a * math.cos(_r) + _b * math.sin(_r), _b * math.cos(_r) - _a * math.sin(_r)


def hit(x, y, up=0.):
    d = AX + RT * (x - C['cx']) / FP - UP * (y - C['cy']) / FP; f = lambda t: O[2] + d[2] * t - ground(O[0] + d[0] * t, O[1] + d[1] * t) - up      # noqa: E731
    a = 330.
    while f(a + 4) > 0 and a < 1500: a += 4
    b = a + 4
    for _ in range(20): c = (a + b) / 2; a, b = (c, b) if f(c) > 0 else (a, c)
    return O[0] + d[0] * a, O[1] + d[1] * a


def pixel(e, n, z):
    v = np.array([e, n, z]) - O; k = v @ AX; return C['cx'] + FP * (v @ RT) / k, C['cy'] - FP * (v @ UP) / k


def ring(name, group, up=0.): return [hit(*p, up) for p in J[group][name]]

"""bar(): a square stick from a to b (copied from hospital-model/scripts/build_hospital.py)"""
import numpy as np


def bar(m, mat, a, b, t=.13, d=None):
    """square stick from a to b"""
    a, b = np.array(a, float), np.array(b, float); ax = (b - a) / np.linalg.norm(b - a); r = np.array([0, 1., 0]) if abs(ax[1]) < .9 else np.array([1., 0, 0]); u = np.cross(ax, r); u /= np.linalg.norm(u); v = np.cross(u, ax); d = d or t
    q = [u * t / 2 + v * d / 2, -u * t / 2 + v * d / 2, -u * t / 2 - v * d / 2, u * t / 2 - v * d / 2]
    for i in range(4):
        f = [a + q[i], a + q[(i + 1) % 4], b + q[(i + 1) % 4], b + q[i]]; c = np.cross(f[1] - f[0], f[2] - f[0]); m.poly(mat, f if c @ (q[i] + q[(i + 1) % 4]) > 0 else f[::-1])

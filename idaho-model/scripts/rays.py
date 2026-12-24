"""Rays through photo pixels (1600-px copies) in the plan frame, ft from the porch floor."""
import json
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; FT = .3048
C = json.load(open(R / 'viewer' / 'cams.json')); H = {p['id']: p['h'] for p in json.load(open(R / 'viewer' / 'photos' / 'photos.json'))}


def axes(k):
    q = C[k]; p = np.array(q['pos']) / FT; f = np.array(q['look']) / FT - p; f /= np.linalg.norm(f); u = np.array(q['up'])
    return p, f, u, np.cross(f, u), q


def ray(k, x, y):
    p, f, u, r, q = axes(k)
    return p, f + r * (x - 800 - q['shift'][0] * 1600) / q['f_px'] - u * (y - H[k] / 2 - q['shift'][1] * 1600) / q['f_px']


def at(k, x, y, ax, v):
    p, d = ray(k, x, y); return (p + (v - p[ax]) / d[ax] * d).round(1).tolist()


def px(k, P):
    p, f, u, r, q = axes(k); d = np.array(P, float) - p; z = d @ f
    return round(800 + q['shift'][0] * 1600 + q['f_px'] * (d @ r) / z), round(H[k] / 2 + q['shift'][1] * 1600 - q['f_px'] * (d @ u) / z)


def meet(a, b):
    """Closest point of two rays, and their gap."""
    (p, d), (q, e) = ray(*a), ray(*b); s, t = np.linalg.lstsq(np.c_[d, -e], q - p, rcond=None)[0]
    A, B = p + s * d, q + t * e; return ((A + B) / 2).round(1).tolist(), round(float(np.linalg.norm(A - B)), 1)

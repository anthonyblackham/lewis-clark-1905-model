"""Measure through a model's solved cameras: R = Rays(root); R.P('J109', (x, y), 'z', 0) = where that pixel meets the plane z = 0."""
import json
from pathlib import Path
import cv2, numpy as np


class Rays:
    def __init__(self, root):
        root = Path(root); self.C = {k: np.array(v) for k, v in json.load(open(root / 'data/cams_raw.json')).items()}
        self.S = {k: cv2.imread(str(root / 'viewer/photos' / f'{k}.jpg')).shape[1::-1] for k in self.C}; self.d = json.load(open(root / 'data/fitted_dims.json'))

    def ray(self, i, px):
        c = self.C[i]; w, h = self.S[i]; R = cv2.Rodrigues(c[:3])[0]
        return -R.T @ c[3:6], R.T @ np.array([(px[0] - w / 2 - c[7] * w) / c[6], (px[1] - h / 2 - c[8] * w) / c[6], 1.])

    def P(self, i, px, ax, val):
        o, v = self.ray(i, px); j = 'xyz'.index(ax); return [round(float(q), 1) for q in o + (val - o[j]) / v[j] * v]

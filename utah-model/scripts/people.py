"""Scale check: heights of the people in JWpic-000117 (feet on the ground or the porch floor) at the model's scale."""
import json
import math
import numpy as np
import camera_match as C

cam = json.load(open(C.ROOT / 'viewer' / 'cams.json'))['J117']
w, h = 1600, 1175
import cv2
h = cv2.imread(str(C.ROOT / 'viewer' / 'photos' / 'J117.jpg')).shape[0]
p = np.array(cam['pos']) / .3048; f = np.array(cam['look']) / .3048 - p; f /= np.linalg.norm(f)
up = np.array(cam['up']); r = np.cross(f, up); r /= np.linalg.norm(r); dn = -up
def ray(px):
    d = f + r * (px[0] - w / 2 - cam['shift'][0] * w) / cam['f_px'] + dn * (px[1] - h / 2 - cam['shift'][1] * w) / cam['f_px']
    return d
for n, foot, head, y in json.load(open(C.ROOT / 'data' / 'photo_points.json'))['_people']:
    d = ray(foot); t = (float(y) - p[1]) / d[1]; F = p + d * t
    e = ray(head); k = np.hypot(*(F - p)[[0, 2]]) / np.hypot(*e[[0, 2]])
    print(f'{n:<12} at u {F[0]:5.1f} v {F[2]:6.1f}  height {p[1] + e[1] * k - float(y):.2f} ft')

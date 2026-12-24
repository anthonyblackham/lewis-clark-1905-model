"""Library of Congress stereoview 2022653989 (J. A. Blosser), left picture: solve its camera in world feet from the Agricultural Building behind
the cottage (agricultural-model). Pixels of the 5861 px master. Writes data/stereo_cam.json (e, n, elev, yaw, pitch, roll, f, cx, cy)."""
import json, math; from pathlib import Path
import numpy as np; from scipy.optimize import least_squares
R = Path(__file__).resolve().parents[1]
P = json.load(open(R.parent / 'agricultural-model/out/placement.json')); a = math.radians(P['rotation_ccw_deg']); X0 = 238.8
D = json.load(open(R.parent / 'agricultural-model/data/fitted_dims.json'))
def ag(u, w, y): x, z = u - X0, w - 113.6; return (P['origin_e'] + x * math.cos(a) + z * math.sin(a), P['origin_n'] + x * math.sin(a) - z * math.cos(a), P['grade_ft'] + y)
G = D['GAB']; PTS = [((1650, 1010), ag(238.8, 113.6, D['DC']), 1), ((1650, 943), ag(238.8, 113.6, D['LT']), .6),
 ((1345, 1207), ag(477, 33.8, G), 1), ((1515, 1207), ag(441.8, .6, G), 1), ((864, 1229), ag(477, 193.4, G), 1), ((2302, 1278), ag(35.8, .6, G), 1),
 ((1375, 1262), ag(468.3, 9.3, D['CBC']), 0.), ((1838, 1242), ag(285.4, .7, D['PCOR']), .7), ((2080, 1257), ag(192.2, .7, D['PCOR']), .7),
 ((1558, 1440), ag(427, .6, 0), .0), ((2327, 1440), ag(20.9, .6, 0), .5), ((1935, 1440), ag(238.8, .7, 0), 0)]
W0 = np.array([p[1] for p in PTS]); U = np.array([p[0] for p in PTS], float); w = np.array([p[2] for p in PTS])
def proj(c, Q):
    e, n, z, yaw, pit, rol, f, cx, cy = c; F = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)]); Rr = np.array([math.cos(yaw), -math.sin(yaw), 0]); Up = np.cross(Rr, F)
    r = math.cos(rol) * Rr + math.sin(rol) * Up; u = math.cos(rol) * Up - math.sin(rol) * Rr; d = np.asarray(Q, float) - [e, n, z]; k = d @ F
    return np.c_[cx + f * (d @ r) / k, cy - f * (d @ u) / k]
def ray(c, px):
    e, n, z, yaw, pit, rol, f, cx, cy = c; F = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)]); Rr = np.array([math.cos(yaw), -math.sin(yaw), 0]); Up = np.cross(Rr, F)
    r = math.cos(rol) * Rr + math.sin(rol) * Up; u = math.cos(rol) * Up - math.sin(rol) * Rr; q = F + r * (px[0] - cx) / f - u * (px[1] - cy) / f; return np.array([e, n, z]), q / np.linalg.norm(q)
def res(c): return np.r_[((proj(c, W0) - U) * w[:, None] / 4).ravel(), (c[5]) / .02, (c[7] - 1730) / 40, (c[8] - 1380) / 120, (c[6] - 3200) / 900]
if __name__ == '__main__':
    best = None
    for dx in (-900, -600, -300):
        for dy in (-600, -300, 0, 300):
            e, n = 7636724 + dx, 690173 + dy; yaw = math.atan2(7636900 - e, 690050 - n)
            q = least_squares(res, [e, n, 110, yaw, 0, 0, 3000, 1730, 1380], x_scale=[100, 100, 20, .1, .1, .02, 500, 50, 50], loss='soft_l1', max_nfev=400)
            if best is None or q.cost < best.cost: best = q
    c = best.x; print('cost', best.cost, 'cam', c[:3].round(1), 'yaw', round(math.degrees(c[3]) % 360, 2), 'pitch', round(math.degrees(c[4]), 2), 'f,c', c[6:].round(0)); print((proj(c, W0) - U).round(1).tolist()); json.dump(c.tolist(), open(R / 'data/stereo_cam.json', 'w'))
    for k, px, y in (('chimney gable near corner base', (2505, 2447), 36), ('right gable far corner base', (2720, 2400), 36), ('left end base', (1615, 2268), 36), ('ginseng near base', (1130, 2445), 36), ('gins right', (1560, 2320), 36), ('gins left', (1005, 2400), 36)):
        for yy in (30, 34, 38): o, q = ray(c, px); t = (yy - o[2]) / q[2]; print(k, yy, (o + t * q).round(0)[:2], end=' | ')
        print()

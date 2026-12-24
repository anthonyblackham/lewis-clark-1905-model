"""The Grand Stairway's upper half from two photographs at once (2026-12-23; the far points corrected 2026-12-24): Portland City Archives A2004-002.781
(June 1905, from the Shoot the Chutes tower's platform) and UO PH037 b216 00922 (4 April 1905, from the bandstand). 781's camera is held by the lamps, the
Agricultural Building's windows and cornices and the roof peaks of the Foreign Exhibits' towers; 00922's is the one stair_tri3.py found; the z of every
flight's foot and head is free and its level is held to about half a foot of the Sanborn's (64.3, 71, 85.5). The first run took the towers' flagpole tips for their roofs,
and one tower for the next, and read the levels 5-8 ft too high; now 2-4 ft
high up the hill. The stations moved only 4-6 ft, so stairway.py stands.
    python stair_top.py            prints the fits; the first one's camera goes to data/cam_781_joint.json (e, n, z ft, yaw, pitch, roll, focal px at 2400 wide)"""
import json, math, sys
from pathlib import Path
import cv2, numpy as np
from scipy.optimize import least_squares
H = Path(__file__).resolve().parents[1]
q0 = np.array(json.loads((H / 'data/cam_781.json').read_text())); q0[6] *= 1.5
c, s = math.cos(math.radians(33.72)), math.sin(math.radians(33.72))


def p781(q, X):                  # local (x, level, z) -> px of the 2400 px wide print
    X = np.atleast_2d(np.asarray(X, float)); W = np.c_[7636300.016 + X[:, 0] * c + X[:, 2] * s, 690592.344 + X[:, 0] * s - X[:, 2] * c, X[:, 1]]
    a, p, r = q[3:6]; f = np.array([np.sin(a) * np.cos(p), np.cos(a) * np.cos(p), np.sin(p)]); r0 = np.array([np.cos(a), -np.sin(a), 0]); d = np.cross(f, r0)
    R = np.cos(r) * r0 + np.sin(r) * d; D = np.cos(r) * d - np.sin(r) * r0; v = W - q[:3]; w = v @ f
    return np.c_[1200 + q[6] * (v @ R) / w, 858 + q[6] * (v @ D) / w]


q9 = np.load(H / 'data/stair_tri3.npy')[:9]; R9 = cv2.Rodrigues(q9[:3])[0]


def p922(X):
    Y = (np.atleast_2d(np.asarray(X, float)) - [0, 21, 0]) @ R9.T + q9[3:6]
    return q9[6] * Y[:, :2] / Y[:, 2:3] + [800, 509.5] + q9[7:9]


LAMPS = [((17, 67.2, 260.1), (200, 681)), ((-17, 67.2, 260.1), (305, 681)), ((17.06, 76.2, 322.8), (400, 638)), ((-17.06, 76.2, 322.8), (501, 634)), ((16.5, 61, 223.5), (68, 711)), ((-16.5, 61, 223.5), (171, 721))]      # saucers, from stair_tri3
AGR = [((268.5, 125.0, 598.6), (486, 442)), ((244.2, 125.0, 598.5), (538, 440)), ((219.7, 125.0, 598.6), (590, 439)), ((195.2, 125.0, 598.6), (645, 436)), ((267.9, 113.2, 598.5), (487, 476)), ((243.7, 113.2, 598.6), (538, 474)),
       ((219.2, 113.2, 598.6), (591, 471)), ((195.1, 113.2, 598.7), (646, 470)), ((267.6, 98.2, 598.9), (487, 521)), ((243.4, 98.2, 598.9), (538, 520)), ((218.7, 98.2, 599.0), (591, 518)), ((194.7, 98.2, 599.1), (646, 517)),
       ((311.1, 130.0, 592.2), (391, 424)), ((153.6, 133.7, 592.1), (731, 409)), ((128.8, 134.7, 619.0), (833, 409)), ((134.4, 127.8, 661.2), (894, 437)), ((134.4, 128.0, 686.5), (935, 438)), ((134.5, 128.1, 711.6), (974, 440)),
       ((134.6, 128.3, 736.9), (1010, 440)), ((134.6, 128.4, 762.5), (1045, 441)), ((121.1, 127.0, 790.5), (1110, 452)), ((121.3, 127.3, 864.1), (1199, 455))]      # the Agricultural Building
TOW = [((-136.9, 172.6, 599.2), (1550, 261)), ((-232.8, 172.6, 599.3), (1850, 243)), ((-136.9, 193.1, 782.1), (1739, 237)), ((-136.8, 193.1, 859.7), (1807, 256)), ((-232.9, 193.1, 782.2), (2020, 217)), ((-232.8, 193.1, 859.9), (2072, 238))]      # roof peaks
ROWS = ['C foot', 'C head', 'D foot', 'D head', 'T foot', 'T head', 'lamp front', 'lamp back']      # flights: C to the platform, D to the round landing, T to the terrace
IN781 = {'C foot': ((15, 0, (340, 722)), (-15, 0, (413, 723))), 'C head': ((15, 0, (403, 687)), (-15, 0, (480, 685))), 'D foot': ((15, 0, (573, 659)), (-15, 0, (650, 660))), 'D head': ((15, 0, (625, 628)), (-15, 0, (700, 628))),
         'T foot': ((15, 0, (741, 616)),), 'T head': ((15, 0, (806, 562)), (-15, 0, (894, 560))), 'lamp front': ((17, 12.2, (621, 582)), (-17, 12.2, (718, 582))), 'lamp back': ((17, 12.2, (732, 572)), (-17, 12.2, (826, 567)))}
IN922 = {'C foot': [(-14.5, [767.0, 477.9]), (14.5, [633.6, 478.0])], 'C head': [(-14.5, [758.1, 442.9])], 'D foot': [(-14.5, [739.1, 433.5])], 'D head': [(-14.5, [735.7, 413.2])], 'T foot': [(-14.5, [727.6, 411.6])], 'T head': [(-14.5, [722.2, 378.9]), (14.5, [644.8, 377.9])]}
Z0 = [298.5, 321, 349, 362.5, 415, 443.8, 366, 414]; Y0 = [55.5, 63.9, 64.3, 71, 71, 85.5, 71, 71]


def fit(far, near):
    off = lambda q, L: p781(q, [a for a, _ in L]) - [u for _, u in L]      # noqa: E731
    def miss(v):
        q, z, y = v[:7], v[7:15], v[15:23]; e = [off(q, LAMPS).ravel() / 3, far * off(q, AGR).ravel() / 5, far * off(q, TOW).ravel() / 8]
        for i, n in enumerate(ROWS):
            e.append((p781(q, [(x, y[i] + up, z[i]) for x, up, _ in IN781[n]]) - [u for *_, u in IN781[n]]).ravel() / 3)
            e += [near * (p922((x, y[i], z[i]))[0] - u) / 2 for x, u in IN922.get(n, ())]
        e.append(np.array([y[6] - y[4], y[7] - y[4], y[4] - y[3], y[2] - y[1] - .4]) / .4)                                  # landings are level
        e += [(y[:6] - np.array([55.5, 63.9, 64.3, 71, 71, 85.5])) / .5, (z - Z0) / 60]
        return np.concatenate(e)
    runs = []
    for de, dn in ((0, 0), (150, -40), (60, 30)):
        a = q0.copy(); a[0] += de; a[1] += dn; a[2] = 105
        runs.append(least_squares(miss, np.r_[a, Z0, Y0], x_scale=np.r_[10, 10, 5, .02, .02, .02, 100, np.full(16, 3.)], loss='soft_l1', max_nfev=500))
    return min(runs, key=lambda r: r.cost)


for far, near, what in ((1, 1, 'both photographs'), (1, 0, '781 with the buildings'), (0, 1, 'without the buildings')):
    v = fit(far, near).x; print(what + ':', '  '.join(f'{n} z {v[7 + i]:.0f} level {v[15 + i]:.1f}' for i, n in enumerate(ROWS)))
    if far and near: (H / 'data/cam_781_joint.json').write_text(json.dumps([round(float(t), 6) for t in v[:7]]))

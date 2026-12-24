"""Camera for UO PH037 00865 (the drill team on the entrance plaza), solved from the row's own corners, feet and
ridge ends (px in the 1600-wide viewer copy; points read on the full scan, data/photo_points.json), with the camera
held near its tagged spot (photo_tags.csv) to within SIG ft. Writes data/fitted_dims.json and viewer/cams.json."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import plan  # noqa: E402

PTS = json.load(open(ROOT / 'data' / 'photo_points.json'))
CX, CY, WPX, HPX = 800, 633, 1600, 1266
SIG = 80.0


def frame(yaw, pitch):
    f3 = np.array([math.cos(yaw) * math.cos(pitch), math.sin(yaw) * math.cos(pitch), math.sin(pitch)])
    r3 = np.array([-math.sin(yaw), math.cos(yaw), 0.0])
    return f3, r3, np.cross(f3, r3) * -1 if False else np.cross(r3, f3) * -1


def project(X):
    cu, cv, ch, yaw, pitch, f, EH, RH = X
    f3, r3, u3 = frame(yaw, pitch)
    out = []
    for p in PTS['points']:
        u, v = eval(p['uv'][0], {}, vars(plan)), eval(p['uv'][1], {}, vars(plan))
        h = {'EH': EH, 'RH': RH, '0': 0.0}[p['h']]
        d = np.array([u - cu, v - cv, h - ch]); z = d @ f3
        out.append((CX + f * (d @ r3) / z, CY - f * (d @ u3) / z))
    return out


def main():
    tw = np.array(PTS['tag']); tag = plan.to_plan(*tw)
    def res(X):
        r = [a - b for pr, p in zip(project(X), PTS['points']) for a, b in zip(pr, p['px'])]
        return r + [(X[0] - tag[0]) / SIG * 3, (X[1] - tag[1]) / SIG * 3]
    best = None
    for yaw0 in np.radians([40, 60, 80]):
        s = least_squares(res, [tag[0], tag[1], 15, yaw0, 0, 1600, 23, 31])
        if best is None or s.cost < best.cost:
            best = s
    X = best.x; r = np.array(res(X)[:-2]).reshape(-1, 2)
    print('camera uv', np.round(X[:3], 1), 'yaw', round(math.degrees(X[3]), 1), 'pitch', round(math.degrees(X[4]), 2),
          'f', round(X[5]), 'EH', round(X[6], 2), 'RH', round(X[7], 2), 'rms', round(float(np.sqrt((r ** 2).sum(1).mean())), 2), 'px')
    for p, e in zip(PTS['points'], np.sqrt((r ** 2).sum(1))):
        print('  %-36s %5.1f' % (p['name'], e))
    if '--write' in sys.argv:
        json.dump({'EH': round(X[6], 2), 'RH': round(X[7], 2)}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)
        f3, r3, u3 = frame(X[3], X[4])
        M = 0.3048
        pos = [X[0] * M, X[2] * M, X[1] * M]                                    # model: x = u, y up, z = v (metres)
        look = [pos[0] + f3[0] * 30, pos[1] + f3[2] * 30, pos[2] + f3[1] * 30]
        fov = math.degrees(2 * math.atan(HPX / 2 / X[5]))
        json.dump({'U865': {'pos': pos, 'look': look, 'up': [u3[0], u3[2], u3[1]], 'fov': round(fov, 3),
                            'f_px': round(X[5], 1), 'shift': [0.0, 0.0], 'mirrored': False}},
                  open(ROOT / 'viewer' / 'cams.json', 'w'), indent=1)


if __name__ == '__main__':
    main()

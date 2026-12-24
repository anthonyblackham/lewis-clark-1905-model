"""Warp a georeferenced clip (data/clips/*.png + .pgw) into the lakefront frame for reading: x -X..X, z Z0..Z1, at
px_per_ft. python scripts/plan_frame.py groundplan out.png [X Z0 Z1 ppf]"""
import sys
from pathlib import Path
import cv2
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import frame as F  # noqa: E402


def warp(name, X=300.0, Z0=-80.0, Z1=620.0, ppf=1.5):
    img = cv2.imread(str(ROOT / 'data' / 'clips' / f'{name}.png'))
    a, d, b, e, c, f = [float(v) for v in (ROOT / 'data' / 'clips' / f'{name}.pgw').read_text().split()]
    W, H = int(2 * X * ppf), int((Z1 - Z0) * ppf)
    u, v = np.meshgrid(np.arange(W), np.arange(H))
    x = X - u / ppf                       # +x drawn on the left (as seen looking up the stair)
    z = Z1 - v / ppf                      # up-slope at the top
    xs, zs = x.ravel(), z.ravel()
    E = np.empty_like(xs); N = np.empty_like(xs)
    for i in range(0, len(xs), 200000):
        for k in range(i, min(i + 200000, len(xs))):
            pass
    C, S = F.C, F.S
    gx, gz = xs, zs + F.ZB
    E = F.GO[0] + gx * C + gz * S
    N = F.GO[1] + gx * S - gz * C
    det = a * e - b * d
    col = (e * (E - c) - b * (N - f)) / det
    row = (-d * (E - c) + a * (N - f)) / det
    out = cv2.remap(img, col.reshape(H, W).astype(np.float32), row.reshape(H, W).astype(np.float32), cv2.INTER_LINEAR,
                    borderValue=(255, 255, 255))
    for zz in range(int(Z0 // 50 * 50), int(Z1) + 1, 50):
        yy = int((Z1 - zz) * ppf); cv2.line(out, (0, yy), (W, yy), (255, 0, 0), 1); cv2.putText(out, f'z{zz}', (2, yy - 2), 0, 0.4, (255, 0, 0), 1)
    for xx in range(-int(X) // 50 * 50, int(X) + 1, 50):
        uu = int((X - xx) * ppf); cv2.line(out, (uu, 0), (uu, H), (0, 0, 255), 1); cv2.putText(out, f'x{xx}', (uu + 2, 12), 0, 0.4, (0, 0, 255), 1)
    return out


if __name__ == '__main__':
    args = sys.argv[3:]
    cv2.imwrite(sys.argv[2], warp(sys.argv[1], *map(float, args)))

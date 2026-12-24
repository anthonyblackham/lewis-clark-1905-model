"""Gridded crop of a photo from its full-resolution source, in viewer-copy pixel coordinates:
python scripts/hicrop.py PID name vx0 vy0 vx1 vy1 step out_width"""
import json, sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import prep_photos as P  # noqa: E402  (re-runs the prep; cheap)
pid, name, vx0, vy0, vx1, vy1, step, ow = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:9])
rel, crop = [(r, c) for i, r, l, c in P.PICKS if i == pid][0]
im = Image.open(P.SRC / rel); W, H = im.size
cx0, cy0, cx1, cy1 = (crop[0] * W, crop[1] * H, crop[2] * W, crop[3] * H) if crop else (0, 0, W, H)
s = 1600 / max(cx1 - cx0, cy1 - cy0)
c = np.array(im.crop((int(cx0 + vx0 / s), int(cy0 + vy0 / s), int(cx0 + vx1 / s), int(cy0 + vy1 / s))).convert('RGB'))[:, :, ::-1].copy()
c = cv2.resize(c, (ow, int(ow * c.shape[0] / c.shape[1])))
fx, fy = c.shape[1] / (vx1 - vx0), c.shape[0] / (vy1 - vy0)
for v in range((vx0 // step + 1) * step, vx1, step):
    X = int((v - vx0) * fx); cv2.line(c, (X, 0), (X, c.shape[0]), (0, 0, 255), 1); cv2.putText(c, str(v), (X + 2, 12), 0, 0.35, (0, 0, 255), 1)
for v in range((vy0 // step + 1) * step, vy1, step):
    Y = int((v - vy0) * fy); cv2.line(c, (0, Y), (c.shape[1], Y), (255, 0, 0), 1); cv2.putText(c, str(v), (2, Y - 2), 0, 0.35, (255, 0, 0), 1)
cv2.imwrite(f'logs/{name}.png', c)

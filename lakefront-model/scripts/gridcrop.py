"""Gridded crops of a photo for picking points: python scripts/gridcrop.py PHOTO name x0 y0 x1 y1 step scale"""
import sys
import cv2
p, name, x0, y0, x1, y1, step, scale = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8]), float(sys.argv[8])
im = cv2.imread(p)[y0:y1, x0:x1]
c = cv2.resize(im, None, fx=scale, fy=scale)
for x in range((x0 // step + 1) * step, x1, step):
    X = int((x - x0) * scale); cv2.line(c, (X, 0), (X, c.shape[0]), (0, 0, 255), 1); cv2.putText(c, str(x), (X + 2, 12), 0, 0.4, (0, 0, 255), 1)
for y in range((y0 // step + 1) * step, y1, step):
    Y = int((y - y0) * scale); cv2.line(c, (0, Y), (c.shape[1], Y), (255, 0, 0), 1); cv2.putText(c, str(y), (2, Y - 2), 0, 0.4, (255, 0, 0), 1)
cv2.imwrite(f'logs/{name}.png', c)

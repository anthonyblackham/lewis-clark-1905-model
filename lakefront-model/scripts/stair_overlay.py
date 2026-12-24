"""Draws the modelled stair's edges on 00922 and b225 00025 with the cameras of stair_tri3.py, to check the build: out dir as argument."""
import sys, glob; from pathlib import Path; sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2] / 'building-kit')]  # noqa: E401,E702
import cv2, numpy as np, stair_tri as T, stairway as S  # noqa: E401
v = np.load(T.R / 'data/stair_tri3.npy'); q = v[:9]; out = Path(sys.argv[1]); LC = T.R.parent
L = []; add = lambda c, *p: L.append((c, np.array(p, float)))      # noqa: E731
R, G, B, Y = (0, 0, 255), (0, 200, 0), (255, 90, 0), (0, 200, 255)
def fl(z0, z1, y0, y1, w, n, c):      # noqa: E302
    for i in range(n): z = z0 + (z1 - z0) * i / n; y = y0 + (y1 - y0) * (i + 1) / n; add(c, (-w / 2, y, z), (w / 2, y, z))
    for s in (-1, 1): add(c, (s * w / 2, y0, z0), (s * w / 2, y1, z1))
fl(S.Z_L0, S.Z_L1, S.Y_L0, S.Y_BLVD, S.W_L, S.N_L, R)
for j, (k, z0, z1, y0, y1) in enumerate(S.layout()):
    if k == 'flight': fl(z0, z1, y0, y1, S.W_U, S.UPPER[j][3], (R, G)[j // 2 % 2])
for s in (-1, 1):
    add(B, *[(x, S.court_y(z) + 3, z) for x, z in S.parapet(s)]); add(Y, *[(s * S.inner(t)[0], S.Y_CT + (S.Y_VIEW - S.Y_CT) * t + 3, S.inner(t)[1]) for t in np.linspace(0, 1, 9)])
    add(Y, *[(s * S.outer(t)[0], S.Y_CT + (S.Y_VIEW - S.Y_CT) * t + 2.6, S.outer(t)[1]) for t in np.linspace(0, 1, 9)])
    for x, z, y in ((17.2, 134.9, 40), (48.4, 157.4, 40.7), (47.9, 213.5, S.Y_CT), (16.5, S.Z_VC, S.Y_VIEW), (17, 260.1, S.Y_ROAD), (17, 322.8, 63.9)): add((255, 0, 255), (s * x, y, z), (s * x, y + 12.2, z))
for d in (0, 3): add(B, *[(x, S.Y_VIEW + d, z) for x, z in S.vp_arc(S.R_VP)])
add(Y, *[(S.SF_IN0 * np.sin(t), S.Y_CT + 1.7, S.Z_FOOT - 7 * np.cos(t) ** 2) for t in np.linspace(-1.57, 1.57, 17)])
def draw(im, f, k):      # noqa: E302
    for c, p in L: cv2.polylines(im, [np.round(f(p - [0, 21, 0]) * k * 8).astype(np.int32)], False, c, 1, 16, 3)
a = cv2.imread(str(T.R / 'viewer/photos/P922.jpg')); a = cv2.resize(a, None, fx=1.7, fy=1.7, interpolation=2); draw(a, lambda p: T.p922(q, p), 1.7); cv2.imwrite(str(out / 'ov922.jpg'), a[int(355 * 1.7):int(930 * 1.7), int(220 * 1.7):int(1260 * 1.7)])
a = cv2.imread(glob.glob(str(LC / 'sources/uo/PH037/ph037_b225_00025*_full.jpg'))[0]); k = 4.33; draw(a, T.p25, k); cv2.imwrite(str(out / 'ov25.jpg'), a[int(870 * k):int(1030 * k), int(1060 * k):int(1440 * k)])

"""Review page (viewer/, out/artifact/): the front photo, the back from the Water Chutes (solved in the cottage's own frame, because it had been moved by then), and the camp from the hill."""
import sys, json, shutil; from pathlib import Path
import cv2, numpy as np
R = Path(__file__).resolve().parents[1]; LC = R.parent; sys.path[:0] = [str(R / 'scripts'), str(LC / 'building-kit')]
from review_page import make  # noqa: E402
import camfit as C, build_burns as B  # noqa: E401,E402
S = R / 'data/match'; (S / 'viewer/photos').mkdir(parents=True, exist_ok=True); (S / 'out').mkdir(exist_ok=True); shutil.copy(R / 'out/placement.json', S / 'out')
W = lambda n, im, w, h: cv2.imwrite(str(S / f'viewer/photos/{n}.jpg'), cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA), [1, 92])      # noqa: E731
c = json.load(open(R / 'data/cam.json')); im = cv2.imread(str(LC / 'sources/mcl/downloads/JWpic-000151.jpg')); W('front', im, c['W'], c['H'])
X0, Y0, X1, Y1 = 500, 200, 2960, 2550; im = cv2.imread(str(LC / 'sources/loc/stereographs/full/1s46408u.tif'))[Y0:Y1, X0:X1]; w, h = 1600, round(1600 * (Y1 - Y0) / (X1 - X0)); k = 1600 / (X1 - X0); W('back', im, w, h)
r = B.R; g = [(2505, 2447), (1615, 2268), (2720, 2400), (1610, 2140), (1712, 2003), (1855, 2310), (1891, 2311), (2167, 2318), (2191, 2318), (1997, 2050), (2380, 2105), (2650, 2095)]
along = lambda s: (r[0] + (r[1] - r[0]) * s / np.linalg.norm(r[1] - r[0]))      # noqa: E731
P3 = [(*r[0], 0), (*r[2], 0), (0, 0, 0), (*r[2], B.D['K2'] + .25), None, (*along(47.4), 0), (*along(44.4), 0), (*along(23.8), 3.4), (*along(22.), 3.4), (48.5, -8, 14.4), (14.75, -7.85, 14.6), (1.1, -6.6, 17.7)]
P3[4] = (*((B.F[2] + r[2]) / 2), 15.25); X = np.array([(a, y, z) for a, z, y in P3], float); U = (np.array(g, float) - (X0, Y0)) * k
from scipy.optimize import least_squares  # noqa: E402
def res(x): return np.r_[((C.project(x, X, w, h) - U) / 4).ravel(), x[7] / .05, x[8] / .05, (x[6] - 4091 * k) / 200]
q = C.solve(X, U, w, h); x = least_squares(res, np.r_[q.x[:7], 0, 0], x_scale='jac', loss='soft_l1', max_nfev=600).x; print('back view residuals px', np.linalg.norm(C.project(x, X, w, h) - U, axis=1).round(1), 'f', round(x[6]), 'cam', (-cv2.Rodrigues(x[:3])[0].T @ x[3:6]).round())
json.dump({'front': C.viewer_cam(c['cam'], c['W'], c['H'], 0.), 'back': C.viewer_cam(x, w, h, 0.)}, open(S / 'viewer/cams.json', 'w'))
M = .3048; p = lambda x, y, z: (round(x * M, 2), round(y * M, 2), round(z * M, 2))      # noqa: E731
make(R, 'burns_review.glb', "Robert Burns' Cottage, 1905", "Interactive 3D model of the copy of Robert Burns' birthplace at the 1905 Lewis and Clark Exposition in Portland, with the ginseng lattice beside it, the Exposition Guards' camp, and archival photographs to lay over them.",
 "The Burns Cottage Association's copy of the poet's birthplace in Alloway, admission 10 cents (concession no. 61, Sanborn feature 299), with the ginseng lattice (297) beyond it. It is shown at its June 1905 site off St. Helens Road. <b>It was moved during the fair:</b> a stereoview taken from the Water Chutes shows it east of the Trail, and another from the hill shows this lot empty. The front, roof and flags are measured from the first photograph; the back wall from the second. <b>Assumed:</b> the ginseng lattice above its outline, the inside, what the third, furled flag was, and all colors. The camp and pergola are simplified background.",
 {'Front': (p(32, 7, 62), p(34, 6, 0), 60), 'Doorway and signs': (p(20, 5.5, 22), p(18, 5.5, 0), 58), 'Chimney gable': (p(-34, 9, 14), p(6, 7, -8), 45), 'Thatch and flags': (p(-6, 26, 34), p(34, 12, -8), 50), 'Back': (p(30, 12, -66), p(36, 6, -10), 60), 'Ginseng lattice': (p(34, 13, 58), p(76, 4, 16), 48), 'Camp and pergola': (p(-60, 80, 40), p(10, 0, -190), 50), 'Aerial': (p(-55, 75, 90), p(36, 2, -15), 48)},
 [('front', 'The front (MCL JWpic-000151)', ('burns-model/data/match', 'front'), None), ('back', 'The back, after the move (LoC 2022653989)', ('burns-model/data/match', 'back'), None), ('camp', 'The camp from the hill; the cottage already gone (LoC 2022654047)', ('trail-model', 'hill'), (.117, .56, 1., .9))], sun=(-70, 80, 95))

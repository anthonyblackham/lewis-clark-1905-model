"""Checks on band_joint.py's answer: column line, plaza slope (wall over the lake, people), and AM00165 with its camera refitted to the new bandstand."""
import sys; from pathlib import Path; D = Path(__file__).resolve().parent; sys.path.insert(0, str(D))  # noqa: E401,E702
import math, numpy as np, cv2; from scipy.optimize import least_squares  # noqa: E401,E702
import band_joint as J, band25 as B; from band25 import g1, g2, F, O  # noqa: E401,E702
p = np.load(D / 'band_joint.npy'); q, r, v = p[:8], p[8:16], p[16:]; c = v[:2]
COL = [(4, g2(142, 452)), (3, g2(218, 527)), (2, g2(463, 557)), (1, g2(731, 552)), (0, g2(845, 515))]
f = lambda a: np.concatenate([B.pr(q, J.world(c[0] + a[0] / 2 / math.cos(math.pi / 8) * math.cos(math.radians(22.5 + 45 * k)), c[1] + a[0] / 2 / math.cos(math.pi / 8) * math.sin(math.radians(22.5 + 45 * k)), v[3] + .4)[None])[0] - u for k, u in COL])  # noqa: E731
s = least_squares(f, [42.]); print('columns across flats %.1f' % s.x[0], 'resid', s.fun.round(1))
# the west wall: its deck edge follows the Sanborn line; the deck's height there comes from the picture row
A_, B_ = np.array(B.LINE[0][0][:2]), np.array(B.LINE[0][1][:2])
for a in ((478, 505), (560, 548), (700, 640), (845, 755), (950, 822)):
    u = np.array(g1(*a)); g = lambda t: B.pr(q, np.array([[*(A_ + t[0] * (B_ - A_)), 21 + t[1]]]) - O)[0] - u  # noqa: E731
    t = least_squares(g, [.5, 2]).x; print('  wall edge', np.round(F.to_local(*(A_ + t[0] * (B_ - A_))), 0), 'deck %.1f ft' % (21 + t[1]))


def tall(q, prj, dropf, foot, head, base):
    g = dropf(q, foot, 21 + base); X = np.array([J.world(*g, base + t) for t in np.linspace(0, 10, 201)]); return g, np.argmin(abs(prj(q, X)[:, 1] - head[1])) / 20


def drop891(q, uv, z):
    M = cv2.Rodrigues(q[:3])[0]; cam = -M.T @ q[3:6]; d = M.T @ np.array([(uv[0] - J.PC[0]) / q[6], (uv[1] - J.PC[1] - q[7]) / q[6], 1.]); t = (z - cam[2]) / d[2]; e = cam + t * d + O; return np.array(F.to_local(e[0], e[1]))


print('people, height if the ground there is at 21 + b:')
for n, (a, b) in enumerate(B.MEN): print('  00025', n, [(b0, *np.round(tall(q, B.pr, B.drop_to, a, b, b0)[0], 0), tall(q, B.pr, B.drop_to, a, b, b0)[1]) for b0 in (0, 3, 5)])
for n, a, b in (('office woman', J.h1(1240, 790), J.h1(1240, 605)), ('bowler man', J.h1(1125, 1035), J.h1(1110, 580)), ('rail man', J.h2(1500, 465), J.h2(1515, 128)), ('boy', J.h2(1270, 463), J.h2(1240, 205)), ('bollard', J.h2(635, 572), J.h2(635, 267)), ('bollard R', J.h2(1665, 580), J.h2(1665, 257)), ('bollard L', J.h1(440, 1075), J.h1(450, 770))):
    print('  00891', n, [(b0, *np.round(tall(r, J.pr891, drop891, a, b, b0)[0], 0), tall(r, J.pr891, drop891, a, b, b0)[1]) for b0 in (0, 3, 5)])
print('east wall: deck height at the posts\' feet, on the Sanborn line')
A_, B_ = np.array(B.sb(900, 215)[:2]), np.array(B.sb(1028, 590)[:2])
for a in ((1410, 555), (1445, 582), (1480, 610), (1520, 635), (1557, 665), (1607, 705)):
    u = np.array(g2(*a)); g = lambda t: B.pr(q, np.array([[*(A_ + t[0] * (B_ - A_)), 21 + t[1]]]) - O)[0] - u  # noqa: E731
    t = least_squares(g, [.5, 2]).x; print('  ', np.round(F.to_local(*(A_ + t[0] * (B_ - A_))), 0), 'deck %.1f ft' % (21 + t[1]))
print('posts and lamps in 00025 (blur adds ~0.3 ft)')
for n, a, b, b0 in (('west post', g1(700, 645), g1(700, 566), 1.8), ('west post', g1(769, 697), g1(769, 613), 2.6), ('west post', g1(845, 755), g1(845, 670), 3.4), ('west post', g1(930, 818), g1(930, 732), 4.), ('lamp crown', g1(700, 645), g1(700, 448), 1.8), ('lamp crown', g1(845, 755), g1(848, 545), 3.4), ('Esplanade post', g2(1680, 545), g2(1680, 480), 0.)):
    print('  ', n, [round(float(x), 1) for x in (*tall(q, B.pr, B.drop_to, a, b, b0)[0], tall(q, B.pr, B.drop_to, a, b, b0)[1])])

"""MCL JWpic-000171 (from the hill above the American Inn) solved in world feet from the Government Building and the Trail, then
the Bridge of Nations' west face read off it: arch edges, lamps, landing -> data/west_face.json (u along the Trail frame, + south)."""
import sys, json, math
from pathlib import Path
R0 = Path(__file__).resolve().parents[1]; LC = R0.parent
sys.path[:0] = [str(LC / 'peninsula-model/scripts'), str(LC / 'trail-model/scripts'), str(LC / 'building-kit')]
import numpy as np
from scipy.optimize import least_squares
from solve_views import gv, cam, project
import frame as F
g = lambda x, y: (360 + x / 4, 880 + y / 4)      # crop -> full scan
PTS = [(g(785, 95), gv('94-UC', 'TT', 'F-22')), (g(1441, 90), gv('L-94-UC', 'TT', 'F-22')),
       (g(681, 410), gv('72-UC', 'TB', 'F-44')), (g(790, 410), gv('72-UC', 'TB', 'F')), (g(886, 405), gv('116-UC', 'TB', 'F')),
       (g(1341, 385), gv('L-116-UC', 'TB', 'F-44')), (g(1449, 388), gv('L-116-UC', 'TB', 'F')), (g(1537, 381), gv('L-72-UC', 'TB', 'F')),
       (g(363, 530), gv('45.8-UC', 'GE', '124')), (g(355, 1035), gv('-243-UC', 'PE', '389.8')), (g(597, 1050), gv('-243-UC', 'PE', '463.7')),
       (g(475, 965), gv('-243-UC', 'PEG', '426.75')), (g(355, 1222), gv('-243-UC', '0', '389.8')), (g(597, 1235), gv('-243-UC', '0', '463.7')),
       (g(985, 870), gv('-103.25-UC', 'PFG', '467.6'))]


q171 = lambda x, y: (968 + x * .592, 1134 + y * .592)      # noqa: E731
# waterline: the dark ovals are arch + reflection (night stereograph 2022654027), so the lake (18) is at mid-oval; 37.28 ft bays
PTS += [(q171(*p), (*F.to_world(u, -3.5), 18.)) for p, u in (((245, 147), -1522.), ((806, 216), -1080.), ((1020, 242), -929.), ((1685, 322), -515.))]


def solve():
    U = np.array([p[0] for p in PTS]); X = np.array([p[1] for p in PTS], float); best = None
    pri = [(7, 1345, 90), (8, 886, 90), (5, 0, .03)]
    for e0, n0, z0, h in ((7633800, 689700, 260, 25), (7634000, 690000, 200, 25), (7633400, 689900, 300, 35), (7634300, 689500, 250, 15)):
        def res(x): return np.r_[((project(cam(x), X) - U) / 3).ravel(), [(x[i] - v) / s for i, v, s in pri]]
        q = least_squares(res, [e0, n0, z0, math.radians(h), -.05, 0, 3500, 1345, 886], x_scale=[50, 50, 10, .05, .05, .01, 300, 50, 50], loss='soft_l1', max_nfev=800)
        if best is None or q.cost < best[0]: best = (q.cost, q.x, project(cam(q.x), X) - U)
    return best


def on_face(c, px, v):
    """pixel -> (u, y) on the vertical plane at Trail-frame v"""
    R, p, f, cx, cy = c; d = np.array([(px[0] - cx) / f, (px[1] - cy) / f, 1.]) @ R
    u0, v0 = F.to_plan(p[0], p[1]); u1, v1 = F.to_plan(p[0] + d[0], p[1] + d[1]); t = (v - v0) / (v1 - v0); return u0 + t * (u1 - u0), p[2] + t * d[2]


if __name__ == '__main__':
    cost, x, e = solve(); c = cam(x); print('cost', round(cost, 2), x[:3].round(), np.degrees(x[3:6]).round(2), x[6:].round()); print(e.round(1).tolist()); print('rms', np.sqrt((e ** 2).mean()).round(2))
    q = lambda x, y: (968 + x * .592, 1134 + y * .592)      # noqa: E731
    AR = [(230, 260), (273, 302), (316, 347), (361, 392), (406, 437), (451, 484), (496, 529), (543, 576), (591, 625), (639, 673), (688, 723), (738, 774), (788, 826), (1000, 1039), (1056, 1096), (1112, 1152), (1169, 1210), (1227, 1268), (1286, 1328), (1346, 1389), (1406, 1451), (1469, 1513), (1531, 1579), (1597, 1644), (1661, 1708)]
    Y = lambda x: float(np.interp(x, [245, 806, 1020, 1685], [147, 216, 242, 322]))      # noqa: E731  arch centres' line
    for a, b in AR: ua, ub = on_face(c, q(a, Y(a)), -3.5)[0], on_face(c, q(b, Y(b)), -3.5)[0]; print(round(ua, 1), round(ub, 1), 'c', round((ua + ub) / 2, 1), 'w', round(ub - ua, 1), 'y', round(on_face(c, q((a + b) / 2, Y((a + b) / 2)), -3.5)[1], 1))
    print('deck line near / far', [np.round(on_face(c, q(*p), -3.5), 1).tolist() for p in ((245, 117), (806, 180), (1020, 208), (1685, 283), (245, 133), (806, 201), (1020, 226), (1685, 304), (245, 161), (1685, 343))])
    print('lamps, east side', [round(on_face(c, q(X, Y(X) - 25), -51)[0], 1) for X in (337, 424, 513, 606, 700, 800, 904, 1010, 1118, 1230, 1345, 1593)])
    L = lambda x, y: (1330 + x / 7, 1200 + y / 7)      # noqa: E731
    print('landing', {k: np.round(on_face(c, L(*p), -3.5), 1).tolist() for k, p in dict(blockN_top=(920, 285), blockN_end=(1055, 300), stair_top=(1130, 330), blockS_top=(1370, 325), blockS_end=(1540, 350)).items()})
    print('crown', [np.round(on_face(c, q(*p), -3.5), 1).tolist() for p in ((245, 124), (806, 193), (1020, 219), (1685, 295))])
    R, p, f, cx, cy = c
    for k, P in dict(NW=(865, 500), SWtip=(1355, 565), S=(1620, 535), Ninner=(945, 465), stairfoot=(1245, 475), platN=(865, 500), blockNfoot=(1050, 480), box=(1540, 497)).items():
        px = L(*P); d = np.array([(px[0] - cx) / f, (px[1] - cy) / f, 1.]) @ R
        for z in (18., 20.): t = (z - p[2]) / d[2]; print(k, z, np.round(F.to_plan(p[0] + t * d[0], p[1] + t * d[1]), 1), end='  ')
        print()
    json.dump(dict(cam=x.tolist()), open(R0 / 'data/cam_171.json', 'w'))

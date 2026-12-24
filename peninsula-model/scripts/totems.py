"""The thirteen Alaska poles and the canoe (MCL JWpic-000146). Each pole's outline is traced from the photo, and the photo itself is laid on its front as a texture (attach);
backs are plain, colors unknown. Scale 17.1 scan px per foot (assumes the solved lens of UW AWC2860's copy; canoe comes to about 51 ft)."""
from parts import *  # noqa: F403
import cv2
PX = 17.1; TONES = {'t0': ([.12, .11, .10, 1], 1.), 't1': ([.29, .24, .19, 1], 1.), 't2': ([.45, .38, .30, 1], 1.), 't3': ([.63, .55, .43, 1], 1.), 't4': ([.83, .77, .64, 1], 1.)}
# centre x, scan row of the top of the strip; outline rows (row, left, right) in strip px: 2.4 across, 1.9 down, centre at 120
POLES = [(137, 836, [(28, 92, 120), (60, 80, 120), (85, 62, 150), (180, 62, 150), (192, 74, 143), (500, 76, 162), (1000, 82, 180)]), (369, 874, [(28, 90, 136), (85, 78, 150), (95, 80, 150), (145, 66, 162), (230, 66, 168), (450, 72, 172), (700, 76, 184), (845, 74, 192), (930, 70, 200)]),
         (616, 804, [(28, 43, 118), (340, 58, 145), (346, 43, 172), (420, 45, 178), (560, 55, 185), (720, 58, 195), (850, 60, 210), (1000, 58, 214), (1040, 56, 216)]), (853, 808, [(30, 82, 165), (60, 74, 170), (420, 73, 182), (700, 70, 188), (900, 68, 192), (1030, 64, 196)]),
         (1069, 728, [(28, 84, 116), (65, 78, 130), (150, 72, 134), (190, 64, 142), (310, 68, 142), (400, 66, 146), (490, 70, 156), (570, 72, 158), (635, 82, 160), (730, 76, 170), (900, 84, 172), (1030, 80, 176), (1100, 90, 180), (1170, 92, 186)]), (1258, 707, [(28, 111, 143), (90, 107, 150), (135, 100, 152), (138, 74, 176), (480, 66, 182), (800, 60, 186), (1120, 50, 188), (1229, 48, 190)]),
         (1434, 691, [(30, 88, 172), (120, 84, 174), (370, 80, 176), (700, 72, 184), (1000, 66, 182), (1160, 62, 186), (1255, 60, 188)]), (1626, 790, [(22, 56, 152), (140, 56, 160), (370, 48, 168), (600, 44, 185), (700, 48, 192), (960, 40, 208), (1068, 38, 210)]), (1835, 811, [(28, 116, 144), (80, 98, 166), (158, 94, 168), (165, 102, 158), (370, 90, 170), (560, 82, 170), (800, 78, 176), (900, 74, 180), (1028, 72, 182)]),
         (2030, 869, [(24, 112, 122), (90, 72, 172), (200, 62, 174), (500, 56, 184), (800, 56, 192), (895, 52, 206)]), (2244, 865, [(28, 97, 147), (85, 86, 155), (130, 84, 160), (215, 76, 166), (560, 74, 176), (800, 68, 180), (885, 74, 178)]), (2469, 891, [(28, 97, 150), (85, 88, 152), (135, 74, 172), (215, 84, 164), (235, 66, 182), (330, 68, 174), (640, 64, 170), (800, 72, 168), (838, 76, 158)]), (2697, 895, [(28, 104, 140), (80, 86, 164), (180, 84, 162), (185, 94, 150), (830, 86, 158)])]
GAP = {6: [(28, 150, 118, 143)], 7: [(20, 52, 80, 130)]}; HID = {5: 1125, 6: 1160, 7: 960, 8: 885, 4: 1030}      # daylight between hats or ears; rows hidden by the canoe (tone 2 below)
VIEW = 89.; DV = np.array([math.sin(math.radians(VIEW)), math.cos(math.radians(VIEW))]); RT = np.array([DV[1], -DV[0]]); MID = np.array([5608., 2737.])      # look direction, viewer's right, row's middle: from the poles seen in MCL JWpic-000171 and lantern slide 49-3 (2026-12-24)


TEX = {}


def build(m, Y):
    m.mats.update(TONES); [m.parts.setdefault(k, ([], [], [])) for k in TONES]; img = cv2.imread(str(LC / 'layers/photos/jwpic-000146.jpg')); info = []; P_, N_, T_, tiles_ = [], [], [], []; SW, SH = 104, 640; nc = 16; ang = np.linspace(-math.pi / 2, math.pi / 2, nc + 1); F = -np.array([DV[0], 0, -DV[1]]); S = np.array([RT[0], 0, -RT[1]])
    for i, (xc, y0, O_) in enumerate(POLES):
        o = np.array(O_, float); off = (xc - 1434) / PX; p = MID + RT * off - DV * (6 - .0011 * off * off); x, z, y = p[0] - E0, -(p[1] - N0), Y(*p); top, bot = o[0, 0], o[-1, 0]; H_ = (bot - top) / 1.9 / PX; info.append(round(float(H_), 1)); hid = HID.get(i, 9e9); gap = GAP.get(i, [])
        rows = np.unique(np.r_[np.linspace(top, bot, int(H_ / .9)), o[:, 0], [v for q in gap for v in q[:2] if top < v < bot], [hid] if hid < bot else []]); L, R_ = np.interp(rows, o[:, 0], o[:, 1]), np.interp(rows, o[:, 0], o[:, 2]); c, w = (L + R_) / 2, (R_ - L) / 2; nr = len(rows) - 1
        tiles_.append(cv2.copyMakeBorder(img[y0:y0 + SH, xc - SW // 2:xc + SW // 2], 0, 0, max(0, SW // 2 - xc), 0, cv2.BORDER_REPLICATE)[:, :SW]); V = np.array([[np.array([x, y + (bot - rows[a]) / 1.9 / PX, z]) + S * (((c[a] - c[-1]) + w[a] * math.sin(g)) / 2.4 / PX) + F * (min(w[a], 70) * math.cos(g) * .85 / 2.4 / PX) for g in ang] for a in range(nr + 1)])
        uv = np.array([[((i * SW + (c[a] - 120 + w[a] * .97 * math.sin(g)) / 2.4 + SW / 2) / (13 * SW), rows[a] / 1.9 / (SH + 176)) for g in ang] for a in range(nr + 1)]); nn = np.array([S * math.sin(g) + F * math.cos(g) for g in ang])
        for a in range(nr):
            r = (rows[a] + rows[a + 1]) / 2; g_ = [q for q in gap if q[0] < r < q[1]]
            for b in range(nc):
                u = c[a] + w[a] * math.sin((ang[b] + ang[b + 1]) / 2)
                if any(q[2] < u < q[3] for q in g_): continue
                k = [(a, b), (a + 1, b), (a + 1, b + 1), (a, b), (a + 1, b + 1), (a, b + 1)]
                if r > hid: m.add('t2', [V[q] for q in k], [nn[q[1]] for q in k], range(6))
                else: P_ += [V[q] for q in k]; N_ += [nn[q[1]] for q in k]; T_ += [uv[q] for q in k]
            if not g_: m.poly('t2', [V[a, 0], V[a + 1, 0], V[a + 1, nc], V[a, nc]], two_sided=True)      # plain back
        if not gap: m.poly('t2', list(V[0]), two_sided=True)
    print('totem heights ft', info); a = MID + RT * ((1486 - 1434) / PX) - DV * 13; y = Y(*a) + 1.3      # canoe before poles 5 to 9, high prow to the right: rim and bottom traced, photo on the near side
    TOP = [(1052, 1269), (1090, 1276), (1130, 1288), (1190, 1296), (1250, 1300), (1350, 1304), (1490, 1312), (1580, 1311), (1690, 1307), (1750, 1305), (1790, 1301), (1850, 1290), (1870, 1282), (1890, 1274), (1910, 1260), (1930, 1242)]
    BOT = [(1052, 1284), (1070, 1294), (1090, 1305), (1110, 1315), (1135, 1325), (1143, 1337), (1150, 1358), (1200, 1358), (1400, 1356), (1490, 1354), (1690, 1348), (1750, 1345), (1810, 1341), (1852, 1337), (1860, 1330), (1870, 1321), (1890, 1310), (1910, 1299), (1924, 1288), (1930, 1272)]
    xs = np.unique(np.r_[np.linspace(1052, 1930, 45), [q[0] for q in TOP + BOT]]); tp, bt = (np.interp(xs, *np.array(q, float).T) for q in (TOP, BOT)); base = np.interp(xs, [1150, 1860], [1359, 1337]); s_ = np.abs((xs - 1491) / 439); w_ = 3.1 * (1 - s_ ** 2.4) + .07; X0, Y0 = 1040, 1226
    W = lambda q: np.array((a[0] - E0 + RT[0] * q[0] + DV[0] * q[2], y + q[1], -(a[1] - N0) - RT[1] * q[0] - DV[1] * q[2]))      # noqa: E731
    R = [[((xs[i] - 1486) / PX, max(0, (base[i] - v) / PX), z_ * w_[i], xs[i], v) for v, z_ in ((bt[i], 0), ((bt[i] + tp[i]) / 2, -.85), (tp[i], -1), ((bt[i] + tp[i]) / 2, .85), (tp[i], 1))] for i in range(len(xs))]
    for i in range(len(xs) - 1):
        for j, k in ((0, 1), (1, 2)):
            q = [R[i][j], R[i + 1][j], R[i + 1][k], R[i][k]]; v = [W(c) for c in q]; nn_ = np.cross(v[1] - v[0], v[2] - v[0]); nn_ = nn_ / (np.linalg.norm(nn_) + 1e-9); nn_ = nn_ if nn_ @ F > 0 else -nn_
            for c in (0, 1, 2, 0, 2, 3): P_.append(v[c]); N_.append(nn_); T_.append(((q[c][3] - X0) / (13 * SW), (SH + q[c][4] - Y0) / (SH + 176)))
            m.poly('t0', [W((c[0], c[1] + .03, c[2] + .1)) for c in q], two_sided=True)      # inside face
        for j, k in ((0, 3), (3, 4)): m.poly('t0', [W(R[i][j]), W(R[i + 1][j]), W(R[i + 1][k]), W(R[i][k])], two_sided=True)      # far side, not seen in the photo
    A = np.vstack([np.hstack(tiles_), cv2.copyMakeBorder(img[Y0:Y0 + 176, X0:X0 + 904], 0, 0, 0, 13 * SW - 904, cv2.BORDER_REPLICATE)]); A = cv2.resize(A, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4); A = cv2.convertScaleAbs(A, alpha=1.12, beta=-8); TEX.update(P=np.array(P_, np.float32), N=np.array(N_, np.float32), T=np.array(T_, np.float32), jpg=cv2.imencode('.jpg', A, [1, 88])[1].tobytes())
    for s in (-13, 0, 13): c0 = W((s, 0, 0)); m.box('timber', c0[0] - .5, c0[0] + .5, y - 1.2, y + .4, c0[2] - 2, c0[2] + 2)
    q = MID + RT * ((745 - 1434) / PX) - DV * 6; yy = Y(*q) + .6; part = Mesh(m.mats); part.box('white', -.12, .12, 0, 2.2, -.1, .1); part.box('dark', -1.5, 1.5, 2.2, 3.4, -.05, .1); text(Wall(part, 'z', .1, 1), 'TOTEM POLES', 0, 3.15, .3, 0, 'white', wide=2.3, dirn=1); place(m, part, tuple(q), tuple(RT), yy)      # its sign


def attach(path):
    """Add the photo-textured fronts to a GLB written by write_glb (which has no textures)."""
    import json, struct  # noqa: E401
    b = Path(path).read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); D = bytearray(b[28 + n:]); M_ = .3048
    def view(x, **k): D.extend(b'\0' * (-len(D) % 4)); j['bufferViews'].append({'buffer': 0, 'byteOffset': len(D), 'byteLength': len(x), **k}); D.extend(x); return len(j['bufferViews']) - 1      # noqa: E306
    def acc(a, t): j['accessors'].append({'bufferView': view(a.tobytes(), target=34962), 'componentType': 5126, 'count': len(a), 'type': t, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if t == 'VEC3' else {})}); return len(j['accessors']) - 1      # noqa: E306
    at = {'POSITION': acc((TEX['P'] * M_).astype(np.float32), 'VEC3'), 'NORMAL': acc(TEX['N'], 'VEC3'), 'TEXCOORD_0': acc(TEX['T'], 'VEC2')}; j['images'] = [{'bufferView': view(TEX['jpg']), 'mimeType': 'image/jpeg'}]; j['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 33071, 'wrapT': 33071}]; j['textures'] = [{'source': 0, 'sampler': 0}]
    j['materials'].append({'name': 'totem_photo', 'doubleSided': True, 'pbrMetallicRoughness': {'baseColorTexture': {'index': 0}, 'metallicFactor': 0., 'roughnessFactor': 1.}}); j['meshes'][0]['primitives'].append({'attributes': at, 'material': len(j['materials']) - 1}); D.extend(b'\0' * (-len(D) % 4)); j['buffers'][0]['byteLength'] = len(D); js = json.dumps(j).encode(); js += b' ' * (-len(js) % 4)
    Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(D)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(D), 0x004E4942) + bytes(D))

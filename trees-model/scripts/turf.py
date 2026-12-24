"""The drawn turf and every other drawn surface as 1-ft rasters (from walks-model/out/walks.glb), so a tree stands on grass, at the grass's own height."""
import json, struct  # noqa: E401
from pathlib import Path
import cv2, numpy as np  # noqa: E401
LC = Path(__file__).resolve().parents[2]
B = (7635000, 688900, 7638000, 691200)                      # e0, n0, e1, n1


def glb(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC2': 2, 'VEC4': 4}[a['type']]
        return np.frombuffer(d, t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
    for m in j['meshes']:
        for q in m['primitives']: yield j['materials'][q['material']]['name'], acc(q['attributes']['POSITION']), acc(q['indices']).reshape(-1, 3)


def rasters():
    pl = json.load(open(LC / 'walks-model/out/placement.json')); W, H = B[2] - B[0], B[3] - B[1]; M, Z = {}, np.full((H, W), -999., np.float32)
    for name, P, I in glb(LC / 'walks-model/out/walks.glb'):
        x = pl['origin_e'] + P[:, 0] / .3048 - B[0]; y = B[3] - (pl['origin_n'] - P[:, 2] / .3048); z = P[:, 1] / .3048 + pl.get('grade_ft', 0); k = M.setdefault(name, np.zeros((H, W), np.uint8))
        q = np.stack([x, y], -1)[I]; zz = z[I]; ok = (q.max((1, 2)) > 0) & (q[:, :, 0].min(1) < W) & (q[:, :, 1].min(1) < H)
        for t, h in zip(q[ok], zz[ok]):
            c = np.round(t).astype(np.int32); cv2.fillConvexPoly(k, c, 255)
            x0, y0 = np.maximum(c.min(0), 0); x1, y1 = np.minimum(c.max(0) + 1, (W, H))
            if x1 <= x0 or y1 <= y0: continue
            Z[y0:y1, x0:x1] = np.where(Z[y0:y1, x0:x1] < -900, h.mean(), Z[y0:y1, x0:x1])
    return M, Z


if __name__ == '__main__':
    M, _ = rasters(); print({k: int((v > 0).sum()) for k, v in M.items()})

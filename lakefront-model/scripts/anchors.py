"""Fixed anchor points for the camera matches: tops of the finished neighbouring models (their GLBs placed by
their placement.json), in the lakefront frame (x, Y absolute city datum, z)."""
import json
import math
import struct
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import frame as F  # noqa: E402


def glb_points(path):
    b = Path(path).read_bytes()
    n = struct.unpack_from('<I', b, 12)[0]
    js = json.loads(b[20:20 + n])
    bin_ = b[20 + n + 8:]
    out = []
    for mesh in js['meshes']:
        for prim in mesh['primitives']:
            acc = js['accessors'][prim['attributes']['POSITION']]
            bv = js['bufferViews'][acc['bufferView']]
            a = np.frombuffer(bin_, np.float32, acc['count'] * 3, bv.get('byteOffset', 0) + acc.get('byteOffset', 0))
            out.append(a.reshape(-1, 3))
    return np.vstack(out)


def placed(model, glb):
    pl = json.load(open(ROOT.parent / model / 'out' / 'placement.json'))
    P = glb_points(ROOT.parent / model / 'out' / glb)
    th = math.radians(pl['rotation_ccw_deg'])
    px, py = P[:, 0] / 0.3048, -P[:, 2] / 0.3048
    e = pl['origin_e'] + px * math.cos(th) - py * math.sin(th)
    n = pl['origin_n'] + px * math.sin(th) + py * math.cos(th)
    loc = np.array([F.to_local(a, c) for a, c in zip(e, n)])
    return np.c_[loc[:, 0], pl['grade_ft'] + P[:, 1] / 0.3048, loc[:, 1]]


def peaks(X, min_y, cell=12.0):
    """The highest point of each cluster of vertices above min_y."""
    hi = X[X[:, 1] > min_y]
    keys = {}
    for p in hi:
        k = (round(p[0] / cell), round(p[2] / cell))
        if k not in keys or p[1] > keys[k][1]:
            keys[k] = p
    return sorted(keys.values(), key=lambda p: -p[1])


if __name__ == '__main__':
    for model, glb in (('agricultural-model', 'agricultural.glb'), ('foreign-model', 'foreign.glb')):
        X = placed(model, glb)
        print(model, 'y range', X[:, 1].min().round(1), X[:, 1].max().round(1), 'x', X[:, 0].min().round(), X[:, 0].max().round(),
              'z', X[:, 2].min().round(), X[:, 2].max().round())
        for p in peaks(X, X[:, 1].max() - 45)[:12]:
            print('   ', [round(v, 1) for v in p])

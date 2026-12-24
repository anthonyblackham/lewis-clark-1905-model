"""Pack a finished GLB small for the web; scripts/unpack_glb.js turns it back into an ordinary GLB in the page.

    python scripts/pack_glb.py model.glb [...]      sizes only; check_packed.py checks that every triangle comes back

The builders and their full GLBs are the master: this works on a copy, on the way into a viewer.

pack(glb)                 building models. Points go on one fixed grid, half a millimetre (coarser ones make faces that nearly touch
                          flicker), normals to 8 bits; repeated points are merged and triangles that shrink to nothing are dropped.
                          A piece wider than 32 m, too wide for 16 bits, is rounded to the same grid and handed over as floats.
                          leave_out='ground' skips materials named so: a model's own review pad, which the viewers throw away.
pack(glb, exact=True)     the ground and plain blocks: every number, point and triangle stays as it is, in the same order.

The numbers are stored as differences from the one before, low bytes and high bytes apart, which is what makes gzip bite.
Layout: 'FPK1', length of the head, head (json: the glTF to hand over, and the blocks its buffer is made of), the blocks' bytes."""
import json
import struct
import sys

import numpy as np

TYPES = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
GRID, SPAN = 2. ** -11, 65535      # metres (0.49 mm); steps that 16 bits can span


def read(glb):
    n = struct.unpack('<I', glb[12:16])[0]
    return json.loads(glb[20:20 + n]), glb[28 + n:]


def accessor(g, body, i):
    a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = np.dtype(TYPES[a['componentType']]); w = WIDTH[a['type']]
    o = v.get('byteOffset', 0) + a.get('byteOffset', 0); stride = v.get('byteStride', t.itemsize * w)
    if stride == t.itemsize * w:
        return np.frombuffer(body, t, a['count'] * w, o).reshape(-1, w)
    raw = np.frombuffer(body, np.uint8)[o:]; at = np.arange(a['count'])[:, None] * stride + np.arange(t.itemsize * w)
    return np.ascontiguousarray(raw[at]).view(t).reshape(-1, w)


def planes(col, bits):
    """one column of whole numbers -> differences (wrapping), folded so small ones either way are small, low bytes first"""
    u = {8: np.uint8, 16: np.uint16, 32: np.uint32}[bits]; s = {8: np.int8, 16: np.int16, 32: np.int32}[bits]
    c = np.ascontiguousarray(col).astype(u); d = np.diff(c, prepend=u(0)).view(s)
    z = ((d << 1) ^ (d >> (bits - 1))).view(u)
    return z.view(np.uint8).reshape(-1, bits // 8).T.tobytes()


def index_bytes(f):
    """each index as its distance back from the next unused point (0 = a new point)"""
    f = f.astype(np.int64); top = np.maximum.accumulate(np.r_[-1, f[:-1]]) + 1; d = top - f
    z = np.where(d >= 0, 2 * d, -2 * d - 1).astype(np.uint32)
    return z.view(np.uint8).reshape(-1, 4).T.tobytes()


class Out:
    def __init__(self, g):
        self.g, self.blocks, self.bytes, self.off = g, [], [], 0
        g['accessors'], g['bufferViews'] = [], []

    def add(self, size, data, target=None, **k):
        self.blocks.append(dict(k, o=self.off)); self.bytes.append(data)
        self.g['bufferViews'].append({'buffer': 0, 'byteOffset': self.off, 'byteLength': size, **({'target': target} if target else {})})
        self.off += size + -size % 4
        return len(self.g['bufferViews']) - 1

    def acc(self, **k):
        self.g['accessors'].append(k); return len(self.g['accessors']) - 1

    def index(self, f, count):
        b = 2 if count < 65535 else 4
        v = self.add(len(f) * b, index_bytes(f), 34963, k='i', n=len(f), b=b)
        return self.acc(bufferView=v, componentType=5123 if b == 2 else 5125, count=len(f), type='SCALAR')

    def floats(self, a, kind):
        a = a.astype(np.float32); c = a.shape[1]; v = self.add(a.nbytes, b''.join(planes(a[:, j].copy().view(np.uint32), 32) for j in range(c)), 34962, k='f', n=len(a), c=c)
        return self.acc(bufferView=v, componentType=5126, count=len(a), type={1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[c], **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if kind == 'POSITION' else {}))

    def file(self, head):
        self.g['buffers'] = [{'byteLength': self.off}]
        h = json.dumps(dict(head, gltf=self.g, blocks=self.blocks), separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
        return b'FPK1' + struct.pack('<I', len(h)) + h + b''.join(self.bytes)


def first_use(f, n):
    """points renumbered in the order the triangles meet them: (old numbers in the new order, new triangles)"""
    _, at = np.unique(f, return_index=True); old = f[np.sort(at)]; new = np.empty(n, np.int64); new[old] = np.arange(len(old)); return old, new[f]


def pack(glb, exact=False, leave_out=None):
    g, body = read(glb); src = json.loads(json.dumps(g)); o = Out(g); get = lambda i: accessor(src, body, i)      # noqa: E731
    for im in g.get('images', []):                                     # pictures go across as they are
        v = src['bufferViews'][im['bufferView']]; b = body[v.get('byteOffset', 0):][:v['byteLength']]; im['bufferView'] = o.add(len(b), b, k='r', n=len(b))
    assert len(g['nodes']) == 1 and len(g['meshes']) == 1 and set(g['nodes'][0]) <= {'mesh', 'name'}, 'a layout this packer has not met'
    prims = src['meshes'][0]['primitives']
    if exact:
        done = {}
        for p, q in zip(prims, g['meshes'][0]['primitives']):
            for k, i in p['attributes'].items():
                if i not in done:
                    a = get(i); assert a.dtype == np.float32, k; done[i] = o.floats(a, k)
                q['attributes'][k] = done[i]
            if 'indices' in p:
                q['indices'] = o.index(get(p['indices']).ravel(), src['accessors'][p['attributes']['POSITION']]['count'])
        return o.file({})
    P = [get(p['attributes']['POSITION']).astype(np.float64) for p in prims]
    keep = [len(q) > 0 and not (leave_out and src['materials'][p['material']]['name'].startswith(leave_out)) for p, q in zip(prims, P)]
    s = GRID; meshes, nodes = [], []
    for p, pos, ok in zip(prims, P, keep):
        if not ok:
            continue
        n = np.zeros((len(pos), 3), np.int8) if 'NORMAL' not in p['attributes'] else np.round(get(p['attributes']['NORMAL']) * 127).astype(np.int8)
        rest = {a: get(i) for a, i in p['attributes'].items() if a not in ('POSITION', 'NORMAL')}
        f = (get(p['indices']).ravel().astype(np.int64) if 'indices' in p else np.arange(len(pos))).reshape(-1, 3)
        q = np.round(pos / s).astype(np.int64); a, b, c = (q[f[:, j]] for j in range(3))
        f = f[(a != b).any(1) & (b != c).any(1) & (a != c).any(1)]
        if not len(f):
            continue
        u, ft = np.unique(f.ravel(), return_inverse=True); qt, nt = q[u], n[u]; lo = qt.min(0); big = (qt.max(0) - lo).max() > SPAN; qt = qt - lo * (not big)
        key = np.c_[qt, nt.astype(np.int64), *[r[u].copy().view(np.uint32).astype(np.int64) for r in rest.values()]]
        _, first, same = np.unique(key, axis=0, return_index=True, return_inverse=True); old, ft = first_use(same.ravel()[ft], len(first)); at = first[old]; qt, nt = qt[at], nt[at]
        size, bits = (12, 32) if big else (8, 16); k = {'k': 'g', 's': s} if big else {'k': 'q'}; m = len(qt); one = s if big else 1
        v = o.add(size * m, b''.join(planes(qt[:, j], bits) for j in range(3)), 34962, n=m, **k); g['bufferViews'][v]['byteStride'] = size
        w = o.add(4 * m, b''.join(planes(nt[:, j].view(np.uint8), 8) for j in range(3)), 34962, k='n', n=m); g['bufferViews'][w]['byteStride'] = 4      # apart: GLTFLoader keeps a whole copy per kind of number
        a = {'POSITION': o.acc(bufferView=v, componentType=5126 if big else 5123, count=m, type='VEC3', min=(qt.min(0) * one).tolist(), max=(qt.max(0) * one).tolist())}
        if 'NORMAL' in p['attributes']:
            a['NORMAL'] = o.acc(bufferView=w, componentType=5120, normalized=True, count=m, type='VEC3')
        a |= {x: o.floats(y[u][at], x) for x, y in rest.items()}
        meshes.append({'primitives': [{**{x: y for x, y in p.items() if x not in ('attributes', 'indices')}, 'attributes': a, 'indices': o.index(ft, m)}]})
        nodes.append({'mesh': len(meshes) - 1, **({} if big else {'translation': (lo * s).tolist(), 'scale': [s] * 3})})
    g['meshes'] = meshes; g['nodes'] = [{'name': g['nodes'][0].get('name', 'model'), 'children': list(range(1, len(nodes) + 1))}, *nodes]
    g['extensionsUsed'] = g['extensionsRequired'] = ['KHR_mesh_quantization']
    return o.file({})


def check():
    import gzip
    for path in sys.argv[1:]:
        b = open(path, 'rb').read(); a = pack(b, 'block_model' in path); print(f'{path}: zipped {len(gzip.compress(b, 9)) / 1e6:.2f} -> {len(gzip.compress(a, 9)) / 1e6:.2f} MB')


if __name__ == '__main__':
    check()

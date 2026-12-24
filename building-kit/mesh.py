"""Shared mesh building for the fair's detailed building models (lewis-clark-1905/<name>-model/).

Working frame is feet: X across the building, Y up from grade, Z along the building (plan top = 0, plan
down = +Z). Mesh collects flat polygons, boxes, prisms and cylinders per material; write_glb writes them as
one glTF node in metres, centred on the footprint at grade (-Z = plan top), so placing a model needs one
rotation + translation (building-kit/place.py).
Moved here from forestry-model/scripts/build_forestry.py, 2026-12-14.
"""
import json
import math
import struct

import numpy as np

FT = 0.3048


class Mesh:
    def __init__(self, mats):
        self.mats = mats
        self.parts = {m: ([], [], []) for m in mats}   # positions, normals, indices

    def add(self, mat, pos, nrm, idx):
        P, N, I = self.parts[mat]
        c = self.__dict__.setdefault('_count', {}).get(mat)      # running vertex count (recounted if the lists were touched elsewhere)
        base = c[2] if c and c[0] is P and c[1] == len(P) else sum(len(p) for p in P)
        P.append(np.asarray(pos, float)); N.append(np.asarray(nrm, float))
        I.append(np.asarray(idx, np.int64) + base)
        self._count[mat] = (P, len(P), base + len(P[-1]))

    # flat polygon (convex or simple), list of 3D points, CCW seen from outside
    def poly(self, mat, pts, two_sided=False):
        pts = np.asarray(pts, float)
        n = np.cross(pts[1] - pts[0], pts[2] - pts[0])
        for i in range(2, len(pts)):          # robust normal (Newell)
            pass
        n = newell(pts)
        tris = earclip(pts, n)
        self.add(mat, pts, np.tile(n, (len(pts), 1)), np.array(tris).ravel())
        if two_sided:
            self.add(mat, pts, np.tile(-n, (len(pts), 1)), np.array([t[::-1] for t in tris]).ravel())

    def box(self, mat, x0, x1, y0, y1, z0, z1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        c = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
             (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        for f in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]:
            self.poly(mat, [c[i] for i in f])

    def prism(self, mat, poly2, axis, a0, a1, cap_mat=None):
        """Extrude a 2D polygon. axis='z': poly in (x,y); axis='x': poly in (z,y)."""
        def P(u, v, a):
            return (u, v, a) if axis == 'z' else (a, v, u)
        poly2 = list(poly2)
        if signed_area(poly2) < 0:
            poly2 = poly2[::-1]
        front = [P(u, v, a1) for u, v in poly2]
        back = [P(u, v, a0) for u, v in poly2[::-1]]
        if axis == 'x':
            front, back = back[::-1], front[::-1]
        self.poly(cap_mat or mat, front); self.poly(cap_mat or mat, back)
        n = len(poly2)
        for i in range(n):
            (u0, v0), (u1, v1) = poly2[i], poly2[(i + 1) % n]
            q = [P(u0, v0, a0), P(u1, v1, a0), P(u1, v1, a1), P(u0, v0, a1)]
            if axis == 'x':
                q = q[::-1]
            self.poly(mat, q)

    def cyl(self, mat, p0, p1, r, seg=10, cap='logend'):
        p0 = np.asarray(p0, float); p1 = np.asarray(p1, float)
        ax = p1 - p0; h = np.linalg.norm(ax); ax /= h
        a = np.array([1, 0, 0]) if abs(ax[0]) < 0.9 else np.array([0, 1, 0])
        u = np.cross(ax, a); u /= np.linalg.norm(u); v = np.cross(ax, u)
        ang = np.linspace(0, 2 * math.pi, seg, endpoint=False)
        ring = np.array([math.cos(t) * u + math.sin(t) * v for t in ang])
        pos = np.vstack([p0 + r * ring, p1 + r * ring])
        nrm = np.vstack([ring, ring])
        idx = []
        for i in range(seg):
            j = (i + 1) % seg
            idx += [i, j + seg, i + seg, i, j, j + seg]          # counter-clockwise seen from outside
        self.add(mat, pos, nrm, idx)
        if cap:
            self.add(cap, np.vstack([p1, p1 + r * ring]), np.tile(ax, (seg + 1, 1)),
                     [x for i in range(seg) for x in (0, 1 + i, 1 + (i + 1) % seg)])
            self.add(cap, np.vstack([p0, p0 + r * ring]), np.tile(-ax, (seg + 1, 1)),
                     [x for i in range(seg) for x in (0, 1 + (i + 1) % seg, 1 + i)])


def newell(p):
    n = np.zeros(3)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        n += [(a[1] - b[1]) * (a[2] + b[2]), (a[2] - b[2]) * (a[0] + b[0]), (a[0] - b[0]) * (a[1] + b[1])]
    return n / (np.linalg.norm(n) or 1)


def signed_area(p):
    return 0.5 * sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))


def earclip(pts, n):
    # project to 2D
    a = np.argmax(np.abs(n)); keep = [i for i in range(3) if i != a]
    q = pts[:, keep].copy()
    if (n[a] < 0) ^ (keep == [0, 2]):
        q[:, 0] *= -1
    idx = list(range(len(q)))
    if signed_area(q.tolist()) < 0:
        idx = idx[::-1]
    tris = []
    guard = 0
    while len(idx) > 3 and guard < 10000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            A, B, C = q[i0], q[i1], q[i2]
            if (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]) <= 1e-12:
                continue
            if any(inside(q[j], A, B, C) for j in idx if j not in (i0, i1, i2)):
                continue
            tris.append((i0, i1, i2)); idx.pop(k); break
        else:
            break
    if len(idx) == 3:
        tris.append(tuple(idx))
    return tris


def inside(p, a, b, c):
    def s(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
    return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))


def write_glb(m, path, centre_z, node_name, generator, scale=FT):
    """Write m to a binary glTF in metres, centred on (0, centre_z) in plan; model +Z (plan down) stays +Z."""
    cx, cz = 0.0, centre_z
    bin_parts, views, accessors, prims, materials = [], [], [], [], []
    off = 0

    def add_view(data, target):
        nonlocal off
        b = data.tobytes(); pad = (-len(b)) % 4
        bin_parts.append(b + b'\0' * pad)
        views.append({'buffer': 0, 'byteOffset': off, 'byteLength': len(b), 'target': target})
        off += len(b) + pad
        return len(views) - 1

    for name, (P, N, I) in m.parts.items():
        if not P:
            continue
        pos = np.vstack(P).copy(); nrm = np.vstack(N); idx = np.concatenate(I)
        pos[:, 0] = (pos[:, 0] - cx) * scale
        pos[:, 1] = pos[:, 1] * scale
        pos[:, 2] = (pos[:, 2] - cz) * scale          # north (z=0) ends up at -Z
        pos = pos.astype(np.float32); nrm = nrm.astype(np.float32); idx = idx.astype(np.uint32)
        vp = add_view(pos, 34962); vn = add_view(nrm, 34962); vi = add_view(idx, 34963)
        accessors += [
            {'bufferView': vp, 'componentType': 5126, 'count': len(pos), 'type': 'VEC3',
             'min': pos.min(0).tolist(), 'max': pos.max(0).tolist()},
            {'bufferView': vn, 'componentType': 5126, 'count': len(nrm), 'type': 'VEC3'},
            {'bufferView': vi, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'}]
        col, rough = m.mats[name]
        mat = {'name': name, 'pbrMetallicRoughness': {'baseColorFactor': col, 'metallicFactor': 0.0, 'roughnessFactor': rough},
               'doubleSided': name in ('glass', 'dark', 'floor', 'shingle', 'roof')}
        if col[3] < 1:
            mat['alphaMode'] = 'BLEND'
        materials.append(mat)
        a = len(accessors)
        prims.append({'attributes': {'POSITION': a - 3, 'NORMAL': a - 2}, 'indices': a - 1, 'material': len(materials) - 1})
    binb = b''.join(bin_parts)
    gltf = {'asset': {'version': '2.0', 'generator': generator},
            'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'mesh': 0, 'name': node_name}],
            'meshes': [{'primitives': prims}], 'materials': materials, 'accessors': accessors,
            'bufferViews': views, 'buffers': [{'byteLength': len(binb)}]}
    js = json.dumps(gltf).encode(); js += b' ' * ((-len(js)) % 4)
    with open(path, 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binb)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(binb), 0x004E4942)); f.write(binb)
    tris = sum(len(np.concatenate(I)) // 3 for P, N, I in m.parts.values() if P)
    return tris, len(binb)

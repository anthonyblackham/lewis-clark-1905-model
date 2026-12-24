"""Every model through pack_glb.py and the page's own unpack_glb.js (run in node), compared with the original triangle by triangle.

    python scripts/check_packed.py        needs node; exits 1 if anything differs

Building models: the same triangles with every point on the grid (so within half a step, a quarter millimetre) and normals within half of 1/127.
Ground and plain blocks: identical numbers, in the same order."""
import glob
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from pack_glb import GRID, accessor, pack, read

ROOT = Path(__file__).resolve().parents[1]
JS = "import{readFileSync as r,writeFileSync as w}from'fs';const{unpackGlb:u}=await import(process.argv[1]);w(process.argv[3],u(new Uint8Array(r(process.argv[2]))))"


def tris(glb, s=None):
    """material name -> each triangle's points and normals (whole numbers on the grid when s is given)"""
    g, body = read(glb); out = {}; full = {}
    for nd in g['nodes']:
        if 'mesh' not in nd:
            continue
        for p in g['meshes'][nd['mesh']]['primitives']:
            pos = accessor(g, body, p['attributes']['POSITION']).astype(np.float64)
            if not len(pos):
                continue
            if 'scale' in nd:
                assert nd['scale'][0] == s; q = pos + np.round(np.array(nd['translation']) / s); n = accessor(g, body, p['attributes']['NORMAL']).astype(int)
            else:
                q = np.round(pos / s); n = accessor(g, body, p['attributes']['NORMAL']); n = n.astype(int) if n.dtype == np.int8 else np.round(n * 127).astype(int)
            if g['materials'][p['material']]['name'].startswith('ground'):
                continue
            x = [accessor(g, body, i).copy().view(np.uint32).astype(np.int64) for k, i in sorted(p['attributes'].items()) if k not in ('POSITION', 'NORMAL')]
            f = (accessor(g, body, p['indices']).ravel().astype(np.int64) if 'indices' in p else np.arange(len(pos))).reshape(-1, 3); m = g['materials'][p['material']]; name = m['name']
            t = np.concatenate([np.c_[q, n, *x][f[:, j]] for j in range(3)], 1).astype(np.int64); w = t.shape[1] // 3; a, b, c = t[:, :3], t[:, w:w + 3], t[:, 2 * w:2 * w + 3]
            k = (a != b).any(1) & (b != c).any(1) & (a != c).any(1); out.setdefault((name, w), []).append(t[k]); full[name] = m
    return {k: np.concatenate(v) for k, v in out.items() if sum(map(len, v))}, full


def one(path):
    b = Path(path).read_bytes(); exact = 'block_model' in path; a = pack(b, exact, None if exact else 'ground')
    with tempfile.TemporaryDirectory() as d:
        i, o = Path(d) / 'a.bin', Path(d) / 'b.glb'; i.write_bytes(a)
        subprocess.run(['node', '--input-type=module', '-e', JS, (ROOT / 'scripts' / 'unpack_glb.js').as_uri(), str(i), str(o)], check=True); c = o.read_bytes()
    if exact:
        (g, x), (h, y) = read(b), read(c); bad = [n for n, (p, q) in enumerate(zip(g['meshes'][0]['primitives'], h['meshes'][0]['primitives']))
            if any(not np.array_equal(accessor(g, x, p['attributes'][k]).view(np.uint32), accessor(h, y, q['attributes'][k]).view(np.uint32)) for k in p['attributes'])
            or ('indices' in p and not np.array_equal(accessor(g, x, p['indices']).astype(np.int64), accessor(h, y, q['indices']).astype(np.int64)))]
        return path, 'exact', bad
    s = GRID; (p, pm), (q, qm) = tris(b, s), tris(c, s); order = lambda t: t[np.lexsort(t.T)]      # noqa: E731
    return path, f'{s * 1000:.2f} mm', [k for k in {*p, *q} if k not in p or k not in q or not np.array_equal(order(p[k]), order(q[k]))] + [k for k in qm if qm[k] != pm[k]]


if __name__ == '__main__':
    F = sys.argv[1:] or [p for p in glob.glob(str(ROOT / '*-model/out/*.glb'))] + glob.glob(str(ROOT / 'qgis/terrain/*_block_model.glb'))
    with ProcessPoolExecutor(5) as x:
        R = list(x.map(one, F))
    bad = [r for r in R if r[2]]
    for r in bad:
        print('DIFFERENT', *r)
    print(len(R), 'models,', len(bad), 'different; grids', sorted({r[1] for r in R}))
    sys.exit(bool(bad))

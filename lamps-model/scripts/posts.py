"""The lamp posts already in the building models: globe groups in night-lights/out/lights.csv, one row per post -> data/modelled_posts.csv."""
import csv, collections  # noqa: E401
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
LC = Path(__file__).resolve().parents[2]


def posts():
    R = [r for r in csv.DictReader(open(LC / 'night-lights/out/lights.csv', encoding='utf8')) if r['part'] in ('globe', 'bulb')]
    out = []; G = collections.defaultdict(list)
    for r in R: G[r['model']].append((float(r['e']), float(r['n']), float(r['elev_ft']), float(r['globe_ft'])))
    for m, L in G.items():
        A = np.array(L); A = A[A[:, 3] >= (.4 if m in ('bridge-model', 'lakefront-model', 'sunken-gardens-model', 'trail-stairway-model') else .3)]
        if not len(A): continue
        pr = cKDTree(A[:, :3] * [1, 1, .6]).query_pairs(2.6, output_type='ndarray'); n, l = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), (len(A),) * 2), False)
        for i in range(n):
            q = A[l == i]; w = np.ptp(q[:, :2], axis=0).max()
            if len(q) >= 5 and w < 9: out.append((m, 'spray' if len(q) > 12 else 'cluster', *q[:, :2].mean(0).round(1), round(float(q[:, 2].mean()), 1), len(q), round(float(w), 1)))
    return out


if __name__ == '__main__':
    P = posts()
    with open(LC / 'lamps-model/data/modelled_posts.csv', 'w', newline='', encoding='utf8') as f: w = csv.writer(f); w.writerow('model kind e n globe_elev globes width'.split()); w.writerows(P)
    print(len(P), collections.Counter((p[0], p[1], p[5]) for p in P))

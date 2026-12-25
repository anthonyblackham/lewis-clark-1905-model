"""The exposition's boundary fence as one GLB: fence-model/out/fence.glb + placement.json.

From qgis/fence_draft.gpkg (layer fence_segments; scripts/fence_segments.py splits the author's perimeter line in
expo-model.gpkg sanborn_Lines and reads the Sanborn and photos). Pieces of kind 'building' (a wall is the boundary)
and 'gate' are left open. Board fence: posts every BOARD_BAY with a closed run of vertical boards on three rails.
Wire fence: posts every WIRE_BAY with WIRES strands. Everything is HEIGHT tall (author: keep it simple at 10 ft).
Over the water (the piece's over_water flag, or ground under FAIR_WATER) the fence stands on piles from the lake bed,
its foot just above the fair-time water (FAIR_WATER, as the viewer draws it).
    python scripts/build_fence.py
"""
import json, sys
from pathlib import Path
import numpy as np
from pyogrio.raw import read
from shapely import from_wkb

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT / 'building-kit'))
sys.path.insert(0, str(ROOT / 'lakefront-model' / 'scripts'))
from mesh import Mesh, write_glb  # noqa: E402
from build_walks import ground  # noqa: E402

OUT = ROOT / 'fence-model' / 'out'
HEIGHT = 10.0
FAIR_WATER = 18.0            # scripts/build_viewer.py
WATER_FOOT = 1.0             # the fence's foot over the water
BOARD_BAY, WIRE_BAY = 8.0, 12.0
POST = 0.5                   # ft square
WIRES = (1.5, 3.5, 5.5, 7.5, 9.5)
MATS = {'board': ([0.74, 0.68, 0.57, 1], 0.95), 'post': ([0.42, 0.36, 0.29, 1], 0.95),
        'wire': ([0.22, 0.22, 0.22, 1], 0.6), 'pile': ([0.30, 0.25, 0.20, 1], 0.95)}


def quad(m, mat, a, b, c, d, two=False):
    m.poly(mat, [a, b, c, d], two_sided=two)


def obox(m, mat, p, t, w, d, y0, y1):
    """Upright box centred on plan point p (model x,z), t = unit tangent (x,z), w along t, d across it."""
    n = np.array([-t[1], t[0]])
    c = [p + t * sx * w / 2 + n * sz * d / 2 for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    V = lambda q, y: np.array((q[0], y, q[1]))
    for i in range(4):
        a, b = c[i], c[(i + 1) % 4]
        quad(m, mat, V(a, y0), V(b, y0), V(b, y1), V(a, y1))
    quad(m, mat, V(c[3], y1), V(c[2], y1), V(c[1], y1), V(c[0], y1))


def road_fence(F, G):
    """Past the airship ground the Sanborn's wire fence was tall boards in 1905 (JWpic-000168, UO 00472), with a picket gate
    by the booth: the same line, split into board, a gap for the gate (airship-model/) and wire. Stations = feet east (u)
    in airship-model/scripts/frame.py. The author's line and qgis/fence_draft.gpkg are left as they are."""
    from shapely import LineString
    O, a = np.array([7635045.5, 690262.2]), np.radians(83.1); ex = np.array([np.sin(a), np.cos(a)])
    i = [int(s) for s in F['seg']].index(25); C = np.array(G[i].coords)[:, :2]; D = [C[0]]
    for p, q in zip(C[:-1], C[1:]):
        n = max(1, int(np.hypot(*(q - p)) // 1)); D += [p + (q - p) * k / n for k in range(1, n + 1)]
    D = np.array(D); u = (D - O) @ ex; first = int(np.argmax(u > 0)); at = lambda v: int(np.argmax(u[:first] > v))
    cuts = [0, at(-160), at(-58.2), at(-41.0), at(-28.6), len(D) - 1]; out = []
    for (p, q), mat in zip(zip(cuts[:-1], cuts[1:]), ('wire', 'board', None, 'board', 'wire')):
        if mat: out.append((LineString(D[p:q + 1]).simplify(0.05), mat))
    keep = [k for k in range(len(G)) if k != i]
    F = {k: list(np.array(v, object)[keep]) + [(m if k == 'material' else v[i]) for _, m in out] for k, v in F.items()}
    return F, [G[k] for k in keep] + [l for l, _ in out]


def lake_wall(F, G):
    """The board fence through the lake is left out from where it meets the tall white wall (lake-wall-model/) to the railroad
    shore: two photos (LoC 2022653974, 2022653978) show the wall and no second fence (author, 2026-12-22). The author's line and
    qgis/fence_draft.gpkg are left as they are."""
    from shapely import LineString, Point
    seg = [int(s) for s in F['seg']]; i = seg.index(11); L = LineString(np.array(G[i].coords)[:, :2])
    s = L.project(Point(7637269., 691569.)); short = LineString([L.interpolate(v).coords[0] for v in np.arange(0, s, 2.)] + [L.interpolate(s).coords[0]]).simplify(0.05)
    out = [G[k] if k != i else short for k in range(len(G))]; keep = [k for k in range(len(G)) if seg[k] not in (12, 13)]
    return {k: list(np.array(v, object)[keep]) for k, v in F.items()}, [out[k] for k in keep]


def forecourt(F, G):
    """No fence across the front of the Main Entrance: UO PH037 b228 00001 shows the crowd filling the street right up to the
    turnstiles, and the Street Railway Journal's diagram (19 Aug 1905) runs the boundary along them. The author's line follows the
    curb there (segment 44); it and qgis/fence_draft.gpkg are left as they are."""
    keep = [k for k in range(len(G)) if F['seg'][k] is None or int(F['seg'][k]) != 44]
    assert len(keep) == len(G) - 1
    return {k: list(np.array(v, object)[keep]) for k, v in F.items()}, [G[k] for k in keep]


def turf(e, n):
    if not hasattr(turf, 'Z'):
        sys.path.insert(0, str(ROOT / 'trees-model' / 'scripts'))
        from turf import rasters, B
        turf.Z, turf.B = rasters()[1], B
    r, c = int(turf.B[3] - n), int(e - turf.B[0])
    v = turf.Z[r, c] if 0 <= r < turf.Z.shape[0] and 0 <= c < turf.Z.shape[1] else -999
    return float(v) if v > -900 else np.nan


def main():
    m_, _, g, d = read(ROOT / 'qgis' / 'fence_draft.gpkg', layer='fence_segments')
    F = dict(zip(m_['fields'], d)); G = from_wkb(g)
    allg = G; F, G = forecourt(*lake_wall(*road_fence(F, G)))
    gy = ground()
    allc = np.vstack([np.array(q.coords) for q in allg])
    e0, n0 = allc[:, 0].mean(), allc[:, 1].mean()
    m = Mesh(MATS)
    stats = {}; fixed = 0
    for i, line in enumerate(G):
        kind, mat = F['kind'][i], F['material'][i] or 'board'
        if kind != 'fence':
            continue
        wet = bool(F['over_water'][i])
        bay = BOARD_BAY if mat == 'board' else WIRE_BAY
        n = max(1, int(round(line.length / bay)))
        P = np.array([line.interpolate(k / n, normalized=True).coords[0] for k in range(n + 1)])
        ys = []
        for e, nn in P:
            y = gy(e, nn)
            ys.append(y)
        ys = np.array(ys, float)
        if not wet:                                                # no fair terrain on dry ground (north and east of Manufactures): the ground as the viewer draws it, not the lake bed
            tz = np.array([turf(e, nn) for e, nn in P]); fix = np.isfinite(tz) & (~np.isfinite(ys) | (abs(ys - tz) > 6)); ys = np.where(fix, tz, ys); fixed += int(fix.sum())
        bed = np.where(np.isfinite(ys), ys, FAIR_WATER - 8)
        water = wet | (bed < FAIR_WATER)
        foot = np.where(water, FAIR_WATER + WATER_FOOT, bed)
        X = np.c_[P[:, 0] - e0, -(P[:, 1] - n0)]                  # model plan: x east, z south
        for k in range(n + 1):                                     # posts (and piles under them)
            t = X[min(k + 1, n)] - X[max(k - 1, 0)]; t = t / (np.linalg.norm(t) + 1e-9)
            obox(m, 'post', X[k], t, POST, POST, foot[k], foot[k] + HEIGHT + 0.5)
            if water[k]:
                obox(m, 'pile', X[k], t, 0.9, 0.9, bed[k] - 2.0, foot[k])
        for k in range(n):
            a, b = X[k], X[k + 1]
            t = (b - a) / (np.linalg.norm(b - a) + 1e-9); nrm = np.array([-t[1], t[0]])
            fa, fb = foot[k], foot[k + 1]
            V = lambda q, y: np.array((q[0], y, q[1]))
            if mat == 'board':
                o = nrm * (POST / 2 + 0.05)                        # boards on the outer face of the posts
                for s in (1, -1):                                  # both faces of the boarding
                    A, B = a + o + nrm * 0.04 * s, b + o + nrm * 0.04 * s
                    (quad(m, 'board', V(A, fa), V(B, fb), V(B, fb + HEIGHT), V(A, fa + HEIGHT)) if s > 0 else
                     quad(m, 'board', V(B, fb), V(A, fa), V(A, fa + HEIGHT), V(B, fb + HEIGHT)))
                A, B = a + o + nrm * 0.04, b + o + nrm * 0.04; A2, B2 = a + o - nrm * 0.04, b + o - nrm * 0.04
                quad(m, 'board', V(A2, fa + HEIGHT), V(B2, fb + HEIGHT), V(B, fb + HEIGHT), V(A, fa + HEIGHT))
                for r in (1.0, HEIGHT / 2, HEIGHT - 1.0):          # rails on the inner face
                    mid = (a + b) / 2; L = np.linalg.norm(b - a)
                    obox(m, 'post', mid - nrm * 0.0, t, L, 0.3, (fa + fb) / 2 + r - 0.25, (fa + fb) / 2 + r + 0.25)
            else:
                for h in WIRES:
                    quad(m, 'wire', V(a, fa + h), V(b, fb + h), V(b, fb + h + 0.06), V(a, fa + h + 0.06), two=True)
        key = f"{mat}{' over water' if wet else ''}"
        stats[key] = stats.get(key, 0) + line.length
    OUT.mkdir(parents=True, exist_ok=True)
    tris, nbytes = write_glb(m, OUT / 'fence.glb', 0.0, 'Fence1905', 'lewis-clark-1905/scripts/build_fence.py')
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': round(e0, 2), 'origin_n': round(n0, 2),
          'rotation_ccw_deg': 0.0, 'grade_ft': 0.0,
          'glb_axes': 'GLB +X = east, +Y up (city datum, ft*0.3048), +Z = south. Metres.',
          'source': 'qgis/fence_draft.gpkg (scripts/fence_segments.py)', 'height_ft': HEIGHT, 'fair_water_ft': FAIR_WATER,
          'lengths_ft': {k: round(v) for k, v in stats.items()}}
    json.dump(pl, open(OUT / 'placement.json', 'w'), indent=1)
    print('posts on the drawn ground:', fixed); print({k: round(v) for k, v in stats.items()}, f'fence.glb {tris:,} triangles {nbytes / 1e6:.2f} MB')


if __name__ == '__main__':
    main()

"""The Experimental Gardens, 1905: crop rows, beds, flower edging, urns and young trees. -> out/gardens.glb, placement.json.
Traced on LoC stereoview 2022654047 (data/photo_2022654047.json) and laid on the graded ground (photo.py). The paths go out as
placement roads_2913, drawn by scripts/build_walks.py with the walks. Feet: x east, y up (city datum), z south from O.
From the photo: every outline, the rows' direction and 7.5 ft spacing, the urns, the thin trunks. ASSUMED: which crop is which, colours,
the shrubs filling the dark planting east of the traced walk."""
import csv, sys  # noqa: E401,F401
from pathlib import Path
R = Path(__file__).resolve().parents[1]; LC = R.parent; sys.path[:0] = [str(R / 'scripts'), str(LC / 'trees-model/scripts')]
from photo import J, hit, ring  # noqa: E402
import kit  # noqa: E402
from kit import At, Mesh, ground, math, np, place, rect, slab, write_glb  # noqa: E402
from build_trees import MATS as TM, E0, N0, tree  # noqa: E402
from pyogrio.raw import read  # noqa: E402
import shapely  # noqa: E402
from shapely import from_wkb  # noqa: E402
from shapely.geometry import LineString, Polygon, box  # noqa: E402
O = (E0, N0)
MATS = {**TM, 'soil': ([.150, .112, .075, 1], 1.), 'crop': ([.135, .20, .065, 1], 1.), 'crop2': ([.22, .29, .10, 1], 1.), 'low': ([.10, .165, .055, 1], 1.), 'low2': ([.155, .22, .08, 1], 1.), 'white': ([.93, .92, .86, 1], 1.),
        'gold': ([.80, .62, .22, 1], 1.), 'rose': ([.70, .34, .36, 1], 1.), 'stone': ([.84, .82, .76, 1], 1.)}
SOIL = 1.05                       # ft over the ground: just clear of the lawn (build_walks COVER_LIFT .6)
ROW0, ROW = 7635535.5, 7.5        # first crop row's easting and the spacing, read off the rectified photo
rng = np.random.default_rng(1905)


def gnd(e, n):
    """Bilinear, so the soil does not step."""
    ground(e, n); D, T = kit._g['D'], kit._g['T']; c, r = (e - T[4]) / T[0], (n - T[5]) / T[3]; i, j = int(math.floor(r)), int(math.floor(c)); a, b = r - i, c - j
    return float((D[i, j] * (1 - b) + D[i, j + 1] * b) * (1 - a) + (D[i + 1, j] * (1 - b) + D[i + 1, j + 1] * b) * a)


def poly(name, group='beds'): return Polygon(ring(name, group)).buffer(0).buffer(2).buffer(-4).buffer(2)


def walks():
    """The traced walks near by (the author's layer, read only): beds keep 5 ft off their middle, the 8 ft path and an edge."""
    m, _, g, f = read(LC / 'qgis/walks.gpkg', layer='walk_lines'); near = box(7635300, 689350, 7635800, 690000); L = [from_wkb(w) for w in g]
    return shapely.union_all([q.buffer(5.5) for q in L if q.intersects(near) and not is_old_cross(q)])


CROSS = ((7635588., 689749.), (7635502., 689756.))      # the traced cross walk the photo puts ~45 ft farther north; build_walks leaves it out


def is_old_cross(q):
    c = [p[:2] for p in getattr(q, 'geoms', [q])[0].coords]; d = lambda a, b: math.hypot(a[0] - b[0], a[1] - b[1]); a, b = CROSS      # noqa: E731
    return min(max(d(c[0], a), d(c[-1], b)), max(d(c[0], b), d(c[-1], a))) < 3


# the narrow ones by their middle lines (photo pixels) and width: their outlines are only a pixel or two high at this angle
LINES = [([(1110, 1014), (1080, 993), (1048, 977), (1015, 965), (985, 962), (885, 961.5), (846, 967)], 7), ([(891, 983), (960, 982), (1018, 978), (1043, 976)], 7), ([(844, 967), (866, 983), (900, 996), (938, 1005), (957, 1016)], 10)]


def paths():
    """Gravel, from the photo; the drive at the south edge is the traced walk already."""
    P = [Polygon(ring(k, 'paths')).buffer(0) for k in J['paths'] if k not in ('south drive', 'light strip by the camp', 'along the farm fence', 'between the beds', 'fountain to the cross walk')]
    P += [LineString([hit(*p) for p in L]).buffer(w / 2) for L, w in LINES]
    P.append(LineString([(7635580, 689801), (7635617, 689789)]).buffer(6, cap_style='flat'))      # on to the traced walk
    P.append(LineString([hit(745, 1019), hit(935, 1006)]).buffer(6, cap_style='flat'))      # behind the pergola's roof in the photo: joined up, assumed
    u = shapely.union_all(P); u = u.buffer(3).buffer(-6).buffer(3).union(P[[k for k in J['paths'] if k not in ('south drive', 'light strip by the camp', 'along the farm fence', 'between the beds', 'fountain to the cross walk')].index('worn footpath')].buffer(.3)); u = u.difference(box(7635380, 689700, 7635462, 689758))      # stops at the Burns Cottage, still at its June site here
    return [q.simplify(.4) for q in shapely.get_parts(u) if q.area > 40]


def drape(m, mat, P, lift=SOIL, cell=4.):
    for q in shapely.get_parts(P):
        if q.geom_type != 'Polygon' or q.area < 4: continue
        x0, y0, x1, y1 = q.bounds
        for x in np.arange(math.floor(x0 / cell) * cell, x1, cell):
            for y in np.arange(math.floor(y0 / cell) * cell, y1, cell):
                for c in shapely.get_parts(q.intersection(box(x, y, x + cell, y + cell))):
                    if c.geom_type != 'Polygon' or c.area < .02: continue
                    for t in shapely.get_parts(shapely.constrained_delaunay_triangles(c)):
                        k = list(shapely.geometry.polygon.orient(t).exterior.coords)[:3]; m.add(mat, [(e - O[0], gnd(e, n) + lift, O[1] - n) for e, n in k], [(0, 1, 0)] * 3, [0, 1, 2])


def tufts(m, pts, r, h, k, mats, size, bloom=None, share=0.):
    """k leaf cards on each plant at pts: half-ellipsoid r wide, h high; `share` of them flowers near the top."""
    from build_trees import quads
    pts = np.asarray(pts, float)
    if not len(pts): return
    B = np.repeat(np.array([(e - O[0], gnd(e, n) + SOIL - .1, O[1] - n) for e, n in pts]), k, 0); s = np.repeat(rng.uniform(.75, 1.2, len(pts)), k)[:, None]; v = rng.normal(size=(len(B), 3)); v[:, 1] = np.abs(v[:, 1]); v /= np.linalg.norm(v, axis=1, keepdims=True)
    P = B + v * rng.uniform(.45, 1, (len(B), 1)) * [r, h, r] * s; a = rng.normal(size=v.shape); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(a, rng.normal(size=v.shape)); b /= np.linalg.norm(b, axis=1, keepdims=True); z = size * rng.uniform(.7, 1.3, (len(B), 1))
    Q = np.stack([P - a * z, P - b * z * .7, P + a * z, P + b * z * .7], 1); N = v + [0, .6, 0]; w = rng.random(len(B)); f = (rng.random(len(B)) < share) & (v[:, 1] > .35); quads(m, mats[0], Q[~f & (w < .6)], N[~f & (w < .6)]); quads(m, mats[1], Q[~f & (w >= .6)], N[~f & (w >= .6)])
    if bloom is not None and f.any(): c = P[f] + [0, .15, 0]; z = z[f] * .6; quads(m, bloom, np.stack([c - a[f] * z, c - b[f] * z, c + a[f] * z, c + b[f] * z], 1), N[f])


def scatter(P, step):
    x0, y0, x1, y1 = P.bounds; g = [(x + rng.uniform(-.35, .35) * step, y + rng.uniform(-.35, .35) * step) for x in np.arange(x0, x1, step) for y in np.arange(y0, y1, step)]
    return [p for p in g if P.contains(shapely.Point(p))]


def urn(m, e, n, br=2.5, hidden=False):
    """Stone urn on a stepped pedestal, 11 ft in all, measured on the two in the foreground."""
    U = At(O, e, n, br, ground(e, n)); [slab(m, 'stone', U, -w, w, -w, w, a, b) for w, a, b in ((3.3, -.9, 1.), (2.95, 1., 3.5), (3.1, 3.5, 3.75))]
    for s, t, s2, t2 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): m.poly('stone', [U(3 * s, 3 * t, 3.75), U(3 * s2, 3 * t2, 3.75), U(1.1 * s2, 1.1 * t2, 5.), U(1.1 * s, 1.1 * t, 5.)], two_sided=True)
    p = [(1.15, 4.9), (.75, 5.4), (.5, 6.1), (.85, 6.5), (1.55, 6.9), (1.75, 7.6), (1.55, 8.2), (1.35, 8.7), (1.4, 9.7), (1.95, 10.2), (2.08, 10.55), (2.0, 10.9), (1.6, 10.95), (1.45, 10.4)]; k = 18; C = [(math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)) for i in range(k)]
    for (r0, y0), (r1, y1) in zip(p, p[1:]):
        for a, b in zip(C, C[1:] + C[:1]): m.poly('stone', [U(r0 * a[0], r0 * a[1], y0), U(r0 * b[0], r0 * b[1], y0), U(r1 * b[0], r1 * b[1], y1), U(r1 * a[0], r1 * a[1], y1)], two_sided=True)
    m.poly('soil', [U(1.5 * a, 1.5 * b, 10.5) for a, b in C], two_sided=True)
    for t in (-1, 1):                                                                                             # loop handles, low on the bowl
        h = [(0, t * 1.6, 7.), (0, t * 2.15, 7.1), (0, t * 2.4, 7.7), (0, t * 2.2, 8.4), (0, t * 1.45, 8.7)]
        for a, b in zip(h, h[1:]): m.cyl('stone', U(*a), U(*b), .17, seg=6, cap='stone')


def beds(m, W):
    off = shapely.union_all([W, *[q.buffer(.6) for q in paths()], Polygon(kit.ring(237)[0]).buffer(2.5)]); B = {k: poly(k).difference(off) for k in J['beds']}
    rows = Polygon([hit(*p) for p in J['crop_rows_outline']]).buffer(0).union(box(7635529, 689600, 7635566, 689770)).difference(off).buffer(-1).buffer(1); drape(m, 'soil', shapely.union_all([rows, B['low crop, south end']]))
    n = 0
    for i in range(7):
        e = ROW0 + ROW * i; P = [(e + .8 * math.sin(y * .05 + i) + rng.uniform(-.35, .35), y + rng.uniform(-.4, .4)) for y in np.arange(689596, 689800, 2.0)]; P = [p for p in P if rows.buffer(-1.2).contains(shapely.Point(p))]; n += len(P); tufts(m, P, 2.35, 4.6 if i % 2 else 4.0, 26, ('crop', 'crop2'), .66, 'gold', .03)
    tufts(m, scatter(B['low crop, south end'], 2.7), 1.9, 2.5, 13, ('low', 'crop'), .66)
    drape(m, 'soil', B['large bed']); tufts(m, scatter(B['large bed'], 2.5), 1.7, 2., 13, ('crop', 'low2'), .55, 'gold', .08)
    drape(m, 'soil', B['oval flower bed']); tufts(m, scatter(B['oval flower bed'], 2.4), 1.6, 1.6, 12, ('low', 'low2'), .48, 'white', .35)
    b = B['bed along the fence']; drape(m, 'soil', b); tufts(m, scatter(b, 2.8), 1.9, 2.9, 14, ('low', 'crop'), .64, 'white', .03)
    for k in ('low plot, north', 'low plot, south'): b = B[k].difference(B['tall flowers']); drape(m, 'soil', b); tufts(m, scatter(b, 1.9), 1.4, .5, 7, ('low', 'low2'), .5)
    b = B['tall flowers']; drape(m, 'soil', b); tufts(m, scatter(b.buffer(-1), 3.2), 2.2, 4.2, 18, ('low', 'bush'), .7, 'white', .07)
    tufts(m, scatter(B['white edging'].centroid.buffer(1).union(LineString([hit(585, 1030), hit(717, 1027)]).buffer(1.3)), 1.2), .8, .8, 9, ('white', 'low2'), .22, 'white', .8)
    b = B['south flower bed']; drape(m, 'soil', b); tufts(m, scatter(b, 2.2), 1.5, 1.5, 12, ('low', 'low2'), .45, 'white', .4); print('crop plants', n, '| sq ft', {k: round(v.area) for k, v in B.items()}, round(rows.area)); return rows


def trees(m, W, taken):
    """Thin trunks read in the photo, each with a young crown; the rest of the dark planting east of the walk as shrubs, assumed."""
    T = [(*hit(*p), rng.uniform(13, 19), rng.uniform(3.4, 4.8), 'young') for p in J['trunks']]; B = box(7635585, 689560, 7635626, 689750).difference(W.buffer(3.5)).difference(shapely.union_all([shapely.Point(t[0], t[1]).buffer(6) for t in T] + [shapely.Point(u).buffer(9) for u in taken]))
    S = [p for p in scatter(B, 9.) if rng.random() < .85]; T += [(*p, *((rng.uniform(12, 17), rng.uniform(3.6, 5), 'young') if i % 4 == 0 else (rng.uniform(6, 10.5), rng.uniform(3.8, 5.4), 'shrub'))) for i, p in enumerate(S)]
    T += [(7635468., 689934., 5.5, 3.4, 'shrub'), (7635483., 689934., 5., 3., 'shrub'), (7635497., 689868., 3., 3., 'shrub'), (7635492., 689861., 2.6, 2.6, 'shrub')]      # by the farm's wall and the fountain, seen
    for i, (e, n, h, r, k) in enumerate(T): tree(m, dict(e=e, n=n, z=gnd(e, n), h=h, r=r, kind=k), np.random.default_rng(7000 + i))
    print('trees and shrubs', len(T))


def main():
    m = Mesh(MATS); W = walks(); beds(m, W); U = [hit(*u['base']) if 'base' in u else hit(*u['rim'], 10.55) for u in J['urns'].values()]
    for u in U: urn(m, *u)
    trees(m, W, U); (R / 'out').mkdir(exist_ok=True); print('tris, bytes', write_glb(m, R / 'out/gardens.glb', 0., 'experimental-gardens', 'gardens-model/build_gardens.py'))
    place(R / 'out/placement.json', O, {'roads_2913': [[[list(c[:2]) for c in r.coords] for r in (q.exterior, *q.interiors)] for q in paths()], 'replaced_walks_2913': [CROSS], 'replaced_note': "the traced cross walk south of the fountain: LoC 2022654047 has it ~45 ft farther north. qgis/walks.gpkg itself is not touched."})


if __name__ == '__main__': main()

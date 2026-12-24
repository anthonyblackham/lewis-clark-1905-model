"""Government Island peninsula, 1905: Life Saving Station, Piehl's Peninsula Restaurant, seats, hatchery, landings, grounds. out/peninsula.glb, peninsula_review.glb (+ ground, water, Government group), placement.json."""
import json, struct, sys  # noqa: E401
from pathlib import Path
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R / 'scripts'))
from parts import *  # noqa: E402,F403
import station, restaurant, grounds as G, plan as P  # noqa: E401,E402
FS, FR = 23.6, 24.4 + restaurant.G         # floors: station (slide 23-24), restaurant (Sanborn ground 24 + photo base 4.1)


def government(m):
    """context: the finished Government group model, in three plain colors"""
    p = json.load(open(LC / 'government-model/out/placement.json')); b = (LC / 'government-model/out/government.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); D = b[28 + n:]; a = math.radians(p['rotation_ccw_deg'])
    def acc(i): A = j['accessors'][i]; V = j['bufferViews'][A['bufferView']]; k = 3 if A['type'] == 'VEC3' else 1; return np.frombuffer(D, {5126: '<f4', 5125: '<u4'}[A['componentType']], A['count'] * k, V.get('byteOffset', 0)).reshape(-1, k)      # noqa: E306
    Rm = np.array([[math.cos(a), 0, -math.sin(a)], [0, 1, 0], [math.sin(a), 0, math.cos(a)]])
    for q in j['meshes'][0]['primitives']:
        name = j['materials'][q['material']]['name']
        if name == 'ground': continue
        pos = acc(q['attributes']['POSITION']) / .3048 @ Rm + (p['origin_e'] - 7630000 - E0, p['grade_ft'], -(p['origin_n'] - 690000 - N0)); m.add('govroof' if name == 'roof' else 'govdark' if name in ('glass', 'dark', 'dome', 'door', 'sky') else 'gov', pos, acc(q['attributes']['NORMAL']) @ Rm, acc(q['indices']).ravel())


def site():
    """What the fair viewer and the public export need: the south half's ground (the 1902 survey reads 5-8 ft low there; grade.py), its land
    out of the drawn lake, and the draft walks. North of n 692650 the survey already agrees with the Government group, but for the totem poles' lawn: level in JWpic-000146, a 2-4 ft dip in the survey."""
    import layout as K
    o = np.array([7630000., 690000.]); lawn = shapely.Polygon([(5500, 2640), (5500, 2814), (5626, 2886), (5674, 2890), (5702, 2790), (5760, 2745), (5760, 2640)]); land = G.LAND.intersection(shapely.union(shapely.box(4000, 1500, 6500, 2650), lawn)); land = max(shapely.get_parts(land), key=lambda g: g.area)
    X, N = np.meshgrid(np.arange(4500, 5800, 26.), np.arange(1900, 2890, 26.)); q = np.c_[X.ravel(), N.ravel()]; q = q[shapely.contains_xy(land.buffer(-5), q[:, 0], q[:, 1])]
    e = shapely.get_coordinates(shapely.segmentize(land.exterior, 20.)); e = e[:-1]; q = np.vstack([q, e]); q = q[shapely.contains_xy(land.buffer(.5), q[:, 0], q[:, 1])]; h = G.height(q[:, 0], q[:, 1])
    side = shapely.LineString([(5500, 2650), (5500, 2814), (5626, 2886), (5674, 2890)]); bank = shapely.LineString([(5674, 2890), (5702, 2790), (5740, 2760)]); up = q[:, 1] > 2650; h[up] -= 1.2 * np.clip(1 - shapely.distance(side, shapely.points(q[up])) / 45, 0, 1); h[up] = np.minimum(h[up], 18.15 + .42 * shapely.distance(bank, shapely.points(q[up])))      # the totem poles' level lawn runs out to the survey's ground and shore
    F = G.footprints(); near = [(np.stack(np.meshgrid(np.arange(-14, np.hypot(b[0] - a[0], b[1] - a[1]) + 15, 9.), np.arange(-12, r + 5, 9.)), -1).reshape(-1, 2), np.array(a), (np.array(b) - a) / np.hypot(b[0] - a[0], b[1] - a[1])) for (a, b), _, r in K.JOINS]
    x = np.vstack([a + c[:, :1] * t + c[:, 1:] * (-t[1], t[0]) for c, a, t in near]); x = x[shapely.contains_xy(land.buffer(-4), x[:, 0], x[:, 1])]; q = np.vstack([q, x]); h = np.r_[h, G.height(x[:, 0], x[:, 1])]      # closer spots where the ground comes to a deck
    ring = lambda r: [[round(float(x), 2), round(float(y), 2)] for x, y in np.array(r.coords)[:, :2] + o]      # noqa: E731
    walks = [w for w in shapely.get_parts(K.gravel().intersection(G.LAND)) if w.geom_type == 'Polygon' and w.area > 60]
    return {'spot_surfaces_2913': [{'ring': ring(land.exterior), 'spots': [[round(a + o[0], 2), round(b + o[1], 2), round(float(z), 2)] for (a, b), z in zip(q, h)], 'pins': [], 'feather_ft': 14}],
            'grade_order': 1, 'land_polygons_2913': [ring(land.exterior)], 'open_below_2913': [ring(q.buffer(1.0).exterior) for k in ('360', '358', '355', '363', '362', '364') if k in F for q in shapely.get_parts(F[k]) if q.geom_type == 'Polygon'],      # ramps, seats and stands over the lawn
            'joins_2913': [{'edge': [[a + o[0], b + o[1]] for a, b in l], 'level_ft': y, 'reach_ft': 16.} for l, y, r in K.JOINS], 'covered_2913': [[[a + o[0], b + o[1]] for a, b in p] for p in K.UNDER],
            'draft_walks_2913': [[ring(w.exterior), *[ring(i) for i in w.interiors]] for w in walks]}


if __name__ == '__main__':
    m = Mesh(MATS); place(m, station.build(), P.ST0, -G.ax(P.ST0, P.ST1), FS); place(m, restaurant.build(), P.rs(.35, .35), G.ax(P.RS0, P.RS1), FR); G.build(m)
    print('model', write_glb(m, R / 'out/peninsula.glb', 0., 'peninsula', 'peninsula-model/build_peninsula.py'))
    import totems; totems.attach(R / 'out/peninsula.glb')
    json.dump({'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': 7630000 + E0, 'origin_n': 690000 + N0, 'origin_note': 'round point near the middle of the peninsula', 'rotation_ccw_deg': 0., 'glb_axes': 'GLB +X = east, +Y up, +Z = south. Metres.', 'grade_ft': 0., 'grade_note': 'heights in the GLB are elevations (city datum: lake 18, station floor 23.6, restaurant ground 24.4, bridge 30); scripts/grade.py is the ground',
               'plan_source': 'Sanborn June 1905 sheet 2, peninsula inset; walks from lantern slide 49-3 and MCL JWpic-000170', **site()}, open(R / 'out/placement.json', 'w'), indent=1)
    G.ground(m); government(m); print('review', write_glb(m, R / 'out/peninsula_review.glb', 0., 'peninsula', 'peninsula-model/build_peninsula.py')); totems.attach(R / 'out/peninsula_review.glb')

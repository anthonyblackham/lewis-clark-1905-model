"""The ground round the Foreign Palace and the boulevard at the court's southeast end, as a spot surface for
scripts/terrain_cuts.py. Heights: city datum, in the Sunken Gardens' frame; sources in sunken-gardens-model/scripts/court.py."""
import importlib.util
import sys
from pathlib import Path

LC = Path(__file__).resolve().parents[2]


def _court():
    d = LC / 'sunken-gardens-model/scripts'; keep = sys.modules.pop('plan', None); sys.path.insert(0, str(d))
    sp = importlib.util.spec_from_file_location('court', d / 'court.py'); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    sys.path.remove(str(d)); sys.modules.pop('plan', None)
    if keep: sys.modules['plan'] = keep
    return m


def placement(grade):
    C = _court(); g = C.ground; w = lambda x, z: [round(v, 2) for v in C.plan.to_world(x, z)]
    S = [(x, z, g(x, z)) for x in (-104.5,) for z in (-225, -170, -110, -60, 60, 110, 170, 225)]          # foot of the grass bank along the walk
    S += [(-133, z, max(grade, g(-133, z) + .2)) for z in (-195, -150, -100, -60, 60, 100, 150, 195)]    # its top, at the wall
    S += [(-118, z, g(-118, z)) for z in (-24, 0, 24)]                                                   # the portal's steps
    S += [(-125, -240, 87.9), (-185, -241, 88.0), (-247, -240, 89.5), (-125, -262, 87.6), (-185, -262, 88.0), (-245, -262, 89.6)]   # northwest loggia (00912)
    S += [(-125, 239, 90.7), (-185, 241, 91.3), (-247, 239, 92.4), (-125, 262, 90.9), (-185, 262, 91.7), (-240, 262, 92.8),
          (-235, 279, 93.8), (-150, 300, 92.2), (-200, 320, 94.4), (-160, 345, 94.3), (-118, 335, 91.4)]                                       # southeast loggia (JWpic-000128), Sanborn 94
    S += [(-249, z, h) for z, h in ((-190, 91.3), (-90, 91.6), (0, 91.9), (90, 92.2), (190, 92.5))]      # the hill side
    S += [(-185, z, grade) for z in (-180, -90, 0, 90, 180)]                                             # under the floor
    S += [(x, z, g(x, z)) for x in (-72, -92) for z in (278, 310, 345, 372)]                              # the court's corner by the lawn (b228 00072)
    S += [(-3, 418, 91.8), (-70, 400, 91.9), (-120, 372, 91.8), (-120, 396, 93.2)]                         # the boulevard: Sanborn 92
    ring = [(-97, -312), (-97, 262), (-66, 270), (-66, 384), (-52, 390), (52, 390), (60, 425), (-130, 425), (-130, 400), (-215, 400), (-255, 335), (-255, 250), (-292, 245), (-292, -312)]
    R = [w(*p) for p in ring]
    # lawns (JWpic-000128: about 16 ft beyond the towers on the court side; the hill side narrower, read by eye off UO b216 00784)
    from shapely.geometry import Polygon
    W = 125.2; f = lambda X, v: w(-120.1 - v, X); sm = lambda p: Polygon(p).buffer(-3).buffer(3, quad_segs=6)      # noqa: E731
    lawns, paths = [], []
    for e in (-1, 1):
        o = 256 if e > 0 else 247
        lawns.append(sm([(e * 28.5, 20), (e * 28.5, -4), (e * 34, -16), (e * (o - 5), -16), (e * o, -11), (e * o, 28.5), (e * 220, 28.5), (e * 220, 20)]))
        lawns.append(sm([(e * 28.5, 105), (e * 28.5, 128), (e * 32, 133), (e * 243, 133), (e * 247, 129), (e * 247, W - 28.5), (e * 220, W - 28.5), (e * 220, 105)]))
        for v0, s, v1 in ((13, -1, -18), (W - 13, 1, 135)):
            a = v0 + s * 21; paths.append(Polygon([(e * 117.9 - 5.8, v0), (e * 117.9 + 5.8, v0), (e * 117.9 + 5.8, a), (e * 117.9 + 8, v1), (e * 117.9 - 8, v1), (e * 117.9 - 5.8, a)]))
    P = lambda q: [f(*c) for c in q.exterior.coords]                                                     # noqa: E731
    return {'grass_polygons_2913': [P(q) for q in lawns], 'path_polygons_2913': [P(q) for q in paths], 'no_door_cuts_2913': [P(q.buffer(1)) for q in lawns],
            'spot_surfaces_2913': [{'ring': R, 'spots': [w(x, z) + [round(h, 2)] for x, z, h in S], 'pins': [R + R[:1]], 'feather_ft': 10.0, 'grade_order': 4}]}

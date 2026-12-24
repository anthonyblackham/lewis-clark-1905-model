"""The gravel round the Grand Stairway as one surface with the walks (2026-12-22; before that, separate boxes laid over the slope).

    roads()     placement 'roads_2913': scripts/fair_rest.py draws these with the walks and lawns, flush, in the walks' own gravel
    grading()   the ground under them, for build_lakefront.grading()
Model frame (frame.py). Every meeting of two walks is a curve: closed(g, r) fills each inside corner with a fillet of radius r.
- TERRACE  gravel right up to the balustrade (UO PH037 b225 00912, 30 Mar 1905, taken standing on it), joined to the gardens' road.
- COURT    in front of the viewpoint, from the parapets to the flights' feet, opening into Gray Boulevard both ways (00922, AM00165).
- UPPER    the road crossing the stair at ~55, above the first upper flight (00922, b225 00025, the ground plan; stair_road.py).
- FOOT     the bay at the stair's foot, wide at the bandstand plaza (the Sanborn's dashed curves; 00891's turf edge; the drive in 00922).
The bay's sides, the fillets' radii and the terrace's sides past the statues are assumed.
"""
import math

import numpy as np
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

import frame as F
import promenade as PR
import stairway as ST

SITE_Z = 505.0                              # just past the main site's own cover, which carries the gravel on to the gardens


def closed(g, r):
    return g.buffer(r, quad_segs=12).buffer(-r, quad_segs=12)


def _ribbon(row, x0, x1):
    _, _, w, P = row
    return LineString(P[:, [0, 2]]).buffer(w / 2, cap_style=2).intersection(box(x0, -100, x1, 700))


def terrace():
    r = ST.rail_line(1); e = [(-x, z) for x, z in r][::-1]
    return Polygon(e + r + [(r[-1][0] + 3, r[-1][1]), (r[-1][0] + 3, r[-1][1] + 12), (-r[-1][0] - 3, r[-1][1] + 12), (-r[-1][0] - 3, r[-1][1])]).buffer(0).union(box(-15, ST.Z_HEAD - .3, 15, ST.Z_HEAD + 5))


def bank():
    """The turf that reaches into the main site's own cover (the author's trace starts at z ~495): up to the balustrade, and past the statues on their line
    (A2004-002.781: the lawn runs up to the buildings; AP/16793 was taken from the grass above the upper walk)."""
    r = ST.rail_line(1); hi = [(-x, z) for x, z in r][::-1] + r; z = r[-1][1]
    return Polygon([(-268, 470), (-268, 505), (-250, z - 9), (-226, z), *hi, (420, z), (420, 470)]).buffer(0)


def court():
    import hillside
    p = ST.parapet(1); lo = [(-x, z) for x, z in p][::-1] + p
    body = Polygon(lo + [(ST.PE[0] + 4, ST.PE[1] + 1.5), (ST.SF_OUT + 4, ST.Z_FOOT + 1), (-ST.SF_OUT - 4, ST.Z_FOOT + 1), (-ST.PE[0] - 4, ST.PE[1] + 1.5)]).buffer(0)
    g = closed(body.union(_ribbon(hillside.gray(), PR.X_COURT, 170)).union(PR.taper()), 34.0)
    g = g.difference(Polygon([(-ST.PE[0] - .5, 100), (-ST.PE[0] - .5, ST.PE[1] + 1), (-52, 155.5), (-56, 151), (-61, 146.5), (-68, 143), (-76, 140.6), (-84, 100)]))      # the terrace edge bends up to the parapet's end
    return g.difference(box(-ST.PE[0] - 1, 0, ST.PE[0] + 1, ST.PE[1]).difference(body)).buffer(0).union(box(-15, ST.Z_L1 - .3, 15, ST.Z_L1 + 4))      # to the top riser


def upper():
    import hillside
    road = next(w for w in hillside.walks() if w[0] == 'cross road')
    z0, z1 = ST.UPPER[ST.J_CROSS - 1][1], ST.UPPER[ST.J_CROSS][1]; body = box(-20, z0 - .3, 20, z1 + .3)
    return closed(body.union(_ribbon(road, -130, 130)), 24.0).difference(_flights()).difference(box(-17, 200, 17, z0 - .3)).difference(box(-17, z1 + .3, 17, 330))


def _flights():
    """The twin flights, the viewpoint and the wall behind them."""
    t = np.linspace(0, math.pi / 2, 17); o = [(ST.SF_OUT1 + (ST.SF_OUT + 1.5 - ST.SF_OUT1) * math.cos(a), ST.Z_FOOT + (ST.SF_L + .9) * math.sin(a)) for a in t]
    return Polygon(o + [(-x, z) for x, z in o[::-1]]).buffer(0)


def foot():
    side = [(52, 22), (51.5, 36), (49, 53), (44, 72), (36, 90), (27, 103), (20.5, 111)]
    s = LineString(side); side = [s.interpolate(v, normalized=True).coords[0] for v in np.linspace(0, 1, 30)]
    for _ in range(12): side = [side[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(side, side[1:], side[2:])] + [side[-1]]
    return Polygon(side + [(-x, z) for x, z in side[::-1]]).buffer(0)


def _world(g):
    """[exterior, holes...] rings in EPSG:2913 for every part."""
    W = lambda c: [[round(v, 2) for v in F.to_world(x, z)] for x, z in list(c)[:-1]]      # noqa: E731
    return [[W(q.exterior.coords), *[W(h.coords) for h in q.interiors]] for q in getattr(g, 'geoms', [g]) if q.area > 5]


def roads():
    return [r for g in (terrace(), court(), upper(), foot(), PR.join(), *__import__('loop_road').shapes()) for r in _world(g)]


def _flat(g, y, feather, what):
    big = max(getattr(g, 'geoms', [g]), key=lambda q: q.area)
    return {'ring': _world(Polygon(big.exterior))[0][0], 'axis': [list(F.to_world(0, 0)), list(F.to_world(0, 600))],
            'profile': [[0.0, y], [600.0, y]], 'feather_ft': feather, 'what': what}


def grading():
    mid = lambda g, x: g.intersection(box(-x, 0, x, 700)).buffer(1.5)      # noqa: E731  (past x the road keeps its own fall)
    z0 = 22.0; prof = [[0.0, 21 + F.plaza_level(0, z0) - .5], [ST.Z_PLAZA - z0, ST.Y_FORE0 - .5], [ST.Z_L0 - z0, ST.Y_L0 - .5], [ST.Z_L0 + 6 - z0, ST.Y_L0 - .3]]
    ft = _flat(foot().buffer(1.5), 0, 9, "the bay at the stair's foot"); ft['axis'] = [list(F.to_world(0, z0)), list(F.to_world(0, z0 + 200))]; ft['profile'] = prof
    ct = _flat(mid(court(), 62).union(box(-83, 140, -55, 184)), 0, 7, 'the court, climbing 40 to 42.2 (three photos; Sanborn circled 40)'); ct['profile'] = [[0.0, ST.Y_BLVD - .5], [ST.Z_L1 + 1, ST.Y_BLVD - .5], [ST.Z_FOOT, ST.Y_CT - .5], [600.0, ST.Y_CT - .5]]
    return [ct, _flat(mid(upper(), 24), ST.Y_ROAD - .4, 7, "the road's crossing of the stair (~55)"),
            _flat(terrace().buffer(1.0), ST.Y_TERR - .5, 5, 'Lake View Terrace, out to the balustrade (85.5)'), ft]

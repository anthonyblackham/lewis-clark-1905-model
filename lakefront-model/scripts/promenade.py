"""West of the Grand Stairway Gray Boulevard is not one wide road (Portland Archives A2004-002.781, UO AM00165; 2026-12-23): a 6 ft
gravel path along the terrace edge, a wedge of grass with young trees and lamps WS1-WS3, then the road down from the stair's
upper level (the author's traced cross road). The two run together about 435 ft out; from there the boulevard is full width.

Offsets are from the author's Gray Boulevard line, + toward the lake. Measured in A2004-002.781 with the camera behind the lamps
(7635739, 690513, 92 ft), tied to the lake edge at +18: over 420 ft the path's front then stays within 2 ft of it, its back at +12, and
the road's edges fall 0-10 ft uphill of the traced cross road (left on the trace). How the court narrows into the path is by eye.
"""
import numpy as np
from shapely.geometry import LineString, Polygon

X_JOIN, X_COURT = -436.0, -64.0        # model frame x: the boulevard is full width west of the one and east of the other
X_EAST = 54.0                          # between X_COURT and here the court itself is the road (surfaces.court)
PATH = (11.5, 18.0)
TREE_OFF = 5.0                         # the row of young trees just behind the path
_L = None


def _gray():
    global _L
    if _L is None:
        import hillside
        _L = hillside.gray()[3][:, [0, 2]]
    return _L


def at(x, o):
    P = _gray(); s = (np.interp(x + 4, P[:, 0], P[:, 1]) - np.interp(x - 4, P[:, 0], P[:, 1])) / 8; k = np.hypot(s, 1)
    return x + s / k * o, float(np.interp(x, P[:, 0], P[:, 1])) - o / k


def west(x):
    return X_JOIN < x < X_COURT


def path_line():
    return LineString([at(x, sum(PATH) / 2) for x in np.linspace(X_JOIN - 4, X_COURT - 14, 100)])


def wide():
    """The full-width stretches of the author's line: [west, east]."""
    P = _gray(); P = P[np.argsort(P[:, 0])]
    cut = lambda x: (x, float(np.interp(x, P[:, 0], P[:, 1])))      # noqa: E731
    return [LineString([*map(tuple, P[P[:, 0] < X_JOIN]), cut(X_JOIN)]), LineString([cut(X_EAST), *map(tuple, P[P[:, 0] > X_EAST])])]


def _shape(lake, hill):
    f = lambda q: [at(x, o) for x, o in q]      # noqa: E731
    return Polygon(f(lake) + f(hill)[::-1]).buffer(0).buffer(3).buffer(-3)


def join():
    """Where the road opens out to meet the path."""
    return _shape([(-440, 13), (-434, 9.5), (-424, 5.5), (-412, 3.2), (-402, 1), (-391, -4.5), (-380, -13)], [(-440, -18), (-410, -18), (-380, -19)])


def taper():
    """The court's gravel narrowing into the path."""
    x = np.linspace(-118, X_COURT + 2, 24); t = (x + 118) / (X_COURT + 120); t = t * t * (3 - 2 * t)
    return _shape([(a, 18.0) for a in x], list(zip(x, 11.5 - 29.5 * t)))


def links():
    """Two traced park walks end a few feet short of the road; the photo has them joining it, the lower one in a wide mouth. The trace itself is left alone."""
    import build_walks as BW, frame as F      # noqa: E401
    from shapely.geometry import Point
    from shapely.ops import nearest_points
    road = min((LineString([F.to_local(*c) for c in l[3].coords]) for l in BW.lines() if l[2] == 18.0), key=lambda q: q.distance(Point(-376, 105)))
    out = []
    for end, back, w0, w1 in (((-145.0, 203.8), (-160.3, 215.9), 8.0, 11.0), ((-373.4, 127.6), (-371.2, 143.5), 4.0, 13.0)):
        e, b = np.array(end), np.array(back); d = (e - b) / np.hypot(*(e - b)); hit = LineString([e, e + d * 80]).intersection(road)
        h = np.array((hit if not hit.is_empty else nearest_points(road, Point(e))[0]).coords[0]); n = np.array([-d[1], d[0]]); a = e - 3 * d
        t = np.linspace(0, 1, 9); W = w0 + (w1 - w0) * t ** 2; C = a + t[:, None] * (h - a)
        out.append(Polygon([*(C + n * W[:, None]), *(C - n * W[:, None])[::-1]]).buffer(0))
    return out

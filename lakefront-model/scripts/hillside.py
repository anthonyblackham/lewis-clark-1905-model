"""The hillside round the Grand Stairway: its walks, Gray Boulevard and the graded slope between them.

Walks come from a QGIS layer (WALKS: walks_v3.py, the author's 00870 lines on the slide's slope; point it at the author's corrected
layer when there is one), Gray Boulevard from the author's own trace in qgis/walks.gpkg. Levels along a walk come from
the 1905 slope (slope1905.Slope), one smooth surface benched for them; the upper walks are loop_road.py's.
    grading()            profile polygons (EPSG:2913) for terrain_cuts: Gray and the walks below it
    ribbons(m, mat)      gravel ribbons for the GLB, clear of the stair's own parts
"""
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts')); sys.path.insert(0, str(ROOT.parent / 'building-kit'))
import frame as F  # noqa: E402
import stairway as ST  # noqa: E402

WALKS = ROOT.parent / 'qgis' / 'walks_draft_v3.gpkg'
GRAY_W = 36.0                       # Sanborn: ~38 ft between its edges at the axis
LIFT = 0.7                         # ribbons over the graded ground
_T = None


def slope():
    global _T
    if _T is None:
        import slope1905
        _T = slope1905.slope()
    return _T


def _read(path, layer='walk_lines'):
    from pyogrio.raw import read
    from shapely import from_wkb
    meta, _, geom, fields = read(str(path), layer=layer)
    names = meta['fields']
    rows = []
    for i, g in enumerate(geom):
        r = {n: fields[k][i] for k, n in enumerate(names)}
        g = from_wkb(g)
        for part in getattr(g, 'geoms', [g]):
            rows.append((r, LineString([F.to_local(*c[:2]) for c in part.coords])))
    return rows


def _dense(line, step=3.0):
    n = max(2, int(line.length / step) + 1)
    return np.array([line.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, n)])


# The road crosses the stair ~40 ft farther up than the trace (which follows the ground plan): stair_road.py, from 00922 and b225 00025; west of it JWpic-000134 and
# A2004-002.781 together give its upper edge and levels to x -163, 781 alone the rest, let back to the trace by the promenade. The trace itself is left alone; this
# moves the model's copy, blending back to it by eye. (x, ft up the slope), (x, level)
ROAD_UP = np.array([(-436, 0), (-401, 6), (-369, 13), (-326, 21), (-284, 25), (-229, 27), (-163, 35), (-144, 39), (-112, 42), (-85, 41), (-65, 39), (0, 42), (45, 40), (90, 29), (125, 12), (160, 0)], float)
ROAD_Y = np.array([(-163, 41.4), (-144, 43.4), (-122, 45.1), (-106, 47.0), (-89, 49.2), (-75, 50.8), (-60, 52.0), (-45, 53.4), (-35, 54.1), (-25, 54.7), (-15, 55.2), (15, 55.3), (50, 55.8), (90, 56.3), (240, 58.4), (300, 60.5)], float)
# East of the stair, from the terrace down (x, z, level): LoC 2022653980, whose camera (data/cam_st980.json) is held by the Agricultural Building and the stair's lamps.
# Sideways to the view good to a few feet; along it (about x + .7 z) only as good as the levels, which rest on the slope's own.
ROAD_EAST = np.array([(386, 548, 87.), (384, 532, 86.4), (381, 512, 83.4), (383, 497, 81.), (388, 482, 78.6), (391, 468, 76.6), (387, 455, 74.7), (376, 440, 73.4), (359, 423, 72.), (338, 402, 70.2),
                      (314, 389, 68.3), (290, 380, 66.4), (253, 365, 64.1), (218, 352, 61.8), (173, 335, 59.2), (133, 316, 58.), (96, 300, 56.8), (52, 287, 55.8)], float)
ROAD_W = 15.0                       # both photographs, +-2 ft


def road_true(line):
    """A cross road line (model frame) moved to where the photographs have it, its corners eased, its east end carried to the bank walk."""
    from scipy.ndimage import gaussian_filter1d
    P = np.array(_dense(line, 3.0)); P = np.c_[P[:, 0], P[:, 1] + np.interp(P[:, 0], ROAD_UP[:, 0], ROAD_UP[:, 1])]
    P = np.array(_dense(LineString([*map(tuple, ROAD_EAST[:, :2]), *P[P[:, 0] < 30]] if P[0, 0] > 300 else P), 3.0)); s = gaussian_filter1d(P, 6, axis=0, mode='nearest'); s[0], s[-1] = P[0], P[-1]; return LineString(s)


def road_level(x):
    """Its level by the photographs (slope1905.py takes the ground's own past them)."""
    return np.interp(x, ROAD_Y[:, 0], ROAD_Y[:, 1])


def road_levels(P):
    """road_level along the road itself: past the stair by ROAD_EAST's stations, since the road doubles back there."""
    P = np.asarray(P, float); y = road_level(P[:, 0]); l = LineString(ROAD_EAST[:, :2]); t = np.r_[0, np.cumsum(np.hypot(*np.diff(ROAD_EAST[:, :2], axis=0).T))]; m = P[:, 0] > 52
    y[m] = np.interp([l.project(Point(*p)) for p in P[m, :2]], t, ROAD_EAST[:, 2]); return y


def _road():
    """(row in walks.gpkg, line) of the author's walk that crosses the stair's upper flight."""
    axis = LineString([(0, 215), (0, 262)])
    return next((i, l) for i, (r, l) in enumerate(_read(ROOT.parent / 'qgis' / 'walks.gpkg')) if l.intersects(axis))


def road_line():
    return np.array(road_true(_road()[1]).coords)


def traced():
    """The author's trace that is drawn from here, moved: [(row in walks.gpkg, name, kind, width, line)]. The others are redrawn (loop_road.REPLACED)."""
    i, l = _road(); return [(i, 'cross road', 'road', ROAD_W, road_true(l))]


def own_names():
    import loop_road as LR
    return {'cross road', *LR.WALKS}


def walks():
    """[(name, kind, width, P)] with P an (n, 3) array of (x, level city datum, z): the road, the hillside's walks (loop_road.py), those below the boulevard."""
    import walks_v3
    low = {n: np.array(p, float) for n, _, _, p in walks_v3.LOWER}; T = slope()
    out = [('cross road', 'road', ROAD_W, np.c_[T.road[:, 0], T.road_y, T.road[:, 1]])]
    out += [(n, 'path', 2 * float(np.median(c[:, 2])), np.c_[c[:, 0], y, c[:, 1]]) for n, (c, y) in T.levels.items()]
    for r, line in _read(WALKS):                        # below the boulevard: the slide's own levels along it
        P = _dense(line); a = low[str(r['name'])]; d = np.r_[0, np.cumsum(np.hypot(*np.diff(a[:, [0, 2]], axis=0).T))]
        out.append((str(r['name']), str(r['kind']), float(r['width_ft']), np.c_[P[:, 0], np.interp(np.linspace(0, d[-1], len(P)), d, a[:, 1]), P[:, 1]]))
    return out


def gray():
    T = slope()
    for r, line in _read(ROOT.parent / 'qgis' / 'walks.gpkg'):
        if r['name'] == 'Gray Boulevard':
            P = _dense(line, 5.0)
            return ('Gray Boulevard', 'road', GRAY_W, np.c_[P[:, 0], np.interp(P[:, 0], T.gx, T.gy), P[:, 1]])


def stair_mask():
    import footprint
    P, _ = footprint.parts()
    # the gravel round the stair (surfaces.py) is drawn with the walks, so it is not masked
    own = lambda name, kind: kind in ('flight', 'landing', 'viewpoint', 'court') and name != 'top landing' or name.startswith('upper level')      # noqa: E731
    return unary_union([g for g, name, kind, *_ in P if own(name, kind)]).buffer(0.5)


def _profile(name, kind, w, P, what=None, **kw):
    """A walk's bench for terrain_cuts: level across, its own levels along."""
    from shapely.geometry import Point
    W = lambda pts: [[round(v, 2) for v in F.to_world(x, z)] for x, z in pts]      # noqa: E731
    line = LineString(P[:, [0, 2]]); st = [line.project(Point(p)) for p in P[:, [0, 2]]]
    return {'ring': W(list(line.buffer(w / 2 + 3.0, cap_style=2).exterior.coords)[:-1]), 'axis': W(P[:, [0, 2]]),
            'profile': [[round(s, 2), round(y - 0.3, 2)] for s, y in zip(st, P[:, 1])], 'what': what or f'{name} ({kind}, {w:.0f} ft)', **kw}


def road_over():
    """The cross road at the stair, for after the stair's own grading."""
    n, k, w, P = walks()[0]; return _profile(n, k, w, P[abs(P[:, 0]) < 90], 'the cross road again, over the stair corridor', feather_ft=6)


def grading():
    """What goes over the slope's own surface (slope1905.surface(): placement grid_surfaces_2913): the boulevard, the walks below it, the steps' ground."""
    import terraces
    W = lambda pts: [[round(v, 2) for v in F.to_world(x, z)] for x, z in pts]      # noqa: E731
    out = [_profile(*gray())] + [_profile(*q, feather_ft=18 if q[0].startswith('diagonal walk') else 8) for q in walks() if q[0] not in own_names()]
    # last, the ground under the turf steps, and the boulevard again so its lake edge stays level beside them
    return out + terraces.grading(W) + [dict(out[0], feather_ft=3, what='Gray Boulevard, above the turf steps')]


def ribbons(m, mat='gravel'):
    """Gravel ribbons for the walks and Gray Boulevard, model frame (y from the plaza deck), clear of the stair."""
    mask = stair_mask()
    from shapely.geometry import Point
    GRADE = 21.0
    for name, kind, w, P in [gray()] + walks():
        xz = P[:, [0, 2]]
        d = np.gradient(xz, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        n = np.c_[-d[:, 1], d[:, 0]] * (w / 2)
        L, R = xz + n, xz - n
        if name == 'Gray Boulevard':                    # the path alone west of the stair (promenade.py)
            import promenade as PR
            for i in range(len(P)):
                if PR.west(xz[i][0]): L[i], R[i] = PR.at(xz[i][0], PR.PATH[0]), PR.at(xz[i][0], PR.PATH[1])
        for i in range(len(P) - 1):
            mid = (xz[i] + xz[i + 1]) / 2
            if mask.contains(Point(mid)) or abs(mid[0]) > 470:
                continue
            a = [(*L[i], P[i, 1]), (*R[i], P[i, 1]), (*R[i + 1], P[i + 1, 1]), (*L[i + 1], P[i + 1, 1])]
            q = [np.array((x, y - GRADE + LIFT, z)) for x, z, y in a]
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                a_, b_, c_ = t
                nv = np.cross(b_ - a_, c_ - a_)
                if nv[1] < 0:
                    b_, c_ = c_, b_; nv = -nv
                m.add(mat, [a_, b_, c_], [nv / np.linalg.norm(nv)] * 3, [0, 1, 2])


if __name__ == '__main__':
    for name, kind, w, P in walks():
        print(f'{name:<32} {kind:<5} {w:4.0f}  level {P[0,1]:.1f} -> {P[-1,1]:.1f}  (min {P[:,1].min():.1f} max {P[:,1].max():.1f})')
    print(len(grading()), 'grading polygons')

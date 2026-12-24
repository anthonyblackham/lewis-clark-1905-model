"""Parametric model of the lake front below Columbia Court: the bandstand plaza and the Band Stand (ground plan 23,
Sanborn f140), with the Esplanade and the Grand Stairway to follow (lakefront-model/README.md).

    python lakefront-model/scripts/build_lakefront.py      # out/lakefront.glb + out/placement.json

Frame (frame.py): the Sunken Gardens' axis, origin at the bandstand's centre. X northeast, Z southeast (up the
stair toward the gardens), Y up from the plaza deck (21 ft, the Sanborn's circled height). Feet; GLB in metres.

Sources:
- Plaza: the author's walkway/esplanade trace (qgis/walks.gpkg walk_areas), the part round the bandstand. Planked, at
  21 ft (Sanborn sheet 1: 'PARTLY PLANKED', circled 21).
- Band Stand, re-measured 2026-12-23 (small-buildings-model/data/band_joint.py: UO PH037 b225 00025 and b216 00891 solved together, 00025's
  camera held by the Government Building, the plaza wall and the ticket office, never by the bandstand). The Sanborn's dashed octagon (42 ft
  across the flats) is the COLUMN line, not the eave as first taken. Feet above its foot: podium 4.9, column tops 22, eave 24.4, attic 28.7,
  dome 42, finial 50, centre pole 69. Across the flats: podium 46, columns 43, eave 57, attic 46. +-5%.
- The plaza slopes: frame.plaza_level.
- Bollards: round staff posts 4.4 ft high (3.2 until 2026-12-23, scaled from the wrong eave) with domed tops and two pipe rails. Every second carries the cluster
  lamp (building-kit/furniture.py; the author's close-up of 00891).
- Podium steps on the lake side: OHS bb000403 shows them with solid cheek walls; their width and count are assumed.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from pyogrio.raw import read
from shapely import constrained_delaunay_triangles, from_wkb
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
from mesh import Mesh, newell, write_glb  # noqa: E402
from furniture import FURNITURE_MATS, cluster_lamp, spray_lamp, sphere  # noqa: E402
import stairway as ST  # noqa: E402
import frame as F  # noqa: E402
import forecourt as FC  # noqa: E402

GRADE = 21.0          # the plaza deck (Sanborn sheet 1, circled 21)
SKIRT = 4.0           # ft the plaza's edge walls drop below the deck (to the 1905 lake, 18 ft, and below)
PLAZA_BOX = (-62.0, -110.0, 76.0, 36.0)   # the part of the trace that is the bandstand plaza (x0, z0, x1, z1)
BAND_C = (-1.2, 0.0)  # the Sanborn octagon's centre
BAND_Y = F.plaza_level(*BAND_C)          # the deck at its foot
POD_AF, POD_H = 46.0, 4.9
COL_AF, COL_TOP, COL_R = 43.0, 22.0, 1.05
EAVE_AF, EAVE_Y = 57.0, 24.4
ATTIC_AF, ATTIC_Y = 45.8, 28.7
DOME_AF, DOME_Y = 43.6, 42.0
FINIAL_Y, POLE_Y, FLAGS_Y = 49.9, 69.3, 51.7

MATS = dict(FURNITURE_MATS)
MATS.update({
    'deck':  ([0.78, 0.74, 0.66, 1], 0.95),    # the planked plaza (painted / weathered boards)
    'wall':  ([0.90, 0.89, 0.85, 1], 0.9),     # staff retaining walls and the podium
    'roof':  ([0.33, 0.34, 0.36, 1], 0.6),     # the dome's sheet metal (dark in every photo)
    'rail':  ([0.92, 0.92, 0.90, 1], 0.7),     # bollards and their pipe rails, white
    'flag':  ([0.72, 0.20, 0.20, 1], 0.9),     # the flags (stars and stripes, read as red)
    'pole':  ([0.95, 0.95, 0.93, 1], 0.5),
    'ground': ([0.40, 0.52, 0.30, 1], 1.0),
    'sign':  ([0.93, 0.92, 0.88, 1], 0.9),     # the ticket office's signboards
    'ink':   ([0.16, 0.16, 0.18, 1], 0.9),     # their lettering (blocks) and the ticket window
    'planks': ([0.50, 0.37, 0.25, 1], 0.95),   # the Esplanade's deck: brown wood planks (author, 2026-12-15)
    'fascia': ([0.44, 0.32, 0.22, 1], 0.95),   # its edge boards on the pile-built parts
    'pile':  ([0.36, 0.31, 0.26, 1], 1.0),     # its piles
    'turf':  ([0.40, 0.52, 0.30, 1], 1.0),      # the American Inn's banks
    'step':  ([0.86, 0.85, 0.81, 1], 0.9),     # the Grand Stairway's treads and landings (staff / concrete)
    'gravel': ([0.80, 0.75, 0.64, 1], 1.0),    # the court's floor and the terrace steps' lips, as the walks (surfaces.py)
    'ground_walk': ([0.80, 0.75, 0.64, 1], 1.0),  # the hillside walks + Gray (DRAFT), review page only: the fair viewers
                                                  # drop 'ground*' and draw walks-model instead
})


# ---------------------------------------------------------------- helpers
def flat(m, mat, geom, y):
    if geom.is_empty:
        return
    for t in constrained_delaunay_triangles(geom).geoms:
        a, b, c = [np.array((x, y, z)) for x, z in list(t.exterior.coords)[:3]]
        if np.cross(b - a, c - a)[1] < 0:
            b, c = c, b
        m.add(mat, [a, b, c], [(0, 1, 0)] * 3, [0, 1, 2])


def wall_strip(m, mat, p0, p1, y0, y1, centre):
    """A vertical quad from p0 to p1 (x, z), facing away from centre (x, z)."""
    a, b = np.array([p0[0], y0, p0[1]]), np.array([p1[0], y0, p1[1]])
    q = [a, b, b + (0, y1 - y0, 0), a + (0, y1 - y0, 0)]
    mid = (np.array(p0) + np.array(p1)) / 2
    out = np.array([mid[0] - centre[0], 0, mid[1] - centre[1]])
    if np.dot(newell(np.array(q)), out) < 0:
        q = q[::-1]
    m.poly(mat, q)


def octagon(cx, cz, af, rot=0.0):
    """A regular octagon `af` across the flats, flats square to the axes (rot in degrees)."""
    R = af / 2 / math.cos(math.pi / 8)
    return [(cx + R * math.cos(math.radians(22.5 + 45 * k + rot)), cz + R * math.sin(math.radians(22.5 + 45 * k + rot)))
            for k in range(8)]


def oct_prism(m, mat, cx, cz, af, y0, y1, top=None, bottom=False):
    ring = octagon(cx, cz, af)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        wall_strip(m, mat, a, b, y0, y1, (cx, cz))
    flat(m, top or mat, Polygon(ring), y1)
    if bottom:
        for t in constrained_delaunay_triangles(Polygon(ring)).geoms:
            a, b, c = [np.array((x, y0, z)) for x, z in list(t.exterior.coords)[:3]]
            if np.cross(b - a, c - a)[1] > 0:
                b, c = c, b
            m.add(mat, [a, b, c], [(0, -1, 0)] * 3, [0, 1, 2])


def oct_loft(m, mat, cx, cz, prof):
    """Loft octagons through prof [(across-flats, y), ...] (a dome or a flared eave); af 0 closes to a point."""
    rings = [[(x, y, z) for x, z in octagon(cx, cz, max(af, 1e-3))] for af, y in prof]
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(8):
            q = [r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]]
            c = np.mean(q, axis=0)
            out = np.array([c[0] - cx, 0.0, c[2] - cz]) + np.array([0, 0.3, 0])
            if np.dot(newell(np.array(q)), out) < 0:
                q = q[::-1]
            m.poly(mat, q)


# ---------------------------------------------------------------- the plaza
# Boat Landing 47's steps down to the lake (Sanborn), cut out of the deck; built in small-buildings-model landing(),
# 2026-12-22. Outer edge = the author's trace, a little beyond it here so that no sliver is left.
BOAT_STEPS = [(7636148.0, 690672.9), (7636145.8, 690689.8), (7636345.5, 690726.2), (7636348.7, 690709.4)]


def trace():
    meta, fid, geom, f = read(ROOT.parent / 'qgis' / 'walks.gpkg', layer='walk_areas', return_fids=True)
    kind = f[list(meta['fields']).index('kind')]
    for i in range(len(fid)):
        if str(kind[i]).startswith('walkway'):
            g = from_wkb(geom[i])
            return Polygon([F.to_local(*c) for c in g.exterior.coords]).buffer(0).difference(
                Polygon([F.to_local(*c) for c in BOAT_STEPS]))
    raise SystemExit('no walkway / esplanade trace in qgis/walks.gpkg')


def plaza(m):
    """The planked deck, sloping (frame.plaza_level), with staff edge walls, and bollards with pipe rails along its open sides."""
    clip = sbox(*PLAZA_BOX)
    P = trace().intersection(clip)
    P = max(P.geoms, key=lambda g: g.area) if P.geom_type != 'Polygon' else P
    zs = [-200., *F.PLAZA_Z[:3], 200.]; xs = [-200., F.PLAZA_X[0], (F.PLAZA_X[0] + F.PLAZA_X[1]) / 2, F.PLAZA_X[1], 200.]
    for z0, z1 in zip(zs, zs[1:]):                                   # the sloping deck, in pieces each (nearly) flat
        for x0, x1 in zip(xs, xs[1:]):
            g = P.intersection(sbox(x0, z0, x1, z1))
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'Polygon' or q.area < .01:
                    continue
                for t in constrained_delaunay_triangles(q).geoms:
                    v = [np.array((x, F.plaza_level(x, z), z)) for x, z in list(t.exterior.coords)[:3]]
                    if np.cross(v[1] - v[0], v[2] - v[0])[1] < 0:
                        v = v[::-1]
                    nn = np.cross(v[1] - v[0], v[2] - v[0]); m.add('deck', v, [tuple(nn / np.linalg.norm(nn))] * 3, [0, 1, 2])
    ring = list(P.exterior.coords)[:-1]
    c = (P.centroid.x, P.centroid.y)
    edge = clip.exterior.buffer(0.5)
    open_sides = []
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if LineString([a, b]).within(edge):
            continue                       # a clip edge: the esplanade carries on here
        ln = LineString([a, b]); cut = sorted({0.0, ln.length, *[ln.project(k) for z in F.PLAZA_Z[:3] for k in [ln.intersection(LineString([(-200, z), (200, z)]))] if not k.is_empty and k.geom_type == 'Point']})
        for s0, s1 in zip(cut, cut[1:]):                             # the wall's foot stays level over the lake, its top follows the deck
            if s1 - s0 < .01:
                continue
            u, v = ln.interpolate(s0), ln.interpolate(s1); q = [(u.x, -SKIRT, u.y), (v.x, -SKIRT, v.y), (v.x, F.plaza_level(v.x, v.y), v.y), (u.x, F.plaza_level(u.x, u.y), u.y)]
            if np.dot(newell(np.array(q)), ((u.x + v.x) / 2 - c[0], 0, (u.y + v.y) / 2 - c[1])) < 0:
                q = q[::-1]
            m.poly('wall', q)
        open_sides.append((a, b))
    was_open = False
    for a, b in open_sides:                    # none along the back: the gravel bay runs in to the stair (00891: the rail stops at the corner post)
        if min(a[1], b[1]) > 12 and abs(a[0] - b[0]) > 60:
            was_open = True; continue
        bollards(m, a, b, c, ylev=F.plaza_level, first=was_open); was_open = False
    return P


BOLLARD_H, BOLLARD_R = 4.4, 0.8     # round staff bollards with domed tops: five in 00025 measure 4.7 with ~0.3 of blur
LAMP_S = 4.4 / 3.2                  # the cluster lamp was read against the bollard, so it grows with it (crown 12 ft up)
LAMP_EVERY = 2                      # a cluster lamp on every second bollard, as on the Esplanade (2026-12-23)
_count = [0]


def bollards(m, a, b, c, every=22.0, inset=1.2, ylev=None, lamp_every=LAMP_EVERY, counter=_count, lod=0, first=False):
    """Round staff posts with domed tops and two pipe rails (00891), set in from the deck edge; every
    lamp_every-th carries a cluster lamp. ylev(x, z) gives the deck level (default 0, the plaza)."""
    ylev = ylev or (lambda x, z: 0.0)
    a, b = np.array(a), np.array(b)
    L = np.linalg.norm(b - a)
    if L < 4:
        return
    d = (b - a) / L
    n = np.array([-d[1], d[0]])
    if np.dot(n, np.array(c) - (a + b) / 2) < 0:
        n = -n
    k = max(1, round(L / every))
    pts = [a + d * L * i / k + n * inset for i in range(k + 1)]
    ys = [ylev(*p) for p in pts]
    for i, (p, y0) in enumerate(zip(pts, ys)):
        if i == 0 and counter[0] > 0 and not first:
            continue                                   # shared with the previous side's last post
        sg, rg = (12, 6) if lod == 0 else (8, 4)
        m.cyl('rail', (p[0], y0, p[1]), (p[0], y0 + BOLLARD_H - 0.4, p[1]), BOLLARD_R, seg=sg, cap=None)
        sphere(m, 'rail', (p[0], y0 + BOLLARD_H - 0.4, p[1]), BOLLARD_R * .98, seg=sg, rings=rg)
        if counter[0] % lamp_every == 1:
            cluster_lamp(m, p[0], p[1], y0=y0 + BOLLARD_H, s=LAMP_S, rot=math.degrees(math.atan2(d[1], d[0])), lod=lod)
        counter[0] += 1
    for p, q, yp, yq in zip(pts, pts[1:], ys, ys[1:]):
        for y in (1.8, 3.4):
            m.cyl('rail', (p[0], yp + y, p[1]), (q[0], yq + y, q[1]), 0.07, seg=5 if lod == 0 else 4, cap=None)


# ---------------------------------------------------------------- the Esplanade
# Centreline (EPSG:2913 ft) and levels, from data/model_structures.csv and notes/building_layer.md (Sanborn sheets 1
# and 2, traced edge to edge 2026-11-03), carried to the ends of the author's trace:
#   west leg   American Inn front -> Trail head (the Bridge of Nations' base): read on sheet 2 (7634594/690810,
#              7634945/690903, 7635347/690983), water both sides, 21 at the Inn rising to the Trail's 30;
#   bay arm    the bridge base along the Bismarck Cafe, the chamfer, the straight arm along the 'Rears of all
#              buildings', the south leg: 30 along the Trail's head, a stair down to 21 beside the beer garden (the
#              Trail's lake-side landings are at 21 too), then 21 into the plaza;
#   shore leg  the plaza east along the shore toward the Hungarian Rest. (sheet 1 'ESPLANADE'): on fill, 21.
ESP_LINE = [(7634030, 690708), (7634594, 690810), (7634945, 690903), (7635347, 690983), (7635463.1, 691013.5),
            (7635614.7, 691035.4), (7635713.8, 691055.0), (7635811.1, 690986.2), (7635848.7, 690616.3),
            (7635957.8, 690630.5), (7636047.0, 690642.2), (7636168.0, 690658.0), (7636261, 690600),
            (7636352.2, 690706.9), (7636478.6, 690719.8), (7636660.2, 690870.4), (7636726, 690954)]
BRIDGE_BASE = 4      # index of the Bridge of Nations' base in ESP_LINE
WEST_RAMP = (200.0, 110.0)   # the west leg's ramp runs from 200 to 110 ft before the bridge base (assumed: the
                             # bay arm's 110 ft at 30 + 90 ft ramp, mirrored)
LAKE = 18.0          # the 1905 lake surface (Sanborn)
PILE_FOOT = 14.0     # piles drawn down to here (below the water in the viewers)
ESP_EVERY, ESP_LAMP_EVERY = 20.5, 2      # bollards 20-21 ft apart, a cluster lamp on every 2nd (Kiser x2, A2004-002.2269; 2026-12-23)
_esp_count = [0]
ENDS = [(-1817, -1371), (543, -45)]   # the trace's two ends (local ft): Boat Landing 83 and the Hungarian Rest. side


STAIR_V = (-203.0, -235.0)           # the bay arm's stair, in the Trail's frame (trail-model/scripts: CROSS and ARM)
TRAIL_O, TRAIL_B = (7635496.5, 690534.0), math.radians(168.73)
CAFE = ((-464, -444), (-204, -50))     # Trail frame: the Bismarck Cafe and its garden arcade open straight onto the planks, no rail (UO PH037 b228 00134)
LANDINGS = [((-57, -3), (-378, -370)), ((-1, 17), (-398, -368))]     # Trail frame: the Cairo landing; the hut on the corner


def trail(u, v):
    """Trail frame (trail-model/scripts/frame.py) -> this model's local x, z."""
    return F.to_local(TRAIL_O[0] + u * math.sin(TRAIL_B) + v * math.sin(TRAIL_B + math.pi / 2),
                      TRAIL_O[1] + u * math.cos(TRAIL_B) + v * math.cos(TRAIL_B + math.pi / 2))


def trail_box(us, vs):
    return Polygon([trail(us[0], vs[0]), trail(us[1], vs[0]), trail(us[1], vs[1]), trail(us[0], vs[1])])


class Line:
    def __init__(self):
        self.pts = np.array([F.to_local(*p) for p in ESP_LINE])
        seg = np.linalg.norm(np.diff(self.pts, axis=0), axis=1)
        self.st = np.concatenate([[0], np.cumsum(seg)])
        self.geom = LineString(self.pts)
        sb = self.st[BRIDGE_BASE]
        s_ramp0, s_ramp1 = (self.geom.project(Point(*trail(-470, v))) for v in STAIR_V)      # the bay arm's stair
        self.prof = [(0.0, GRADE), (sb - WEST_RAMP[0], GRADE), (sb - WEST_RAMP[1], 30.0), (s_ramp0, 30.0),
                     (s_ramp1, GRADE), (self.st[-1], GRADE)]
        self.plaza_s = self.geom.project(Point(BAND_C))
        self.ramps = [(sb - WEST_RAMP[0], sb - WEST_RAMP[1]), (s_ramp0, s_ramp1)]

    def station(self, x, z):
        return self.geom.project(Point(x, z))

    def level(self, x, z):
        """Deck level above the plaza (ft), from the station along the centreline."""
        s = self.station(x, z)
        ss, yy = zip(*self.prof)
        return float(np.interp(s, ss, yy)) - GRADE

    def on_fill(self, x, z):
        return self.station(x, z) > self.plaza_s + 40          # the shore leg east of the plaza


def esplanade(m):
    """The Esplanade: the author's trace outside the plaza, planked, at the Sanborn levels. On piles over the water
    on the west leg and the bay arm, with a fascia; on fill along the shore leg, with staff walls. Bollards, pipe
    rails and cluster lamps along its open edges (00891 on the plaza, 00052 at the American Inn), gaps where the
    Bridge of Nations and the Trail meet it."""
    L = Line()
    E = trace().difference(sbox(*PLAZA_BOX))
    parts = list(E.geoms) if E.geom_type == 'MultiPolygon' else [E]
    parts = [g for g in parts if g.area > 200]
    mouths = []                                       # where the bridge and the Trail meet the Esplanade
    meta, fid, geom, f = read(ROOT.parent / 'qgis' / 'expo-model.gpkg', layer='sanborn_structures', return_fids=True)
    for k in range(len(fid)):
        if fid[k] in (43, 45):
            g = from_wkb(geom[k])
            mouths.append(Polygon([F.to_local(*c) for c in (g.geoms[0] if g.geom_type == 'MultiPolygon' else g).exterior.coords]).buffer(6))
    mouth = mouths[0].union(mouths[1]) if len(mouths) == 2 else None
    mouth = unary_union([*([mouth] if mouth else []), *[trail_box(*b) for b in LANDINGS]])
    stair = trail_box((-500, -440), STAIR_V)
    n = 15                                            # 9 ft in 15 risers over 32 ft
    for i in range(n):
        v0, v1 = (STAIR_V[0] + (STAIR_V[1] - STAIR_V[0]) * k / n for k in (i, i + 1))
        y = 30.0 - GRADE - 9.0 * (i + 1) / n
        for g in getattr(E.intersection(trail_box((-500, -440), (v0, v1))), 'geoms', None) or [E.intersection(trail_box((-500, -440), (v0, v1)))]:
            if g.is_empty or g.geom_type != 'Polygon':
                continue
            flat(m, 'planks', g, y)
            a, b = [np.array(c) for c in sorted(g.exterior.coords[:-1], key=lambda c: Point(c).distance(LineString([trail(-500, v0), trail(-440, v0)])))[:2]]
            q = [(a[0], y, a[1]), (b[0], y, b[1]), (b[0], y + 9.0 / n, b[1]), (a[0], y + 9.0 / n, a[1])]
            down = np.array(trail(-470, v1)) - np.array(trail(-470, v0))
            if np.dot(newell(np.array(q)), (down[0], 0, down[1])) < 0:
                q = q[::-1]
            m.poly('fascia', q)
    plaza_edge = sbox(*PLAZA_BOX).exterior.buffer(0.5)
    # the inlet behind the shore leg, and the Hungarian Rest.'s gangway across it (hungarian-model)
    sys.path.insert(0, str(ROOT.parent / 'scripts'))
    from terrain_cuts import water_rings
    wet = unary_union([Polygon([F.to_local(*p) for p in r]).buffer(9.0) for r in water_rings()])
    h = json.load(open(ROOT.parent / 'hungarian-model' / 'out' / 'placement.json'))
    t = math.radians(h['rotation_ccw_deg'])
    hw = lambda u, v: F.to_local(h['origin_e'] + u * math.cos(t) + v * math.sin(t), h['origin_n'] + u * math.sin(t) - v * math.cos(t))
    gang = Polygon([hw(48.9, 40), hw(71.2, 40), hw(71.2, 90), hw(48.9, 90)])
    tris = 0
    for P in parts:
        P = orient(P, 1.0)
        D = orient(unary_union([P.difference(stair), P.intersection(stair)]), 1.0).segmentize(6.0)     # points where the stair meets the edges
        # deck: a fine triangulation so the ramps follow the centreline levels
        pts = list(D.exterior.coords)[:-1]
        for t in [t for g in getattr(D.difference(stair), 'geoms', [D.difference(stair)]) for t in constrained_delaunay_triangles(g).geoms]:
            q = [np.array((x, L.level(x, z), z)) for x, z in list(t.exterior.coords)[:3]]
            if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
                q[1], q[2] = q[2], q[1]
            m.add('planks', q, [(0, 1, 0)] * 3, [0, 1, 2])
        c = (P.centroid.x, P.centroid.y)
        ring = pts
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if LineString([a, b]).within(plaza_edge):
                continue
            ya, yb = L.level(*a), L.level(*b)
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            fill = L.on_fill(*mid)
            foot = -SKIRT if fill else -1.0                # staff wall on the fill, a fascia board on piles
            faced = not fill and b[0] < a[0] and max(ya, yb) < .05 and L.station(*mid) < L.ramps[0][0]
            if faced:                                      # the lagoon side of the west leg: faced down to the water (JWpic-000168, b216 00930)
                foot = FC.ESP_FACE
            A, B = np.array([a[0], ya, a[1]]), np.array([b[0], yb, b[1]])
            q = [A + (0, foot, 0), B + (0, foot, 0), B, A]
            n = np.array([b[1] - a[1], 0, -(b[0] - a[0])])     # outward: the ring is counter-clockwise
            if np.dot(newell(np.array(q)), n) < 0:
                q = q[::-1]
            m.poly('wall' if fill or faced else 'fascia', q)
        # piles under the pile-built parts: rows along both edges every 10 ft, and a middle row
        for a, b in zip(ring, ring[1:] + ring[:1]):
            mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if L.on_fill(*mid) or LineString([a, b]).within(plaza_edge):
                continue
            ya = L.level(*a)
            y_foot = PILE_FOOT - GRADE
            if ya - 1.0 > y_foot:
                m.cyl('pile', (a[0], ya - 1.0, a[1]), (a[0], y_foot, a[1]), 0.5, seg=6, cap=None)
        # bollards along the open edges of the original trace (not the segmentized one). The ring is wound
        # counter-clockwise, so the inside of every edge is on its left.
        ring0 = list(orient(P, 1.0).exterior.coords)
        for a, b in zip(ring0[:-1], ring0[1:]):
            seg = LineString([a, b])
            if seg.length < 4 or seg.within(plaza_edge):
                continue
            if any(Point(a).distance(Point(e)) < 60 and Point(b).distance(Point(e)) < 60 for e in ENDS):
                continue                                # the trace's ends: the walk carries on
            d = np.array(b) - np.array(a)
            inward = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            mid = seg.interpolate(0.5, normalized=True)
            pieces = seg.difference(mouth) if mouth is not None else seg
            if L.on_fill(mid.x, mid.y) and inward[1] < 0:
                pieces = seg.intersection(wet).difference(gang)   # the landward edge: railed along the inlet only (bb000403)
            was, whole = _esp_count[0], pieces; pieces = pieces.difference(trail_box(*CAFE)).difference(FC.front())
            for piece in (pieces.geoms if hasattr(pieces, 'geoms') else [pieces]):
                if piece.is_empty or piece.length < 4:
                    continue
                cs = list(piece.coords)
                pm = (np.array(cs[0]) + np.array(cs[-1])) / 2 + inward * 5
                bollards(m, cs[0], cs[-1], tuple(pm), every=ESP_EVERY, ylev=L.level, lamp_every=ESP_LAMP_EVERY,
                         counter=_esp_count, lod=1)
            if whole.length - pieces.length > 1:              # keep the lamps beyond the gap where they were
                _esp_count[0] = was + sum(max(1, round(q.length / ESP_EVERY)) for q in getattr(whole, 'geoms', [whole]) if q.length >= 4)
    return E, L


# ---------------------------------------------------------------- the band stand
def bandstand(m):
    cx, cz = BAND_C; B = BAND_Y; R = 1 / math.cos(math.pi / 8) / 2; ang = [math.radians(22.5 + 45 * k) for k in range(8)]
    at = lambda af, k: (cx + af * R * math.cos(ang[k % 8]), cz + af * R * math.sin(ang[k % 8]))      # noqa: E731
    # podium: a plinth down into the sloping deck, the panelled body, a cornice; three diamonds a side
    oct_prism(m, 'wall', cx, cz, POD_AF + 0.7, B - 1.6, B + 0.5)
    oct_prism(m, 'wall', cx, cz, POD_AF, B + 0.5, B + POD_H - 0.6)
    oct_prism(m, 'wall', cx, cz, POD_AF + 1.0, B + POD_H - 0.6, B + POD_H, top='deck', bottom=True)
    for k in range(8):
        a, b = np.array(at(POD_AF, k)), np.array(at(POD_AF, k + 1)); d = (b - a) / np.linalg.norm(b - a); o = (a + b) / 2 - (cx, cz); o /= np.linalg.norm(o)
        for t in (1 / 4, 1 / 2, 3 / 4):
            if k == 5:
                continue                                             # the steps' side
            c = a + (b - a) * t + o * 0.06; y = B + POD_H * .48; h = .55 if t == .5 else .42
            q = [(*(c - d * h * 1.25),), (*c,), (*(c + d * h * 1.25),), (*c,)]; q = [(p[0], y + v, p[1]) for p, v in zip(q, (0, -h, 0, h))]
            m.poly('roof', q if np.dot(newell(np.array(q)), (o[0], 0, o[1])) > 0 else q[::-1])
    # the steps on the lake side between solid cheek walls (bb000403)
    w, n, tread = 5.0, 9, 1.05; zf = cz - POD_AF / 2; lo = B - .9
    for i in range(n):
        m.box('wall', cx - w, cx + w, lo - 1, lo + (B + POD_H - lo) * (i + 1) / n, zf - (n - i) * tread, zf + .4)
    for x in (cx - w - 1, cx + w):
        m.box('wall', x, x + 1, lo - 1, B + POD_H, zf - 5.0, zf + .4); m.box('wall', x, x + 1, lo - 1, B + POD_H * .5, zf - n * tread - .3, zf - 5.0)
    # columns at the corners, the pierced railing between them (00891: a ring and curved braces in square panels)
    y0 = B + POD_H; top = B + COL_TOP
    for k in range(8):
        x, z = at(COL_AF, k); m.box('staff', x - 1.4, x + 1.4, y0, y0 + .7, z - 1.4, z + 1.4)
        m.cyl('staff', (x, y0 + .7, z), (x, top - 1.1, z), COL_R, seg=14, cap=None); m.cyl('staff', (x, top - 1.1, z), (x, top - .7, z), COL_R + .2, seg=14, cap='staff'); m.box('staff', x - 1.35, x + 1.35, top - .7, top, z - 1.35, z + 1.35)
        if k == 5:
            continue                                                 # open to the steps
        a, b = np.array(at(COL_AF, k)), np.array(at(COL_AF, k + 1)); L = np.linalg.norm(b - a); d = (b - a) / L; a = a + d * 1.4; L -= 2.8; pn = 4; P = lambda u, v: (a[0] + d[0] * u, y0 + v, a[1] + d[1] * u)      # noqa: E731,B023
        for v in (.35, 3.0):
            m.cyl('rail', P(0, v), P(L, v), .2, seg=6, cap=None)
        for j in range(pn + 1):
            m.cyl('rail', P(L * j / pn, 0), P(L * j / pn, 3.1), .16, seg=6, cap='rail')
        for j in range(pn):
            c, hw = L * (j + .5) / pn, L / pn / 2
            for r, cu, a0, a1 in ((.72, c, 0, 360), (.95, c - hw, -90, 90), (.95, c + hw, 90, 270)):
                pt = [P(cu + r * math.cos(math.radians(t)), 1.68 + r * math.sin(math.radians(t))) for t in np.linspace(a0, a1, 13 if a1 - a0 > 200 else 8)]
                for p, q in zip(pt, pt[1:]):
                    m.cyl('rail', p, q, .17, seg=4, cap=None)
    # architrave, flat soffit, the wide eave with its standing seams, the attic
    oct_prism(m, 'staff', cx, cz, COL_AF + 2.4, top, top + .8, bottom=True)
    oct_prism(m, 'staff', cx, cz, EAVE_AF, B + EAVE_Y - 1.0, B + EAVE_Y - .1, bottom=True)
    e0, e1 = (EAVE_AF, B + EAVE_Y - .1), (ATTIC_AF - .8, B + 26.8); oct_loft(m, 'roof', cx, cz, [e0, e1])
    for k in range(8):
        for j in range(1, 9):                                        # seams square to the eave, as in 00891, and the hips
            f = j / 9; o0, o1 = np.array(at(e0[0], k)), np.array(at(e0[0], k + 1)); i0, i1 = np.array(at(e1[0], k)), np.array(at(e1[0], k + 1)); p = o0 + (o1 - o0) * f
            d = (o1 - o0) / np.linalg.norm(o1 - o0); inn = (i0 + i1) / 2 - (o0 + o1) / 2; s_ = (p - (o0 + o1) / 2) @ d; hw = np.linalg.norm(i1 - i0) / 2; g = 1.0 if abs(s_) <= hw else (np.linalg.norm(o1 - o0) / 2 - abs(s_)) / (np.linalg.norm(o1 - o0) / 2 - hw)
            q = p + inn * g; m.cyl('roof', (p[0], e0[1] + .1, p[1]), (q[0], e0[1] + (e1[1] - e0[1]) * g + .1, q[1]), .14, seg=4, cap='roof')
        p, q = at(e0[0], k), at(e1[0], k); m.cyl('roof', (p[0], e0[1] + .08, p[1]), (q[0], e1[1] + .08, q[1]), .2, seg=5, cap='roof')
    oct_prism(m, 'staff', cx, cz, ATTIC_AF - .9, B + 26.0, B + ATTIC_Y - .6)
    oct_prism(m, 'staff', cx, cz, ATTIC_AF, B + ATTIC_Y - .6, B + ATTIC_Y, bottom=True)
    # the dome: dark, half an ellipse, white ribs to a ring of scrolls; an urn and a flagpole at every corner (eight in 00891)
    prof = [(DOME_AF * math.cos(t), B + ATTIC_Y + (DOME_Y - ATTIC_Y) * math.sin(t)) for t in np.linspace(0, math.pi / 2, 13)]
    oct_loft(m, 'roof', cx, cz, prof)
    for k in range(8):
        pts = [(*at(af * 1.01, k), y + .1) for af, y in prof[:-1]]
        for p, q in zip(pts, pts[1:]):
            m.cyl('staff', (p[0], p[2], p[1]), (q[0], q[2], q[1]), .48, seg=6, cap=None)
        x, z = at(5.4, k); sphere(m, 'staff', (x, B + DOME_Y + .45, z), .95, seg=8, rings=5)              # the scrolls round the crown
        x, z = at(ATTIC_AF - .6, k); y = B + ATTIC_Y
        for v0, v1, r in ((0, .5, .55), (.5, 1.9, .85), (1.9, 2.3, 1.35), (2.3, 3.0, .7), (3.0, 3.6, .4)):
            m.cyl('staff', (x, y + v0, z), (x, y + v1, z), r, seg=10, cap='staff')
        m.cyl('pole', (x, y + 3.6, z), (x, B + FLAGS_Y - .3, z), .13, seg=6, cap=None); sphere(m, 'pole', (x, B + FLAGS_Y, z), .32, seg=8, rings=5); flag(m, x, z, B + FLAGS_Y - 1, 5.0)
    y = B + DOME_Y - .3
    for v0, v1, r in ((0, 1.6, 1.9), (1.6, 4.6, 1.15), (4.6, 5.8, 1.6), (5.8, 6.7, .85), (6.7, 7.4, 1.2), (7.4, FINIAL_Y - DOME_Y + .3, .5)):      # the finial
        m.cyl('staff', (cx, y + v0, cz), (cx, y + v1, cz), r, seg=12, cap='staff')
    m.cyl('pole', (cx, B + FINIAL_Y, cz), (cx, B + POLE_Y - .4, cz), .2, seg=6, cap=None); sphere(m, 'pole', (cx, B + POLE_Y, cz), .42, seg=8, rings=5); flag(m, cx, cz, B + POLE_Y - 1, 7.5)


def flag(m, x, z, top, length):
    """A flag hanging off the pole, its fly toward the lake (-Z), slightly drooped."""
    h = length * 0.55
    q = [(x, top - 0.3, z), (x, top - 0.3 - h, z), (x + 0.15, top - 0.6 - h, z - length),
         (x + 0.15, top - 0.6, z - length)]
    m.poly('flag', q, two_sided=True)


# ---------------------------------------------------------------- the ticket office
OFFICE = [(7.4, -106.0), (3.1, -97.7), (-5.0, -101.6), (-0.8, -109.8)]   # Sanborn f138 'Office', 84 sq ft
OFFICE_FRONT = 1     # the edge from corner 1 to 2 faces the bandstand (00891)


def obox(m, mat, c, u, v, u0, u1, v0, v1, y0, y1):
    """A box in the office's frame: c the origin, u along the front, v out of the front (unit 2D vectors)."""
    P = lambda a, b, y: np.array([c[0] + u[0] * a + v[0] * b, y, c[1] + u[1] * a + v[1] * b])
    ctr = P((u0 + u1) / 2, (v0 + v1) / 2, (y0 + y1) / 2)
    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    faces = [[P(a, b, y0) for a, b in corners], [P(a, b, y1) for a, b in corners]]
    for (a0, b0), (a1, b1) in zip(corners, corners[1:] + corners[:1]):
        faces.append([P(a0, b0, y0), P(a1, b1, y0), P(a1, b1, y1), P(a0, b0, y1)])
    for q in faces:
        q = np.array(q)
        if np.dot(newell(q), q.mean(axis=0) - ctr) < 0:
            q = q[::-1]
        m.poly(mat, list(q))


def lettering(m, c, u, v, vface, u0, u1, y0, y1, n, gaps=()):
    """A line of n letters as dark blocks on a signboard face (no real text in a flat-colour model)."""
    w = (u1 - u0) / n
    for k in range(n):
        if k in gaps:
            continue
        a = u0 + k * w
        obox(m, 'ink', c, u, v, a + 0.22 * w, a + 0.78 * w, vface, vface + 0.03, y0, y1)


def ticket_office(m):
    """The launch ticket office at the plaza's lake end (Sanborn f138 'Office', 9 x 9.3 ft), as the author's crop of
    00891 shows it. A white board booth with:
    - a dark ticket window in the middle, between two fare boards (gondolas 50c / row boats; electric launch 25c /
      electric ferry 10c);
    - a cornice with a low hipped roof;
    - 'TICKET OFFICE / LAUNCHES, GONDOLAS & ROW BOATS' on a board along the cornice;
    - urn lanterns hanging at the front corners and a small lamp over the window.
    Assumed: the heights (read against the people) and plain sides and back. The striped awnings either side
    belong to the landing sheds, not to this."""
    q = [np.array(p) for p in OFFICE]
    a, b = q[OFFICE_FRONT], q[(OFFICE_FRONT + 1) % 4]
    c = np.mean(q, axis=0)
    u = (b - a) / np.linalg.norm(b - a)
    v = np.array([-u[1], u[0]])
    if np.dot(v, (a + b) / 2 - c) < 0:
        v = -v
    W = np.linalg.norm(b - a) / 2                                                   # half the front
    D = np.linalg.norm(q[OFFICE_FRONT] - q[OFFICE_FRONT - 1]) / 2                   # half the depth
    H, CORN = 8.6, 0.7                                                              # wall top, cornice depth
    obox(m, 'wall', c, u, v, -W, W, -D, D, 0.0, H)
    obox(m, 'wall', c, u, v, -W - 0.15, W + 0.15, -D - 0.15, D + 0.15, 0.0, 0.5)     # base board
    # the front: window, counter, fare boards
    obox(m, 'ink', c, u, v, -1.5, 1.5, D, D + 0.03, 3.4, 7.6)
    obox(m, 'wall', c, u, v, -1.7, 1.7, D, D + 0.6, 3.25, 3.4)
    for s in (-1, 1):
        u0, u1 = sorted((s * 1.9, s * (W - 0.4)))
        obox(m, 'sign', c, u, v, u0, u1, D, D + 0.05, 4.2, 7.4)
        for i, (y, n) in enumerate(((6.8, 8), (6.2, 6), (5.4, 6), (4.7, 6))):
            lettering(m, c, u, v, D + 0.05, u0 + 0.2, u1 - 0.2, y, y + (0.45 if i != 1 else 0.3), n)
    # cornice and the low hipped roof
    O = 1.3
    obox(m, 'wall', c, u, v, -W - O, W + O, -D - O, D + O, H, H + CORN)
    P = lambda aa, bb, y: np.array([c[0] + u[0] * aa + v[0] * bb, y, c[1] + u[1] * aa + v[1] * bb])
    lo = [P(-W - O, -D - O, H + CORN), P(W + O, -D - O, H + CORN), P(W + O, D + O, H + CORN), P(-W - O, D + O, H + CORN)]
    hi = [P(-W + 1.5, -D + 1.5, H + CORN + 1.2), P(W - 1.5, -D + 1.5, H + CORN + 1.2),
          P(W - 1.5, D - 1.5, H + CORN + 1.2), P(-W + 1.5, D - 1.5, H + CORN + 1.2)]
    top = np.mean(hi, axis=0)
    for k in range(4):
        f = np.array([lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k]])
        if np.dot(newell(f), f.mean(axis=0) - top + np.array([0, 2.0, 0])) < 0:
            f = f[::-1]
        m.poly('roof', list(f))
    m.poly('roof', hi if newell(np.array(hi))[1] > 0 else hi[::-1])
    # the sign along the cornice's front
    SW, SY0, SY1, SV = W + 0.9, H + CORN - 0.2, H + CORN + 3.0, D + O - 0.4
    obox(m, 'ink', c, u, v, -SW, SW, SV - 0.3, SV, SY0, SY1)
    obox(m, 'sign', c, u, v, -SW + 0.15, SW - 0.15, SV, SV + 0.04, SY0 + 0.15, SY1 - 0.15)
    lettering(m, c, u, v, SV + 0.04, -SW + 0.6, SW - 0.6, SY0 + 1.6, SY1 - 0.5, 13, gaps=(6,))
    lettering(m, c, u, v, SV + 0.04, -SW + 0.5, SW - 0.5, SY0 + 0.55, SY0 + 1.05, 30, gaps=(8, 9, 18, 19, 23))
    # lanterns
    for s in (-1, 1):
        x, y, z = P(s * (W + 0.5), D + 0.6, 0)
        m.cyl('lamp', (x, H, z), (x, H - 0.6, z), 0.04, seg=5, cap=None)
        m.cyl('lamp', (x, H - 0.6, z), (x, H - 0.75, z), 0.22, seg=8, cap='lamp')
        sphere(m, 'globe', (x, H - 1.15, z), 0.4, seg=10, rings=6)
        m.cyl('globe', (x, H - 1.75, z), (x, H - 1.45, z), 0.2, seg=8, cap='globe')
    x, y, z = P(0, D + 0.4, 0)
    m.cyl('lamp', (x, H, z), (x, H - 0.4, z), 0.03, seg=5, cap=None)
    sphere(m, 'globe', (x, H - 0.55, z), 0.18, seg=8, rings=5)


# ---------------------------------------------------------------- build
def build():
    m = Mesh(MATS)
    P = plaza(m)
    bandstand(m)
    ticket_office(m)
    E, L = esplanade(m)
    FC.build(m, bollards)
    ST.build_stairway(m, lambda mm, x, z, y: spray_lamp(mm, x, z, y0=y, lod=1))
    import hillside
    hillside.ribbons(m, 'ground_walk')                     # the hillside walks (draft) and Gray Boulevard
    import terraces
    terraces.build(m)                                      # turf terraces, benches, lamps, trees, beds
    return m, P, E


def plaza_grading(P):
    """The fill under the plaza's deck, 0.5 ft below it: profiles along z, in strips where the deck falls away to the east."""
    out = []; xs = [-200., *np.linspace(*F.PLAZA_X, 6), 200.]; W = lambda c: [[round(v, 2) for v in F.to_world(x, z)] for x, z in c]      # noqa: E731
    for x0, x1 in zip(xs, xs[1:]):
        g = P.intersection(sbox(x0, -200, x1, 200))
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'Polygon' and q.area > 1:
                out.append({'ring': W(list(q.exterior.coords)[:-1]), 'axis': W([(0, -120), (0, 60)]), 'profile': [[z + 120, round(GRADE + F.plaza_level(min(x1, 200) if x1 < 200 else 90., z) - .5, 2) if x0 >= F.PLAZA_X[0] else round(GRADE + F.plaza_level(0, z) - .5, 2)] for z in (-120., *F.PLAZA_Z[:3], 60.)],
                            'feather_ft': 5, 'what': 'the fill under the bandstand plaza'})
    return out


# ---------------------------------------------------------------- the hillside
def grading():
    """profile_polygons_2913 for terrain_cuts: the stair corridor graded to the stair's walking surface (a little
    below it, so the walls and steps draw over it), Gray Boulevard at 40, the cross road at 49 and Lake View
    Terrace at 85.5 across the slope. Model frame rectangles, written in EPSG:2913."""
    W = lambda pts: [[round(v, 2) for v in F.to_world(x, z)] for x, z in pts]
    rect = lambda x0, x1, z0, z1: W([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    flat = lambda x0, x1, z0, z1, y: {'ring': rect(x0, x1, z0, z1), 'axis': W([(0, z0), (0, z1)]),
                                      'profile': [[0.0, y], [z1 - z0, y]], 'what': None}
    prof = ST.stair_profile()
    z0, z1 = prof[0][0], prof[-1][0]
    import hillside
    out = hillside.grading() + [
           dict(flat(-150, 150, 528.0, 558.0, ST.Y_TERR), feather_ft=5,
                what='Lake View Terrace (the court, 85.5) from the stair head to the gardens\' apron'),
           *__import__('surfaces').grading(),
           {'ring': rect(-15, 15, 222.0, z1), 'axis': W([(0, z0), (0, z1)]), 'feather_ft': 6,
            'profile': [[round(z - z0, 2), round(y - 0.5, 2)] for z, y in prof], 'what': "the stair's upper half: the hillside's own shelves meet it"},
           {'ring': rect(-46, 46, z0, 222.0), 'axis': W([(0, z0), (0, z1)]),
            'profile': [[round(z - z0, 2), round(y - 0.5, 2)] for z, y in prof],
            'what': "the stair corridor: the stair's walking surface less 0.5 ft"},
           *[{'ring': rect(-12.5, 12.5, a, b), 'axis': W([(0, z0), (0, z1)]), 'feather_ft': 1.5, 'profile': [[round(z - z0, 2), round(y - 2.0, 2)] for z, y in prof],
              'what': "under the stair's own treads, clear of them"} for a, b in ((ST.Z_L0 + 3, ST.Z_L1 - 3), (ST.Z_U0 + 3, 257.0), (301.0, ST.Z_HEAD - 3))]]
    road = hillside.road_over()
    fl = __import__('surfaces')._flights().buffer(-.4)      # under the twin flights and the viewpoint, so no turf shows through the treads
    under = {'ring': W(list(fl.exterior.coords)[:-1]), 'axis': W([(0, 0), (0, 600)]), 'profile': [[0.0, ST.Y_CT - 1.2], [600.0, ST.Y_CT - 1.2]], 'feather_ft': .5, 'what': 'under the twin flights'}
    return out + [road, under]


def ground_mesh(m, x0=-340, x1=560, z0=-60, z1=600, step=5.0):
    """The graded 1905 ground round the stair for the review page, as 'ground' (both fair viewers drop it: their
    terrain is graded by terrain_cuts from the same placement)."""
    import cv2
    sys.path.insert(0, str(ROOT.parent / 'scripts'))
    from terrain_cuts import apply_cuts
    dem = cv2.imread(str(ROOT.parent / 'qgis' / 'terrain' / 'combined_dem.tif'), cv2.IMREAD_UNCHANGED).astype(np.float32)
    t = [float(v) for v in (ROOT.parent / 'qgis' / 'terrain' / 'combined_dem.tfw').read_text().split()]
    cell, ex0, ny0 = t[0], t[4] - t[0] / 2, t[5] - t[3] / 2
    corners = [F.to_world(x, z) for x in (x0, x1) for z in (z0, z1)]
    e_a, e_b = min(c[0] for c in corners) - 80, max(c[0] for c in corners) + 80
    n_a, n_b = min(c[1] for c in corners) - 80, max(c[1] for c in corners) + 80
    c0, c1 = int((e_a - ex0) / cell), int((e_b - ex0) / cell)
    r0, r1 = int((ny0 - n_b) / cell), int((ny0 - n_a) / cell)
    g = dem[r0:r1, c0:c1].copy()
    apply_cuts(g, ex0 + c0 * cell, ny0 - r0 * cell, cell, spacing=step)
    xs, zs = np.arange(x0, x1 + 0.1, step), np.arange(z0, z1 + 0.1, step)
    Y = np.zeros((len(zs), len(xs)))
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            e, n = F.to_world(x, z)
            Y[i, j] = g[int((ny0 - r0 * cell - n) / cell), int((e - ex0 - c0 * cell) / cell)]
    gz, gx = np.gradient(Y, step); N = np.dstack([-gx, np.ones_like(Y), -gz]); N /= np.linalg.norm(N, axis=2, keepdims=True)
    XX, ZZ = np.meshgrid(xs, zs); k = np.arange(Y.size).reshape(Y.shape)
    a, b, c, d = (q.ravel() for q in (k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1])); y = Y.ravel()
    wet = np.max([y[a], y[b], y[c], y[d]], axis=0) < LAKE - 0.5                # the lake
    m.add('ground', np.c_[XX.ravel(), y - GRADE, ZZ.ravel()], N.reshape(-1, 3), np.c_[a, c, b, a, d, c][~wet].ravel())


if __name__ == '__main__':
    out = ROOT / 'out'
    out.mkdir(exist_ok=True)
    mesh, P, E = build()
    L = Line()
    fill_parts = [g for g in (E.geoms if E.geom_type == 'MultiPolygon' else [E])
                  if g.area > 200 and L.on_fill(g.centroid.x, g.centroid.y)]
    oe, on = F.ORIGIN
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'origin_e': oe, 'origin_n': on,
          'origin_note': "GLB origin = model (x 0, z 0) on the plaza deck: the bandstand's centre on the Sunken Gardens' axis",
          'rotation_ccw_deg': F.ROT,
          'glb_axes': 'GLB +X = model X (northeast), +Y up, +Z = model Z (southeast, up the Grand Stairway). Metres.',
          'how_to_place': 'easting/northing = origin + R(rotation_ccw) * (X_m/0.3048, -Z_m/0.3048) in ft; elevation = grade + Y',
          'grade_ft': GRADE,
          'grade_note': "the bandstand plaza's planked deck (Sanborn sheet 1, circled 21)",
          'grade_polygons_2913': [[[round(v, 2) for v in F.to_world(x, z)] for x, z in list(g.exterior.coords)[:-1]]
                                  for g in fill_parts],
          'grade_note2': "the Esplanade's shore leg (on fill, 21); the rest of the Esplanade is on piles; the plaza slopes (profile_polygons)",
          'grid_surfaces_2913': [__import__('slope1905').slope().surface()],
          'profile_polygons_2913': plaza_grading(P) + FC.grading() + grading(),
          'roads_2913': __import__('surfaces').roads(),
          'site_cut_2913': __import__('surfaces')._world(__import__('surfaces').bank())[0][:1],      # turf, not the gardens' gravel
          'replaced_walks_2913': [[list(F.to_world(*q)) for q in p] for p in __import__('loop_road').REPLACED],
          'gravel_on_fill_2913': __import__('surfaces')._world(__import__('surfaces').foot().difference(P.buffer(-1.))),
          'spot_surfaces_2913': __import__('terraces').lawn(lambda pts: [[round(v, 2) for v in F.to_world(x, z)] for x, z in pts]),
          'profile_note': 'the Grand Stairway hillside: the slope as one surface (grid_surfaces), Gray Boulevard along the author\'s trace, the walks '
                          '(DRAFT, scripts/hillside.py), the boulevard and cross road at the stair, Lake View Terrace, then the '
                          "stair corridor graded to the stair (terrain_cuts: later polygons win)"}
    json.dump(pl, open(out / 'placement.json', 'w'), indent=1)
    print('placement written')
    ground_mesh(mesh)
    tris, nbytes = write_glb(mesh, out / 'lakefront.glb', 0.0, 'Lakefront1905', 'lakefront-model/build_lakefront.py')
    print(f'lakefront.glb  {tris:,} triangles  {nbytes / 1e6:.1f} MB')

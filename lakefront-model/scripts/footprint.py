"""2D footprints of the Grand Stairway as built (stairway.py's own numbers), for matching the author's walk traces in
QGIS: qgis/lakefront_stair_footprint.gpkg (EPSG:2913), layers
  stair_parts  polygons: each flight, landing, the viewpoint, the sunken court, the forecourt walk, the boulevard
               and cross-road gravel, the terrace strip; fields name, kind, level_from_ft, level_to_ft, note
  stair_walls  lines: cheek walls, parapets, balustrades and outer walls
  lamps        points: the spray lamps
  grading      polygons: the levels the terrain is graded to (out/placement.json)
    python scripts/footprint.py
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from shapely import to_wkb
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
sys.path.insert(0, str(ROOT / 'scripts'))
import frame as F  # noqa: E402
import stairway as S  # noqa: E402

W = lambda g: __import__('shapely').ops.transform(lambda x, z, *a: F.to_world(x, z), g)


def parts():
    P, L = [], []                                  # (geom local, name, kind, y0, y1, note)
    add = lambda g, *a: P.append((g, *a))
    line = lambda pts, *a: L.append((LineString(pts), *a))
    add(sbox(-S.W_L / 2, S.Z_PLAZA, S.W_L / 2, S.Z_L0), 'forecourt walk', 'walk', S.Y_FORE0, S.Y_L0, 'gravel, rising from the plaza')
    add(sbox(-S.W_L / 2, S.Z_L0, S.W_L / 2, S.Z_L1), 'lower flight', 'flight', S.Y_L0, S.Y_BLVD, '26 steps, 12 in treads (00922 fit)')
    for s in (-1, 1):
        x = s * (S.W_L / 2 + S.T / 2)
        line([(x, S.Z_L0), (x, S.Z_L1)], 'lower flight cheek wall', 'cheek wall', S.Y_L0, S.Y_BLVD)
        pts = S.parapet(s)
        line(pts, 'parapet (boulevard edge)', 'parapet', S.Y_BLVD, S.Y_BLVD)
    add(sbox(-70, S.Z_L1, 70, S.Z_FOOT), 'boulevard paving at the stair', 'boulevard', S.Y_BLVD, S.Y_BLVD,
        'gravel box as modelled; Gray Blvd itself runs on the slant (Sanborn)')
    t = np.linspace(-math.pi / 2, math.pi / 2, 25)
    vp = Polygon(S.vp_arc(S.R_VP, 24))
    add(vp, 'viewpoint', 'viewpoint', S.Y_VIEW, S.Y_VIEW, 'shallow arc jutting from the upper level, balustraded rim')
    inner, outer = S.inner, S.outer
    us = np.linspace(0, 1, 17)
    flights = []
    for s in (-1, 1):
        ring = [(s * inner(u)[0], inner(u)[1]) for u in us] + [(s * outer(u)[0], outer(u)[1]) for u in us[::-1]]
        g = Polygon(ring).buffer(0)
        flights.append(g)
        add(g, f"twin flight {'NE' if s > 0 else 'SW'}", 'flight', S.Y_CT, S.Y_VIEW, '14 winders wrapping onto the upper level')
        line([(s * inner(u)[0], inner(u)[1]) for u in us], 'twin flight inner balustrade', 'balustrade', S.Y_CT, S.Y_VIEW)
        line([(s * (outer(u)[0] + 0.8), outer(u)[1]) for u in us], 'twin flight outer wall', 'wall', S.Y_CT, S.Y_VIEW)
    plinth = [(S.SF_IN0 * math.sin(a), S.Z_FOOT - 7.0 * math.cos(a) ** 2) for a in t]
    court = Polygon(plinth[::-1] + [(-S.SF_IN0, S.Z_VC), (S.SF_IN0, S.Z_VC)][::-1]).buffer(0).difference(vp)
    court = court.difference(unary_union(flights))
    add(court, 'sunken court', 'court', S.Y_CT, S.Y_CT, 'round the viewpoint, closed by the curved plinth')
    line(plinth, 'court plinth', 'plinth', S.Y_CT, S.Y_CT)
    add(sbox(-S.SF_OUT1, S.Z_VC, S.SF_OUT1, S.Z_U0), 'upper level behind the viewpoint', 'road', S.Y_VIEW, S.Y_VIEW, '')
    for j, (kind, z0, z1, y0, y1) in enumerate(S.layout()):
        g = sbox(-S.W_U / 2, z0, S.W_U / 2, z1)
        if j == S.J_CROSS: kind = 'road'
        name = {S.J_CROSS: 'the road crossing', S.J_FIRST: 'platform', S.J_ROUND: 'round landing', S.J_TOP: 'top landing'}.get(j, f'upper flight {j // 2 + 1}')
        if j == S.J_ROUND:
            zc, rb, rz = sum(S.BAY) / 2, 13.5, (S.BAY[1] - S.BAY[0]) / 2
            for s in (-1, 1):
                bay = Polygon([(s * (S.W_U / 2 + S.T + rb * math.sin(math.radians(a))), zc - rz * math.cos(math.radians(a))) for a in range(0, 181, 15)]
                              + [(s * S.W_U / 2, zc + rz), (s * S.W_U / 2, zc - rz)])
                g = g.union(bay.buffer(0))
        add(g, name, kind, y0, y1, '')
        for s in (-1, 1):
            x = s * (S.W_U / 2 + S.T / 2)
            line([(x, z0), (x, z1)], f'{name} cheek wall', 'cheek wall', y0, y1)
    add(sbox(-60, S.layout()[-1][2], 60, S.layout()[-1][2] + 20), 'Lake View Terrace strip', 'terrace', S.Y_TERR, S.Y_TERR, '')
    return P, L


def write():
    from pyogrio.raw import write as wr
    out = ROOT.parent / 'qgis' / 'lakefront_stair_footprint.gpkg'
    if out.exists():
        out.unlink()                               # this script's own output
    P, L = parts()

    def layer(items, name, gtype):
        geoms = [to_wkb(W(g)) for g, *_ in items]
        f = {'name': [i[1] for i in items], 'kind': [i[2] for i in items],
             'level_from_ft': [float(i[3]) for i in items], 'level_to_ft': [float(i[4]) for i in items],
             'note': [i[5] if len(i) > 5 else '' for i in items]}
        arr = [np.array(v, dtype=object) if isinstance(v[0], str) else np.array(v, float) for v in f.values()]
        wr(str(out), np.array(geoms, dtype=object), arr, list(f), layer=name, driver='GPKG', geometry_type=gtype,
           crs='EPSG:2913', append=out.exists())
    layer(P, 'stair_parts', 'MultiPolygon' if any(g.geom_type == 'MultiPolygon' for g, *_ in P) else 'Polygon')
    layer(L, 'stair_walls', 'LineString')
    lamps = []
    sys.path.insert(0, str(ROOT / 'scripts'))
    from mesh import Mesh
    spots = S.build_stairway(Mesh({k: None for k in ('step', 'wall', 'gravel')}), lambda *a: None)
    layer([(Point(x, z), 'spray lamp', 'lamp', y, y, '') for x, z, y in spots], 'lamps', 'Point')
    pl = json.load(open(ROOT / 'out' / 'placement.json'))
    G = []
    for p in pl.get('grade_polygons_2913', []):
        G.append((Polygon(p).buffer(0), 'the plaza and the Esplanade on fill', 'flat', pl['grade_ft'], pl['grade_ft'], ''))
    for p in pl['profile_polygons_2913']:
        prof = p['profile']
        G.append((Polygon(p['ring']), p.get('what') or 'graded', 'profile' if prof[0][1] != prof[-1][1] else 'flat',
                  prof[0][1], prof[-1][1], ''))
    geoms = [to_wkb(g) for g, *_ in G]                # already EPSG:2913
    f = {'name': [i[1] for i in G], 'kind': [i[2] for i in G], 'level_from_ft': [float(i[3]) for i in G],
         'level_to_ft': [float(i[4]) for i in G], 'note': [i[5] for i in G]}
    arr = [np.array(v, dtype=object) if isinstance(v[0], str) else np.array(v, float) for v in f.values()]
    wr(str(out), np.array(geoms, dtype=object), arr, list(f), layer='grading', driver='GPKG', geometry_type='Polygon',
       crs='EPSG:2913', append=True)
    print('wrote', out, len(P), 'parts', len(L), 'walls', len(spots), 'lamps', len(G), 'grading')


if __name__ == '__main__':
    write()

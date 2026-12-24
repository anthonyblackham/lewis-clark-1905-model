"""Split the author's perimeter line (expo-model.gpkg sanborn_Lines, kind 'fence'; read only) into stretches where
a building wall is the boundary and stretches of fence, and cut Sanborn crops along it for reading fence types.
Writes qgis/fence_draft.gpkg (layer fence_segments) - a draft for the author to correct - and review crops."""
import sys, json
from pathlib import Path
import numpy as np, cv2
from shapely.geometry import LineString, Point
from shapely.ops import unary_union, substring
from shapely import STRtree
sys.path.insert(0, str(Path(__file__).parent))
from fair_basemap_render import layer
from extract_sanborn_footprints import helmert_from_points, PANELS

ROOT = Path(__file__).resolve().parents[1]; Q = ROOT / "qgis"
if (Q / "fence_draft.gpkg").exists(): raise SystemExit("qgis/fence_draft.gpkg exists: it is the author's now, not touched")
TOUCH = 5.0          # ft: a perimeter point this close to a building outline counts as 'building'
MINRUN = 12.0        # ft: shorter runs fold into their neighbours

fence = [q for q, a in layer(Q / "expo-model.gpkg", "sanborn_Lines") if str(a.get("kind")).lower() == "fence"][0]
B = [(q, a) for q, a in layer(Q / "expo-model.gpkg", "buildings") if a.get("status") != "city"]   # city houses stand outside
S = [(q, a) for q, a in layer(Q / "expo-model.gpkg", "sanborn_structures") if a.get("kind") in ("building", "wing", "shed / outbuilding")]
blds = [q for q, a in B] + [q for q, a in S]
names = [a.get("display_name") or a.get("sanborn_label") or a.get("feature_id") for q, a in B] + [a.get("label") for q, a in S]
tree = STRtree([b.boundary for b in blds])

L = fence.length; step = 2.0
ds = np.arange(0, L, step)
kind = []
for d in ds:
    p = fence.interpolate(d); i = tree.nearest(p)
    kind.append('building' if blds[i].boundary.distance(p) <= TOUCH or blds[i].contains(p) else 'fence')
runs = []                                     # [kind, d0, d1]
for d, k in zip(ds, kind):
    if runs and runs[-1][0] == k: runs[-1][2] = d + step
    else: runs.append([k, d, d + step])
changed = True
while changed:                                # fold short runs into the longer neighbour
    changed = False
    for j, r in enumerate(runs):
        if r[2] - r[1] < MINRUN and len(runs) > 1:
            nb = runs[j - 1] if j > 0 else runs[j + 1]
            nb[1] = min(nb[1], r[1]); nb[2] = max(nb[2], r[2]); runs.pop(j); changed = True; break
    merged = []
    for r in runs:
        if merged and merged[-1][0] == r[0]: merged[-1][2] = r[2]
        else: merged.append(r)
    runs = merged
segs = []
for n, (k, d0, d1) in enumerate(runs):
    g = substring(fence, d0, min(d1, L)); mid = g.interpolate(0.5, normalized=True)
    nm = names[tree.nearest(mid)] if k == 'building' else None
    segs.append(dict(seg=n + 1, kind=k, building=nm, length_ft=round(g.length, 1), geom=g))
print(len(segs), 'segments;', {k: round(sum(s['length_ft'] for s in segs if s['kind'] == k)) for k in ('fence', 'building')})
for s in segs:
    if s['kind'] == 'building': print(' ', s['seg'], s['building'], s['length_ft'])
json.dump([{k: v for k, v in s.items() if k != 'geom'} | {'wkt': s['geom'].wkt} for s in segs],
          open(Path(sys.argv[1]) / 'segments.json', 'w'), indent=0)

# ---- stage 2: what the Sanborn says along the line (read off review crops, 2026-12-19), by distance along it
# (d measured from the line's first vertex, by the Walnut St entrance, running north up the lake's east shore).
MATERIAL = [   # (d0, d1, material, height_ft, source)
    (0, 406, 'board', 10.0, 'Sanborn 1905 sheet 1: BOARD along Walnut'),
    (406, 2633, 'board', 10.0, 'off the Sanborn (author trace): board on piles out through the lake on the east side to the shore by the railroad (author; UO PH037 b228 00955)'),
    (2633, 10750, 'wire', None, 'off the Sanborn (author trace): wire from the railroad shore round the north side and across the west arm, past the American Inn (author; JWpic-000171 shows a thin line off the island)'),
    (10750, 14081, 'wire', None, 'Sanborn 1905 sheet 2: WIRE FENCE along St Helens Rd, Balch gulch and the Guards Encampment'),
    (14081, 19100, 'board', 10.0, "Sanborn 1905 sheet 1: BOARD FENCE, 10' (Thurman St, 26th, Upshur, Roosevelt, York, Walnut)"),
]
GATES = [      # (d, width_ft, name)
    (14081, 16, 'Gate (Sanborn sheet 1, west end of Thurman)'),
    (14217, 30, 'Entrance (Sanborn sheet 1, Thurman St, by the Museum of Art)'),
    (18990, 30, 'Entrance (Sanborn sheet 1, Walnut St)'),
]
lake_line = [q for q, a in layer(Q / "expo-model.gpkg", "sanborn_Lines") if str(a.get("kind")) == "Lake"][0]
from shapely.ops import polygonize
lake = max(polygonize(lake_line), key=lambda p: p.area)

cuts = sorted({0.0, L} | {float(m[0]) for m in MATERIAL if 0 < m[0] < L} | {float(m[1]) for m in MATERIAL if 0 < m[1] < L}
              | {r[1] for r in runs} | {min(L, r[2]) for r in runs}
              | {max(0.0, g[0] - g[1] / 2) for g in GATES} | {min(L, g[0] + g[1] / 2) for g in GATES})
out = []
for d0, d1 in zip(cuts[:-1], cuts[1:]):
    if d1 - d0 < 0.5: continue
    dm = (d0 + d1) / 2
    run = next(r for r in runs if r[1] <= dm < r[2] + 1e-6)
    mat = next(m for m in MATERIAL if m[0] <= dm < m[1])
    gate = next((g for g in GATES if abs(dm - g[0]) < g[1] / 2), None)
    g = substring(fence, d0, d1)
    if gate: kind = 'gate'
    elif run[0] == 'building': kind = 'building'
    else: kind = 'fence'
    pieces = [(g, False)]
    if kind == 'fence':                                  # split where it runs over the water: built on piles (photos, author)
        wet = g.intersection(lake.buffer(-5)); dry = g.difference(lake.buffer(-5))
        pieces = [(q, True) for q in getattr(wet, 'geoms', [wet]) if q.length > 1] + [(q, False) for q in getattr(dry, 'geoms', [dry]) if q.length > 1]
    for q, w in pieces:
        out.append(dict(kind=kind, material=None if kind == 'building' else mat[2], height_ft=None if kind != 'fence' else mat[3],
                        over_water=w, building=names[tree.nearest(q.interpolate(0.5, normalized=True))] if kind == 'building' else None,
                        gate=gate[2] if gate else None, d_from=round(fence.project(q.interpolate(0)), 0),
                        length_ft=round(q.length, 1), source=mat[4] if kind != 'building' else 'perimeter within 5 ft of a building outline',
                        geom=q))
out.sort(key=lambda s: s['d_from'])
from pyogrio.raw import write
from shapely import to_wkb
dst = Q / "fence_draft.gpkg"
fields = ['seg', 'kind', 'material', 'height_ft', 'over_water', 'building', 'gate', 'd_from', 'length_ft', 'source']
for i, s in enumerate(out): s['seg'] = i + 1
cols = [np.array([s[f] if s[f] is not None else (np.nan if f == 'height_ft' else '') for s in out],
                 dtype=object if f not in ('height_ft', 'd_from', 'length_ft', 'seg') else float) for f in fields]
cols[fields.index('over_water')] = np.array([int(s['over_water']) for s in out])
write(str(dst), np.array([to_wkb(s['geom']) for s in out], dtype=object), cols, fields, layer='fence_segments',
      geometry_type='LineString', crs='EPSG:2913', driver='GPKG')
from collections import defaultdict
tot = defaultdict(float)
for s in out: tot[(s['kind'], s['material'], s['over_water'])] += s['length_ft']
for k, v in sorted(tot.items(), key=str): print(k, round(v))
print(len(out), 'pieces ->', dst)

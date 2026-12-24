"""DRAFT grass patches round the main-site buildings (author, 2026-12-15: "generally speaking it's all walkway, except
most buildings are built on a patch of grass with openings to the doors/stairs that connect to the main walkways").

Rule: each fair building on the main site (standing 1905-08-01, at least MIN_AREA sq ft, within NEAR ft of a traced
walk) gets a band of grass MARGIN ft wide round its footprint. The author's traced walks (at their drawn widths) are cut
out of it, so a walk or stair traced up to a door makes the opening. Overlapping bands merge.

Reads the author's qgis/walks.gpkg (or WALKS_SRC, a copy) and ../portland-base/base.gpkg; never writes either.
Writes qgis/grass_draft.gpkg (layer grass_patches) for the author to correct; build_walks.py drapes whatever is in it.
"""
import os
import sys
from pathlib import Path

import numpy as np
from pyogrio.raw import read, write
from shapely import from_wkb, to_wkb
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
OUT = ROOT / 'qgis' / 'grass_draft.gpkg'
MARGIN = 25.0      # ft of grass round a footprint (the strip along the Foreign Palace's NE side in JW128)
MIN_AREA = 800.0   # sq ft: smaller booths and kiosks stand on the walkway
NEAR = 150.0       # ft: only buildings this close to a traced walk (the main site the author traced)
LOW = 45.0         # ft city datum: below this a building stands on the Trail, the lake shore or fill, not the lawns
MIN_PATCH = 150.0  # sq ft: drop slivers left between walks


def user_walks():
    import build_walks as BW
    src = os.environ.get('WALKS_SRC') or str(ROOT / 'qgis' / 'walks.gpkg')
    meta, _, g, f = read(src, layer='walk_lines'); nm = list(meta['fields'])
    lines = []
    for i, x in enumerate(g):
        r = {k: f[j][i] for j, k in enumerate(nm)}
        w = 36.0 if r['name'] == 'Gray Boulevard' else BW.width(r['name'], r['kind'], r.get('width_ft'))
        geom = from_wkb(x)
        for part in getattr(geom, 'geoms', [geom]):
            lines.append((LineString([c[:2] for c in part.coords]), w))
    meta, _, g, f = read(src, layer='walk_areas')
    areas = [from_wkb(x) for x in g]
    return lines, areas


def buildings():
    meta, _, g, f = read(str(ROOT / 'layers' / 'base.gpkg'), layer='structures'); nm = list(meta['fields'])
    out = []
    for i, x in enumerate(g):
        r = {k: f[j][i] for j, k in enumerate(nm)}
        if not r['in_fair'] or r['kind'] not in ('building',) or str(r['id']).startswith('c1901'):
            continue          # c1901-*: 1901 Sanborn houses the base still has standing; gone by the fair
        if not (str(r['date_from'] or '0') <= '1905-08-01' <= str(r['date_to'] or '9')):
            continue
        geom = from_wkb(x).buffer(0)
        if geom.area >= MIN_AREA:
            out.append((r['id'], r['name'] or r['id'], geom))
    return out


def main():
    lines, areas = user_walks()
    ribbons = unary_union([l.buffer(w / 2, cap_style='flat') for l, w in lines])
    walks_tree = STRtree([l for l, _ in lines])
    keep_out = unary_union(areas + [ribbons])
    import build_walks as BW
    gy = BW.ground()
    B = []
    for bid, name, geom in buildings():
        c = geom.representative_point()
        if gy(c.x, c.y) < LOW:
            continue
        near = walks_tree.query(geom, predicate='dwithin', distance=NEAR)
        if len(near) and not any(a.intersects(geom) for a in areas):
            B.append((bid, name, geom))
    foot = unary_union([g for _, _, g in B])
    bands = unary_union([g.buffer(MARGIN, join_style='mitre', mitre_limit=2.0) for _, _, g in B])
    grass = bands.difference(foot).difference(keep_out)
    patches = [p for p in getattr(grass, 'geoms', [grass]) if p.area >= MIN_PATCH]
    tree = STRtree([g for _, _, g in B])
    rows = []
    for p in patches:
        names = sorted({B[j][1] for j in tree.query(p, predicate='dwithin', distance=1.0)})
        rows.append((p, '; '.join(names)[:250]))
    geoms = np.array([to_wkb(p) for p, _ in rows], dtype=object)
    fields = [np.array([n for _, n in rows], dtype=object),
              np.array([MARGIN] * len(rows)), np.array(['DRAFT: build_grass.py'] * len(rows), dtype=object)]
    if OUT.exists():
        OUT.unlink()
    write(str(OUT), geoms, fields, ['buildings', 'margin_ft', 'source'], layer='grass_patches',
          geometry_type='Polygon', crs='EPSG:2913', driver='GPKG')
    print(f'{len(B)} buildings, {len(rows)} grass patches, {sum(p.area for p, _ in rows):,.0f} sq ft -> {OUT}')


if __name__ == '__main__':
    main()

"""Ground cover for the main fair site: every foot of it is grass or path (author, 2026-12-15).

Inside the author's "Main Fair Site" area (qgis/walks.gpkg walk_areas), anything that is not a building, a grass patch
or another of the author's walk areas (gardens, pools, statue, bandstand: drawn by their own models) is path. Only the
grass is drawn; the path is derived, so the cover has no gaps. Grass is refined building by building from photos
(scripts/photo_overlay.py --ground projects photo edges onto the terrain); walk centrelines come from the path last.

Grass source, first found:
  qgis/ground_cover.gpkg        layer grass   the author's corrected copy (never written here)
  qgis/ground_cover_draft.gpkg  layer grass   this script's draft; seeded once from build_grass.py's rule, then kept
                                              (re-seed with --seed)
Writes qgis/ground_cover_draft.gpkg layers grass (only when seeding or empty) and path (always, derived).
Reads the author's walks.gpkg through WALKS_SRC (a copy) when set.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
from pyogrio.raw import read, write
from shapely import from_wkb, to_wkb
from shapely.geometry import Polygon
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
USER = ROOT / 'qgis' / 'ground_cover.gpkg'
DRAFT = ROOT / 'qgis' / 'ground_cover_draft.gpkg'
LANDSCAPE = ROOT / 'qgis' / 'landscape_draft.gpkg'   # build_landscape_draft.py --fit: layers grass_fit + zone
SITE = 'Main Fair Site'


def walk_areas():
    src = os.environ.get('WALKS_SRC') or str(ROOT / 'qgis' / 'walks.gpkg')
    meta, _, g, f = read(src, layer='walk_areas'); nm = list(meta['fields'])
    site, other = None, []
    for i, x in enumerate(g):
        r = {k: f[j][i] for j, k in enumerate(nm)}
        if r['name'] == SITE:
            site = from_wkb(x).buffer(0)
        elif r.get('kind') == 'lawn':
            continue        # the author's traced lawns are grass (through build_landscape_draft.py), not a keep-out area
        else:
            other.append(from_wkb(x).buffer(0))
    # ground a model takes out of the site's own cover (the bank below the Lake View Terrace balustrade); fair_rest.py lays turf there
    from terrain_cuts import placed
    for r in placed('site_cut_2913'):
        site = site.difference(Polygon(r))
    return site, other


def all_buildings(site):
    """Every fair structure standing 1905-08-01 inside the site, booths included (they stand on the path)."""
    meta, _, g, f = read(str(ROOT / 'layers' / 'base.gpkg'), layer='structures'); nm = list(meta['fields'])
    out = []
    for i, x in enumerate(g):
        r = {k: f[j][i] for j, k in enumerate(nm)}
        if not r['in_fair'] or str(r['id']).startswith('c1901') or r['kind'] in ('bridge', 'colonnade'):   # a colonnade stands on the walk (author)
            continue
        if not (str(r['date_from'] or '0') <= '1905-08-01' <= str(r['date_to'] or '9')):
            continue
        geom = from_wkb(x).buffer(0)
        if geom.intersects(site):
            out.append(geom)
    out = unary_union(out)
    for p in ROOT.glob('*-model/out/placement.json'):        # parts of a Sanborn block its model leaves out: open ground (the shed behind Machinery)
        for r in json.loads(p.read_text(encoding='utf-8')).get('not_built_2913', []):
            out = out.difference(Polygon(r))
    return out


def read_layer(path, layer):
    meta, _, g, f = read(str(path), layer=layer); nm = list(meta['fields'])
    return [(from_wkb(x), {k: f[j][i] for j, k in enumerate(nm)}) for i, x in enumerate(g)]


def grass_source():
    src, rows = _grass_base()
    if LANDSCAPE.exists():          # the fitted ground-plan lawns replace the older grass in the zone they govern
        try:
            fit = read_layer(LANDSCAPE, 'grass_fit'); zone = unary_union([g for g, _ in read_layer(LANDSCAPE, 'zone')])
        except Exception:
            return src, rows
        # Only the latest shapes (author, 2026-12-19): the older seed bands and photo lawns are dropped altogether.
        rows = [(g, {'source': f"landscape: {r.get('name')}", 'photo': ''}) for g, r in fit]
        return LANDSCAPE, rows
    return src, rows


def _grass_base():
    if USER.exists() and USER.stat().st_size > 0:      # an empty file (0 bytes) is not a layer: fall through
        return USER, read_layer(USER, 'grass')
    if DRAFT.exists():
        try:
            return DRAFT, read_layer(DRAFT, 'grass')
        except Exception:
            pass
    return DRAFT, []


def seed(site):
    import build_grass as G
    lines, areas = G.user_walks()
    import build_walks as BW
    from shapely.strtree import STRtree
    gy = BW.ground()
    ribbons = unary_union([l.buffer(w / 2, cap_style='flat') for l, w in lines])
    B = [g for _, _, g in G.buildings() if g.intersects(site)
         and gy(*g.representative_point().coords[0]) >= G.LOW]
    foot = unary_union(B)
    bands = unary_union([g.buffer(G.MARGIN, join_style='mitre', mitre_limit=2.0) for g in B])
    grass = bands.difference(foot).difference(ribbons).intersection(site)
    return [(p, {'source': 'seed: 25 ft band round the building, walks cut out (build_grass.py rule)', 'photo': ''})
            for p in getattr(grass, 'geoms', [grass]) if p.geom_type == 'Polygon' and p.area >= G.MIN_PATCH]


def write_layer(path, layer, rows, fields):
    geoms = np.array([to_wkb(p) for p, _ in rows], dtype=object)
    cols = [np.array([r.get(k, '') or '' for _, r in rows], dtype=object) for k in fields]
    write(str(path), geoms, cols, fields, layer=layer, geometry_type='MultiPolygon' if layer == 'path' else 'Polygon',
          crs='EPSG:2913', driver='GPKG', append=False)


OPEN_LOW = 6.0       # ft over the model's grade: steps, porch floors and landings (not walls or roofs above)
RING = 120.0         # ft: a low blob longer than this wraps the building (verandah, terrace)
DOOR_WIDE = 30.0     # ft: openings wider than this across (long porches) keep the short reach
OPEN_REACH = 35.0    # ft: an opening runs this far out from the stair through the grass band to the path
DETAIL = ['agricultural', 'american-inn', 'auditorium', 'california', 'colorado', 'coos', 'dancing', 'majestic', 'entrance', 'fine-arts', 'foreign',
          'forestry', 'geological', 'government', 'machinery', 'manufactures', 'masonic', 'massachusetts', 'mining', 'missouri',
          'homestead', 'idaho', 'illinois-pavilion', 'ncr', 'newyork', 'oregon', 'oriental', 'police-row', 'roast-beef', 'utah', 'washington', 'water-tower', 'ywca']   # buildings only (not walks/lake/fence)


def model_low_parts(model):
    """A finished model's low faces in plan (world E, N): (porches/landings/stairs: every face wholly below OPEN_LOW ft
    over its grade, the model's own 'ground*' meshes left out; doors and steps: their faces reaching below 2 ft),
    each as a union of slightly widened triangles."""
    import json, math, struct
    from shapely import polygons, buffer
    d = ROOT / f'{model}-model' / 'out'
    pl = json.load(open(d / 'placement.json'))
    b = sorted(g for g in d.glob('*.glb') if 'review' not in g.name)[0].read_bytes()
    n = struct.unpack_from('<I', b, 12)[0]; js = json.loads(b[20:20 + n]); bin_ = b[20 + n + 8:]
    th = math.radians(pl['rotation_ccw_deg'])
    low, doors, walks = [], [], []
    for mesh in js['meshes']:
        for prim in mesh['primitives']:
            mat = js['materials'][prim['material']].get('name', '').lower() if 'material' in prim else ''
            if mat.startswith('ground'):
                continue
            acc = js['accessors'][prim['attributes']['POSITION']]; bv = js['bufferViews'][acc['bufferView']]
            V = np.frombuffer(bin_, np.float32, acc['count'] * 3, bv.get('byteOffset', 0) + acc.get('byteOffset', 0)).reshape(-1, 3).astype(float)
            ia = js['accessors'][prim['indices']]; ib = js['bufferViews'][ia['bufferView']]
            dt = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[ia['componentType']]
            I = np.frombuffer(bin_, dt, ia['count'], ib.get('byteOffset', 0) + ia.get('byteOffset', 0)).reshape(-1, 3)
            y = V[:, 1] / 0.3048 - pl.get('ground_y_ft', 0.0)      # over the ground at the walls
            px, py = V[:, 0] / 0.3048, -V[:, 2] / 0.3048
            E = np.c_[pl['origin_e'] + px * math.cos(th) - py * math.sin(th), pl['origin_n'] + px * math.sin(th) + py * math.cos(th)]
            ty = y[I]
            T3 = V[I]; nrm = np.cross(T3[:, 1] - T3[:, 0], T3[:, 2] - T3[:, 0])
            flat = np.abs(nrm[:, 1]) > 0.9 * (np.linalg.norm(nrm, axis=1) + 1e-12)   # treads, porch and landing floors
            sel_low = (ty.max(1) < OPEN_LOW) & (ty.min(1) > 0.3) & flat & (mat not in ('grass',))
            sel_door = (ty.min(1) < 2.0) if mat in ('door', 'step') else np.zeros(len(I), bool)
            if mat in ('walk', 'approach'):      # the model's own walks: path, cut where they lie
                sel_low = np.ones(len(I), bool)
            sel_walk = np.ones(len(I), bool) if mat == 'approach' else np.zeros(len(I), bool)
            for sel, out in ((sel_low, low), (sel_door, doors), (sel_walk, walks)):
                if sel.any():
                    tri = E[I[sel]]
                    out.append(unary_union(buffer(polygons(np.concatenate([tri, tri[:, :1]], axis=1)), 0.5)))
    return (unary_union(low) if low else None), (unary_union(doors) if doors else None), (unary_union(walks) if walks else None)


def openings(bld, reach=OPEN_REACH, parts=False):
    """Door and stair openings: each finished model's low parts that stand outside the Sanborn footprint (its steps,
    porches, landings), swept OPEN_REACH ft straight out from the building, become path through the grass. Where the
    model draws its own approach walk ('approach' faces) the opening runs on along that walk instead (Coos County's side
    stairs), its pieces split where they join by less than 2 ft."""
    from shapely.affinity import translate
    from shapely.geometry import MultiPoint, Point
    from shapely.ops import nearest_points
    edge = bld.boundary
    out = []
    for m in DETAIL:
        P, D, Wk = model_low_parts(m)
        blobs = []
        if P is not None:      # porches, landings and stairs standing out past the footprint
            u = P.buffer(1.0).difference(bld.buffer(1.0))
            blobs += [b for b in getattr(u, 'geoms', [u]) if b.area >= 30 and not b.buffer(-1.5).is_empty]
        if D is not None:      # door sills and steps, also those on or just inside the wall (a loggia's steps)
            u = D.buffer(2.5)
            blobs += [b for b in getattr(u, 'geoms', [u]) if b.distance(edge) < 6.0]
        for b in blobs:
            mrr = np.array(b.minimum_rotated_rectangle.exterior.coords)
            if max(np.linalg.norm(np.diff(mrr, axis=0), axis=1)) > RING:
                out.append(b.difference(bld)); continue      # a porch or terrace round the building: cut, not swept
            if Wk is not None and b.intersects(Wk):          # the model draws its own approach walk: carried on along it
                for b2 in getattr(b.buffer(-1.0).buffer(1.0), 'geoms', [b.buffer(-1.0).buffer(1.0)]):
                    if not b2.intersects(Wk):
                        out.append(b2.difference(bld)); continue
                    r = np.array(b2.minimum_rotated_rectangle.exterior.coords)[:4]
                    e = [r[1] - r[0], r[2] - r[1]]; ax = max(e, key=np.linalg.norm); ax = ax / np.linalg.norm(ax)
                    far = np.array(b2.centroid.coords[0]) - np.array(nearest_points(edge, b2.centroid)[0].coords[0])
                    ax = ax if np.dot(ax, far) > 0 else -ax
                    out.append(unary_union([b2, translate(b2, *(ax * reach))]).convex_hull.union(b2).difference(bld))
                continue
            c = b.centroid
            q = np.array(nearest_points(edge, c)[0].coords[0]); cc = np.array(c.coords[0])
            v = cc - q; L = np.linalg.norm(v)
            if L < 0.5:                          # centred on the wall: step a little each way to find outside
                t = np.array(edge.interpolate(edge.project(c) + 1).coords[0]) - q
                v = np.array([-t[1], t[0]]); L = np.linalg.norm(v)
                if bld.contains(Point(*(q + v / L * 2))):
                    v = -v
            elif bld.contains(c):
                v = -v                           # inside: the way out is through the nearest wall
            u = v / L
            back = -u * (b.distance(bld) + 2.0)          # and back to the wall (a loggia floor between wall and steps)
            side = np.array(b.exterior.coords) @ np.array([-u[1], u[0]]) if b.geom_type == 'Polygon' else np.zeros(2)
            r = reach if side.max() - side.min() <= DOOR_WIDE else min(reach, OPEN_REACH)   # a long porch is not a doorway
            out.append(unary_union([b, translate(b, *(u * r)), translate(b, *back)]).convex_hull.union(b).difference(bld))
    if parts:          # (each opening's swept corridor, for callers that trim it themselves)
        return out
    return unary_union(out) if out else None


PHOTO_EDGES = ROOT / 'qgis' / 'photo_ground_edges.gpkg'   # photo_overlay.py's projected photo edges
LIMIT_REACH = 40.0   # ft: a 'limit' edge trims seed grass within this distance on its far side from the building


def photo_edits(grass, bld):
    """Apply the projected photo edges: role 'outline' pieces of one group, joined in order and closed, add a lawn;
    role 'limit' lines (the outer edge of a grass strip) cut away the seed grass beyond them."""
    import pyogrio
    from shapely.geometry import LineString, Point, Polygon
    from shapely.ops import split
    if not PHOTO_EDGES.exists():
        return grass, []
    notes = []
    for layer, _ in pyogrio.list_layers(str(PHOTO_EDGES)):
        rows = read_layer(PHOTO_EDGES, layer)
        groups = {}
        for g, r in rows:
            groups.setdefault((r.get('role'), r.get('group')), []).append(g)
        for (role, name), parts in groups.items():
            if role == 'outline':
                ring = [c for g in parts for c in g.coords]
                lawn = Polygon(ring).buffer(0)
                grass = grass.union(lawn); notes.append(f'{layer}: + {name} {lawn.area:,.0f} sq ft')
            elif role == 'limit':
                for g in parts:
                    c = np.array(g.coords); d0 = c[0] - c[1]; d1 = c[-1] - c[-2]
                    ext = LineString([c[0] + d0 / np.linalg.norm(d0) * 30, *c, c[-1] + d1 / np.linalg.norm(d1) * 30])
                    zone = ext.buffer(LIMIT_REACH)
                    pieces = split(zone, ext).geoms
                    near = min(pieces, key=lambda q: q.distance(bld) if not bld.is_empty else 0)   # building side
                    far = unary_union([q for q in pieces if q is not near])
                    before = grass.area
                    grass = grass.difference(far)
                    notes.append(f'{layer}: {name} trims {before - grass.area:,.0f} sq ft')
    return grass, notes


def cover(site, other, grass_rows, notes=None):
    """(grass multipolygon, path multipolygon) inside the site."""
    bld = all_buildings(site)
    keep_out = unary_union(other)
    grass = unary_union([p for p, _ in grass_rows])
    if not any(str(r.get('source', '')).startswith('landscape') for _, r in grass_rows):
        grass, n = photo_edits(grass, bld)      # (superseded once the ground-plan landscape is in)
    else:
        n = []
    if notes is not None:
        notes.extend(n)
    fitted = any(str(r.get('source', '')).startswith('landscape') for _, r in grass_rows)
    op = None if fitted else openings(bld)      # the fitted landscape has its doorways cut already (and its hand walks)
    if op is not None:
        a0 = grass.area; grass = grass.difference(op)
        if notes is not None:
            notes.append(f'model stairs/doors: {len(getattr(op, "geoms", [op]))} openings, {a0 - grass.area:,.0f} sq ft of grass to path')
    grass = grass.intersection(site).difference(bld).difference(keep_out)
    path = site.difference(bld).difference(keep_out).difference(grass)
    return polys(grass), polys(path)


def polys(g):
    """Only the polygon parts (differences leave stray lines and points along shared edges)."""
    from shapely.geometry import MultiPolygon
    parts = [q for q in getattr(g, 'geoms', [g]) if q.geom_type in ('Polygon', 'MultiPolygon')]
    flat = [r for q in parts for r in getattr(q, 'geoms', [q]) if r.area > 1.0]
    return MultiPolygon(flat)


def main():
    site, other = walk_areas()
    src, rows = grass_source()
    if '--seed' in sys.argv or (src == DRAFT and not rows):
        if src == USER:
            sys.exit('qgis/ground_cover.gpkg is the author\'s: not re-seeding over it')
        rows = seed(site)
        if DRAFT.exists():
            DRAFT.unlink()
        write_layer(DRAFT, 'grass', rows, ['source', 'photo'])
        src = DRAFT
        print(f'seeded {len(rows)} grass patches')
    notes = []
    grass, path = cover(site, other, rows, notes)
    for n in notes:
        print('  photo', n)
    write_layer(DRAFT, 'path', [(path, {'source': f'derived: {SITE} minus buildings, grass ({src.name}), other areas'})],
                ['source'])
    print(f'site {site.area:,.0f} sq ft: grass {grass.area:,.0f}, path {path.area:,.0f} (grass from {src.name})')


if __name__ == '__main__':
    main()

"""Ground-plan landscaping, one section at a time, as simple shapes with rounded corners: qgis/landscape_draft.gpkg
(my draft; the author's qgis/ground_cover.gpkg is never written). The Official Ground Plan (the author's Helmert georef,
qgis/georeference/efiles16943_official-ground-plan_modified_test.tif) is the design; shapes are placed from it and
then shifted by the local offset between the plan's buildings and ours, so they sit right against our models.
    python scripts/build_landscape_draft.py [review.jpg]
"""
import os
import sys
from pathlib import Path
import numpy as np
from shapely.geometry import Point, box
from shapely import affinity, to_wkb
from shapely.ops import unary_union
from pyogrio.raw import write

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from fair_basemap_render import layer

GP = ROOT / 'qgis' / 'georeference' / 'efiles16943_official-ground-plan_modified_test.tif'
GP_S, GP_X0, GP_Y0 = 0.6712856507149656, 7633678.4755, 692596.824   # its GeoTIFF tags (ft per px, top left)

# The section just modelled: the east end (Mining to Machinery, the Auditorium plaza) and Pacific Court.
SECTIONS = {
    'east': dict(view=(7636900, 689350, 7638350, 690800), shift=(19.0, -10.0)),     # plan -> ours (ft): Auditorium, Mining
    'pacific': dict(view=(7636300, 688850, 7637550, 690100), shift=(10.0, -10.0)),  # Fire Dept, colonnade
}
# Lawn borders round buildings (plan: the dark dotted green band), width in ft read off the plan.
BANDS = {61: 22.0, 38: 15.0, 21: 15.0, 39: 12.0}  # Manufactures, Mining, Machinery, Auditorium (Agricultural and Foreign lay out their own)
# No lawn border per the ground plan (author, 2026-12-19): Geological, Colorado, Missouri, NCR,
# the entrance buildings except the Administration restaurant (101), the water towers, Fine Arts.
NO_BORDER = {95, 111, 28, 46, 365, 56, 369, 370, 84, 68, 367, 368, 64, 66, 366, 143, 144, 145, 146}
assert not (set(BANDS) & NO_BORDER)
# Free-standing lawns and beds read off the plan: (section, name, kind, centre px in the review crop, size ft, corner r ft, rot deg)
def crop_px_to_world(sec, x, y):
    E0, N0, E1, N1 = SECTIONS[sec]['view']; f = (E1 - E0) / 1500.0
    dx, dy = SECTIONS[sec]['shift']
    return E0 + x * f + dx, N1 - y * f + dy
SHAPES = [
    ('east', 'Statue 29 lawn (round)', 'lawn', (668, 578), (68, 68), 34, 0),
    ('east', 'Garden east of the Auditorium (planted beds)', 'bed', (879, 586), (118, 142), 26, 0),
    ('pacific', 'Pacific Court bed 99 (Flower Garden)', 'bed', (585, 666), (122, 88), 30, 22),
    ('pacific', 'Pacific Court bed 100 (Flower Garden)', 'bed', (900, 430), (70, 78), 24, 0),
    ('pacific', 'Cowboy statue 51 (round base)', 'lawn', (762, 546), (56, 56), 28, 0),
]


def rounded_rect(cx, cy, w, h, r, rot):
    r = min(r, w / 2 - 0.1, h / 2 - 0.1)
    g = box(cx - w / 2 + r, cy - h / 2 + r, cx + w / 2 - r, cy + h / 2 - r).buffer(r, quad_segs=8)
    return affinity.rotate(g, rot, origin=(cx, cy))


def main():
    B = {a['feature_id']: q for q, a in layer(ROOT / 'qgis' / 'expo-model.gpkg', 'buildings')}
    rows = []
    allb = unary_union([q for q in B.values()])
    for fid, w in BANDS.items():
        q = B[fid]
        band = q.buffer(w, join_style='round', quad_segs=8).difference(allb)
        rows.append((band, dict(name=f'Lawn border: {fid}', kind='lawn border', width_ft=w, source='ground plan band, rounded corners')))
    for sec, name, kind, (x, y), (w, h), r, rot in SHAPES:
        cx, cy = crop_px_to_world(sec, x, y)
        rows.append((rounded_rect(cx, cy, w, h, r, rot), dict(name=name, kind=kind, width_ft=None,
                     source=f'ground plan ({sec} crop px {x},{y}), shifted {SECTIONS[sec]["shift"]} ft to our models')))
    out = ROOT / 'qgis' / 'landscape_draft.gpkg'
    fields = ['name', 'kind', 'width_ft', 'source']
    geoms = np.array([to_wkb(g) for g, _ in rows], dtype=object)
    cols = [np.array([r[k] if r[k] is not None else '' for _, r in rows], dtype=object) for k in fields]
    cols[2] = np.array([r['width_ft'] if r['width_ft'] is not None else np.nan for _, r in rows], dtype=float)
    write(str(out), geoms, cols, fields, layer='landscape', geometry_type='MultiPolygon', promote_to_multi=True,
          crs='EPSG:2913', driver='GPKG', append=False)
    print(len(rows), 'shapes ->', out)
    if len(sys.argv) > 1:
        review(rows, B, Path(sys.argv[1]))


def review(rows, B, dst):
    from PIL import Image, ImageDraw
    Image.MAX_IMAGE_PIXELS = None
    im = Image.open(GP)
    for sec, cfg in SECTIONS.items():
        E0, N0, E1, N1 = cfg['view']
        px = lambda e, n: ((e - GP_X0) / GP_S, (GP_Y0 - n) / GP_S)
        a, b = px(E0, N1), px(E1, N0)
        c = im.crop((int(a[0]), int(a[1]), int(b[0]), int(b[1]))).convert('RGB')
        k = c.size[0] / 1500.0
        c = c.resize((1500, int(c.size[1] / k)))
        ov = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        P = lambda e, n: ((e - E0) / (E1 - E0) * 1500, (N1 - n) / (E1 - E0) * 1500)
        for g, r in rows:
            col = {'lawn border': (40, 160, 40, 110), 'lawn': (40, 160, 40, 150), 'bed': (220, 60, 160, 130)}[r['kind']]
            for p in getattr(g, 'geoms', [g]):
                d.polygon([P(*q) for q in p.exterior.coords], fill=col, outline=(0, 90, 0, 255))
                for h in p.interiors:
                    d.polygon([P(*q) for q in h.coords], fill=(0, 0, 0, 0))
        for q in B.values():
            d.line([P(*q_) for q_ in q.exterior.coords], fill=(255, 0, 0, 255), width=3)
        Image.alpha_composite(c.convert('RGBA'), ov).convert('RGB').save(dst.with_name(dst.stem + f'_{sec}.jpg'), quality=85)


ROUND = 4.0   # ft: outer corners of the fitted lawns rounded by this radius
DOOR_REACH = 400.0   # ft: how far a doorway corridor is swept before it is trimmed where it first leaves the grass
ZONE_FT = 40.0       # ft round a landscaped building where the older seed grass is dropped
# Walks drawn by hand where the automatic doorway cuts are wrong (author, from photos): (name, [(E, N), ...], width ft).
# Inside PATH_ZONES the automatic openings are dropped and these walks are the only path; the rest is grass.
PATHS = [
    ('Coos County steps to the Administration Building, past the restaurant (author; City Archives A2004-002.768)',
     [(7636783, 689360), (7636797, 689380), (7636903, 689436)], 10.0),
    # the gravel from the foot of each Coos County porch stair out to the walks (author): the east stair to the walk
    # above, the west stair to the corner of the Oregon Building's terrace walk
    ('Coos County east stair to the walk (author)', [(7636779, 689343), (7636780, 689362), (7636788, 689368)], 6.0),
    ('Forestry north porch to the road (assumed straight)', [(7636159, 689508), (7636159, 689540)], 14.0),
    ('Coos County west stair to the Oregon terrace walk (author)', [(7636750, 689343), (7636750, 689360), (7636755, 689364)], 6.0),
]
PATH_ZONES = [[(7636712, 689345), (7636733, 689345), (7636733, 689290), (7636875, 689290), (7636902, 689300),
               (7636902, 689470), (7636840, 689460), (7636760, 689410), (7636712, 689380)]]   # Coos and the restaurant
OPEN_START = 8.0     # ft: the corridor part this close to the building is its start


def fit(dst=None):
    """The author's traced lawns (walks.gpkg walk_areas, kind 'lawn': standalone lawns and the non-standard ones drawn
    under their buildings) plus the standard borders (BANDS), cut to the as-built: buildings, the walk ribbons and each
    finished model's door/stair openings become path. Written as layer 'grass_fit' (the author's layer is only read)."""
    import build_ground_cover as GC, build_grass as G
    from pyogrio.raw import read
    from shapely import from_wkb
    src = os.environ.get('WALKS_SRC') or str(ROOT / 'qgis' / 'walks.gpkg')
    meta, fids, g, f = read(src, layer='walk_areas', return_fids=True); nm = list(meta['fields'])
    lawns = [(int(fids[i]), from_wkb(x).buffer(0)) for i, x in enumerate(g) if f[nm.index('kind')][i] == 'lawn']
    site, _ = GC.walk_areas()
    keep_out = unary_union([from_wkb(x).buffer(0) for i, x in enumerate(g)
                            if f[nm.index('kind')][i] != 'lawn' and f[nm.index('name')][i] != GC.SITE])
    bld = GC.all_buildings(site)
    B = {a['feature_id']: q for q, a in layer(ROOT / 'qgis' / 'expo-model.gpkg', 'buildings')}
    bands = [B[fid].buffer(w, join_style='round', quad_segs=8) for fid, w in BANDS.items()]
    lines, _ = G.user_walks()
    ribbons = unary_union([l.buffer(w / 2, cap_style='flat') for l, w in lines])
    # Layers: the whole site is walkway (the base); grass lies on top; each doorway or stair cuts the grass straight
    # out from the building until it reaches walkway again (author, 2026-12-19), however deep the lawn.
    import json
    from shapely.geometry import Polygon as _R
    gone = unary_union([_R(r).buffer(0) for pl in sorted(ROOT.glob('*-model/out/placement.json'))
                        for r in json.load(open(pl)).get('lawn_replaced_2913', [])])       # a model redraws the traced lawns here
    lawns = [(fid, q.difference(gone)) for fid, q in lawns]
    rows0 = []
    for name, geom in [(f'user lawn {fid}', q) for fid, q in lawns] + [(f'border {fid}', q) for fid, q in zip(BANDS, bands)]:
        q = geom.buffer(-ROUND).buffer(ROUND, quad_segs=8) if geom.area > 400 else geom
        rows0.append((name, q.intersection(site).difference(bld).difference(ribbons).difference(keep_out)))
    # graded beds whose bank is grass down to its toe (terrain_cuts profile polygons marked grass_bank; author: the grass
    # should follow the grading)
    import json
    from shapely.geometry import Polygon as _T
    trim = unary_union([_T(r).buffer(0) for pl in sorted(ROOT.glob('*-model/out/placement.json'))
                        for r in json.load(open(pl)).get('grass_trim_2913', [])])
    for pl in sorted(ROOT.glob('*-model/out/placement.json')):
        for pp in json.load(open(pl)).get('profile_polygons_2913', []):
            if pp.get('grass_bank'):
                from shapely.geometry import Polygon as _P
                bed = _P(pp['ring']).buffer(pp.get('feather_ft', 10.0), join_style='round').difference(trim)
                rows0.append((f'bank {pl.parent.parent.name}', bed.intersection(site).difference(bld).difference(ribbons).difference(keep_out)))
        for r in json.load(open(pl)).get('grass_polygons_2913', []):     # grass a model lays out itself (from photos)
            from shapely.geometry import Polygon as _P
            # measured on photographs: it stands over the drafted walk ribbons
            rows0.append((f'grass {pl.parent.parent.name}', _P(r).buffer(0).intersection(site).difference(bld).difference(keep_out)))
    from shapely.geometry import Polygon as _Q
    mpaths_u = unary_union([_Q(r).buffer(0) for pl in sorted(ROOT.glob('*-model/out/placement.json'))
                            for r in json.load(open(pl)).get('path_polygons_2913', [])])
    grass = unary_union([q for _, q in rows0]).difference(mpaths_u)       # a doorway's opening stops at a walk its model lays out
    cuts = []
    from shapely.geometry import Polygon, LineString
    pz = unary_union([Polygon(z) for z in PATH_ZONES])
    walks = unary_union([LineString(pts).buffer(w / 2, cap_style='round') for _, pts, w in PATHS])
    for c in GC.openings(bld, reach=DOOR_REACH, parts=True):
        if c.intersection(pz).area > 20.0:
            continue                                        # a hand-drawn walk serves these doors

        start = c.intersection(bld.buffer(OPEN_START)).buffer(1.0)      # the corridor's end at the building
        if start.is_empty:
            start = c
        inside = c.intersection(grass)
        cuts += [k for k in getattr(inside, 'geoms', [inside])
                 if k.geom_type == 'Polygon' and k.buffer(1.0).intersects(start)]
    # walks and stairs a model lays out itself (placement path_polygons_2913) are never grass
    import json as _json
    mpaths = [Polygon(r) for pl in sorted(ROOT.glob('*-model/out/placement.json'))
              for r in _json.load(open(pl)).get('path_polygons_2913', [])]
    # on the terraces (terraces-model) the walks are laid out from photographs: no automatic doorway openings there
    reach = unary_union([Polygon(r).buffer(0) for pl in sorted(ROOT.glob('*-model/out/placement.json'))
                         for r in (lambda d: d.get('lawn_reach_2913', []) + d.get('no_door_cuts_2913', []))(_json.load(open(pl)))])
    cuts = [c.difference(reach) for c in cuts]
    # a border is cut only by its own building's doors, straight out and no further than the border is wide; the long
    # corridors above used to run on and slice the next building's border at a slant (author, 2026-12-22)
    short = [c.difference(reach) for c in GC.openings(bld, reach=max(BANDS.values()) + 6, parts=True) if c.intersection(pz).area <= 20.0]
    own = unary_union(short + [walks] + mpaths).buffer(0.05)
    cut = unary_union(cuts + [walks] + mpaths).buffer(0.05)
    rows = []
    for name, q in rows0:
        if cut is not None:
            if name.startswith('border') and '--only' in sys.argv:
                q = q.difference(own).buffer(-2.5).buffer(2.5, quad_segs=6)
                q = unary_union([k for k in getattr(q, 'geoms', [q]) if k.area > 100])
            else:
                q = q.difference(cut)
        q = GC.polys(q)
        if not q.is_empty:
            rows.append((q, dict(name=name, kind='lawn', width_ft=None,
                                 source='walks.gpkg walk_areas (author trace)' if name.startswith('user') else 'standard border (BANDS)')))
    out = ROOT / 'qgis' / 'landscape_draft.gpkg'
    if '--only' in sys.argv:        # --only E0,N0,E1,N1: refit inside this box; every lawn outside it stays as last fitted
        from shapely.geometry import box
        bx = box(*[float(v) for v in sys.argv[sys.argv.index('--only') + 1].split(',')])
        m0, _, g0, f0 = read(str(out), layer='grass_fit'); n0 = list(m0['fields'])
        old = [(from_wkb(x).buffer(0).difference(bx), {k: f0[n0.index(k)][i] for k in ('name', 'kind', 'source')}) for i, x in enumerate(g0)]
        rows = [(GC.polys(q), a) for q, a in old + [(q.intersection(bx), a) for q, a in rows] if not GC.polys(q).is_empty]
    fields = ['name', 'kind', 'source']
    write(str(out), np.array([to_wkb(q) for q, _ in rows], dtype=object),
          [np.array([r[k] for _, r in rows], dtype=object) for k in fields], fields, layer='grass_fit',
          geometry_type='MultiPolygon', promote_to_multi=True, crs='EPSG:2913', driver='GPKG', append=False)
    # The zone these lawns govern: each landscaped building (under a traced lawn, with a standard border, or with no
    # border at all) plus ZONE_FT round it. build_ground_cover drops its older 25 ft seed grass there.
    held = [q for fid, q in B.items() if fid in BANDS or fid in NO_BORDER or any(q.intersects(l) for _, l in lawns)]
    zone = unary_union([q.buffer(ZONE_FT) for q in held] + [l for _, l in lawns])
    write(str(out), np.array([to_wkb(zone)], dtype=object), [np.array([f'{len(held)} landscaped buildings + {ZONE_FT:.0f} ft, and the traced lawns'], dtype=object)],
          ['source'], layer='zone', geometry_type='MultiPolygon', promote_to_multi=True, crs='EPSG:2913', driver='GPKG', append=False)
    tot = unary_union([q for q, _ in rows])
    print(f'{len(rows)} fitted lawns, {tot.area:,.0f} sq ft -> {out} (grass_fit)')
    return rows, bld


if __name__ == '__main__':
    if '--fit' in sys.argv:
        fit()
    else:
        main()

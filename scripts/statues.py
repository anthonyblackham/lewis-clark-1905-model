"""The catalog of the fair's statues: who made each, where it stood, and what became of it.

    python scripts/statues.py --seed     write qgis/statues.gpkg ONCE (it refuses if the file exists: the layer is the author's from then on)
    python scripts/statues.py            read the layer and write notes/STATUES.md, and dist/statues/ (the illustrated page)

The rows below are the first draft: the layer has been corrected since and is the record.
Layers: statues_1905 (one point per sculpture on the grounds) and statues_today (the ones that can be visited).
Positions are the model's own (EPSG:2913 ft). The page's photos come from the research folder beside this one, ../lewis-clark-1905/sources, which is
not in the repository; without it the page is written without pictures.
"""
import html, json, math, sys  # noqa: E401
from pathlib import Path

import numpy as np
from pyogrio.raw import read, write
from shapely import from_wkb, points, to_wkb
from shapely.geometry import Polygon, box

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'trail-model' / 'scripts'))
GPKG = ROOT / 'qgis' / 'statues.gpkg'
SRC = ROOT.parent / 'lewis-clark-1905' / 'sources'
OUT = ROOT / 'dist' / 'statues'
ARCHIVE = ROOT.parent / 'guilds-lake-archive'
PUBLIC = '--public' in sys.argv                                            # the archive's copy, fair/statues/: only pictures its catalogue marks pd or credit, small, each linked to its holder
if PUBLIC:
    OUT = ARCHIVE / 'fair' / 'statues'

FIELDS = ['no', 'pair', 'name', 'other_names', 'artist', 'artist_sure', 'material', 'made_for', 'place', 'position_from', 'error_ft', 'status', 'fate', 'fate_sure', 'today', 'photo', 'photo_credit', 'sources', 'in_model', 'note']
STATUS = ['standing', 'packed for return to St. Louis', 'not traced', 'never at the fair']
GUIDE = 'Official Guide, 1905, p. 12'
REID = "Reid's illustrated book, 1905"
SENT = 'Morning Oregonian, 18 Dec 1905, p. 8'
LPE = '[Official Guide to the Louisiana Purchase Exposition, 1904](https://archive.org/details/cu31924015340114)'
MCL = 'Multnomah County Library, '
BACK = 'Lent by the St. Louis fair of 1904. In December 1905 workmen were cutting the borrowed statuary into sections to pack for its return; this group is named in the list. Nothing found on it after that.'
TRAIL_U = -1540.6 + 15 * 37.28                                             # the bridge landings' centre line (bridge-model)


def seed_rows():
    import frame as F
    east, west = F.to_world(TRAIL_U, -55.5 - 58.), F.to_world(TRAIL_U, -5.5 + 58.5)
    R = []

    def add(no, e, n, err, **k):
        R.append(dict(dict(no=no, e=e, n=n, error_ft=err, pair='', other_names='', artist='unknown', artist_sure='', material='staff (plaster), from the photos', made_for='', status='not traced', fate='No record found.', fate_sure='open', today='',
                           photo='', photo_credit='', in_model='yes', note=''), **k))
    add(1, 7636622.8, 690114.4, 5, name='Sacajawea and Jean-Baptiste', artist='Alice Cooper', artist_sure='sure', material='bronze', made_for='this fair; paid for by the Sacajawea Statue Association',
        place='The head of the Grand Stairway, at the lake end of the Sunken Gardens, facing the lake', position_from="the author's trace from the plan and photos", status='standing',
        fate='Unveiled 6 July 1905. Still on its pedestal in December 1905, with Lewis and Clark on either side; moved to City Park, now Washington Park, in April 1906.', fate_sure='sure',
        today='Washington Park, Lewis and Clark Circle, Portland', photo='mcl/downloads/JWpic-000141.jpg', photo_credit=MCL + 'JWpic-000141',
        sources=f'{GUIDE}; {SENT}; [City of Portland monuments list](https://www.portland.gov/arts/public-art-monuments); [Wikipedia](https://en.wikipedia.org/wiki/Sacajawea_and_Jean-Baptiste)',
        note='Often said to have stood in the center of the gardens or plaza. The photos and the December 1905 report put it at the head of the stairway.')
    lc = ('Still standing in December 1905. Not among the pieces sent back to St. Louis. An October 1905 Oregonian report, quoted second-hand, says the city would accept them for the park; '
          'a present-day trail guide says neither exists any longer.')
    lcs = f'{GUIDE}; {SENT}; [Oregonian, 29 Oct 1905, quoted in a blog comment](https://vintageportland.wordpress.com/2020/09/29/lewis-and-clark-centennial-exposition-1905-11/); [Lewis and Clark Trail guide](https://www.lewisandclark.travel/inspiration/great-northern-route-7-portland-oregon-to-the-pacific-coast/)'
    add(2, 7636468.7, 690110.8, 8, name='Captain Meriwether Lewis', artist='Charles A. Lopez', artist_sure='sure', place='West end of the balustrade on Lake View Terrace', position_from='matched photos', fate=lc, fate_sure='probable',
        photo='mcl/downloads/JWpic-000140.jpg', photo_credit=MCL + 'JWpic-000140', sources=lcs)
    add(3, 7636680.0, 690251.8, 8, name='Captain William Clark', artist='F. W. Ruckstull', artist_sure='sure', place='East end of the balustrade on Lake View Terrace', position_from='matched photos', fate=lc, fate_sure='probable',
        photo='mcl/downloads/JWpic-000139.jpg', photo_credit=MCL + 'JWpic-000139', sources=lcs, note='The sculptor also spelled his name Ruckstuhl, as the Guide does.')
    add(4, 7636942.5, 689629.7, 5, name='Coming Through the Rye', other_names='Hitting the Trail; Shooting Up the Town; The Four Cowboys', artist='Frederic Remington', artist_sure='sure', made_for='St. Louis, 1904',
        place='The round lawn just inside the main entrance', position_from='matched photos', status='packed for return to St. Louis', fate=BACK, fate_sure='sure for the packing', photo='mcl/downloads/JWpic-000142.jpg', photo_credit=MCL + 'JWpic-000142',
        sources=f'{GUIDE}; {REID}; {SENT} ("The Four Cowboys"); [National Gallery of Art](https://www.nga.gov/artworks/166488-range-coming-through-rye)', note="An enlargement of Remington's small bronze. Casts of the bronze are in several museums.")
    add(5, 7636446.1, 690218.6, 25, name='The Pioneer Seeking Shelter from the Storm', other_names='Horse Facing the Storm; Pioneer in a Storm', artist='Solon H. Borglum', artist_sure='sure', made_for='St. Louis, 1904', place='On the slope just west of the Grand Stairway',
        position_from='photo background and the Guide', status='packed for return to St. Louis', fate=BACK, fate_sure='sure for the packing', photo='mcl/downloads/JWpic-000143.jpg', photo_credit=MCL + 'JWpic-000143',
        sources=f'{GUIDE}; {SENT}; {LPE}; [bronze, New Britain Museum of American Art](https://ink.nbmaa.org/objects/1312/pioneer-in-a-storm)', note='A 36-inch bronze of the subject is in New Britain, Connecticut.')
    add(6, 7636589.2, 690314.0, 25, name='The Cowboy at Rest', other_names='The Resting Cowboy', artist='Solon H. Borglum', artist_sure='sure', made_for='St. Louis, 1904', place='On the slope just east of the Grand Stairway',
        position_from='photo background; the side is a reading, not a record', status='packed for return to St. Louis', fate=BACK, fate_sure='sure for the packing', photo='mcl/downloads/JWpic-000144.jpg', photo_credit=MCL + 'JWpic-000144',
        sources=f'{SENT}; {REID}; {LPE}; [bronze, New Britain Museum of American Art](https://ink.nbmaa.org/objects/1311/cowboy-at-rest); [Art for a Change](https://art-for-a-change.com/blog/2022/12/a-cowboy-at-rest-with-the-rough-riders.html)',
        note='A bronze is in New Britain, Connecticut, and a life-size cast stands at the courthouse in Prescott, Arizona (placed 1990).')
    add(7, 7636792.0, 690350.0, 12, name='The Buffalo Dance', other_names='Indian Buffalo Dance', artist='Solon H. Borglum', artist_sure='sure', made_for='St. Louis, 1904', place='The small lawn between the New York and Agricultural buildings',
        position_from='two matched photos', status='packed for return to St. Louis', fate=BACK, fate_sure='sure for the packing', photo='uw/ph-coll-391/AWC2871.jpg', photo_credit='University of Washington Libraries, Special Collections, AWC2871',
        sources=f'{REID}; {SENT}; {LPE}', note='')
    add(8, 7637692.8, 690238.5, 10, name='A Step Toward Civilization', artist='Solon H. Borglum', artist_sure='probable', made_for='St. Louis, 1904', place='Concourse Plaza, in front of the Machinery Building', position_from='two photos whose sight lines cross',
        fate="Made for St. Louis like Borglum's other three groups, but not named among the pieces going back in December 1905.", photo='mcl/downloads/JWpic-000125.jpg', photo_credit=MCL + 'JWpic-000125 (detail)',
        sources=f"{GUIDE}; {REID}; {LPE}; [Borglum papers, Archives of American Art](https://www.aaa.si.edu/collections/solon-h-borglum-and-borglum-family-papers-6772/series-8)", note="The Portland Guide credits A. A. Weinman. The St. Louis guide and Borglum's own papers give it to Borglum.")
    for no, e, n, w in ((9, 7636722.5, 689959.3, 'northwest'), (10, 7636787.6, 689861.8, 'southeast')):
        add(no, e, n, 5, pair='bison', name='Bison and Cougar', other_names='Bull-Lynx Fight; Cow Killed by a Lynx', artist='Edward Clark Potter', artist_sure='sure', place=f'Fountain at the inner end of the {w} Sunken Garden', position_from="the author's trace and matched photos",
            photo='uo/PH037/ph037_b225_00788_print_statuary-sunken-gardens-cougar-bison-fountain-1905-03-05_full.jpg', photo_credit='University of Oregon Libraries, PH037 b225 00788, 5 March 1905',
            sources='University of Washington AWC2876; [Portland City Archives A2011-001.1022](https://efiles.portlandoregon.gov/record/13176449)', note='The archives call it a bull or cow and a lynx; the photos show a bison down on one knee over a big cat.')
    add(11, 7637298.1, 689886.8, 5, name='Missouri', artist='signed, but not read for certain', artist_sure='open', place='Beside the entrance of the Missouri Building', position_from='matched photos', photo='mcl/downloads/JWpic-000114.jpg', photo_credit=MCL + 'JWpic-000114 (detail)',
        sources='JWpic-000114, enlarged', in_model='simplified', note='The base carries a small signature that may read "G. J. Zolnay", a St. Louis sculptor. A sharper copy of the photo would settle it.')
    add(12, 7637284.5, 689891.1, 5, name='Figures on the Missouri Building', place='On the portico terrace and corner pavilions', position_from='the building model', photo='uo/PH037/ph037_b228_00110_print_missouri-state-bldg-round-corinthian-portico-glass-dome-statues_full.jpg',
        photo_credit='University of Oregon Libraries, PH037 b228 00110', sources='UO PH037 b228 00110; JWpic-000114', in_model='simplified', note='One point stands for the whole set of robed figures.')
    add(13, *east, 10, pair='bridge', name='Bridge of Nations groups', place='East landing, a third of the way to the peninsula: two standing figures before a shell drawn by sea horses', position_from='the bridge model', photo='loc/stereographs/previews/2022654027_1600.jpg',
        photo_credit='Library of Congress, stereograph 2022654027 (detail)', sources='[Library of Congress 2022654027](https://www.loc.gov/item/2022654027/)', note='Seen only from far off; the shapes are partly interpretation.')
    add(14, *west, 10, pair='bridge', name='Bridge of Nations groups', place='West landing: a low group of reclining figures', position_from='the bridge model', photo='loc/stereographs/previews/2022654027_1600.jpg', photo_credit='Library of Congress, stereograph 2022654027 (detail)',
        sources='[Library of Congress 2022654017](https://www.loc.gov/item/2022654017/); JWpic-000147', note='Seen only from far off; the shapes are partly interpretation.')
    for no, e, n, w in ((15, 7636132.4, 690674.9, 'West'), (16, 7636375.5, 690707.6, 'East')):
        add(no, e, n, 10, pair='boats', name='Boat Landing groups', place=f'{w} end of the Boat Landing, at the lake edge by the bandstand: a figure in a shell drawn by sea horses', position_from='two photos', photo='uo/PH037/ph037_b148_AM00165_view-to-government-building-bandstand_full.jpg',
            photo_credit='University of Oregon Libraries, PH037 b148 AM00165 (detail)', sources='UO PH037 b148 AM00165; UO PH037 b228 00002', note='Seen only from about 800 ft away; the shapes are partly interpretation.')
    return R


NOT_FAIR = dict(no=17, name='The Coming of the White Man', artist='Hermon A. MacNeil', material='bronze', status='never at the fair', today='Washington Park, SW Washington Way, Portland', photo='portland-archives/A2004-002.2361_the-coming-of-the-white-man-monument.jpg', photo_credit='City of Portland Archives, A2004-002.2361',
                fate="Often listed as a fair statue, but the Park Board's report for 1904 says it was presented to the city on 6 October 1904 and placed in City Park, now Washington Park, eight months before the fair opened. It is still there.",
                sources='[Report of the Park Board, 1904, pp. 10-12](http://www.portlandoregon.gov/shared/cfm/image.cfm?id=93562); [City of Portland monuments list](https://www.portland.gov/arts/public-art-monuments); says it was at the fair: [Clio](https://theclio.com/entry/82217); [University of Washington AWC2878](https://digitalcollections.lib.washington.edu/digital/collection/alaskawcanada/id/2102)',
                note='The University of Washington files a photo of it with the fair. The boulder and setting match the City Park photo in the 1904 report.')
TODAY = [(1, 'Sacajawea and Jean-Baptiste', 'Alice Cooper', 'at the fair; moved here April 1906', -122.702287, 45.521448, "Coordinates: Wikipedia. On the city's monuments list, read 2026-12-23; not visited."),
         (17, NOT_FAIR['name'], NOT_FAIR['artist'], NOT_FAIR['fate'], -122.703310, 45.523142, "Coordinates: Wikipedia. On the city's monuments list, read 2026-12-23; not visited.")]


def seed():
    if GPKG.exists():
        sys.exit(f'{GPKG.name} exists and is yours now: not touched')
    from pyproj import Transformer
    R = seed_rows(); col = lambda k: np.array([r[k] for r in R], dtype=np.int32 if k in ('no', 'error_ft') else object)      # noqa: E731
    write(GPKG, to_wkb(points([r['e'] for r in R], [r['n'] for r in R])), [col(k) for k in FIELDS], FIELDS, layer='statues_1905', geometry_type='Point', crs='EPSG:2913', driver='GPKG')
    t = Transformer.from_crs(4326, 2913, always_xy=True); x, y = t.transform([r[4] for r in TODAY], [r[5] for r in TODAY]); names = ['no', 'name', 'artist', 'fair', 'lon', 'lat', 'note']
    write(GPKG, to_wkb(points(x, y)), [np.array([r[i] for r in TODAY], dtype=np.int32 if i == 0 else float if i in (4, 5) else object) for i in range(7)], names, layer='statues_today', geometry_type='Point', crs='EPSG:2913', driver='GPKG', append=True)
    print('seeded', len(R), 'points')


def rows():
    m, _, g, d = read(GPKG, layer='statues_1905'); f = list(m['fields'])
    out = [dict({k: (v if v is not None and v == v else '') for k, v in zip(f, (c[i] for c in d))}, e=from_wkb(w).x, n=from_wkb(w).y) for i, w in enumerate(g) if w is not None]
    return sorted(out, key=lambda r: int(r['no']))


def entries(R):
    """Pairs become one entry."""
    out = []
    for r in R:
        o = next((o for o in out if r['pair'] and o['pair'] == r['pair']), None)
        if o:
            o['nos'].append(int(r['no'])); o['places'].append(r['place']); o['sources'] += '' if r['sources'] in o['sources'] else '; ' + r['sources']
        else:
            out.append(dict(r, nos=[int(r['no'])], places=[r['place']]))
    return out


def markdown(E):
    esc = lambda s: str(s).replace('|', '/')      # noqa: E731
    L = ["# The fair's statues", '', 'Written by `scripts/statues.py` from `qgis/statues.gpkg`; edit the layer, not this file. Numbers match the points.', '', '| No. | Statue | Artist | Where it stood | What became of it | Certainty |', '|---|---|---|---|---|---|']
    for r in E:
        L.append('| ' + ' | '.join(esc(v) for v in (', '.join(map(str, r['nos'])), r['name'] + (f" ({r['other_names']})" if r['other_names'] else ''), r['artist'] + (f" ({r['artist_sure']})" if r['artist_sure'] not in ('sure', 'open', '') else ''),
                                                   '. '.join(r['places']) + f" (within about {int(r['error_ft'])} ft)", (r['status'] + '. ' + r['fate'] + (f" Today: {r['today']}." if r['today'] else '')), r['fate_sure'])) + ' |')
    L += ['', '## From St. Louis to Portland', ''] + [f'- **{when}.** {text} Photo: {credit}.' for _, _, _, when, text, credit in MAKING]
    L += ['', '## Not a fair statue', '', f"**{NOT_FAIR['name']}**, {NOT_FAIR['artist']}, bronze. {NOT_FAIR['fate']} {NOT_FAIR['note']}", '', f"Sources: {NOT_FAIR['sources']}", '', '## Notes and sources', '']
    for r in E:
        L.append(f"- **{', '.join(map(str, r['nos']))} {r['name']}**: {r['note'] + ' ' if r['note'] else ''}Position from {r['position_from']}. Photo: {r['photo_credit']}. Sources: {r['sources']}.")
    L += ['', 'Not covered: sculpture shown inside the Fine Arts Building and the exhibit halls, the "Metal Statuary" exhibit (ground plan 35), figures on the Trail, and the totem poles.', '',
          'Lead: the state gave "statuary, booths and exhibit material" to the Oregon Agricultural Society in December 1905 (Morning Oregonian, 29 Dec 1905, p. 11). It names no pieces.']
    (ROOT / 'notes' / 'STATUES.md').write_text('\n'.join(L) + '\n', encoding='utf-8', newline='\n')


# the part of each photo to show: left, top, right, bottom as shares
CROP = {1: (0, 0, 1, .8), 2: (.05, .05, .95, .9), 3: (.05, 0, .95, .9), 4: (0, .02, 1, .96), 7: (.128, .102, .913, .861), 8: (.118, .073, .911, .83), 9: (.14, .23, .92, .80), 10: (.395, .512, .53, .586), 11: (.48, .56, .74, .93), 12: (.14, .19, .95, .85), 13: (.36, .39, .50, .58), 14: (.205, .485, .29, .532), 15: (.459, .5095, .503, .5315), 17: (.05, .02, .955, .87)}

# photos of the work: file name of the picture, source, crop, date, text, credit
WIDE = ('making-0', 'making-1')
MAKING = [('making-0', 'archive-org/st-louis-guide-1904/neptune-venus-pp78-79.png', (0, 0, 1, 1), 'St. Louis, 1904', 'Philip Martiny\'s fountains of Neptune and Venus at the Palace of Manufactures. They are the likely source of the lake groups (13, 15 and 16).', 'Official Guide to the Louisiana Purchase Exposition, pp. 78 and 79'),
          ('making-1', 'uo/PH037/ph037_b225_00773_print1_sculpture-workers-states-bldg-1905-02-24_full.jpg', (.045, .27, .825, .71), '24 February 1905',
           'The Pioneer (5) being put back together in the hall the caption calls the States Building, probably the Agricultural Building. The horse\'s body hangs from a hoist over the seated man; its head and a piece of the base lie to the left. '
           'Lewis (2) stands in the background. Around the walls lie a big scalloped shell, a garlanded sea horse and figures with one arm raised, which look like the St. Louis fountains of Neptune and Venus (13, 15 and 16).', 'University of Oregon Libraries, PH037 b225 00773'),
          ('making-2', 'uo/PH037/ph037_b225_00774_print_sculpture-worker-meriwether-lewis-statue-1905-02-24_full.jpg', (.25, .07, .78, .79), '24 February 1905', 'A worker finishing the rifle of the Lewis statue (2). The caption gives no name for the worker.', 'University of Oregon Libraries, PH037 b225 00774'),
          ('making-3', 'uo/PH037/ph037_b225_Z01552_print_machinery-bldg-front-mission-gable-statue-being-set-flanking-wings-scaffold-1905-03-30_full.jpg', (.452, .43, .554, .585), '30 March 1905',
           'A Step Toward Civilization (8) in place in front of the Machinery Building, on the bare timber frame of its pedestal.', 'University of Oregon Libraries, PH037 b225 Z01552 (detail)')]


_cat = {}


# where the archive's 3D model looks from: number -> eye's bearing from the statue (deg), distance, eye height above it, target height (ft, NAVD88)
VIEWS = {1: (326, 60, 4, 97), 2: (20, 42, 4, 96), 3: (300, 42, 4, 96), 4: (110, 65, 12, 100), 5: (300, 45, 11, 77), 6: (285, 42, 10, 76), 7: (258, 46, 7, 87), 8: (215, 46, 6, 82), 9: (326, 55, 10, 92), 10: (146, 55, 10, 92),
         11: (330, 34, 3, 97), 12: (330, 110, 14, 104), 13: (79, 85, 16, 28), 14: (259, 60, 14, 25), 15: (326, 75, 12, 28), 16: (326, 75, 12, 28)}


def views(R, E):
    """model/statues.json in the archive: the 3D model's view of each entry, for the links both ways"""
    V = []
    for r in R:
        n = int(r['no']); b, d, up, z = VIEWS[n]; e, nn = r['e'], r['n']; a = math.radians(b); o = next(o for o in E if n in o['nos'])
        V.append(dict(id=n, entry=o['nos'][0], all=o['nos'], title=r['name'], line=f"{'Sculptor unknown' if r['artist'] == 'unknown' else 'Signed, but the name is not read for certain' if r['artist'].startswith('signed') else r['artist']}{' (probable)' if r['artist_sure'] == 'probable' else ''}. {r['place']}.{' Simplified in the model.' if r['in_model'] == 'simplified' else ''}", target=[round(e, 1), round(nn, 1), z],
                      position=[round(e + d * math.sin(a), 1), round(nn + d * math.cos(a), 1), z + up]))
    (ARCHIVE / 'model' / 'statues.json').write_text(json.dumps({'about': "The 3D model's view of each entry in fair/statues/ (written by the fair model's statues.py --public). target and position: EPSG:2913 ft, NAVD88.", 'statues': V}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')


def cleared(src):
    """(rights, credit line, link) of a picture in the archive's catalogue; a picture it does not clear stops the public build"""
    BOOKS = {'st-louis-guide-1904': ('pd', 'Official Guide to the Louisiana Purchase Exposition, 1904', 'https://archive.org/details/cu31924015340114'),
             'sights-and-scenes': ('pd', 'Sights and Scenes at the Lewis and Clark Centennial Exposition, Robert A. Reid, 1905', 'https://archive.org/details/sightsscenesatle00lewi')}
    for k, v in BOOKS.items():
        if k in src:
            return v
    if not _cat:
        import csv
        for x in csv.DictReader(open(ARCHIVE / 'catalog' / 'sources.csv', encoding='utf-8-sig')):
            _cat[x['local_path'].removeprefix('sources/').rsplit('.', 1)[0]] = x
    k = src.rsplit('.', 1)[0].removesuffix('_full'); k = k if 'previews' not in k else 'loc/stereographs/' + k.rsplit('/', 1)[1].split('_')[0]; x = _cat[k]
    assert x['rights'] in ('pd', 'credit'), (src, x['rights'])
    n = x['archive_id'].split('_print')[0]; c = x['credit']; k = c.rsplit(', ', 1)
    return x['rights'], (k[0] if n.startswith(k[-1]) else c) + ', ' + n, x['url_original']


def credit(src, given):
    """the caption's credit; in the public copy, the archive's own line, linked"""
    if not PUBLIC:
        return html.escape(given)
    _, c, u = cleared(src); c = html.escape(c) + (' (detail)' if 'detail' in given else ''); return f'<a href="{u}">{c}</a>' if u else c


def photo(r, no):
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    p = SRC / r['photo']
    if not r['photo'] or not p.exists():
        return None
    im = Image.open(p).convert('RGB'); a, b, c, d = r.get('crop') or CROP.get(no, (0, 0, 1, 1)); W, H = im.size; im = im.crop((int(a * W), int(b * H), int(c * W), int(d * H)))
    if no == 15: from PIL import ImageOps; im = ImageOps.autocontrast(im.convert('L'), cutoff=.3).resize((im.width * 2, im.height * 2), Image.LANCZOS)      # a faint, tiny detail
    im.thumbnail(((640 if cleared(r['photo'])[0] == 'credit' else 1000) if PUBLIC else r.get('px', 820),) * 2); im.save(OUT / f'{no}.jpg', quality=82, optimize=True); return [f'{no}.jpg', *im.size]


def plan():
    """The real plan behind the points: lakebed outline, footprints, traced walks, clipped to the statues."""
    B = box(7634920, 689380, 7638000, 691760); q = lambda g: [[[round(x - B.bounds[0]), round(B.bounds[3] - y)] for x, y in ring.coords] for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and not p.is_empty for ring in (p.exterior, *p.interiors)]      # noqa: E731
    lay = lambda f, l: [from_wkb(w).buffer(0) for w in read(ROOT / 'qgis' / f, layer=l)[2] if w is not None]      # noqa: E731,E741
    lake = [r for g in lay('expo-model.gpkg', 'huber_1902_lakebed_refit') for r in q(g.simplify(4).intersection(B))]
    bld = [r for g in lay('expo-model.gpkg', 'buildings') if g.area > 1500 for r in q(g.simplify(2).intersection(B))]
    import frame as F
    pier = q(Polygon([F.to_world(u, v) for u, v in ((-487, -5.5), (-487, -55.5), (-1699, -55.5), (-1699, -5.5))]).intersection(B))      # the bridge (bridge-model)
    L = [from_wkb(w).simplify(3).intersection(B) for w in read(ROOT / 'qgis' / 'walks.gpkg', layer='walk_lines')[2] if w is not None]
    walk = [[[round(x - B.bounds[0]), round(B.bounds[3] - y)] for x, y in s.coords] for g in L for s in getattr(g, 'geoms', [g]) if s.geom_type == 'LineString' and len(s.coords) > 1]
    return dict(w=B.bounds[2] - B.bounds[0], h=B.bounds[3] - B.bounds[1], lake=lake, pier=pier, bld=bld, walk=walk), B


def links(s):
    import re
    return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', html.escape(str(s), quote=False))


def page(R, E):
    OUT.mkdir(parents=True, exist_ok=True); P, B = plan()
    P['pts'] = [dict(n=int(r['no']), x=round(r['e'] - B.bounds[0]), y=round(B.bounds[3] - r['n']), s=STATUS.index(r['status']) if r['status'] in STATUS else 2, t=r['name'], a=f"s{next(o['nos'][0] for o in E if int(r['no']) in o['nos'])}") for r in R]
    H = []
    for r in [*E, dict(NOT_FAIR, nos=[17], places=[], other_names='', artist_sure='sure', made_for='', fate_sure='', error_ft='')]:
        n = r['nos'][0]; ph = photo(r, n); k = STATUS.index(r['status']) if r['status'] in STATUS else 2; dl = []
        if r['places']:
            dl.append(('Stood', ('. '.join(r['places']) + f". Placed within about {int(r['error_ft'])} ft.")))
        if r['made_for']:
            dl.append(('Made for', r['made_for']))
        dl += [('After', r['fate'])] + ([('Today', r['today'])] if r['today'] else []) + ([('Note', r['note'])] if r['note'] else []) + [('Sources', r['sources'])]
        who = r['artist'] if r['artist'] != 'unknown' else 'Sculptor unknown'
        who += ' (probable)' if r['artist_sure'] == 'probable' else ''
        H.append(f'<article id="s{n}"><figure>' + (f'<img src="{ph[0]}" width="{ph[1]}" height="{ph[2]}" loading="lazy" alt="{html.escape(r["name"])}">' if ph else '') + f'<figcaption>{credit(r["photo"], r["photo_credit"])}</figcaption></figure><div><h2>{"".join(f"<a id=s{i}></a>" for i in r["nos"][1:])}<b class="k{k}">{", ".join(map(str, r["nos"]))}</b> {html.escape(r["name"])}</h2>'
                 + f'<p class="who">{html.escape(who)}, {html.escape(r["material"])}</p>' + (f'<p class="aka">Also called {html.escape(r["other_names"])}</p>' if r['other_names'] else '') + f'<p class="st k{k}">{r["status"][0].upper() + r["status"][1:]}</p>' + ('<p class="see">' + ' '.join(f'<a href="../../model/#statue-{i}">See {"it" if len(r["nos"]) == 1 else f"no. {i}"} in the 3D model</a>' for i in r['nos']) + '</p>' if PUBLIC and n in VIEWS else '') + '<dl>'
                 + ''.join(f'<dt>{a}</dt><dd>{links(b)}</dd>' for a, b in dl) + '</dl></div></article>')
    W = []
    for name, src, crop, when, text, by in MAKING:
        ph = photo(dict(photo=src, crop=crop, px=1400 if name in WIDE else 820), name)
        W.append(f'<figure{" class=wide" if name in WIDE and not PUBLIC else ""}>' + (f'<img src="{ph[0]}" width="{ph[1]}" height="{ph[2]}" loading="lazy" alt="{when}">' if ph else '') + f'<figcaption><strong>{when}.</strong> {html.escape(text, quote=False)}<small>{credit(src, by)}</small></figcaption></figure>')
    t = (Path(__file__).parent / 'statues_template.html').read_text(encoding='utf-8')
    if PUBLIC:
        import re
        t = re.sub(r'<meta name="claude:[^>]*>\n', '', t).replace('<title>Statues of the 1905 fair</title>', "<title>Statues of the 1905 fair - Guild's Lake Archive</title>\n<meta name=\"description\" content=\"The outdoor statues of the 1905 Lewis and Clark Exposition in Portland: who made them, where they stood and what became of them.\">")
        t = t.replace('<header>', '<header><nav><a href="../../">Guild\'s Lake Archive</a> <a href="../">The fair</a> <span aria-current="page">Statues</span></nav>')
    (OUT / 'index.html').write_text(t.replace('<!--ENTRIES-->', '\n'.join(H)).replace('<!--MAKING-->', '\n'.join(W)).replace('/*PLAN*/null', json.dumps(P, separators=(',', ':')).replace('</', '<\\/')), encoding='utf-8', newline='\n')
    print('page:', len(H), 'entries,', sum(1 for _ in OUT.glob('*.jpg')), 'photos,', round(sum(f.stat().st_size for f in OUT.iterdir()) / 1e6, 1), 'MB')


if __name__ == '__main__':
    if '--seed' in sys.argv:
        seed()
    R_ = rows(); E_ = entries(R_); page(R_, E_)
    views(R_, E_) if PUBLIC else markdown(E_)

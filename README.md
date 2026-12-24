# Lewis & Clark Fair 1905: A GIS Reconstruction

**[Open the model in your browser](https://anthonyblackham.com/lewis-clark-1905-model/)**: turn it, tap a building, switch on the night lights. About 18 MB to load; works on a phone.

[![The 1905 photograph: an airship over Guild's Lake, the Government Building across the water](render/jwpic-000168.jpg)](https://multco.access.preservica.com/portal/en-US/asset/sdb%3AIO%7Cbce37449-ee8f-4249-bb9b-a6fc6e16def7)

![The model by day: an airship over Guild's Lake, the Government Building across the water](render/fair_1905_day.jpg)

![The same view by night, with the fair's lamps lit and reflected in the lake](render/fair_1905_night.jpg)

*Top: the 1905 photograph, cropped ([Multnomah County Library, JWpic-000168](https://multco.access.preservica.com/portal/en-US/asset/sdb%3AIO%7Cbce37449-ee8f-4249-bb9b-a6fc6e16def7)). Below: the model rendered in Blender from the same spot, by day and by night. The far trees, foreground brush and sky are added for the picture; [how they were made](render/README.md).*

A to-scale reconstruction of the Lewis and Clark Centennial Exposition at Guild's Lake, Portland, Oregon, as it stood in June 1905, in 3D and as map data: the buildings, walks, lawns, lamps, trees, terrain and the full lakebed.
Most buildings were matched to period photographs through solved cameras and set on the outlines of the June 1905 Sanborn fire insurance map.

## The fair as a map

[![Map of the fairgrounds: buildings coloured by group and numbered as on the 1905 ground plan, with the lake, walks, lawns, fence, trees, lamps and statues](gis/fair-map.png)](gis/README.md)

**[Download the GeoPackage](https://github.com/anthonyblackham/lewis-clark-1905-model/raw/main/gis/lewis_clark_fair_1905.gpkg)** (1 MB, opens in QGIS or ArcGIS): 13 layers in real coordinates, each saying what it rests on. [What is in it, and how sure it is](gis/README.md).

The building outlines come from the June 1905 Sanborn map and are the firmest part. Walks and lawns come from period plans, trees and lamps from an earlier survey and photographs. The open grass is assumed, and the roads on the Government peninsula were tidied by choice.

## What it rests on

What is assumed, plain or missing is listed in `notes/KNOWN_GAPS.md`. The sources behind it are indexed in the [Guild's Lake Archive](https://anthonyblackham.com/guilds-lake-archive/), which also has a page for each building.

In the notes, "author" means Anthony Blackham, who traced the maps, tagged the photographs and reviewed every model; a few map layers say "user" for the same person. The scripts were written with Claude.

## Rebuild it

```
python scripts/build_all.py
```

About five minutes on a 16-thread desktop. The web viewer lands in `dist/viewer`, and the fair viewer (the model alone, with a list of buildings from `data/fair_list.csv`) in `dist/fair`; serve either folder with any web server. `python scripts/build_page.py` turns `dist/fair` into the public page (`dist/page`, kept on the `gh-pages` branch). `--only NAME` rebuilds one model, `--from 2` starts at the ground.
Needs Python 3 (built with 3.14) with numpy, scipy, opencv-python, shapely, pyogrio, Pillow and matplotlib.

| Step | What | Why in this order |
|---|---|---|
| 1 | every building | each writes `out/placement.json`, which the others read |
| 2 | walks, lawns, terraces, terrain | cut around every building |
| 3 | fence, trees, lamps, small buildings | stand on the finished ground |
| 4 | night lights | read from the finished models |
| 5 | viewer, map data (`gis/`) | packs it all |

After moving a building, run the whole build twice if a neighbour reads its placement.
After changing a building's walls, build it with `--only`, then run `--from 2`: the ground step carries its walls down to the soil.
`scripts/guarded.py` runs each script and stops it if it reaches for a project file outside this folder.

## Edit it in QGIS

Open `qgis/fair-model.qgz` (made with QGIS 4.2; `scripts/setup_qgis_project.py` made it once and will not replace it).

- **Edit these**: walks, fence, 1902 trees and lamps. Save, then run `python scripts/build_all.py`; the scripts never write to these layers.
  - A new lamp needs `built_by` = `lamps-model` (filled in for you). The others belong to a building's own model and are not moved from here.
  - A tree's `status_1905` = `gone` takes it out. Trees placed from photos are in `trees-model/data/photo_picks.json`.
- **Sanborn traces**: hand-drawn too, but the build takes only the American Inn and the Grand Stairway from them.
- **Look, don't edit**: footprints, plan numbers, lakebed, fence line. Read-only.
- **Statues**: the catalog of the fair's statues (`qgis/statues.gpkg`). Edit it, save, then run `python scripts/statues.py` for the table (`notes/STATUES.md`) and the illustrated page (`dist/statues/`). It feeds the catalog only: moving a point does not move the 3D statue.
- **Scans**: georeferenced sheets kept outside the repository; they show as missing on another computer.

Close the project before committing, so the last edits are inside the `.gpkg` files.

## What is where

- `*-model/`: one folder per building or area: `scripts/`, `data/` (measurements from photos), `README.md` (what each part rests on: photo, plan or assumption)
- `building-kit/`: shared shapes, lamps, statues and camera fitting
- `gis/`: the finished map data, its map and field guide (generated; edit `qgis/` instead)
- `qgis/`: hand-traced layers (walks, trees, lamps, fence) and `terrain/`
- `layers/`: finished copies of other projects' work, dated 2026-12-23; do not edit them here
- `scripts/`: the ground, the walks, the viewer and `build_all.py`

## Source layers

| File | From |
|---|---|
| `layers/base.gpkg` | Portland base map, fair rows only: Sanborn footprints with heights and dates, the fence line |
| `qgis/expo-model.gpkg` | the fair's Sanborn and ground plan layers and the 1902 lakebed outline; the topography project keeps the contour tracings |
| `layers/c1902_05_navd88.tif`, `qgis/terrain/combined_dem.tif`, `p6_trial_dem.tif` | the 1902-05 ground, from period surveys |
| `layers/lake_1905.gpkg`, `archive_pages.json` | Guild's Lake Archive: the lake at fair level, and which buildings have a page there |
| `layers/river_1905.gpkg` | Portland base map: the Willamette in 1902-05, from the 1885 chart round Swan Island, today's banks beyond |
| `qgis/terrain/viewer_footprint_dem.tif` | today's ground: DOGAMI lidar, 2019 OLC Metro 3DEP |
| `layers/photos/jwpic-000146.jpg` | Totem poles, Multnomah County Library JWpic-000146 (public domain in the catalog): the texture of the carved poles |

## Credits

- Streets map: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors (`qgis/terrain/basemap_osm.jpg`, rendered from the standard tiles)
- Sanborn Map Co., Portland, June 1905 (Library of Congress), georeferenced for this project
- Today's ground: Oregon Department of Geology and Mineral Industries lidar, 2019 OLC Metro 3DEP
- Lettering: STIX General Bold, STI Pub Companies (`building-kit/fonts/LICENSE_STIX`)
- Not included: the City of Portland's summer 2025 aerial (licence not confirmed). `scripts/fetch_basemaps.py` fetches it for your own copy; without it the viewer hides that button. The same goes for the today's-lidar and 1906-hills add-ons.

Full scans are not in this repository, so the scripts that make each building's photo comparison page (`build_artifact.py`, `make_viewer.py`, `prep_photos.py`) will not run from a fresh copy. The model and both viewers do not need them. Models cite them by collection and number; the Guild's Lake Archive catalog has the links and rights. What is here: 71 small period pictures for the fair viewer's cards (`data/fair_photos/`, each with its credit and link in `credits.json`) the texture listed above, and the photograph at the top of this page. All are public domain, or free to show with their credit line.

| Pictures in `data/fair_photos/` | From |
|---|---|
| 27 | printed views of 1905: the Official Catalogue, *Lewis and Clark Centennial Exposition* and *Sights and Scenes*, Internet Archive (public domain) |
| 21 | Multnomah County Library (public domain) |
| 14 | Angelus Studio photographs, PH037, University of Oregon Libraries, Special Collections & University Archives (show with this credit) |
| 5 | City of Portland Archives & Records Center, A2004-002 (show with this credit) |
| 3 | Library of Congress, Prints & Photographs Division (public domain) |
| 1 | Oregon State University Special Collections & Archives, Flickr Commons (no known copyright restrictions) |

## Licence

- **Scripts and viewer code:** GNU General Public License v3.0 (`LICENSE`).
- **Models, tracings, measurements and notes:** [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/) (`LICENSE-DATA.md`). Use them for anything, with credit.
- **Other people's work** keeps its own terms: the pictures above, the street map (OpenStreetMap) and the STIX font.

## Coordinates

Plan: EPSG:2913, NAD83(HARN) / Oregon North, international feet. Heights: City of Portland datum, feet (NAVD88 = city + 2.10 ft).
GLB files are in metres: +X east, +Y up, +Z south. Each `placement.json` gives the model's origin and turn.

## Edge of the model (decided 2026-12-23)

Full detail inside the fair fence, the whole lakebed, and a simple backdrop beyond. The viewer opens on that backdrop (`scripts/backdrop.py`): plain hills, the 1902-05 river shore and a border that fades out. Two parts of it are stand-ins, not surveys: the flat bed in 30 acres of the lake the 1902 survey misses, and the slopes that ease today's ground up to the hills from before the cuts.

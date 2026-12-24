# The 1905 fair as map data

![The fairgrounds in June 1905](fair-map.png)

`lewis_clark_fair_1905.gpkg` holds the Lewis and Clark Exposition in one file, as it stood in June 1905: buildings, boundary, fence,
lake, walks, lawns, trees, lamps and statues. Coordinates: EPSG:2913 (NAD83(HARN) / Oregon North), feet. Heights: City of Portland datum. Licence: [CC BY 4.0](../LICENSE-DATA.md).
Credit: *Lewis & Clark Fair 1905: A GIS Reconstruction (Anthony Blackham)*. The pictures and maps it was traced from belong to their holders; the [Guild's Lake Archive](https://anthonyblackham.com/guilds-lake-archive/) lists them.

The layers rest on different evidence. The buildings are traced from the Library of Congress scan of the
[Sanborn fire insurance map of the fair](https://www.loc.gov/item/sanborn07439_005/) and matched to the
[Official Ground Plan](https://efiles.portlandoregon.gov/record/16943/). The Sanborn draws no walks, lawns, trees or lamps, so
those come from period plans, the 1902 survey and photographs, and are less exact.

## Layers
| Layer | Count | What | From |
|---|---|---|---|
| `fair_buildings` | 139 | exhibit palaces, state buildings, Government peninsula, the Trail, services, booths, landings, and a few businesses outside the fence that the map draws (their `note` says so) | Sanborn, June 1905 |
| `walkways` | 3 | the Bridge of Nations, the Trail's deck, the Lake Shore Esplanade | Sanborn |
| `city_buildings` | 30 | houses and Chapman School on the same map, not part of the fair | Sanborn |
| `fair_boundary` | 2 | `fenced grounds`: everything inside the fence, water included (391 acres). `river landing`: the 6.4-acre parcel across the railroad where the steamers landed, marked `probable` | Sanborn; photographs on the lake side. Landing: the 1902 survey, the 1903 and 1905 plans |
| `fence` | 66 | the same line in pieces: board, wire, gates, and building walls that served as the fence | as above |
| `lake` | 1 | Guild's Lake at fair level, 364 acres, 267 of them inside the fence; the same water the 3D model draws | derived from the 1902 survey and the Sanborn |
| `paths` | 74 | centre lines of walks, roads and stairways, named where the plan names them | Schiffers plat, Ground Plan; photographs by the Grand Stairway |
| `walk_surfaces` | 16 | the same walks as areas, with the open courts between the palaces | as above |
| `lawns_gardens` | 168 | lawns, open grass, the Sunken Gardens, pool, bandstand | Schiffers plat, Ground Plan; `open grass` is assumed |
| `trees` | 283 | 114 trees of the 1902 survey with species and size, and 169 placed from photographs | Huber & Maxwell 1902; photographs |
| `lamps` | 326 | free-standing lamps and the globes hung in trees below the Washington Building | photographs |
| `statues` | 16 | sculptor, origin, place and fate; the [statues page](https://anthonyblackham.com/guilds-lake-archive/fair/statues/) as data | photographs, guides, newspapers |
| `plan_numbers` | 120 | the Official Ground Plan's numbers and names as points, including things with no footprint | Ground Plan |

Buildings of the wider city are in [portland-sanborn-1901](https://github.com/anthonyblackham/portland-sanborn-1901), from the 1901 Sanborn.

## Fields of `fair_buildings`
| Field | What |
|---|---|
| `building_id` | stable id, the same one the 3D model's files use |
| `name`, `kind` | a clear name, and building, booth, entrance, landing, water tank and so on |
| `plan_no`, `plan_name`, `plan_section` | the Official Ground Plan's number, name and heading, in its own spelling; blank when the plan doesn't list it |
| `sanborn_label` | the wording on the Sanborn map |
| `other_names`, `concession_no`, `operator` | names in captions and lettering; the catalogue's concession number and who ran it, for the few found so far |
| `stories` | as the Sanborn writes them: `2` is two stories, `1=2` is one story as tall as two |
| `eave_ft`, `roof_ft`, `tower_ft` | heights above the ground, **only where the Sanborn prints them** (nine buildings); blank means not printed |
| `area_sqft` | area of the footprint |
| `date` | when the source shows it (`1905-06`, the Sanborn's month) |
| `match` | how the plan number was matched: by `name`, or by `position` |
| `confidence` | how sure the name is: `high`, `probable`, or blank for a building with no label |
| `method`, `source`, `source_id` | how it was drawn, from which sheet, and the sheet's id in the [Guild's Lake Archive catalogue](https://github.com/anthonyblackham/guilds-lake-archive/blob/main/catalog/sources.csv) |
| `evidence`, `note` | what photographs show (numbers such as `b228 00126` are University of Oregon PH037, Angelus Studio), and context |
| `page_url` | the building's page in the Guild's Lake Archive, with its photographs, for the 69 that have one |

## Fields of the other layers
`date`, `method`, `source`, `source_id`, `note` and `confidence` mean the same as for buildings. Also:

| Field | Layers | What |
|---|---|---|
| `kind` | `lawns_gardens` | `lawn` is a laid-out lawn or the border round a palace, fitted to the buildings; `open grass` is everything else inside the fence that isn't water, building or walk. That's the author's reading, not a trace; the layer marks it `assumed` |
| `width_ft` | `paths` | mostly a standard width by kind (path 8, walk 16, road 24 ft), measured only near the Grand Stairway |
| `status_1905` | `trees` | `standing` (seen in a 1905 photograph), `probably standing` (1902 trees on open ground, no photograph shows the spot), `gone`, or `unknown`. **Filter on this to draw the fair.** |
| `trunk_in`, `height_ft`, `size_date` | `trees` | trunk in inches (survey trees only) and height, as measured in 1902 or judged from a 1905 photograph |
| `kind` | `trees` | the survey's species, or a kind judged by shape for the photographed ones |
| `basis`, `error_ft` | `lamps` | how each was placed. **149 have `assumed spacing`:** the row is real, but the single lamps are set at its measured spacing |
| `artist_sure`, `fate_sure` | `statues` | how sure the sculptor and the fate are |
| `building_ids` | `plan_numbers` | the matching `building_id`s, where there is a footprint |
| `position`, `error_ft` | `plan_numbers` | on the building's footprint, or read off the plan, which is pictorial: those are typically 40 ft out, 120 ft at worst |
| `printing` | `plan_numbers` | which printing of the plan has the number |

## Notes and known problems
- **Position:** the two sheets agree with each other to about 10 ft where they meet. Outlines were squared up, so corners are
  tidier than the hand-tinted map.
- **Numbers used twice:** the plan prints 23, 84, 111, 113 and 156 for two different things each. The notes say which.
- **Darkness and Dawn / Diving Elks** share one label on the Sanborn; the line between them is uncertain.
- **Not on the Sanborn:** the Maine State Building is placed from photographs. The Pennsylvania Building (18) is left out: no
  evidence of it was found. Tents and the outdoor machinery exhibits are left out too.
- **Burns Cottage** moved during the fair; this is its June place.
- **Heights** of the other buildings were worked out from photographs for the [3D model](https://anthonyblackham.com/lewis-clark-1905-model/)
  and are not repeated here.
- **Trees and lamps are not complete.** Only those a survey, plan or photograph supports are here. The 3D model also has about 200 trees
  scattered through Centennial Park to match its look; they're invented positions, so they're left out. Photograph trees are good to
  about 5-15 ft, the far ones 20-40 ft.
- **Lamps fixed to buildings** aren't included.
- **Walks and lawns** are the 3D model's finished ones, so the two agree. Doorways, steps and the modelled plaza at the lake leave small
  gaps between them.
- **The lake** is the 1902 ground filled to 18 ft, the level printed on the Sanborn, less the ground built up for the fair, and stopped at
  the dam on the outlet slough. The level is uncertain: Olmsted planned 12 ft, and a 1907 newspaper's "eight feet of water" works out to
  about 13. The Esplanade, the Trail and the American Inn stood on piles, so `walkways` and buildings overlap the water there. West of
  the fence the water stops where the survey does.
- **The river landing** is an inference. Olmsted's 1903 plan puts a steamboat wharf on this parcel and the 1905 ground plan prints an
  "Exposition Boat Landing" by it, but no lease or fence line for it has been found, and the landing itself isn't placed.

## Rebuilding
`python scripts/export_gis.py` regenerates the file and its map from the model's working layers; `build_all.py` runs it last.

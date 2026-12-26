# Night lights of the 1905 fair

`python night-lights/scripts/build_lights.py` writes `out/lights.csv`: one row per lamp or bulb (EPSG:2913 ft, elevation on the city datum, candlepower, globe size, basis). `scripts/build_viewer.py` packs it for the fair viewer's Night button. 34,382 lights on 2026-12-24.

- **From the models:** every `globe` or `bulb` already in 12 models' GLBs, one light each.
- **From night pictures (not in the GLBs):** the Government Building group, the bandstand, the Foreign Palace, the Agricultural and Forestry Buildings.
- **basis:** `night` seen lit; `model` modelled from a day picture; `day` a bulb seen unlit in a day photo (stage 2, `scripts/day_sweep.py`); `assumed` carried round to a side no picture shows (backs of the towers and end gables).

Evidence: MCL JWpic-000136 (Government close-up; bulb spacing 2.2-2.4 ft by peak counts, 2.25 used), UW AWC2799 (bandstand, pavilions, whole outline), LoC 2022654027 (Bridge), 2022654029, 2022653977 (reflections).

Guesses: candlepower per lamp (within the PGE contract's sizes), cluster lamps' exact form, pavilion sides away from the lake, light colour (warm carbon-filament, adjusted by eye).

Main entrance (LoC 2022654031, 2022654032): colonnade cornice and lower edge, fire station and tower, range, gate row, ticket booths; the Administration Building's outline and the colonnade's garden side are assumed, the restaurant and press offices are left dark (no night picture). Sunken Gardens fountain (Z01530): hidden bulbs under both rims (globe_ft 0 = glow only in the viewer); the fountain itself was rebuilt from 00761 and Z01530. See out/compare_1905_c.jpg.

The court's level against the Foreign Palace, first questioned from Z01530, was corrected 2026-12-22 (sunken-gardens-model/scripts/court.py). Open: the board fence crosses in front of the ticket booths from the 2022654032 viewpoint, where the photo shows open ground.

Bismarck Cafe (2026-12-22; out/compare_1905_d.jpg): UO PH037 b228 00134 (night) and 00111 (the same bulbs unlit). Dome ribs, turret posts and frieze, veranda cornice, gable, raised middle, west end of the kitchen's eave, veranda lamps, garden arcade; about 1.7 ft between bulbs. Assumed: east side, how the beer garden's wires ran. The awnings were rolled up at night: materials ending `_day` are hidden in night mode. The Esplanade's assumed bollard rail was taken out along the cafe and its arcade (the photo shows open planks). A large street lamp at the photo's left edge is not placed.

## Day sweep (stage 2, 2026-12-22; out/compare_1905_e.jpg)

Bulbs that show unlit in day photos, placed by `scripts/day_sweep.py` (4,486 lights: 2,902 `day`, the rest `assumed`). `day` means the side faces a matched photo's camera, not that every single bulb was seen. The held-back wide night views were not used. (Counts before the small-building check below.)

| Building | Photos | Bulbs | Spacing |
|---|---|---|---|
| Manufactures | UO b228 00126, JWpic-000129 | on a wire under the canopy's edge; two strings up each rounded corner | 1.3 ft (16-17 between bracket pairs) |
| Machinery | b228 00107, JWpic-000125 | curved gable, star window, hood, main eave, the wings' court corners, the wings' cornice on the west ends and court sides | eave 1.4 ft (11 a window bay); cornice 1.3; gable 1.7 by eye |
| Mining | b228 00106, JWpic-000124 | eave, hips, both edges of the corner strips | 1.7 ft (17 over 11.2 roof seams) |
| Oriental | OHS bb000411 | small tower domes and the towers' corners only; the main cornice cannot be judged | 1.7 ft by eye |
| Festival Hall | JWpic-000123, b225 Z01265 | among the cornice dentils; every corner, the re-entrant ones too | 2 ft / 1.9 ft |
| Oregon | OHS ba020847, JWpic-000120 | at every second dentil; the corners | 2.2 ft / 1.75 ft by eye |
| Massachusetts | Olmsted 24, OSU 49-8, b228 00096 | inside the pediment, over the motto, under the cornice; globe clusters at the stair's foot | 1.5-1.6 ft (10 a side) |
| Missouri | JWpic-000114, b228 00110 | curved portico, main cornice, round the corner pavilions' arches (eight each) | 1.8 ft / 2.5 ft |
| New York | JWpic-000112, OHS ba020846 | cornice and both bowed porticos | 1.78 ft (6 a window) |
| New York, terrace | JWpic-000112 (measured), OHS ba020846, A2004-002.789 | under the coping of the lakeside wall, the sloped north end and the low part by the south windows; none on the north end or the grand stair (789) | 1.53 ft |
| New York, terrace east | LoC 2022654010 (pointed out by the author) | under the coping from the corner to the cellar steps' hood; the sloped and low end is behind trees, assumed as on the lakeside | about 1.5 ft, 1.53 used |
| Colorado | JWpic-000115 | nine on wires in the pediment, a few over the name | about 2.5-3.3 ft |
| N.C.R. | b216 00905 | colonnade cornice, small dome's ribs and foot, N C R in bulbs on the flagpole | 1.7 / 1.25-1.6 / 0.7 ft |
| Y.W.C.A. | JWpic-000109 | large globes under the veranda eave | 3.8 ft (2.75 a post bay) |

N.C.R.: 00905 is a later state; b216 00597, earlier, has neither the letters nor the bulbs. The letters (12.4 x 5.2 ft, sized against the small dome) are lights only, with no sign in the day model, and the model's small flag crosses them; the photo's pole runs higher.

California has no outline bulbs in UO PH037 b228 00878 (its front, sharp), only a shaded lamp on a chain before each of the three entrance arches; those are lit (2026-12-23), and one at each side door (north in JWpic-000116, west in AWC2815, south assumed; author).

No bulbs seen, left dark: Coos County, Masonic (the dots are snow guards), Fine Arts, Life-Saving Station, Lincoln Homestead, Maine, Burns Cottage. Eaves and corners rechecked 2026-12-23 in enlargements near the scans' full size. Two are less certain: the Homestead (JWpic-000113) has one small bright dot at the front end of each eave bracket, front and side, read as carved drops, not bulbs; and the Life-Saving Station's close views were taken with men still at work on it, so bulbs could have come later. Fine Arts is a coarse halftone. Washington was added later from night views.

**American Inn (added 2026-12-23; first missed):** UO PH037 b228 00052 and 00054 and b216 00930 show the bulbs unlit: on the pavilions' hips (2.1 ft), drops under their eaves (3.7) and under the gables' rakes and foot (3.9), under the range cornice (1.7) and the portico cornices (1.6), sockets up the pavilions' corners (1.3). UW AWC2841 (fireworks, night) shows a building outlined this way at its left edge, taken as the Inn (not camera-matched); its bright line at the veranda's edge has no bulbs by day, so 2 ft is by eye. West side, back and side verandas assumed. 00052 looks printed in reverse: its side porch stands on the right, and only the east side has one.
### Small buildings (2026-12-22; out/compare_1905_f.jpg)

Lights now total 25,829.

| Building | Photo | Bulbs | Spacing |
|---|---|---|---|
| Police row | UO b216 00865 | ridge, hips, under the eave | 1.5 ft (measured against the bays); back and north end assumed |
| Administration Restaurant | PDX A2004-002.768 | under the cornice; eight down each inner pier | cornice about 1.7 ft (30 across the front), piers 2 ft; other sides assumed |
| Administration Building | same | eave drops on the west and north sides, assumed before | 2 ft; the rest of its outline still assumed |
| Press offices | UW AWC2782 | under the eave on the court side | about 2.1 ft; backs left dark |
| Roast beef stand on the Trail (f221) | UO b216 00653, 00652 | hung under the front beam | 12 a bay |
| Peninsular Restaurant | b216 00484 | a drop bulb in each veranda bay | south side assumed; 4.3 ft drop by eye |
| Hospital | JWpic-000164a | no bulbs on it; its two cluster lamps and pedestal lamp moved from the review page into hospital.glb | |

No bulbs seen, left dark: Hungarian Chalet (bb000403 at full size), Majestic Ranges, Rest Pavilion (its six modelled globes stay), pagoda by the Oriental, water tanks (b228 00015). Dancing Pavilion: dots along the eave in JW113 may be roof seams; left dark. Roast beef stand f48 by the Missouri Building: no photo shows its beam; left dark.
Lamp posts: the bandstand, Esplanade and promenade lamps line up with bb000403 from its matched camera. No full count of the grounds' lamps was made. The Trail's modelled bulbs were not recounted.
The photo of the Administration Restaurant shows three bays across the front; the model has four.

The contract's underwater lamps along the Bridge are not placed.

Spray lamp refitted 2026-12-22 (building-kit/furniture.py): crown width 0.49 of the height (photos 0.48-0.50), 27 globes (6, not 5, in the bottom ring), narrower saucer, smaller globes; see out/lamp_1905.jpg.

Open: the bridge arches glow brighter inside in 2022654027; the Grand Stairway's lamp pairs do not line up with AWC2799 (layout or camera solve).

Foreign Palace, Agricultural, Forestry (2026-12-22; out/compare_1905_b.jpg):
- Foreign: UO PH037 b228 Z01530 and UW AWC2801 (portal), Z01529 (north corner), b228 00136 (from the lake), LoC 2022654028. South-east end and south-west hall eave assumed. The model's portal was refitted to Z01530 (17 ft towers, stepped arch 41 ft across at its inner ring, three doorways, two cornices, gallery of 3 x 5 arches). Porch depth 4.2 ft is limited by the hall wall. The hall eave sits 3-5 ft higher in the model than Z01530 suggests; left alone.
- Agricultural: LoC 2022654031, 2022654032, b228 00136. North-east side assumed. Model corrected: 12 dome ribs (was 16) turned 15 deg, tiered lantern, roof pitch 32.2 deg (was 25). The deck corner comes from JWpic-000130 and 2022654032, which agree within about 1.5 ft across.
- Forestry: UW AWC2800; bulbs seen by day in b228 00113. South-east end and north-east side seen (the road and lawn fit that corner only); the other two assumed. Bulb spacing 2 ft by eye.

Camera solves: AWC2799 E 7636500 N 690283 el 74.5, fov 19 deg (building and bandstand points within 6 px of 1013). JWpic-000136 used a shifted lens; errors up to 39 px of 2217.

## Test against the wide night views (2026-12-22)

Five wide views that had been held back were matched with a camera and compared building by building (LoC masters in `sources/loc/stereographs/full/`):

| view | camera (E - 7636000, N - 689000, ft) | fit |
|---|---|---|
| 1s46397u (2022653978), from Willamette Heights | 14, -948, el 321 | about 5 px |
| 1s46396u (2022653977), from the Government side | -345, 3382 | about 6 px in the middle; the left third reads 10 to 25 px low, so no heights were taken from it |
| 1s46473u (2022654054), from the bridge | -713, 2760 | four points only |
| 1s46449u (2022654030), from the Washington Building's lake porch | 222, 916, el 123 | 5 to 30 px |
| AWC2804, from the head of the stairs | 478, 1261 | about 5 px of the 768 px print |

Confirmed: Foreign, Agricultural, Forestry, the entrance group and Administration Building (ridge, hips, eave), police row, Manufactures, Massachusetts, Oregon, Festival Hall's front, Utah, the Government group, the bandstand, the bridge, the Bismarck and the chute's hoops.

Wrong, and fixed (basis `night`; sides on no view stay `assumed`):
- Oriental: the main cornice, the pavilions' corners, the great arch and the arch in it, a line low on each flank of the vault. The great arch springs about 15 ft wider in the photo than the model's; the bulbs follow the model.
- Washington: was dark. Cornice all round, corner strings.
- Idaho: was dark. Gable rakes, ridge, twin peaks, porch eave.
- New York: hips, corners, east wing.
- Mining: the roof has a flat deck about 130 x 28 ft at 54 ft, not a ridge at 58; refitted from the day photos (`mining-model/scripts/deck_fit.py`). Deck edges and hips lit; the two cross hips over the entrance show their bulbs by day (JWpic-000124).
- Machinery: roof hips and the flat top's edge (one end seen, the rest assumed).
- Machinery's wings (found 2026-12-25, author): the cornice of the north wing's west end is lit in 1s46397u, from its north corner to where Festival Hall hides it. JWpic-000125 shows the unlit bulbs on both wings' west ends and court sides. The outer sides are on no photo and are left dark; the wings' outer corner strings stay assumed, and the north one does not show in 1s46397u.
- Festival Hall: its stage end looks dark in 1s46397u; the model keeps the assumed cornice there (author).
- The Chutes: the lift house's eave and platform. The Blue Grotto's front (rows and spacing by eye).

Seen but not placed:
- about 25 globes on the slope below the Washington Building (1s46449u): their depth cannot be fixed from one view.
- the path lamps at the south-west (1s46397u). The row over the water and the gate booths are placed: see the next section.
- a large three-word electric sign on the far shore, outside the fair; not read.
- the two water tanks stand about 15 ft right of the model's and lower in 1s46397u.
- the Cash Register pavilion's dome is dark in 1s46397u; the model shows the later state of UO b216 00905.
- Not matched: 1s46398u, AWC2802, 2803 and 2841, UO H00520, Z01531 and 00879 (looked at; nothing in them contradicts the model).

## Lake wall and Thurman Street gate (2026-12-22)

- **What the row over the water is:** the day view from almost the same spot (LoC 2022653974, 1s46393u) shows a tall white board wall standing in the lake. The bulbs run along near its foot, on the fair's side. Model and measurements: `lake-wall-model/`.
- **Bulbs:** 281, one line 5.5 ft above the water (half the gap to their reflection), from the free north end for 701 ft, as far as 1s46397u shows them. They stop somewhere behind the Foreign Palace's tower; past it the wall is dark. They run together in the photo, so the 2.5 ft spacing is by eye.
- **Gate booths:** the porch building, the ticket booth and the frame entrance were already in `fine-arts-model/`. 106 bulbs under their eaves, about 2 ft apart (two bulbs show separately at the west end). The frame entrance's north side is assumed.
- **Lake reflections:** the mirror is now sampled slightly blurred, and no longer picks up light from below the mirror point. Before, one thin level line broke into specks and showed on the water behind the wall.
- Compare: `out/compare_1905_h.jpg` (day left, night right).

2026-12-23: 30,408 lights. Added lamps-model (promenade, park and road lamps) and small-buildings-model (the five American Inn cluster lamps were modelled but dark).

2026-12-23, later: 30,370 lights, with the Government court's lamps and the globes in the trees below the Washington Building (lamps-model).

2026-12-23, later still: 32,827 lights, with the American Inn's outline bulbs (2,268: 917 `day`, 207 `night`, 1,144 `assumed`).

2026-12-23, last: 32,833 lights, with the California Building's six doorway lamps.

2026-12-25: 34,693 lights (34,382 before), with 311 bulbs under the Machinery wings' cornice.

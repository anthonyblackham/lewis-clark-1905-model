# Lake front, 1905: bandstand plaza, Band Stand, Esplanade, Grand Stairway

Parametric model of the lake front below Columbia Court, built in this order (author, 2026-12-14):
1. The bandstand plaza and the Band Stand.
2. The Esplanade.
3. The Grand Stairway up to the Sunken Gardens.

## Frame
- Defined in `scripts/frame.py`: the Sunken Gardens' axis, with the origin at the bandstand's centre (gardens z = -819.7).
- X points northeast, Z southeast up the stair, Y up from the plaza deck (21 ft).
- The Sanborn bandstand sits 1.2 ft off that axis: the stair, the bandstand and the gardens are one axis.

## Sources
- **Traces:** the author's walkway / esplanade trace (`qgis/walks.gpkg`) and the Sanborn footprint f140.
- **Plans:** Sanborn 1905 sheet 1, the Official Ground Plan and the Schiffers plat, clipped by `scripts/clip_sources.py` (QGIS python) and drawn in the model frame with the traces by `scripts/plan_views.py` (`review/`).
  - The ground plan shows the stair's flights, landings, the road crossing and the semicircular basin above Gray Boulevard.
  - The Schiffers plat has the planned (not built) bandstand circle 50 ft up the slope.
- **Photos:**
  - UO PH037 b216 00891: the Band Stand close up;
  - 00922: the Grand Stairway from the bandstand, Apr 1905;
  - 00074: up the stair at fair time;
  - 00027: down to the bandstand;
  - 00870 (Mar 21, 1905; `sources/uo/PH037/ph037_b225_00870_*`): the whole hillside from Government Island, looking straight up the axis. The author picked it as the best view of the topography and paths. It shows:
    - the lower shore walk;
    - a long level terrace walk about a third of the way up;
    - walks curving up from it to the Agricultural Building (left) and the Foreign Exhibits Building (right);
    - an arc walk on the right falling to the shore;
    - the stair: the upper flight to the Columbia Court balustrade, a landing with lamp posts, the semicircular balustraded basin, and the lower flight still in scaffolding.
    It is the camera-match target for the hillside grading and its walks.
  - **"718 Government Island from Agricultural Bldg. Feb. 2d, 1905"** (author, `data/ref/`): the bandstand fill before it was planked. It shows:
    - a flat earth pad with rounded grass-sloped edges down to the beach;
    - a plank walk crossing it diagonally;
    - the long esplanade deck on piles along its lake edge;
    - the curved white staff wall with end piers on the landward side, and the foot of the stairway balustrade at the far right.

## Built so far
- **Plaza:** the trace's part round the bandstand, planked, rising from 21 at the lake to about 25 at the bandstand and 27.3 at the stair's foot (`frame.plaza_level`; measured along the west wall in UO b225 00025, 2026-12-23; it was flat at 21). Staff edge walls. The open sides have round staff bollards (4.4 ft, domed tops; 3.2 until 2026-12-23) with two pipe rails, and every second bollard (22 ft apart; every third until 2026-12-23) carries the **cluster lamp**.
- **Cluster lamp:** a new shared template, `building-kit/furniture.py` `cluster_lamp` (from the author's close-up of 00891). A post out of the bollard carries a central ball with scrollwork and a finial, and six looping arms 60 deg apart, each hanging one globe (6 arms, 6 globes: the author).
- **Band Stand** (re-measured and rebuilt 2026-12-23). The Sanborn's dashed octagon (42 ft) is the **column line**; it was first taken for the eave, which made everything about a third too small.
  - Method: `small-buildings-model/data/band_joint.py` solves UO b225 00025 and b216 00891 together. 00025's camera is held by the Government Building, the plaza wall and the ticket office, not by the bandstand. `band_checks.py` has the columns, slope, posts and people; `band_heldout.py` tests AM00165, which was not used: size factor 1.04-1.05 (1.55-1.62 before). Good to about 5%.
  - Across the flats: podium 46, columns 43, eave 57, attic 46 ft.
  - Above its foot: podium 4.9, column tops 22, eave 24.4, attic 28.7, dome 42, finial 50, centre pole 69 ft; a flagpole on an urn at all eight corners (00891), to 52 ft.
  - Steps on the lake side with solid cheek walls (bb000403); width and count assumed.
  - The lower stair was rechecked against it the same day: see 'Grand Stairway re-measured' at the end.
- **Ticket office:** the launch ticket office on the Sanborn's 'Office' footprint (f138, 9 x 9.3 ft) at the plaza's lake end, facing the bandstand. From the author's crop of 00891: a white board booth with a dark ticket window between two fare boards, a cornice with a low hipped roof, the 'TICKET OFFICE / LAUNCHES, GONDOLAS & ROW BOATS' sign along it (lettering as blocks), and urn lanterns at the front corners. Its heights are read against the people. The striped awnings either side belong to the landing sheds and are left out.
- **Esplanade** (2026-12-14): the rest of the author's trace, which the Official Ground Plan labels "Lake Shore Esplanade" end to end. Levels come from a centreline along the Sanborn readings in `data/model_structures.csv` and `notes/building_layer.md`:
  - **West leg**, Boat Landing 83 by the American Inn to the Trail head at the Bridge of Nations: on piles, water both sides. It runs at 21, then ramps up to the Trail's 30. The ramp is placed 200-110 ft before the bridge base, mirroring the bay arm, and is **assumed**.
  - **Bay arm**, round the bay behind the Bismarck Cafe and the Trail's rears: on piles at 30 along the Trail's head, then a stair down to 21 beside the Bismarck's beer garden (corrected 2026-12-22 with the Trail; it was a 90 ft ramp on the south leg), level from there into the plaza.
  - **Shore leg**, east of the plaza toward the Hungarian Rest.: on fill at 21, with staff walls. It is graded into the terrain (`grade_polygons_2913`; the sloping plaza is in `profile_polygons_2913`).
  - **Edges:** plank deck with a fascia and piles to below the water (lake 18) on the pile-built parts. Bollards every 20.5 ft with pipe rails, and a cluster lamp on every 2nd (three photos, 2026-12-23; see lamps-model/README.md). Gaps where the Bridge of Nations and the Trail meet it and along the Bismarck Cafe and its arcade (UO PH037 b228 00134, 2026-12-22); no bollards on the shore leg's landward side or at the trace's two open ends.
  - The Esplanade uses the lighter cluster lamp (`lod=1`, 896 triangles against 2,244) and lighter bollards; the plaza keeps the full ones.
- **Grand Stairway** (2026-12-14, `scripts/stairway.py`): on the gardens' axis from the plaza's back edge to Lake View Terrace. Its order comes from the ground plan, its sizes and levels from camera matches of 00922 and 00870 (`scripts/camera_match.py`, `data/photo_points.json`, `data/stair_fit.json`):
  - **Forecourt walk:** from the plaza (21) through the "terraced slope for seats", rising to 27.3.
  - **Lower flight:** 26 steps (00922's count) of 6 in on 12 in treads, z 79.5 to 105.5, from 27.3 up to Gray Boulevard (Sanborn circled 40), 28 ft wide, solid cheek walls. Urns stand on its foot pedestals and spray lamps at its head.
  - **Staff parapets:** straight out along the flight's head, then a quarter-circle turn back to end lamps at x ±41, z 116 (00922; the white curved wall of 00718).
  - **Gravel boulevard** across the axis.
  - **Viewpoint, court and twin flights** (after the author's review and plan sketch, 2026-12-15; the first builds had a semicircle with flights rising the wrong way, then a square block with straight flights that went nowhere):
    - **Viewpoint:** a semicircle, radius 14, jutting from the upper level (48), its front on the axis at z 202.5 (fit; Sanborn's dashed edge ~195). A staff wall with two medallions, a balustrade round its rim, corner pedestals.
    - **Sunken court:** at the boulevard's level (40), wrapping round the viewpoint between the flights, closed in front by a low curved plinth (where the car stands in 00922).
    - **Twin flights:** 16 winders each (6 in risers) from lamp pedestals at their feet (x ±43, z 199.5) wrapping back and in onto the upper level beside the viewpoint's back corners (z ~226). Each tread spans from the inner balustrade to the outer wall.
  - **Cross road** behind it at 48 (00922 48.2; people stand on it in 00870 at ~48.5).
  - **Upper stair:** 28 ft wide, 6 in risers on 12 in treads (as the lower flight).
    - flight of 20 to a platform at 58 (00870 ~58.6; its lamps at z ~294 in 00922);
    - flight of 18 to the round landing at 67 with side bays (00870 66.8);
    - one long flight of 37 to the head on Lake View Terrace (85.5) at z 385. 00922 fits 385, and the people standing there are 17 px tall, about 400 ft from the camera.
    - a top landing flaring to the terrace.
  - **Lamps:** 14 spray lamps (`lod=1`, 5,840 triangles each) at the landings and flight heads.
  - **00922's camera:** above the bandstand's dome, a little to one side (52 ft city datum, x 12 ft), fov 44.6°, 14 px rms.
    - Anchors: the Agricultural dome finial and the Foreign Exhibits towers and corner (their models).
    - The tread can't be separated from the camera's distance: 12 in treads put the camera on the bandstand, as the photo's title says. Fitted freely, 0.7 ft treads would put it 30 ft up the forecourt.
    - The parts near eye level (the twin flights' lamps, the landing lamps) give little depth.
  - **00870's camera:** out on Government Island (~25 ft, z ~−1,380), 4.4 px rms on the stair, the dome and the towers. It sees the stair head-on, so its rows give the upper levels, which held within ~2 ft through every variant of the fit.
    - Weakly held: its points bunch near the stair, so yaw trades with the lens shift. The overlay drifts away from the stair, and the Esplanade's shore leg runs off it.
    - The Agricultural Building's corners would not fit (marked off).
  - **Still assumed:** the upper risers and treads, the landings' lengths, the twin flights' sweep, the side bays and the flare.
- **Hillside grading:** `placement.json` `profile_polygons_2913` (new in `scripts/terrain_cuts.py`).
  - Gray Boulevard at 40 (from the parapets) and the cross road at 48 run across the slope (±260 / ±200 ft); Lake View Terrace is at 85.5.
  - The stair corridor (±46 ft) is graded to the stair's walking surface less 0.5 ft.
  - The review page shows that graded ground as its own 'ground' mesh. Both fair viewers drop it and grade their terrain from the same placement.
- **Hillside walks, DRAFT** (2026-12-15, `scripts/walks_draft.py`, for the author to correct in QGIS): `qgis/walks_draft.gpkg` layer `walk_lines` (the author's `walks.gpkg` schema; their own file is never written).
  - **Method:** the Official Ground Plan has the walks but is pictorial on this slope (its Agricultural front is drawn ~175 ft wide against ~350). So it is rubber-sheeted (thin-plate spline, `data/walk_plan.json`) onto control points: the camera-matched stair, the bandstand, Gray Boulevard's edges (Sanborn), the gardens' end and the two buildings' front corners. The walk centrelines are traced on it.
  - **Check:** drafted walks are draped on the pre-fair ground and projected into 00922 (`review/walks_draft_photo.jpg`); `review/walks_draft_plan.png` puts them over the Sanborn. Picking walks in the photo and projecting them onto the ground does not work here: they lie at the camera's eye height, so the rays graze the slope (0-3 degrees).
  - **Walks:**
    - the cross road (48) as one diagonal road, climbing NE and running SW to the roundabout;
    - Tonquin, down from it to Gray Boulevard;
    - walks from the platform (58) and the round landing / head up to a junction each side below the terrace;
    - from each junction, walks down to the road / roundabout and (SW) up to the terrace.
  - **Confidence:** medium for the four that land on bands in 00922, low for the rest. Widths are guessed. The far ends' levels are from the pre-fair DEM, while the terrace was filled up, so they read low there.
  - **Not drafted:** the Sanborn's dashed double line straight down the slope at x ~-230 (a walk or only the water pipe?).
- **Hillside walks, DRAFT v2** (2026-12-15, `scripts/walks_870.py --v2`): `qgis/walks_draft_v2.gpkg`, redrawn from the author's four lines on 00870 (`data/ref/870_user_walk_sketch_2026-12-15.webp`, guides in `data/walk_sketch_870.json`). Each line crosses one stair level: the round landing (67), the platform (58), the cross road (48) and Gray Boulevard (40, the author's own trace).
  - **Method:** the sketch is registered to P870 (SIFT homography). A plain camera on the axis 1382 ft out reads each point's bearing, and its row gives the height, calibrated on the three crossings (within 1 ft). The point is placed where that height meets a smooth slope. The slope runs from the author's Gray trace up to the terrace edge at z 430, with the stair's own rise shape. 00870's full pinhole fit (lens shift 0.47) bends bearings off the stair, so it is not used here. The plain camera puts both ends of the sketched Gray on the author's trace.
  - **Check:** `review/walks_v2_plan.png` (over the ground plan warped to true positions, `review/groundplan_true.png`) and `review/walks_v2_922.jpg`. NE side: on 00922's bands. SW side: the cross road's lower half runs below the road with the carriage in 00922, probably 30-50 ft too far down the slope. The sketched Gray reads 4-6 ft low there; a 5 ft ramp correction is applied.
  - **Up-slope positions are +-20 ft** (they rest on the assumed slope); the bearings and levels are firm.
- **Assumed:** the podium steps (lake side).

## Open
- **The fill:** the plaza is mostly on earth fill (the Sanborn's "partly planked"), with the esplanade deck on piles along its lake edge (photo 718). Model its sloped grass banks, and the curved staff wall (00891) with the lawn below it, as part of the hillside grading in the stairway step.
- Which plaza edges really have bollards and lamps: the edge toward the slope may be a step or wall instead.
- **Camera matches:** 00027, 00074 and 00891. 00870's camera could be tightened with anchors on the right (other finished buildings).
- **Esplanade checks:** the west ramp's place, boat landings 47 and 83 (not modelled), lamp spacing; camera-match AM00165 / Z01531 (bandstand, landing, Esplanade and bridge in one frame).
- In the fair viewer the Esplanade replaces the model_structures.csv esplanade rows (fill and pier blocks).
- **Left out:** the striped seating shelter, the landing sheds with their striped awnings, and the reviewing tent.
- **The flared white column** in the lake east of the Government Building, once read here as a fountain's standpipe, is the model lighthouse: see `lighthouse-model/`. The burst of spray or smoke in Z01503 is something else, probably an explosion on the lake.

## Run
```
python scripts/build_lakefront.py     # out/lakefront.glb + out/placement.json
python scripts/build_artifact.py      # out/artifact/ for the review page
```

## Hillside rebuild (2026-12-22, from the author's lantern slide)
Replaces the upper stair, slope and walk placing described above.
- **Upper stair** (`stairway.py` UPPER): 12 risers to a short landing (54), 16 to the platform (62), 15 to the round landing (69.5), 32 to the terrace, head at z 444 (was 388). 0.9 ft treads. Slide, 00922 (14.7 px) and 00870 (4.1 px; it alone reads the round landing at 67) agree; the author's traced walks cross at z 401, 335, 237.
- **Slope** (`slope1905.py`): levels from the slide crossed with 00870; the 1902 survey west of the stair. +-2-3 ft, +-15 ft up the slope.
- **Walks**: the upper ones are the author's trace (`hillside.traced()`, read only). `walks_v3.py` drafts only three below the boulevard -> `qgis/walks_draft_v3.gpkg`.
- **Terraces** (`terraces.py`): four long turf steps each side of the stair, the bench bank (3 paths, 11 benches, 8 wooden steps), lamps, young trees, balustrade, shrub beds, two pedestals.
- **Ground plan**: the Helmert `_modified_test.tif`, pictorial only.
- **Assumed / open**: planting sizes and most positions; statues (plain urns on pedestals), the bear group and the west slope's shrubs are not modelled; the road before New York's stair dips to ~50.5 (its own photos put the stair's foot at 49, the survey says 55, the Sanborn 62); the diagonal walk's foot is eased down between the slide (~42) and the Hungarian Restaurant's ground (~30); both low walks stop where the slide's view ends.

## Terrace corner (2026-12-22, supersedes the corner described above)
Measured from three photos (`../corner-study/`): bench bank moved ~40 ft from the Utah side; long steps 4, 5, then 6 rows; diagonal walk down to ~30 ft behind the Hungarian Restaurant; 11 benches, 10-riser wooden steps, 4 lamps, 5 saplings. Good to ~10 ft. `scripts/fair_rest.py` now cuts drafted walks where the turf steps draw. Comparison: `review/terrace_corner_photos_vs_model.jpg`.

**Ramp (2026-12-22, later):** the diagonal walk is one gravel ramp, 9 ft wide, 53.6 to 30.9 ft (`terraces.py` RAMP; `walks_v3.py` reads it). The long rows ease to its level over their last 15 ft and, like the bench paths, end flush in its edges (OHS bb000403; `review/terrace_ramp_photo_vs_model.jpg`). The New York stair now meets the boulevard at 53.55 ft, which supersedes the road-dip note above.

**Road and lower walk (2026-12-22, last):** the road curls round Utah's lawn and along its north side; the walk from the wooden steps falls 48 to 21 ft to the Esplanade's end by the Utah booth, with one curved grass bank between (`terraces.py` BOWL_TOP / BOWL_FOOT / LOWER_WALK / MOUTH, `walks_v3.py` UTAH_ROAD). No path to the Hungarian Restaurant. Evidence and assumptions: `../hillside-study/path_ends/`. Checks: `review/utah_knoll_photo_vs_model.jpg`, `review/wooden_steps_photo_vs_model.jpg`. Utah's graded bench (`utah-model` BENCH) was widened to carry the road.

**After the author's markup (2026-12-22):** the road runs hard against Utah's north side deck to the building's back corner (`walks_v3.py` UTAH_ROAD); the head of the wooden steps is one gravel mesh across to the road (`terraces.py` HEAD_ROAD, `head()`). Added the gravel walk from Utah's front steps to the road, 10.5 ft wide (MCL JWpic-000117). The same photo puts the road's lawn edge about 34-37 ft out from the porch columns there; the model has it at about 27 (not changed: the bank's crest limits it).

**Statues (2026-12-22, `building-kit/statues.py`):** Lewis (west) and Clark (east) at the outer ends of the Lake View Terrace balustrade (JWpic-000139, 000140 and the author's photo tags).
The Pioneer Seeking Shelter from the Storm (JWpic-000143) stands about 200 ft west of the stair, where the official ground plan prints STATUE (moved 2026-12-23; it was beside the stair). UO AM00165, b225 00025 and b228 00002 show it from behind and City Archives A2004-002.999 from the west; good to about 25 ft. The object beside the stair in those photos is a large carved urn on a block, now built with its relief left out. The Cowboy at Rest was never here: see cowboy-model/.

Railed timber steps west of the urn (`terraces.py` `loop_steps`; re-placed 2026-12-23, about 20 ft up the slope from the first, one-photo position): solved from UO b225 00025 and Portland Archives A2004-002.781 together, both within about 5 px. They drop west-north-west (about 287 deg) 8 ft in 25, 6.6 ft wide, from the lower edge of the loop road to the walk that starts at their foot; good to about 5 ft. Tread count and rail height are estimates.
The loop road, 20 ft wide, and that walk are drawn by `loop_road.py` where the two photos have them, up to 25 ft down the slope from the author's trace and in the same layout; the trace is not touched ('replaced_walks_2913'). The road's last bend up to the terrace comes from UO b225 00025 alone, good to about 10 ft.
A2004-002.781 also shows a second pair of rails about 80 px (of 1600) to the right of the first, with no walk at their foot. UO b225 00025 does not show them. Not modelled.

**Boat Landing steps (2026-12-22):** the strip in front of the plaza (BOAT_STEPS) is cut out of the deck; the steps are in `small-buildings-model/`.

## Stairway ground rework (2026-12-22, author: gravel not grass behind the top railing; the lower part looked pasted in)

Supersedes the forecourt, the flare at the stair head, the separate boulevard / cross-road gravel boxes and the statues' old places.

- **`scripts/surfaces.py`:** the gravel round the stair (upper terrace, court, cross-road level, bay at the foot) goes out as `roads_2913`, so the fair walks draw it: one colour, curved joins, no overlapping boxes. `gravel_on_fill_2913` is the part of the foot bay on the plaza's own fill; `scripts/fair_rest.py` reads it.
- **Terrace (b225 00912, 30 Mar 1905):** gravel to one smooth balustrade (radius 145 ft, |x| 17-124), a spray lamp on every other pedestal, Lewis at its end. Clark's side is mirrored.
- **Court and flights (00922, b225 00799, AM00165, b228 00027):** lamps on the cheeks' heads and the viewpoint's corners, urns where the cross road enters and at the upper stair's foot.
- **Seat rows (00922):** the last 14 ft beside the stair (`EASE`, terraces.py) sink into the bank.
- **Plaza rail:** none along the back, where the gravel runs in to the stair.
- **Assumed:** the foot bay's sides (Sanborn shows only the dashed bay), join radii, the terrace's east half and its sides past the statues, the 14 ft.
- **Open:** in the matched 00922 view the lower flight reaches about 100 px (of a 1,600 px frame) lower than in the photo; not changed. The Foreign Palace's northwest loggia looks 5-11 ft deeper set in 00912 than modelled.

Promenade and corner lamps moved to `../lamps-model` on 2026-12-23.

## West of the stair: path, grass, road (2026-12-23, `scripts/promenade.py`)
Gray Boulevard was drawn 36 ft wide all along. Portland Archives A2004-002.781 (taken from the Shoot the Chutes tower's platform; camera `data/cam_781.json`: e, n, z, yaw, pitch, roll, focal px at 1600 wide) and UO AM00165 show, for about 370 ft west of the court: a 6 ft gravel path on the terrace edge, a grass wedge with a row of young trees and lamps WS1-WS3, and the road from the stair's upper level (the author's traced cross road). They join about 435 ft out. East of the stair the boulevard stays wide (the lantern slide).
- **Held:** the path's front stays within 2 ft of the lake edge line over 420 ft. The road reads 0-10 ft uphill of the trace; left on the trace.
- **By eye:** how the court's gravel narrows into the path; the trees' even 21 ft spacing.
- Two traced park walks stopped short of the road; `links()` joins them (author's file untouched).
- **Turf steps:** three rows run on to 415 ft west of the stair in the photo, ending at a gravel track down to the lake. The roofing kiosk (f158, June 1905 Sanborn) isn't there yet; it was put on their last 30 ft. The model has the kiosk, so the rows stop at its floor (383 ft) and the track is left out. The fourth row stays at 330 ft: its end isn't seen. No photo found of steps and kiosk together.
- Check: `review/promenade_west_photo_vs_model.jpg`.

## Grand Stairway re-measured (2026-12-23, supersedes every stair position and level above)
Three photographs solved together: UO b216 00922, b225 00025 and b228 00027 (`scripts/stair_tri.py`, `stair_tri3.py`). The lamps and urns are mirrored pairs whose x, level and z are free; residuals 1-2 px, a few up to 6. The bandstand is not used, and comes back at 0.999 of its modelled size in 00027. 00922 was taken from the edge of its eave (eye 55 ft).
- **What was wrong:** the old fit was hung on a camera assumed to stand on the old, too small bandstand's roof.
- **Lower flight:** z 109.3-135.3 (was 79.5-105.5), 26 treads of 12 in as before, 29.6 ft wide. The foot urns are 4.6 ft across the lip on 6 ft pedestals.
- **Court:** 40 at the flight's head to 42.2 at the twin flights. Parapets are quarter ellipses to end lamps at x 48.4, z 157.4.
- **Viewpoint:** a shallow arc, radius 18, floor 48.8; twin flights' feet z 212.5, lamps x 47.9.
- **The cross road crosses the stair above the first upper flight, at ~55, z 260-298** (`stair_road.py`; the ground plan draws the same order, and the 1902 survey has these levels there). It was modelled below that flight, at 48. The author's trace crosses at z 237; it is left alone, and `hillside.road_true()` moves the model's copy up to 42 ft up the slope, blended back to the trace by eye 160-250 ft out.
- **Upper stair:** 14 risers to the road, 19 to the platform (64), 15 to the round landing (71), 32 to the terrace: about 5 1/4 in each.
- **Kiosk** (small-buildings-model `dome_kiosk`): moved ~33 ft to (78, 167) by the same camera.
- **Checks:** `stair_overlay.py <dir>` draws the build on 00922 and 00025.
- **Open:** 00922 reads the stair's head at ~89.7 against the Sanborn's 85.5 (kept). Assumed: the twin flights' sweep and riser count, the round landing's bays, the road's blend. `camera_match.py`, `data/stair_fit.json` and `cams.json` are the old fit.

## Upper stair, its landings and walks (2026-12-23, supersedes the upper stair above)
From Portland City Archives A2004-002.781, UO b216 00922, the author's lantern slide, UO 00799 and MCL JWpic-000134 (the April picture again). `scripts/stair_top.py` solves 781 and 00922 together.
- **Stations (z):** platform to 379, 15 risers to 396.5, round landing to 446.5, 32 risers to 477. The top flight and terrace rail moved about 33 ft up the slope.
- **Round landing:** two half-round bays, open to the landing, each from the front lamp back to a low end block. The upper walk comes in behind the blocks.
- **Ground:** the slope beside the stair was graded for the fair, in shelves, one at each landing (`slope1905.shelves()`): full to 60 ft either side, gone by 150. The 1902 survey takes over beyond.
- **Walks** (`loop_road.py`): moved off the ground plan's trace onto those shelves. East of the stair a wide diagonal climbs from the platform walk to the upper walk. The author's trace is untouched.
- **Urns:** the carved urn west of the stair has a twin on the east lawn; its place is the mirror of the first, about 10 ft either way.
- **Kept from the Sanborn:** the levels (64.3, 71, 85.5). Both photographs read higher; most of it was an error in the camera (below), 2-4 ft remain at the head.
- The 12 lamps along the upper flights and the terrace rail in `qgis/lamps_draft.gpkg` were moved to these stations on 2026-12-24 (33-35 ft; the author approved).

## Hillside slope and walks redrawn (2026-12-24, supersedes the strips, the loop road, the round junction and the walks above)
From Portland Archives A2004-002.781 (June) and MCL JWpic-000134 / UO b216 00922 (4 April) together.
- **Camera error fixed** (`scripts/stair_top.py`): 781 had been held by the flagpole tips of the Foreign Exhibits' towers as if they were roofs, and by one tower taken for the next. With the roof peaks and the Agricultural Building's windows, the two photographs' sight lines pass within 2.3 ft of each other at the wooden steps, the fork and the Pioneer, who comes out 4 ft from his place. The stair stays (its stations moved 4-6 ft).
- **Walks** (`loop_road.py` WALKS): smooth curves, drawn as one surface with every inside corner eased. West: one thin walk to the head of the wooden steps, opening into a wide one up to the terrace; one S-shaped walk from their foot to the road, with a thin level walk joining it; a loop round the Pioneer; three links to Virginia Avenue. East: a wide diagonal, and a curved walk down to the road in place of the straight one on the plan. The round junction and four other traced links are not in the photograph and are left out. The author's trace is untouched (`replaced_walks_2913`).
- **Slope** (`slope1905.py`): one smooth surface on a 4 ft grid (placement `grid_surfaces_2913`, new in `scripts/terrain_cuts.py`) in place of overlapping strips. Walks, road, landings and terrace edge hold their levels; the turf between is the smoothest surface through them, leaning on the 1902 survey in the west, the slide's levels in the east, and level shelves close beside the stair.
- **Cross road:** 25-40 ft up the slope of the trace from the stair to x -330, both photographs; let back to the trace by the promenade.
- **Good to:** about 10 ft beside the stair, 25 ft in the park corner, which 781 alone shows, end-on. Virginia Avenue keeps close to the trace there, clear of the trees with the globes (A2004-002.999).
- **Widths** from both photographs: thin walks 6-7 ft, the S-shaped walk 8-13, the wide pieces 14-20, the road 15.
- **Assumed:** widths to a foot or two, the east road's loop back to the terrace (the plan alone), the levels between walks.
- **Terrace edge (later on 2026-12-24, the author's reading of A2004-002.781):** past the statues of Lewis and Clark the lawn now climbs to their own line (z ~526) on both sides, not to the ground plan's (z ~490). AP/16793 agrees: it was taken from the grass above the upper walk. `surfaces.bank()` cuts the gardens' gravel back to it, `slope1905.crest()` grades to it, and the walks at both ends run on up to the gravel. The Buffalo Dance moved onto the lawn below the upper walk (`../buffalo-dance-model`).
- **The terrace's east corner from three photographs (2026-12-24):** LoC 2022653980 (a stereograph from high over the lake, pointed out by the author), UO PH037 b229 00460 (from the lawn below the terrace) and UO PH037 b144 H00522 (from the lake), solved together with seven points they share (`data/cams_east_corner.json`; held by the Agricultural Building, the Y.W.C.A. and the stair's lamps). A first redraw from the stereograph alone (`data/cam_st980.json`) put the road's bend, the lower walk and the Buffalo Dance 35 to 60 ft too far west, along its own line of sight. Now all three pictures agree within a few feet: the road climbs across the lawn to a sharp bend by the New York Building and back up to the terrace (`hillside.ROAD_EAST`), the lower walk and the walk up past the statue (`loop_road.py`), the terrace at 86 to 87 ft out to the domed stand.
- **Walk to the New York Building's south portico:** LoC 2022653980 shows a narrow walk from the road's bend to the building's near corner; its end is out of sight there. It is drawn curving to the foot of the portico's steps (author, 2026-12-24), where it met the building is assumed.
- **Flagstaff, domed stand, flower bed (`terrace_corner.py`):** staff about 180 ft, 2.2 ft thick at the foot, leaning slightly; stand about 10 ft across and 18 ft high, eight sides, striped awning. Colours, the stand's back and the bed's outline are assumed. A2004-002.781 (June 1905) does not show the staff, so it went up later that summer; by the photographs with flags at half-staff it stood, perhaps in early July.
- **Lake View Terrace by the Agricultural Building** is gravel as wide as on the other side of the stair, as the author's trace has it (author, 2026-12-24). The photographs look up from below or graze it, so the lawn's brow hides that ground: they show benches along the wall but not what lay in front of them. The earlier doubt about the 87 ft there is settled: 87 fits.

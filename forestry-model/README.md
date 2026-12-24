# Forestry Building (1905) model

A parametric model of Ion Lewis's Forestry Building, built from measured sources rather than a block
massing. All dimensions live in `data/dimensions.csv` with their source and the pixel span they were
measured from; `scripts/build_forestry.py` turns them into `out/forestry.glb` (about 17,000 triangles).

## Sources and how they agree

| Source | What it gives | Scale used |
|---|---|---|
| Official Catalogue floor plan (n111) | walls, vestibules, porches, every column position, stairs, windows | 13.86 px/ft (105 ft block width) |
| Drawing No. 5, end elevation (Blue Book copy, 690 px) | log storey 19.4 ft, eave 31 ft, ridge 65.3 ft, pitch 32.4°, arched loggia, balconies, windows, doors, cross-gable verges | 4.95 px/ft |
| City Archives M/10009 p6 location plat | eaves outline 226.5 × 120 ft, porticos 33-34 ft wide, orientation | 19.9 px/ft (1 in = 20 ft) |
| Sanborn June 1905 sheet 1 (georeferenced footprint) | position, 34 ft to eaves / 66 ft to ridge | EPSG:2913 |
| Photos B00103, 00904 (UO PH037) + 1960s colour postcard (author) | camera-matched checks of heights and roof forms; colour | |

Cross-checks:
- The plan's length:width (2903:1455 px = 2.00) matches the Blue Book's 105 × 209 ft; the end windows sit at
  ±19.5 / ±32.2 ft on **both** the plan and Drawing 5.
- Placed on the Sanborn footprint the model's ground storey has IoU **0.954**, a worst edge gap of **3.8 ft**
  and an area within 1.4 % (20,904 vs 20,609 sq ft).
- The fitted NW-end bearing (326.5°) is the plat's long-axis bearing to within a tenth of a degree.
- Camera solves recover the plan's porch columns 4 and 6 at z = 110 / 136 ft (plan 111.5 / 137.4).

## What the photos changed (camera match)

`scripts/camera_match.py` solves each photo's camera (position, rotation, focal length, lens shift) from
picked points in `data/photo_points.json`, optionally fitting chosen dimensions jointly, and draws the
model over the photo in `review/match_<id>.jpg`.

- **Cross gables** run the full depth of each end block and overhang it about 6 ft each way (half-width
  ~31 ft in every solve; first guess was 22).
- **End gables**: the rakes stop at a flat top about 22 ft wide at ~58 ft and the glazed ridge rises to 65 ft
  behind the gable wall. This is how Drawing 5 draws it (the "Skylight" sits above the clipped gable) and
  what the postcard shows (visible peak ~61 ft, a few feet behind the face).
- **Porch**: the main roof runs down over the side porches (eave ~33-35 ft); the log columns stop at a
  plate at ~28 ft. A railing behind the columns at ~22-26 ft is modelled as an upper porch gallery.
- Lens shift matters: the prints are cropped (00904 solves with a large shift), so solves fit it per photo.

## Open questions

1. **Front of the end roofs.** B00103 and 00904 put the front top 3-5 ft lower than Drawing 5 (~53-55 vs 58 ft).
   The full-resolution Drawing No. 5 (and the rest of the numbered set) at the Oregon State Archives would settle it.
2. **Upper porch gallery** (22 ft deck along the middle walls): inferred from one photo; could instead be the
   interior gallery seen through openings.
3. **Eave height**: Drawing 5 says 31 ft, Sanborn 34 ft; solves land between 30 and 37 depending on what is
   held fixed. Model uses 31.
4. **Nave columns in the end blocks**: two positions (plan px 1168 and 3095) are interpolated because booths hide
   them on the plan. B00574 (full-length nave) can check this once an interior camera is solved.
5. Gallery height (16 ft) and column top (46 ft) are estimates from B00574, not yet solved.
6. Which plan end is north is taken from the plat (deeper portico with steps = NW) and agrees with the Sanborn fit.

## Files

- `data/dimensions.csv`: every dimension with source and measurement
- `data/photo_points.json`: camera-match picks (2D px in `viewer/photos/<id>.jpg` ↔ model expressions)
- `scripts/build_forestry.py`: the model builder (GLB in metres, origin = footprint centre at grade, −Z = NW end)
- `scripts/camera_match.py [FROZEN,DIMS]`: camera solve + overlays; with no argument it also fits dimensions
- `scripts/place.py`: rigid fit to the Sanborn footprint → `out/placement.json`, `out/forestry_model_footprint_2913.geojson`
- `scripts/grid.py`: gridded crops used for reading pixel positions (`review/`)
- `scripts/prep_photos.py`: 1600 px copies of the match photos for the viewer
- `viewer/index.html`: viewer with photo overlay (launch config `forestry-view`, port 8791)
- `scripts/build_artifact.py`: single-file viewer for publishing

## Interior photos (camera match, 2026-12-12)

`scripts/interior_match.py` with picks in `data/interior_points.json`; fit results in `data/interior_fit.json`.

- **B00574** (the full-length nave, from the NW-end gallery): solved level, rms 16 px. Camera ~25 ft up near x +18, z 9. Best bay assignment: the near right-hand columns are plan rows 1500/1675/1856 (rms 16.7 vs 23-26 for the alternatives). The far right-row capitals are 2225..3095 with one bay hidden.
  - Column capital underside **45.6-45.9 ft** (estimate was 46; kept at 45.5).
  - Gallery floor **~21 ft** and rail top ~23.7 ft. The estimate was 16. The model uses **19.5** because 00063 alone suggests 16-18 and the B00574 gallery points sit in shadow.
  - A post at x ≈ -30 ft (z ≈ 61) rises to ~40 ft. It matches the plan's booth-column grid (px 578/728/1550/1693), so those posts now carry the wide end-block galleries in the model.
  - The far screen columns land on plan px 3424 within 5 px.
- **00063** (gallery view of the opposite row): the solve with free column positions is degenerate (140° fov). With columns forced onto 13 ft bays it puts the camera above the roof. Not used; picks kept under `_00063`.
- **B00563** (empty nave, portrait): not picked yet. It is the best next check on gallery height.
- Still open: the two interpolated nave rows (1168, 3095) are not covered by any good view; B00574's hidden-bay gap is consistent with them but does not prove them.

## End roofs: clipped gables (2026-12-12, from the author's 1956 photo)

Portland Archives A2001-030.2739 (1956, `../sources/user/forestry-building_1956_portland-archives_A2001-030.2739.webp`, viewer id PA1956) solves at rms 14 px from the log corners, the cross-gable apex and the far eave corner. Its probes:

- At the verge the end roof has a **flat clipped top about 40 ft wide** (corners at x +17.5 / −22.8, y 49.4 / 49.1). It is not the 22 ft read from Drawing No. 5.
- A **hip climbs back** from there to the ridge, rising about 0.8 ft per ft, to the apex at (0, 61.3, 6.7).
- The **ridge sits at about 61.5 ft, not D5's 65.3**. With the eave at 31 ft, 54 ft out, that gives a 29.5° pitch rather than 32.4°. The earlier B00103 and 00904 fits also put the ridge low.

The model now uses gable_top_half 20, jerkin_ridge_z 5.5, ridge_height 61.5 and roof_pitch_deg 29.46. Points in camera_match.py that refer to the old 11 ft flat top (B00103, 00904) still use that rule and should be re-picked.

## Upper-storey overhang and re-fit (2026-12-12)

- **Overhang:** the shingled upper storey carries straight on over the set-back block corners, out to the end wall. Long struts from the block-front logs hold the corners up. Along each end, a strut-carried ledge at the lower floor line reaches as far as the lower balcony (`end_ledge_z` −6.15; the author noted the two line up). Seen in B00103 and PA1956.
- **Re-picked end roofs:** B00103 and 00904 now use the clipped-gable corners (±20 ft) and the hip apex. A joint fit of all four exterior photos puts the ridge at **59.8 ft**, so the model uses 60.0 and a 28.2° pitch. Errors: B00103 10.5 px (was 18.6), 00904 10.0 px (was 23.8), PC1960 16.3, PA1956 13.4.
- **Still open:** whether the upper side walls overhang the side logs as well. That would need a wider eave than D5's 54 ft half-width.

## Overhangs and windows from the author's review (2026-12-12, artifact v6-v14)

- **Side gables (`cross_*`):** the whole triangle under the cross roof is solid wall, 4 ft out (`cross_gable_jetty`), on a timber sill. Windows: 3 in the gable, 5 in the wall below. The brackets sit between the lower windows. The long eave brackets on the block sides were removed.
- **End gables:** the wall from the arch springing line (33 ft) up to the roof is 4 ft out (`end_gable_jetty`). The arch is a 4 ft recess with a smooth timber trim. The sill brackets sit between the end windows.
- **Brackets:** all use one size (`BR_DROP` 4.5, `BR_REACH` 3.6).
- **Lower end ledge:** runs only under the lower balcony (±24 ft). The corner struts were removed.
- These depths and window widths come from the author's review, not from photo measurements.

## Measurement check (2026-12-12)

- **Gallery height:** B00563 (empty nave) has two men standing by the column bases, about 18 px per ft at that depth. Scaled from them, the gallery edge is at about 20.6-21.2 ft and the rail top at about 23.7 ft. This agrees with the B00574 camera fit (21.1 / 23.7). The model is now set to **gallery_z 20.5** and **rail top 23.7**. The same scale puts the column tops at about 48-50 ft, against 45.9 from B00574; that is not resolved, and the model keeps 45.5.
- **Eave width:** the joint fit of the four exterior photos gives EAVE_X 52.1-52.3 and EAVE 30.2, so D5's 54 / 31 hold. The end-block side walls sit under the side gables, whose roofs reach out to about 60 ft, so the main eave is never over them. Nothing to change.
- **Overhang depths (4 ft):** the photos cannot resolve a step of 1-2 ft at this distance. They stay as set by the author.
- **Side-gable windows:** B00103 shows 3 upper windows and at least 4 lower, with a fifth likely in shadow; consistent with the author's 3 and 5.

## In the fair viewer (2026-12-12)

`scripts/build_viewer.py` (the fair massing viewer, artifact UTeYLca3JsNEHh6tPVXsz6) now ships `out/forestry.glb` as `info.detail`, positioned from `out/placement.json` in the viewer frame (origin = combined DEM centre, grade 117.1 ft, rotation 33.5 deg). The page collapses the Sanborn block's triangles so picking still maps triangles to buildings, drops the model's own ground pad, and hangs the GLB under the model so it follows the vertical exaggeration. Picking it names the Forestry Building. To update it: rebuild forestry.glb, run build_viewer.py, then republish index.html (massing.html), model_info.json and forestry.glb.b64.0.txt.

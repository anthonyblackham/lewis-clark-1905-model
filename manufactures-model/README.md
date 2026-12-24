# Manufactures, Liberal Arts and Varied Industries Building, 1905

Parametric model (expo feature_id 61, gpkg fid 37, ground plan no. 5), fair-time state, built 2026-12-14 with
`../building-kit/`.

## Sources
- **Plan** (`scripts/plan.py`): Official Catalogue floor plan n64, scaled to the June 1905 Sanborn. Across the building
  7.20 px/ft (238.1 ft); along it the scan reads 2.5% long, so it has its own scale. The plan's top faces north-east. The
  north end is angled 25 deg; corners are rounded (11 / 8 / 14 ft). Fit to the Sanborn: IoU 0.974.
- **Heights** (`scripts/camera_match.py`): JWpic-000129 (MCL; north-east side and south-east end, fair time) and UO
  b228 00126 (south-west side and north end from the west corner, elevated). RMS 4.7 / 2.8 px.
  - parapet top 47.1 ft (Sanborn: 48 to the top)
  - top of the eave canopy at the wall 41.9 ft, bracket line 38.2 ft
  - corner oculi 31.0 ft
  - windows 14.5 to 31.5 ft, on a 21.6 ft bay
  - north-east porch doors: sill 4.5 ft, head 13.5 ft
  - flush door sills 2.3 ft
- **Grade:** 82.8 ft (1896 city datum), the fair model's ground median.

## Handedness
- **JWpic-000129 is correct as printed.** Its long face has doors on landings with stairs at both ends, which is the plan's
  north-east side (porches 130 ft apart, = 6 bays). The short face to its left has two doors, the south-east end. Both faces
  are in high sun, which only works this way round.
- **b228 00126 is correct as printed**, from the acute west corner. Its lettered right face is the south-west side, with a
  door 70 ft from the corner (the plan's mark) and the frontispiece end at -45 ft (fitted). Read from the south corner
  instead, or mirrored, it does not solve (70 px).
- The catalogue view n63 looks like the same composition, and so does Z01550. Neither is matched yet.
- **The A-frame pavilion is this building's north-corner entrance** (an earlier note here called it another building). It appears
  in b228 00126 and the catalogue view n63. With its edge pinned to the north corner, U126 still fits at 3.9 px, and a point 63 ft up there
  lands on the photo's gable peak. Read from the south corner instead (pavilion = the south-west centre entrance), U126 does not solve (85 px).
  **The author decided to place it on the south-west centre entrance**, facing the Agricultural Building (2026-12-14, model v3).
  The geometric evidence for the north corner is kept here in case it comes up again.

## Assumed
- **South-west centre frontispiece:** the plan's 66 ft block up to the canopy, under the pavilion; no matched photo shows it.
- **North end:** one door only.
- **Eave canopy:** depth 4 ft.
- **Composition roof:** a low hip up to 48 ft. No photo sees over the parapet.
- **Flagpoles:** 16 ft, one over every pier between the windows (author, 2026-12-14).
- **Over each door:** the top half of an arched window above the canopy (author, 2026-12-14).
- **South-west entrance (author, from a photo of it and markups of the model, v7):**
  - The wider block rises plain and smooth to the parapet, with no bands or canopy crossing it.
    - It is 4.15 ft proud, not the plan's 3.8, so the main eave canopy doesn't show through its face.
  - The one-storey porch (solid ends, two columns) is the only thing that projects.
  - An A-frame 40 ft wide runs across the middle of the block, eaves at the parapet top and peak at 63 ft.
    - A round window about 9 ft across sits in its gable.
  - At each end of the block, a pyramid roof peaks about 6.6 ft above the parapet.
  - All the roofs run from the main wall line out to just past the porch front.
  - Three flags: one on each pyramid and one on the A-frame.
  - On the porch roof: a post with a ball finial at each front corner and a rail between them (v9).
  - Sizes are judged from the photo, not measured.
- **Inside:** floor only; no posts.
- **Not modelled:** the parapet lettering.

## Files
- `data/photo_points.json`, `data/fitted_dims.json`; `out/manufactures.glb`, `out/placement.json`,
  `out/manufactures_model_footprint_2913.geojson`; `review/match_*.jpg`, `review/place_check.jpg`.

## Ground (2026-12-22)
Raised from 82.8 to **85.3** at the north-east wall, 87-88 on the south-west side and the avenue (`scripts/manuf_ground.py`, which also grades the National Cash Register at 85.8 and the
Missouri Building at 86.0). Sanborn: 87, 88 and 85 circled. Photos: south-west and south-east doors flush with the ground, north-east ones up 4.5 ft of steps. The 1902 survey is 3-5 ft lower.
The Mining Building (71) was left alone: the Sanborn prints 78 near it, so it may be low too.

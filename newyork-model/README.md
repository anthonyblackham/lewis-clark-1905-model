# New York Building (expo feature 98, ground plan no. 17)

Parametric model. `scripts/plan.py` (June 1905 Sanborn outline) -> `scripts/camera_match.py --write` (four photos solved together:
`data/fitted_dims.json`, `viewer/cams.json`) -> `scripts/build_newyork.py` (`out/newyork.glb`, `out/newyork_review.glb` with ground,
`out/placement.json`; `--fast` skips the ground) -> `scripts/build_artifact.py` (`out/artifact/`). `scripts/rays.py` measures points
through the solved cameras. y = 0 is the MAIN FLOOR, 74.5 ft city datum (give or take 1).

## Sources (fit at 1600 px wide)
- MCL JWpic-000112: west front (1.8 px). The Idaho Building's dormers and gable behind it were first read as a 71.1 ft floor, but any floor from 71 to 76 fits this photo equally well.
- OHS ba020846 (Kiser): front and south portico (2.6 px).
- Portland Archives A2004-002.789: north portico and grand stair (2.6 px).
- LoC stereo 2022654010, right half: north and east sides, from the Idaho Building (1.6 px on five points).
- The three flagstaff tips are shared points across the photos. UO PH037 b228 Z00398 looked at, not matched.

## Measured
Cornice, roof, attic, windows, doorway, both porticos and their paired columns, terrace walls and corner steps, basement windows, south steps,
grand stair and its lamps (stereo and A2004-002.789 agree within a few feet), wing cornice and railing, bay, chimney, vents.

## Assumed
South and east sides of the wing, the back wall south of the bay, both end walls' windows beside the doors, the east lawn, colours, the portico flags' design,
the lower walk's floor and the basement porch's windows (partly behind trees). The hooded cellar steps on the east are in the stereo but not on the Sanborn.

## Left out / simplified
Striped awnings, terrace and south-garden canopies, vines, people. Arms, figures and eagle are simplified relief.

## Ground
Spot heights in `ground()`. The 1902 survey runs up to 9 ft above the photographed lawn close to the building (cut for it) and agrees with the photos farther west.
The fair model's draft hillside walks (lakefront-model) raise the slope west of here by up to about 15 ft, to about 8 ft above JWpic-000112's eye height, so that
grading looks too high; the review page leaves it out. To settle before or when this goes in the fair viewer.

Level and stair (2026-12-22, later): solved from UO PH037 b144_H00524 with A2004-002.789 (`../corner-study/ny_fit.py`): main floor 74.5 ft (was 71.1), grand stair 25 ft wide with 19 risers, foot at 53.55 ft, level with the boulevard, so the road dip is gone. Residuals: stair head ~1.3 ft off, the low wall 10-18 px. Comparison: `review/stair_photo_vs_model.jpg`.

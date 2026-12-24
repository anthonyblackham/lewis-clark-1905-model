# Lincoln Homestead (expo feature 93) and Maine State Building

Two buildings in one parametric model. `scripts/plan.py` (June 1905 Sanborn outline of the homestead) -> `scripts/camera_match.py --write` (five photos
solved together: `data/fitted_dims.json`, `viewer/cams.json`) -> `scripts/build_homestead.py` (`out/homestead.glb`, `out/homestead_review.glb` with ground,
`out/placement.json`; `--fast` skips the ground) -> `scripts/build_artifact.py` (`out/artifact/`). `review/rays.py` measures points through the solved cameras.
y = 0 is the homestead's floor line (top of the brick foundation), 69.8 ft city datum.

## Which building is which
- **Lincoln Homestead**, Sanborn feature 93: the Illinois commission's copy of Lincoln's Springfield house.
- **Illinois Rest Pavilion**, feature 94, next door to the south: not modeled.
- **Maine State Building**: a copy of Longfellow's birthplace. Not on the June 1905 Sanborn; placed from the photos, about 4 ft either way.
  The photo tag on JWpic-000111 gives it feature 93; that is the homestead's number.

## Sources (fit at 1600 px wide)
- MCL JWpic-000113: homestead from the north-west (3.4 px). MCL JWpic-000111: Maine's front (3.1 px).
- UW PH Coll 105.12: both from the west (3.7 px). This ties Maine to the homestead.
- UW PH Coll 105.20: from the south-west, Maine's chimneys behind (6.0 px); the Idaho Building's ridge in it fixes the floor height.
- Illinois Commission report plate (JWpic-001190.pdf): south side (2.4 px).
- The two UW pictures are screen captures of the library's viewer, not file downloads.

## Assumed
Both backs (the back doors too), Maine's south side, the homestead's back porch (floor, posts, rear wall), the ell's roof shape, all colours, the flag's exact design.

## Left out
People, the Rest Pavilion, shrubs along the homestead's front, poles and wires, the half-closed shutters.

## Ground
Spot heights in `ground()`, read off the photos. `grade_order: 1` in placement.json grades this model after its neighbours: the lakefront model's drive
corridor carries its last grade (59.8 ft) flat past its measured end and dug 2-4 ft out of the bank here. The 1902 survey has no data under Maine.

## The row's path (2026-12-22)
`row_path()`: gravel from the lake road past the homestead, Rest Pavilion, restaurant tent and Y.W.C.A. to the avenue. Both edges measured beside the
homestead (JWpic-000113, UW 105.20, the Illinois Day view); south of the pavilion the west edge is assumed.

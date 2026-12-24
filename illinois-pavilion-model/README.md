# Illinois Rest Pavilion (expo feature 94)

Works in the Lincoln Homestead's frame (`homestead-model/scripts/plan.py`); the GLB has the homestead's origin. `scripts/camera_match.py --write` ->
`scripts/build_pavilion.py` (`out/pavilion.glb`, `out/pavilion_review.glb` with the homestead and ground, `out/placement.json`; `--fast` skips the last two) -> `scripts/build_artifact.py`.

## Sources (fit at 1600 px wide)
- Illinois Commission report, Illinois Day (2.5 px); MCL JWpic-000113 (3.4 px); UW PH Coll 105.20 (7.0 px); Sights and Scenes p. 51 (7.4 px). Each also holds the homestead's own points.

## Assumed
The back, the room's outer walls and inside, its front wall below 6 ft, all colours. Left out: crates inside the fence, the striped tent to the south.

## Changes made to the homestead at the same time
Sights and Scenes p. 51 shows the flagstaff's base (square, flared, garlanded) and that the fence was painted darker than the white pavilion: both corrected in `homestead-model/`.
`grade_order: 2` (after the homestead). In the fair viewer and the public archive.

# Idaho Building (expo feature 92, ground plan no. 19)

Parametric model. `scripts/plan.py` (June 1905 Sanborn outline) -> `scripts/camera_match.py --write` (three photos solved together:
`data/fitted_dims.json`, `viewer/cams.json`) -> `scripts/build_idaho.py` (`out/idaho.glb`, `out/idaho_review.glb` with ground,
`out/placement.json`) -> `scripts/build_artifact.py` (`out/artifact/`). `scripts/rays.py` measures points through the solved cameras.

## Sources
- MCL JWpic-000118: front and south end (UO PH037 b228-00048 and UW AWC2808 are the same moment). Fit 4.3 px rms at 1600 px.
- Official Photographic Co. no. 22: same side, lawn fenced. Fit 4.7 px.
- LoC stereo 2022654038, right half: from the New York garden; ridge letters, middle eyebrow, north dormer, awnings. Fit 3.5 px.
- Sights & Scenes p. 52 (later, lamps and railing), looked at but not matched.

## Measured
Roof planes, twin-peaked centre, porches, posts, windows, doorway, terrace wall, steps, urn, both front dormers (the north one's ridge line in the
stereo fixes it; the south one mirrors it and lands on JWpic-000118), the first two ridge letters.

## Assumed
North end (mirror of the south), back wall and openings, the one-storey room's height, colours, the last three ridge letters' spacing,
planter count behind the shrubs, ornament (simplified). The hood over the south door is drawn as wide as the photos show, wider than the Sanborn's.

## Left out
Striped awnings and poles, garden lamps, wire fence, people. The two carved squares at the doorway's corners were swastikas, a common good-luck
sign in 1905; they are drawn as plain squares.

## Siting
Porch floor 60.6 ft city datum, lawn at the front steps 56.7 (1902 survey ground). The ground is graded (placement.json `spot_surfaces_2913`,
`build_idaho.ground()`): the lawn, the drive and the south side from sightlines in JWpic-000118, the yard behind carried on from the 1902 survey, which has no
data there. The drive lies about 2.5 ft under the lawn at the lower steps, as photographed.

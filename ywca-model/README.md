# Y.W.C.A. Building (expo feature 80, ground plan no. 153)

`scripts/plan.py` (June 1905 Sanborn) -> `scripts/camera_match.py --write` (three photos solved together, `building-kit/jointfit.py`) -> `scripts/build_ywca.py`
(`out/ywca.glb`, `out/ywca_review.glb` with ground, `out/placement.json`; `--fast` skips the ground) -> `scripts/build_artifact.py`. y = 0 is the porch floor.

## Sources (fit at 1600 px wide)
- MCL JWpic-000109, from the south-west (2.2 px): nearly every detail comes from this one.
- Sights and Scenes p. 58, from the south-west (4.3 px).
- UO PH037 b229 00460, a crop, from the west (3.2 px): the front straight on, the chimney, the north end's roof line.

## Assumed
The back, the north end (made like the south), the kitchen (Sanborn outline, one storey under the veranda's roof slope), the yard's low wall, ground-floor doors and most windows, all colours.

## Ground
Porch floor 83.0 ft city datum, about 0.5 ft either way: the 1902 survey round the porch against the ground in JWpic-000109 (1 ft below the floor at the south end, 5 ft at the north).

The yard inside the low wall now has ground (gravel assumed; `open_below_2913`, `roads_2913`).

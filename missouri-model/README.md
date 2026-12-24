# Missouri Building (1905), model

Expo feature 365, ground plan no. 12, "Missouri State Bldg." on the June 1905 Sanborn: a banded one-storey block
with corner pavilions, a round Corinthian portico with a railed roof terrace and statues, and an arched drum
carrying a ribbed glass dome. Built by E. D. Allen of St. Louis for $10,000 (Missouri Commission report, MCL
JWpic-001188); the Artists' Guild annex and the reception room annex stand behind.

## Sources
- **Plan:** the Sanborn outline (qgis/expo-model.gpkg, buildings feature 365), fitted in `scripts/plan.py`
  (IoU 0.987 against the Sanborn).
- **Heights:** a camera match (`scripts/camera_match.py`, `data/photo_points.json`, `data/fitted_dims.json`).
  - UO PH037 b228_00110, from the north, rms 5.7 px.
  - MCL JWpic-000114, from the west, fitted to the heights from 00110, rms about 13 px.
  - The pavilion tops are set to 34 ft, the Sanborn's height.
- **Ground:** 81.7 ft (portland-base fair model).

## Guesses
- The annexes' 16 ft height: no photo shows them.
- The statues are block-outs.
- The six-column portico: five columns show in 00110, and one more is hidden.
- Three flights of steps on the portico: the middle one is from the author.

## Build
`python scripts/build_missouri.py` writes `out/missouri.glb` and `out/placement.json`.
`python scripts/build_artifact.py` writes the review viewer to `out/artifact/`.

**Ground (2026-12-22):** 86.0, was 81.7: in UO b216 00597 its near corner stands level with the Cash Register's foot. Graded by `manufactures-model/scripts/manuf_ground.py`.

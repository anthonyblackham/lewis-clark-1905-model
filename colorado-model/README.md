# Colorado Building (feature 46)

"Colorado Agricultural Exhibit": ground plan no. 23, Sanborn 1905 sheet 1 ("Colorado Bldg.", plastered, one storey).

- `scripts/plan.py`: the Sanborn octagon made symmetric about the west front (IoU 0.96). Frame: u along the front (north), v to the back (east), origin the front face's south corner.
- `scripts/camera_match.py --write`: heights from MCL JWpic-000115 (rms 5 px) into `data/fitted_dims.json`. UO PH037 00483 and UW AWC2806 are the same moment; Sights & Scenes p. 54 is the other front corner (no camera).
- `scripts/build_colorado.py`: writes `out/colorado.glb` + `out/placement.json`.
- `scripts/build_artifact.py`: the review page in `out/artifact/`.

Assumed: the north, south and back faces (windows repeat the diagonals'), the back door, the roof's rise.


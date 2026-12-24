# National Cash Register pavilion (1905)

Expo feature 56, ground plan no. 112: the National Cash Register Company's lecture pavilion. The building survives, moved to N Ivanhoe St and Richmond Ave in St. Johns (McMenamins St. Johns Theater & Pub).

- **Plan:** the June 1905 Sanborn, sheet 1, fitted in `scripts/plan.py` (overlap 0.99 with the outline). It has three parts:
  - a block 45.8 x 38.7 ft;
  - the motion-picture strip on the north-east side, running 12.9 ft past the back;
  - a semicircular Ionic colonnade on the north-west front.
- **Heights:** `scripts/camera_match.py` fits two photos jointly: UO PH037 b216_00597 (from the north-east) and b216_00905 (from the west). Both come out with about a 40° lens. Results are in `data/fitted_dims.json`, measured from the floor, which is 2.5 ft above the ground.
  - The dome axis is held at plan (23.4, 24.5), on the colonnade's centre line. 00597 alone cannot fix its depth; 24.5 ft is where both photos agree on one lens.
- **Checks:**
  - The dome springs 26.3 ft above the ground; the Sanborn gives 26 ft.
  - DOGAMI lidar of the standing building shows a dome 32.6 ft across, against 30 ft here.
  - Today's peak is 37.4 ft, the height of the louvred drum's top here, so the small dome and lantern have since been lost.
- **From the author's reading of the photos:**
  - side ramps that leave the middle doors and run along the walls to the front;
  - no column at 90°, so the entrance bay is open;
  - a boardwalk from the steps to the Louis and Clark Boulevard.
- **Guesses:**
  - the colour of the awning stripes;
  - the octagonal attic;
  - the corner figures.

Build: `python scripts/build_ncr.py`, then `python scripts/build_artifact.py`. Output goes to `out/ncr.glb` and `out/placement.json`.

**Ground (2026-12-22):** 85.8, was 83.0. The Sanborn's 88 on the avenue, which stood about 2 ft over the building's foot by the 00597 and 00905 cameras. Graded by `manufactures-model/scripts/manuf_ground.py`.

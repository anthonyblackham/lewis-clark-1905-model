# Auditorium (Festival Hall, 1905), model

Expo feature 39, ground plan no. 8, "Auditorium" on the June 1905 Sanborn. It is also called Festival Hall (Angelus captions and the lettering on its front).
- **Shape:** a plain plastered hall with a dentil cornice and attic windows. The front faces north, with three arched doorways on a raised platform. The stage is at the south end.

## Sources
- **Plan:** the Sanborn outline (qgis/expo-model.gpkg, buildings feature 39), fitted in `scripts/plan.py` (IoU 0.989).
  - A tall hall block runs the full depth.
  - Side aisles sit either side, their fronts set back 18 ft.
  - One-storey porches fill the four corners.
- **Heights:** a camera match of MCL JWpic-000123 and UO PH037 b225_Z01265, both from the north-east (`scripts/camera_match.py`, `data/fitted_dims.json`).
  - The hall and the aisles share one cornice at 37 ft and one parapet at 46.7 ft. The Sanborn gives 46 ft.
- **Ground:** 76.9 ft (portland-base fair model).

## Guesses
- No photo shows the west side or the stage end: they repeat the east side, plain.
- The Sanborn's hip roof is hidden behind the parapet in every photo, so it is kept low.

## Build
- `python scripts/build_auditorium.py` writes `out/auditorium.glb` and `out/placement.json`.
- `python scripts/build_artifact.py` writes the review viewer.

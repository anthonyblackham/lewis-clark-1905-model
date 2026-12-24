# Coos County Building (1905), parametric model

Expo feature 103, ground plan no. 111 (no. 50 on the early plans). It was a one-storey white clapboard pavilion on the south edge of the main site, between the Oregon Building and the Administration Restaurant, with its back on the boundary road.

## Sources
- **Plan:** the June 1905 Sanborn footprint "Coos Co. Buildg." (expo-model.gpkg feature 103), read in the building's own axes and made symmetric (`scripts/plan.py`). The main block is 62 x 50.4 ft. The open entrance bay is 19.5 ft wide and stands 9.6 ft out from the front, which faces north. The fit against the Sanborn is IoU 0.983, Hausdorff 0.6 ft.
- **Photos:**
  - UO PH037 b228 00132 (`B132`): the front and the east flank from Pacific Court, fair time.
  - The Oregon Commission report (1906), p. 87 (`OC87`): the dedication-day plate.
- **Ground plan:** the author's Helmert georeference of the official ground plan (`qgis/georeference/efiles16943_official-ground-plan_modified_test.tif`). It was used for the landscaping (`review/landscaping_plan_helmert_groundplan.jpg`).

## Heights (camera match, `scripts/camera_match.py`)
Both photos were solved jointly with `building-kit/camfit.py` (B132 7.5 px RMS, OC87 11.8 px). The heights are in `data/fitted_dims.json`.

| Height | Value |
|---|---|
| Floor above grade | 3.0 ft (fixed; the porch base and skirting in both photos) |
| Clapboard wall top | 25.1 ft |
| Cornice top | 27.9 ft |
| Porch columns | 12.9 ft |

The Sanborn table's 20 ft eave is only its one-storey default. B132 fits markedly worse with a 20 ft wall (RMS 24 px against 7.6 px at 25–26 ft). Counting the siding gives about 53 courses from the floor to the cornice, which makes about 5 in per course.

These were read from photo probes:
- the window groups and the flank windows: sill FL + 4.8, top FL + 15.4;
- the five flank windows, about 9.7 ft apart;
- the four pedestals, at x ±29.5 and ±8.3, with tops at 33.2 and 35.5;
- the roof balustrade, 31.1.

The back windows are a guess: no photo shows them.

## Ground
- **Pad:** `out/placement.json` `grade_polygons_2913` levels the ground to 107.0 ft (the 1902–05 DEM over the footprint is 107.0 ± 0.5). The pad runs from the boundary road out to about 17 ft in front of the porch. In the dedication photo, people stand on level ground there (z 45–56). B132 was taken from below the bank that falls from the pad edge to Pacific Court; its camera solves about 3.5 ft below the pad.
- **Grass and walks:**
  - The ground plan's grass block from the Oregon to the Administration Building matches the ground-cover grass draft. That draft is unchanged.
  - The model draws gravel approach walks (material `approach`) from the two side stairs out to the pad edge.
  - `scripts/build_ground_cover.py` carries those openings on along the walks to the court path, which leaves a grass strip in front of the porch. The dedication photo shows grass between the building and its gravel walks.

## Build
```
python scripts/prep_photos.py
python scripts/camera_match.py --write
python scripts/build_coos.py
python scripts/build_artifact.py
```

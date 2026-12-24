# Massachusetts State Building (1905), model

Expo feature 120, ground plan no. 15, "Mass. State Building" on the June 1905 Sanborn: plastered, 2 storeys with 1-storey parts, hip roof, 44 ft.
- **Shape:** a two-storey plastered block with a pedimented two-storey portico of four columns.
  - The pediment is lettered MASSACHUSETTS and the frieze carries the state motto.
  - The portico has a balcony at the upper floor.
  - The building stands on a raised terrace above the boulevard, facing north-west, with a stair down the bank.

## Sources
- **Plan:** the Sanborn outline (qgis/expo-model.gpkg, buildings feature 120), fitted in `scripts/plan.py` (IoU 0.98).
  - The two-storey block is a cross. Its front part runs out to the Sanborn's double lines (the strips marked "2"); its back part is narrower.
  - The one-storey pieces (marked "1") are open decks: one at each end of the front and one behind. Each has posts, a rail and a railed roof terrace at the upper floor.
  - The open decks are from the author's reading of the photos.
- **Heights:** a camera match of the Official Photographic Co. no. 24 view and UO PH037 b228_00096, both of the front (`scripts/camera_match.py`, `data/fitted_dims.json`).
  - Opc 24 sets the heights (1.5 px). 00096 is a weak, distant view (8 px).
  - Above the porch floor: cornice 24.3 ft, pediment apex 29.8 ft, column tops 20 ft. A man on the porch in OSU slide 49-8 agrees with the scale.
  - The Sanborn's 44 ft would have to include the bank and the roof.
- **Ground:** 107 ft at the foot of the stair (UO PH037 b228 00096; the fair model's block ground was 111). That ground is flat here, so the 8.5 ft terrace, its bank, balustrade and 15-step stair are built up to match opc 24.

- **Patio:** a floor along the front with chairs and tables, inside a balustrade. The author's front photo and opc 24, both camera-matched
  (`scripts/patio_match.py`; 4 px and 1.5 px on the building), put it in line with the portico (v ~1.5), ~2.7 ft high, its ends at the
  end decks' outer corners, where it turns back to their posts. A lattice skirt closes the gap where the lawn falls ~3 ft toward the Oregon.
  Three steps lead from the landing to the porch.

## Guesses
- The patio is not shown at the sides or behind: no photo shows whether it continued there.
- No photo shows the sides or the back: their windows are assumed.
- The awning stripe colour, the terrace's extent and the bank's shape are guesses.
- The hip roof is kept low inside the roof's lattice rail.

## Build
- `python scripts/build_massachusetts.py` writes `out/massachusetts.glb` and `out/placement.json`.
- `python scripts/build_artifact.py` writes the review viewer.

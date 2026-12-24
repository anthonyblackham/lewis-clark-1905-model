# Lamps of the 1905 fair

`qgis/lamps_draft.gpkg` (layer `lamps`, EPSG:2913) holds every free-standing lamp post known: 294. **It is the author's to correct; no script rewrites it** (`write_layer.py` refuses if it exists). Fields: id, type, place, basis, error_ft, moved_ft (how far it was slid to a road edge), sources, built_by, note.

- `built_by = lamps-model` (46): move, delete or add points, then `python lamps-model/scripts/build_lamps.py`, `python night-lights/scripts/build_lights.py`, viewer build. New points need built_by = lamps-model.
- Any other built_by: drawn by that building's own script; the point is for reference and moving it changes nothing.

| Basis (the 46) | Lamps |
|---|---|
| two or more views | 17 |
| one view | 26 |
| row's own spacing | 3 (east promenade, lake side) |

**Form:** bollard base, thin staff, six globes round one ball; ball centre 8.2 ft up (7.8-8.5 measured in four photos). The model had 10.3.

**Cameras:** A2004-002.781 and the Burns Cottage view solved together (camera about 7635745, 690505). Checks: the front row then runs 26-31 ft from the author's Gray Boulevard line for 380 ft; and LoC 2022653985, solved separately, puts two of the lamps 14 and 17 ft away. AWC2825 is loose (20-25 px on the stair lamps): only side of road and distance were used, on the author's Astor Drive.

**Esplanade and plaza:** bollards about 20.5 ft apart, a cluster lamp on every second (A2004-002.2269 and two Kiser views); 22 ft on the plaza. Drawn by lakefront-model. In step with A2004-002.2269; about a third of a gap out in the Kiser view. The boat-landing stretch shows bollards without lamps, so 3-4 there may be extra.

## Second batch, 2026-12-23: Government court and Washington slope
`qgis/lamps_draft_night.gpkg` (34 points, `scripts/place_night.py`, written once, then the author's). build_lamps.py reads both layers.
- **Government court, 6 posts**, ball about 9.7 ft up. G1, G2 in the day view JWpic-000170 and matched to the night view JWpic-000136; G3-G5 night view only (moved 20-45 ft between trial cameras); G6 day view only. The two cameras do not agree exactly: a joint solve pushed the night camera below ground, so G1/G2 keep the day view's places.
- The four spray standards the peninsula model had there were placeholders and are gone (one was the wrong kind of lamp, three show in no photo). Their points are still in lamps_draft.gpkg, marked peninsula-model: ignore them.
- **Washington slope, 28 bare globes hung in the trees**, not posts: leaves and twigs are lit round them, and U105 shows two of the kind by day. LoC 2022654030 and 2022654053 were taken from the same porch about 10 ft apart, so the pair confirms the lights but hardly gives distance; that comes from the ground, with 10 ft of height assumed: about 30 ft either way. In the model each one hangs in the leaves of a young tree (`scripts/hang.py`, 2026-12-23): it slides along its sight line from the porch (`data/slope_camera.json`), 29 ft at most, so it still shows where the photo has it, to about a degree. 21 found a tree already there; six small trees were added for the other seven (their spots are assumed, as is the rest of the park's planting). The layer in QGIS keeps the measured points. Six faint specks left out.
- The porch camera had to be held at the porch front (N 689960); left free it goes 40-60 ft back into the building.

## Seen, not placed
- Bridge of Nations, Government end: JWpic-000170 and 000136 show the wing walls flaring out with tall spray lamps on their ends; the model's landing has no such flare.
- A2004-002.764, down the Trail from the hill: about seven; LoC 2022653988: one behind the roofing kiosk.
- U105: two hanging globes; AWC2800: a lit fixture at the Forestry Building's side door; SS54: a possible lamp by the plaza.
- No free-standing lamps seen on the Trail street, the exhibit avenue, the entrance plaza or the state building fronts.

## Ground that disagrees with the photo
A2004-002.781 shows the promenade west of the stair as a narrow path on the terrace edge, then a grass wedge (lamps WS1-WS3 stand on it), then the road. Corrected 2026-12-23 (lakefront-model/scripts/promenade.py). WS4 and WS5 had been slid to the old boulevard's park edge so stood inside the road; moved 44 and 25 ft on 2026-12-23 at the author's word, to 12 ft past the road's uphill edge on their sight lines (+-25 ft, mostly distance). Layer before: data/lamps_draft_before_move.gpkg.

2026-12-24: the road was redrawn from two photographs and ran under WS4 and WS5. `build_lamps.off_road()` puts a post that the layer has in the road back on the grass 12 ft past its uphill edge (WS4 moves 20 ft, WS5 13 ft); the layer is not changed. A2004-002.781 with the corrected camera has them within about 20 ft of there.
The Grand Stairway's middle pair of spray lamps look 3.5-4 ft too high in four photos; not changed.

## Court lamps G1, G2, G6 moved (2026-12-23, at the author's word)
33, 75 and 48 ft, in lamps_draft_night.gpkg itself, to the camera of peninsula-model/scripts/solve_court.py. G2 now agrees with the night photo and stands within ~5 ft sideways of a post in OSU slide 49-3; G5 has a likely match there too (~10 ft), G4 none. G1, G6: +-25 ft.

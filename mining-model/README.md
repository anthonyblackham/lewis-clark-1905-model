# Mining Building, 1905 (Lewis and Clark Exposition)

Parametric model of the Mining Building (expo feature_id 38, gpkg fid 23, Group of Exhibits 7), fair-time state.
Built 2026-12-14 with the shared `../building-kit/` (mesh, grid, camfit, place).

## Sources
- **Plan:** Official Catalogue floor plan (n106, upright), scaled to the June 1905 Sanborn footprint (11.22 px/ft;
  main block 201.3 x 99.3 ft vs Sanborn 200.5 x 99.8).
- **Heights:** joint camera match (`scripts/camera_match.py`) of M864 (UO b216 00864, 19 Mar 1905), JW124 (MCL
  JWpic-000124, fair time) and the catalogue view (n105). Eave 32.0, overhang 7.6, flat roof deck 54.1 (Sanborn prints 56),
  130 x 28 ft, window band 18.6-26.2, oculi 22.9. RMS 7.5 / 11.4 / 19.5 px.
- **Grade:** 74.5 ft (city datum; was 71.0 until 2026-12-22), from the camera heights in JW124 and M864. The Sanborn prints 78 near the SE corner;
  people in JW125 stand on about 70 just east of there, so 78 is not met. No photo shows the north side. Ground: `scripts/mining_ground.py`.

## Mirrored prints
Handedness was decided from the east end's centred door and stair, which is in the plan and in M864, JW124 and
M106. All three are correct as printed (camera at the south-east). The catalogue view is also correct **as printed**:
its visible end has no door, so it is the west end, seen from the south-west before the Oregon wing was built. The
stored `officialcatalogue_n105_photo_gp07_mines_crop-unmirrored.jpg` is therefore the flipped copy. `photo_points.json`
marks it `"mirrored": true` and the viewer shows it flipped back. Solving any of the three photos with the opposite
handedness fails (rms 26-59 px, degenerate cameras).

## Open questions
- **Oregon wing:** the plan draws it centred on the west end (63 ft); the Sanborn draws it 71 ft long and flush with the
  south wall. The model follows the plan (IoU 0.897 vs 0.887). No photo shows it; its 16 ft height and flat roof are assumed.
- North side: windows assumed to match the south front; a centred door and vestibule come from the plan.
- Roof colour was not recorded; the model uses a neutral grey.
- The ridge ventilator appears only in the fair-time photos (JW124), so it is modelled; the eight flagpoles stand in two rows of four.

## Files
- `data/dimensions.csv`: every number and where it came from. `data/photo_points.json`: picks. `data/fitted_dims.json`.
- `scripts/build_mining.py` writes `out/mining.glb`, `out/placement.json` (EPSG:2913, rotation 9.0 deg ccw, IoU 0.897)
  and `out/mining_model_footprint_2913.geojson`. `scripts/build_artifact.py` assembles `out/artifact/`.
- Review: `review/match_*.jpg` (camera-match overlays), `review/place_check.jpg` (outline on the Sanborn).
- **Roof corrected 2026-12-22:** two night views and the double row of flagpoles show a flat deck with a hip round it, flared at the eaves, and two cross hips over the entrance. `scripts/deck_fit.py` fits it to the three day photos. `camera_match.py` still fits the old ridge.

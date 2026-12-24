# Csárda / Little Hungary Restaurant (feature 109, Ground Plan 20 "Hungarian Chalet")

Run: `python scripts/camera_match.py --write` (cameras + heights, data/fit.json), `python scripts/build_hungarian.py`
(out/hungarian.glb, placement.json), `python scripts/build_artifact.py` (out/artifact review page).
`scripts/probe.py` reads positions off the photos with the solved cameras.

- Plan: Sanborn June 1905 sheet 1 (scripts/plan.py).
- Photos: OHS bb000403 (Kiser panorama, a flat plate fits better than a cylinder; rms 5 px of 6287) and MCL JWpic-000103
  (rms 3 px). Also UO PH037 b228_00071 (small) and b216_00888 (the band).
- Deck floor 24 ft (city datum) = Esplanade 21 + about 3 ft read from bb000403. The placement grades the site and adds the inlet (water_polygons_2913).
- Assumed: colours; the hall's lake side; land-side shutters past the one photographed; SW gable openings partly behind trees;
  the SW bar's details; tower doors; tables; which flag flew where. The ridge chimney is in bb000403 but not JWpic-000103.

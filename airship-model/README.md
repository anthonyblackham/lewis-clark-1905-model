# Aeronautic Concourse (f317 airship shed, f318 entrance, f325 office)

Run: `python scripts/build_airship.py` (out/airship.glb with review ground, placement.json), `--fair` (out/airship_fair.glb, no ground or
drive planks), `python scripts/make_viewer.py` (viewer/ and the review page in out/artifact/).
- scripts/frame.py: u east along bearing 83.1, v south, y = city datum, origin = shed SW corner. ground.py = combined_dem.
- scripts/craft.py: airships and balloon, each about its own origin. data/cams_raw.json: solved cameras.
- Plan: Sanborn June 1905 sheet 2. Heights: LoC stereograph 2002722167 + MCL JWpic-000168 + UO PH037 00472, solved together
  (<= ~14 px). UO 00899 is a rough match only (40 px+). 00473 would not solve.
- Gelatine's position in the air is solved from the stereograph (nose, tail, screw, stern; 5-10 px).
- Balloon r 14.5 ft from two cameras = 12,600 cu ft; the Oregonian says 16,000.
- The shed's south door leaf stands open as in the stereograph; it is shut in 168 and 00472.
- The billboard differs between photos (repainted or moved): built as in the stereograph; its left end is outside the picture.
- Assumed: colours, shed back wall and interior, hoist engine, hoist shelter and platform outline, City of Portland's place, booth details.
- Road fence: 168 shows 10 ft boards where the Sanborn has wire. In the fair scripts/build_fence.py `road_fence` turns that stretch of the
  author's line to board (u -160 to -28.6) with the picket gate at u -58 to -41; the review page keeps it where 168 measures it (13-30 ft south).
- Public model: `--site` writes the concourse without its aircraft, plus gelatine/city_of_portland/captive_balloon.glb. public_draft/ holds the
  changed engine.js, flight.js, index.html, loop.html, pins.json (City keeps the city route; Gelatine flies a made-up round over the fair
  through the stereograph's spot; the balloon rides its cable). portland-base/scripts/export_engine.py has the Trail, f317 and fair_craft.
- GELATINE. lettering (2026-12-22, author's catch): 13.7 ft long, 1.85 ft letters, centred just ahead of the bag's middle, solved from the side view on the field (`scripts/match_lettering.py`); the net's rope drops to 127 deg on Gelatine from the same fit. Not yet in the fair viewer.

- Field fence: west of the ticket office the bare board fence follows the field side of the inn's drive (LoC stereo 2022653994 through a solved camera, 2026-12-23), then turns down to the lagoon.

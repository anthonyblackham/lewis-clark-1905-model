# Bridge of Nations (ground plan 77)

`python scripts/build_bridge.py` -> out/bridge.glb, placement.json (Trail frame: u south along the bridge, v west; deck 30, lake 18).

- Plan: June 1905 Sanborn (50 ft wide, printed 1227 ft; the north end flares on the west).
- Arcade: MCL JWpic-000171, solved in world feet (scripts/solve_171.py, 3 px): 28 bays of 37.28 ft, 26 ft segmental arches springing ~21.8, crown ~26.3, parapet top ~33.5.
- Lamps on every second pier, the east row one bay off the west. Consoles under the pedestals.
- Landings mid-lake on both sides (east confirmed by OHS bb000385, stereos 2022654017 and 2022654027): stairs, lower platform, steps, a raft with sculpture.
  East: Philip Martiny's fountains of Venus (south) and Neptune (north), after the St. Louis Official Guide, 1904, pp. 78-79 (statues.marine_fountain), staggered as 2022654027 shows; their spacing along the bridge is assumed. West: a lower group whose form is an INTERPRETATION. Landing sizes +-5 ft.
- Assumed: colours, awnings' number and place, the arches hidden behind the landings (bays 15-16).
- Replaces the grey "Bridge of Nations" deck (hidden by name in the viewer and the archive export) and the stub that was in peninsula-model.
- Peninsula end, 2026-12-23: only the WEST wall flares, straight along the Sanborn's line (already modelled); the east wall runs straight to its end. Added: a post and spray lamp on each wall's end (JWpic-000136 close up; JWpic-000170 puts them within ~10 ft of the Sanborn's wall ends), a plain box about 4 ft high on the east wall by its post (use unknown), the long awning inside the west flare and the small tent at the east wall moved to where 000170 shows them. The post's depth and the awning's bays are assumed.
- data/cam_170.json: JWpic-000170 re-solved on the bridge's arches (1-2 px along them). It replaces peninsula-model's camera for that photo, which was ~40 ft out at the bridge.

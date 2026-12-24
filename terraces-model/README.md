# Terraces between the Oriental, Foreign, Washington, Oregon and Massachusetts buildings

`scripts/build_terraces.py` writes no model. It writes `out/placement.json` (walk levels, the Washington's lower bank, a
trim line) and `out/lawn_field.npz` (the level each lawn climbs to, and its bank slope). `scripts/build_walks.py` then
draws the turf as one surface with the ground plan: every bank starts at the lawn's own outline, on the walk, and rises
to that level, never below the graded ground.

Evidence: UO PH037 b216 00075, b225 00715, b225 00909, b009 AM00139, b228 00096, b228 00115, b228 00131; OSU set049
slide 014 and MCL JWpic-000127 (both cameras refitted in the Oriental's plan axes; slide 014 mostly within 10 px,
JWpic-000127 up to 28 px).

- Lawns by the grand stair: 107 ft. The one with the log pavilion reaches past the author's traced edge toward the Oriental, from the photos.
- Grand stair: head at z 158.7, run 38 ft (from the photos; the tread count, 23, is assumed).
- Massachusetts 115.35 ft easing to Oregon 108.35 ft: read by eye from b228 00096 and 00131, not measured.
- Walk between the Oriental and Forestry: LoC stereograph 2022653983 (author), camera fitted to the building at ~10 px or better on
  most points. Paving to each side door with grass panels between, the Forestry lawn's edge at z -121 (the trace had -138), a walk to
  the Forestry's log porch. The part past the transept door is out of frame: mirrored. Ground evened out there at ~110 ft.
- Door in the Oriental's round end: middle of nine bays, from slide 014.

Rebuild: build_terraces, build_landscape_draft --fit, build_ground_cover, build_walks, build_viewer (~1 min).

2026-12-22: a mound 'Washington north' (level 97.5) carries the ground below the Washington Building's north front; the older 'Washington' mound is clipped off it.
Later on 2026-12-22 both Washington mounds were removed: washington-model/scripts/washington_ground.py grades that ground.

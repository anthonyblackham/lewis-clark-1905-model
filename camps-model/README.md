# The soldiers' camps (f339 mess house, f340 stage, f338 W.C. on the Sanborn; ground plan 25 and 84)

`python scripts/solve_165.py` (camera + tent positions -> data/cam_165.json), then `python scripts/build_camps.py` (out/camps.glb, placement.json; heights are city datum).
Tents and buildings stand on the graded 1905 ground, so rebuild after any grading nearby.

- **Exposition Guards' camp**, west of the pergola: LoC stereoview 2022654047 through the camera re-solved 2026-12-23 (gardens-model), row ends to about 5 ft.
  East row counted at 16 tents; middle 13 (12-13 seen); west 13 is a guess (mostly hidden). Tents 6.9 ft long, measured. Street with duckboards,
  a tent across its far end, two large tents at its head.
- **U.S. Military Camp** on the peninsula: UO PH037 AM00165 (9884 px negative). Camera solved on the Government group, landings, restaurant (10-50 px).
  At this grazing angle depth is weak: it is anchored on the mess house's foot and the shore, and the back row is smoothed to a line. Along the sightline 50-100 ft.
  Tents are 12-16 ft square with pointed tops, doors to the lake.
- Mess house: long plain wall seen in AM00165 where the Sanborn puts it; windows, door and roof shape assumed. Stage: Sanborn outline only, all assumed.
- The long dark open shed behind the tents is in AM00165 but NOT on the Sanborn; use unknown.
- Not modelled: f338 W.C., the railroad spur, the few tents at the lower right of the stereoview (behind trees).

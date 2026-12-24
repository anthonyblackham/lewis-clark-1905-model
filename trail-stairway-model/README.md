# Trail stairway, booth f189 and the road junction at the head of the Trail (2026-12-22)

`python scripts/build_stairway.py` -> `out/stairway.glb`, `out/placement.json`; then rebuild walks, blocks and viewer.

- **Line:** the author's trace (`qgis/walks.gpkg`, kind `stairway`; read only). The Official Ground Plan draws the same stair.
- **Photo:** UO PH037 b216 00022 (group portrait, Trail stairway). Fit: 20 riser rows, six lamps, people at 5.6-5.75 ft. Residuals about 1 px of 1500.
  - Lower flight: 20 log risers (counted) of 0.62 ft, 28 ft wide, to a landing 12.4 ft up. Lamp pairs 44, 30, 20 ft apart; globe 8.7 ft up.
  - Focal length and depth trade off in the photo; the trace's length (58 ft) settles it: treads 1.28 ft, camera about 77 ft in front.
  - The see-through figure at the foot is a long exposure, not modelled.
- **Levels:** foot 33.0, landing 45.4, head 55.3 (1902 survey at the head: 53 to 54.5). The plaza is 33 to 34, not the survey's 31: the photo shows the
  Trail's boards (34.98) flush with the gravel, and Klondike's and Davenport's gate fits both stand at 33.4.
- **Booth f189:** Sanborn outline; the photo's left edge has its white wall, arch and flat overhanging roof (8.7 ft) where that outline projects.
- **Road:** `fair_rest.py` drops the Sanborn's road within 70 ft of a traced one, which left grass across the junction. `roads_2913` in the placement
  puts the Sanborn's road back there, joined to the traced ends of Gray Boulevard and Astor Drive.
- **Assumed:** upper flight (16 risers, hidden by people), landing depth 8 ft, fence line on the brow, rockery planting, booth's openings on
  the sides the photo does not show; the even slopes of Astor Drive (33 to 40) and of the road past Davenport's Farm (33 to 24).
- **Left out:** the firs and maples behind the stair, the meter box beside the left lamp.
- **Side stair (author, 2026-12-22):** where the park walk drops to the lake road. Portland Archives A2004-002.999: 9 risers, 14-15 ft wide, rails of
  two spans, a lamp each side of the head. Size, slope and angle match the solved camera; its place does not: the photo puts it about 15 ft farther
  along the road than the author's traced walk, which it follows. Riser height taken from the main stair. The Ground Plan draws the walk, not the stair.
  Also in that photo, not modelled: three lamps along the road's edge, the round seat and rustic rails at the walk's circle. No booth f189 there yet.

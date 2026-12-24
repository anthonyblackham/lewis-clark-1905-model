# Agricultural & Horticultural Building, 1905 (fair feature 95)

Parametric model of the Lewis and Clark Exposition's Agricultural & Horticultural Building as it stood during the fair.

## Sources
- **Plan:** the June 1905 Sanborn footprint (expo-model.gpkg fid 53), symmetrised in `scripts/plan.py`. It agrees with the Official Catalogue floor plan n94. Overall 477.6 x 227.2 ft.
- **Heights:** a joint camera match (`scripts/camera_match.py`, `data/photo_points.json`) of JWpic-000130 (Multnomah County Library, the south corner from the main gate; rms 9 px) and UO b225 00761 (the garden side, 15 Feb 1905; rms 6 px). Fitted values are in `data/fitted_dims.json`. The eaves come out at 49.6 ft (the Sanborn gives 52), the deck at about 84 ft (Sanborn: 84) and the lantern tip at 154 ft (Sanborn: up to 150).
- **Colours:** a coloured view of the fair shows a red roof and a gold dome with light ribs (author, 2026-12-14). Walls are stucco, as on the other palaces.

## Placement
`place.fit(plan.outline_xz(), W/2, 95, 'W')`: IoU 0.992 against the Sanborn, Hausdorff 3.8 ft, rotation 123.87 deg. Grade 86.9 ft (city datum; was 85.5 until 2026-12-22): Y = 0 is the ground at the long walls, level with the Grand Court; floor 89.9.

## Entrances and ground (2026-12-22, replaces the first fit's heights)
- `scripts/match_bases.py` solves four photos together (JW130, U761, Z01556, OSU set 049 slide 6; rms 1-3 px): `data/bases.json`, also the review page's cameras.
- The Sanborn's outer strips are the tiled hoods; the corner blocks are plain boxes 9.3 ft inside them. End doors are 10 ft wide, nearly at ground level; long faces have a big window under the same hood; a small door with steps under the middle window of each half of the long sides; five shallow steps at the central entrances.
- `scripts/agri_ground.py` grades the ground (order 5, after the court): the court's plane at the garden wall, about 88 at the south-east end (Z01556 + Sanborn 88), 87 at the north-west end (Sanborn only, no photo shows the base). It stops 15 ft short of the police row.
- Open: the Sanborn prints 88 in the street off the east corner; the model has about 83 there because the Manufactures Building (82.8) and NCR (83.0) were set from the pre-fair survey.
- `out/agricultural_review.glb` = the building on its ground, for the review page.

## Assumptions
- The north-east centre pavilion copies the garden-side one; UO b225 00743 (9 Jan 1905) shows it the same.
- The JW130 gable over the south long-side bay (x 898) did not fit the Sanborn bay position and was left out of the fit.
- The roof is a hip from the eaves to a flat deck with a railing at 84 ft, at 25 deg. The U761 probe puts the deck edge about 64 ft in from the long walls.
- Window, quatrefoil, cupola and temple heights come from probes on the U761 camera.

## Build
```
python scripts/build_agricultural.py   # out/agricultural.glb, placement.json, footprint geojson
python scripts/build_artifact.py       # out/artifact/ (review viewer)
```

## Published
- Fair massing viewer: in place of the Sanborn block.
- The 2026-12-22 rework is NOT yet in the fair viewer or the public model.
- Public model: guilds-lake-archive d852ec1 (detail f95).

## Details, lawns and trees (2026-12-22)
- Entrances checked against OSU slide 6, Z01556, JW130, U761 and U743, and the north-west end against UO 00460, OSU slide 20 and OHS ba018900: number and position were right. The central entrance wall is now set back 8.8 ft between its towers.
- Rebuilt from the photos: paired scroll brackets between the windows, flagpoles between (not over) the windows, round gables with hood mouldings and star windows, open arched cupolas, a larger centre temple, window surrounds with pointed heads, deck parapet, climbers on the south-east wall.
- Grass: one strip (`BAND` in agri_ground.py) about 23 ft deep at the south-east wall, measured in Z01556, cut only by paths to the doors. Its depth on the other three sides is assumed.
- Chained lawn with the mask urn, south-east: the urn's bearings in Z01556 and JW130 cross about 41 ft further from the building than the author's traced lawn (walks.gpkg, left as it is), so the model draws its own there (`lawn_replaced_2913`).
- Trees (trees-model/data/photo_picks.json): 11 young street trees on the garden side, about 35 ft apart in Z01556, the far half less certain (U761); 6 slim evergreens by the towers from early-1905 photos, the north-east three partly mirrored. Two more close picks were dropped as duplicates.
- Conflict: A2004-002.2268 shows bushy firs along the north-west end, 00460 shows none. Not modelled.
- The review viewer 5f727ed7 has NOT been updated with this.

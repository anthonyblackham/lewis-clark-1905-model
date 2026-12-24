# Boundary fence (1905)

- `scripts/fence_segments.py` (in lewis-clark-1905/scripts): splits the author's perimeter line (expo-model.gpkg `sanborn_Lines`, kind fence; read only) into `qgis/fence_draft.gpkg` layer `fence_segments`: fence / building (a wall is the boundary) / gate, with material, over_water and the source of each reading.
- Sanborn 1905: BOARD FENCE, 10 ft, on the town side; WIRE along St Helens Rd. Off the sheets (author): board on piles through the lake on the east to the railroad shore (UO PH037 b228 00955), wire round the north, across the west arm and past the American Inn.
- `scripts/build_fence.py`: fence.glb. Board: posts every 8 ft, three rails. Wire: posts every 12 ft, five strands. All 10 ft (author). Over water: piles from the lake bed, foot 1 ft above the fair-time water (18 ft).
- `scripts/build_artifact.py`: review page in out/artifact.
- **Lake stretch left out (author, 2026-12-22):** from where the traced line meets the tall white wall (`lake-wall-model/`) to the railroad shore, about 1,440 ft (`lake_wall()` in build_fence.py). The trace and fence_draft.gpkg are unchanged. The review page in out/artifact is not rebuilt.

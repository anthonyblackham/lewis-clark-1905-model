# Lake wall (1905)

A tall white board wall that stood in Guild's Lake at the east side of the fair, with a row of bulbs near its foot. Its purpose is not known; it may be the fair's east fence, built high to hide the works behind it.

- **Sources:** two stereographs from almost the same spot on Willamette Heights: LoC 2022653974 by day (`1s46393u.tif`; camera E 7635968, N 687926, el 346, about 5 px on 16 points) and LoC 2022653978 by night (`1s46397u.tif`).
- **Line:** straight, from about E 7637039, N 692450 (free end, out in the lake) to E 7637216, N 691772, and on toward the shore, 911 ft in all. The two photos put it within about 80 ft of each other along the line, less across it.
- **Height:** top about 27 ft above the water (45 ft; the three points read 44.5, 45 and 48).
- **The author's perimeter trace** (`qgis/fence_draft.gpkg`, a 10 ft board fence) runs 170 to 280 ft east of it. Neither photo shows a second fence there. The trace is left as it is; `scripts/build_fence.py` leaves the board fence out from where it meets this wall to the railroad shore (author, 2026-12-22).
- **Assumed:** posts every 10 ft, piles, raking braces on the far side, the foot 1 ft above the water, and the last 210 ft to the shore, which the day photo shows only between the Foreign Palace's towers.
- `python lake-wall-model/scripts/build_lake_wall.py` writes `out/lake_wall.glb` and `out/placement.json`.

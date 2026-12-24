# Trees of the 1905 fair

435 trees and shrubs on the main grounds and in Centennial Park. (The peninsula, lake front, boulevard, Trail, New York and Homestead models carry their own.)

| Rests on | Trees | |
|---|---|---|
| 1902 survey, seen in 1905 photos | 21 | 11 matched one by one; 10 are the group of low trees by the avenue |
| 1902 survey, assumed kept | 37 | open ground, no photo found that shows the spot |
| Matched photos | 174 | positions good to about 5-15 ft; far or low-angle ones (Machinery, Mining, Coos, Forestry, YWCA) set from the building beside them, 20-30 ft |
| Assumed | 203 | Centennial Park, scattered between the walks to match the density in A2004-002.999 and two LoC stereographs; six of them hold night globes below the Washington Building (lamps-model/scripts/hang.py) |

Order: `scripts/survey_trees.py` (survey readings -> data/survey_trees_1902.csv) -> `scripts/plant.py` (data/photo_picks.json + survey -> data/trees_1905.csv) ->
`scripts/build_trees.py` (-> out/trees.glb). `survey_trees.py --draft` makes `qgis/survey_trees_draft.gpkg` once; after that the file is the author's and is never rewritten.
The scripts read that layer (read only) for every survey tree; the table in survey_trees.py is only the first reading. The author corrected 13 trees on 2026-12-22 (19 readings still flagged)
and gave the 30-inch trunk to no. 41, so 41, not 40, is the tall fir JW116 shows. Setting status_1905 to 'gone' takes a tree out; moving a point moves the tree.

`data/camera_999.json` and `camera_BB411.json` are cameras solved here. The Oriental model's own BB411 match misses the kiosk and stairs by a long way; this one stands 30 ft further back
(lamps within 25 px, kiosk 50 px off).

Gone by 1905: 40 survey trees (under buildings, or absent from a matched photo). Left out: 16 (on a walk or road, or no height written). Kinds simplified; species of the photo trees judged by shape.

## Camera correction (2026-12-22)
`plant.py` scaled the vertical camera shift by the photo's height; cams.json gives it as a share of the WIDTH. Fixed: photo trees at Washington, California,
Oregon, Fine Arts, the Auditorium and the hospital moved, mostly 5-30 ft, and now stand where their photos show them. The hospital's right-hand tree is
pinned at 172 ft (beside the building's corner), as its foot is at the ground's horizon.

## West of the Grand Stairway (2026-12-23)
47 trees and shrubs added from Portland Archives A2004-002.781 (from the Trail) and UO PH037 b225 00025 (from the terrace), 14 of them the bushes along the loop road.
Those seen in both stand where the two sight lines cross, good to about 10-20 ft. Those only in A2004-002.781 (the clump on the upper lawn, everything by the promenade) are rougher, 20-40 ft:
its camera grazes the slope, so it gives direction and height well and distance badly. Each tree's `why` says which photos it rests on.
Survey firs 82 and 86 came out: the photos show open lawn at 82, and the fir taken for 86 stands about 65 ft west of it. Firs 84 and 85 stay, with fuller crowns.
Known misfits: the tall ragged conifer draws about 25 ft left of its place in A2004-002.781; in b225 00025 firs 84 and 85 draw to the right of the one big fir seen there, partly
because the statue beside them is also about 15 ft off in that match.

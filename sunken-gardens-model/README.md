# Sunken Gardens, 1905

The Sunken Gardens in Columbia Court (ground plan 89), with the court's central fountain (91), the two statue fountains at the gardens' inner ends, Sacagawea at the northwest end and the Remington group's round lawn at the southeast end.

## Plan
`scripts/plan.py` reads the author's trace in `qgis/walks.gpkg` (walk_areas) and never writes to it. The trace gives:
- the two garden halves;
- the octagonal fountain, which is the model's origin;
- the Sacagawea statue's circle.

The frame: Z runs along the axis toward the southeast, X across toward the Agricultural Building, in feet.

Inside each half, as Z01503 shows it (author):
- a walk round the foot of the banks (the square);
- a circle walk between the two side flights, with the round bed inside (the ground plan puts its round bed there);
- walks straight on from each flight's foot to the circle, and along the axis to both ends.

The ground plan's four corner beds are not modelled; the photo shows lawn.

## Heights and positions
A camera match of UO PH037 b228_Z01503 (`scripts/camera_match.py`, rms 2.3 px) gives:
- **Depth:** the garden floor is 5.7 ft below the court (was 5.0; joint match of Z01503 and b228 00072, 2026-12-22).
- **Banks:** they run 13.3 ft from rim to toe (same match).
- **Side flights:** centred 133 ft from the fountain, at mid-length, a lamp either side of each (was 167, from a wrong focal length for Z01503). This was measured on the southeast half; the northwest half is assumed the same.
- **Remington group:** at z 337 ft on a lawn of 41 ft radius, pedestal 16.6 x 10.5 ft (was z 315, 28 ft; bollards and base in Z01503 and b228 00072, which disagree on the radius: 45 and 34).
- **Camera:** about 28 ft up and 386 ft out, so the view was taken from a building.

## What's modelled
- **Rim:** seven evenly spaced positions across the near end (a lamp at each corner and urn pedestals between) set the pedestal spacing round the rim. Pipe rails run between the pedestals (Z01553, Z01503).
- **Spray lamp standards:** at the corners. They come from the shared template in `building-kit/furniture.py`, built from Z01553 and its close-up. The template follows the author's fair-time bulb photo: 26 light-painted arms rising as one stem out of a wide shallow saucer and peeling off in four rings like a flower: 3, 6, 12 and 5 from the top (the author's reading of a two-lamp photo). Each is one continuous arc swept as a round tube (author: no kinks), the socket and globe carrying on along the arm: nearly level on the top ring (author), steeper each ring down (15, 35, 55, 70 degrees); the droop least on the top ring and growing ring by ring (author), and a frosted round globe (about 1 ft) under each socket. The author recalls the order was for Edison lamps in frosted globes. The March close-up shows the standard before painting and globing.
- **Central fountain (00761):** an octagon from the trace, three steps, a basin, a square pedestal and bowl, and eight round posts at the outer step's corners.
- **Statue fountains (00788, 00761, Z01503; author):** one at each garden's inner end, facing into its garden. Each is a staff block with a niche and a shell bowl, a shell-shaped basin reaching into the garden, and short flights either side. On top stands a bison-and-lynx group, a different one at each garden (Z01503 shows both). Neither the Sanborn nor the ground plan shows them; the ground plan's statues 90/92 sit on the cross axis and are not modelled.
- **Sacagawea:** a pedestal on a round lawn (the trace) with a stand-in figure.
- **Remington, Coming Through the Rye:** four riders abreast as stand-ins, on a round lawn ringed by bollards and chain.

## Where it's shown
- Fair viewer v67 (2026-12-14) and the public archive 380d00c (id `sunken-gardens`; no Sanborn block, so it replaces none).
- Both viewers' 1905 ground is changed for it by `../scripts/terrain_cuts.py`, which reads `out/placement.json`:
  - **Graded court:** inside `grade_polygons_2913` the pre-fair survey (77-92 ft across the court) is set to one sloping plane (`scripts/court.py`: 88.0 at the fountain, rising 1 ft per 100 toward the Foreign Palace and 0.55 per 100 toward the boulevard; evidence there) and blended back over 30 ft. The whole model is sheared to it.
  - **Cut:** inside `cut_polygons_2913` it follows the banks (`bank_run_ft`) down to the floor, 0.4 ft under the model.
  - **No poke-through:** the cut starts 1.42 mesh cells early (8 ft cells in the fair viewer, 12 ft in the archive), so no mesh triangle rises through a bank. The dip that leaves outside the rim is covered by the model's 18 ft `apron` round each garden, which the viewers keep; they drop the `ground` court.
- Hooked into `../scripts/build_block_model.py` (combined DEM only) and `portland-base/scripts/export_engine.py` (c1902_05 grid, +2.10 ft to NAVD88). Any later `*-model/out/placement.json` with these keys is picked up the same way.

## Open
- **Northwest half:** not seen in a matched photo.

## Running it
```
python scripts/prep_photos.py      # the match photos into viewer/photos
python scripts/camera_match.py     # fit; writes viewer/cams.json and review/match_*.jpg
python scripts/build_gardens.py    # out/sunken_gardens.glb, out/placement.json
python scripts/build_artifact.py   # out/artifact/ for publishing
python ../building-kit/furniture.py   # the standalone spray lamp (building-kit/out/spray_lamp.glb)
```

**Statues (2026-12-22, `building-kit/statues.py`):** Sacagawea (bronze, facing the lake), Coming Through the Rye, and the two bison-and-lynx groups replace the stand-ins. Southeast: the bison on one knee over a lynx (AWC2876). Northwest: the bison down, a lynx on its back and another at its side (00788; corrected 2026-12-23).

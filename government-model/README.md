# U.S. Government group, 1905

The Government Building, its two curved peristyles, and the Alaska & Philippines and Fisheries pavilions, modelled
as one group (`out/government.glb`), placed on the Sanborn outline of the main building (feature 345) with the
other four parts in the same frame.

## Sources
- **Plan:** June 1905 Sanborn, sheet 2 inset (expo-model.gpkg features 345 main, 342 / 348 peristyles,
  343 Alaska & Philippines, 349 Fisheries), symmetrised about the main building's cross axis (`scripts/plan.py`).
  Main IoU 0.987; the peristyles (circle fits, rms 2.2 ft) and pavilions land within 5-8 ft of their outlines.
- **Heights:** joint camera match (`scripts/camera_match.py`, `data/photo_points.json`), none mirrored:
  Portland Archives A2004-002.8159 (lake front, rms 4.5 px), OSU lantern slide 49-3 (from the hills, 7.7 px),
  UO PH037 b225 00127 (court front, 8.5 px).

## Findings
- Towers: shaft ledge 174 ft, belfry upper cornice 203, lantern top 249 (the gallery's "up to 255").
- Main building: one broad gable roof over the whole 248 ft width, eaves 91 ft, ridge about 141; the arcade cornice
  is at 67 with an attic storey above. Each end wall is a pediment over an apse with a ribbed half-dome (top 104.5).
- Peristyles: open colonnades about 31 ft to the balustrade (Sanborn 30), quarter circles 33 ft deep.
- Pavilions: a 2-storey block at the inner end, 56 ft along the building and a little deeper than the rest
  (Sanborn "1=2 / 1=1 1/2"; author, 2026-12-14), with eaves at 39 ft and curved gables to 76.5 ft on its court and lake
  faces (round window, door); the peristyle meets its court side. A 1.5-storey wing runs on to the outer end: eaves
  33, ridge 60, a curved end gable (62) with a great lunette window. The Fisheries Building is the pavilion in
  OSU 49-3 behind the Life Saving Station (author, 2026-12-14). A view of its court face (author, 2026-12-14) gives the block's
  gable detail: scrolls over the full width with tiled hoods at the corners (about 47 ft), a quatrefoil, and only an
  arched door in a pilastered frame with a scroll pediment below; the wing has five high windows on each side with
  four spiked finials on pedestals between them along the eave. A hill view (author, 2026-12-14) shows the block's
  roof rising well above the wing roof, its ridge (72 ft) just under the gable heads, with a skylight on its slope. A close view of the wing's outer end (author, 2026-12-14): the gable
  sweeps from small corner curls (over tiled hoods where the side cornices return) up to a ledge and a
  flat-topped crest under a moulded cap that overhangs and curls up at its ends; below it one big window with a segmental head, hood moulding, mullions and a transom,
  and a small door under it. Every curved gable (wing ends and block gables) carries a projecting moulded
  coping along its whole top edge (author, 2026-12-14). Proportions are read as fractions of the end's width. Sanborn fit: Alaska IoU 0.94, Fisheries 0.93.

## Assumptions
- The back (north-west) side has no photo: two storeys of arched windows, like the ends.
- Roofs red with a grey-green glazed band along the main ridge between the towers (colour panorama, author 2026-12-14); the end domes are not seen in colour and stay dark grey.
- Both pavilions are built alike, mirrored (gp044 shows the Alaska one's block with the same curved gables).
- Left out: the Fish Hatchery (no photo) and the Life Saving Station (a separate exhibit).

## In the viewers (2026-12-14)

Added to the fair massing viewer (v57) and the public archive model (commit 6affe07). One GLB stands for five Sanborn
blocks, so both viewers gained an optional "also" list on a detail model: the fair viewer's DETAIL entry names the
Alaska and Fisheries Buildings (all three "U. S. Government Building" blocks match by name), and the archive's
DETAIL_MODELS entry f345 lists f342, f348, f343 and f349.

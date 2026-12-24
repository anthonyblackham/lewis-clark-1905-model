# Utah Building, 1905 (expo feature 91, ground plan no. 21)

`scripts/plan.py` (Sanborn frame) -> `scripts/camera_match.py --write` (three photos -> `data/fitted_dims.json`, `viewer/cams.json`)
-> `scripts/build_utah.py` (`out/utah.glb`, `out/placement.json`) -> `scripts/build_artifact.py` (`out/artifact/`, the review page).
`scripts/people.py` is the scale check.

## Sources
- June 1905 Sanborn, sheet 1: outline, two storeys, open well inside, one-storey rooms behind, the Concentrating Mill.
- MCL JWpic-000117 (UW AWC2816 is the same moment, wider): the front.
- Official Photographic Co. no. 22 (`gp021_opc_0022.jpg`): the front and the south side, with the south deck.
- *Sights and Scenes*, p. 54: from the south-west, earlier (no UTAH letters; a planted mound where the south deck ends up).
- MCL JWpic-000118 (left edge, behind the Idaho porch): the south parapet and the low hip roof with a louvred gablet.
- Report of the Utah commissioners (JWpic-001192, p. 5): skylight, mill annex at the rear, "broad veranda across three sides";
  "the point of ground was cut down several feet" by a misunderstanding.

## Decisions
- **Size:** the report says the main floor was 55 x 95 ft; the Sanborn draws 53.6 x 91.2. The photos fix the proportions only. At
  95 ft the people on the porch average about 6.1 ft, at 91.2 about 5.9, so the Sanborn's size is used.
- Heights above the porch floor: capitals 20.0, cornice 23.4, parapet posts 27.2, letters 31.4, flagstaffs 43.3 ft.
- The Utah Day bunting, bust and banner over the door are left out.

## Assumed (no photo)
North side (mirror of the south); back wall and its windows; no parapet across the back; how far back the side decks run; the
skylight's size and place; ridge height (about 8 ft over the eaves, from JWpic-000118 by eye); heights, windows, door and roofs
of the back rooms and the mill (its small one-storey corner on the Sanborn is not modelled). All colours.

## Siting
The survey ground falls from 51 to 37 ft (city datum) along the front, but every photo shows the building on level lawn, as the
report's cutting-down implies. The model levels a bench at **50 ft**, the Sanborn's circled 50 beside the north front corner
(`BENCH` in scripts/build_utah.py, written to placement.json, applied by scripts/terrain_cuts.py with 30 ft banks). The bench's
outline is an estimate from the photos. The 1902 survey stops partway across the mill's site; past it the viewer grades today's lidar.

**2026-12-22:** the two front steps raised (treads .64 and .92 ft) so the drawn lawn no longer buries them. The front walk to the road (JWpic-000117) is drawn by lakefront-model's `walks_v3.py`.

# California State Building, 1905 (expo feature 154, ground plan no. 10)

Grade 109.6 ft (fair model ground).

## Sources
- **Plan:** the June 1905 Sanborn footprint (expo-model.gpkg feature 154, "California State Building, plastered
  outside"), read square to the sheet (x south, z west) in `scripts/plan.py`: IoU 0.997, hausdorff 0.9 ft. A cross:
  east arm (the Mission front, facing the Oriental Building), north and south arms, the west arm's two-storey core
  between one-storey side wings, a tall centre block over the crossing (Sanborn 1=3). Towers: 3-storey at the front
  corners and the north arm's outer corners, a 4-storey tower with an octagon at the south arm's south-east corner.
- **Heights:** a camera match of MCL JWpic-000116 (the front and north arm from above, fair time;
  `scripts/camera_match.py`, rms ~10 px): wing eaves 35, big tower band 31 and belfry cornice 48, its dome 69,
  the octagonal tower's dome 74 (seen behind the front belfry), centre block 65, front gable 65.
  Front heights first from UW AWC2812, since 2026-12-30 from the Final Report's frontispiece; the big tower and north portal from UW AWC2813;
  the west end from UW AWC2815; the two domes framed in UO PH037 b225 00861 (19 March 1905).
- **Colour:** white plaster, red Mission tile and white domes, from the photographs (no colour source yet).

## Left out
Planting, flagpole, interior exhibits; tile courses; the portal carving is a plain surround.

## Review changes
- v2: CALIFORNIA in raised capitals on the front frieze and over the arm-end portals; the gable's missing faces
  fixed (a repeated outline point); the front entrance as a porch of three open arches with lamps, a landing and a
  flight of eight steps down from it, and the front belfries plain on their sides (a side photo of the stair, author).
- v3: the crossing's west wall above the one-storey side wings' roofs, which was missing where they meet it (author);
  the side wings' arched windows lowered under their eaves.
- v4: the centre block's low hip roof filled (on a square block its ridge is a single point, which left two
  faces empty); faces now drop repeated corners, so no other roof can do the same (author).

- 2026-12-23: the entrance refitted to UO PH037 b228 00878, scaled between the front's corners, cornice and string course:
  doorways 15.3 ft apart, the middle one 12.1 ft wide and the others 8.1, plastered arched recesses over the doors (1.5 ft deep, by eye), a
  white-shaded lamp on a chain before each, no windows beside them, one cornice right across at 30 ft and none at the eave line (author).

- 2026-12-23: CALIFORNIA in plain block capitals drawn from UO b228 00878 (2.05 ft high, 17.3 ft long; no font needed); on the arm ends in
  dark letters round the arch (JWpic-000116 for the north, the south assumed). Still to do there: JWpic-000116 also shows a deep arch and a
  quatrefoil window at the north door, which the model has only as a plain portal (author).

- 2026-12-23: the arms' tile roofs stop at the back of the towers and fronts, where their eaves ran out through them (author; JWpic-000116, OSU
  slide 7); no eave or string course round the back towers.

- 2026-12-23: hanging lamps at the side doors: north by JWpic-000116 and west by AWC2815 (heights by eye), the south assumed to match (author);
  the ledge over the arm-end doors raised clear of the arch.
- 2026-12-23: the west end remade from AWC2815. It was closed off by a plain windowed wall, with the door hidden behind. Now a closed lower storey
  with the arched door, engaged columns, CALIFORNIA and the lamp, and on it an open balcony with a dark railing, the gable's wall set back. Widths
  scaled from the photo; heights by eye.

- 2026-12-30: the south-east tower remade from the frontispiece of the California commission's Final Report (1906, archive.org
  finalreportofcal00calirich), its camera solved on the front and the north-east tower (about 1 ft): a plain square base to 42 ft, two
  octagonal bell stages (cornices at 54 and 64 ft), a smooth dome (crown 73.8) and a square lantern (top 80). It had been a single stage and
  a drum with ribs and pinnacles, copied from the north-east tower. The south side's arches are assumed like the east's, the west side plain.
  The report names the missions copied: east San Antonio de Padua, north Carmel, west Dolores, south San Luis Rey (this tower, which held a
  chime of mission bells), the dome San Juan Capistrano.

- 2026-12-30: the front remade from the same frontispiece, squared to the wall with that camera (about 1 ft): the gable's stepped outline (cap at
  65.7 ft, ball at 68.8), bell arches 5.8 and 4.9 ft wide with beams, bells and corbelled ledges, cornices at 33.1 and 44.7, doors to 20.5 from a
  landing at 5.2, the belfries' narrower top stage and stepped caps (cap steps by JWpic-000116). The wings' upper windows were 6 ft too low and in
  pairs: now single sashes at 27-31 ft over half-round windows on a string course at 14.7, spaced from the photos on the courtyard walls
  (JWpic-000116 north, the frontispiece south; the south side of the east arm mirrors the north) and by the same rhythm elsewhere (assumed).
  The north arm's balcony is dark wood on slanting struts with three doors, its deck at 22.9 ft; AWC2813, before the opening, has it pale. The
  north-east tower's dome is smooth and its windows sit under the band. The recessed panels under the half-round windows are left out.

## Paths (2026-12-22)
`path_polygons_2913` in placement.json: the gravel before the east stair and the walk along its foot behind the planted strips (JWpic-000116,
UO b228 00878; the south half mirrors the north). The south door's walk is assumed.

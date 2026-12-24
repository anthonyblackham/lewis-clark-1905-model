# California State Building, 1905 (expo feature 154, ground plan no. 10)

Grade 109.6 ft (fair model ground).

## Sources
- **Plan:** the June 1905 Sanborn footprint (expo-model.gpkg feature 154, "California State Building, plastered
  outside"), read square to the sheet (x south, z west) in `scripts/plan.py`: IoU 0.997, hausdorff 0.9 ft. A cross:
  east arm (the Mission front, facing the Oriental Building), north and south arms, the west arm's two-storey core
  between one-storey side wings, a tall centre block over the crossing (Sanborn 1=3). Towers: 3-storey at the front
  corners and the north arm's outer corners, a 4-storey octagon at the south arm's south-east corner.
- **Heights:** a camera match of MCL JWpic-000116 (the front and north arm from above, fair time;
  `scripts/camera_match.py`, rms ~10 px): wing eaves 35, big tower band 31 and belfry cornice 48, its dome 69,
  the octagonal tower's dome 74 (seen behind the front belfry), centre block 65, front gable 65.
  Front proportions from UW AWC2812 (cornice 30, attic 42); the big tower and north portal from UW AWC2813;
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

## Paths (2026-12-22)
`path_polygons_2913` in placement.json: the gravel before the east stair and the walk along its foot behind the planted strips (JWpic-000116,
UO b228 00878; the south half mirrors the north). The south door's walk is assumed.

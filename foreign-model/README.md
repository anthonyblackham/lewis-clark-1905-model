# Foreign Palace (Foreign Exhibits Building), 1905 (fair feature 111)

Parametric model of the Lewis and Clark Exposition's Foreign Palace. It was lettered LIBERAL ARTS in March 1905 and FOREIGN EXHIBITS at fair time.

## Sources
- **Plan:** the June 1905 Sanborn footprint (expo-model.gpkg fid 61), symmetrised in `scripts/plan.py`. It agrees with the Official Catalogue floor plan n117. Overall 473.2 x 125.2 ft, with 29.8 ft corner towers and a 94.8 ft centre pavilion on each long side.
- **Heights:** a joint camera match (`scripts/camera_match.py`, `data/photo_points.json`) of three photographs, none mirrored:
  - JWpic-000128 (Multnomah County Library, the south-east end and north-east side, fair time; rms 11 px)
  - OSU lantern slide 49-12 (north-east side and north-west end; rms 22 px)
  - OSU lantern slide 49-13 (north-east side and south-east end; rms 10 px)

  The fitted values are in `data/fitted_dims.json`:

  | Part | Height |
  |---|---|
  | Roof edge | 49 ft (Sanborn: 46 to the eaves) |
  | Main ridge | 71 ft (probes) |
  | Corner-tower corbel table | 54 ft |
  | Corner-tower cap apex | 82 ft |
  | End loggia eave | 44 ft |
  | Great arch crown | 47.5 ft |
  | Pavilion balustrade | 81 ft |
  | Pavilion tower apex | 102.5 ft (Sanborn: towers up to 102) |

## Findings
- **End loggias:** the arches stand flush with the corner-tower faces. The Sanborn line 12.9 ft in from each end is the loggia's back wall.
- **Corner towers:** the photos show plain square corners, so the Sanborn's stepped notch at each tower base is left out. Without it the footprint overlap with the Sanborn is 0.983 (0.989 with it).
- **Centre pavilion:** a transept across the full width, with a tower at each of its four corners. OSU 49-13 shows the rear pair behind the front pair, so the model has eight towers; the Sanborn count is six. The two long sides are modelled alike, following the plan.

## Assumptions
- **Main roof:** a low hipped band from the eaves up to a flat deck at 56.5 ft (the Sanborn gives 56 to the top). A gabled monitor 24.4 ft wide runs down the middle, carrying the slope up to the 71 ft ridge (author's markup, 2026-12-14; the monitor's gable end shows in JWpic-000128).
- **Roof colours:** from a coloured view (author, 2026-12-14): the main and loggia roofs are dark grey, and the tower caps and window hoods are red.

## Placement
`place.fit(plan.outline_xz(), W/2, 111, 'N')`: rotation -56.22 deg, so the plan top faces north-east. Grade is 90.6 ft, floor 94.2 (city datum; was 94.5, the pre-fair survey's median, until 2026-12-22). Evidence: `../sunken-gardens-model/scripts/court.py`; the ground round the palace: `scripts/foreign_ground.py`. Steps follow JWpic-000128 (southeast), b225 00912 (northwest) and b225 00794 (portal).

## Build
```
python scripts/build_foreign.py
python scripts/build_artifact.py
```

## Side doors and lawns (2026-12-22)
- Four side doors, 118 ft either side of the middle on both long walls: catalogue plan n117 for the count and place; JWpic-000128 and OSU 49-12 (garden
  side), UO b216 00784 (hill side) for the doors, landings, steps and low side walls. Step count and landing depth read by eye.
- The model lays out its own lawns (`foreign_ground.py`), replacing the standard border: an unbroken strip per wing, cut only at the stoops. Garden
  side about 16 ft beyond the towers (JWpic-000128); the hill side's width is by eye.

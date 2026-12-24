# Washington State Building, 1905 (feature 150)

A parametric model of the Washington State Building (ground plan no. 11) as it stood at the fair.

## Sources

- **Plan:** the June 1905 Sanborn (expo-model.gpkg feature 150), read in the building's own axes and made symmetric (`scripts/plan.py`, IoU 0.975 with the traced outline). It shows a two-storey block, 40 ft, "plastered outside, staff trimmings".
  - A long two-storey porch across the middle of each long face, between corner pavilions. Its back wall is 11.7 ft in at the ends and 22.5 ft in at the centre.
  - An end wing 89 ft wide stands 11.5 ft out from each end, with its own short porch.
- **Heights:** a joint camera match (`scripts/camera_match.py`) of three photos:
  - OHS bb000381 (Kiser Photo Co.): the north front and the west end. It is a panorama, so it fits loosely (rms 9 px).
  - MCL JWpic-000119: the east end from above (rms 2.7 px). It also shows the pad and the end stair.
  - UO PH037 b216_00075: the EAST end from the north-east (rms 9.5 px; the plan is symmetric, so it was first matched, and labelled, as the west end).
  - Results: porch floor 7.5 ft above the walks, columns 23.3 ft, cornice 36.7 ft, pediments 45.6 ft, porch attics 47.4 ft.
- **Front:** the long porch with THE STATE OF WASHINGTON on its frieze faces north. In BB381 the California Building shows behind its west end.

## What's modelled

- Banded white staff walls and a dentilled cornice.
- Ten fluted Ionic columns on each long porch, with a gallery band.
- Pediments over the four corner pavilions and the four wing halves.
- Lattice attics with arched-top posts over the porches.
- Two columns in antis at each end, lettered WASHINGTON.
- A balustrade and flagpoles round the roof.
- A plain white base down to the sloping ground, a flight of steps to every porch, and the rail along the north walk.

## Assumptions

- The south porch is drawn like the north one, but its frieze is left plain and no photo shows the frieze. Its low steps, the length of the porch, are in JW119 (step count assumed).
- North front (2026-12-22): BB381 shows a plain white base and a broad flight with sloping cheeks down to ground at about 97.5, 8 ft below
  the pad, where a walk with a rail runs along its foot.

## Running it

Run `python scripts/prep_photos.py`, then `python scripts/camera_match.py`, `python scripts/build_washington.py` and `python scripts/build_artifact.py`. The preview is launch entry washington-view on port 8808.

## Where it's shown
- v2: the stairs cut through the pad and banks.
- Fair viewer: in place of the Sanborn block "Washington Building".
- Public archive model, guilds-lake-archive 71b89b9, as `f150`.

## Ground, lawns and walks (2026-12-22)
`scripts/washington_ground.py` replaces the model's own turf pad and the two mounds in terraces-model with one graded surface.
- East: JW119 and b216_00075 cross within about 0.5 ft at the stair's foot, 2.8 ft below Y = 0. Lawns meet the wall at 5.6 and run down to the walk; edges from JW119.
- North: ground 7 to 8 ft below Y = 0 (BB381); walk at the foot of the stair, turf below it where the plan left bare gravel.
- West: base foot at -1, stair end about -5 (BB381). South: road about 5 ft up at the porch (JW119).
- Assumed: the south-west corner, the west walk and lawn shapes, walk widths past the photos' edges.
- The author's traces are untouched. Traced lawn 17 lies under the building and 16 is cut by the west walk (`lawn_replaced_2913`, `path_polygons_2913`).
- Review viewer cb89f62f not updated.

# Masonic Building (1905), model

Expo feature 129, "Masonic Bldg." on the June 1905 Sanborn. It is not on the ground plan. The porch frieze reads "A.F.&A.M. & O.E.S.": the Masons and the Order of the Eastern Star.
- **Shape:** a two-storey plastered house with a standing-seam hip roof.
- **Porch:** centred on its north-west front, with paired Tuscan columns.
- **Balcony:** on the porch roof. The square and compasses is on its right-hand corner pedestal and the Eastern Star on its left corner.

## Sources
- **Plan:** the Sanborn outline (qgis/expo-model.gpkg, buildings feature 129), fitted in `scripts/plan.py` (IoU 0.96): a 42 × 25.5 ft block with a one-storey porch on the front.
- **Heights:** a camera match of MCL JWpic-000108 (`scripts/camera_match.py`, `data/fitted_dims.json`, 3.5 px). UW AWC2789 is the same moment.
  - Above the pad: eave fascia 17.2 ft, ridge 26.9 ft, column tops 8.2 ft.
  - The porch's position was solved too. It is centred on the front, as the Sanborn draws it, and it only looks off-centre because of the camera angle.
  - The people on the porch confirm the scale.
- **Front details:** a straight-on view, "The Masonic Building" (copy in `../sources/user/masonic_building_straight_on.jpg`, from the author). It shows that the front is symmetric:
  - the windows: one per floor each side of the porch, and two small ones over the balcony;
  - glazed doors across the porch;
  - four steps between two blocks. The blocks sit under the column pairs, their tops level with the porch floor, and carry urns.
- **Ground:** 114.7 ft (portland-base fair model).
  - The porch floor is barely above the ground at the walls, yet four or five steps lead down to the walk. So the house stands on a 2 ft earth pad, built up here.

## After the fair: 1209 NW 26th Ave?
Portland Historian ("A little-known survivor from the 1905 Lewis and Clark Exposition", March 2024) says the building was moved off the grounds to become a house near NW 25th and Overton. It suggests 1209 NW 26th Ave as the house. Today's data agree with this model:
- **Building record:** City of Portland building footprints (Basemap_Color_Buildings) give 1209 NW 26th Ave a build year of 1905.
- **Footprint:** the main roof outline is 30.5 × about 46.5 ft. This model's roof outline is 30.5 × 47 ft (42 × 25.5 ft walls plus 2.5 ft eaves).
- **Porch:** the footprint has a projection about 17.7 ft wide, centred on the long side that faces the street. The fair porch is 17.5 ft wide.
- **Roof:** in DOGAMI lidar the roof rises 8.8 ft from the eaves to the ridge. This model's roof rises 9.1 ft.
- **Foundation:** the eaves are now about 21 ft above the ground, against 17 ft here. That fits a house set on a taller foundation when it was moved.
- The query results, the lidar tiles and a plot of the footprint are in `data/today/`.

## Guesses
- No photo shows the back or the north-east side. The south-west side is seen almost edge-on.
  - The windows on the back and the north-east side are assumed.
  - The south-west side's windows are only roughly placed.
- The Eastern Star's colours are a guess, since the photo is black and white.
- The pad's size and slope are a guess.

## Build
- `python scripts/build_masonic.py` writes `out/masonic.glb` and `out/placement.json`.
- `python scripts/build_artifact.py` writes the review viewer.

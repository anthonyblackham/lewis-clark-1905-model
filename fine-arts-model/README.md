# Fine Arts Building (1905), model

Ground plan no. 16, the Fine Arts Building: the Sanborn's "Museum of Art", expo feature 146.
- **Sanborn note:** "Area 7,900 sq ft, hollow artificial stone walls, 16 ft to eaves".
- **Form:** an L of top-lit galleries.
  - A long wing runs north-south on the east, with the entrance front at its north end.
  - A shorter wing runs along the south.
  - The inside corner is cut on the diagonal behind a small white colonnade.
- **Frame pieces at the west end:** a frame entrance (feature 381) stands against the south wing's west end. Two small frame pieces stand beyond it: an open shed (148) and a kiosk (372).

## Sources
- **Plan:** the Sanborn outlines (qgis/expo-model.gpkg, buildings features 146, 381, 148, 372), fitted in `scripts/plan.py`. IoU is 0.988 for the building and 0.986 for the frame entrance.
- **Entrance front:** a camera match of MCL JWpic-000164b, the same picture as Sights & Scenes p. 32 (`scripts/camera_match.py`, 3 px).
  - The photo looks south at the entrance front. The courtyard, the colonnade and the south wing's north wall are behind it.
  - The end wall's four corners alone leave the camera's tilt and the photo's crop free. So the camera is solved together with the far wall, standing on the fair model's ground about 4 ft lower there.
  - Results: the wall is 16.5 ft high at the front (the Sanborn says 16 ft to the eaves); the camera is about 58 ft out from the front and 8 ft above its foot.
  - The portal is read off the photo onto the front wall: an 11 ft door in a white casing between stepped stone piers, a white frieze, and a deep cornice 13.4–15 ft up.
- **Roofs and the south side:** the bird's-eye stereo view from the hill, LoC 2022653974 (J. A. Blosser, 1905, no. 654), used by eye.
  - It shows low hip roofs just showing above the walls, and the long south wall with its pilasters.
  - It also shows the frame entrance at the west end.
  - Its camera could not be fixed from the few points it gives, so it has no overlay.
- **Skylights:** the gallery interior (MCL JWpic-000156) is top-lit, so there are skylight strips along the ridges.
- **Ground:** it slopes. On the fair model's ground (qgis/terrain/combined_dem.tif):
  - 118.1 ft at the entrance front (GRADE);
  - about 120 in the courtyard;
  - about 114 at the south wing's west end.
  - South of the fair model's edge, the 1902–05 surface (portland-base) is used, brought to the city datum.
  - The floor is level, a step up from the front, and the eaves are level. The walls run down to the ground on the low side.

## Guesses
- No photo shows the east side or the south side close up. Their pilaster spacing (about 12.5 ft) follows the west wall in the photo.
- **The colonnade:** six white columns under a flat entablature, set 8 ft in front of the cut corner's wall.
- **The west entrance** (the author's crop of the bird's-eye view, sources/user/fine_arts_entrance_gate_crop.jpg):
  - the frame entrance (381): white walls with doors and windows, a low hip roof over each leg of its L;
  - an iron carriage gate between stone piers, between it and the porch building;
  - the porch building (148) and the ticket booth (372) share one stone foundation built into the falling hillside, its top level with the gate;
  - both have the red hip roofs of the main entrance's booths (entrance-model). The porch is open and railed at the west end.
- **Roof pitch:** 3 in 12.

## Build
- `python scripts/build_fine_arts.py` writes:
  - `out/fine_arts.glb`: the building, for the fair viewer;
  - `out/fine_arts_review.glb`: the building on its ground, for the review page;
  - `out/placement.json`.
- `python scripts/build_artifact.py` writes the review viewer.

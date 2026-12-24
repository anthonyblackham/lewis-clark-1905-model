# Oriental Building, 1905 - model

Parametric model of the Sanborn's "Oriental Palace" (expo feature_id 128, ground plan no. 2; Angelus called it the
Foreign Exhibits Bldg. in Jan-Feb 1905), fair-time state, built 2026-12-14 with building-kit.

## Sources
- **Plan** (`scripts/plan.py`): the June 1905 Sanborn footprint (expo-model.gpkg buildings feature 128) put in the
  building's own axes (long axis 123.2 deg ccw from east, apse to the north-west) and made symmetric; IoU 0.987,
  hausdorff 2.9 ft. Checked against the Official Catalogue main floor plan n128 (and gallery n125).
  - Hall 127 ft wide; corner pavilions at the entrance end and a transept, each projecting 17 ft with a 3-ft centre
    bay; the entrance frontispiece (piers and a recessed arch) in the end wall; a half-round apse of 50 ft radius.
  - Towers: the Sanborn marks two on each corner pavilion and two at each end of the transept (it shows only one on
    the south-west transept end; modelled as a pair, like the rest).
  - Side doors where plan n128 puts them (x -55.6 and +22.8 ft); the camera match put them at -56.5 and +23.9.
- **Heights**: the Sanborn prints 40 ft to the eaves and 68 to the top of the roof and small towers. A joint camera
  match of two fair-time photos of the north-east long side (OHS bb000411, MCL JWpic-000127; both from above the
  grand stair, about 40 ft up and 200 ft out; 5.5-5.9 px rms) solved the free heights:
  - cornice top 38.2 (modelled 38.5), floor 2.8 (3), balustrade top 44-46.5 (45);
  - tower dome crowns 69 (Sanborn 68), belvedere arcades 45.5-50.6;
  - the vault's glazed ridge skylight: ridge 78 ft, from the entrance end to x 123 over the half-dome. The Sanborn's
    68 matches the towers, not this ridge. Vault crown modelled at 70, springing at 44.
  - Vault width (v2, author): the vault and half-dome spring from the galleries' column lines on catalogue plan n128,
    25.5 ft in from the long walls and 11.6 ft in from the apse wall, so the half-width is 38 ft. That leaves a flat
    gallery roof along the hall and a walkway about half as wide all round the apse, inside its balustrade, as the
    Sanborn's dashed balcony line and a close photo of the apse show.
  - v3: a 5.5-ft drum carries the half-dome up from the roof deck (38.5) to its springing (44), like the curbs along the vault.
- **Entrance end** (UO PH037 b225 00715, 28 Jan 1905): the vault ends in a glazed lattice lunette behind a tall
  round-arched frontispiece with a cartouche; the recess has a lunette, an arched window and the doors.
- **Entrance steps** (author, 2026-12-21): OHS bb000409 and UW AWC2798 show the flight cut into the turf bank, its bottom step, the foot
  pedestals' fronts and the bank's foot in one line. A camera fit of bb000409 (stitched-looking panorama, so rough) puts that line at
  x -161.5 and the steps ~32 ft wide. The photo shows ~16 risers (~8-9 ft); 11 are modelled, for the 5.5 ft to the walk's graded level.
- **Colour** (v4, author 2026-12-14): from the coloured panorama ("Panoramic View of Lewis and Clark Centennial Exposition and Oriental Fair", photographed by Ford, copyright 1905 by Robert A. Reid), where the building is labelled "Oriental Exhibit Palace":
  warm ivory staff walls, a dark green vault and half-dome, a slate mauve-grey roof on the ridge skylight with
  blue-grey glazing (the lunette the same), and red-brown domes on the small towers. A tinted panorama, so the hues
  are approximate; v1-v3 had used a bronze-grey for the vault and domes.

## Not modelled (author: later, separately)
- The grand stair, the domed bandstand kiosk and the gardens in front.
- Interior (galleries, booths).
- **Raised 3 ft** (author, 2026-12-21): LoC stereograph 2022653983 and OHS bb000409 both show the ground ~3 ft below this model's old
  ground line, so y 0 is now at 113 (`GRADE`) and the ground at the walls (`GL`, y -3) stays at 110. Read off the stereograph's fitted
  camera at the same time: door sills at y -1 with four steps, door heads and transoms lower, both rows of windows (5.8-14.2 and
  21.6-27.8), a base wall about 6 ft high under the moulding. The front flight has 16 risers in the same place on the walk.

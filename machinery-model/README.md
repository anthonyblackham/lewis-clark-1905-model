# Machinery, Electricity and Transportation Building, 1905 - model

Parametric model (expo feature_id 21, ground plan no. 6), fair-time state, built 2026-12-14 with building-kit.

## Sources
- **Plan** (`scripts/plan.py`): the June 1905 Sanborn footprint (expo-model.gpkg buildings feature 21), read in its
  own axes (the building is square to the grid), checked against the Official Catalogue floor plan n84.
  - Main hall: Sanborn 1=2, "40' to eaves - 60' to top of roof", about 100 ft deep, 506 ft long.
  - Two wings of 1 1/2 storeys (Sanborn 1=1 1/2) reach west from its ends: the court front is a U, 277 ft between
    the wings.
  - Behind: the Sanborn's "W.C." (the plan's MEN / WOMEN bay) is modelled; the "Shed" beside it is left out (author).
  - North end: "Farming Machinery Exhibits", 1 storey, drawn dashed (open-walled), out to the skew street line. Its
    width follows the plan's North Side Annex (32 ft at the back, 28 at the front). Modelled as a lean-to on posts.
  - Doors and steps from plan n84: the centre entrance, big doors on the court front beside each wing and on the back,
    a door in the west face of each wing.
- **Heights**: read off the two square-on court-front photos, MCL JWpic-000125 (fair time) and UO PH037 b225 Z01552
  (30 Mar 1905), scaled by the 277 ft between the wings (3.59 px/ft at the main wall in the 1600-px JW125 copy).
  A camera match of JW125 with these heights fixed fits its seven points to 2.1 px rms (`scripts/camera_match.py`).
  - Main eaves 30 ft, not the Sanborn's 40: both photos give 29-31.
  - Roof: hipped, 58 ft at its flat top, with a skylight curb to 60 (Sanborn 60).
  - Wings: parapet 33 ft, flat roofs.
  - Centre gable: round head to 62 ft (Z01552 about 60), shoulders at 50, coves down to pedestals at +-21.5 ft with
    finials and flagpoles; an eight-pointed star window; a low hipped hood across the entrance at eave height.
  - Windows: one high band of lattice windows, sill 19 ft, head 26.5, 15.3 ft apart.
- **Colour** (author's colour view, 2026-12-14): the main hall's roof red with a flat-topped skylight along its middle,
  light grey; the wings' roofs not red (pale flat roofing).
- **Statue group**: "A Step Toward Civilization", Solon H. Borglum, made for St. Louis in 1904 (Borglum papers, Archives of American
  Art item 11670; Missouri Historical Society N31041). The Portland guide credits A. A. Weinman, which looks like a slip.
  It stood about 160 ft out from the entrance in Concourse Plaza, facing west, at about E 7637693, N 690238 (JW125 and UO b228 00107
  cross there, +-10 ft). 00107 is NOT mirrored: the smoke stain over the wagon door is on the same side in JW125.
  Pictures: Sights and Scenes p. 62 and Reid 1905 (south side), the St. Louis photo (north side). `building-kit/statues.py`.
- **Levels (2026-12-22)**: y 0 = 68.3 (was 65.7), from 00775 and JW125. The ground climbs about 7 ft along the front, north to south.
  `scripts/machinery_ground.py` holds the ground, the statue's place and the plaza's lawns and walks. The back doors' heights are assumed.
- **Lawns**: based on JW125 and 00107, then simplified to plain curves about the statue (author, 2026-12-22); the lawn north-east of the
  crescent mirrors the southern one and is partly assumed. The author's trace is only read (`lawn_replaced_2913` leaves it out here). After a change run
  `scripts/build_landscape_draft.py --fit --only 7637010,689950,7638050,690520`, then the walks. (Without --only, other lawns shift.)

## Not modelled / assumed
- The back and ends are not photographed: the window band is carried round.
- The wings' upper loggia (JW125, north wing's inner face) is simplified to the window band.
- Flagpoles on the front roof slope at the positions read off JW125; the back slope's are not seen.
- Interior (timber posts, skylit nave, UO b225 Z01528) not modelled.

The Sanborn shed left out behind the building is open ground (`not_built_2913`), with a straight gravel strip along the back fence (assumed).

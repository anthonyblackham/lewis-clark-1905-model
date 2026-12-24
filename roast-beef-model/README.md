# Roast beef sandwich stand on the Trail (1905), model

Sanborn feature 221, "Roast Beef Sandwiches" (June 1905, sheet 2, Trail panel); ground plan no. 67 "Roast Beef".
- A one-storey frame stand fronting east on the Trail.
- The Land of the Midnight Sun abuts its south side; the Carnival of Venice entrance abuts its north side.
- The Sanborn marks a brick fireplace near the front (the spit roaster) and a narrower back part with stairs.

This stand is the template for the second "Roast Beef Sandwiches" stand, feature 48, a standalone building beside the Missouri Building.

## Sources
- **Plan:** the Sanborn outline (qgis/expo-model.gpkg buildings feature 221), fitted in `scripts/plan.py` (IoU 0.98).
- **Front:** UO SCUA PH037 00653, camera-matched (`scripts/camera_match.py`, 3.8 px). 00652 is the same front.
  - Three equal open bays between square posts: 15.5 ft to the opening tops, with quarter-round brackets in the corners.
  - A plain entablature to 18.9 ft.
  - A lattice-railed roof deck, with its rail top at 20.6 ft.
  - The big "HOT ROAST BEEF SANDWICH 10¢" sign, 21.6–25.4 ft, set about 3 ft back on the roof between two flagpoles with flags.
- **The roaster:** UO PH037 00651. The centre bay's white glazed-brick wall, with four roasts hung on chains over drip pans in an iron roaster, an oval sign above, a "SANDWICH 10¢" panel below and a brass rail in front.
- **Dining rooms:** in 00653 the side bays are open dining rooms with tables, each with a hanging "HOT ROAST BEEF SANDWICH 10¢" sign and a "Special to day COFFEE 5¢" card.
- **Which stand:** the photos are catalogued "48 / 221". They show this Trail stand:
  - a big steep roof is pressed against its left (south) side, which is the Midnight Sun;
  - a bunting-hung Trail attraction stands to the right;
  - it faces a plank street.
  - The author agreed (2026-12-19).
- **Stand 48:** the author found it in Multnomah County Library's Preservica (asset sdb:IO|1021fd41-ca89-4818-ad34-c724ed4e2f65), behind the Missouri Building's north-east corner, with the same lattice roof rail. The author's crop is sources/user/missouri_ne_corner_roast_beef_48.jpg.

## Guesses
- The sides, the back and the back part's height (11 ft).
- The depth of the dining rooms (28 ft) and of the roaster wall (6 ft back).
- The tables, and where the back stairs stand.

## Stand 48 (beside the Missouri Building)
- Built from this one, as the author asked, with `python scripts/build_roast_beef.py --f48` (writes `f48/out/`).
- The same front, scaled to the Sanborn's 40 x 61 ft rectangle (IoU 0.97): three equal bays and the sign centred.
- It is squared to the Missouri Building, with its 40 ft front facing north-west like the Missouri front. It has no back part.
- Detailed in its own function (`build48`), since it stands alone: verandas on its open north-west and north-east sides, with round columns, a baluster rail and striped awnings, from MCL JWpic-000114 (see f48/README.md).

## Build
- `python scripts/build_roast_beef.py` writes `out/roast_beef.glb` and `out/placement.json`.
- `python scripts/build_artifact.py` writes the review viewer.

# Government peninsula: Life Saving Station (f360), Piehl's restaurant (f351), grounds, totem poles

Run: `python scripts/build_peninsula.py` (out/peninsula.glb, peninsula_review.glb, placement.json), `python scripts/make_viewer.py`.
- Frame: origin E 7635000, N 692300, no rotation; GLB heights are city-datum elevations (lake 18). scripts/grade.py is the ground (the DEM reads ~6 ft low here).
- Plans, shore, landings, seats, hatchery: Sanborn June 1905 sheet 2, peninsula inset (scripts/plan.py).
- Station: MCL JWpic-000135 + UO PH037 00826 solved together. Restaurant: UO PH037 00484 (scripts/camera_match.py, data/cams.json).
- Walks (scripts/layout.py) are a DRAFT read off lantern slide 49-3 and MCL JWpic-000170 (scripts/solve_views.py); 20-30 ft slack toward the west. No author trace exists here.
- Boat landing f364 follows the Sanborn; JWpic-000170 puts it ~60 ft away. Worst station misfits: right end of the boat-house eave (43 px in 00826), tower back.
- Totem poles + canoe (scripts/totems.py): outlines traced from MCL JWpic-000146, photo used as a texture (`attach` adds it to the GLB). Backs plain.
  Ninth pole from the left matches Raven/Shark (Klawock, 29 ft; model 30.8). The other twelve and the canoe's fate are not identified.
- Assumed: station boats and inside, restaurant inside, grandstand and hatchery above their outlines, tree crowns, colours.
- Not modelled: Forestry & Irrigation (f341), mess house, WC, stage (f338-340), the military camp at the north end.

Totem pole sources (NPS, Sitka NHP): https://www.nps.gov/sitk/learn/historyculture/totem-park.htm , .../the-missing-poles.htm , https://www.nps.gov/places/raven-shark-pole.htm , https://www.nps.gov/sitk/planyourvisit/upload/Ambassadors-for-Alaska.pdf

2026-12-23: the four placeholder lamp standards in the court were removed; the court's lamps are in `../lamps-model`.

## Court re-laid, 2026-12-23 (scripts/solve_court.py)
The first layout read the court mostly off slide 49-3, which looks along the ground at 4 degrees: sideways good, distance 60-110 ft too long. JWpic-000170, held by the bridge's arches, fixes it: the court's lawns and walks, the drive along the Government Building to its east wing (slide, +-20 ft; it was missing), the shore row of eight trees and the large tree by the plaza (it stood twice). The court's lawn edges match JWpic-000170 to a few px in the overlay. West of the plaza the changes are 0-40 ft, slide only. Three trees by the west wing and peristyle were pulled clear of the walls.

## Drive narrowed, 2026-12-24
The drive in front of the Government Building was drawn from the wall outward, about 100 ft deep. The slide shows a dark grass strip along the wall and the peristyle, then the gravel. The slide's camera puts the building's base 2-5 pixels too far off and the court walks under 1, so readings between them are corrected in proportion. Gravel is now 40-75 ft deep, good to about 15 ft. The court walks (18-20 ft) and the plaza agree with JWpic-000170 and are unchanged.

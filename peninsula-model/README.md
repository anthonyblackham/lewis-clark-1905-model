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

## The drive, 2026-12-24 (author)
One road of even width, 70 ft, along the Government Building's front, both peristyles and the Alaska Building to the landing f362: the author's line after JWpic-000171. The two peristyles are mirror images on the Sanborn, so the drive is drawn as one half and its mirror (`layout.HALF`). Neatness comes before precision here, by the author's choice: the photo supports a continuous road along the building fronts, not each curve; the stretch down to f362 is hidden by trees and inferred.

The road meets both boat landings and the Bridge of Nations' deck flush, on one straight edge each (`layout.JOINS`, `scripts/joins.py`). For that the shore was carried out a few feet to the landings, f364's shore side drawn straight, f362's road flared to the width of its steps, and the bridge's deck ended straight from post to post. Lamp G3 falls in the road and is stood at its nearer edge by `lamps-model/scripts/build_lamps.py`.

South of the Fisheries Building the drive runs straight on to the bridge with grass to either side (the author's drawing, 2026-12-24). Slide 49-3 and JWpic-000170 were read as a much wider gravel plaza there; it is left out for neatness. The court's walks are drawn straight and square to the building, the four other paths brought in to the road, and a short walk leads to the Fisheries Building's door; the matching one at the Alaska Building is assumed.

## The totem poles turned, 2026-12-24 (author's yes)
The row stood across the lawn toward the lake (camera taken as looking 145 degrees, from a photo tag, never checked). JWpic-000171 shows two pale poles at the row's right end behind the packed ground, and slide 49-3 a pole at its left end past the Alaska Building with two likely tops over the trees. Solved together the row runs nearly north-south, faced from the west: look direction 89 degrees (70-100 fit; 145 does not), place good to about 20-30 ft. Most of the row is hidden by trees in both, so its spacing is JWpic-000146's. Canoe and sign turned with it.

The ground under the row is graded level as in JWpic-000146 (`build_peninsula.py site()`; the 1902 survey dips 2-4 ft there). The photos show packed ground right up to the poles; it is drawn as lawn, for the neater layout. The two trees behind the poles are assumed places after JWpic-000146.

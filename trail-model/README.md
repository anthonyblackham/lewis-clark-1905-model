# The Trail (survey stage, 2026-12-22; nothing modeled yet)
- `coverage.md`: photos per building, graded. `make_survey.py` rebuilds it, `refs/` (crops from Reid p.30 and Sights and Scenes) and `survey/` (review page).
- Plan: Sanborn sheet 2, June 1905 (`refs/sanborn_trail.jpg`): party walls, storeys, open piles, deck 30 ft, lake 18, street 60 ft wide, Esplanade 21.
- Matching views: b216-00476, awc2897, bb000390 and JWpic-000148 (street, looking north); ss73 (street, looking south); JWpic-000171 and bb000408 (west backs); AP/7592 = A2004-002.2269 (east backs, piles); 2022654047 and 2022653997 (from the hill).
- Reid no. 7 "Old Plantation" is the Galveston Flood front (same facade as Sights and Scenes p.89, beside the Temple of Mirth). No photo of the Old Plantation known.
- Trip to Niagara Falls = painted boulder wall with the rope bridge: identified by position next to the Diving Elk, no sign legible.
- Not evidence: Newberry postcard "The Trail and Promenade" (artist's fantasy, Ferris wheel). OHS 38554 is the Jabour photo we already hold.
- Circle swing in AWC2884: site unknown, not on the Sanborn.
- Undigitized leads: UW snapshot collections (Archives West xv95082, xv41567, xv72494).

# Stage 1: pier and shared walls (built 2026-12-22)

Run order: `scripts/camera_match.py --write`, `build_trail.py`, `make_viewer.py`, `build_artifact.py`. Checks: `overlay.py <photo>` (model edges over a photo), `plan.py CLIP OUT` (walls over the Sanborn).
- **Frame** (`scripts/frame.py`): u south along the street, v west, y = Sanborn elevation. Bearing 168.73, parallel to the Bridge of Nations (0.7 deg off the roast beef stand's own frame).
- **Walls** (`scripts/plan.py`): read off sheet 2, mean 0.3 ft from the ink; neighbours snapped to one wall. About 1,270 ft is shared by two shows.
- **Cameras** (`data/photo_points.py`): seven photos solved in one frame, 2 to 9 px at 1600. Control = Government Building towers, bridge, Esplanade, party walls. Later fronts: add picks here; `scripts/measure.py` reads heights off a wall plane.
- **Levels:** the chutes-platform photo (AP/7592) alone gives deck 30, water 18, Esplanade 21, as the Sanborn prints. The street rises to 32 at the Diving Elk (photo) and 35 at the shore (Sanborn).
- **Ground** under the deck is 16-22 ft nearly to the shore road, so the whole street stood on piles.

## Photo over map
- The Cairo pylon stands 10 ft further into the street than the Sanborn has it (street photo and bb000408 cross within 2.5 ft).
- Gay Paree's tall part is only the middle strip (v -135 to -102).
- The Fair Japan bazaar's gable is centred N of its Sanborn walls (about u -209); castle rockwork probably covers the south end.

## Guesses
- Old Plantation, Televue, Shooting Gallery, Harem, Tozier's: no photo; storey heights only.
- 'storey' volumes: 13 ft a storey (24 for two, 35 for three), from the photographed ones.
- Pile spacing (12 ft; 10 ft at open edges), braces; which east backs besides Jabour's and Gay Paree's stand on open piles; the middle steps down to the Cairo booths.
- Klondike roof corners miss by up to 20 px in bb000408 (its end wall looks about 15 ft wider than the Sanborn's).
- Chutes, Blue Grotto and Venice's own ground are not in this stage.

## To fix when this goes in the fair viewer
- lakefront-model carries the Esplanade's bay arm at 30 past the beer garden. AP/7592 and the Sanborn show stairs there, down to 21.

# Stage 2: the bridge end (2026-12-22)
Detailed fronts: Bismarck Cafe (55), Gay Paree (56), Cafe de la Paix (57), Jabour's (58), Deutsches Haus (72), Haunted Swing and candy shop (73), Trip to Siberia (74). `scripts/kit.py` (panels with openings, arches, awnings, lettering), `fronts_east.py`, `fronts_west.py`; `build_trail.py` calls both and drops the stage 1 boxes they replace.

- Cameras: `camera_street.py` (Bismarck, Scene on the Trail, LoC 2022654016, Jabour's pair, jointly), then `camera_jab.py --write` (Jabour's pair again, photographers held to the street), `camera_bridge.py` (one at a time). The `north` camera (LoC 2022654051) was solved with a position prior at the Government Building's west tower; do NOT rerun `camera_bridge.py north --write`, it does not converge.
- LoC master scans in `sources/loc/stereographs/full/`: 1s46435u.tif (2022654016), 1s46470u.tif (2022654051).
- Stage 1's Bismarck kitchen height was wrong (53.3, now 57.6), so Paix, Jabour's and Gay Paree fronts were about 15% low in the first review page.
- Cafe de la Paix later carried a "Jabour's Restaurant" sign (LoC 2022654016); modelled with the earlier name.
- The Sanborn's candy shop between the Swing and Siberia is signed "Niagara Falls Candy Kitchen" in Sights and Scenes.
- Guessed: all colours; Haunted Swing's pagoda tops (positions); Deutsches Haus interior walls, no sign found; Paix inner rooms; the south part of the Bismarck's lake side. Jabour's parapet differs by about 2 ft between its two photos; the model sits between.
- Not modelled: the canvas awning on poles down the street (2022654016), Gay Paree's door awning and crest figure, animals and people in Jabour's mural, Siberia's bill boards.

# Stage 3: rest of the east side and the Chutes (2026-12-22)
Detailed: Streets of Cairo (60), Wild White Swan / Cascades / Great Baltimore Fire (61), toilets and Darkness and Dawn (62), Diving Elk (63), Trip to Niagara Falls (64) in `scripts/fronts_east2.py`; Shooting the Chutes (54) with its landing in `scripts/chutes.py`.

- Cameras: `data/points_east.py` (picks) + `scripts/camera_east.py [group] --write`; dims in `data/dims_east.json`. Replaces the old `street` camera, which had taken the Niagara wall's N corner for the Diving Elk's. Do NOT rerun `camera_street.py` for `street`.
- New photos: parade (OHS bb000390), cairo (UO b228-00112), casc (UW AWC2886), elk (UO Z01513), chute (City Archives A2004-002.309), tower (LoC 2022653997, master 1s46416u.tif), street1 (LoC 2022653972), camels (LoC 2022653981).
- Measured: Cairo pylon top 69.7, 40 ft wide at the foot; Cascades sign 57-67; Elk signs 48-50; Niagara wall 58.6, roof walk 63, towers 73; Chutes floor 82.7 (Sanborn: 64 ft above water = 82), roof 105.5, incline 248 ft long in plan, 24 ft wide.
- Minaret: Sanborn booth v -211, the two court photos -218 to -221, the Government Building photo -209; set at -217. The camels overlay misses by several feet there.
- The Niagara wall stands about 3 ft into the street from its Sanborn line.
- Lights added 2026-12-23 from day close-ups: Niagara, a row about 2 ft apart on the footbridge's front beam and small lamps on its hanging cables; Cafe de la Paix, a row on the upper cornice; Jabour's, a row under the top cornice and one up each edge. Bulb spacing on the cables, the cafe and Jabour's is approximate. West side: Alaska-Klondike, bulbs along the gable, up both edges and round the arches (day close-up); Galveston Flood, the lit spike, scrolls, arch peak and arch, and a row under the porch lintels, with one under Hazelwood's; Temple of Mirth, a globe lamp each side of the four heads (Sights and Scenes p. 81). No bulbs can be made out round the Temple's arches or along its top; the sign letters' knobbly edges may be bulbs, not modelled. Cafe de la Paix's room behind the middle opening is from UO PH037 b225 00645: its depths assume the camera stood 35 ft off. Gay Paree: LoC stereograph 1s46435 shows bulbs on the tower windows, on the edge of the small middle window and in a row on the towers' upper cornice (spacing approximate); that cornice and its garland band were added with them. Streets of Cairo gate: bulbs round the cornice, up its corner ridges, down the front corners to the shops' roofs and along the shops' cornices, from UO PH037 b228 00112; none can be seen below the roofs or round the doorway. The gate's south side is assumed to match the north. Darkness and Dawn: bulbs up the street-side edges of the five spires, from OHS bb000390. Haunted Swing: bulbs round the three painted frames; in Reid no. 15 the beads on all three measure about 1.8 ft apart at three different scales. Deutsches Haus: a row on the street side's deck beam, about 1.9 ft apart, from the same print; the bridge side can be seen (LoC 2022654051) but no bulbs can be made out, so it is unlit. Trip to Siberia: a row on each tower's cornice (Sights and Scenes p. 87), first modelled as blocks. Haunted Castle: from A2004-002.312, bulbs round the slanted sides and flat top of the door (whose shape was corrected from a round arch) and on the sides of the battlements, where two show them and the rest are assumed. The string along the rock over the cave mouth, on to Fair Japan, is inferred: the photo shows a pale ledge there but no separate bulbs. None under the tower's rim: the street and parade photos show it bare.
- Darkness and Dawn is scaled off the Princess Trixie board in Reid no. 6; spires checked in street, parade and elk.
- By eye: painted figures, murals, the rock's folds, trestle bracing, Cairo's south house and restaurant openings, the wings' inner fronts, hoop spacing, boats, toilets' doors. All colours.
- Still plain: California Radium (59, no close photo), Old Plantation, Televue, Shooting Gallery, Harem, Tozier's (no photos). Blue Grotto not drawn. The parade photo shows a stand and open ground S of the Niagara wall where the Sanborn has the Old Plantation.
- Not modelled: people, animals, the canvas over the Cairo court.

# Stage 4: the rest of the west side
`scripts/fronts_west2.py` (Fair Japan, Haunted Castle, Infant Incubators, Mirror Maze, Venice passage, roast beef stand, Midnight Sun, Temple of Mirth, Galveston Flood and its shops, Alaska-Klondike mine). Cameras: `data/points_west.py`, solved with `scripts/camera_east.py <group> --write` (groups castle, inc, sunmirth, galv, klon, rest, japan). `japan` was re-solved here; do not go back to the old one.

Measured on matched photos: gables, signs, windows and openings of the bazaar and restaurant; the torii; castle tower, door, wall and crag; incubators; Midnight Sun arch and cornice; Temple of Mirth arches, heads, clown and lettering; Galveston front; Klondike gambrel, windows, arches.
- Temple of Mirth: solved as a symmetrical front (the four heads' spacing fits it); the first solution gave one side arch twice as wide as the other.
- Castle tower stands 1.7 ft south of the Sanborn circle on the photo. Castle and Klondike cameras are held to the open street (v about -55, clear of the awnings opposite, and -77).
- Klondike and Galveston heights changed from the distant photos' values (Klondike ridge 81 -> 84.8, eaves 66.6 -> 71; Galveston front 64.4 -> 72.7): close-ups and the parade photo agree with each other.
- Mirror Maze: seen only end-on in `parade` and `street`. Arch, top height and three flagpoles measured; the scrolled outline and everything facing the street is by eye.
- By eye: dragons, clown and women's faces, ribbon scrolls, rock surfaces, counters, shop interiors, most of the Galveston plaster ornament, the back wall in Midnight Sun, all colours.
- Venice passage: no photo; plain box with an arch cut through.
- Not drawn: the vertical FAIR JAPAN banners and Stewart & Holmes signs, which appear only in the parade photo (a different date from the close-ups).
- Roast beef stand is the finished model from ../roast-beef-model, set in the lot.
Backs of all these buildings are still plain volumes.
Midnight Sun and Temple of Mirth are solved together (`sunmirth`): the Temple's north head is in both photos. That put the Temple front 0.7 ft and its heads 1.6 ft lower than the Temple photo alone.

# Stage 5: the lake row (2026-12-22)
`scripts/lakerow.py`, called from build_trail.py. Cameras: joint group in `data/points_venice.py` (venice = OHS ba020848 Kiser, ven2 = UW AWC2302, gond = UW AWC2880), 31 photos in all.
- **Venice, measured**: quay 22.9, canal water 19.7; Doge's Palace, footbridge, Bridge of Sighs set, two columns, library (3 bays), St Mark's, domes, campanile (tip 103), north wing. Plan, canal, walls and back rooms = Sanborn. Lettered south wall + white back wall = hill and far photos. Domes sit about 2 ft out in each photo (the two photos disagree by 4-5 ft).
- **Venice, by eye**: library south of u 222 (same bay repeated), painted figures, statues, lion, gondola shape, colours, arcaded building at the back of the square, backs/braces, small back rooms' heights. Seat rake +-3 ft. Canvas = small tent at the north end (hill + far).
- Not drawn: the gangway on trestles across the canal in ven2 (later than the Kiser photo), people, Air-Ships House behind (big brown shed in far; Sanborn has it separately).
- **Blue Grotto and neighbours, redone (author: two stereographs by the Washington Building show them better)**. Cameras: `data/points_wash.py` solves wash (LoC 2022654015, right half) and tower (2022653997) together; both land by the author's camera tags. Kiosk, Pumping Station, tower legs, Esplanade corner within ~10 px (tower's far pier points up to 23).
  - Front: on the road edge of Sanborn's 45 ft strip (u 331). Heights from tower; porch, wide recessed arch, pale letters, flagpoles from Reid no. 11 (`refs/reid11.jpg`). Lintel height, column count and wall colour by eye.
  - Mountain: Sanborn outline, broad flat-topped lump (41-46) with a separate peak to 61 and a ladder (wash). Rock passage to the front = guess.
  - Pumping Station: Sanborn footprint; boarded gable to the road, roof falls from the gable's peak (54.9) to both back corners. Side windows guessed.
  - Roofing Exhibit (f158) = Paraffine Paint Co.'s Malthoid kiosk, UO PH037 00488 + wash. Back wall position by eye.
  - Portable House, white rockwork: not on the Sanborn; depth from the road from where they meet the ground (+-10 ft). Small arched sign behind the Pumping Station, hut on the Esplanade corner: wash.
  - Not built: long low dark roof with a white chimney at wash's lower right (about u 260-320, v -480 on), on no plan found. Rockwork at the right edge of 00488.
- Still plain guessed boxes: Old Plantation ("to be built" on the sheet), Televue, Shooting Gallery, Harem. (Tozier's: see the last section.)
- overlay.py skips off-picture triangles (same output, faster).

# Deutsches Haus corrected (2026-12-22, author: "the roof looks wrong")
- Was a flat slab with one plain street gable and round caps. Now: low hipped roof, flared eaves, ridge at 60 (+-1.5) running back from the street spire; two canvas skylights over the central hall (Sanborn's dashed 28 x 93 ft opening, u -430..-402, v 23..116); two square witch's hats with a gablet on each side, at the triangulated spots (-417.5, 3.6) and (-451, 69.5).
- Sources: awc2888 (street side), bb000408 (far, lake side), JWpic-000171 (west), LoC 2022654051 (north). japan's camera reads the far corner about 4 ft low, far/west 3 ft low; positions taken from pairs.
- Lake side: open bays with posts, then a windowed wall from u -421 (ground) / -411 (upper), from far.
- By eye: skylight size and height, stove pipe, colours.

# In the fair viewer (2026-12-22)
- `python scripts/build_trail.py --fair` writes `out/trail_fair.glb` (no context ground, lake or Esplanade) and `out/placement.json`. Run it after any change, then scripts/build_walks.py and build_block_model.py if the placement's grading changed, then build_viewer.py.
- Grading: ground only ever lowered under Venice (`lower_only` in scripts/terrain_cuts.py); the way in at the south end filled to about 1.4 ft under the deck. **Assumed**: the 1902 survey lies 4 to 9 ft lower there and no photo was checked.
- Replaces 34 Sanborn blocks and the separate roast beef stand (its copy in here stands at the deck). f189 (Booth) is in trail-stairway-model (2026-12-22).
- The viewer names buildings by footprint (AREAS in build_viewer.py), as the Trail is one model.

## Under the Chutes and the Haunted Castle (2026-12-22)
- Cairo wings: blank base over the water, gallery stepping 42 -> 34 ft, one low storey under a pent roof (roof about 46-54 ft). The old two-storey blocks were too tall. bb000403, LoC 2022654015 and A2004-002.309 agree on heights.
- Gate: striped, 46.5 ft, at v -362.4 with awninged shops in front. Whether any of it was added later in the fair is NOT confirmed; bb000403 shows a low roof behind the gate.
- Lift house: wall piers, five bents, boarded room, shorter roof; hoops about 20 ft apart. Cascades: lake-side painted signs.
- Castle rock moved to Sanborn's 3-storey box (u -182..-162, v 20..30), top 79 ft: west, far and hill photos agree. The A2004-002.312 camera is a compromise: it fits the rock but draws the tower about 50 px left, and the wall end misses by 50-90 px. Rock depth behind the box is assumed.
- bb000403 camera: review/_ks.py, overlay review/_kr.py. Backups were in the session scratchpad (trail/s10bak).
- bb000403 is photo 'kiser' on the review page. Men, stacked lumber and a raft in its foreground show work still going on when it was taken.
- Open: the street1 and camels photos disagree by about 30 ft on where Cairo's street drops to lake level; the stairs stay on the Sanborn line (v -216..-225). Chutes hoops sit about 2 ft south of and 2 ft lower than in bb000403.

# Search for the Harem row (2026-12-22, author asked)
Row on Gray: Televue (65), Shooting Gallery (155), Glimpse of the Harem (156, f174), Tozier's (171). Checked: the matched photos whose frame takes in the row, and the closest dozen or so by camera tag (not the distant tagged ones, over about 800 ft). None shows the Harem, Shooting Gallery or Televue. Sheet: `review/harem_leads.jpg`.
- MCL JWpic-000119 looks across the row from the south-east. Harem and Shooting Gallery fall behind the trees; a low pale back wall with one small window is probably Tozier's. Its Washington Building camera is about 7 deg off at this distance; a refit on the Elk and Dawn corners moved it 240 ft, so use it for order only.
- LoC 2022653985 (master 1s46404u.tif) shows the back of the Blue Grotto front: winged crest, curved shoulders, open rock piers, stair. White boards at the right edge are probably Tozier's; the row is just out of frame. Better evidence for the Grotto front than Reid no. 11; used in the model since 2026-12-22, see next section.
- Its booth lettered "AUTOMOBILE HOUSES" is the hut called "Portable House" above.
- Painted signs on the backs: "W. H. Barnes ... Princess Trixie" (Diving Elk), a shoe advertisement (Darkness and Dawn).
- Hidden in A2004-002.764, 2022653997, 2022654015, ba020849 (all trees). JWpic-000140 stops just right of the row.
- White Slave, or a Glimpse of the Harem: concession no. 84, Esther A. Shapiro, 10 cents (guide).

## Blue Grotto back, Tozier's, Pumping Station (2026-12-22, author OK'd the rework)

- Photo `auto` = LoC 2022653985, left half, 34th matched photo. Camera solved from the Washington Building's own model, the Grotto cornice already fixed by tower, and weak points on the hut and the Pumping Station: about (107, 84, -309), i.e. on the Chutes platform, near the author's tag. Viewer and overlay leave out what is within 95 ft of it (Chutes timbers).
- Grotto (`lakerow.grotto_back`): back wall, five openings, middle roof falling to the back, warped wing roofs, plaster piers, balcony, boarded stair, winged crest, end finials, canvas roof with second wings and three flags. Within about 1 ft in the overlay. Assumed: the stair's last flight (hidden behind Tozier's roof), the road-side porch columns (Reid no. 11), what is inside.
- Tozier's (`lakerow.tozier`): roof edge at 48 ft along v -320.6, 7 ft nearer the Grotto than the Sanborn's wall line; small back window from JWpic-000119 (identification probable, not certain). Assumed: roof slope and ridge, window position. The two 2-storey road corners are Sanborn's, drawn as grey guesses.
- Pumping Station: the lake side shows a ribbed slope behind a short ridge and a lower gable over the lake room. wash and auto together put it 10 ft farther from the road than the Sanborn; they still disagree by about 2 ft, so its roof sits between them.
- Hut: AUTOMOBILE HOUSES on the lake side, PORTABLE HOUSE on the road side; placed from both photos, still about 2 ft off in auto.

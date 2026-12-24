# The leftover small buildings (audit items 4 and 6-10, 2026-12-22)

`python scripts/build_small.py` -> out/small.glb, placement.json. `scripts/kit.py`: shared ground(), Sanborn outlines, local frames, wall faces, hip roofs (used by chalet-model and irrigation-model too).
Each function in build_small.py says what it rests on. Comparison: out/compare_photos.jpg.

| Building | From |
|---|---|
| f113 Wilhoit Mineral Water | MCL JWpic-000128; set 13 ft south of the Sanborn outline, where the picture has it. Back walls assumed |
| f83 booth by the Auditorium | UO PH037 00865 (4 ft off the Sanborn) |
| f124, f125, f139, f141, two huts by the launch ticket office | UO PH037 AM00165; the huts are not on the Sanborn |
| f126 | OHS bb000403, UO PH037 H00524 (7 ft west of the Sanborn, in both) |
| f115 white block | probably the one in Oregon County views no. 87, use unknown. Stands at 112 ft on a bank |
| f237 pergola, gateway | LoC stereo 2022654047; gateway within about 10 ft, moved ~70 ft north to the fountain 2026-12-23 (camera re-solved). Urns: gardens-model |
| Boat Landing (GP 47) | five steps drawn on the Sanborn, on the author's Esplanade trace; lakefront-model leaves the strip out (BOAT_STEPS) |
| f327 St. Helens Road entrance | LoC stereo 2022653994 (road side), UO PH037 00928 (field side); passage inside assumed |
| f326 refreshment stand and awning, five lamps, second walk | LoC stereo 2022653994: stand by eye, lamps and walk through a solved camera (10-15 ft, maybe 30 ft along the view) |
| Garden fountain (GP 108) | Sanborn sheet 2 for the place, LoC stereo 2022654047 for the look; 22 ft across by the photo, 17.5 on the Sanborn |
| f330, f337 sheds by the American Inn | Sanborn outline only, all assumed |
| f97 Fraternal, f30 Health-Food Restaurant, f338 W.C., f27, f37, f99 | Sanborn outline and notes only. **Everything above the outline is assumed, sign wording included** |

GP 83, the other landing, is the Esplanade's west end by the American Inn: already built.
Small leftovers, 2026-12-23:

| Piece | From |
|---|---|
| Two sculpture groups at the ends of the Boat Landing (statues.marine_fountain, statues.triton) | Philip Martiny's fountains of Venus (west) and Neptune (east), front views in the St. Louis Official Guide, 1904, pp. 78-79; depths and sides from UO PH037 b228 00002 and b148 AM00165. +-10 ft; which is which is probable (the east one's staff has a broad head like a trident); the platforms, the shell's back and the triton's horn are assumed |
| Dark-domed kiosk east of the Grand Stairway's foot | the same two and OHS bb000403; sizes from the people round it, +-10 ft |
| 153 folding slat benches round the bandstand | the same two (blocks and rows by eye), UO 00891 for the bench. The striped canopy of 00891 is left out: neither summer view has it |
| Garden W.C. | Sanborn sheet 2 for the place, LoC stereo 2022654047 for the look; doors assumed |
| Rustic log kiosk, two long benches, low rail by Manufactures | MCL JWpic-000129 through manufactures-model's camera. The picture's lawn end is ~50 ft west of the drawn one; the rail follows the drawn lawn. Signs left blank |
| Second chained lawn and mask urn, beside the Foreign Palace | UO PH037 b144 H00523, camera solved on the Agricultural Building and the Foreign Palace. The posts follow the author's traced lawn (far side fits within a few feet; the photo's near corner is ~35 ft further out). Urn +-15 ft along the view. Shapes shared with the first lawn: building-kit/lawns.py. The flower beds in the photo are left out |

Still not modelled: a third small urn.

**The bandstand's size** (settled 2026-12-23, see lakefront-model/README.md): `data/scale.py` found lakefront-model's bandstand far too small in AM00165; `data/band_joint.py`, `band_checks.py` and `band_heldout.py` measure and test the new one. scale.py's own factor (1.55-1.62) was a little high because it took the plaza as level.
The stair's lower court also reads shorter in AM00165 (parapet to viewpoint) than the model's.
build_walks.py lays turf right under the pergola and the chalet deck (they are open underneath).

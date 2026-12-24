# "The Buffalo Dance", Solon H. Borglum

Plaster group made for St. Louis (1904), shown in Portland on the small lawn between the New York and Agricultural Buildings.

- Shape: `building-kit/statues.py` `buffalo_dance()`. Front from UW AWC2871; the chief's left side from Sights and Scenes and Reid (1905);
  the left rear and the drummers from Borglum's 1903 sketch model (Missouri Historical Society N16533, viewed online, not downloaded).
- Position (2026-12-24, moved about 60 ft east): E 7636806, N 690385 (EPSG:2913), facing 142 deg counterclockwise from east, good to about 6 ft. UO PH037 b229 00460, UO PH037 b144 H00522 and
  LoC 2022653980 solved together (`lakefront-model/data/cams_east_corner.json`). The places before rested on Portland City Archives A2004-002.781 and AP/16793, which see it nearly along one line; 781 still agrees.
- Flower bed with small palms round the pedestal: `lakefront-model/scripts/terrace_corner.py` (outline assumed).
- Size (2026-12-24): die 8.1 x 19 ft, pedestal 7.3 ft high, chief about 11.5 ft, 20.6 ft over all. Proportions: one box solved in UW AWC2871 (front) and AP/16793 (back) together
  fits the pedestal's corners within about 3 px, and the crown, bow, elbow and knee cross within 0.1 ft. That gave a pedestal narrower and shorter for its height than the sister group's, used before.
  Scale: A2004-002.781, where the statue is about 73 px tall from 980 ft, asks for 1.15 to 1.3 ft per unit of that solve; UO PH037 b229 00460, much nearer, asks for about 1.3, which is used.
- The group from `statues.py` is narrowed to 0.78 and its middle moved 2 ft forward to meet those points (`build_statue.py`). The poses are the older ones: in AWC2871 the great shield leans more and the hides hang lower.
- Assumed: most of the group's right side and back, the exact moldings, the width of the gravel margin (it shows in AWC2871).
- Ground: levelled at 71.8 ft under the pedestal, the level of the lawn there, blended out over 12 ft (`out/placement.json`).
- AWC2871 also shows six young firs behind it. They had been put along the Agricultural Building from the statue's old place; 00460, H00522 and the stereograph show benches there and no firs, so they were taken out. Where they stood is open.
- Build: `python scripts/build_statue.py`, then the normal fair build.

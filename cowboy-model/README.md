# "The Cowboy at Rest", Solon H. Borglum

Plaster group made for St. Louis (1904), shown in Portland on the wooded hillside of Centennial Park, below the Washington and California Buildings.

- Shape: `building-kit/statues.py` `cowboy_at_rest()`, from MCL JWpic-000144 and UW AWC2872.
- Position: E 7635954, N 690006 (EPSG:2913), facing 106 deg counterclockwise from east (downhill, toward the Trail), good to about 20 ft.
  Library of Congress stereograph 2022653985 shows a white horse head-on among the trees, ears up, on a pedestal, in both halves of the pair.
  The full-size scan makes the head and ears plain. Its camera is the Trail model's own (photo `auto`, solved on the Washington Building and the Blue Grotto);
  a separate solve on the Washington Building alone lands within 13 ft.
- That it is this group rests on three things: the raised head (the Pioneer's horse hangs its head), the woods and the ground falling away in front of the
  horse in JWpic-000144, and the official ground plan, which prints STATUE in Centennial Park (about 140 ft west of here; the plan is a drawing, not a survey).
- It stood beside the Grand Stairway in this model until 2026-12-23. That was a guess, and no photo shows it there.
- Not statues: the small circle on the plan at the park's west end is a round seat built about a tree (Portland City Archives A2004-002.999).
- Assumed: the pedestal's exact moldings and height, and the natural slope left as surveyed in 1902.
- Two of the park's assumed trees were moved aside for the pedestal (trees-model/data/park_scatter.csv).
- Build: `python scripts/build_statue.py`, then the normal fair build.

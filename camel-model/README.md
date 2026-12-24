# A camel in the Streets of Cairo

Whimsy, with a source: the concession on the Trail kept dromedaries, and "Camel Parade, Streets of Cairo" (Library of Congress stereograph 2022653981) shows them in its inner court, dark-coated under patterned saddle cloths. University of Washington AWC2300 shows another with a rider.

- `scripts/build_camel.py` draws one camel, without a rider, in parts that turn about their joints (`out/camel.glb`), and writes its round of the court (`out/placement.json`).
- The viewer walks it (`rigWalk` in `scripts/viewer_template.html`): a camel paces, both legs of one side together.
- Assumed: its round, pace, size (7 ft at the hump) and colors.
- It stands still for visitors whose system asks for reduced motion. So does the captive balloon (`rigLift`), which otherwise goes up and down its cable: Baldwin's rose nearly 1,600 ft (Sunday Oregonian, 10 September 1905); here 500, to stay in view.

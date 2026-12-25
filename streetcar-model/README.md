# Streetcars to the Main Entrance

Whimsy, with sources: an open and a closed streetcar run the Fair loop, stop at the gate and let passengers off.

- **Route:** in on Thurman Street, up 27th, past the Main Entrance on Upshur, down 25th and back out on Thurman, as in the Street Railway Journal's diagram (19 August 1905). The line itself (`data/loop_1905.csv`) is from OpenHistoricalMap. It fades out to the east with the backdrop.
- **Cars:** scaled from two blueprints in the Oregon Historical Society's digital collections, "12-bench open car" and "31-ft. closed car" (31 ft over all, 30 in wheels, truck wheelbase about 4 ft). The closed car's platforms are enclosed, as in the photograph of the gate (University of Oregon, PH037 b228 00001); the drawing has them open.
- **Assumed:** that these drawings are the kind of car that ran here (the company is not confirmed), the 8 ft width, the 3 ft 6 in gauge, the colors, poles and wire, the timetable (four cars, one about every 98 seconds) and every passenger.
- `scripts/build_streetcar.py` draws the cars, track and passengers and writes the timetable. It runs after the walks and the ground are built: the street lies on the ground the viewer draws.
- The viewer moves them (`rigTram`, `rigCrowd` in `scripts/viewer_template.html`). They stand still for visitors whose system asks for reduced motion.

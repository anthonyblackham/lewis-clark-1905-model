# Ambulance, Armory and Police Station (features 66, 64, 366)

One long building at the north end of the entrance row: the three June 1905 Sanborn outlines joined (144.6 x 16.2 ft):
Ambulance at the south end, Armory, Police Station at the north.

- `scripts/plan.py`: frame u north along the west front, v east; origin the SW corner (IoU 0.98).
- `scripts/camera_match.py --write`: camera for UO PH037 00865 (drill team on the entrance plaza) from the row's corners,
  feet and ridge ends, held near its tag; wall top 17.9 ft, ridge 26.8 ft (rms 3.3 px). The camera stands ~14 ft above
  the building's ground (the plaza is higher). Points: `data/photo_points.json` (read on `data/U865_full.jpg`).
- `scripts/build_police_row.py`: eleven lunette bays, doors/windows per the photo, wide south doorway, hip roof.
- `scripts/build_artifact.py`: review page in `out/artifact/`.

Assumed: the east side (lunettes repeated, plain below), the north end, the back door.

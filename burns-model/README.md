# Robert Burns' Cottage (f299) + ginseng lattice (f297)

Run: `python scripts/build_burns.py` (out/burns.glb, burns_review.glb, placement.json; `--fast` skips the review file), `python scripts/make_viewer.py`.
- Plan: Sanborn June 1905 sheet 2 (scripts/plan.py; x west along the front from the chimney gable, z north). Ground 34.8.
- Front, thatch, chimneys, flagstaffs: MCL JWpic-000151, solved by scripts/camera_match.py (data/cam.json).
- Back wall: LoC stereoview 2022653989 (master 1s46408u.tif), taken from the Water Chutes. Lamp, admission sign: UW AWC2783.
- THE COTTAGE MOVED. 2022653989, solved in world feet on the Agricultural Building (scripts/solve_stereo.py), puts it east of the Trail,
  about E 7635997-7636060, N 690323-690355 (roughly 20 ft uncertain), by the roofing kiosk. LoC 2022654047, solved for the Trail model
  (camera 'hill'), shows the June lot empty. No date for the move. placement.json `later_site` has the numbers.
- The tall timber building beside it in 2022653989 stands at the LATER site: it is not the Sanborn's ginseng lattice, and it is not modelled.
- Assumed: lattice above its outline, inside, third (furled) flag, colours. The mid chimney is ~2.5 ft off between the two photos (front kept).
- Camp and pergola (f237) are in the review file only, off 2022654047. Ground readings there were moved ~50 ft north to put the pergola on
  its Sanborn outline; tent sizes and counts are by eye.
- MCL JWpic-000170 also shows the "ROBERT BURNS COTTAGE" fence east of the Trail: a second photo of the later site.


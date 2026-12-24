"""Review page (viewer/, out/artifact/) from out/hospital_review.glb and the solved photo."""
import sys, json, shutil; from pathlib import Path
import cv2
R = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R.parent / 'building-kit')); from review_page import make  # noqa: E401,E402
S = R / 'data/match'; (S / 'viewer/photos').mkdir(parents=True, exist_ok=True); (S / 'out').mkdir(exist_ok=True)
im = cv2.GaussianBlur(cv2.imread(str(R.parent / 'sources/mcl/downloads/JWpic-000164a.jpg')), (0, 0), 1.3); cv2.imwrite(str(S / 'viewer/photos/hospital.jpg'), cv2.resize(im, (1600, 1122), interpolation=cv2.INTER_AREA), [1, 92])
c = json.load(open(R / 'data/cam.json'))
sys.path.insert(0, str(R / 'scripts')); import camfit as C, plan as P  # noqa: E401,E402
json.dump({'hospital': C.viewer_cam(c['cam'], 1600, 1122, P.L / 2)}, open(S / 'viewer/cams.json', 'w')); shutil.copy(R / 'out/placement.json', S / 'out')
M = .3048; p = lambda x, y, z: (round(x * M, 2), round(y * M, 2), round((z - P.L / 2) * M, 2))      # noqa: E731
make(R, 'hospital_review.glb', 'Emergency Hospital, 1905', 'Interactive 3D model of the Emergency Hospital at the 1905 Lewis and Clark Exposition in Portland, with the open rustic shelter beside it and an archival photograph to lay over it.',
 "The fair's hospital, \"set up to meet all emergencies,\" stood on the drive west of Centennial Park (ground plan no. 156, Sanborn feature 191). The June 1905 Sanborn gives the plan: one story and basement, plastered. Everything on the front, the south side and the roof was measured in the one photograph below. The small open shelter beside it (feature 192) shows at the photo's left edge. <b>Assumed:</b> the north and west sides, the basement openings, the shelter's far sides, what is inside, and all colors.",
 {'Front, from the drive': (p(62, 9, 58), p(0, 6, 33), 50), 'Portico': (p(31, 5.5, 41), p(0, 6.5, 32), 50), 'South side and shelter': (p(16, 7, 104), p(-12, 5, 62), 55), 'Rustic shelter': (p(14, 5, 86), p(-18, 4, 72), 45), 'Roof deck': (p(6, 24, 72), p(-15, 14, 26), 55), 'From the bank across the drive': (p(131, 22, 104), p(-8, 6, 36), 32), 'From the north-west (assumed)': (p(-85, 14, -30), p(-14, 4, 32), 45), 'Aerial': (p(70, 75, 105), p(-10, 2, 36), 45)},
 [('hospital', 'The hospital and its drive (MCL JWpic-000164a)', ('hospital-model/data/match', 'hospital'), None)], sun=(40, 80, 60))

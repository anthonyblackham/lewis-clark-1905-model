"""Camera match of UO PH037 b225 00671 (the Utah Literature booth). Frame (ft): the booth's centre at the origin, y up from the
planks; the near corner is (-A, -A), the MORMONISM counter is the plane x = -A, the BOOK OF MORMON counter z = -A.
The footprint is the Sanborn's (feature 105: 12.2 x 12.4 ft, taken at the corner pedestals). Writes data/fitted_dims.json, viewer/cams.json."""
import json
import sys
from pathlib import Path

import cv2
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'building-kit'))
import camfit  # noqa: E402

FIXED = {'A': 5.7, 'P': 0.45}
PRIORS = {'E': (10.5, 1.5), 'EH': (8.6, 1.5), 'AH': (13.4, 2.0), 'CH': (3.1, .6), 'Q': (.6, .25), 'IN': (.1, .2), 'SK': (.4, .15), 'FB': (7.9, 1.5)}
d = json.load(open(ROOT / 'data' / 'photo_points.json'))
img = ROOT / 'viewer' / 'photos' / 'U671.jpg'
h, w = cv2.imread(str(img)).shape[:2]
ph = {'id': 'U671', 'pts': [p for p in d['U671']['points'] if not p.get('off')], 'w': w, 'h': h, 'mirrored': False}
r, dims, cams = camfit.fit([ph], PRIORS, FIXED, list(PRIORS))
ns = {**FIXED, **dims}
rms, e = camfit.report(ph, cams[0], ns)
print({k: round(float(v), 2) for k, v in dims.items()}, 'rms', round(rms, 1), 'px')
print([(p['name'], round(float(x), 1)) for p, x in zip(ph['pts'], e)])
for p in d['U671']['probe']:
    X = camfit.probe(cams[0], p['px'], w, h, p['plane'], ns)
    print(f"{p['name']:<22}", [round(float(q), 2) for q in X])
if '--write' in sys.argv:
    json.dump({**FIXED, **{k: round(float(v), 2) for k, v in dims.items()}}, open(ROOT / 'data' / 'fitted_dims.json', 'w'), indent=1)
    vc = camfit.viewer_cam(cams[0], w, h, 0.0)
    json.dump({'U671': json.loads(json.dumps(vc, default=float))}, open(ROOT / 'viewer' / 'cams.json', 'w'), indent=1)

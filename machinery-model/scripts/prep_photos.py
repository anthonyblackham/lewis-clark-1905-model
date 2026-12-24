"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('JW125', 'mcl/downloads/JWpic-000125.jpg', 'Multnomah County Library JWpic-000125: the court front, fair time', None),
    ('Z1552', U + 'ph037_b225_Z01552_print_machinery-bldg-front-mission-gable-statue-being-set-flanking-wings-scaffold-1905-03-30.jpg',
     'UO PH037 b225 Z01552: the court front, 30 March 1905, statue being set', (0.134, 0.306, 0.968, 0.762)),
    ('B107', U + 'ph037_b228_00107_print_machinery-bldg-finished-front-mission-gable-lettered-lintel-statue-group-end-wings-lawn.jpg',
     'UO PH037 b228 00107: the finished court front', (0.136, 0.231, 0.988, 0.777)),
    ('B775', U + 'ph037_b225_00775_print_machinery-bldg-long-hall-hipped-metal-roof-lattice-windows-mission-gable-entrance-1905-02-26.jpg',
     'UO PH037 b225 00775: the court front before the wings, 26 Feb 1905', (0.033, 0.276, 0.877, 0.714)),
]
out = ROOT / 'viewer' / 'photos'; out.mkdir(parents=True, exist_ok=True)
meta = []
for pid, rel, label, crop in PICKS:
    im = Image.open(SRC / rel).convert('RGB')
    if crop:
        w, h = im.size; im = im.crop((int(crop[0]*w), int(crop[1]*h), int(crop[2]*w), int(crop[3]*h)))
    s = 1600 / max(im.size); im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    im.save(out / f'{pid}.jpg', quality=88)
    meta.append({'id': pid, 'label': label, 'src': rel, 'w': im.width, 'h': im.height})
    print(pid, im.size)
json.dump(meta, open(out / 'photos.json', 'w'), indent=1)

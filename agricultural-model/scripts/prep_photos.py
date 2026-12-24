"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('JW130', 'mcl/downloads/JWpic-000130.jpg', 'JWpic-000130 south corner, fair time (Multnomah County Library)', None),
    ('U761', U + 'ph037_b225_00761_print_states-bldg-domed-palace-front-sunken-gardens-fountain-urns-1905-02-15_full.jpg',
     'b225 00761 garden side, 15 Feb 1905', (0.092, 0.195, 0.995, 0.858)),
    ('U072', U + 'ph037_b228_00072_print_domed-palace-sunken-garden_full.jpg',
     'b228 00072 garden side and north-west end, fair time', (0.038, 0.236, 0.887, 0.80)),
    ('U1556', U + 'ph037_b216_Z01556_print_domed-palace-end-pavilion-urn-lawn-hill_full.jpg',
     'b216 Z01556 end pavilion, fair time', (0.0, 0.0, 0.915, 1.0)),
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

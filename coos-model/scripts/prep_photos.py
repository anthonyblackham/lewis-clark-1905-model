"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None, rotate degrees)
    ('B132', 'uo/PH037/ph037_b228_00132_print_coos-county-bldg-lettered-portico-arched-window-groups-dentil-cornice-flag-balustrade_full.jpg',
     'UO PH037 b228 00132: the front and the east side from the court, fair time', (0.133, 0.204, 0.975, 0.85), 0),
    ('OC87', 'loc/commission-report-1906/p087_coos_county_building_400dpi.png',
     'Oregon Commission report 1906, p. 87: the building on its dedication day', None, -90),
]
out = ROOT / 'viewer' / 'photos'; out.mkdir(parents=True, exist_ok=True)
meta = []
for pid, rel, label, crop, rot in PICKS:
    im = Image.open(SRC / rel).convert('RGB')
    if rot:
        im = im.rotate(rot, expand=True)
    if pid == 'OC87':
        w, h = im.size; crop = (0.104, 0.055, 0.91, 0.882)
    if crop:
        w, h = im.size; im = im.crop((int(crop[0]*w), int(crop[1]*h), int(crop[2]*w), int(crop[3]*h)))
    s = 1600 / max(im.size); im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    im.save(out / f'{pid}.jpg', quality=88)
    meta.append({'id': pid, 'label': label, 'src': rel, 'w': im.width, 'h': im.height})
    print(pid, im.size)
json.dump(meta, open(out / 'photos.json', 'w'), indent=1)

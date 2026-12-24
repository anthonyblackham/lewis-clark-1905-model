"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the building, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('BB381', 'ohs/orglot140-a3/bb000381.jpg',
     'Oregon Historical Society bb000381 (Kiser Photo Co.): the north front and the west end, fair time', (0.22, 0.02, 0.80, 0.80)),
    ('PH75', 'uo/PH037/ph037_b216_00075_print_crowd-washington-building-hillside.jpg',
     'UO PH037 b216_00075 (Angelus Studio): the west end and the front corner, fair time', (0.07, 0.03, 0.98, 0.97)),
    ('JW119', 'mcl/downloads/JWpic-000119.jpg',
     'Multnomah County Library JWpic-000119: the east end and the south porch from above, the pad and the end stair, fair time', None),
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

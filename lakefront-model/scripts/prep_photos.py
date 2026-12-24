"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('P922', 'uo/PH037/ph037_b216_00922_print_grand-stairway-from-bandstand-1905-04-04_full.jpg',
     'UO PH037 b216_00922: the Grand Stairway from the bandstand, Apr. 4 1905', (0.013, 0.08, 0.986, 0.93)),
    ('P870', 'uo/PH037/ph037_b225_00870_print_fairgrounds-from-govt-island-states-liberal-arts-foreign-exhibits-california-grand-stair-1905-03-21_full.jpg',
     'UO PH037 b225_00870: the fair grounds from Government Island, Mar. 21 1905', (0.045, 0.24, 0.892, 0.765)),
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

"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('Z1503', 'uo/PH037/ph037_b228_Z01503_print_view-down-sunken-gardens-to-guilds-lake-govt-bldg-sculpture-group-west-hills_full.jpg',
     'UO PH037 b228_Z01503: down the Sunken Gardens from behind the Remington group, fair time', (0.045, 0.19, 0.874, 0.866)),
    ('P761', 'uo/PH037/ph037_b225_00761_print_states-bldg-domed-palace-front-sunken-gardens-fountain-urns-1905-02-15_full.jpg',
     'UO PH037 b225_00761: the central fountain and a statue fountain from above, the Agricultural Building behind, Feb. 15 1905', (0.136, 0.205, 0.99, 0.86)),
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

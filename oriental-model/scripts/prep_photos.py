"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('BB411', 'ohs/orglot140-a3/bb000411.jpg', 'OHS bb000411: the long side from above the grand stair, fair time', None),
    ('JW127', 'mcl/downloads/JWpic-000127.jpg', 'Multnomah County Library JWpic-000127: the long side and apse end, fair time', None),
    ('OSU14', 'osu/set049_slide014.jpg', 'OSU lantern slide set 49 no. 14: the apse end from the Forestry side, fair time', (0.03, 0.05, 0.97, 0.75)),
    ('B715', U + 'ph037_b225_00715_print_foreign-exhibits-bldg-barrel-vault-lunette-domed-towers-forestry-left-lake-1905-01-28_palace.jpg',
     'UO PH037 b225 00715: the entrance end and long side, 28 Jan 1905', None),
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

"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('JW116', 'mcl/downloads/JWpic-000116.jpg', 'Multnomah County Library JWpic-000116: the front and north arm from above, fair time', None),
    ('OSU7', 'osu/set049_slide007.jpg', 'OSU lantern slide set 49 no. 7: the front and north arm from above, fair time', (0.03, 0.04, 0.97, 0.96)),
    ('AWC2812', 'uw/ph-coll-391/AWC2812.jpg', 'UW AWC2812: the Mission front, fair time', (0.0, 0.0, 1.0, 0.95)),
    ('AWC2813', 'uw/ph-coll-391/AWC2813.jpg', 'UW AWC2813: the north arm tower and portal', (0.0, 0.0, 1.0, 0.95)),
    ('AWC2815', 'uw/ph-coll-391/AWC2815.jpg', 'UW AWC2815: the west end gable and balcony', (0.0, 0.0, 1.0, 0.95)),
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

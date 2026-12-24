"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('JW128', 'mcl/downloads/JWpic-000128.jpg', 'JWpic-000128 south-east end and north-east side, fair time (Multnomah County Library)', None),
    ('OSU12', 'osu/set049_slide012.jpg', 'OSU lantern slide 49-12: north-east side and north-west end, spring 1905', None),
    ('OSU13', 'osu/set049_slide013.jpg', 'OSU lantern slide 49-13: north-east side and south-east end, spring 1905', None),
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

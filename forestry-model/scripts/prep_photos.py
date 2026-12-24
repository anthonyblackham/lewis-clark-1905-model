"""Copy the camera-match photos into viewer/photos at 1600 px (long edge) and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources' / 'uo' / 'PH037'
PICKS = [  # (id, file stem match, label, crop box fraction or None)
    ('B00103', 'B00103', 'B00103 long side + end (Angelus, post-fair)', None),
    ('00904', 'b216_00904', '00904 end gable corner, fair time', (0.01, 0.07, 0.995, 0.99)),
    ('00999', 'b228_00999', '00999 end gable, 22 Apr 1905', None),
    ('00714', 'b225_00714_print_forestry-bldg-long-side-planted-firs-towered-hall-beyond-1905-01-28.jpg', '00714 long side, 28 Jan 1905', None),
    ('B00574', 'B00574', 'B00574 nave, full length', None),
    ('00063', 'b216_00063', '00063 nave from the gallery', None),
    ('B00563', 'B00563', 'B00563 empty nave', None),
    ('B00565', 'B00565', 'B00565 log corner on crib piers', None),
]
out = ROOT / 'viewer' / 'photos'; out.mkdir(parents=True, exist_ok=True)
meta = []
for pid, key, label, crop in PICKS:
    cands = sorted(p for p in SRC.iterdir() if key in p.name and '_full' not in p.name and p.suffix == '.jpg')
    cands = [p for p in cands if not p.stem.endswith(('_towers',))]
    if not cands:
        print('missing', pid); continue
    im = Image.open(cands[0]).convert('RGB')
    if crop:
        w, h = im.size; im = im.crop((int(crop[0]*w), int(crop[1]*h), int(crop[2]*w), int(crop[3]*h)))
    s = 1600 / max(im.size); im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    im.save(out / f'{pid}.jpg', quality=88)
    meta.append({'id': pid, 'label': label, 'src': cands[0].name, 'w': im.width, 'h': im.height})
    print(pid, cands[0].name, im.size)
json.dump(meta, open(out / 'photos.json', 'w'), indent=1)

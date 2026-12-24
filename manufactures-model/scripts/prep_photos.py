"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('JW129', 'mcl/downloads/JWpic-000129.jpg', 'JWpic-000129 long front, fair time (Multnomah County Library)', None),
    ('U126', 'uo/PH037/ph037_b228_00126_print_manufactures-liberal-arts-varied-industries-palace-corner-lettered-parapet-flags-elevated_full.jpg',
     'b228 00126 corner from above, fair time', (0.16, 0.254, 0.985, 0.787)),
    ('CAT', 'archive-org/official-catalogue/floor-plans/officialcatalogue_n63_photo_gp05_manufactures_crop.jpg',
     'Official Catalogue view', None),
    ('U1550', 'uo/PH037/ph037_b225_Z01550_print_manufacturers-bldg-stuccoed-corner-arched-windows-bracketed-eave-rail-track-1905-03-24_full.jpg',
     'b225 Z01550 stuccoed, 24 Mar 1905', (0.038, 0.24, 0.875, 0.765)),
    ('U837', 'uo/PH037/ph037_b216_00837_print_manufacturers-bldg-frame-sheathing-round-corner-turret-arched-windows-rail-spur-1905-03-10_full.jpg',
     'b216 00837 frame and sheathing, 10 Mar 1905', (0.018, 0.085, 0.985, 0.935)),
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

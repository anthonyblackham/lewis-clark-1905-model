"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('M106', 'uo/PH037/ph037_b228_00106_print_mining-bldg-exterior-hipped-roof-triple-entrance-oculi_full.jpg',
     'b228 00106 front and west end, fair time', (0.135, 0.215, 0.92, 0.865)),
    ('M864', 'uo/PH037/ph037_b216_00864_print_mines-building-exterior-1905-03-19_full.jpg',
     'b216 00864 front and east end, 19 Mar 1905', (0.01, 0.075, 0.995, 0.925)),
    ('M786', 'uo/PH037/ph037_b225_00786_print_mines-bldg-hipped-metal-roof-scaffold-sheathing-window-band-oculi-entrance-1905-02-26_full.jpg',
     'b225 00786 under construction, 26 Feb 1905', (0.025, 0.235, 0.975, 0.775)),
    ('JW124', 'mcl/downloads/JWpic-000124.jpg', 'JWpic-000124 front and west end (Multnomah County Library)', None),
    ('CAT', 'archive-org/official-catalogue/floor-plans/officialcatalogue_n105_photo_gp07_mines_crop-unmirrored.jpg',
     'Official Catalogue view (printed mirrored, shown corrected)', None),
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

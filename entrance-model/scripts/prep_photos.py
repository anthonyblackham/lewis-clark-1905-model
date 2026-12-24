"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('JW122', 'mcl/downloads/JWpic-000122.jpg', 'Multnomah County Library JWpic-000122: the Administration Building and the colonnade from the plaza, spring 1905', None),
    ('GP013', 'archive-org/leads/gp013_ss_37.jpg', 'Sights and Scenes at the Lewis and Clark Centennial Exposition (1905), p. 37: the Administration Building', None),
    ('PDX768', 'portland-archives/A2004-002.768_view-of-the-colonnades-and-grand-entrance.jpg', 'City of Portland Archives A2004-002.768: the colonnade, the Administration Building and Restaurant from the west', (0.0, 0.0, 1.0, 0.95)),
    ('JW121', 'mcl/downloads/JWpic-000121.jpg', 'Multnomah County Library JWpic-000121: the colonnade from the plaza, fair time', None),
    ('B228010', 'uo/PH037/ph037_b228_00010_print_main-entrance-gate-ticket-windows-domed-palaces-palace-inn-sign_full.jpg', 'University of Oregon PH037 b228_00010: the main gate and the entrance row from outside', (0.037, 0.165, 0.872, 0.86)),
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

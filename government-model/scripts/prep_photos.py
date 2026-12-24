"""Copy the camera-match photos into viewer/photos at 1600 px (long edge), cropped to the print, and write photos.json."""
import json
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parent / 'sources'
U = 'uo/PH037/'
PICKS = [  # (id, file under sources/, label, crop box as fractions of the scan or None)
    ('PA8159', 'portland-archives/A2004-002.8159_view-of-the-lewis-and-clark-exposition.jpg', 'Portland Archives A2004-002.8159: the group from the lake, south-east, fair time', None),
    ('GP041', 'archive-org/leads/gp041_opc_0008.jpg', 'Official Photographic Co. view from the lake, south-east, fair time (archive.org)', None),
    ('OSU3', 'osu/set049_slide003.jpg', 'OSU lantern slide 49-3: the south-west end, the south peristyle and the Fisheries Building from the West Hills', (0.03, 0.03, 0.97, 0.97)),
    ('B127', U + 'ph037_b225_00127_print_government-bldg-finished-twin-towers-arcade-colonnade-end-pavilion-lawn.jpg', 'UO PH037 b225 00127: the court front and south-west end, spring 1905', (0.107, 0.197, 0.878, 0.80)),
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

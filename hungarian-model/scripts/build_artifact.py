"""Photo crops with their solved cameras, then the review page in out/artifact/ (index.html, glb as base64 text, photos)."""
import base64, json, math, shutil
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]; SRC = ROOT.parent / 'sources'; M = .3048
Image.MAX_IMAGE_PIXELS = None
F = json.load(open(ROOT / 'data' / 'fit.json'))
SHOTS = [('KISER', 'OHS bb000403: Kiser panorama, from the north-east', SRC / 'ohs/orglot140-a3/bb000403.jpg', (2350, 1180, 5350, 2504), F['K'], (3143.5, 1252), 1800),
         ('JW103', 'MCL JWpic-000103: from the hill, south-west end', SRC / 'mcl/downloads/JWpic-000103.jpg', (2386, 850, 2786, 1150), F['J'], (1393, 1018.5), 1400)]
out = ROOT / 'out' / 'artifact'; ph = ROOT / 'viewer' / 'photos'
if out.exists(): shutil.rmtree(out)
(out / 'photos').mkdir(parents=True); ph.mkdir(parents=True, exist_ok=True)
photos, cams = [], {}
for id_, label, src, (x0, y0, x1, y1), k, (cx, cy), W in SHOTS:
    im = Image.open(src).convert('RGB').crop((x0, y0, x1, y1)); w, h = im.size; H = round(W * h / w)
    im.resize((W, H), Image.LANCZOS).save(ph / f'{id_}.jpg', quality=88); shutil.copy(ph / f'{id_}.jpg', out / 'photos')
    u, v, hh, yaw, pit, rol, f = k
    f3 = np.array([math.cos(yaw) * math.cos(pit), math.sin(pit), math.sin(yaw) * math.cos(pit)]); r3 = np.array([-math.sin(yaw), 0, math.cos(yaw)]); u3 = np.cross(r3, f3)
    up = math.cos(rol) * u3 - math.sin(rol) * r3      # as camera_match.ray()
    pos = np.array([u, hh, v]) * M
    cams[id_] = {'pos': pos.round(4).tolist(), 'look': (pos + f3 * 60).round(4).tolist(), 'up': up.round(6).tolist(), 'fov': round(math.degrees(2 * math.atan(h / 2 / f)), 4),
                 'shift': [round((cx - x0 - w / 2) / w, 5), round((cy - y0 - h / 2) / w, 5)], 'mirrored': False}
    photos.append({'id': id_, 'label': label, 'w': W, 'h': H})
json.dump(photos, open(ph / 'photos.json', 'w'), indent=1); json.dump(cams, open(ROOT / 'viewer' / 'cams.json', 'w'), indent=1)
(out / 'hungarian.glb.b64.txt').write_text(base64.b64encode((ROOT / 'out' / 'hungarian.glb').read_bytes()).decode())
html = (ROOT / 'viewer' / 'index.html').read_text(encoding='utf-8')
inject = f'<script>window.MODEL_GLB = "hungarian.glb.b64.txt";window.MODEL_PHOTOS = {json.dumps(photos)};window.MODEL_CAMS = {json.dumps(cams)};</script>\n'
(out / 'index.html').write_text(html.replace('<script type="importmap">', inject + '<script type="importmap">'), encoding='utf-8')
print(cams)

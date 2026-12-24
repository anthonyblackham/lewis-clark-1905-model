"""Assemble the publishable viewer in out/artifact/: index.html (viewer), fine_arts.glb.b64.txt, photos/*.jpg,
with the photo list and solved cameras inlined."""
import base64
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
out = ROOT / 'out' / 'artifact'
if out.exists():
    shutil.rmtree(out)
(out / 'photos').mkdir(parents=True)
(out / 'fine_arts.glb.b64.txt').write_text(base64.b64encode((ROOT / 'out' / 'fine_arts_review.glb').read_bytes()).decode())
photos = json.load(open(ROOT / 'viewer' / 'photos' / 'photos.json'))
cams = json.load(open(ROOT / 'viewer' / 'cams.json'))
TER_M = 0.0                   # the camera was solved with y = 0 at the entrance front's foot = GRADE
for c in cams.values():
    c['pos'][1] += TER_M; c['look'][1] += TER_M
photos = [p for p in photos if p['id'] in cams]          # only photos with a solved camera
for p in photos:
    shutil.copy(ROOT / 'viewer' / 'photos' / f"{p['id']}.jpg", out / 'photos' / f"{p['id']}.jpg")
html = (ROOT / 'viewer' / 'index.html').read_text(encoding='utf-8')
inject = ('<script>window.MODEL_GLB = "fine_arts.glb.b64.txt";'
          f'window.MODEL_PHOTOS = {json.dumps(photos)};window.MODEL_CAMS = {json.dumps(cams)};</script>\n')
html = html.replace('<script type="importmap">', inject + '<script type="importmap">')
(out / 'index.html').write_text(html, encoding='utf-8')
print(sorted(str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()))

"""Assemble the publishable viewer in out/artifact/: index.html (viewer), trail.glb.b64.txt, photos/*.jpg,
with the photo list and solved cameras inlined."""
import base64
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F48 = False
out = ROOT / 'out' / ('artifact_48' if F48 else 'artifact')
if out.exists():
    shutil.rmtree(out)
(out / 'photos').mkdir(parents=True)
(out / 'trail.glb.b64.txt').write_text(base64.b64encode((ROOT / 'out' / 'trail.glb').read_bytes()).decode())
photos = json.load(open(ROOT / 'viewer' / 'photos' / 'photos.json'))
cams = json.load(open(ROOT / 'viewer' / 'cams.json'))
TER_M = 0.0                   # the camera was solved with y = 0 at the model's ground
for c in cams.values():
    c['pos'][1] += TER_M; c['look'][1] += TER_M
photos = [p for p in photos]          # only photos with a solved camera
if F48:
    cams = {}
for p in photos:
    shutil.copy(ROOT / 'viewer' / 'photos' / f"{p['id']}.jpg", out / 'photos' / f"{p['id']}.jpg")
html = (ROOT / 'viewer' / 'index.html').read_text(encoding='utf-8')
LAB = json.load(open(ROOT / 'viewer' / 'labels.json'))
inject = (f'<script>window.MODEL_LABELS = {json.dumps(LAB)};window.MODEL_GLB = "trail.glb.b64.txt";'
          f'window.MODEL_PHOTOS = {json.dumps(photos)};window.MODEL_CAMS = {json.dumps(cams)};</script>\n')
html = html.replace('<script type="importmap">', inject + '<script type="importmap">')
(out / 'index.html').write_text(html, encoding='utf-8')
print(sorted(str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()))

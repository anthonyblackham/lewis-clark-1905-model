"""Assemble the publishable viewer in out/artifact/: index.html (viewer), roast_beef.glb.b64.txt, photos/*.jpg,
with the photo list and solved cameras inlined."""
import base64
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F48 = '--f48' in sys.argv            # stand 48's page: its own model, no photo match
out = ROOT / 'out' / ('artifact_48' if F48 else 'artifact')
if out.exists():
    shutil.rmtree(out)
(out / 'photos').mkdir(parents=True)
(out / 'roast_beef.glb.b64.txt').write_text(base64.b64encode((ROOT / 'f48' / 'out' / 'roast_beef_48.glb' if F48 else ROOT / 'out' / 'roast_beef.glb').read_bytes()).decode())
photos = json.load(open(ROOT / 'viewer' / 'photos' / 'photos.json'))
cams = json.load(open(ROOT / 'viewer' / 'cams.json'))
TER_M = 0.0                   # the camera was solved with y = 0 at the model's ground
for c in cams.values():
    c['pos'][1] += TER_M; c['look'][1] += TER_M
photos = [] if F48 else [p for p in photos if p['id'] in cams]          # only photos with a solved camera
if F48:
    cams = {}
for p in photos:
    shutil.copy(ROOT / 'viewer' / 'photos' / f"{p['id']}.jpg", out / 'photos' / f"{p['id']}.jpg")
html = (ROOT / 'viewer' / 'index.html').read_text(encoding='utf-8')
if F48:
    import re
    html = re.sub(r'<title>.*?</title>', '<title>Roast beef stand (by the Missouri Building) 1905 - model</title>', html)
    html = re.sub(r'<h1>.*?</h1>', '<h1>Roast beef stand by the Missouri Building, 1905</h1>', html)
    html = re.sub(r'<div class="sub">.*?</div>', '<div class="sub">Draft model of the second "Roast Beef Sandwiches" stand (Sanborn feature 48), standalone beside the Missouri Building. It carries the Trail stand\'s roof deck, lattice rail, big sign and roaster. The Sanborn draws it one storey with open (dashed) north-west and north-east sides and a plastered side toward the Missouri Building, so it has verandas on those two sides with round columns, a baluster rail, striped awnings and a raised floor, as in the corner of it in MCL JWpic-000114 (behind the Missouri Building). The awning colours, windows, back and kitchen are assumed.</div>', html, flags=re.S)
    html = re.sub(r"const VIEWS = \{.*?\};", """const VIEWS = {
  'Front (north-west)': { p:[6.1, 2.6, -18], t:[6.1, 3.2, 3], fov:45 },
  'From the Missouri Building': { p:[-14, 3, -16], t:[5, 3, 4], fov:45 },
  'The north-east veranda': { p:[26, 3, 10], t:[10, 2.5, 9], fov:50 },
  'Aerial': { p:[-22, 20, -16], t:[6.1, 2, 9], fov:40 },
};""", html, flags=re.S)
inject = ('<script>window.MODEL_GLB = "roast_beef.glb.b64.txt";'
          f'window.MODEL_PHOTOS = {json.dumps(photos)};window.MODEL_CAMS = {json.dumps(cams)};</script>\n')
html = html.replace('<script type="importmap">', inject + '<script type="importmap">')
(out / 'index.html').write_text(html, encoding='utf-8')
print(sorted(str(p.relative_to(out)) for p in out.rglob('*') if p.is_file()))

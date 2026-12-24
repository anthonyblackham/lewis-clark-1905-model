"""The public web page: the fair viewer (dist/fair) with a description, a preview picture, an icon and links back.
    python scripts/build_page.py          after build_all.py; writes dist/page
dist/page is what the repository's gh-pages branch holds: https://anthonyblackham.com/lewis-clark-1905-model/"""
import shutil
from pathlib import Path
import cv2
ROOT = Path(__file__).resolve().parents[1]; SRC, OUT = ROOT / 'dist/fair', ROOT / 'dist/page'
URL = 'https://anthonyblackham.com/lewis-clark-1905-model/'; REPO = 'https://github.com/anthonyblackham/lewis-clark-1905-model'
TITLE = 'Lewis &amp; Clark Fair 1905: A GIS Reconstruction'
DESC = "Explore Portland's 1905 world's fair: a to-scale GIS reconstruction in 3D of the buildings, lake, gardens and lights at Guild's Lake, from period photographs, surveys and maps."
ALT = "The model by day: an airship over Guild's Lake, the Government Building across the water"
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='5' fill='%231d3557'/%3E"
        "%3Cellipse cx='16' cy='13' rx='12' ry='6' fill='%23e8eef5'/%3E%3Cpath d='M9 22h14l-2 3H11zM11 18v4M21 18v4' fill='%23e8eef5' stroke='%23e8eef5'/%3E%3C/svg%3E")

s = (SRC / 'index.html').read_text(encoding='utf-8')
def swap(a, b):
    global s
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
swap('<!DOCTYPE html>\n', '<!DOCTYPE html>\n<html lang="en">\n')
i, j = s.index('<title>'), s.index('</title>') + 8
s = s[:i] + f'''<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="{URL}">
<link rel="icon" href="{ICON}">
<meta name="theme-color" content="#1d3557">
<meta property="og:type" content="website"><meta property="og:title" content="{TITLE}"><meta property="og:description" content="{DESC}">
<meta property="og:url" content="{URL}"><meta property="og:image" content="{URL}preview.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{ALT}">
<meta name="twitter:card" content="summary_large_image">''' + s[j:]
swap('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
swap(" (artifacts don't serve .glb)", '')
k = s.index('<div class="north"'); e = s.rindex('</div>', 0, s.rindex('</section>', 0, k))      # the end of the About sheet
s = s[:e] + f'''  <p class="credit">Model by Anthony Blackham, free to use with credit (<a class="golink" style="display:inline" href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>).
      <a class="golink" href="{REPO}" target="_blank" rel="noopener">Files, sources and known gaps on GitHub</a>
      <a class="golink" href="{REPO}/tree/main/gis" target="_blank" rel="noopener">The fair as map data (GeoPackage)</a>
      <a class="golink" href="https://anthonyblackham.com/guilds-lake-archive/" target="_blank" rel="noopener">The Guild's Lake Archive</a></p>
  ''' + s[e:]
if OUT.exists(): shutil.rmtree(OUT)
shutil.copytree(SRC, OUT); (OUT / 'index.html').write_text(s, encoding='utf-8', newline='\n'); (OUT / '.nojekyll').write_text('')
im = cv2.imread(str(ROOT / 'render/fair_1905_day.jpg')); h, w = im.shape[:2]; cw = round(h * 1200 / 630); x = min(120, w - cw)
cv2.imwrite(str(OUT / 'preview.jpg'), cv2.resize(im[:, x:x + cw], (1200, 630), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 86])
print(OUT, len(list(OUT.rglob('*'))), 'files', round(sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file()) / 1e6, 1), 'MB')

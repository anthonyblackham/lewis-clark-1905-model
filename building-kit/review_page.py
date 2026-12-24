"""Review page of a small building whose photos were already solved for a neighbour: cameras are carried over from the other model's frame.
make(root, glb, title, meta, blurb, views, shots, sun) ; shots = [(id, label, (model dir, photo id) | 'uo8', crop box fractions or None)]"""
import re, base64, json, math, shutil
from pathlib import Path
import cv2, numpy as np
LC = Path(__file__).resolve().parents[1]; M = .3048


def carry(c, A, B):
    """viewer camera c (metres, model A's frame) -> model B's frame; A, B = placement.json"""
    a, b = (math.radians(p['rotation_ccw_deg']) for p in (A, B))
    def en(v, pos):
        x, y = v[0] / M, -v[2] / M; e, n = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); h = v[1] / M
        if pos: e, n, h = e + A['origin_e'] - B['origin_e'], n + A['origin_n'] - B['origin_n'], h + A['grade_ft'] - B['grade_ft']
        return [(e * math.cos(b) + n * math.sin(b)) * M, h * M, (e * math.sin(b) - n * math.cos(b)) * M]
    return dict(c, pos=en(c['pos'], 1), look=en(c['look'], 1), up=en(c['up'], 0))


def uo8(B, x0, y0, x1, y1):
    """UO PH037 b216 00008, solved in world feet (majestic-model/scripts/solve_uo8.py; pixels of the 6312 x 4704 scan)"""
    e, n, z, yaw, pit, rol, f = json.load(open(LC / 'majestic-model/data/uo8_cam_raw.json')); b = math.radians(B['rotation_ccw_deg'])
    F = np.array([math.sin(yaw) * math.cos(pit), math.cos(yaw) * math.cos(pit), math.sin(pit)]); R = np.array([math.cos(yaw), -math.sin(yaw), 0]); U = np.cross(R, F); up = math.cos(rol) * U - math.sin(rol) * R
    g = lambda v: np.array([v[0] * math.cos(b) + v[1] * math.sin(b), v[2], v[0] * math.sin(b) - v[1] * math.cos(b)])      # noqa: E731
    p = g([e - B['origin_e'], n - B['origin_n'], z - B['grade_ft']]) * M; w, h = x1 - x0, y1 - y0
    return dict(pos=p.tolist(), look=(p + g(F) * 60).tolist(), up=g(up).tolist(), fov=2 * math.degrees(math.atan(h / 2 / f)), shift=[(2980 - (x0 + x1) / 2) / w, (2320 - (y0 + y1) / 2) / w], mirrored=False)


def make(root, glb, title, meta, blurb, views, shots, sun=(-70, 95, 60)):
    B = json.load(open(root / 'out/placement.json')); ph, cams = [], {}; V = root / 'viewer'; shutil.rmtree(V / 'photos', ignore_errors=True); (V / 'photos').mkdir(parents=True)
    for i, label, src, crop in shots:
        if src == 'uo8':
            a = cv2.imread(str(LC / 'sources/uo/PH037/ph037_b216_00008_print_crowds-palace-walk-olympic-flour-beyond_full.jpg'))[crop[1]:crop[3], crop[0]:crop[2]]; c = uo8(B, *crop)
        else:
            d = LC / src[0]; a = cv2.imread(str(d / f'viewer/photos/{src[1]}.jpg')); q = json.load(open(d / 'viewer/cams.json'))[src[1]]; c = carry(q, json.load(open(d / 'out/placement.json')), B); s = c.get('shift') or [0, 0]
            if crop:                                       # keep the detail: crop, then move the lens axis
                h, w = a.shape[:2]; x0, y0, x1, y1 = int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h); f = h / 2 / math.tan(math.radians(c['fov']) / 2)
                c.update(fov=2 * math.degrees(math.atan((y1 - y0) / 2 / f)), shift=[(w / 2 + s[0] * w - (x0 + x1) / 2) / (x1 - x0), (h / 2 + s[1] * w - (y0 + y1) / 2) / (x1 - x0)]); a = a[y0:y1, x0:x1]
        k = 1400 / a.shape[1]; a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); cv2.imwrite(str(V / f'photos/{i}.jpg'), a, [1, 88]); cams[i] = c; ph.append(dict(id=i, label=label, w=a.shape[1], h=a.shape[0]))
    json.dump(ph, open(V / 'photos/photos.json', 'w'), indent=1); json.dump(cams, open(V / 'cams.json', 'w'), indent=1); s = (LC / 'ywca-model/viewer/index.html').read_text(encoding='utf-8')
    def cut(s, a, b, new): i = s.index(a); return s[:i] + new + s[s.index(b, i):]
    s = re.sub(r'<meta name="claude:search"[^>]*>\s*', '', s)      # the template's own tag
    s = cut(s, '<title>', '</title>', f'<title>{title} - model'); s = s.replace('</title>', f'</title>\n<meta name="claude:search" content="{meta}">', 1)
    s = s.replace('</style>', '  @media (max-width:760px) { #wrap { flex-direction:column; } #stage { flex:none; height:58vh; } #side { width:auto; flex:1; border-left:0; border-top:1px solid var(--line); } }\n</style>', 1)
    s = cut(s, '<h1>', '<label for="view">', f'<h1>{title}</h1>\n    <div class="sub">{blurb}</div>\n    ')
    s = s.replace('../out/ywca_review.glb', f'../out/{glb}').replace('sun.position.set(-70, 95, -75)', f'sun.position.set{tuple(sun)}').replace('sun.target.position.set(9, 0, 5)', 'sun.target.position.set(12, 0, 12)')
    r = math.radians(B['rotation_ccw_deg']); s, n_ = re.subn(r'const nx = [-\d.]+, nz = [-\d.]+', f'const nx = {math.sin(r):.4f}, nz = {-math.cos(r):.4f}', s); assert n_ == 1      # north in this model's axes; the template's is the YWCA's
    s = re.sub(r'// north arrow: true north[^\n]*', '// north arrow: true north in this model\'s axes', s)
    s = cut(s, 'const VIEWS = {', '};', 'const VIEWS = {\n' + ''.join(f"  {json.dumps(k)}: {{ p:{list(p)}, t:{list(t)}, fov:{f} }},\n" for k, (p, t, f) in views.items())); (V / 'index.html').write_text(s, encoding='utf-8')
    o = root / 'out/artifact'; shutil.rmtree(o, ignore_errors=True); (o / 'photos').mkdir(parents=True); n = glb + '.b64.txt'; (o / n).write_text(base64.b64encode((root / 'out' / glb).read_bytes()).decode())
    for p in ph: shutil.copy(V / f"photos/{p['id']}.jpg", o / 'photos')
    (o / 'index.html').write_text(s.replace('<script type="importmap">', f'<script>window.MODEL_GLB = "{n}";window.MODEL_PHOTOS = {json.dumps(ph)};window.MODEL_CAMS = {json.dumps(cams)};</script>\n<script type="importmap">', 1), encoding='utf-8'); print([(p['id'], p['w'], p['h']) for p in ph])

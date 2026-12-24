"""Trees on the 1902 topographic survey (Olmsted job 2399 plan 6, stitched), read by eye from close-ups (2026-12-22).
Writes data/survey_trees_1902.csv and qgis/survey_trees_draft.gpkg (a DRAFT for the author to correct; not written again once it exists).
Each row: tile column, tile row, x, y (px in a close-up at 6.148 px/ft), species, trunk in, height ft, what to check."""
import csv, sys
from pathlib import Path
LC = Path(__file__).resolve().parents[2]; K = 6.148
T = {'00': """376 399 dogwood 12 35|768 366 dogwood 16 30 trunk 14 or 16|14 860 ash 12 40|31 866 fir 16 80|-40 860 fir 30 90 figures faint""",
 '01': """702 758 cherry 6 25|791 927 maple 8 45|366 1088 maple 6 20 one of two maples noted together|382 1074 maple 12 40 one of two maples noted together|480 1210 maple 8 25 six maples noted together, 4 to 10 in|495 1200 maple 6 25 one of the six|470 1195 maple 4 25 one of the six|490 1222 maple 8 25 one of the six|474 1224 maple 6 25 one of the six|503 1212 maple 10 25 one of the six""",
 '02': """366 94 dogwood 12 40|460 86 maple 8 30|369 192 fir 12 65|412 250 fir 14 76 height 70 or 76|531 200 fir 16 80|556 230 fir 16 75 height unclear|467 346 fir 18 85|977 237 fir 12 40|934 388 maple 12 40|472 547 fir 12 45 height unclear|387 838 fir 14 80|370 955 birch 12 60|420 943 fir 18 85 trunk unclear|560 1026 fir 18 90|521 1116 fir 24 100|501 1250 fir 14 60|848 919 fir 20 90 height 70 or 90|910 989 fir 32 90|1098 881 fir 36 100|976 1122 fir 36 100|1085 1207 fir 28 90|1450 1165 fir 36 80|1557 796 fir 55 130 trunk 35 or 55""",
 '03': """801 116 fir 30 80|978 190 fir 30 90|1005 159 fir 16 60 which circle belongs to which note|1017 190 fir 10 40 smudged|508 259 fir 30 90|1219 242 fir 30 90|1412 237 fir 20 35|1499 97 fir 24 70|730 388 fir 12 35|718 471 fir 32 90|733 475 fir 12 40|1078 783 fir 16 40|629 857 fir 18 45 trunk unclear|1215 849 fir 28 70|1415 843 fir 24 60|1344 995 fir 8 25|1412 1012 fir 12 40|1250 1038 fir 14 40|799 1000 cedar 8 25|1474 1110 fir 14 45""",
 '10': "286 537 dogwood 14 25 height unclear", '11': "824 935 maple 36 25 36 in at the ground, 12 in 5 ft up",
 '12': "411 393 maple 16 20|372 643 fir 14 50|312 869 fir 14 65|693 1181 alder 8 25|955 1185 alder 10 25", '13': "151 110 fir 16 80|754 390 fir 10 30|900 417 fir 11 40",
 '14': """796 87 fir 8 25|981 182 fir 14 50|746 292 fir 10 30|939 351 ash 24 40|1075 378 maple 4 0|1196 94 cedar 24 90|403 604 fir 6 0|846 668 fir 4 0|871 735 dogwood 5 0|846 805 fir 4 0|945 858 dogwood 4 0|1049 862 fir 10 25 figures crowded|1100 853 fir 8 20""",
 '20': "159 50 fir 8 30 trunk 8 or 28|452 698 fir 8 30|893 540 fir 16 45|991 651 fir 10 40|896 1009 fir 18 60|1208 1030 fir 10 30|942 1247 fir 14 55 height 35 or 55", '21': "943 655 fir 14 45|960 662 willow 8 25",
 '23': """183 197 willow 12 18 pussy willow, two circles|166 113 willow 12 18 pussy willow, two circles|488 397 cedar 28 70 smudged; may read oak or cedar|240 555 maple 8 20|358 892 ash 16 25|347 1175 fir 3 0 trunk faint|763 1286 fir 6 14""",
 '24': "647 205 fir 6 14|775 196 alder 6 14|744 382 fir 3 0|650 784 fir 20 45|1133 1227 fir 6 30 smudged",
 '25': """109 146 fir 18 45|238 310 fir 0 45 smudged, trunk unreadable|250 305 ash 8 35 smudged|289 249 fir 8 40|344 331 fir 6 20|559 278 fir 12 40|670 340 dogwood 10 20|650 453 ash 30 35|948 898 fir 22 65|951 967 fir 20 60|503 1128 fir 24 70"""}


LAYER = LC / 'qgis/survey_trees_draft.gpkg'


def trees():
    """The survey trees: the author's corrected layer once it exists (read only), else the first readings above."""
    if not LAYER.exists(): return first_readings()
    from pyogrio.raw import read
    from shapely import from_wkb
    m, _, g, d = read(LAYER, layer='survey_trees_1902'); f = list(m['fields']); txt = lambda v: v if isinstance(v, str) else ''; num = lambda v: int(v) if v == v and v is not None else 0      # noqa: E731
    o = []; top = max((num(v) for v in d[f.index('survey_no')]), default=0)
    for i, w in enumerate(g):
        if w is None: continue
        a = {k: d[j][i] for j, k in enumerate(f)}; p = from_wkb(w); n = num(a['survey_no'])
        if not n: top += 1; n = top                       # a tree the author added without a number
        o.append(dict(id=n, e=round(p.x, 1), n=round(p.y, 1), species=txt(a['species']).strip().lower(), trunk_in=num(a['trunk_in']), height_ft=num(a['height_ft']), check=txt(a['check_reading']), status=txt(a['status_1905']), note=txt(a['user_note'])))
    return sorted(o, key=lambda t: t['id'])


def first_readings():
    o = []
    for k, s in T.items():
        for r in s.split('|'):
            x, y, sp, d, h, *w = r.split(); o.append(dict(id=len(o) + 1, e=round(7635700 + int(k[0]) * 250 + float(x) / K, 1), n=round(690210 - int(k[1]) * 200 - float(y) / K, 1), species=sp, trunk_in=int(d), height_ft=int(h), check=' '.join(w)))
    o.append(dict(id=len(o) + 1, e=7636052.3, n=690231.4, species='fir', trunk_in=12, height_ft=50, check='')); return o



def draft():
    """qgis/survey_trees_draft.gpkg: what each survey tree became, for the author to correct. Never overwritten."""
    p = LC / 'qgis/survey_trees_draft.gpkg'
    if p.exists(): print(p.name, 'exists: left alone'); return
    import re
    import numpy as np
    from pyogrio.raw import write
    from shapely import points, to_wkb
    import plant as P
    kept = {int(m[1]): t for t in csv.DictReader(open(LC / 'trees-model/data/trees_1905.csv', encoding='utf8')) if (m := re.match(r'1902 no. (\d+) ', t['why']))}; views = P.open_views(); st, ev = [], []
    for t in trees():
        i = t['id']
        if i in P.SEEN: a = ('seen in 1905', P.SEEN[i][1])
        elif i in P.GONE: a = ('gone', P.GONE[i])
        elif P.BLD[P.rc(t['e'], t['n'])]: a = ('gone', 'under a fair building')
        elif i in kept: a = ('assumed kept', 'open ground; no photo found that shows the spot')
        elif P.in_view(views, t['e'], t['n'], 0): a = ('gone', 'open in a matched photo')
        else: a = ('left out', 'on a walk or road, or no height noted')
        st.append(a[0]); ev.append(a[1])
    R = trees(); O = lambda v: np.array(v, dtype=object)      # noqa: E731
    write(p, to_wkb(points([r['e'] for r in R], [r['n'] for r in R])), [np.array([r['id'] for r in R]), O([r['species'] for r in R]), np.array([r['trunk_in'] for r in R]), np.array([r['height_ft'] for r in R]), O([r['check'] for r in R]), O(st), O(ev), O([''] * len(R))],
          ['survey_no', 'species', 'trunk_in', 'height_ft', 'check_reading', 'status_1905', 'evidence', 'user_note'], layer='survey_trees_1902', geometry_type='Point', crs='EPSG:2913', driver='GPKG')
    from collections import Counter; print(p.name, Counter(st))


if __name__ == '__main__':
    R = trees()
    with open(LC / 'trees-model/data/survey_trees_1902.csv', 'w', newline='', encoding='utf8') as f: w = csv.DictWriter(f, R[0].keys()); w.writeheader(); w.writerows(R)
    print(len(R), 'trees,', sum(bool(r['check']) for r in R), 'to check')
    if '--draft' in sys.argv: draft()

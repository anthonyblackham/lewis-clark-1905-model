"""Picked photo points, in the homestead's frame (homestead-model/scripts/plan.py). J113, IL16, U2820 start
from the homestead's solved cameras and keep its points;
SS51 = Sights and Scenes p. 51, solved here on the homestead's known corners and the pavilion together."""
import importlib.util, json, sys
from pathlib import Path
_H = Path(__file__).resolve().parents[2] / 'homestead-model' / 'data'
FIXED = json.load(open(_H / 'fitted_dims.json'))
RAW = json.load(open(_H / 'cams_raw.json'))
_spec = importlib.util.spec_from_file_location('hp', _H / 'photo_points.py'); sys.path.insert(0, str(_H.parent / 'scripts')); _hp = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_hp)
N = None
PRIORS = {'PL': (36, 3), 'PQ': (-53.5, 3), 'PF': (.5, 2), 'PA': (0, 3), 'AY': (10, 2.5), 'CY': (13.5, 2.5), 'CO': (2.6, .8), 'AH': (.95, .2), 'FY': (-1, 1.2), 'RY': (19, 3), 'PD': (31, 3), 'RH': (3, 2), 'SV': (9, 4), 'SF': (2, .8), 'SB': (-2.5, 1)}
START = {**{k: RAW[k] for k in ('J113', 'IL16', 'U2820')}, 'SS51': ((-62, 3, -38), (0, 9, 8), 1.0)}


def T(u, y, v):
    """pavilion frame (origin the south-west column) -> homestead frame, as expressions."""
    return (f'PQ+({u})*math.cos(PA/57.2958)-({v})*math.sin(PA/57.2958)', y, f'PF+({u})*math.sin(PA/57.2958)+({v})*math.cos(PA/57.2958)')


def Q(n, u, y, v, x, py): return (n, *T(u, y, v), x, py)
def H(n, u, y, v, x, py): return (n, u, y, v, x, py)


POINTS = {
 'IL16': [Q('c NW', 'PL', 'AY-1.5', '0', 396, N), Q('c2', 'PL*2/3', 'AY-1.5', '0', 675, N), Q('c3', 'PL/3', 'AY-1.5', '0', 1018, N), Q('c SW', '0', 'AY-1.5', '0', 1449, N), Q('ar NW', 'PL+AH', 'AY', '-AH', 370, 425), Q('ar SW', '-AH', 'AY', '-AH', 1484, 372),
  Q('co NW', 'PL+CO', 'CY', '-CO', 327, 350), Q('co SW', '-CO', 'CY', '-CO', 1518, 253), Q('ridge', 'PL/2-RH', 'RY', 'PD/2', 1037, 227), Q('cN1', 'PL', 'AY-1.5', 'SV', 533, N)],
 'J113': [Q('c NW', 'PL', 'AY-3', '0', 1292, N), Q('c2', 'PL*2/3', 'AY-3', '0', 1394, N), Q('c3', 'PL/3', 'AY-3', '0', 1478, N), Q('c SW', '0', 'AY-3', '0', 1554, N), Q('ar NW', 'PL+AH', 'AY', '-AH', 1296, 811), Q('co NW', 'PL+CO', 'CY', '-CO', 1300, 765), Q('co SW', '-CO', 'CY', '-CO', 1579, 823), Q('cN1', 'PL', 'AY-3', 'SV', 1175, N)],
 'U2820': [Q('c NW', 'PL', 'AY-2', '0', 487, N), Q('c2', 'PL*2/3', 'AY-2', '0', 551, N), Q('c3', 'PL/3', 'AY-2', '0', 630, N), Q('c SW', '0', 'AY-2', '0', 727, N), Q('cS1', '0', 'AY-2', 'SV', 856, N), Q('co NW', 'PL+CO', 'CY', '-CO', 460, 400), Q('co SW', '-CO', 'CY', '-CO', 719, 361),
  Q('base SW', '0', 'FY', '-1', 727, 568), Q('base c2', 'PL*2/3', 'FY', '-1', 551, 558), Q('step', '-SF', 'SB', '-SF', 715, 600), Q('ridge', 'PL/2-RH', 'RY', 'PD/2', N, 319)],
 'SS51': [H('eave SW', '-OE', 'ET', '-OE', 584, 283), H('ridge S', '-OE', 'RT', 'V1/2', 843, 152), H('eave SE', '-OE', 'ET', 'V1+OE', 1083, 322), H('eave NW', 'W+OE', 'ET', '-OE', 235, 452), H('SW x', '0', 'UB', '0', 597, N), H('S1 t', '0', 'UT', 'S1', 722, 378), H('S1 b', '0', 'UB', 'S1', 722, 524), H('S1 g', '0', 'GB', 'S1', 717, 779),
  H('chS', 'KS-KW', 'KT', 'V1/2-KD', 795, 60), H('chN', 'KN-KW', 'KT', 'V1/2-KD', 442, 254), H('A5a', 'A5+AW', 'UT', '0', 529, 388), H('A5b', 'A5-AW', 'UB', '0', 559, 543),
  Q('co NW', 'PL+CO', 'CY', '-CO', 800, 447), Q('ar NW', 'PL+AH', 'AY', '-AH', 852, 534), Q('c NW', 'PL', 'AY-3', '0', 882, N), Q('c2', 'PL*2/3', 'AY-3', '0', 1137, N), Q('c3', 'PL/3', 'AY-3', '0', 1487, N), Q('base', 'PL', 'FY', '-1', 885, 866), Q('cN1', 'PL', 'AY-3', 'SV', 1107, N)]}

for _k in ('J113', 'IL16', 'U2820'):
    POINTS[_k] = POINTS[_k] + [(n, u, y, v, x, py) for n, fr, u, y, v, x, py in _hp.POINTS[_k] if fr == 'H']


def LINES(d):
    import math
    a = d['PA'] / 57.2958; c, s = math.cos(a), math.sin(a); t = lambda *q: [(d['PQ'] + u * c - v * s, y, d['PF'] + u * s + v * c) for u, y, v in q]
    L, D, o, h = d['PL'], d['PD'], d['CO'], d['AH']; box = lambda e, y: t((-e, y, -e), (L + e, y, -e), (L + e, y, D + e), (-e, y, D + e), (-e, y, -e)); r0, r1 = L / 2 - d['RH'], L / 2 + d['RH']
    return [box(o, d['CY']), box(h, d['AY']), box(d['SF'], d['SB']), box(1.2, d['FY']), t((-o, d['CY'], -o), (r0, d['RY'], D / 2), (r1, d['RY'], D / 2), (L + o, d['CY'], -o)), t((r0, d['RY'], D / 2), (-o, d['CY'], D + o)), *[t((L * k / 3, d['FY'], 0), (L * k / 3, d['AY'], 0)) for k in range(4)], t((0, d['FY'], d['SV']), (0, d['AY'], d['SV'])), t((L, d['FY'], d['SV']), (L, d['AY'], d['SV']))]

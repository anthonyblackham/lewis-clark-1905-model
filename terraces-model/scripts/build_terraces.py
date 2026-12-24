"""The graded ground between the Washington, Oriental, Foreign Exhibits, Oregon and Massachusetts buildings.

Two parts, both written to out/placement.json (no GLB of its own):
  - spot_surfaces_2913: the walks as ONE smooth low surface through spot heights, tied to the existing ground along
    its "pins" (scripts/terrain_cuts.py applies it to the terrain and the walks);
  - lawn_field: the level each lawn climbs to; its banks start at the ground plan's own grass outline (build_walks.py)
  - mounds_2913 (the Washington's lower bank only): turf standing on it, each a level (or gently tilted) top with banks at one slope that run
    down until they meet the walk, so a bank dies out by itself where the walk climbs (scripts/build_walks.py draws
    them as solid turf).

Evidence (author, 2026-12-21): UO PH037 b225 00715 (28 Jan 1905, from the entrance: the lawn's flat top and turf banks,
the cross walk climbing in a cutting between it and the Oriental); b009 AM00139 (banks ~10-11 ft at the corners by the
people and hydrant, the main walk climbing past the Oriental's entrance steps, the Foreign palace's steps at the foot);
b216 00075 (the Washington end: ~8 ft by the hydrant, dying out as the walk climbs to the Washington's stair);
b228 00096 (Massachusetts and Oregon on one continuous turf terrace, the walk rising west). The mound stands 8-10 ft
above the Foreign Exhibits Palace (author). The author's traced lawns are the banks' feet.
Coordinates below are the Oriental model's plan feet (x toward the apse, z toward the Foreign palace).
"""
import json
import sys
from pathlib import Path

import numpy as np

from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'oriental-model' / 'scripts'))
import plan  # noqa: E402  (the Oriental's frame)

W = lambda x, z: [round(float(v), 2) for v in plan.to_world(x, z)]
MOUND = 107.0            # the lawns' level tops
FOOT = 96.5              # the walk at their Foreign-side foot: 23 risers of 5 1/2 in
ORIENTAL = 110.0         # the Oriental's own foot

# ---- the walks: x, z, city-datum ft
SPOTS = [
    *[(x, 252, 94.9) for x in (-140, -60, 20, 100, 180, 260)],                      # along the Foreign palace's wall
    *[(x, 199, FOOT) for x in (-136, -70, 0, 70, 130, 200, 270)], (345, 196, 96.0),  # the lawns' foot
    (-160, 300, 95.1), (-160, 350, 94.8),                                          # its south front
    (-141, 165, 97.8), (-143, 131, 99.4),                                          # lawn 12's entrance end
    (-157, 100, 100.4), (-160, 50, 102.4), (-163, 0, 104.5), (-160, -50, 106.4), (-158, -95, 108.2),   # past the Oriental's end
    (-206, 195, 99.6), (-212, 140, 100.6), (-216, 95, 102.0), (-220, 50, 104.4), (-226, 3, 107.0), (-222, -45, 109.4),
    (-240, 203, 102.4), (-275, 206, 104.4),                                        # the plaza up to the Oregon's stair
    (-203, 262, 97.6), (-240, 254, 100.2), (-203, 340, 95.8),                      # round the plaza lawn's west end
    (-140, 114, 100.2), (-100, 114, 102.7), (-60, 114, 105.0), (-20, 114, 106.8),  # the cross walk climbing in its cutting
    *[(x, 113, MOUND) for x in (20, 60, 100, 140)], (185, 112, 107.0), (225, 60, 107.0),
    *[(x, 83, 109.2) for x in (0, 40, 85, 125)],                                   # the Oriental's lawn, falling to it
]
# the walk between the Oriental and Forestry buildings (LoC stereograph 2022653983): nearly level along the building, its
# lawn easing up to the Forestry's ground
WEST = [*[(x, z, 110.0) for x in (-95, -40, 15, 65) for z in (-66, -88, -112)], *[(x, -121, 110.4) for x in (-125, -80, -30, 20, 70)],
        (-125, -88, 109.8), (-125, -112, 109.8), (-143, -100, 109.2), (-143, -118, 109.8), (95, -90, 110.4), (95, -112, 110.6)]
WEST_RING = [W(*p) for p in ((-146, -90), (-146, -156), (-90, -178), (62, -180), (112, -160), (112, -62), (-94, -62), (-94, -82))]
WEST_PINS = [[W(-146, -164), W(-90, -184), W(-10, -188), W(20, -186)], [W(64, -184), W(112, -170)], [W(124, -150), W(124, -62)]]
# the head of a ravine in the 1902 survey (down to ~66 ft) at the Agricultural Building's north-west corner, filled for the fair: the
# court's 85.5 runs on past the corner to the building's 82.9 (author, 2026-12-21). No photo of the corner: the levels are the ones round it.
FILL = [(7636762, 690208, 83.2), (7636800, 690232, 82.7), (7636835, 690255, 82.6), (7636775, 690170, 82.9), (7636800, 690130, 82.7),
        (7636765, 690250, 83.0), (7636800, 690280, 82.4)]
FILL_RING = [[7636698, 690268], [7636736, 690212], [7636742, 690176], [7636790, 690106], [7636838, 690040], [7636862, 690130], [7636862, 690250],
             [7636852, 690345], [7636780, 690318]]
FILL_PINS = [[[7636690, 690262], [7636728, 690206], [7636734, 690172], [7636780, 690104]], [[7636872, 690050], [7636872, 690250], [7636864, 690352]],
             [[7636694, 690280], [7636776, 690330], [7636850, 690362]]]
WASH = [(7636296, 689950, 98.4), (7636296, 689920, 101.4), (7636298, 689884, 104.9), (7636299, 689845, 106.3),
        (7636299, 689803, 107.0), (7636365, 689985, 95.6), (7636320, 689962, 96.6)]          # b216 00075: the climb to the stair
RING = [W(*p) for p in ((-147, -150), (-215, -150), (-215, -86), (-262, -58), (-262, 72), (-300, 78), (-300, 205),
                        (-292, 262), (-292, 385), (-195, 385), (-158, 368), (-150, 262), (300, 262))] + \
       [[7636425, 689990], [7636405, 690015], [7636330, 690008], [7636283, 689965], [7636283, 689800], [7636232, 689796],
        [7636232, 689768], [7636300, 689742]] + [W(*p) for p in ((120, 40), (-60, 60), (-60, -60), (-140, -104))]
PINS = [[W(-150, -150), W(-215, -150), W(-215, -92)], [W(-300, 205), W(-292, 262), W(-292, 385), W(-195, 385)],
        [[7636405, 690015], [7636330, 690008], [7636284, 689968]], [[7636232, 689796], [7636232, 689768]]]


def load(name, folder):
    import importlib.util
    sp = importlib.util.spec_from_file_location(name, ROOT.parent / folder / 'scripts' / 'plan.py')
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m


def plan_xz(p):
    import build_oriental as B
    return tuple(B.to_model(*p))


def smooth(a, b, t):
    t = np.clip((np.asarray(t, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lawn_field():
    """The turf as ONE surface with the ground plan (author, 2026-12-21: "the building model grass/elevation need to match
    the ground plan grass - not have gaps"): on a 2 ft grid in the Oriental's plan axes, the level the turf climbs to
    (ft as drawn), the slope of its bank, and a weight (0 = just lie on the ground). scripts/build_walks.py starts every
    bank at the lawn's own outline, on the walk, and raises it at that slope until it reaches this level."""
    X, Z = np.meshgrid(np.arange(-420.0, 380.1, 2.0), np.arange(-150.0, 220.1, 2.0))
    L, S, Wt = np.full(X.shape, 107.6), np.full(X.shape, 0.62), np.zeros(X.shape)
    # lawns 12 and 13 (author's trace 13 and 14) and the forecourt: level at the mound (author), their bank to the Foreign
    # palace's walk easing beside the grand stair, where the turf runs just under the cheek walls' coping (JWpic-000127)
    court = (X > -150) & (Z > 107.5) & (Z < 203)            # not the Foreign palace's beds across its walk
    Wt[court] = 1
    far = X > 150                                  # lawn 14's far end eases onto the ground toward the Washington
    Wt = np.where(far, smooth(45, 140, Z), Wt)
    near = 1 - smooth(20, 75, np.abs(X - 85.0))
    S = np.where(court & (Z > 150), 0.62 - 0.20 * near, S)
    # the Oriental's own mound: its entrance end and the walk linking its side doors; past the second door it lies on
    # the ground, which has climbed to meet it
    ori = (X > -170) & (X < 60) & (Z <= 107.5) & (Z > -104)      # not the lawn across the walk behind it
    L = np.where(ori, 110.05, L)
    Wt = np.where(ori, np.where(Z > 0, 1 - smooth(-15, 25, X), 1 - smooth(-128, -100, X)), Wt)
    S = np.where(ori, 0.8, S)
    # Massachusetts and Oregon: one terrace, level at each building, easing ~7 ft between them (b228 00096, 00115, 00131)
    om = X < -200
    # Massachusetts: just under the patio's floor, falling ~3 ft along the front to its north-east corner, where the photo
    # of the front shows a lattice skirt under the patio (author's photo, 2026-12-21; massachusetts-model/patio_match.py)
    mass = np.interp(Z, [0, 14, 51, 66], [115.15, 114.6, 112.3, 111.3]) - 0.62 * np.maximum(0, -56 - Z)
    ore = 108.35 - 0.267 * np.maximum(0, -371 - X)
    L = np.where(om, mass * (1 - smooth(60, 92, Z)) + ore * smooth(60, 92, Z), L)
    Wt = np.where(om, smooth(-84, -76, Z) * np.where(Z > 40, smooth(-392, -383, X), 1.0) * (1 - smooth(206, 214, Z)), Wt)
    from shapely.ops import unary_union
    from shapely.geometry import box
    rows = []                                           # where the field applies, as one outline
    for i, r in enumerate(Wt > 0):
        e = np.flatnonzero(np.diff(np.r_[0, r.astype(int), 0]))
        rows += [box(X[0, a] - 1, Z[i, 0] - 1.01, X[0, b - 1] + 1, Z[i, 0] + 1.01) for a, b in zip(e[::2], e[1::2])]
    reach = unary_union(rows).buffer(0.05).simplify(0.2)
    np.savez_compressed(ROOT / 'out' / 'lawn_field.npz', x0=-420.0, z0=-150.0, step=2.0, level=L.astype(np.float32),
                        slope=S.astype(np.float32), weight=Wt.astype(np.float32))
    return [[W(*c) for c in g.exterior.coords[:-1]] for g in getattr(reach, 'geoms', [reach])]


def main():
    reach = lawn_field()
    op = load('ore_plan', 'oregon-model')
    top = [[round(v, 2) for v in op.to_world(*p)] for p in ((-64, -50), (64, -50), (64, 52), (-64, 52))]   # the Oregon's gravel walk
    mounds = []                      # the Washington's two went on 2026-12-22: washington-model/scripts/washington_ground.py grades its ground
    pl = {'crs': 'EPSG:2913 (NAD83(HARN) / Oregon North, ft)', 'grade_ft': MOUND,
          'note': 'graded walks (spot heights) and turf mounds; see scripts/build_terraces.py',
          'spot_surfaces_2913': [{'ring': RING, 'spots': [W(x, z) + [y] for x, z, y in SPOTS] + [list(p) for p in WASH],
                                  'pins': PINS, 'feather_ft': 14.0},
                                 {'ring': WEST_RING, 'spots': [W(x, z) + [y] for x, z, y in WEST], 'pins': WEST_PINS, 'feather_ft': 10.0},
                                 {'ring': FILL_RING, 'spots': [list(q) for q in FILL], 'pins': FILL_PINS, 'feather_ft': 10.0}],
          'mounds_2913': mounds, # the Coos County bed's bank stops at the lawn the author traced before the Oregon, at the foot of its stair
          'grass_trim_2913': [[W(*c) for c in ((-180, 194), (-375, 201.5), (-350, 262), (-180, 262))]],
          'lawn_field': 'lawn_field.npz', 'lawn_reach_2913': reach,
          'high_paths_2913': [top]}
    json.dump(pl, open(ROOT / 'out' / 'placement.json', 'w'), indent=1)
    print(f'{len(SPOTS) + len(WASH)} spots, {len(mounds)} mounds')


if __name__ == '__main__':
    main()

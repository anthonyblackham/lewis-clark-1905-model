"""The ground round the Mining Building at the fair, as a spot surface for scripts/terrain_cuts.py. City datum, in the
building's placement frame (x along the front, east +; z south + from the building's middle; walls at x +-100.6, z +-49.7).

The 1902 survey falls from 75 to 67 along the building, but UO M864 (19 Mar 1905) and JWpic-000124 (fair time) show
the south front and the east end standing level on made ground. How high:
  - Manufactures' parapet (known level) behind Mining in M864 puts the wall's foot at 75.2 +-2.3;
  - the cameras of M864 and JW124 stood 3.3 ft over it, on ground the survey has at 70-72: about 74;
  - the June 1905 Sanborn circles 78 off the south-east corner, but the people in JWpic-000125 stand at about 70 there.
Taken as 74.5. The north side has no photo."""
import math

GRADE = 74.5
SPOTS = ([(x, 53, 74.5) for x in (-95, -50, 0, 50, 100)] + [(x, 72, 74.0) for x in (-60, 0, 60, 100)] + [(103, z, 74.5) for z in (-45, 0, 45)] + [(118, z, 73.6) for z in (-30, 5, 50)]
         + [(x, -52, 74.4) for x in (-95, -50, 0, 50, 100)] + [(-104, z, 74.6) for z in (-40, 0, 40)] + [(x, z, 74.4) for x in (-70, 0, 70) for z in (-25, 25)])
RING = [(-140, -88), (108, -92), (134, -60), (134, 40), (172, 70), (150, 118), (60, 128), (-80, 128), (-140, 100)]


def placement(pl):
    t = math.radians(pl['rotation_ccw_deg']); c, s = math.cos(t), math.sin(t)
    w = lambda x, z: [round(pl['origin_e'] + c * x + s * z, 2), round(pl['origin_n'] + s * x - c * z, 2)]      # noqa: E731
    R = [w(*p) for p in RING]
    return {'spot_surfaces_2913': [{'ring': R, 'spots': [w(x, z) + [h] for x, z, h in SPOTS], 'pins': [R + R[:1]], 'feather_ft': 12.0, 'grade_order': 4}]}

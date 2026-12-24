"""The fair's ground round Manufactures, the National Cash Register and Missouri buildings, as one spot surface for scripts/terrain_cuts.py.
City datum, in the building's placement frame (x along the long side, south-east +; z south-west +; the walls at z -119 and 119).

The 1902 survey is the pre-fair ground: it reads 3-5 ft under the June 1905 Sanborn here (circled 87 at the west corner, 88 on Lewis and Clark
Avenue, 85 off the north corner, 78 by the Mining Building). The photos agree with the Sanborn: JWpic-000129 and UO b228 00126 show the south-west
and south-east doors (sill 2.3 ft) flush with the ground and the north-east ones (4.5 ft) up steps, so the ground rises about 2 ft toward the avenue;
000129's camera stood 9 ft below the building 200 ft to the east. UO b216 00597 and 00905 (cameras 7-8 ft over the Cash Register's foot) put
the avenue about 2 ft over it, and 00597 the Missouri Building's near corner within half a foot of it."""
import math

GRADE = 85.3        # the north-east wall's foot = model Y 0
NCR, MISSOURI = 85.8, 86.0
SPOTS = ([(x, -120, 85.35) for x in (-100, -50, 0, 50, 100, 150, 214)] + [(x, -148, 84.7) for x in (-60, 0, 60, 120, 190)] + [(-117, -165, 85.0)]
         + [(218, -110, 85.4), (218, -50, 86.1), (218, 0, 86.7), (218, 60, 87.3), (218, 118, 87.5)]
         + [(210, 122, 87.5), (130, 122, 87.4), (60, 122, 87.4), (-10, 134, 87.4), (-60, 122, 87.3), (-130, 122, 87.0), (-190, 122, 86.6), (-212, 118, 86.4)]
         + [(-200, 90, 86.5), (-175, 36, 86.7), (-150, -20, 86.4), (-125, -72, 85.9), (-107, -114, 85.45)]
         + [(x, z, 85.6) for x in (-90, 0, 90, 170) for z in (-70, 0, 70)]                                                                # under the floor
         + [(250, -60, 85.6), (250, 20, 86.8), (255, 100, 87.6), (262, 150, 87.9), (260, 191, 88.0), (286, 165, 87.5), (283, 105, 87.1), (288, 200, 87.6)]      # the avenue
         + [(x, z, NCR + .1) for x, z in ((304, 172), (304, 192), (322, 211), (360, 211), (376, 183), (376, 163), (340, 161))]
         + [(x, z, MISSOURI + .1) for x, z in ((299, 105), (304, 121), (306, 90), (320, 67), (360, 67), (403, 70), (405, 128), (393, 140), (350, 145), (321, 145), (350, 100))])
RING = [(-240, 160), (-240, 66), (-222, 58), (-199, -8), (-160, -90), (-150, -172), (-125, -196), (-66, -205), (30, -205), (130, -200), (235, -170), (288, -60), (296, 20), (312, 52),
        (412, 56), (416, 146), (386, 158), (386, 212), (364, 222), (318, 222), (296, 262), (281, 250), (241, 182), (170, 169), (-10, 168), (-170, 172)]


def placement(pl):
    t = math.radians(pl['rotation_ccw_deg']); c, s = math.cos(t), math.sin(t)
    w = lambda x, z: [round(pl['origin_e'] + c * x + s * z, 2), round(pl['origin_n'] + s * x - c * z, 2)]      # noqa: E731
    ring = [w(*p) for p in RING]
    return {'spot_surfaces_2913': [{'ring': ring, 'spots': [[*w(x, z), h] for x, z, h in SPOTS], 'pins': [ring + ring[:1]], 'feather_ft': 12.0, 'grade_order': 3}]}

"""Columbia Court's ground: one gently sloping plane, not a level. City datum ft, in the gardens' frame (plan.py: x northeast, z southeast).

Solved 2026-12-22 from four photos together (UO PH037 Z01503, b228 00072, Z01530, b225 00870), the Sanborn's spot heights
(87 at the gardens' lake end, 92 and 94 on the boulevard, 88 at the Agricultural Building's east corner) and the
steps counted in the photos: 8 risers at the Foreign Palace's portal (b225 00794), 5 at its southeast loggia
(JWpic-000128), about 7 ft at its northwest one (b225 00912). Leaving out any one photo moves the court by under 0.5 ft.
"""
import math

import plan

LEVEL = 88.0                    # at the fountain
SX, SZ = -0.010, 0.0055         # ft per ft: rises toward the Foreign Palace and toward the boulevard


def ground(x, z):
    return LEVEL + SX * x + SZ * z


def plane_2913():
    """[e0, n0, rise per ft east, rise per ft north] for terrain_cuts.py"""
    c, s = math.cos(math.radians(plan.ROT)), math.sin(math.radians(plan.ROT))
    return [plan.ORIGIN[0], plan.ORIGIN[1], round(SX * c + SZ * s, 6), round(SX * s - SZ * c, 6)]

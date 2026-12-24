"""The Exposition's Emergency Hospital (feature 191, ground plan no. 156) and the open rustic shelter beside it (192).
June 1905 Sanborn, sheet 2. Feet: x east from the front (east) wall, z south from the north end, y up from the city datum minus GRADE."""
import math
O = (7635676.45, 689485.9); ROT = 3.66            # north end of the front wall; +x is east turned 3.66 deg north
L, W = 62.6, 29.86                                # front length, depth
PZ, PX = (25.2, 40.0), 8.7                        # portico, along and out
GRADE = 75.0
_c, _s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
def to_world(x, z): return (O[0] + x * _c + z * _s, O[1] + x * _s - z * _c)
def to_plan(e, n):
    a, b = e - O[0], n - O[1]; return (a * _c + b * _s, a * _s - b * _c)
SHELTER = [to_plan(*p) for p in ((7635654.2, 689409.1), (7635663.1, 689414.1), (7635669.4, 689403.7), (7635660.8, 689398.4))]

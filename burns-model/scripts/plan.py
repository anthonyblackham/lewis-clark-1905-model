"""Burns Cottage (feature 299). June 1905 Sanborn, sheet 2. Feet: x from the east (chimney) gable westward along the front, z toward the front (north), y up from the ground at the door."""
import math
O = (7635447.54, 689755.91); ROT = 196.86; GRADE = 34.8
_c, _s = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))
def to_world(x, z): return (O[0] + x * _c + z * _s, O[1] + x * _s - z * _c)
def to_plan(e, n):
    a, b = e - O[0], n - O[1]; return (a * _c + b * _s, a * _s - b * _c)
OUT = [to_plan(*p) for p in ((7635447.54, 689755.91), (7635400.04, 689741.52), (7635380.48, 689730.48), (7635385.81, 689715.87), (7635406.66, 689726.62), (7635452.67, 689740.52))]

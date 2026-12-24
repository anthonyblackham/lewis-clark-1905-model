"""Plan of the Idaho Building (expo feature 92; ground plan no. 19): the June 1905 Sanborn, sheet 1 ('Idaho State Building').

Frame (u, v) ft: u along the front toward the north (the lake), v toward the back (east); v = 0 is the front of the two-storey
centre block and of the porches, u = 0 the south end wall. Model: x = u, y up, z = v. Seen from the front, +u is on the LEFT.
"""
import math

W, D = 102.5, 93.5                     # the hall's length and the depth, porch front to back wall
CB0, CB1 = 25.9, 77.8                  # the centre block between the two porches
RD = 11.1                              # the porches' depth
HV = 31.8                              # the line between the front rooms and the exhibit hall
PLAT = 28.0                            # the front platform ("Brick Platf'm")
ANNEX = (82.0, 101.5, 109.0)           # one-storey room behind: u0, u1, back
ENTRY = (57.5, 69.5, 5.7)              # the end doors' hoods: v0, v1, projection
O = (7636889.31, 690703.25)
_b = math.radians(336.19)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])

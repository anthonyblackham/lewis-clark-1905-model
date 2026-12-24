"""Plan of the New York Building (expo feature 98; ground plan no. 17): the June 1905 Sanborn, sheet 1 ('New York State Building').

Frame (u, v) ft: u along the front toward the north (the lake), v toward the back (east); v = 0 is the west front, u = 0 the
south end wall. Model: x = u, y up, z = v. Seen from the front, +u is on the LEFT.
"""
import math

W, D = 72.5, 36.6                      # the two-storey block
TV, T0, T1 = -10.9, 28.3, 110.8        # the front terrace's outer wall, from the front steps to the north-west corner
TE = 47.2                              # the terrace's east wall (the kitchen side)
STEP = (17.5, 28.3)                    # the front steps, down toward the south, v TV..-1
O = (7636855.06, 690489.54)
_b = math.radians(327.99)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])

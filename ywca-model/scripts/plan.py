"""Plan of the Y.W.C.A. Building (expo feature 80, ground plan no. 153) from the June 1905 Sanborn, sheet 1.

Frame (u, v) ft: u along the front (the side with three gables, facing west) toward the north, v toward the back (east); (0, 0) = the
two-storey block's south-west corner. Model: x = u, y up from the porch floor, z = v. Seen from the front, +u is on the LEFT.
"""
import math

W, D = 62.0, 31.7                        # the two-storey block
PO = 11.2                                # the porch floor's edge out from the block (W, S and N)
KIT = [(D, 9.6, 53.5), (D + 8.4, 9.6, 33.0), (D + 14.2, 9.6, 33.0)]     # the one-storey kitchen behind (approximate)
O = (7636988.5, 690389.6)
_b = math.radians(351.8)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])

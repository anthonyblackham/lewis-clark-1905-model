"""Plan of the Dancing Pavilion (expo feature 78) from the June 1905 Sanborn, sheet 1. Frame (u, v) ft: u along the west wall toward the
north, v into the building (east); (0, 0) = the south-west corner. Model: x = u, y up from the floor, z = v. Seen from the west, +u is on the LEFT."""
import math
O = (7636965.6, 690466.9)
_n = (7636954.8, 690547.1)                                    # the north-west corner
L0 = math.hypot(_n[0] - O[0], _n[1] - O[1]); EU = ((_n[0] - O[0]) / L0, (_n[1] - O[1]) / L0); EV = (EU[1], -EU[0])
W, L, CR, CL = 80.9, 137.8, 20.8, 40.2     # north side, length, the check room's width and length (it fills the south-west corner)

def to_world(u, v): return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y): dx, dy = x - O[0], y - O[1]; return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])

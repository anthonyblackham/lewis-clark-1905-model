"""Plan of the Majestic Range exhibit (expo feature 79) from the June 1905 Sanborn, sheet 1. Frame (u, v) ft: u along the west wall toward the
north, v into the building (east); (0, 0) = the south-west corner. Model: x = u, y up from the floor, z = v. Seen from the west, +u is on the LEFT."""
import math
O = (7637076.7, 690402.3)
_n = (7637067.0, 690472.2)                                    # the north-west corner
L0 = math.hypot(_n[0] - O[0], _n[1] - O[1]); EU = ((_n[0] - O[0]) / L0, (_n[1] - O[1]) / L0); EV = (EU[1], -EU[0])
W, D = 70.6, 39.9                          # along the west wall, front to back

def to_world(u, v): return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y): dx, dy = x - O[0], y - O[1]; return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])

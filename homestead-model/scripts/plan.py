"""Plan of the Lincoln Homestead (expo feature 93, the Illinois commission's copy of Lincoln's Springfield house) from the June 1905
Sanborn, sheet 1, and the frame shared with the Maine State Building, which is NOT on the Sanborn and is placed by scripts/camera_match.py.

Frame (u, v) ft: u along the homestead's front toward the north, v toward the back (east); u = 0 the south end, v = 0 the west front.
Model: x = u, y up, z = v. Seen from the front, +u is on the LEFT. Maine has its own frame of the same kind (its front, its south end),
turned by MA and set at MX, MY, MZ.
"""
import math

W, V1, V2 = 41.1, 21.8, 45.8            # the front block's length and depth; the ell's back wall
UE = 39.2                               # the ell's north wall (set back a little on the Sanborn)
PO = (0.0, 9.0)                         # the one-storey south porch beside the ell: u0, u1
O = (7636942.05, 690623.67)
_b = math.atan2(7636936.27 - O[0], 690664.34 - O[1])
AZ = math.degrees(_b) % 360
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


def maine(p, d):
    """Maine-frame (u, y, v) -> homestead frame."""
    a = math.radians(d['MA']); c, s = math.cos(a), math.sin(a); u, y, v = p
    return (d['MX'] + u * c - v * s, d['MY'] + y, d['MZ'] + u * s + v * c)

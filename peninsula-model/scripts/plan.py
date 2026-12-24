"""Sanborn plans in local frames (ft). Station: u from the N corner along the land front (SE), v into the building (SW).
Restaurant: u from the NE corner west along the long front, v south. y = above each floor's ground."""
import math
ST0 = (7634639.4, 692200.6); ST1 = (7634671.6, 692139.1)          # f360 land front, N corner -> E corner
RS0 = (7634964.4, 692144.8); RS1 = (7634863.4, 692139.9)          # f351 north side, NE -> NW corner
ST_L, ST_D, ST_W2 = 69.4, 38.0, 22.5                               # front, depth, two-storey block's front
RS_L, RS_D = 101.1, 67.4; ROOM = (12.5, 16.2, 101.1, 55.0)         # veranda roof line on posts; room u0, v0, u1, v1 (west end flush)


def frame(a, b):
    l = math.hypot(b[0] - a[0], b[1] - a[1]); c, s = (b[0] - a[0]) / l, (b[1] - a[1]) / l
    side = 1 if a is ST0 else -1                                   # v is to the right of u for the station, to the left for the restaurant
    r = (s * side, -c * side)
    return lambda u, v: (a[0] + c * u + r[0] * v, a[1] + s * u + r[1] * v)


st, rs = frame(ST0, ST1), frame(RS0, RS1)

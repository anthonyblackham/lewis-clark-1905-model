"""Plan of the Utah Building (expo feature 91; ground plan no. 21): the June 1905 Sanborn, sheet 1 ('Utah State Building',
plastered, 2 storeys, a "1=2" porch along the front, one-storey rooms behind, and the Concentrating Mill joined on).

The Sanborn draws the front 91.2 ft long; the Utah commissioners' report (MCL JWpic-001192, p. 5) calls the main floor
"55 by 95 feet". The photos fix the proportions but not the size: at 95 ft the people on the porch (scripts/people.py)
come out about 6.1 ft tall on average, women included; at the Sanborn's 91.2 ft they come out about 5.9. The Sanborn's
size is used.

Frame (u, v) ft: u along the front toward the north (the lake), v toward the back; v = 0 is the line of the columns'
centres, u = 0 the south wall. Model: x = u, y up, z = v. Seen from the front, +u is on the viewer's LEFT.
"""
import math

W = 91.2
_b = math.radians(337.08)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))
_mid = ((7636826.71 + 7636791.17) / 2, (690841.40 + 690925.30) / 2)      # the middle of the Sanborn's porch front
O = (_mid[0] - EU[0] * W / 2, _mid[1] - EU[1] * W / 2)


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])


if __name__ == '__main__':
    import sys
    sys.path.insert(0, __file__.rsplit('utah-model', 1)[0] + 'building-kit')
    import place
    _, _, san = place.sanborn(91)
    print('Sanborn corners in plan:', [tuple(round(c, 1) for c in to_plan(*p)) for p in san.exterior.coords[:-1]])

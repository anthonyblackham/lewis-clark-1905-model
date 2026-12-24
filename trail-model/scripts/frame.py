"""The Trail's frame. Feet. u along the street toward the
SOUTH (bearing 168.73, parallel to the Bridge of Nations), v toward the WEST; u 0, v 0 = the roast beef stand's NE corner on the street's west
building line. y is the Sanborn's datum (lake 18, Trail deck 30), so y is an elevation, not a height above a floor.
Model axes: x = u, y up, z = v."""
import math
O = (7635496.5, 690534.0)
_b = math.radians(168.73)
EU = (math.sin(_b), math.cos(_b))
EV = (math.sin(_b + math.pi / 2), math.cos(_b + math.pi / 2))


def to_world(u, v):
    return (O[0] + u * EU[0] + v * EV[0], O[1] + u * EU[1] + v * EV[1])


def to_plan(x, y):
    dx, dy = x - O[0], y - O[1]
    return (dx * EU[0] + dy * EU[1], dx * EV[0] + dy * EV[1])

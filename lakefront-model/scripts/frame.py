"""The lakefront model's frame: the Sunken Gardens' axis (sunken-gardens-model/scripts/plan.py), so the Grand
Stairway runs along Z. X northeast (the Agricultural side), Z southeast up the stair toward the gardens, feet.
ORIGIN is the bandstand's centre on that axis (the Sanborn footprint, f140)."""
import math
GO = (7636755.06, 689910.55)       # the gardens' origin: the central fountain
ROT = 33.72
C, S = math.cos(math.radians(ROT)), math.sin(math.radians(ROT))


def g_world(x, z):                 # gardens frame -> EPSG:2913
    return GO[0] + x * C + z * S, GO[1] + x * S - z * C


def g_local(e, n):
    de, dn = e - GO[0], n - GO[1]
    return de * C + dn * S, de * S - dn * C


ZB = round(g_local(7636299.02, 690591.73)[1], 1)   # the bandstand's z in the gardens frame
ORIGIN = g_world(0.0, ZB)


def to_world(x, z):
    return g_world(x, z + ZB)


def to_local(e, n):
    x, z = g_local(e, n)
    return x, z - ZB


# The bandstand plaza is not level (2026-12-23): 21 at the lake (the Sanborn's circled 21 stands there) rising evenly to the stair's foot, 27.3.
# Measured from UO PH037 b225 00025: the west wall's deck edge at 22.1, 23.7, 24.0 and 25.1 (small-buildings-model/data/band_checks.py).
PLAZA_Z, PLAZA_Y = (-82.0, 0.0, 31.0, 109.3), (0.0, 3.8, 4.5, 6.3)
PLAZA_X = (56.0, 76.0)      # past here the deck falls back to 21, where the Esplanade's shore leg joins (assumed)


def plaza_level(x, z):
    """Height of the plaza's deck above 21 ft."""
    a = PLAZA_Z; k = next((i for i in range(1, len(a)) if z <= a[i]), len(a) - 1)
    t = min(1.0, max(0.0, (z - a[k - 1]) / (a[k] - a[k - 1])))
    return (PLAZA_Y[k - 1] + (PLAZA_Y[k] - PLAZA_Y[k - 1]) * t) * min(1.0, max(0.0, (PLAZA_X[1] - x) / (PLAZA_X[1] - PLAZA_X[0])))

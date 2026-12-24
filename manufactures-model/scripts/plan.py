"""Plan of the Manufactures, Liberal Arts and Varied Industries Building from the Official Catalogue floor plan
(n64, upright scan, 4344 x 2535), scaled so its width matches the June 1905 Sanborn (238.1 ft).

Frame (ft): X along the long sides, plan right (= south-east) positive, 0 at the middle of the plan's full length;
Z plan down (= south-west), 0 at the outer face of the plan-top (north-east) wall. Y up.
Plan top faces north-east, the angled end is the north edge, the long plan-bottom side faces south-west.
"""
import math

import numpy as np

TOP_PX, BOT_PX, RIGHT_PX = 226.0, 1940.0, 3896.0          # outer wall faces
ANG_MID = (1135.0, 1150.0)                                 # a point on the angled (north) end
ANG_TAN_PX = math.tan(math.radians(25.1)) * 1.0301        # in plan px (x scale differs)
ANG_TAN = ANG_TAN_PX                      # end is 25.1 deg off square (Sanborn bearings 81.6 / 326.5)
K = (BOT_PX - TOP_PX) / 238.1                               # px per ft across the building, 7.20
# along the building the scan reads 2.5% long against the Sanborn (top 323 / bottom 435 ft vs 315.2 / 421):
# a separate along-length scale from the mean of the two long sides
KX = K * ((323.4 + 435.0) / (315.2 + 421.0))
X0_PX = (ANG_MID[0] + (ANG_MID[1] - BOT_PX) * ANG_TAN + RIGHT_PX) / 2   # middle of the long (plan-bottom) side


def fx(px):
    return (px - X0_PX) / KX


def fz(py):
    return (py - TOP_PX) / K


DEPTH = fz(BOT_PX)                                          # 238.1
X_RIGHT = fx(RIGHT_PX)


def x_angled(z):
    """x of the angled north end's outer face at depth z."""
    py = TOP_PX + z * K
    return fx(ANG_MID[0] + (ANG_MID[1] - py) * ANG_TAN)


R_SQUARE, R_OBTUSE, R_ACUTE = 11.0, 8.0, 14.0               # corner radii read off the plan (ft)

# entrances (ft), from the plan
FRONT = dict(x0=fx(2008), x1=fx(2500), d1=(1967 - BOT_PX) / K,        # SW centre frontispiece, 68 ft, 4.2 ft out
             c0=fx(2162), c1=fx(2362), d2=(2008 - BOT_PX) / K,         # its centre porch, 28 ft, 9.4 ft out
             cols=[fx(2175), fx(2342)])
PORCHES = [(fx(2142), fx(2458)), (fx(3125), fx(3400))]                 # NE side: porches with stairs at both ends
PORCH_D = (TOP_PX - 150) / K                                           # 10.6 ft out


def fillet(poly, radii, seg=8):
    """Round each corner of a closed polygon (list of (x, z)) with the given radius."""
    out = []
    n = len(poly)
    for i in range(n):
        p0, p1, p2 = (np.array(poly[(i - 1) % n]), np.array(poly[i]), np.array(poly[(i + 1) % n]))
        r = radii[i]
        if r <= 0:
            out.append(tuple(p1)); continue
        a = p0 - p1; b = p2 - p1
        a /= np.linalg.norm(a); b /= np.linalg.norm(b)
        th = math.acos(np.clip(a @ b, -1, 1))
        t = r / math.tan(th / 2)
        s, e = p1 + a * t, p1 + b * t
        bis = (a + b) / np.linalg.norm(a + b)
        c = p1 + bis * (r / math.sin(th / 2))
        a0 = math.atan2(*(s - c)[::-1]); a1 = math.atan2(*(e - c)[::-1])
        d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(seg + 1):
            ang = a0 + d * k / seg
            out.append((c[0] + r * math.cos(ang), c[1] + r * math.sin(ang)))
    return out


def corners():
    """Sharp corners, clockwise in plan (x right, z down): NW (top of the angled end), NE... in plan terms."""
    return [(x_angled(0), 0.0), (X_RIGHT, 0.0), (X_RIGHT, DEPTH), (x_angled(DEPTH), DEPTH)]


def wall_outline(seg=8):
    return fillet(corners(), [R_OBTUSE, R_SQUARE, R_SQUARE, R_ACUTE], seg)


def ground_outline():
    """Walls plus the SW frontispiece and porch and the NE porches, for placing on the Sanborn."""
    w = wall_outline(4)
    f = FRONT
    D = DEPTH
    # insert the front projection into the bottom edge (bottom edge runs right -> left in this ordering)
    out = []
    for i, p in enumerate(w):
        out.append(p)
        q = w[(i + 1) % len(w)]
        if abs(p[1] - D) < 1e-6 and abs(q[1] - D) < 1e-6 and p[0] > f['x1'] and q[0] < f['x0']:
            out += [(f['x1'], D), (f['x1'], D + f['d1']), (f['c1'], D + f['d1']), (f['c1'], D + f['d2']),
                    (f['c0'], D + f['d2']), (f['c0'], D + f['d1']), (f['x0'], D + f['d1']), (f['x0'], D)]
    return out


if __name__ == '__main__':
    print(f'K {K:.3f} px/ft, depth {DEPTH:.1f}, x {x_angled(0):.1f}..{X_RIGHT:.1f} at top, {x_angled(DEPTH):.1f} at bottom')
    print('top length', round(X_RIGHT - x_angled(0), 1), 'bottom length', round(X_RIGHT - x_angled(DEPTH), 1))
    print('front', {k: (round(v, 1) if not isinstance(v, list) else [round(c, 1) for c in v]) for k, v in FRONT.items()})
    print('porches', [(round(a, 1), round(b, 1)) for a, b in PORCHES], round(PORCH_D, 1))

"""The road that crosses the Grand Stairway, from the two photographs that show it (2026-12-23): each road point seen in 00922 at a given x is
matched with the road's centre in 00025, which leaves one z and one level."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))  # noqa: E401,E702
import numpy as np; from scipy.optimize import least_squares; import stair_tri as T  # noqa: E401,E702
q = np.load(T.R / 'data/stair_tri3.npy')[:9]; s = T.s25
R25 = {'lake': [s(*p) for p in ((100, 357), (300, 360), (480, 362))], 'hill': [s(*p) for p in ((100, 440), (300, 432), (500, 415), (700, 405))]}
W922 = [(850, 484), (880, 487), (960, 493), (1040, 500), (1150, 515)]; E922 = [(230, 469), (330, 471), (450, 474), (580, 478)]      # its middle, west (right) and east (left)
def y25(k, x): a = np.array(R25[k]); return np.interp(x, a[:, 0], a[:, 1])      # noqa: E302,E704
def both(x):
    a = np.array(W922, float)
    def f(v): p = T.p25([(x, v[0] - 21, v[1])])[0]; r = T.p922(q, [(x, v[0] - 21, v[1])])[0]; return [p[1] - (y25('lake', p[0]) + y25('hill', p[0])) / 2, (r[1] - np.interp(r[0], a[:, 0], a[:, 1])) / 3]      # noqa: E306,E704
    o = least_squares(f, [50, 255]); return o.x.round(1), np.round(o.fun, 1)
if __name__ == '__main__':
    for x in (-25, -35, -45, -55, -65, -75, -85): print('west', x, *both(x))
    for uv in E922: print('east', uv, [(z, (lambda o: tuple(o.round(1)))(least_squares(lambda v: T.p922(q, [(v[0], v[1] - 21, z)])[0] - np.array(uv), [40, 54]).x)) for z in (262, 275, 290)])

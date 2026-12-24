"""Peninsula ground, city datum: a smooth surface through spot heights, falling to the lake at a bank.
Sanborn June 1905 sheet 2 inset: 24 by the restaurant, 30 in the court and on the bridge, landings 20 and 19, lake 18. The Government group already
stands at 27 in the fair (the 1902 ground there), so the court runs 27 -> 29.5 at the bridge rather than a flat 30."""
import numpy as np
from scipy.interpolate import RBFInterpolator
LAKE = 18.
SPOTS = np.array([(7634825, 692166, 24.), (7634640, 692160, 23.6), (7634672, 692139, 23.8), (7634605, 692184, 23.), (7634915, 692108, 24.6), (7634968, 692077, 24.6), (7634815, 692066, 23.6), (7634695, 692444, 25.2), (7634646, 692417, 24.8), (7634641, 692350, 24.6), (7634624, 692297, 23.8),
    (7634632, 692490, 25), (7634800, 692440, 26.4), (7634760, 692530, 26.6), (7634840, 692575, 27), (7634930, 692530, 27), (7634840, 692330, 25.6), (7634950, 692390, 26.6), (7634980, 692250, 26.4), (7635208, 692195, 29.6), (7635150, 692180, 28.6), (7635100, 692260, 28), (7635185, 692367, 29), (7635050, 692550, 27.4),
    (7634965, 692790, 27), (7635250, 692945, 27), (7635400, 692890, 27), (7635480, 692830, 27), (7635330, 692720, 27.6), (7635420, 692640, 27.6), (7635330, 692460, 27.6), (7635545, 692560, 26.5), (7634740, 692700, 26.6), (7634820, 692880, 27), (7634690, 692600, 26)], float)
_f = RBFInterpolator(SPOTS[:, :2], SPOTS[:, 2], kernel='thin_plate_spline', smoothing=30)


def surface(e, n):
    e, n = np.broadcast_arrays(np.asarray(e, float), np.asarray(n, float)); return _f(np.c_[e.ravel(), n.ravel()]).reshape(e.shape)

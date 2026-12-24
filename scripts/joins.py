"""Where the ground meets a deck flush (a landing, the end of a bridge): near the shared edge its height is drawn to the
deck's own level. Used by the peninsula model (its ground) and by build_walks.py (the lawns and walks as drawn)."""
import numpy as np

SIDE, BACK = 14.0, 5.0      # ft past the edge's ends, and behind it (under the deck), over which the level fades back to the ground


def meet(p, h, joins, lift=0.0):
    """h at (n, 2) points p, eased to each join's level: joins = [((a, b), level, reach), ...], ft; the land on the left, going from a to b."""
    h = np.array(h, float)
    for (a, b), level, reach in joins:
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); t = (b - a) / L; q = p - a
        s, d = q @ t, q @ np.array([-t[1], t[0]]); d = np.where(d > 0, d / reach, -d / BACK)
        x = np.clip(1 - np.hypot(d, np.maximum(np.maximum(-s, s - L), 0) / SIDE), 0, 1); w = x * x * (3 - 2 * x)
        h = np.where(w > 0, h + w * (level + lift - h), h)
    return h

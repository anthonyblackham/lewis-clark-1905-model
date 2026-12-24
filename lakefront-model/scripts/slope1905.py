"""The 1905 slope between Gray Boulevard and Lake View Terrace, one smooth surface (2026-12-24; before that, strips up the slope).

What the photographs show (A2004-002.781, UO 00922 / JWpic-000134, UO b225 00799, the author's lantern slide): even turf banks between walks that lie level across
their width. So the levels are held where something fixes them and the turf between is the smoothest surface through them:
- fixed: the walks (loop_road.py), the road over the stair (hillside.road_level), Gray Boulevard, the stair's landings and flights, the terrace edge;
- leaning on: the ground surveyed in 1902 west of the stair, the levels read off the slide east of it (EAST), and close beside the stair a level shelf out from
  each landing (00799; "stacked like a wedding cake", the author), whole to 40 ft and gone by 125.
Heights +-2-3 ft; past x -340 the 1902 survey, benched for the walks.
    S = Slope(); S(x, z) -> level (city datum); S.gx, S.gz, S.gy = Gray Boulevard; S.crest(x), S.top(x) = the terrace edge
"""
import numpy as np
from scipy.interpolate import RBFInterpolator, RegularGridInterpolator
import walks_870 as W8
import walks_draft as WD

# x, z, level: east of the stair, between the walks
EAST = [(50, 330, 60), (100, 335, 60), (166, 345, 60.5), (207, 370, 63.3), (350, 440, 72.4), (300, 440, 71), (100, 412, 67.5), (130, 415, 67.6), (207, 415, 67.4), (270, 420, 68.5), (372, 451, 74.5), (430, 400, 70), (430, 340, 63)]
STEP = 4.0
X0, X1, Z0, Z1 = -480.0, 468.0, 60.0, 560.0


def shelves(z, crest):
    """Beside the stair: a level shelf out from each landing, a short bank as steep as the flight beside it between them."""
    return np.where(z > 447, 71.2 + 14.3 * np.clip((z - 447) / (crest - 447), 0, 1), np.interp(z, [298.0, 321.0, 377.0, 398.0, 447.0], [55.4, 63.6, 64.3, 71.0, 71.2]))


def _ease(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


class Slope(W8.Slope):
    def __init__(self):
        super().__init__()
        import hillside
        import loop_road as LR
        from scipy.ndimage import gaussian_filter, gaussian_filter1d
        from shapely import contains_xy
        raw = WD.Ground(); self.X, self.Z = np.arange(X0, X1 + 1, STEP), np.arange(Z0, Z1 + 1, STEP); A, B = np.meshgrid(self.X, self.Z, indexing='ij'); xz = np.c_[A.ravel(), B.ravel()]
        g02 = gaussian_filter(np.array([raw(x, z) for x, z in xz]).reshape(A.shape), 2.5)
        cr, tp = np.array([self.crest(x) for x in self.X])[:, None], np.array([self.top(x) for x in self.X])[:, None]
        zg, yg = np.interp(self.X, self.gx, self.gz)[:, None], np.interp(self.X, self.gx, self.gy)[:, None]
        # what the turf leans on
        self.road = hillside.road_line(); rp = self.road[::4]; P = [(x, z, y) for x, z, y in EAST] + [(x, z, y) for (x, z), y in zip(rp, hillside.road_levels(rp)) if x > -60]
        for x in np.arange(-60, 481, 20.0): c = self.crest(x); P += [(x, float(np.interp(x, self.gx, self.gz)), float(np.interp(x, self.gx, self.gy))), (x, c, self.top(x)), (x, c + 40, self.top(x))]
        P = np.array(P); east = RBFInterpolator(P[:, :2] / 100, P[:, 2], kernel='thin_plate_spline', smoothing=.004)(xz / 100).reshape(A.shape)
        w = _ease((-A - 20) / 90); base = w * g02 + (1 - w) * east; lam = np.full(A.shape, .004); lam[A < -330] = .02
        near = _ease((125 - abs(A)) / 85); k = (B > 300) & (B < cr); base = np.where(k, near * shelves(B, cr) + (1 - near) * base, base); lam = np.where(k, lam + .08 * near ** 2, lam)
        fix = np.full(A.shape, np.nan)
        def hold(m, y): fix[m] = np.broadcast_to(y, A.shape)[m]      # noqa: E306
        # past the Foreign Palace's corner the terrace has no edge: the survey
        hold((B >= cr) & (A > -215), np.broadcast_to(tp, A.shape)); hold(abs(B - zg) <= 18, np.broadcast_to(yg, A.shape)); hold(B < zg - 18, yg + (B - zg) * .12)
        hold((A < X0 + 3) | (B > Z1 - 3) & (A < -200), g02)
        def along(c, half, y):      # noqa: E306  (cells on a walk take its level at the nearest station)
            from scipy.spatial import cKDTree
            d, i = cKDTree(c).query(xz); h = np.asarray(half)[i] if np.ndim(half) else half; m = (d <= h + 1.5).reshape(A.shape); hold(m, y[i].reshape(A.shape))
        f02 = RegularGridInterpolator((self.X, self.Z), base)
        def own(c, sig=9):      # noqa: E306  (the ground's own level along a walk, evened out)
            v = f02(np.clip(c, [X0, Z0], [X1, Z1])); return gaussian_filter1d(v, sig, mode='nearest')
        def ends(y, d, a=None, b=None):      # noqa: E306
            if a is not None: y = y + (a - y[0]) * _ease(1 - d / .35)
            return y if b is None else y + (b - y[-1]) * _ease((d - .65) / .35)
        L = LR.lines(); lev = {}; at = lambda n, x, z: float(lev[n][np.argmin(np.hypot(L[n][0][:, 0] - x, L[n][0][:, 1] - z))])      # noqa: E731
        road = hillside.road_levels(self.road); mix = _ease((-self.road[:, 0] - 120) / 90); road = road * (1 - mix) + own(self.road, 12) * mix
        self.road_y = gaussian_filter1d(road, 5, mode='nearest')
        on_road = lambda x, z: float(self.road_y[np.argmin(np.hypot(self.road[:, 0] - x, self.road[:, 1] - z))])      # noqa: E731
        for n in ('Virginia Avenue', *[n for n in L if n != 'Virginia Avenue']):
            c, d, lv = L[n]; y = own(c[:, :2])
            if n == 'S walk': y = ends(y, d, None, on_road(-404, 99)); y = np.where(d < .3, np.interp(d, *np.array([*lv, (.3, y[np.searchsorted(d, .3)])]).T), y); y = gaussian_filter1d(y, 4, mode='nearest')
            elif lv: y = gaussian_filter1d(np.interp(d, *np.array(lv).T), 3, mode='nearest'); y = ends(y, d, None, at('to the terrace, west', -209, 474)) if n == 'bank walk, west' else y
            elif n == 'fork': y = ends(y, d, on_road(-112, 239), at('S walk', -286, 260))
            elif n == 'to the avenue, lower': y = ends(y, d, at('S walk', -322, 236), at('Virginia Avenue', -412, 277))
            elif n == 'to the avenue, middle': y = ends(y, d, at('S walk', -290, 257), at('Virginia Avenue', -394, 401))
            elif n == 'to the avenue, upper': y = ends(y, d, at('to the avenue, middle', -334, 366), at('Virginia Avenue', -330, 476)); y = .3 * y + .7 * np.linspace(y[0], y[-1], len(y))      # an even climb
            elif n == 'loop round the statue': y = ends(y, d, at('to the avenue, upper', -320, 408), at('Virginia Avenue', -330, 479))
            if n == 'to the road, east': y = ends(y, d, None, on_road(251, 364))
            elif n == 'to the New York Building': y = ends(y, d, on_road(388, 459), 70.5)      # newyork-model's lawn at the south steps
            lev[n] = y
        self.levels = {n: (L[n][0], lev[n]) for n in L}
        along(self.road, hillside.ROAD_W / 2, self.road_y)
        for n in L: along(L[n][0][:, :2], L[n][0][:, 2], lev[n])
        hold((B >= cr) & (A > 230), np.broadcast_to(tp, A.shape))      # the walks meet the terrace at its own level
        import stairway as ST
        pr = np.array([(p[0], p[1]) for p in ST.stair_profile()]); hold((abs(A) <= 16) & (B > 222) & (B < 477), np.interp(B, pr[:, 0], pr[:, 1]))
        self.G = self._membrane(fix, base, lam); self.f = RegularGridInterpolator((self.X, self.Z), self.G)

    @staticmethod
    def _membrane(fix, base, lam):
        """The smoothest surface (least bending, a little tension) through the fixed cells, leaning on base by lam."""
        import scipy.sparse as sp
        from scipy.sparse.linalg import spsolve
        n, m = fix.shape; D = lambda k: sp.diags([1., -2., 1.], [0, 1, 2], shape=(k - 2, k)); G = lambda k: sp.diags([-1., 1.], [0, 1], shape=(k - 1, k)); I = sp.identity      # noqa: E731,E741
        xx, zz, xz = sp.kron(D(n), I(m)), sp.kron(I(n), D(m)), sp.kron(G(n), G(m)); gx, gz = sp.kron(G(n), I(m)), sp.kron(I(n), G(m))
        K = (xx.T @ xx + zz.T @ zz + 2 * xz.T @ xz + .06 * (gx.T @ gx + gz.T @ gz) + sp.diags(lam.ravel())).tocsr(); b = lam.ravel() * base.ravel()
        h = np.isfinite(fix.ravel()); y = np.where(h, np.nan_to_num(fix.ravel()), 0.); r = b - K @ y; u = ~h; y[u] = spsolve(K[u][:, u].tocsc(), r[u]); return y.reshape(n, m)

    def top(self, x):
        """The edge's level. East of Clark 86 to 87, the building's own ground (UO 00460 from below, LoC 2022653980)."""
        t = super().top(x); return t if x <= 130 else float(np.interp(x, [130, 160, 300, 340, 410, 455], [t if x < 160 else 86., 86., 86.4, 86.9, 86.9, t if x > 410 else 83.]))

    @staticmethod
    def crest(x):
        """The terrace edge: the balustrade's arc from the stair's head to the statue (b225 00912; stairway.rail_line), then straight on
        their line (A2004-002.781, AP/16793; the ground plan draws the edge ~35 ft lower)."""
        a = min(abs(x), 124.0)
        return 478.0 if a <= 17 else 477.0 + 145.0 - float(np.sqrt(145.0 ** 2 - (a - 17.0) ** 2))

    def __call__(self, x, z):
        zg = float(np.interp(x, self.gx, self.gz))
        if z <= zg: return float(np.interp(x, self.gx, self.gy)) + (z - zg) * 0.12
        return float(self.f((np.clip(x, X0, X1), np.clip(z, Z0, Z1))))

    def surface(self, sink=.3):
        """placement 'grid_surfaces_2913' (terrain_cuts): the slope as a grid of levels in the model frame, and the ground it covers."""
        import frame as F
        zg = lambda x: float(np.interp(x, self.gx, self.gz)); o = np.array(F.to_world(X0, Z0)); u, v = (np.array(F.to_world(X0 + 1, Z0)) - o, np.array(F.to_world(X0, Z0 + 1)) - o)      # noqa: E731
        R = [(x, zg(x)) for x in np.arange(-452, 461, 12.0)] + [(460, 535), (432, 556), (140, 556), (125, 535), (-214, 535), (-246, 527), (-292, 512), (-330, 497), (-368, 472), (-404, 442), (-430, 404), (-448, 350), (-455, 290), (-462, 230)]
        return {'ring': [[round(float(c), 2) for c in F.to_world(*q)] for q in R], 'origin': o.round(3).tolist(), 'x_axis': u.round(8).tolist(), 'z_axis': v.round(8).tolist(), 'step_ft': STEP, 'feather_ft': 14,
                'levels': (self.G - sink).round(2).tolist(), 'what': 'the slope between Gray Boulevard and the terrace, benched for its walks (slope1905.py)'}


_S = None


def slope():
    global _S
    if _S is None: _S = Slope()
    return _S

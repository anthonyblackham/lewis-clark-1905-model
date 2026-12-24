"""Figures for the fair's statuary: limbs and bodies as round cones and ellipsoids melted together (smooth minimum of
distance fields) and skinned with surface nets, so a statue is one closed, smooth surface instead of a stack of boxes.

    S = Sculpt(); man(S, ...); horse(S, ...); S.skin(.1).put(mesh, 'statue', at=(x, y, z), scale=1.6, turn=90)

Working frame of a figure: feet at life size, Y up. A man faces +Z with his own left hand at +X; a horse faces +X.
turn = degrees about Y taking +Z toward +X (a man's facing; for a horse add it to +X toward -Z).
"""
import math
import numpy as np

R3 = lambda deg, ax='y': (lambda c, s: {'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]), 'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[ax])(math.cos(math.radians(deg)), math.sin(math.radians(deg)))      # noqa: E731


class Sculpt:
    def __init__(self): self.p = []; self.M = np.eye(3); self.t = np.zeros(3); self.s = 1.
    def at(self, t=(0, 0, 0), M=None, s=1.): self.t = np.asarray(t, float); self.M = np.eye(3) if M is None else np.asarray(M, float); self.s = s; return self      # noqa: E301
    def _w(self, a): return self.M @ (np.asarray(a, float) * self.s) + self.t      # noqa: E301

    def cap(self, a, b, ra, rb=None, k=.12, flat=None, hem=None):
        """round cone a -> b; flat = (axis vector, factor): squashed along that axis (cloth, blades); hem = cut off flat below this local height"""
        rb = ra if rb is None else rb; a, b = self._w(a), self._w(b); ra, rb = ra * self.s, rb * self.s; F = None; U = self.M @ np.array([0, 1., 0]); H = None if hem is None else self._w((0, hem, 0)) @ U
        if flat is not None:
            n = self.M @ np.asarray(flat[0], float); n /= np.linalg.norm(n); F = (n, 1 / flat[1])
        def f(P):      # noqa: E306
            q = P - a; d = b - a; t = np.clip(q @ d / max(d @ d, 1e-9), 0, 1); e = q - t[..., None] * d
            if F is not None: e = e + (e @ F[0])[..., None] * F[0] * (F[1] - 1)
            v = np.linalg.norm(e, axis=-1) - (ra + (rb - ra) * t); v = v if F is None else v / F[1] ** .5; return v if H is None else np.maximum(v, H - P @ U)
        r = max(ra, rb); self.p.append((f, np.minimum(a, b) - r, np.maximum(a, b) + r, k * self.s)); return self

    def chain(self, pts, rs, k=.12, **kw):
        for a, b, x, y in zip(pts, pts[1:], rs, rs[1:]): self.cap(a, b, x, y, k, **kw)
        return self

    def ell(self, c, r, turn=0, tilt=0, roll=0, k=.15):
        c = self._w(c); r = np.asarray(r, float) * self.s; Q = self.M @ R3(turn) @ R3(tilt, 'z') @ R3(roll, 'x')
        def f(P): q = (P - c) @ Q; a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / r ** 2, axis=-1); return a * (a - 1) / np.maximum(b, 1e-9)      # noqa: E704,E306
        m = np.abs(Q) @ r; self.p.append((f, c - m, c + m, k * self.s)); return self

    def box(self, c, h, turn=0, tilt=0, roll=0, r=.03, k=.05):
        c = self._w(c); h = np.asarray(h, float) * self.s; Q = self.M @ R3(turn) @ R3(tilt, 'z') @ R3(roll, 'x'); r *= self.s
        def f(P): q = np.abs((P - c) @ Q) - h + r; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r      # noqa: E704,E306
        m = np.abs(Q) @ h; self.p.append((f, c - m, c + m, k * self.s)); return self

    def rock(self, c, r, seed=1, rough=.12, n=14, k=.25):
        """a lumpy mound: an ellipsoid with random bosses, flat underside left to the pedestal"""
        g = np.random.default_rng(seed); self.ell(c, r, k=k); c, r = np.asarray(c, float), np.asarray(r, float)
        for _ in range(n): d = g.normal(size=3); d[1] = abs(d[1]) * .7; d /= np.linalg.norm(d); self.ell(c + d * r * .82, r * g.uniform(.16, .34, 3) + rough, turn=g.uniform(0, 180), k=k * .5)
        return self

    def skin(self, h, floor=None):
        lo = np.min([p[1] for p in self.p], 0) - 3 * h; hi = np.max([p[2] for p in self.p], 0) + 3 * h; n = np.ceil((hi - lo) / h).astype(int) + 1; ax = [lo[i] + h * np.arange(n[i]) for i in range(3)]; D = np.full(n, 9.)
        for f, a, b, k in self.p:
            i0 = np.maximum(((a - k - 3 * h - lo) / h).astype(int), 0); i1 = np.minimum(((b + k + 3 * h - lo) / h).astype(int) + 2, n); s = tuple(slice(x, y) for x, y in zip(i0, i1)); G = np.stack(np.meshgrid(*[ax[i][s[i]] for i in range(3)], indexing='ij'), -1)
            v = f(G); d = D[s]; k = max(k, 1e-6); u = np.maximum(k - np.abs(d - v), 0) / k; D[s] = np.minimum(d, v) - u * u * k * .25
        if floor is not None: D = np.maximum(D, (floor - ax[1])[None, :, None])
        I = D < 0; c = np.zeros(np.array(I.shape) - 1, int); O = [(i, j, l) for i in (0, 1) for j in (0, 1) for l in (0, 1)]; sl = lambda o: tuple(slice(x, x + m - 1) for x, m in zip(o, I.shape))      # noqa: E731,E741
        for o in O: c += I[sl(o)]
        C = np.argwhere((c > 0) & (c < 8)); idx = np.full(c.shape, -1); idx[tuple(C.T)] = np.arange(len(C)); A = np.zeros((len(C), 3)); W = np.zeros(len(C))
        for a in O:
            for d in range(3):
                if a[d]: continue
                b = list(a); b[d] = 1; va = D[tuple((C + a).T)]; vb = D[tuple((C + b).T)]; m = (va < 0) != (vb < 0); t = np.where(m, va / np.where(m, va - vb, 1), 0); e = np.array(a) + t[:, None] * (np.array(b) - a); A[m] += e[m]; W += m
        V = C + A / W[:, None]; F = []
        for d in range(3):
            e1, e2 = [(1, 2), (2, 0), (0, 1)][d]; s0 = [slice(None)] * 3; s1 = list(s0); s0[d] = slice(0, -1); s1[d] = slice(1, None); X = I[tuple(s0)] != I[tuple(s1)]; E = np.argwhere(X); E = E[(E[:, e1] > 0) & (E[:, e2] > 0) & (E[:, e1] < c.shape[e1]) & (E[:, e2] < c.shape[e2])]; ins = I[tuple(E.T)]
            def g(a, b): q = E.copy(); q[:, e1] -= a; q[:, e2] -= b; return idx[tuple(q.T)]      # noqa: E704,E306
            q = np.stack([g(1, 1), g(0, 1), g(0, 0), g(1, 0)], 1); q[~ins] = q[~ins][:, ::-1]; F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
        F = np.concatenate(F); F = F[(F >= 0).all(1)]; g = np.stack(np.gradient(D), -1); i = np.clip(np.floor(V).astype(int), 0, n - 2); fr = V - i; N = np.zeros_like(V)
        for o in O: w = np.prod(np.where(np.array(o), fr, 1 - fr), 1); N += w[:, None] * g[tuple((i + o).T)]
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); return Skin(lo + V * h, N, F)


class Skin:
    def __init__(self, V, N, F): self.V, self.N, self.F = V, N, F
    def put(self, m, mat, at=(0, 0, 0), scale=1., turn=0., mirror=False):      # noqa: E301
        """mirror flips left and right along Z before turning"""
        Q = R3(turn) @ np.diag([1, 1, -1. if mirror else 1.]); m.add(mat, self.V @ Q.T * scale + np.asarray(at, float), self.N @ Q.T, (self.F[:, ::-1] if mirror else self.F).ravel()); return len(self.F)


# ------------------------------------------------------------------ figures
def man(S, k=.1, hat=None, robe=None, **j):
    """A standing man 6 ft tall unless joints say otherwise (his left = +x). Joints: pelvis chest neck head, and per side (l / r)
    sh el ha hip kn an toe. robe = (hem y, hem radius): a coat or skirt from the waist."""
    J = dict(pelvis=(0, 3.15, 0), chest=(0, 4.45, 0), neck=(0, 5.12, .02), head=(0, 5.55, .06), shl=(.68, 4.82, 0), shr=(-.68, 4.82, 0), ell=(.88, 3.85, 0), elr=(-.88, 3.85, 0), hal=(.88, 3.0, .25), har=(-.88, 3.0, .25),
             hipl=(.33, 3.0, 0), hipr=(-.33, 3.0, 0), knl=(.38, 1.65, .08), knr=(-.38, 1.65, .08), anl=(.4, .3, 0), anr=(-.4, .3, 0)); J.update(j); J = {a: np.array(b, float) for a, b in J.items()}
    S.ell(J['chest'], (.62, .62, .40), k=k); S.cap(J['pelvis'], J['chest'], .47, .5, .2); S.ell(J['pelvis'], (.52, .42, .42), k=k); S.cap(J['chest'] + (0, .4, 0), J['neck'], .24, .19, k); S.cap(J['neck'], J['head'], .18, .2, .06); f = J.get('face', np.array([0, 0, 1.])); f = f / np.linalg.norm(f)
    S.ell(J['head'], (.29, .40, .34), k=.05); S.cap(J['head'] + f * .3 + (0, .02, 0), J['head'] + f * .37 - (0, .08, 0), .05, .07, .04); S.cap(J['head'] + f * .15 - (0, .25, 0), J['head'] + f * .24 - (0, .28, 0), .13, .11, .06)
    for s in 'lr':
        S.cap(J['sh' + s] - (0, .04, 0), J['el' + s], .205, .165, .15); S.cap(J['el' + s], J['ha' + s], .18, .11, .05); S.ell(J['ha' + s], (.13, .15, .13), k=.05); S.cap(J['chest'] + (0, .3, 0), J['sh' + s], .3, .24, .15)
        S.cap(J['hip' + s], J['kn' + s], .33, .22, .1); S.cap(J['kn' + s], J['an' + s], .22, .14, .06); t = J.get('toe' + s, J['an' + s] + (0, -.17, .5)); S.cap(J['an' + s] - (0, .1, 0), t, .16, .13, .06)
    if robe: S.cap(J['pelvis'] + (0, .5, 0), (J['pelvis'][0], robe[0], J['pelvis'][2]), .46, robe[1], .06, hem=robe[0]); S.cap(J['pelvis'] + (0, .3, 0), J['chest'], .47, .52, .1)
    if hat == 'brim': S.ell(J['head'] + (0, .3, 0), (.64, .085, .6), k=.05); S.ell(J['head'] + (0, .45, 0), (.33, .27, .36), k=.05)
    return J


def horse(S, neck=((2.0, 4.65), (2.75, 5.6), (3.3, 6.3)), head=((3.35, 6.35), (4.65, 5.6)), fl=None, fr=None, hl=None, hr=None, tail=((-2.95, 4.5), (-3.3, 3.6), (-3.25, 2.0)), yaw=0., k=.2, saddle=False):
    """A horse about 5.3 ft at the withers facing +x, side view points (x, y); legs = 4 points hip/shoulder, knee/hock (+1), fetlock, hoof."""
    S.ell((1.55, 3.95, 0), (1.25, 1.2, .92), k=k); S.ell((0, 3.9, 0), (1.9, 1.08, .98), k=k); S.ell((-1.75, 4.15, 0), (1.3, 1.12, .98), k=k); S.cap((1.2, 4.95, 0), (-1.2, 4.95, 0), .3, .28, .3)
    y = lambda p, i, n: (p[0], p[1], math.sin(math.radians(yaw)) * 2.3 * i / n)      # noqa: E731
    N = [y(p, i, 3) for i, p in enumerate(neck)]; S.chain(N, (1.0, .68, .46)[:len(N)], k, flat=((0, 0, 1), .72)); S.chain([(a - .32, b + .42, c) for a, b, c in N], (.3, .3, .2), .15, flat=((0, 0, 1), .4))
    a, b = y(head[0], 2, 3), y(head[1], 3, 3); a, b = np.array(a), np.array(b); d = b - a; u = np.array([-d[1], d[0], 0]); u /= np.linalg.norm(u); u = u if u[1] > 0 or abs(u[1]) < .2 else -u
    S.cap(a, a + d * .5, .42, .33, .1, flat=((0, 0, 1), .75)); S.cap(a + d * .5, b, .33, .25, .1, flat=((0, 0, 1), .8)); S.ell(a + d * .22 - u * .2, (.36, .36, .22), k=.1)
    for z in (-.16, .16): S.cap(a + u * .3 + (0, 0, z) - d * .05, a + u * .78 + (0, 0, z * 1.3) - d * .02, .1, .03, .04)
    FL, HL = ((1.75, 3.4), (1.8, 1.75), (1.8, .55), (1.92, .12)), ((-1.95, 3.7), (-1.55, 2.75), (-2.4, 1.8), (-2.25, .55), (-2.12, .12))
    for z, L in ((.52, fl), (-.52, fr)): L = L or FL; S.chain([(p[0], p[1], z * (p[2] if len(p) > 2 else 1)) for p in L], (.52, .23, .17, .2), .1); S.cap((*L[-1], z)[:3] if len(L[-1]) == 2 else (L[-1][0], L[-1][1], z), (L[-1][0] + .05, L[-1][1] - .06, z), .23, .25, .05)
    for z, L in ((.52, hl), (-.52, hr)): L = L or HL; S.chain([(p[0], p[1], z) for p in L], (.72, .45, .23, .17, .2), .12); S.cap((L[-1][0], L[-1][1], z), (L[-1][0] + .05, L[-1][1] - .06, z), .23, .25, .05)
    if tail: S.chain([(p[0], p[1], 0) for p in tail], (.16, .27, .1), .1)
    if saddle: S.ell((.1, 4.75, 0), (.95, .42, .98), k=.05); S.cap((.75, 5.15, 0), (.85, 5.5, 0), .13, .13, .05); S.ell((-.75, 5.25, 0), (.2, .3, .55), k=.05); S.box((0, 4.0, 0), (.45, .75, 1.08), r=.1)

"""Held-out test: AM00165 (not used by band_joint.py) with the rebuilt bandstand's size left free (scale.py's picks). 1.0 = the model's size is right."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # noqa: E401
import math; import scale as S; F = S.F  # noqa: E401,E702
B = F.plaza_level(0, 0); r = 43 / 2 / math.cos(math.pi / 8); c = [(r * math.sin(math.radians(a)), r * math.cos(math.radians(a))) for a in (-67.5, -22.5, 22.5, 67.5)]
S.BS = [((0, 49.9, 0), S.BS[0][1])] + [((*[(x, 4.9, z)][0],), S.BS[1 + i][1]) for i, (x, z) in enumerate(c)] + [((x, 21.8, z), S.BS[5 + i][1]) for i, (x, z) in enumerate(c)]
S.FX = [(n, (x, z, 21 + F.plaza_level(x, z) if n in ('l1', 'l2', 'l3') else y), u) for n, (x, z, y), u in S.FX]
src = open(S.__file__).read(); body = src[src.index('def run('):src.index("if __name__")].replace("21+p[1]*s)", "21+%f+p[1]*s)" % B); ns = dict(vars(S)); exec(body, ns)  # the same solver, scaled about the bandstand's foot
pl = ['shL', 'shR', 'off', 'offL', 'offR', 'l1', 'l2', 'l3']; vp = ['vpW', 'vpE']; ns['run'](*{'d': (pl,), 'a': (pl + vp,), 'b': (pl + vp + ['pA', 'pB', 'pC', 'pD'],)}[sys.argv[1]])

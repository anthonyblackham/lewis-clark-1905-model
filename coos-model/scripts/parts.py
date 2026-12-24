"""Drawing helpers copied from oregon-model/scripts/build_oregon.py (face, Wall, rect, arched, lettering, dome)."""
from pathlib import Path
import math

import numpy as np

from mesh import newell  # noqa: E402



def face(m, mat, pts, out, two=False):
    pts = [tuple(map(float, p)) for p in pts]
    q = []
    for p in pts:                                   # drop repeated corners (a square hip's ridge is one point)
        if not q or max(abs(a - b) for a, b in zip(p, q[-1])) > 1e-6:
            q.append(p)
    if len(q) > 1 and max(abs(a - b) for a, b in zip(q[0], q[-1])) <= 1e-6:
        q.pop()
    if len(q) < 3:
        return
    pts = q
    if np.dot(newell(np.array(pts)), out) < 0:
        pts = pts[::-1]
    m.poly(mat, pts, two_sided=two)


class Wall:
    """A vertical wall face from a to b (plan x, z) with outward normal n."""
    def __init__(self, a, b, n):
        self.a = np.array(a, float); self.b = np.array(b, float)
        self.len = float(np.linalg.norm(self.b - self.a)); self.t = (self.b - self.a) / self.len
        self.n = np.array(n, float) / np.linalg.norm(n)

    def P(self, s, y, d=0.0):
        p = self.a + self.t * s + self.n * d
        return (p[0], y, p[1])

    def out3(self):
        return np.array([self.n[0], 0, self.n[1]])

    def panel(self, m, mat, sy, d=0.06):
        face(m, mat, [self.P(s, y, d) for s, y in sy], self.out3())

    def block(self, m, mat, s0, s1, y0, y1, d0, d1):
        c = np.array([self.P(s0, y0, d0), self.P(s1, y0, d0), self.P(s1, y0, d1), self.P(s0, y0, d1),
                      self.P(s0, y1, d0), self.P(s1, y1, d0), self.P(s1, y1, d1), self.P(s0, y1, d1)])
        ctr = c.mean(0)
        for f in [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
            q = c[list(f)]
            face(m, mat, q, q.mean(0) - ctr)


def rect(m, wall, sc, y0, y1, w, mat='glass', d=0.06):
    wall.panel(m, mat, [(sc - w / 2, y0), (sc + w / 2, y0), (sc + w / 2, y1), (sc - w / 2, y1)], d)


def arch_pts(sc, half, spring, n=12):
    return [(sc + half * math.cos(t), spring + half * math.sin(t)) for t in np.linspace(0, math.pi, n)]


def arched(m, wall, sc, sill, spring, w, mat='glass', d=0.06):
    h = w / 2
    wall.panel(m, mat, [(sc - h, sill), (sc + h, sill)] + arch_pts(sc, h, spring)[1:-1], d)



def dedupe(pts, tol=0.01):
    out = []
    for p in pts:
        if not out or abs(p[0] - out[-1][0]) > tol or abs(p[1] - out[-1][1]) > tol:
            out.append(p)
    if len(out) > 1 and abs(out[0][0] - out[-1][0]) <= tol and abs(out[0][1] - out[-1][1]) <= tol:
        out.pop()
    return out


_GLYPHS = {}


def lettering(m, wall, sc, y0, height, text='CALIFORNIA', mat='plinth', d=0.06, depth=0.25, cols=None):
    """Raised capitals on a wall: the text rasterised with a bold serif face, each pixel row merged into runs."""
    from PIL import Image, ImageDraw, ImageFont
    key = (text, 24)
    if key not in _GLYPHS:
        f = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / 'building-kit' / 'fonts' / 'STIXGeneralBol.ttf'), 24)
        l, t, r, b = f.getbbox(text)
        im = Image.new('L', (r - l + 2, b - t + 2), 0)
        ImageDraw.Draw(im).text((1 - l, 1 - t), text, font=f, fill=255)
        _GLYPHS[key] = np.array(im) > 110
    a = _GLYPHS[key]
    h, w = a.shape
    px = height / h
    s0 = sc - w * px / 2
    for r in range(h):
        row = a[r]; c = 0
        while c < w:
            if row[c]:
                e = c
                while e < w and row[e]:
                    e += 1
                y = y0 + (h - 1 - r) * px
                wall.block(m, mat, s0 + c * px, s0 + e * px, y, y + px, d, d + depth)
                c = e
            else:
                c += 1


def dome(m, mat, cx, cz, r, y0, top, n=16, rings=7):
    hgt = top - y0
    az = np.linspace(0, 2 * math.pi, n + 1)
    el = np.linspace(0, math.pi / 2, rings + 1)
    for i in range(n):
        for j in range(rings):
            q = []
            for a, e in ((az[i], el[j]), (az[i + 1], el[j]), (az[i + 1], el[j + 1]), (az[i], el[j + 1])):
                q.append((cx + r * math.cos(e) * math.cos(a), y0 + hgt * math.sin(e), cz + r * math.cos(e) * math.sin(a)))
            if j == rings - 1:
                q = q[:3]
            face(m, mat, q, np.mean(np.array(q), 0) - np.array([cx, y0, cz]))

"""Shared site furniture for the fair's models: things that recur across the grounds, drawn once here so every
model places the same one.

    from furniture import spray_lamp, cluster_lamp, FURNITURE_MATS
    MATS.update(FURNITURE_MATS)        # or give the model's own material names: spray_lamp(m, x, z, staff='trim')
    spray_lamp(m, x, z)                # base on y 0 at plan (x, z), in feet

    python building-kit/furniture.py   # writes building-kit/out/spray_lamp.glb (one lamp at the origin, metres)

The spray lamp standard: the fair's ornamental electric lamp post, seen round the Sunken Gardens (UO PH037
b216_Z01553 and its close-up crop, b228_Z01503) and elsewhere on the grounds. A big square staff pedestal with a
moulded cap; an acanthus base; a ringed column; a vase capital; 27 arms (painted light at fair time) rising as one stem
and peeling off in four rings like a flower, 3, 6, 12 and 6 from the top (the author's reading; 6, not 5, at the bottom: counted on three lamps at night), each socket carrying a frosted round globe over an Edison lamp (the
author's fair-time photo; the author recalls the order specified frosted globes). The March 1905 close-up shows the
same standard before painting and globing. Sizes are read from Z01553 against the urn pedestals beside it (about 3 ft): the
pedestal about 5 ft square and 4 ft high, the capital (a wide shallow saucer) at 14 ft, the top crown ~9 ft above
it, the 12-ring reaching ~5 ft out; each arm curls down to hang vertical at its socket; globes about 1 ft.
Refitted 2026-12-22 (author) to the night close-ups MCL JWpic-000136 and UW AWC2799 (both lamps): against the column from its foot to
the saucer's rim (9.95 ft here) the widest globes stand .42 out and the top ones .81 up in all three, and the bare arms of
Z01553 (March 1905) reach the same .42; the saucer is .31 of it wide, a globe .07.
"""
import math

FURNITURE_MATS = {
    'staff': ([0.93, 0.92, 0.88, 1], 0.9),     # white staff
    'lamp':  ([0.86, 0.86, 0.83, 1], 0.5),     # the arms and sockets: painted light at fair time (the author's bulb photo)
    'globe': ([0.98, 0.98, 0.96, 1], 0.35),    # frosted glass globes over Edison lamps (author: the order was for frosted)
}


def sphere(m, mat, c, r, seg=10, rings=6):
    """A low-poly UV sphere centred at c."""
    import numpy as np
    pos, nrm, idx = [], [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        for j in range(seg + 1):
            ph = 2 * math.pi * j / seg
            n = (math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph))
            nrm.append(n); pos.append((c[0] + r * n[0], c[1] + r * n[1], c[2] + r * n[2]))
    w = seg + 1
    for i in range(rings):
        for j in range(seg):
            a, b, d, e = i * w + j, i * w + j + 1, (i + 1) * w + j, (i + 1) * w + j + 1
            idx += [a, b, d, b, e, d]
    m.add(mat, np.array(pos), np.array(nrm), np.array(idx))


# The arms (the author's reading of the two-lamp photo): they rise together as one stem out of the saucer and peel off
# in four rings like a flower: 3 at the top, 6, then 12, then 6 at the bottom (27 globes). Each arm runs up the
# bundle to hp, then is one continuous arc (author: no kinks) of length L whose heading turns from straight up to
# `tip` degrees below level, the turn spread as t**p (p 1 = a true circular arc); the socket and globe carry on
# along that last heading (author: the top three point out nearly level). Fitted to the night photos: globe centres
# 1.7 / 3.35 / 4.2 / 3.1 ft out and 7.9 / 5.55 / 3.3 / 1.1 ft above the saucer's rim. off turns each ring so the rings interleave.
TIERS = [  # (n, hp, L, p, tip, off)
    (3, 6.12, 2.06, 3.0, 10, 0.0),
    (6, 1.73, 6.70, 3.0, 62, 0.5),
    (12, 0.2, 7.52, 2.17, 74, 0.25),
    (6, 0.2, 4.63, 1.55, 78, 0.1),
]


def _arm(hp, L, p, tip, base, n=18):
    """One arm's centreline (out, up), from the saucer up the bundle and round its arc; and its end heading."""
    u, v = 0.22, base + hp
    pts = [(0.22, base + 0.3), (0.22, base + hp * 0.5), (u, v)]
    cut = [(i / n) ** (1 / (0.5 + p / 2)) for i in range(n + 1)]      # shorter steps where the arm bends most, near its end
    for t0, t1 in zip(cut, cut[1:]):
        th = math.radians(90 - (90 + tip) * ((t0 + t1) / 2) ** p)
        u += L * (t1 - t0) * math.cos(th); v += L * (t1 - t0) * math.sin(th)
        pts.append((u, v))
    return pts


def tube(m, mat, pts, r, seg=8):
    """A round tube swept along a polyline with shared rings, so bends stay closed and smooth."""
    import numpy as np
    P = np.asarray(pts, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    a = np.array([1.0, 0, 0]) if abs(T[0][0]) < 0.9 else np.array([0, 1.0, 0])
    U = np.cross(T[0], a); U /= np.linalg.norm(U)
    pos, nrm = [], []
    for k in range(len(P)):
        U = U - T[k] * (U @ T[k]); U /= np.linalg.norm(U)          # parallel transport: no twist
        V = np.cross(T[k], U)
        for j in range(seg):
            c = math.cos(2 * math.pi * j / seg) * U + math.sin(2 * math.pi * j / seg) * V
            nrm.append(c); pos.append(P[k] + r * c)
    idx = []
    for k in range(len(P) - 1):
        for j in range(seg):
            a0, a1 = k * seg + j, k * seg + (j + 1) % seg
            b0, b1 = a0 + seg, a1 + seg
            idx += [a0, b1, b0, a0, a1, b1]
    m.add(mat, np.array(pos), np.array(nrm), np.array(idx))


def spray_lamp(m, x, z, y0=0.0, s=1.0, staff='staff', metal='lamp', glass='globe', globes=True, lod=0):
    """One spray lamp standard, its pedestal's foot at (x, y0, z); s scales it. lod=1 is the same lamp with fewer
    facets (about a third of the triangles), for long rows such as the Grand Stairway; lod=2 lighter still (the Bridge of Nations)."""
    n_arm, t_seg, c_seg = (18, 8, 1.0) if lod == 0 else (9, 5, 0.6) if lod == 1 else (5, 3, 0.6)
    def Y(v):
        return y0 + v * s

    def box(mat, hw, a, b):
        m.box(mat, x - hw * s, x + hw * s, Y(a), Y(b), z - hw * s, z + hw * s)

    def cyl(mat, a, b, r, seg=14):
        m.cyl(mat, (x, Y(a), z), (x, Y(b), z), r * s, seg=max(6, int(seg * c_seg)), cap=mat)

    box(staff, 2.7, 0.0, 0.5)                   # the pedestal: plinth, die, cap and a top step
    box(staff, 2.4, 0.5, 3.4)
    box(staff, 2.6, 3.4, 3.8)
    box(staff, 2.2, 3.8, 4.1)
    cyl(staff, 4.1, 4.7, 1.35, 16)              # the acanthus base
    cyl(staff, 4.7, 5.6, 1.15, 16)
    cyl(staff, 5.6, 6.2, 0.8)
    cyl(staff, 6.2, 12.6, 0.55)                 # the column, with three rings
    for yr in (7.4, 9.6, 11.6):
        cyl(staff, yr, yr + 0.25, 0.68)
    cyl(staff, 12.6, 13.0, 0.65)                # the capital: a wide shallow saucer (the author's two-lamp photo)
    cyl(staff, 13.0, 13.35, 0.9, 18)
    cyl(staff, 13.35, 13.75, 1.2, 20)
    cyl(staff, 13.75, 14.05, 1.55, 20)
    cyl(staff, 14.05, 14.35, 0.6, 16)           # its raised centre, where the arms gather
    base = 14.3
    for tier, (n, hp, L, p, tip, off) in enumerate(TIERS):
        for k in range(n):
            a = 2 * math.pi * (k + off) / n
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + u * ca * s, Y(v), z + u * sa * s) for u, v in _arm(hp, L, p, tip, base, n=n_arm)]
            ct, st = math.cos(math.radians(tip)), math.sin(math.radians(tip))
            d = (ct * ca * s, -st * s, ct * sa * s)                                 # the arm's heading at the tip
            P = lambda q: (pts[-1][0] + d[0] * q, pts[-1][1] + d[1] * q, pts[-1][2] + d[2] * q)
            tube(m, metal, pts + [P(0.12)], 0.07 * s, seg=t_seg)
            if lod < 2: m.cyl(metal, P(0.05), P(0.2), 0.09 * s, seg=t_seg, cap=None)            # the socket carries the arm on
            m.cyl(metal, P(0.2), P(0.44), 0.13 * s, seg=t_seg, cap=metal)
            if globes:                                                              # the frosted globe beyond it
                if lod == 0:
                    sphere(m, glass, P(0.42 + 0.34), 0.34 * s)
                else:
                    sphere(m, glass, P(0.42 + 0.34), 0.34 * s, seg=7 if lod == 1 else 6, rings=4 if lod == 1 else 3)


def cluster_lamp(m, x, z, y0=0.0, s=1.0, rot=0.0, metal='lamp', glass='globe', globes=True, lod=0):
    """The bollard cluster lamp of the bandstand plaza and the Esplanade (UO PH037 b216 00891 and the author's
    close-up): a slim post rising out of a bollard top (y0) to a crown about 5 ft up. The crown carries a central
    ornamental ball with scrollwork and a finial above it, and six arms (60 deg apart; the author) that loop up and
    over, each hanging one small globe: 6 globes, about 3 ft across. Sizes are read against the
    3.2 ft bollard. rot turns the arms (degrees). lod=1 is the same lamp with fewer facets (about a third of the
    triangles), for long runs such as the Esplanade."""
    sg = (8, 6, 5, 4) if lod == 0 else (6, 4, 4, 3)     # cylinders, tubes, scrolls, small spheres' rings
    npt = 13 if lod == 0 else 7
    Y = lambda v: y0 + v * s
    P = lambda u, v, a: (x + u * math.cos(a) * s, Y(v), z + u * math.sin(a) * s)
    m.cyl(metal, (x, Y(0.0), z), (x, Y(0.25), z), 0.16 * s, seg=sg[0], cap=metal)           # the collar in the bollard
    m.cyl(metal, (x, Y(0.25), z), (x, Y(4.0), z), 0.08 * s, seg=sg[0], cap=None)            # the post
    m.cyl(metal, (x, Y(3.9), z), (x, Y(4.15), z), 0.15 * s, seg=sg[0], cap=metal)
    sphere(m, glass, (x, Y(4.55), z), 0.4 * s, seg=10 if lod == 0 else 8, rings=6 if lod == 0 else 4)                                          # the central ball
    for k in range(6):                                                                  # scrollwork over it
        a = math.radians(rot + 30 + 60 * k)
        tube(m, metal, [P(0.12 * math.sin(t) + 0.05, 4.85 + 0.35 * (1 - math.cos(t)), a)
                        for t in (math.pi * i / (npt - 5) for i in range(npt - 4))], 0.035 * s, seg=sg[2])
    m.cyl(metal, (x, Y(4.9), z), (x, Y(5.35), z), 0.05 * s, seg=6, cap=None)
    sphere(m, metal, (x, Y(5.42), z), 0.09 * s, seg=8, rings=4)                        # the finial
    for k in range(6):                                                                  # six looping arms
        a = math.radians(rot + 60 * k)
        pts = []
        for i in range(npt):                                                            # up from the hub, over, down
            t = math.pi * i / (npt - 1)
            pts.append(P(0.2 + 0.62 * (1 - math.cos(t)), 4.2 + 0.55 * math.sin(t) + 0.15 * (1 - i / (npt - 1)), a))
        tube(m, metal, pts, 0.045 * s, seg=sg[1])
        ex, ey, ez = pts[-1]
        m.cyl(metal, (ex, ey - 0.15 * s, ez), (ex, ey, ez), 0.07 * s, seg=sg[1], cap=metal)   # the socket
        if globes:
            sphere(m, glass, (ex, ey - 0.15 * s - 0.27 * s, ez), 0.27 * s, seg=8 if lod == 0 else 6, rings=5 if lod == 0 else sg[3])

if __name__ == '__main__':
    from pathlib import Path
    from mesh import Mesh, write_glb
    out = Path(__file__).resolve().parent / 'out'
    out.mkdir(exist_ok=True)
    mm = Mesh(dict(FURNITURE_MATS))
    spray_lamp(mm, 0.0, 0.0)
    tris, nbytes = write_glb(mm, out / 'spray_lamp.glb', 0.0, 'SprayLamp1905', 'building-kit/furniture.py')
    print(f'spray_lamp.glb  {tris:,} triangles  {nbytes / 1e3:.0f} kB')
    mm = Mesh(dict(FURNITURE_MATS))
    cluster_lamp(mm, 0.0, 0.0)
    tris, nbytes = write_glb(mm, out / 'cluster_lamp.glb', 0.0, 'ClusterLamp1905', 'building-kit/furniture.py')
    print(f'cluster_lamp.glb  {tris:,} triangles  {nbytes / 1e3:.0f} kB')

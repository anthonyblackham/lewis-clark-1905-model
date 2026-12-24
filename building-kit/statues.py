"""The fair's statuary, modelled from its photographs with sculpt.py. Each function stands its group on y = 0 at the origin, facing +Z, and returns triangles.
Heights are read against rails and people in the photos (+-15%); the backs, seen in no photo, are assumed.
    python building-kit/statues.py OUTDIR      # one GLB per statue, for checking
"""
import math
import numpy as np
from sculpt import Sculpt, man, horse, R3


def _dress(S, J, side, fringe=True):
    for s in 'lr': S.cap(J['kn' + s] + (0, -.05, 0), J['an' + s] + (0, .1, 0), .27, .19, .05)


def rifle(S, butt, muzzle, r=.055):
    b, m = np.array(butt, float), np.array(muzzle, float); d = (m - b) / np.linalg.norm(m - b); S.cap(b, b + d * .75, .17, .09, .04, flat=((1, 0, 0), .5)); S.cap(b + d * .7, m, .085, .06, .03); S.ell(b + d * 1.1, (.1, .17, .12), k=.04)


def clark(m, mat, at, scale, turn=0, h=.085):
    """William Clark (MCL JWpic-000139): brimmed hat, caped hunting shirt, rifle upright in his right hand, left hand held out, sword and pouch"""
    S = Sculpt(); J = man(S, hat='brim', robe=(2.35, .72), elr=(-1.12, 4.15, .12), har=(-1.22, 4.75, .5), ell=(1.02, 4.05, .05), hal=(1.35, 3.62, .62), knr=(-.4, 1.65, .16), anr=(-.42, .3, .05), knl=(.42, 1.65, .02), anl=(.55, .3, .12), toel=(.75, .12, .55)); _dress(S, J, 'lr')
    S.cap((0, 5.0, 0), (0, 4.5, 0), .36, .82, .06, flat=((0, 0, 1), .62)); S.ell((0, 5.02, .3), (.2, .12, .12), k=.05); S.chain([(-.02, 4.98, .3), (-.22, 4.72, .42)], (.08, .06), .03); S.chain([(.02, 4.98, .3), (.2, 4.74, .42)], (.08, .06), .03)
    S.cap((-.12, 3.62, 0), (.12, 3.62, 0), .5, .5, .03, flat=((0, 1, 0), .2)); S.chain([(.35, 4.6, .42), (-.35, 3.6, .46), (-.62, 3.1, .25)], (.05, .05, .06), .03); S.ell((-.82, 2.9, .18), (.24, .36, .3), k=.05); S.chain([(-.75, 2.6, .15), (-.72, 2.0, .15)], (.14, .1), .05)
    S.cap((.62, 3.3, -.15), (.1, 1.4, -.5), .07, .05, .03); S.ell((.7, 3.42, -.12), (.17, .17, .09), k=.03); S.chain([(.6, 2.6, .05), (.78, 1.9, .1)], (.16, .13), .06)
    for s, x in (('l', 1), ('r', -1)): S.chain([(x * .68, 1.9, .05), (x * .72, 1.2, .05), (x * .68, .6, .05)], (.1, .13, .09), .05)
    rifle(S, (-1.2, .12, .55), (-1.28, 5.55, .5)); S.rock((-.05, -.18, .1), (1.05, .34, .8), 3); S.ell((-.65, .22, .6), (.34, .12, .22), k=.08); S.ell((-.9, .15, .45), (.3, .13, .2), turn=50, k=.08); return S.skin(h, -.35).put(m, mat, at, scale, turn)


def lewis(m, mat, at, scale, turn=0, h=.085):
    """Meriwether Lewis (JWpic-000140): fur cap with its tail, fringed knee-length coat, long rifle aslant in his right hand, a sheaf of maps in his left, corn at his feet"""
    S = Sculpt(); J = man(S, robe=(2.0, .72), elr=(-1.0, 4.0, .1), har=(-1.32, 4.28, .55), ell=(.92, 3.95, 0), hal=(.88, 3.02, .32), knr=(-.3, 1.62, .1), anr=(-.32, .3, .1), knl=(.34, 1.62, 0), anl=(.42, .3, -.1), toer=(-.42, .12, .62)); _dress(S, J, 'lr')
    S.ell((0, 5.92, .04), (.46, .13, .48), roll=6, k=.05); S.ell((.3, 5.93, .1), (.28, .1, .25), k=.05); S.chain([(-.33, 5.8, 0), (-.42, 5.35, .05), (-.4, 5.1, .1)], (.12, .15, .1), .05); S.chain([(.33, 5.8, 0), (.4, 5.4, .05)], (.12, .13), .05)
    S.cap((-.3, 4.95, .22), (.0, 4.62, .42), .09, .06, .04); S.cap((.3, 4.95, .22), (.05, 4.62, .42), .09, .06, .04)
    for x in (-1, 1): S.chain([(x * .75, 4.75, .1), (x * .92, 4.35, .08)], (.27, .2), .05); S.chain([(x * .15, 4.62, .42), (x * .62, 4.55, .3)], (.07, .07), .03)
    for i in range(9): a = -1.3 + 2.6 * i / 8; S.cap((.74 * math.sin(a), 2.05, .74 * math.cos(a) * .95), (.77 * math.sin(a), 1.75, .77 * math.cos(a) * .95), .07, .05, .03)
    S.box((1.1, 2.45, .45), (.42, .62, .08), turn=-20, tilt=-22, roll=12); S.box((1.2, 2.35, .36), (.4, .62, .07), turn=-28, tilt=-10, roll=8)
    rifle(S, (-.35, .2, .75), (-1.55, 5.0, .55)); S.rock((0, -.18, .05), (1.1, .34, .85), 5)
    for i in range(7): a = math.radians(-70 + 24 * i); S.cap((-.75, .3, -.1), (-.75 - math.sin(a) * .55 - .25, .5 + math.cos(a) * 1.05, -.1), .1, .13, .05)
    return S.skin(h, -.35).put(m, mat, at, scale, turn)


def sacagawea(m, mat, at, scale, turn=0, h=.085):
    """Sacagawea and Jean-Baptiste, Alice Cooper (JWpic-000141): right arm raised and pointing, robe flying from it, the baby on her back, striding on a rock"""
    S = Sculpt(); J = man(S, head=(-.04, 5.58, .1), neck=(0, 5.1, .06), face=(.12, .12, 1), elr=(-1.0, 5.62, .3), har=(-1.12, 6.75, .62), ell=(.86, 3.9, -.05), hal=(.72, 3.05, .15), knr=(-.22, 1.7, .1), knl=(.3, 1.7, .32), anl=(.32, .32, .5), anr=(-.28, .3, -.25))
    S.cap((-1.12, 6.8, .62), (-1.2, 7.12, .72), .1, .05, .04, flat=((0, 0, 1), .5)); S.ell((-.04, 5.68, .0), (.34, .4, .36), k=.05); S.chain([(-.3, 5.5, .15), (-.36, 5.0, .32), (-.33, 4.55, .42)], (.11, .1, .06), .04); S.chain([(.26, 5.5, .15), (.32, 5.0, .3), (.3, 4.5, .4)], (.11, .1, .06), .04)
    S.cap((0, 3.7, 0), (.02, .95, .1), .46, .88, .15, hem=.85); S.cap((0, 3.5, 0), (0, 3.45, 0), .53, .53, .03, flat=((0, 1, 0), .25))
    for i in range(11): a = 2 * math.pi * i / 11; S.cap((.72 * math.cos(a), 1.6, .1 + .66 * math.sin(a)), (.95 * math.cos(a), .62 + .12 * (i % 2), .1 + .9 * math.sin(a)), .13, .07, .1)
    S.chain([(-.65, 4.95, -.05), (-1.15, 5.05, -.1), (-1.6, 4.6, -.3)], (.35, .42, .3), .2, flat=((0, 0, 1), .5)); S.chain([(-1.05, 5.3, 0), (-1.35, 4.2, -.25), (-1.0, 3.1, -.4)], (.3, .42, .24), .2, flat=((.4, 0, 1), .45)); S.chain([(-.5, 4.6, -.3), (-.85, 3.6, -.45)], (.4, .3), .2, flat=((0, 0, 1), .5))
    S.chain([(.6, 4.7, -.05), (.95, 3.7, -.1), (1.1, 2.7, -.1), (1.02, 1.75, -.12)], (.32, .3, .3, .18), .15, flat=((0, 0, 1), .75)); S.chain([(-.4, 4.75, .35), (.3, 4.35, .45), (.75, 3.9, .3)], (.12, .15, .16), .08)
    S.ell((.55, 4.55, -.42), (.4, .55, .36), k=.12); S.ell((.68, 5.2, -.3), (.22, .25, .24), k=.05); S.cap((.75, 4.9, -.25), (.98, 4.85, -.05), .1, .08, .05)
    S.rock((0, -.12, .05), (1.25, .34, 1.1), 8); return S.skin(h, -.3).put(m, mat, at, scale, turn)


def _rider(S, o, lean, arm, k=.1):
    """seated on a horse's back at o (local axes: man facing +z = the horse's head)"""
    S.at(np.array(o) - R3(90) @ np.array([0, 2.75, 0]), R3(90) @ R3(lean, 'z')); a = np.array(arm, float); sh = np.array([-.68, 4.85, 0]); el = sh + a * .95
    J = man(S, hat='brim', elr=tuple(el), har=tuple(el + a * .85 + (0, .1, 0)), ell=(.95, 4.0, .2), hal=(.4, 3.75, .8), hipl=(.45, 2.95, .05), hipr=(-.45, 2.95, .05), knl=(1.0, 2.35, .75), knr=(-1.0, 2.35, .75), anl=(1.12, 1.05, .35), anr=(-1.12, 1.05, .35), toel=(1.25, .95, .85), toer=(-1.25, .95, .85))
    h_ = el + a * .85 + (0, .1, 0); S.cap(h_ + (0, .1, 0), h_ + (0, .62, 0) + a * .15, .1, .09, .03); S.ell((0, 4.95, .22), (.36, .16, .2), k=.05); S.at(); return J


def rye(m, mat, at, scale, turn=0, h=.13):
    """Remington's 'Coming Through the Rye', staff (JWpic-000142, stereograph 2022654057): four riders abreast at the gallop, pistols in the air. Faces +Z; the horses touch the rock with one hoof or none"""
    n = 0; arms = ((-.9, .42, .1), (0, 1, .05), (-.05, 1, .12), (-.12, 1, .15)); lean = (-14, 4, -2, 3); L = {
        0: dict(fl=((1.75, 3.4), (2.55, 2.6), (2.35, 1.7), (2.2, 1.4)), fr=((1.75, 3.4), (2.6, 2.9), (2.75, 2.0), (2.6, 1.7)), hl=((-1.95, 3.7), (-1.9, 2.75), (-2.9, 2.0), (-3.4, 1.1), (-3.7, .8)), hr=((-1.95, 3.7), (-1.2, 2.7), (-1.5, 1.7), (-.9, .7), (-.7, .25))),
        1: dict(fl=((1.75, 3.4), (2.0, 1.8), (1.7, .6), (1.75, .15)), fr=((1.75, 3.4), (2.7, 2.7), (2.6, 1.8), (2.4, 1.5)), hl=((-1.95, 3.7), (-1.2, 2.7), (-1.4, 1.7), (-.8, .8), (-.6, .4)), hr=((-1.95, 3.7), (-1.9, 2.75), (-2.9, 2.0), (-3.3, 1.1), (-3.6, .8)))}
    S = Sculpt()
    for i, x in enumerate((-4.6, -1.5, 1.55, 4.7)):
        M = R3(-90); up = .55 * (i != 1) * .4 + (.25 if i == 1 else 0); H = Sculpt(); H.at((x, up, (-.3, .35, -.1, .2)[i]), M); hy = (0, .35, 0, -.1)[i]
        base_at = (H.t.copy(), H.M.copy()); p = L[i % 2]; horse(H, neck=((2.0, 4.6), (2.8, 5.35 + hy), (3.45, 5.95 + hy)), head=((3.5, 6.0 + hy), (4.45, 4.95 + hy)), yaw=(-18, 0, -8, 6)[i], tail=((-2.95, 4.5), (-3.9, 4.3), (-4.6, 3.6)), saddle=True, **p)
        o = base_at[1] @ np.array([0, 4.95, 0]) + base_at[0]; T = Sculpt(); T.at(); a = np.array(arms[i])
        T.at(o - np.array([0, 2.95, 0]), R3(lean[i], 'z')); sh = np.array([-.68, 4.85, 0]); el = sh + a * .95; ha = el + a * .85 + (0, .08, 0)
        man(T, hat='brim', elr=tuple(el), har=tuple(ha), ell=(.95, 4.0, .2), hal=(.35, 3.7, .75), hipl=(.45, 2.95, .05), hipr=(-.45, 2.95, .05), knl=(1.05, 2.3, .7), knr=(-1.05, 2.3, .7), anl=(1.18, 1.05, .3), anr=(-1.18, 1.05, .3), toel=(1.3, .95, .8), toer=(-1.3, .95, .8)); T.cap(ha + (0, .1, .02), ha + (0, .75, .05) + a * .12, .11, .1, .03); T.ell((0, 4.98, .2), (.38, .17, .22), k=.05)
        if i % 2: [T.chain([(s * .8, 2.7, .5), (s * 1.2, 1.9, .5), (s * 1.3, 1.2, .3)], (.35, .42, .3), .1) for s in (-1, 1)]      # woolly chaps
        H.p += T.p; n += H.skin(h).put(m, mat, at, scale, turn)
    S.cap((-4.75, 0, -1.6), (-4.7, 3.0, -1.6), .4, .3); [S.cap((x, 0, -.5), (x, 3.1, -.4), .16, .16) for x in (-1.1, 2.2, 4.5)]; return n + S.skin(h).put(m, mat, at, scale, turn)


def cowboy_at_rest(m, mat, at, scale, turn=0, h=.12):
    """'The Cowboy at Rest' (JWpic-000144, UW AWC2872): the saddled horse standing guard, its rider stretched on the rock at its feet, chin on his arms. Group runs along X, the horse's head at +X"""
    S = Sculpt(); S.at((0, .75, 0)); horse(S, neck=((1.95, 4.7), (2.7, 5.8), (3.2, 6.75)), head=((3.25, 6.95), (4.65, 6.35)), hl=((-1.95, 3.7), (-1.5, 2.75), (-2.1, 1.8), (-1.45, .6), (-1.15, .1)), hr=((-1.95, 3.7), (-1.9, 2.75), (-2.65, 1.8), (-2.6, .5), (-2.55, .1)), saddle=True)
    S.cap((-1.0, 5.25, -.6), (-1.0, 5.25, .6), .42, .42, .1); S.chain([(-.9, 5.0, .9), (-.95, 3.8, 1.12), (-.95, 2.6, 1.05)], (.25, .34, .3), .1, flat=((0, 0, 1), .5)); S.cap((.1, 2.9, 1.1), (1.35, 5.6, .95), .13, .08, .05); S.chain([(1.6, 2.6, .75), (1.65, 1.6, .75), (1.55, .8, .75)], (.4, .42, .28), .08); S.chain([(4.4, 6.0, .3), (4.1, 4.5, .55), (3.1, 3.7, .6), (1.6, 4.9, .7)], (.1,) * 4, .03)
    S.at(); S.rock((1.3, .1, .3), (3.0, 1.25, 1.6), 4, n=22); S.ell((-.5, -.1, 0), (4.6, .85, 1.8), k=.4); S.rock((3.6, .0, .2), (1.5, .8, 1.2), 9)
    S.chain([(2.35, 1.95, 1.0), (1.35, 1.75, 1.05), (.3, 1.05, 1.15)], (.42, .46, .42), .12); S.chain([(.3, 1.05, 1.0), (-.9, .92, 1.15), (-2.1, .75, 1.05), (-2.55, .72, 1.05)], (.34, .27, .17, .15), .1); S.chain([(.3, 1.05, 1.3), (-.8, .88, 1.5), (-1.9, .72, 1.5)], (.33, .26, .16), .1)
    S.chain([(2.4, 2.1, 1.35), (3.1, 1.5, 1.5), (3.35, 1.75, .95)], (.24, .18, .12), .1); S.chain([(2.4, 2.1, .7), (3.1, 1.55, .55), (3.35, 1.75, .85)], (.24, .18, .12), .1); S.ell((2.85, 2.4, 1.0), (.38, .36, .3), tilt=-12, k=.05); S.ell((2.7, 2.68, 1.0), (.8, .09, .72), tilt=-14, k=.04); S.ell((2.68, 2.85, 1.0), (.36, .26, .33), tilt=-14, k=.04); return S.skin(h, -.05).put(m, mat, at, scale, turn)


def grazing_horse(m, mat, at, scale, turn=0, h=.12):
    """'The Pioneer Seeking Shelter from the Storm', Solon H. Borglum, from St. Louis 1904 (JWpic-000143; Missouri Historical Society P0166-568-4g), companion of the Cowboy at Rest: a riderless Indian pony with lowered head over a robed man fallen against its forelegs, lance aslant. Along X, head at +X, the man on the -Z side"""
    S = Sculpt(); S.at((0, .7, 0)); horse(S, neck=((2.0, 4.5), (2.95, 4.6), (3.75, 4.35)), head=((3.85, 4.35), (4.7, 3.1)), fl=((1.65, 3.4), (1.55, 1.8), (1.2, .6), (1.25, .12)), hl=((-1.95, 3.7), (-1.5, 2.75), (-2.1, 1.8), (-1.6, .6), (-1.45, .1)), tail=((-2.95, 4.5), (-3.2, 3.6), (-3.1, 2.3)))
    S.chain([(1.9, 5.2, 0), (2.9, 5.2, 0), (3.7, 4.8, 0)], (.22, .24, .2), .1, flat=((0, 0, 1), .5)); S.at(); S.rock((.7, .05, .3), (2.7, 1.0, 1.6), 12, n=22); S.ell((0, -.1, 0), (4.5, .8, 1.8), k=.4)
    S.chain([(.35, 3.3, 1.05), (.2, 2.3, 1.15), (.45, 1.3, 1.2)], (.4, .62, .62), .15); S.ell((.15, 3.75, 1.05), (.3, .36, .32), k=.05); S.chain([(.2, 3.95, .95), (.55, 3.3, .8), (.75, 2.4, .85)], (.2, .25, .2), .1); S.chain([(.35, 1.2, 1.2), (-.7, 1.1, 1.5), (-1.7, .7, 1.4)], (.42, .3, .18), .12); S.chain([(1.0, 3.2, .9), (1.35, 2.0, .9), (1.4, .9, .95)], (.25, .35, .4), .12, flat=((0, 0, 1), .6))
    S.cap((1.75, 3.7, 1.4), (-1.9, .75, 1.75), .09, .09, .03); return S.skin(h, -.05).put(m, mat, at, scale, turn, mirror=True)


def bison_lynx(m, mat, at, scale, turn=0, h=.1):
    """The Sunken Gardens fountain group at the southeast garden, the "Combat" (UW AWC2876; UO PH037 b228 Z01503 shows it with the other behind): a bison down on one knee over a lynx pinned under its lowered head, tail up. Along X, head at -X;
    lengthened by a third to the proportions of Z01503"""
    S = Sculpt(); S.ell((-1.35, 3.45, 0), (1.35, 1.45, 1.0), k=.3); S.ell((.4, 3.1, 0), (1.7, 1.15, .95), k=.3); S.ell((1.6, 3.0, 0), (.95, 1.05, .85), k=.3); S.ell((-2.3, 2.5, 0), (.95, 1.1, .8), k=.25); S.ell((-2.75, 1.45, 0), (.6, .75, .55), tilt=20, k=.15)
    for z in (-1, 1): S.chain([(-2.7, 1.9, z * .45), (-3.1, 2.0, z * .85), (-3.2, 2.4, z * .85)], (.16, .11, .05), .05)
    S.chain([(-1.2, 2.6, .55), (-1.1, 1.3, .6), (-1.25, .2, .6)], (.5, .3, .22), .15); S.chain([(-.6, 2.5, -.5), (-.1, 1.2, -.55), (.8, 1.0, -.55), (1.0, .75, -.55)], (.5, .32, .24, .2), .15)
    for z, x in ((.5, 2.3), (-.5, 1.8)): S.chain([(1.75, 2.7, z), (x, 1.75, z), (x + .55, .95, z), (x + .55, .15, z)], (.65, .36, .2, .22), .15)
    S.chain([(2.3, 3.5, 0), (2.55, 4.0, 0), (2.85, 4.22, 0), (3.2, 4.15, 0), (3.5, 3.8, 0), (3.75, 3.4, 0)], (.18, .13, .1, .1, .11, .16), .08)
    S.chain([(-1.6, .45, .5), (-2.8, .55, .45), (-3.9, .5, .1)], (.45, .5, .35), .15); S.ell((-4.1, .95, 0), (.36, .3, .3), k=.1); S.chain([(-3.6, .7, .2), (-3.7, 1.35, .3), (-3.1, 1.75, .3)], (.24, .17, .13), .1); S.chain([(-1.7, .5, .6), (-.8, .35, 1.0), (-.1, .2, .9)], (.3, .2, .13), .1); S.chain([(-1.4, .4, .4), (-.6, .15, .1), (.5, .12, .3)], (.14, .1, .08), .08)
    S.ell((-.4, -.25, 0), (4.4, .45, 1.6), k=.2); s = S.skin(h, -.05); s.V[:, 0] *= 1.33; return s.put(m, mat, at, scale, turn)


def bison_two_lynxes(m, mat, at, scale, turn=0, h=.1):
    """The Sunken Gardens fountain group at the northwest garden, the "Dying Cow" (UO PH037 b225 00788): a bison sunk to the ground, one lynx crouched on its back, looking out, and a second standing at its near side with open jaws.
    Along X, head at +X, the near side +Z. Lengths from the block's width, places read off 00788 seen from 27 degrees right of the front; the far side is assumed"""
    S = Sculpt(); C = S.chain; E = S.ell
    E((-3.2, 1.1, -.2), (1.2, 1.25, 1.25), k=.3); E((-1.5, 1.5, -.2), (2.0, 1.35, 1.3), k=.4); E((.0, 2.0, -.2), (1.6, 1.6, 1.2), k=.4); E((1.2, 2.5, -.2), (1.5, 1.6, 1.1), k=.4); E((2.5, 1.9, -.1), (1.2, 1.15, .95), k=.4)      # the bison
    C([(3.2, 2.0, .05), (3.95, 1.85, .2), (4.4, .55, .45)], (.8, .62, .36), .2); E((4.42, .5, .48), (.34, .3, .36), k=.1)
    C([(3.75, 2.2, .65), (3.95, 2.4, .95), (4.3, 2.85, .95)], (.17, .13, .04), .05); C([(4.35, 1.9, -.3), (4.8, 1.7, -.65), (5.2, 1.95, -.75)], (.17, .13, .04), .05); C([(3.6, 1.95, .7), (3.3, 2.0, 1.1)], (.16, .08), .05)
    C([(-4.1, 1.6, -.2), (-4.55, 1.2, -.1), (-4.5, .5, 0), (-4.85, .05, .1)], (.15, .12, .1, .14), .08); C([(-3.2, .7, .8), (-1.7, .45, 1.0), (-2.6, .2, 1.3)], (.5, .3, .18), .15); C([(2.1, 1.2, .6), (2.6, .75, .95), (1.6, .55, 1.0)], (.42, .27, .18), .12)

    def head(c, f, r=1., jaws=False):      # a lynx's head at c facing f: ruffs down the cheeks, tufted ears
        c = np.array(c, float); f = np.array(f, float) / np.linalg.norm(f); l = np.cross((0, 1., 0), f); l /= np.linalg.norm(l); a = math.degrees(math.atan2(f[0], f[2])); E(c, (.35 * r, .35 * r, .36 * r), turn=a, k=.06)
        S.cap(c + f * .28 - (0, .06, 0), c + f * .5 - (0, .1, 0), .19, .14, .05)
        if jaws: S.cap(c + f * .1 - (0, .28, 0), c + f * .38 - (0, .5, 0), .13, .09, .04)
        for q in (-1, 1): E(c + l * q * .33 - (0, .22, 0) - f * .02, (.12, .33, .2), turn=a, k=.05); S.cap(c + l * q * .24 + (0, .22, 0) - f * .05, c + l * q * .5 + (0, .42, 0) - f * .2, .13, .03, .04)
    E((-1.85, 4.0, 0), (.65, .62, .46), k=.15); S.cap((-1.7, 4.0, 0), (-.2, 4.35, 0), .54, .52, .2); E((-.2, 4.45, 0), (.5, .5, .43), k=.15); S.cap((-.1, 4.5, 0), (.85, 4.6, .12), .36, .3, .12); head((1.0, 4.68, .2), (.5, -.05, .87), 1.1)      # on its back
    C([(-2.4, 4.1, 0), (-2.75, 3.85, .05), (-2.9, 3.6, .05)], (.15, .15, .1), .06)
    for z in (-1, 1): C([(-1.85, 3.95, z * .33), (-2.15, 3.3, z * .5), (-1.9, 2.85, z * .55), (-1.45, 2.8, z * .6)], (.42, .23, .15, .18), .08); C([(-.2, 4.4, z * .32), (-.05, 3.95, z * .45), (.5, 3.95, z * .45)], (.32, .2, .19), .08)
    Z = 1.55; E((-1.0, 1.6, Z), (.6, .62, .45), k=.15); S.cap((-1., 1.65, Z), (.6, 2.1, Z), .58, .62, .2); E((.65, 2.05, Z), (.7, .74, .5), k=.15); S.cap((.7, 2.25, Z), (1.5, 2.8, Z), .5, .38, .12); head((1.65, 2.95, Z), (.93, -.1, .3), 1.15, jaws=True)      # at its side
    C([(-1.5, 1.8, Z), (-1.85, 1.6, Z)], (.14, .09), .06); C([(-1.0, 1.5, Z + .25), (-1.45, .85, Z + .3), (-1.35, .2, Z + .3), (-1.1, .05, Z + .3)], (.42, .22, .16, .2), .08); C([(-.9, 1.5, Z - .3), (-1.0, .8, Z - .3), (-.9, .05, Z - .3)], (.4, .2, .17), .08)
    C([(.7, 1.9, Z + .25), (.85, 1.15, Z + .35), (1.2, .4, Z + .35), (1.5, .32, Z + .35)], (.38, .25, .2, .22), .08); C([(.9, 1.9, Z - .3), (1.4, 1.35, Z - .35), (2.05, 1.1, Z - .4)], (.34, .2, .19), .08)
    E((.1, -.25, .4), (5.3, .5, 2.3), k=.2); E((1.7, -.1, .6), (2.4, .5, 1.6), k=.25); return S.skin(h, -.05).put(m, mat, at, scale, turn)


def marine_fountain(m, mat, at, turn=0, h=.14, who='neptune', scale=1.):
    """Philip Martiny's Fountain of Neptune or of Venus, from the front views in the St. Louis Official Guide, 1904, pp. 78-79: a figure standing before an upright scallop shell, trident or spear raised in the
    outer hand and a cloth blown out behind the head, between two garlanded sea horses with finned manes whose fish bodies meet at a dolphin mask. Widths and heights are read off those pages (42 px = 1 ft, 13 ft to
    the hand); depths come from the side views of the Boat Landing pair (UO PH037 b228 00002, b148 AM00165). The back of the shell and the far sides are assumed. Faces +Z; the horses pull forward and outward"""
    S = Sculpt(); Z = lambda x: 4.4 + 1.0 * max(abs(x) - 1., 0); H = lambda x, y, d=0.: (x + d * .7 * (1 if x > 0 else -1), y, Z(x) - d * .7)      # noqa: E731  H: a point of a horse's own upright plane, d = sideways off it
    S.rock((0, .0, 0), (2.9, .8, 3.1), 12, n=6); S.rock((0, .0, 5.2), (3.6, .6, 2.6), 13, n=8)
    for i in range(29):                                              # the shell: a deep scoop, ribs from the hinge in front curving out and up to a scalloped rim, low by the horses and high behind; it hides the legs from the side
        a = math.radians(-126 + 9 * i); c = math.cos(a); r = np.array([3.7 * math.sin(a), np.interp(c, (-.6, -.1, .5, 1), (3.9, 5.7, 6.8, 7.1)) + .22 * (i % 2), .1 - 3.3 * c]); g = np.array([0, 1.2, 1.7]); q = np.array([r[0] * 1.05, 1.9, r[2] * 1.05]); S.chain([(1 - t) ** 2 * g + 2 * t * (1 - t) * q + t * t * r for t in np.linspace(.12, 1, 9)], np.linspace(.3, .42, 9) + .06 * (i % 2), .16)
    k = -1 if who == 'neptune' else 1; f, b = ('r', 'l') if k < 0 else ('l', 'r')                     # the raised arm: Neptune's right, Venus's left
    S.ell((0, 1.6, .7), (1.5, 1.4, 1.3), k=.3); S.at((-.1 if k < 0 else .3, 2.75, .45), None, 1.47); J = dict(pelvis=(0, 3.15, 0), chest=(k * -.05, 4.45, 0), head=(k * -.02, 5.6, .1), knl=(.42, 1.65, .25), anl=(.55, .15, .15), anr=(-.2, .3, .1), knr=(-.3, 1.65, .15))
    J.update({'sh' + f: (k * .7, 4.95, .05), 'el' + f: (k * .98, 5.5, 1.0 if k < 0 else .4), 'ha' + f: (k * (1.05 if k < 0 else .8), 6.45, 2.1 if k < 0 else .8), 'el' + b: (-k * 1.0, 3.95, -.1), 'ha' + b: (-k * .8, 3.15, .3)}); man(S, **J)
    S.cap((-.45, 3.2, .1), (.5, 3.35, .15), .36, .36, .08); S.chain([(-k * .1, 3.1, .3), (k * .25, 2.3, .4), (-k * .1, 1.7, .35)], (.3, .32, .12), .08)                                               # drapery at the hips and hanging behind
    S.chain([(k * .55, 3.2, -.15), (k * .75, 2.0, -.2), (k * .8, .7, -.1)], (.3, .36, .3), .12, flat=((0, 0, 1), .6)); S.chain([(k * .5, 5.0, -.25), (-k * .1, 6.05, -.55), (-k * .95, 5.75, -.6), (-k * 1.25, 4.8, -.45), (-k * .8, 4.1, -.2)], (.18, .34, .5, .42, .2), .12, flat=((0, 0, 1), .5)); S.ell((-k * .55, 5.3, -.55), (.62, .7, .2), k=.1)
    if who == 'neptune': S.ell((0, 5.32, .38), (.24, .34, .2), k=.08); [S.cap((q * .13, 5.95, .1), (q * .2, 6.2, .1), .08, .05, .03) for q in (-1, 0, 1)]
    else: S.ell((0, 5.75, -.18), (.28, .28, .3), k=.08); [S.ell((q * .24, 4.6, .36), (.2, .2, .18), k=.06) for q in (-1, 1)]
    S.at(); O = np.array([-.1 if k < 0 else .3, 2.75, .45]); g = O + 1.47 * np.array([k * (1.05 if k < 0 else .8), 6.5, 2.1 if k < 0 else .8]); lo = O + 1.47 * np.array([k * (.98 if k < 0 else 1.45), .6, 1.8 if k < 0 else .9]); up = (g - lo) / np.linalg.norm(g - lo); T = g + up * (1.5 if k < 0 else 2.0); B = S; S = Sculpt(); S.cap(lo, T, .11, .1, .02)      # the trident or spear is skinned finer than the rest
    if k < 0: S.ell(g + up * .95, (.2, .2, .2), k=.04); S.cap(T + (-.4, .1, 0), T + (.4, .1, 0), .13, .13, .03); [S.chain([T + (q * .4, .1, 0), T + (q * .52, .55, 0), T + (q * .4, 1.2, 0)], (.13, .15, .05), .03) for q in (-1, 0, 1)]
    else: S.cap(T, T + up * .75, .2, .04, .03)
    n = S.skin(min(h, .11)).put(m, mat, at, scale, turn); S = B
    # the sea horses, each in an upright plane heading outward and forward: the one at the picture's left first; it is lower, by the photos of the Neptune side at the Boat Landing and the bridge
    for c, muz, nk, fin, l1, l2 in (((-3.6, 5.5), (-5.0, 3.8), ((-3.0, 2.4), (-3.0, 3.9), (-3.5, 5.2)), (-2.6, 1.), ((-4.6, 2.5), (-5.7, 3.8), (-5.8, 2.3), (-5.9, .5)), ((-4.8, 2.0), (-6.3, 2.4), (-7.8, 3.2), (-9.4, 3.6))),
                                    ((4.4, 7.0), (5.8, 5.1), ((3.6, 2.7), (3.3, 4.6), (4.1, 6.5)), (2.7, 1.), ((5.0, 2.6), (6.7, 4.0), (7.0, 2.6), (7.4, 1.1)), ((4.8, 2.1), (6.4, 2.6), (8.1, 2.7), (9.3, .3)))):
        s = 1 if c[0] > 0 else -1; S.chain([H(s * 1.2, .75), H(s * 2.3, 1.05), H(*nk[0]), H(s * 4.7, 2.7)], (.6, 1.1, 1.5, 1.15), .3)
        S.chain([H(*q) for q in nk], (1.55, 1.25, .85), .2, flat=((.7 * s, 0, -.7), .72)); a, z = np.array(H(*c)), np.array(H(*muz)); S.cap(a, a + (z - a) * .5, .66, .5, .12, flat=((.7 * s, 0, -.7), .75)); S.cap(a + (z - a) * .5, z, .48, .36, .1, flat=((.7 * s, 0, -.7), .8))
        for q in (-.25, .25): S.cap(H(c[0], c[1] + .45, q), H(c[0] - s * .1, c[1] + 1.1, q * 1.4), .17, .05, .05)
        for t in np.linspace(0, 1, 8):                               # the fin mane down the crest, and a garland across the chest
            q = np.array([np.interp(t * 2, (0, 1, 2), [v[e] for v in nk]) for e in (0, 1)]) + (-s * .55 * (1.35 - .4 * t), .3 + .4 * t); S.cap(H(*q), H(q[0] - s * 1.0, q[1] + .6), .36, .14, .1, flat=((.7 * s, 0, -.7), .6))
        for t in np.linspace(0, 1, 9): S.ell(H(s * (2.2 + 3.0 * t), 4.4 - 5.2 * t * (1 - t) - .3 * t, -.75 - 1.05 * math.sin(math.pi * t)), (.3, .3, .3), k=.06)
        for q, L in ((-.6, l1), (.6, l2)): S.chain([H(x, y, q) for x, y in L], (.72, .36, .26, .34), .14); S.cap(H(*L[-1], q), H(L[-1][0] + s * .35, L[-1][1] - .15, q), .34, .3, .06)
    S.chain([(k * 1.7, 2.6, 2.4), (k * 2.3, 4.4, 2.9), (k * 2.0, 6.0, 2.9), (k * 1.8, 7.1, 2.6)], (.45, .55, .42, .22), .15)       # drapery or a scroll standing at the shell's lip on the raised-arm side
    S.ell((0, .95, 4.6), (.95, .85, .8), k=.15); S.cap((0, .75, 5.1), (0, .5, 5.7), .5, .38, .1); S.cap((0, 1.0, 1.6), (0, .8, 4.6), .7, .6, .2)                                # the dolphin mask, its brow scrolls and eyes
    for q in (-1, 1): S.ell((q * .42, 1.2, 5.2), (.2, .2, .15), k=.04); S.chain([(q * .3, 2.2, 4.3), (q * .95, 2.5, 4.5), (q * 1.5, 1.8, 4.7), (q * 1.9, 1.35, 4.8)], (.2, .28, .26, .18), .08)
    return n + S.skin(h, -.05).put(m, mat, at, scale, turn)


def triton(m, mat, at, turn=0, h=.1, scale=1.):
    """The small triton blowing a horn that rode behind each marine group, on its own float at the Boat Landing (UO PH037 b228 00002, AM00165). Faces +Z"""
    S = Sculpt(); S.rock((0, 0, 0), (1.2, .8, 1.2), 5); S.at((0, .3, 0), None, .74); man(S, elr=(-1.0, 4.6, .55), har=(-.25, 5.35, .95), ell=(1.0, 4.4, .6), hal=(.2, 5.3, 1.2), knl=(.5, 1.7, .5), knr=(-.5, 1.7, .5)); S.chain([(0, 5.4, .55), (0, 5.55, 1.2), (0, 5.95, 1.9)], (.08, .14, .3), .04); S.at()
    return S.skin(h, -.05).put(m, mat, at, scale, turn)


def river_group(m, mat, at, scale, turn=0, h=.13):
    """The low group on the bridge's west landing (LoC 2022654017, MCL JWpic-000147, both small and distant): reclining figures on a shell or scroll with a rearing prow; an interpretation. Faces +Z"""
    S = Sculpt(); S.rock((0, .1, 0), (2.2, .8, 2.4), 21)
    for x, z in ((-.9, -.5), (.95, .3)):
        S.at((x, .1, z)); s = 1 if x > 0 else -1; S.chain([(0, 1.1, -.4), (0, 2.0, -.7), (0, 2.6, -.65)], (.45, .48, .3), .15); S.ell((0, 3.1, -.55), (.29, .38, .33), k=.06); S.chain([(.2, 1.0, -.2), (.35, 1.7, .7), (.3, .7, 1.4)], (.33, .23, .15), .1); S.chain([(-.2, 1.0, -.2), (-.3, 1.2, .9), (-.3, .7, 1.8)], (.33, .23, .15), .1); S.chain([(s * .5, 2.35, -.65), (s * 1.0, 1.7, -.4), (s * .9, 1.2, .2)], (.22, .17, .1), .1); S.chain([(-s * .5, 2.35, -.65), (-s * .8, 2.6, .1), (-s * .5, 3.2, .4)], (.22, .17, .1), .1)
    S.at(); S.chain([(0, .5, 1.8), (0, 1.5, 2.6), (0, 2.5, 2.5), (0, 2.7, 2.0)], (.7, .45, .3, .2), .15); return S.skin(h, -.05).put(m, mat, at, scale, turn)


def step_toward_civilization(m, mat, at, scale, turn=0, h=.11):
    """'A Step Toward Civilization', Solon H. Borglum, made for St. Louis in 1904 and shown again in Concourse Plaza (the Portland guide credits A. A. Weinman; the Borglum papers,
    Archives of American Art item 11670, title it and show the same group). South side: Sights and Scenes p. 62, Reid 1905; north side: the St. Louis photograph; south-west three-quarter: Missouri Historical Society N31041 (the model, about 1903); front: UO PH037
    b225 Z01552, b228 00107, MCL JWpic-000125. A chief in a blanket, a book at his chest, points his son ahead; the son half risen, a fist on his knee; behind, the buffalo robe,
    feathered bonnet and gear he has cast off. Faces +Z, his left = +X. Units: the chief is 6 high (about 11 ft at the fair)"""
    S = Sculpt(); S.at((0, 1.15, 0)); J = man(S, face=(.05, 0, 1), ell=(.82, 4.92, 1.35), hal=(.62, 5.2, 2.5), elr=(-1.0, 3.95, .2), har=(-.15, 3.95, .85), knl=(.3, 1.65, .2), robe=(-.25, 1.15))
    S.cap((.62, 5.2, 2.5), (.6, 5.24, 2.95), .08, .045, .03); S.ell((0, 5.68, -.05), (.34, .38, .38), k=.05); S.chain([(-.3, 5.5, .1), (-.38, 5.1, .15), (-.4, 4.7, .3)], (.12, .12, .08), .05); S.chain([(.3, 5.5, .02), (.36, 5.1, .05)], (.12, .1), .05)
    S.box((-.2, 4.3, .72), (.4, .27, .1), turn=-8, tilt=-15, roll=14)                                                      # the book
    S.chain([(-.75, 5.0, 0), (-.35, 5.2, -.3), (.35, 5.2, -.3), (.72, 5.0, -.1)], (.24, .26, .26, .24), .12)               # the blanket rolled at the neck,
    S.chain([(.6, 5.0, -.25), (.72, 3.9, -.42), (.62, 2.6, -.5), (.4, 1.5, -.55)], (.3, .36, .4, .4), .2, flat=((.5, 0, 1), .55)); S.chain([(-.6, 5.0, -.2), (-.95, 3.9, -.2), (-.85, 2.6, -.2), (-.6, 1.4, -.2)], (.3, .36, .42, .45), .2, flat=((1, 0, .5), .6)); S.chain([(0, 4.9, -.45), (0, 3.2, -.6), (0, 1.4, -.65)], (.5, .55, .6), .25, flat=((0, 0, 1), .5))
    S.chain([(-.1, 3.8, .75), (.05, 3.0, .85), (.2, 2.2, .8), (.3, 1.5, .5)], (.3, .42, .5, .5), .2, flat=((0, 0, 1), .6)); S.chain([(-.1, 3.75, .95), (.35, 2.7, .5), (.6, 1.8, -.3)], (.1, .13, .15), .08)
    S.at(); S.ell((-.4, 3.92, 3.05), (.29, .36, .33), tilt=0, k=.05); S.ell((-.4, 4.05, 2.85), (.34, .3, .36), k=.06); S.chain([(-.62, 4.05, 2.85), (-.74, 3.7, 2.8), (-.74, 3.35, 2.72)], (.19, .17, .1), .06); S.chain([(-.18, 4.05, 2.8), (-.04, 3.7, 2.65), (.05, 3.5, 2.4)], (.19, .18, .12), .06); S.cap((-.4, 3.86, 3.32), (-.4, 3.76, 3.4), .05, .06, .03)
    S.cap((-.4, 3.7, 2.85), (-.3, 3.5, 2.4), .19, .24, .1); S.chain([(-.3, 3.4, 2.25), (-.1, 3.2, 1.6), (.2, 2.7, .9)], (.52, .5, .6), .2); S.cap((-.85, 3.35, 2.35), (.3, 3.4, 2.2), .24, .24, .12)
    S.chain([(.3, 3.4, 2.25), (.28, 2.85, 2.6), (.0, 2.62, 3.0)], (.2, .16, .1), .06); S.chain([(-.85, 3.35, 2.4), (-1.0, 2.62, 2.5), (-.75, 2.58, 3.15)], (.2, .16, .12), .06); S.ell((-.72, 2.6, 3.24), (.14, .14, .15), k=.05)
    S.chain([(-.5, 2.6, 3.05), (0, 2.6, 3.0), (.3, 2.5, 2.85)], (.13, .15, .13), .06); S.cap((-.15, 2.5, 2.95), (-.1, 1.6, 2.7), .34, .42, .1, flat=((0, 0, 1), .3)); S.chain([(-.2, 1.9, 2.5), (-.1, 1.1, 2.3), (0, .55, 2.7)], (.45, .5, .35), .2)      # the cloth
    S.chain([(.35, 2.6, 1.0), (.6, 2.75, 1.35), (.72, 1.75, 1.0), (.75, 1.45, .85)], (.45, .42, .3, .26), .12); S.cap((.75, 1.5, .85), (.8, 1.35, .3), .2, .15, .1); S.ell((.35, 1.75, -.15), (.95, 1.0, 1.25), k=.3); S.chain([(.2, 2.9, 1.0), (.75, 2.7, .3), (1.0, 1.9, -.5), (.8, .9, -.9)], (.28, .3, .3, .3), .18, flat=((1, .3, 0), .6))
    S.chain([(-.5, 2.75, 1.3), (-.7, 2.3, 2.2), (-.7, 2.08, 2.95)], (.55, .48, .32), .2); S.chain([(-.7, 2.1, 2.9), (-.75, 1.5, 2.75), (-.8, 1.0, 2.3)], (.34, .36, .3), .15, flat=((0, 0, 1), .7))
    S.chain([(-.65, 2.3, 1.4), (-.75, 1.5, 1.5), (-.75, .95, 1.7)], (.55, .55, .5), .2); S.chain([(-.65, 1.2, 2.4), (-.62, .68, 2.55), (-.62, .55, 3.1)], (.2, .15, .13), .06); S.chain([(-.9, 1.1, 1.9), (-.95, .7, 2.1), (-.95, .55, 2.65)], (.18, .15, .13), .06)
    S.chain([(-.45, 4.9, -.5), (-.7, 4.3, -.95), (-.45, 3.7, -1.4), (.1, 3.6, -1.7)], (.15, .13, .17, .3), .08); S.chain([(-.7, 4.6, -.6), (-.8, 3.6, -.8), (-.7, 2.7, -.9)], (.12, .1, .07), .06)      # the robe's thongs
    S.chain([(-.5, 1.6, -1.8), (-.75, 1.25, -2.6), (-.85, .7, -3.5)], (.42, .32, .15), .15); S.chain([(-.85, .66, -3.5), (-.9, .8, -3.85)], (.15, .09), .05)      # a leg and its moccasin
    for i in range(7): q = i / 6; S.cap((-.75 - .1 * q, 1.55 - .25 * q, -.75 - .12 * i), (-1.15 - .1 * q, .75 - .05 * i, -1.55 - .13 * i), .1, .16, .04, flat=((1, .5, 0), .4))      # the bonnet's feathers
    for i in range(8): S.cap((-1.0, .8, -.9 + .42 * i), (-1.45, .42, -1.05 + .46 * i), .16, .17, .05, flat=((.4, 1, 0), .45))
    S.chain([(.5, .9, 1.2), (.4, .6, 2.0), (.2, .4, 2.9)], (.4, .35, .2), .2)
    S.ell((.55, 3.2, -1.75), (.95, 1.3, .95), tilt=-12, k=.3); S.ell((.6, 3.95, -2.45), (.6, .55, .75), k=.25); S.ell((.65, 4.0, -2.95), (.46, .48, .55), k=.15); S.cap((.68, 3.85, -3.2), (.72, 3.48, -3.75), .34, .2, .12); [S.cap((.65 + q, 4.35, -2.85), (.65 + q * 1.7, 4.72, -2.9), .13, .04, .05) for q in (-.28, .28)]      # the hide and its head
    for i in range(16):
        a, b = 2.4 * i, -.9 + 1.9 * ((i * 7) % 16) / 15; c = np.array([.55 + .85 * math.cos(b) * math.cos(a), 3.1 + 1.15 * math.sin(b), -1.8 + .85 * math.cos(b) * math.sin(a)]); S.cap(c, c + (.08 * math.cos(a), -.4, .08 * math.sin(a)), .2, .07, .1)
    S.chain([(1.0, 3.9, -1.75), (1.12, 4.75, -1.6), (1.08, 5.2, -1.42)], (.2, .15, .1), .08); S.ell((1.06, 5.36, -1.38), (.08, .2, .13), k=.05); S.cap((1.06, 5.45, -1.36), (1.04, 5.72, -1.25), .055, .035, .03)
    S.chain([(.5, 2.4, -1.9), (.5, 1.9, -2.9), (.55, 1.5, -3.5)], (.6, .6, .48), .2); S.chain([(.75, 1.7, -3.4), (.95, 1.1, -3.0), (1.0, .5, -3.7)], (.33, .24, .15), .1); S.chain([(.2, 1.6, -3.4), (.0, 1.0, -3.6), (-.1, .4, -4.3)], (.33, .24, .15), .1); S.chain([(.5, 1.7, -1.6), (.8, 1.35, -2.4), (.9, 1.0, -3.1)], (.6, .5, .3), .2)
    S.cap((.95, 3.1, -2.8), (1.0, .35, -4.75), .13, .11, .05); S.cap((.85, 3.2, -2.3), (.95, 2.9, -2.9), .2, .13, .08)
    S.rock((0, .1, -.4), (1.75, .75, 3.0), 4, n=22); S.ell((0, -.12, -.8), (2.0, .72, 5.3), k=.4); S.ell((0, .35, -.6), (1.4, .7, 3.6), k=.4); return S.skin(h, -.05).put(m, mat, at, scale, turn)


def buffalo_dance(m, mat, at, scale, turn=0, h=.105):
    """'The Buffalo Dance', Solon H. Borglum, made for St. Louis in 1904 and shown again near the New York Building. Front: UW AWC2871; his left side: Sights and Scenes and
    Reid 1905 p. 19; left rear three-quarter, with the drummers: Missouri Historical Society N16533 (the sketch model, 1903). A chief in a horned bonnet stands, face lifted; at his left
    a dancer in a bison's scalp and hide sinks on one knee, the hide's leg over his outstretched arm; at his right a stooped figure under another hide; a great round shield before him;
    two seated singers behind. The right side and back are partly assumed. Faces +Z, his left = +X. Units: the chief is 6 high"""
    S = Sculpt(); J = man(S, pelvis=(0, 3.1, -.25), chest=(0, 4.4, .02), head=(0, 5.5, .34), neck=(0, 5.05, .2), face=(0, .62, .8), shl=(.68, 4.75, .02), shr=(-.68, 4.75, .02), ell=(.92, 3.95, -.25), hal=(.75, 3.15, .1), elr=(-.98, 3.7, .0), har=(-.52, 4.5, .55), hipl=(.33, 2.95, -.25), hipr=(-.33, 2.95, -.25), knl=(.3, 1.65, -.1), knr=(-.3, 1.65, -.05), anl=(.4, .3, -.45), anr=(-.4, .3, -.4))
    S.ell((0, 5.78, .1), (.36, .27, .4), k=.05); [S.chain([(e * .3, 5.8, .18), (e * .58, 5.95, .2), (e * .56, 6.32, .22)], (.14, .13, .07), .04) for e in (-1, 1)]
    for e in (-1, 1): S.chain([(e * .34, 5.65, .05), (e * .42, 5.1, .12), (e * .3, 4.6, .36)], (.12, .15, .07), .05)
    S.cap((-.62, 4.72, .52), (.12, 3.3, .6), .08, .08, .02); S.chain([(-.3, 3.3, .32), (0, 2.6, .42), (.05, 1.9, .4)], (.25, .34, .3), .15, flat=((0, 0, 1), .5))
    S.chain([(0, 5.75, 0), (0, 5.55, -.55), (0, 5.2, -1.0)], (.3, .42, .4), .15, flat=((0, 1, .5), .45)); S.chain([(0, 5.4, -.3), (0, 4.7, -.75), (0, 3.9, -.95), (0, 3.1, -.95)], (.34, .5, .48, .4), .2, flat=((0, .3, 1), .5))      # the bonnet, blown back, and its trail
    for i in range(7): a = math.radians(-60 + 20 * i); S.cap((.22 * math.sin(a), 5.85, -.05), (.62 * math.sin(a), 5.0 + .42 * math.cos(a), -1.3 + .15 * abs(math.sin(a))), .1, .17, .03, flat=((0, 1, .5), .5))
    for i in range(6):
        for e in (-1, 1): q = i / 5; S.cap((e * .12, 5.1 - 1.9 * q, -.62 - .28 * q), (e * .6, 4.45 - 1.95 * q, -1.0 - .1 * q), .1, .17, .03, flat=((0, .3, 1), .5))
    S.chain([(0, 3.4, -.7), (0, 2.2, -.95), (.05, 1.2, -1.25), (.1, .3, -1.6)], (.42, .55, .6, .6), .2, flat=((0, 0, 1), .6))
    S.ell((.2, 1.62, 1.6), (.46, 2.05, 1.55), turn=6, roll=22, k=.06); S.ell((.32, 1.65, 1.6), (.5, 1.6, 1.15), turn=6, roll=22, k=.06); S.cap((.1, .2, 1.4), (.1, .1, 1.9), .4, .4, .2)                                          # the shield
    # the dancer: faces +X, his right hand toward +Z
    S.cap((1.35, 1.35, .5), (1.5, 2.6, 1.05), .48, .52, .2); S.ell((1.52, 2.75, 1.05), (.42, .55, .62), roll=8, k=.12); S.ell((1.35, 1.3, .5), (.45, .42, .52), k=.12); S.cap((1.5, 3.2, 1.1), (1.55, 3.6, 1.14), .2, .2, .08)
    S.ell((1.62, 3.82, 1.15), (.33, .4, .3), k=.05); S.cap((1.92, 3.82, 1.15), (1.98, 3.72, 1.15), .05, .07, .04); S.cap((1.72, 3.55, 1.15), (1.84, 3.52, 1.15), .12, .11, .06)
    S.chain([(1.3, 1.25, .8), (2.4, .62, 1.75), (2.3, .5, 1.75)], (.42, .27, .27), .12); S.chain([(2.38, .5, 1.72), (1.5, .3, 1.15), (1.05, .22, .8)], (.26, .17, .13), .08); S.cap((1.05, .22, .8), (.85, .15, .45), .13, .1, .05)
    S.chain([(1.35, 1.25, .25), (1.72, .85, -.85), (1.8, .3, -1.95)], (.42, .27, .14), .12); S.cap((1.8, .25, -1.95), (2.15, .1, -2.15), .15, .1, .05)
    S.chain([(1.5, 3.0, 1.6), (1.72, 2.6, 2.9), (1.92, 2.3, 4.0), (1.95, 2.2, 4.4)], (.23, .17, .12, .1), .1); S.chain([(1.5, 3.0, .5), (1.8, 2.45, -.35), (1.95, 1.85, -1.1)], (.22, .17, .11), .1); S.ell((1.95, 1.78, -1.18), (.14, .14, .15), k=.05); S.cap((2.0, 2.05, -1.1), (1.95, .8, -1.3), .08, .08, .03)
    S.ell((1.42, 4.18, 1.15), (.5, .36, .58), k=.08); S.ell((1.75, 4.1, 1.15), (.25, .2, .45), k=.08)                                                                # the bison's scalp and horns
    for e in (-1, 1): S.chain([(1.5, 4.1, 1.15 + e * .5), (1.55, 4.2, 1.15 + e * .82), (1.55, 4.7, 1.15 + e * .85)], (.17, .14, .06), .05); S.chain([(1.35, 3.95, 1.15 + e * .42), (1.3, 3.4, 1.15 + e * .55), (1.5, 3.0, 1.15 + e * .5)], (.2, .2, .1), .06)
    S.chain([(1.05, 3.9, 1.15), (.92, 3.1, 1.0), (.85, 2.1, .6), (.95, 1.2, 0)], (.42, .75, .8, .5), .15, flat=((1, 0, .2), .45)); S.ell((1.2, 3.25, 1.75), (.42, .5, .5), k=.15)                                         # the hide down his back
    S.chain([(1.25, 3.25, 1.75), (1.4, 2.7, 2.75), (1.7, 2.35, 3.7), (1.85, 2.15, 4.45)], (.5, .42, .33, .2), .12, flat=((1, 0, 0), .45)); S.cap((1.3, 3.45, 2.3), (1.35, 3.5, 2.6), .3, .22, .08)
    S.chain([(1.3, 3.2, .4), (1.5, 2.45, -.6), (1.45, 1.3, -1.4), (1.3, .5, -2.0)], (.42, .55, .5, .35), .15, flat=((1, .3, 0), .45))
    g = np.random.default_rng(7)                                                                                                          # the shag of the scalp and hides
    for i in range(54):
        a, b = g.uniform(0, 2 * math.pi), g.uniform(-.2, 1.1); c = np.array([1.42 + .47 * math.cos(b) * math.cos(a), 4.16 + .36 * math.sin(b), 1.15 + .56 * math.cos(b) * math.sin(a)]); S.cap(c, c + (.14 * math.cos(a), -.2 + .2 * math.sin(b), .16 * math.sin(a)), .11, .03, .04)
    for i in range(46): q, w = g.uniform(0, 1), g.uniform(-.55, .55); c = np.array([.62 - .08 * abs(w) + .06 * q, 3.8 - 2.2 * q, 1.1 - .9 * q + w]); S.cap(c, c + (-.06, -.4, -.05 + .25 * w), .12, .04, .05)
    for i in range(16): q = i / 15; c = np.array([1.62, 2.95 - 2.2 * q, .1 - 1.9 * q]); S.cap(c, c + (.12, -.38, -.12), .13, .04, .05)
    for i in range(7): a = i / 6; S.cap((1.62 + .28 * a, 2.62 - .42 * a, 2.6 + 1.75 * a), (1.68 + .3 * a, 2.2 - .3 * a, 2.55 + 1.8 * a), .11, .04, .05)
    for i in range(9): a = math.radians(-62 + 15.5 * i); S.cap((1.88, 3.12 - .2 * math.cos(a), 1.1 + .3 * math.sin(a)), (1.95, 3.0 - .42 * math.cos(a), 1.1 + .5 * math.sin(a)), .045, .03, .02)    # the claw necklace
    S.chain([(1.0, 3.2, 1.2), (.86, 4.5, 1.25), (.78, 5.0, 1.27), (.62, 5.45, 1.28)], (.09, .09, .085, .075), .03)                                                     # the bow on his back
    # the stooped figure under the second hide
    S.ell((-1.2, 1.15, 1.0), (.72, 1.15, .8), k=.2); S.cap((-1.2, 1.9, 1.05), (-1.2, 2.3, 1.4), .4, .28, .15); S.ell((-1.2, 2.15, 1.55), (.28, .34, .3), k=.05); S.cap((-1.2, 2.12, 1.84), (-1.2, 2.02, 1.9), .05, .06, .03)
    S.ell((-1.2, 2.58, 1.45), (.62, .24, .62), roll=16, k=.08); S.ell((-1.2, 2.55, 1.95), (.36, .2, .3), roll=22, k=.1); [S.chain([(-1.2 + e * .5, 2.6, 1.4), (-1.2 + e * .8, 2.62, 1.45), (-1.2 + e * .8, 2.88, 1.5)], (.14, .11, .04), .04) for e in (-1, 1)]
    for e in (-1, 1): S.chain([(-1.2 + e * .24, 2.1, 1.62), (-1.2 + e * .28, 1.6, 1.78), (-1.2 + e * .22, 1.1, 1.82)], (.11, .12, .07), .05); S.chain([(-1.2 + e * .45, 1.0, 1.1), (-1.2 + e * .5, .75, 1.85), (-1.2 + e * .5, .2, 1.65)], (.36, .28, .2), .12)
    S.chain([(-1.75, 1.95, 1.0), (-2.05, 1.35, 1.2), (-1.95, 1.05, 1.65)], (.26, .19, .12), .08); S.cap((-2.0, 1.95, 1.6), (-2.05, .05, 1.75), .07, .07, .03); S.ell((-2.0, 2.05, 1.6), (.13, .15, .13), k=.04); S.chain([(-1.7, .5, .8), (-2.2, .25, 1.3), (-2.45, .1, 1.75)], (.35, .22, .13), .12)
    S.chain([(-1.35, 2.4, .8), (-1.5, 1.5, .1), (-1.4, .5, -.5)], (.5, .7, .6), .2, flat=((.3, 0, 1), .5)); S.box((-1.2, 2.55, 1.5), (.62, .1, .55), turn=8, roll=14, r=.08)
    for i in range(40): a, q = g.uniform(2.0, 5.4), g.uniform(0, 1); c = np.array([-1.25 + (.45 + .35 * q) * math.cos(a), 2.4 - 1.8 * q, .8 + (.5 + .35 * q) * math.sin(a) * .9]); S.cap(c, c + (.1 * math.cos(a), -.4, .1 * math.sin(a)), .13, .04, .05)
    # the singers behind: seated, heads bowed, facing back
    for x, z, y, s in ((.55, -2.75, 0, 1), (-.75, -2.1, .25, -1)):
        S.at((x, y, z)); S.ell((0, .45, .1), (.55, .45, .55), k=.12); S.chain([(0, .5, .1), (0, 1.0, .05), (0, 1.35, -.2)], (.46, .48, .34), .12); S.ell((0, 1.42, -.58), (.27, .3, .33), tilt=0, k=.05); S.ell((0, 1.56, -.5), (.29, .22, .33), k=.05)
        for e in (-1, 1): S.chain([(e * .5, 1.2, -.1), (e * .62, .72, -.35), (e * .16, 1.08, -.85)], (.2, .16, .1), .08); S.chain([(e * .3, .4, 0), (e * .5, .5, -.8), (e * .42, .1, -1.65)], (.34, .24, .15), .1); S.cap((e * .42, .1, -1.65), (e * .45, .12, -1.95), .14, .1, .05)
        S.cap((s * .15, 1.1, -.9), (s * .3, 1.95, -.05), .075, .075, .02); S.ell((s * .31, 2.0, 0), (.09, .09, .09), k=.02); S.at()
    S.chain([(.3, 2.3, -1.0), (.4, 1.5, -1.6), (.55, .7, -2.3)], (.45, .6, .5), .2, flat=((0, .5, 1), .6))
    S.ell((0, -.42, 0), (2.5, .62, 4.6), k=.3); [S.ell((g.uniform(-2, 2), -.2 - .05 * abs(z), z), (g.uniform(.5, .9), .22, g.uniform(.5, 1.0)), turn=g.uniform(0, 90), k=.2) for z in np.linspace(-4.1, 4.1, 16)]; S.box((0, -.78, 0), (2.7, .28, 5.5), r=.2, k=.3); return S.skin(h, -.8).put(m, mat, at, scale, turn)


def flared(m, mat, x, y0, z, w0, w1, h, d0=None, d1=None, turn=0., cap=.0, n=6, foot=.5):
    """A pedestal: plinth course, a concave flare, plain die to (w1, d1) at the top."""
    d0, d1 = d0 or w0, d1 or w1; Q = R3(turn); P = lambda a, b, y: tuple(Q @ np.array([a, 0, b]) + (x, y, z))      # noqa: E731
    pr = [(w0, d0, y0), (w0, d0, y0 + foot)] + [(w1 + (w0 - w1) * .93 * (1 - t) ** 2.2, d1 + (d0 - d1) * .93 * (1 - t) ** 2.2, y0 + foot + (h - foot) * .42 * t) for t in np.linspace(0, 1, n)] + [(w1, d1, y0 + h)]
    for (a, b, u), (c, d, v) in zip(pr, pr[1:]):
        A = [(-a / 2, -b / 2), (a / 2, -b / 2), (a / 2, b / 2), (-a / 2, b / 2)]; B = [(-c / 2, -d / 2), (c / 2, -d / 2), (c / 2, d / 2), (-c / 2, d / 2)]
        for i in range(4):
            j = (i + 1) % 4; q = [P(*A[j], u), P(*A[i], u), P(*B[i], v), P(*B[j], v)]; m.poly(mat, q)
    m.poly(mat, [P(-w1 / 2, d1 / 2, y0 + h), P(w1 / 2, d1 / 2, y0 + h), P(w1 / 2, -d1 / 2, y0 + h), P(-w1 / 2, -d1 / 2, y0 + h)])


if __name__ == '__main__':
    import sys; from pathlib import Path; from mesh import Mesh, write_glb
    out = Path(sys.argv[1]); mats = {'staff': ([.93, .92, .88, 1], .9)}; m = Mesh(mats); X = 0
    for f, w in ((clark, 4), (lewis, 4), (sacagawea, 5), (rye, 15), (cowboy_at_rest, 11), (grazing_horse, 11), (bison_lynx, 12), (bison_two_lynxes, 12), (river_group, 6), (step_toward_civilization, 6), (buffalo_dance, 7)):
        X += w / 2 + 1; print(f.__name__, f(m, 'staff', (X, 0, 0), 1.)); X += w / 2
    print(write_glb(m, out / 'statues.glb', 0, 'statues', 'building-kit/statues.py'))

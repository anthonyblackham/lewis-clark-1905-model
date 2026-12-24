"""Shooting the Chutes (54): incline, hoops, trestle, lift house, landing. Plan = Sanborn sheet 2; heights = chute + tower photos."""
import math
import numpy as np
from kit import *
from kit import WEST,Wall
from fronts_east2 import beam,R4
U0,U1,V0,V1=-190.,58.,-320.,-296.;LOW=21.1;W=18.
Y=lambda u:17.4+(u-U0)*(80.7-17.4)/(U1-U0)
wing=lambda u:-58<u<4.5
BENT=(59.5,82.,102.,120.,135.5)                                   # wall piers under the lift house, OHS bb000403
def incline(m):
    for a,b in((V0,V1),):
        n=16
        for i in range(n):
            p,q=U0+(U1-U0)*i/n,U0+(U1-U0)*(i+1)/n;m.poly('floor',[(p,Y(p),V0),(q,Y(q),V0),(q,Y(q),V1),(p,Y(p),V1)],two_sided=True);m.poly('wood',[(p,Y(p)-.9,V0),(q,Y(q)-.9,V0),(q,Y(q)-.9,V1),(p,Y(p)-.9,V1)],two_sided=True)
    for v in np.linspace(V0+3,V1-3,6): m.poly('wood',[(U0,Y(U0)+.35,v-.18),(U1,Y(U1)+.35,v-.18),(U1,Y(U1)+.35,v+.18),(U0,Y(U0)+.35,v+.18)],two_sided=True)
    for v in(V0,V1):
        for d0,d1,t in((-1.4,2.2,.25),(4.1,4.5,.22)):                      # solid white side, then a hand rail on posts
            for z in(v-t,v+t): m.poly('trim',[(U0,Y(U0)+d0,z),(U1,Y(U1)+d0,z),(U1,Y(U1)+d1,z),(U0,Y(U0)+d1,z)],two_sided=True)
            for d in(d0,d1): m.poly('trim',[(U0,Y(U0)+d,v-t),(U1,Y(U1)+d,v-t),(U1,Y(U1)+d,v+t),(U0,Y(U0)+d,v+t)],two_sided=True)
        for u in np.arange(U0+4,U1,8.): m.box('trim',u-.15,u+.15,Y(u)+2,Y(u)+4.3,v-.15,v+.15)
        m.poly('trim',[(U0,14,v),(-140,14,v),(-140,Y(-140),v),(U0,Y(U0),v)],two_sided=True)       # boarded in at the foot
    m.poly('trim',[(-140,14,V0),(-140,14,V1),(-140,Y(-140),V1),(-140,Y(-140),V0)],two_sided=True)
    c,r=(V0+V1)/2,(V1-V0)/2
    for u in [-180.,-161.,-140.4,-120.7,-101.,-81.4,-61.6,-41.8,-21.5,-1.1,19.2,40.7,56.]:                                 # bulb hoops
        p=[(u,Y(u)+4.3+9.6*math.sin(t),c+r*math.cos(t)) for t in np.linspace(0,math.pi,17)];[m.cyl('trim',a,b,.17,seg=5,cap=None) for a,b in zip(p[:-1],p[1:])];[m.box('bulb',q[0]-.14,q[0]+.14,q[1]+.1,q[1]+.4,q[2]-.14,q[2]+.14) for q in p[1:-1]]
    for u in(-142,-124.7,-105.,-86.,-68.,-50.,-42.,-10.,-1.,17.4,37.7):                                  # trestle bents, standing on the Cairo wings' roofs where they cross
        y1=Y(u)-1.;y0=48. if wing(u) else W+7.5 if u>0 else 13.
        if y1-y0<1.5: continue
        for v in(V0+1,c,V1-1):
            sp=0 if v==c or wing(u) else (1 if v>c else -1)*(y1-y0)*.07;m.cyl('trim',(u,y0,v+sp),(u,y1,v),.42,seg=6,cap=None)
            if u<-60: m.box('stucco',u-1.6,u+1.6,W-3,W+1.6,v+sp-1.6,v+sp+1.6)
        if u>5: pier(m,u,V0-2,V1+2)
        if y1-y0>7:
            n=max(1,round((y1-y0)/16))
            for i in range(n): a,b=y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n;beam(m,'trim',(u,a,V0+1),(u,b,V1-1),.2);beam(m,'trim',(u,b,V0+1),(u,a,V1-1),.2);beam(m,'trim',(u,b,V0+1),(u,b,V1-1),.22)
def pier(m,u,v0,v1):
    """battered wall pier across the lift line, from the bed to 7 ft over the water"""
    y0,y1=11.,W+6.8;a,b=2.9,1.6;c=[(u-a,y0,v0-1.2),(u+a,y0,v0-1.2),(u+a,y0,v1+1.2),(u-a,y0,v1+1.2)];d=[(u-b,y1,v0),(u+b,y1,v0),(u+b,y1,v1),(u-b,y1,v1)]
    for i in range(4): k=(i+1)%4;m.poly('stucco',[c[i],c[k],d[k],d[i]],two_sided=True)
    m.poly('stucco2',d,two_sided=True)
def house(m):
    F=82.7;u0,u1,v0,v1=58.,136.,-321.5,-280.5;us=BENT;vs=np.linspace(v0+1,v1-1,4);L=[W+6.8,43.,63.4,F-1]
    m.box('floor',u0,u1,F-1,F,v0,v1);m.box('floor',53.7,78,F-1,F,-323,-282);m.box('stucco2',76,104,63.4,F-1,-318,-286);[WEST(m,-318.1).face('dark',R4(u,u+2.6,69.,71.6),0) or m.box('dark',u,u+2.6,69.,71.6,-318.15,-318.) for u in(82.,88.)]
    for u in us:
        pier(m,u,v0,v1)
        for v in vs: m.cyl('trim',(u,W+6.8,v),(u,F-1,v),.45,seg=6,cap=None)
    for a,b in zip(L[:-1],L[1:]):
        for u in us: beam(m,'trim',(u,b,vs[0]),(u,b,vs[-1]),.25);[(beam(m,'trim',(u,a,p),(u,b,q),.17),beam(m,'trim',(u,b,p),(u,a,q),.17)) for p,q in zip(vs[:-1],vs[1:])]
        for v in(vs[0],vs[-1]): beam(m,'trim',(us[0],b,v),(us[-1],b,v),.25);[(beam(m,'trim',(p,a,v),(q,b,v),.17),beam(m,'trim',(p,b,v),(q,a,v),.17)) for p,q in zip(us[:-1],us[1:])]
    # hipped roof: eave 93.7, top 105.5
    e=(60.,143.,-328.5,-275.);r0,r1,rc,E,A=88.,112.,-301.5,92.6,100.8;c=[(e[0],E,e[2]),(e[1],E,e[2]),(e[1],E,e[3]),(e[0],E,e[3])];p,q=(r0,A,rc),(r1,A,rc)
    for f in([c[0],c[1],q,p],[c[2],c[3],p,q],[c[1],c[2],q],[c[3],c[0],p]): m.poly('roofs',f,two_sided=True)
    m.poly('roofs',[(x,y-.5,z) for x,y,z in c],two_sided=True)
    for a,b in zip(c,c[1:]+c[:1]): m.poly('trim',[a,b,(b[0],E-.7,b[2]),(a[0],E-.7,a[2])],two_sided=True)
    m.box('ebony',92,106,99.,103.8,-306,-297);lathe(m,'ebony',(99,rc),[(.9,103.8),(.9,106.4),(1.9,107.4),(0,109.)],10)
    for u in np.linspace(62,134,7):
        for v in(-320,-282): m.box('trim',u-.35,u+.35,F,E+.4,v-.35,v+.35)
    for v in(-301,): [m.box('trim',u-.35,u+.35,F,E+2,v-.35,v+.35) for u in(82,134)]
    for w,a,b in((WEST(m,v1),62,u1),(WEST(m,v0),62,u1),(Wall(m,'x',u1,1),v0,v1)): rail(w,a,b,F,F+3.4,0,'trim',2.2,hb=.1)
    s=Wall(m,'x',u1,1);s.box('trim',v0,v1,F-1.8,F+1.6,0,.3);S=Wall(m,'x',u1+.32,1);line(S,'SHOOT THE CHUTES',(v0+v1)/2,F,2.2,0,'red',35,-1)
    w=WEST(m,v1);w.box('trim',62,u1,F-1.8,F+1.6,0,.3);line(WEST(m,v1+.32),'SHOOT THE CHUTES',99,F,2.2,0,'red',44)
    m.box('stucco2',108,128,F,E-1,-312,-290);[WEST(m,-289.9).face('dark',R4(x,x+4,F,F+7.5),0) for x in(111,121)]
def boat(m,c,y,sl=0.):
    f=lambda x,h,z:(c[0]+x,y+h+x*sl,c[1]+z);L,B=8.,2.8
    for sg in(-1,1):
        m.poly('trim',[f(L,0,sg*B),f(-L+2,0,sg*B),f(-L,2.6,sg*B),f(L,2.2,sg*B)],two_sided=True)
    m.poly('trim',[f(-L+2,0,-B),f(-L+2,0,B),f(-L,2.6,B),f(-L,2.6,-B)],two_sided=True);m.poly('trim',[f(L,0,-B),f(L,0,B),f(L,2.2,B),f(L,2.2,-B)],two_sided=True);m.poly('wood',[f(L,.5,-B),f(L,.5,B),f(-L+1.6,.5,B),f(-L+1.6,.5,-B)],two_sided=True)
    for x in(-4,-1.5,1,3.5,6): m.box('red',c[0]+x,c[0]+x+.9,y+x*sl+1.2,y+x*sl+1.5,c[1]-B+.1,c[1]+B-.1)
def landing(m):
    P=[(-261,-375),(-261,-353),(-240,-337),(-215,-323.5),(-192,-321.5),(-125,-321.5),(-125,-375)];y=LOW+.2;from shapely.geometry import Polygon as G,Point
    m.poly('deck',[(u,y,v) for u,v in P],two_sided=True);g=G(P)
    for (a,b),(c,d) in zip(P[:-1],P[1:]):
        n=max(1,round(math.hypot(c-a,d-b)/9));m.poly('pile',[(a,y-1.3,b),(c,y-1.3,d),(c,y,d),(a,y,b)],two_sided=True)
        for i in range(n+1): u,v=a+(c-a)*i/n,b+(d-b)*i/n;m.cyl('pile',(u,11,v),(u,y-.1,v),.5,seg=6,cap=None);m.box('trim',u-.2,u+.2,y,y+3.4,v-.2,v+.2)
        for h in(1.7,3.3): beam(m,'trim',(a,y+h,b),(c,y+h,d),.14)
    for u in np.arange(-255,-125,12.):
        for v in np.arange(-370,-322,12.): g.contains(Point(u,v)) and m.cyl('pile',(u,11,v),(u,y,v),.45,seg=5,cap=None)
    a,b=-255.,-162.;v0,v1=-375.,-363.5                        # waiting pavilion along the Esplanade
    for u in np.linspace(a+2,b-2,10):
        for v in(v0+1,v1-.8): m.box('trim',u-.5,u+.5,y,30.6,v-.5,v+.5)
    m.box('trim',a-1.5,b+1,30.2,31.2,v0-1.5,v1+1.5);m.box('roofs',a-1.5,b+1,31.2,32,v0-1.5,v1+1.5);[m.box('wood',u,u+7,y+1.4,y+1.7,-370.5,-368.7) for u in np.arange(a+3,b-8,9)]
    e=(-162.,-126.,-377.,-326.);E,A=28.4,35.;p,q=(-150,A,-359),(-150,A,-332);p2,q2=(-138,A,-359),(-138,A,-332);c=[(e[0],E,e[2]),(e[0],E,e[3]),(e[1],E,e[3]),(e[1],E,e[2])]                    # canvas marquee, "photo, canvas on frame"
    for f in([c[0],c[1],q,p],[c[2],c[3],p2,q2],[c[1],c[2],q2,q],[c[3],c[0],p,p2],[p,q,q2,p2]): m.poly('roofc',f,two_sided=True)
    for i in range(4):
        s,t=c[i],c[(i+1)%4];n=round(math.hypot(t[0]-s[0],t[2]-s[2])/1.6)
        for k in range(n): h=lambda x:(s[0]+(t[0]-s[0])*x/n,E,s[2]+(t[2]-s[2])*x/n);A0,B0=h(k),h(k+1);m.poly('roofc' if k%2 else 'red',[A0,B0,(B0[0],E-1,B0[2]),((A0[0]+B0[0])/2,E-1.4,(A0[2]+B0[2])/2),(A0[0],E-1,A0[2])],two_sided=True)
    for u in(-161,-144,-127):
        for v in(-376,-351,-327): m.cyl('wood',(u,y,v),(u,E,v),.2,seg=6,cap=None)
    for u,h in((-262.6,80),(-240.3,76)): pole(m,(u,-362.6),y,h,None,'trim')
    pole(m,(-218,-364),31,44,1,L=5);m.box('stucco2',-206,-200,y,y+8,-333,-327);m.box('roofs',-207,-199,y+8,y+8.5,-334,-326)
def build(m):
    incline(m);house(m);landing(m);boat(m,(-96,-314),Y(-96)+.5,(80.7-17.4)/248);boat(m,(-236,-306),W-.6)

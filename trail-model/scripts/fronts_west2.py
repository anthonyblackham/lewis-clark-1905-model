"""Stage 4, the rest of the Trail's west side: Fair Japan (75), Haunted Castle (78), Infant Incubators (79), Mirror Maze (113), Venice
passage (66), roast beef stand (67), Land of the Midnight Sun (68), Temple of Mirth (69), Galveston Flood (70), Alaska-Klondike mine (71).
Numbers read with measure.py on japan, rest, castle, inc, sun, mirth, galv, klon, parade, street; 'by eye' where noted. u, y, v feet.
West row looks east: s = u, a viewer has larger u on the left, text dirn = -1."""
import json,math,struct
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Polygon,box,LineString,Point
import shapely.affinity as AF
from kit import *
from kit import EAST,Wall
from furniture import sphere
from fronts_east2 import D,Line,R4,paint,beam,noise
T=lambda w,words,s,y,h,o,mat,wide,**k: line(w,words,s,y,h,o,mat,wide,-1,**k)
def fence(w,c,r,spring,rise,ylow,o,st=.7):
    """striped canvas filling the head of an arch"""
    a=arch(c,r,min(ylow,spring)-1.,spring,rise,24).buffer(0);n=max(4,round(2*r/st))
    for i in range(n): s=c-r+2*r*i/n;paint(w,('awnA','awnB')[i%2],a.intersection(box(s,ylow,s+2*r/n,99)),o)
def dark(w,s0,s1,y0,y1,o,mat='dark'): w.face(mat,R4(s0,s1,y0,y1),o)
def blob(w,c,cy,rx,ry,dp,o,mat,nx,ny,bump=lambda x,y:0.):
    """a modelled face: a bulging oval; x, y run -1..1, x to the viewer's right. Returns paint(shape, material, lift) for its features."""
    z=lambda x,y:o+dp*math.sqrt(max(0,1-min(1,x*x+y*y)))**.8+bump(x,y)
    q=lambda i,j:(lambda y:(lambda x:(x,y))((2*i/nx-1)*math.sqrt(max(0,1-y*y))))(2*j/ny-1)
    for j in range(ny):
        for i in range(nx):
            p=[q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)];p=[a for k,a in enumerate(p) if math.dist(a,p[k-1])>1e-6]
            if len(p)>2: w.m.poly(mat,[w.P(c-a*rx,cy+b*ry,z(a,b)) for a,b in p])
    disc=Point(0,0).buffer(.985,quad_segs=16)
    def put(g,mt,lift=.06):
        g=g.intersection(disc);a,b,e,f=g.bounds;st=.11
        for x in np.arange(a-1e-3,e,st):
            for y in np.arange(b-1e-3,f,st):
                k=g.intersection(box(x,y,x+st,y+st))
                for t in(k.geoms if hasattr(k,'geoms') else [k]):
                    if t.geom_type!='Polygon' or t.area<2e-5: continue
                    v=list(shapely.geometry.polygon.orient(t.simplify(.004)).exterior.coords)[:-1]
                    if len(v)>2: w.m.poly(mt,[w.P(c-u*rx,cy+h*ry,z(u,h)+lift) for u,h in v])
    return put
def EL(a,b,rx,ry): return AF.scale(Point(a,b).buffer(1.,quad_segs=10),rx,ry)
def CV(p,wd):
    """a tapering painted stroke through the points p"""
    q=np.array(p,float);t=np.linspace(0,1,13);k=np.linspace(0,1,len(q));f=np.polyfit(k,q[:,0],2),np.polyfit(k,q[:,1],2);L=np.c_[np.polyval(f[0],t),np.polyval(f[1],t)]
    return shapely.union_all([LineString(L[i:i+2]).buffer(wd*(.35+.65*math.sin(math.pi*(i+.5)/12)),quad_segs=3) for i in range(12)])
G2=lambda x,y,a,b,sx,sy:math.exp(-((x-a)/sx)**2-((y-b)/sy)**2)
IN=lambda x,y,a,b,rx,ry:((x-a)/rx)**2+((y-b)/ry)**2<1
# ------------------------------------------------------------------ Fair Japan
def gable(m,w,c,hw,apex,eave,o,vback,signs=()):
    """Overhanging Japanese gable on a street wall: roof planes, bargeboards with bulbs, ladder of rafter ends, dragon relief"""
    f=.3;P=w.P;k=(apex-eave)/hw
    tri(w,'stucco2',Polygon([(c-hw+2.5,eave),(c+hw-2.5,eave),(c,apex-2.3)]),f)
    for g in(-1,1):
        e=(c+g*(hw+.6),eave-.6*k+.5);a=(c,apex+.5);m.poly('roof',[P(*a,o+.3),P(*e,o+.3),P(*e,-vback),P(*a,-vback)],two_sided=True)
        dn=lambda p,t:(p[0],p[1]-t);m.poly('wood',[P(*dn(a,.5),o+.2),P(*dn(e,.5),o+.2),P(*dn(e,.5),f),P(*dn(a,.5),f)],two_sided=True)
        w.solid('wood',[a,e,dn(e,1.5),dn(a,1.7)],o,o+.35);w.solid('trim',[dn(a,.35),dn(e,.35),dn(e,.75),dn(a,.8)],o+.35,o+.42)
        n=round(math.hypot(hw,apex-eave)/1.15);bulbs(w,[(a[0]+(e[0]-a[0])*(i+.5)/n,a[1]+(e[1]-a[1])*(i+.5)/n-.55) for i in range(n)],o+.42,r=.11)
        for i in range(1,11):
            t=i/11;s,y=a[0]+(e[0]-a[0])*t,a[1]+(e[1]-a[1])*t-.55;w.solid('wood',[(s-.2,y+.2*k*g*-1-.1),(s+.2,y-.2*k*g*-1-.1),(s+.2,y-.2*k*g*-1-.75),(s-.2,y+.2*k*g*-1-.75)],f,o)
    w.box('wood',c-.55,c+.55,apex-.4,apex+1.7,o-1.2,o+.5);w.solid('wood',[(c-1.2,apex+1.1),(c+1.2,apex+1.1),(c+.6,apex+2.3),(c-.6,apex+2.3)],o-1.,o+.55)
    # pent eave across the foot of the gable
    m.poly('roof',[P(c-hw,eave-.2,o),P(c+hw,eave-.2,o),P(c+hw-2,eave+1.2,f),P(c-hw+2,eave+1.2,f)],two_sided=True);w.box('wood',c-hw,c+hw,eave-.75,eave-.15,o-.35,o);w.face('wood',R4(c-hw,c+hw,eave-.75,eave),f+.02);n=round(2*hw/1.1);bulbs(w,[(c-hw+(i+.5)*2*hw/n,eave-.45) for i in range(n)],o,r=.11)
    m.poly('wood',[P(c-hw,eave-.75,o),P(c+hw,eave-.75,o),P(c+hw,eave-.75,0),P(c-hw,eave-.75,0)],two_sided=True)
    # carved dragon, by eye: a coil, wings and a head
    y=eave+(apex-eave)*.33;z=hw/15.;t=[(c+z*(3.9*math.cos(a)*(1-.05*a)),y+z*1.0*math.sin(2*a+.4)) for a in np.linspace(0,math.pi,14)]
    for a,b in zip(t[:-1],t[1:]): m.cyl('band',P(*a,.75),P(*b,.75),.42*z,seg=6,cap=None)
    for g in(-1,1): w.solid('band',[(c,y+.2),(c+g*2.4*z,y+1.6*z),(c+g*1.3*z,y+.5*z)],.4,.8)
    w.box('band',c-.4*z,c+.4*z,y+.5*z,y+1.9*z,.4,1.2)
def japan(m):
    # bazaar
    v=-.5;w=EAST(m,v);S,N,c=-193.,-219.6,-206.5;Y=D(c);W=[(-197.85,3.9),(-205.9,4.),(-214.05,4.2)];sh=(-201.8,-194.7);dr=(-209.4,-203.7);s2=(-218.4,-210.7)
    panel(w,'stucco2',rect(N,S,Y,52.),[rect(a-b/2,a+b/2,46.1,51.) for a,b in W]+[rect(*sh,33.2,41.),rect(*dr,Y,41.),rect(*s2,33.2,41.)],thick=.6)
    for a,b in W: window(w,a,46.1,b,4.9,-.3,(3,3),'wood')
    for s in(S-.35,N+.35,-202.35,-203.1,-210.05): w.box('wood',s-.3,s+.3,Y,41.6,-.1,.12)
    for s in[S-.35,N+.35]+[a+g*(b/2+.25) for a,b in W for g in(-1,1)]: w.box('wood',s-.25,s+.25,45.6,52,-.1,.12)
    for y in(41.3,45.7,50.9): w.box('wood',N,S,y,y+.45,-.1,.13)
    for a,b in(sh,s2):
        w.face('glass',R4(a,b,33.2,41.),-.35);w.box('wood',a,b,32.8,33.3,-.1,.35);[w.box('wood',x-.09,x+.09,33.3,41,-.35,-.15) for x in np.linspace(a,b,3)]
    dark(w,*dr,Y,41.,-3.);[m.poly('shade',[w.P(s,Y,0),w.P(s,41,0),w.P(s,41,-3),w.P(s,Y,-3)],two_sided=True) for s in dr]
    w.box('ebony',dr[0]+.2,dr[1]-.2,38.1,41.3,.05,.4);T(w,'ADMISSION',-206.55,40.4,.95,.44,'trim',4.6);T(w,'FREE',-206.55,38.95,1.1,.44,'trim',2.9)
    for a,b,y in((-200.6,-196,38.),(-200.2,-197,35.)): w.face('trim',R4(a,b,y,y+2.2),-.3);[T(w,x,(a+b)/2,y+1.6-.9*i,.55,-.25,'ebony',(b-a)*.8) for i,x in enumerate(('EMBROIDERIES','AND BEAUTIFUL'))]
    # sign board and the little roof under it
    w.box('ebony',-219.9,-195.9,41.95,45.7,1.1,1.45)
    for a,b,y0,y1 in((-220.05,-195.75,45.55,45.8),(-220.05,-195.75,41.85,42.1),(-196.,-195.75,41.85,45.8),(-220.05,-219.8,41.85,45.8)): w.box('trim',a,b,y0,y1,1.1,1.55)
    T(w,'FAIR JAPAN BAZAAR.',-207.9,43.8,2.25,1.5,'trim',22.2,face='serif');[beam(m,'wood',w.P(s,46.8,0),w.P(s,45.3,1.4),.12) for s in(-196.4,-207.5,-219.2)]
    m.poly('roof',[w.P(S+1.5,41.4,2.4),w.P(N-.6,41.4,2.4),w.P(N-.6,43.2,.1),w.P(S+1.5,43.2,.1)],two_sided=True);w.box('wood',N-.6,S+1.5,41.1,41.4,2.1,2.4);bulbs(w,[(N+i*1.1,41.0) for i in range(25)],2.3,r=.11)
    gable(m,w,c,16.3,67.,51.9,2.6,1.)
    # restaurant
    v=-.1;w=EAST(m,v);S,N,c=-259.4,-289.6,-274.4;Y=D(c);W=[(-265.,4.2),(-274.3,4.2),(-283.4,4.2)]
    panel(w,'stucco2',rect(N,S,Y,52.),[rect(a-b/2,a+b/2,42.9,49.6) for a,b in W]+[rect(-287.3,-261.4,Y+.35,37.8)],thick=.6)
    for a,b in W: window(w,a,42.9,b,6.7,-.3,(4,5),'wood')
    for s in(S-.35,N+.35,-261.,-287.7): w.box('wood',s-.35,s+.35,Y,52. if s in(S-.35,N+.35) else 38.2,-.1,.14)
    for s in[a+g*(b/2+.3) for a,b in W for g in(-1,1)]: w.box('wood',s-.25,s+.25,42.4,52,-.1,.12)
    for y in(37.8,42.4,49.9): w.box('wood',N,S,y,y+.45,-.1,.13)
    w.box('red',-288.1,-260.6,40.25,42.5,.9,1.2);T(w,'FAIR JAPAN RESTAURANT',-274.4,41.38,1.45,1.25,'trim',24.6,face='serif');[w.box('wood',-288.2,-260.5,y,y+.18,.9,1.28) for y in(40.15,42.42)]
    w.box('trim',-289.2,-259.8,38.25,39.95,.3,.6);T(w,'GAMBRINUS BEER 5¢',-273.4,39.12,1.05,.64,'ebony',19.6);T(w,'PER',-285.6,39.45,.42,.64,'ebony',1.2);T(w,'GLASS',-285.6,38.8,.42,.64,'ebony',1.7)
    bulbs(w,[(-289+i*1.0,40.08) for i in range(30)],1.0,r=.11);bulbs(w,[(-289+i*1.0,38.1) for i in range(30)],.4,r=.11)
    for s in(-260.2,-288.7):                                  # beer panels and the round Gambrinus signs
        w.face('trim',R4(s-.75,s+.75,31.2,37.5),.04);[T(w,x,s,y,h,.08,'red',wd) for x,y,h,wd in(('BEER',36.7,.55,1.3),('5¢',34.6,1.3,1.2),('PER',33.2,.4,.9),('GLASS',32.5,.4,1.2))]
        c2=s+(-1.9 if s>-270 else 1.9);[tri(w,mt,Point(c2,36.6).buffer(r),o) for mt,r,o in(('red',.95,.5),('trim',.75,.54),('red',.4,.58))]
    # the open dining room behind
    m.box('floor',-287.4,-261.3,Y,Y+.35,v,v+24);i=EAST(m,v+24);dark(i,-287.4,-261.3,Y,37.9,0,'siding');dark(i,-279.6,-277.,Y,36.4,.05,'wood')
    for s in(-287.4,-261.3): m.poly('siding',[(s,Y,v),(s,37.9,v),(s,37.9,v+24),(s,Y,v+24)],two_sided=True)
    m.poly('shade',[(-287.4,37.9,v),(-261.3,37.9,v),(-261.3,37.9,v+24),(-287.4,37.9,v+24)],two_sided=True);w.box('trim',-274.75,-274.05,Y,37.9,-.9,-.2)
    w.box('trim',-286.,-280.8,Y+.35,33.4,-2.,-.5);w.box('glass',-285.8,-281.,31.6,33.,-.5,-.46);w.box('wood',-286.1,-280.7,33.4,33.6,-2.1,-.4)
    for a in range(5):
        for b in range(2): q=(-283.5+a*4.4 if b else -282.+a*4.2,v+9+7*b);m.cyl('trim',(q[0],33.1,q[1]),(q[0],33.25,q[1]),1.4,seg=12,cap='trim');m.cyl('wood',(q[0],Y+.3,q[1]),(q[0],33.1,q[1]),.14,seg=6,cap=None);[m.box('wood',q[0]+x-.6,q[0]+x+.6,31.9,32.1,q[1]-.6,q[1]+.6) for x in(-2.2,2.2)]
    gable(m,w,c,16.2,68.4,52.,2.6,1.)
    pole(m,(-272.6,-1.2),49,60,'us',L=6.)
    # booths either side of the gate
    for a,b,vv in((-230.3,-219.7,-.5),(-259.2,-248.3,-.1)):
        w=EAST(m,vv);panel(w,'stucco2',rect(a,b,D(a),40.5),[rect(a+1,b-1,33.6,38.6)],thick=.4);dark(w,a+1,b-1,33.6,38.6,-2.5);w.box('wood',a+.6,b-.6,33.2,33.6,-.6,1.4);awning(w,a+.2,b-.2,40.2,.05,37.4,4.,.7)
    # the torii with its two dragons
    c=-240.;v=1.7;P0=30.;Q=[]
    for i in range(33):
        t=2*i/32-1;y=62.3+1.7*abs(t)**2.4;Q.append((c+24.8*t,[(y,-1.9),(y+.9,-2.5),(y+3.+1.1*abs(t)**3,-3.3),(y+3.7+1.2*abs(t)**3,-3.1),(y+4.2+1.2*abs(t)**3,0),(y+3.7+1.2*abs(t)**3,3.1),(y+3.+1.1*abs(t)**3,3.3),(y+.9,2.5),(y,1.9)]))
    for (u0,a),(u1,b) in zip(Q[:-1],Q[1:]):
        for j in range(9): k=(j+1)%9;m.poly('roof' if j in(3,4) else 'wood',[(u0,a[j][0],v+a[j][1]),(u1,b[j][0],v+b[j][1]),(u1,b[k][0],v+b[k][1]),(u0,a[k][0],v+a[k][1])],two_sided=True)
    for g,(u0,a) in((-1,Q[0]),(1,Q[-1])):
        m.poly('wood',[(u0,y,v+z) for y,z in a],two_sided=True);m.poly('wood',[(u0,a[3][0],v-3.1),(u0+g*1.2,a[4][0]+1.5,v),(u0,a[5][0],v+3.1)],two_sided=True)
    bulbs(EAST(m,v-3.3),[(u,a[2][0]-.4) for u,a in Q],0,r=.12)
    for g,s in((1,-231.),(-1,-248.7)):
        lathe(m,'wood',(s,v),[(2.3,P0),(2.3,P0+1.5),(1.95,P0+1.6),(1.75,62.9)],16)
        p=[];n=62                                               # dragon: a tapering coil, head at the top looking at the street
        for i in range(n+1): t=i/n;a=2.6*2*math.pi*t+(0 if g>0 else math.pi);r=2.5+1.6*max(0,.14-t)/.14;p.append((s+r*math.cos(a),35.+21.5*t+.5*math.sin(9*a),v-r*math.sin(a),.28+.75*math.sin(math.pi*min(1,.12+t*.9))**.7))
        for q0,q1 in zip(p[:-1],p[1:]):
            m.cyl('dome2',q0[:3],q1[:3],q0[3],seg=7,cap=None);o=(q0[0]-s,q0[2]-v);L=math.hypot(*o);o=(o[0]/L,o[1]/L);z=q0[3];m.poly('band',[(q0[0]+o[0]*z*.8,q0[1]+z*.6,q0[2]+o[1]*z*.8),(q1[0]+o[0]*z*.8,q1[1]+z*.6,q1[2]+o[1]*z*.8),((q0[0]+q1[0])/2+o[0]*z*1.7,(q0[1]+q1[1])/2+z*1.2,(q0[2]+q1[2])/2+o[1]*z*1.7)],two_sided=True)
        h=(s,57.6,v-3.);[lathe(m,'dome2',(h[0],h[2]-d),[(0,y-r),(r,y-.3*r),(r,y+.3*r),(0,y+r)],8) for d,y,r in((0,57.4,1.1),(1.2,57.1,.85),(2.2,56.8,.6))]
        for x in(-.6,.6): beam(m,'band',(h[0]+x,58.2,h[2]),(h[0]+x*2.2,60.6,h[2]+1.),.16)
        for k in range(3): a=[p[8+k*18][j] for j in range(3)];o=(a[0]-s,a[2]-v);[beam(m,'dome2',a,(a[0]+o[0]*.8+e,a[1]-1.,a[2]+o[1]*.8),.14) for e in(-.5,0,.5)]
    m.box('wood',-251.4,-228.4,55.9,57.5,v-.8,v+.8);m.box('wood',-240.7,-239.1,57.5,62.8,v-.6,v+.6)
    for x in range(4): m.cyl('band',(-241.4+x,57.9+.4*(x%2),v-.9),(-240.4+x,57.9+.4*((x+1)%2),v-.9),.45,seg=6,cap='band')
    w=EAST(m,v-.7);w.box('ebony',-245.6,-233.8,47.9,50.9,0,.35);T(w,'FAIR JAPAN',-239.7,49.4,1.9,.4,'trim',10.4,face='serif');[w.box('trim',-245.7,-233.7,y,y+.2,0,.4) for y in(47.8,50.85)];m.box('wood',-247,-232.8,50.95,51.5,v-.3,v+.3)
# ------------------------------------------------------------------ Haunted Castle
def stones(w,g,holes,y0,h=1.45,L=3.1,o=.03,mat='rock2'):
    """mortar joints of coursed stone over the shape g"""
    for x in holes: g=g.difference(x.buffer(.1))
    a,b,c,d=g.bounds;q=[];y=y0;j=0
    while y<d:
        q.append(box(a,y-.055,c,y+.055));s=a+(L/2 if j%2 else 0)
        while s<c: q.append(box(s-.05,y,s+.05,y+h));s+=L
        y+=h;j+=1
    for r in q:
        k=r.intersection(g)
        for t in(k.geoms if hasattr(k,'geoms') else [k]):
            if t.geom_type=='Polygon' and t.area>.01: p=list(t.exterior.coords)[:-1];w.face(mat,p,o)
def castle(m,T0):
    c=(-133.2,9.5);r=6.9;Y=D(c[0]);seg=28            # on the Sanborn circle; radius from the street, west and far photos
    lathe(m,'rock3',c,[(r+.45,Y),(r+.45,Y+9.5),(r+.15,Y+10.5),(r,Y+18),(r-.1,73.2),(r+.5,74.),(r+1.25,74.5),(r+1.25,75.9),(r-.4,75.9)],seg);lathe(m,'roof',c,[(r-.4,75.),(0,75.)],seg);lathe(m,'rock3',c,[(r-.4,75.9),(r-.4,75.)],seg)
    P=lambda a,y,q:(c[0]+q*math.cos(a),y,c[1]+q*math.sin(a))
    def patch(mat,a0,a1,y0,y1,q,n=1):
        for i in range(n): a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n;m.poly(mat,[P(a,y0,q),P(b,y0,q),P(b,y1,q),P(a,y1,q)],two_sided=True)
    y=Y;j=0
    while y<73:                                                # courses
        q=(r+.5 if y<Y+9.5 else r+.18 if y<Y+18 else r+.05);patch('rock2',0,2*math.pi,y-.06,y+.06,q,seg)
        for k in range(15): a=2*math.pi*(k+.5*(j%2))/15;patch('rock2',a-.007,a+.007,y,y+1.45,q)
        y+=1.45;j+=1
    for k in range(9):                                         # merlons
        a0=2*math.pi*k/9;a1=a0+.42;b=[(a0+(a1-a0)*i/3) for i in range(4)]
        for i in range(3):
            for q in(r-.4,r+1.25): patch('rock3',b[i],b[i+1],75.9,78.4,q)
            m.poly('rock3',[P(b[i],78.4,r-.4),P(b[i+1],78.4,r-.4),P(b[i+1],78.4,r+1.25),P(b[i],78.4,r+1.25)],two_sided=True)
        for a in(a0,a1): m.poly('rock3',[P(a,75.9,r-.4),P(a,75.9,r+1.25),P(a,78.4,r+1.25),P(a,78.4,r-.4)],two_sided=True)
    an=lambda s:-math.pi/2+math.asin((s-c[0])/r)                # angle that shows at u = s from the street
    for s,y0,y1,wd in((c[0]-1.7,63.6,65.9,.13),(c[0]+3.9,47.8,52.3,.09)): a=an(s);patch('rock',a-wd-.05,a+wd+.05,y0-.35,y1+.35,r+.12,2);patch('dark',a-wd,a+wd,y0,y1,r+.17,2)
    # griffin over the door, by eye
    a=an(c[0]+2.6);g=P(a,42.3,r+.8);m.cyl('rock2',(g[0],40.6,g[2]),(g[0]+.5,43.4,g[2]-.3),.5,seg=7,cap='rock2');[m.poly('rock2',[(g[0],42.6,g[2]),(g[0]+x*1.9,44.2,g[2]-.2),(g[0]+x*1.2,41.7,g[2]-.2)],two_sided=True) for x in(-1,1)];beam(m,'rock2',(g[0]+.5,43.4,g[2]-.3),(g[0]+1.1,43.1,g[2]-1.1),.32)
    # front wall and door
    w=EAST(m,0.);dv=lambda k:[(-133.8+x,y) for x,y in((3.7+k,38.9),(1.45+.41*k,41.3+k),(-1.45-.41*k,41.3+k),(-3.7-k,38.9))];A=Polygon([(-137.5,Y),(-130.1,Y),*dv(0)]);W=rect(-157.,-126.7,Y,41.4);panel(w,'rock3',W,[A],thick=1.6);stones(w,W,[A.buffer(1.2)],Y)
    n=10;f=lambda k,i:tuple(np.add(np.multiply(dv(k)[min(int(i/n*3.001),2)],1-(i/n*3-min(int(i/n*3.001),2))),np.multiply(dv(k)[min(int(i/n*3.001),2)+1],i/n*3-min(int(i/n*3.001),2))))
    for i in range(n): w.solid('rock' if i%2 else 'rock4',[f(0,i),f(1.25,i),f(1.25,i+1),f(0,i+1)],-.1,.32)
    for g in(-1,1): [w.box('rock' if j%2 else 'rock4',*sorted((-133.8+g*3.7,-133.8+g*(4.8+.35*(j%2)))),Y+1.45*j,min(38.9,Y+1.45*(j+1)),-.1,.3) for j in range(int((38.9-Y)/1.45)+1)]
    dark(w,-137.6,-130.,Y,41.3,-1.62,'dark');[m.poly('rock2',[w.P(s,Y,-1.6),w.P(s,41,-1.6),w.P(s,41,-6),w.P(s,Y,-6)],two_sided=True) for s in(-137.6,-132.3)]
    for a,b,y in((-141.2,-138.8,44.8),(-144.6,-142.3,43.4),(-147.7,-145.7,43.3),(-150.4,-148.8,43.3),(-152.6,-151.4,43.3),(-157.2,-153.,45.9)): w.box('rock4',a,b,41.4,y,-1.6,.1)
    w.box('rock4',-157.2,-126.6,41.1,41.5,-1.7,.18)
    bulbs(w,along(dv(-.08),.87),.05,r=.11)                      # on the door's slanted sides and flat top
    for a,b,y in((-141.2,None,44.8),(-144.6,-142.3,43.4),(-147.7,-145.7,43.3),(-150.4,-148.8,43.3),(-152.6,-151.4,43.3),(None,-153.,45.9)):      # up the sides of the battlements; two show them, the rest assumed
        for s in(a-.12 if a else None,b+.12 if b else None):
            if s: bulbs(w,[(s,t) for t in np.arange(41.85,min(y,43.6)-.1,.6)],-.2,r=.09)
    for a,b,x in((-146.6,-142.4,('HAUNTED','CASTLE')),(-151.4,-147.2,('A TRIP','TO VENUS'))): Q=Line(m,(b,-2.),(a,-2.));Q.box('trim',0,4.2,Y,Y+2.6,-.08,.08);[line(Q,z,2.1,Y+1.9-.95*i,.7,.12 ,'red',3.6) for i,z in enumerate(x)]
    # platform with stairs and railings behind the wall
    m.box('rock3',-187.6,-137.9,40.8,46.,14.,20.);k=EAST(m,14.)
    for a,b in((-160.,-155.2),(-169.,-162.)): rail(k,a,b,46.,49.4,.0,'trim',gap=2.4)
    for i in range(9): m.box('wood',-155+.75*i,-154.2+.75*i,41+.55*(9-i)-.3,41+.55*(9-i),10.5,13.5)
    for v in(10.4,13.6): beam(m,'trim',(-155,49.,v),(-148.2,44.2,v),.13);beam(m,'trim',(-155,47.6,v),(-148.2,42.8,v),.09)
    # canvas rock: Sanborn's 3-storey box (u -182..-162, v 20..30), which is where OHS bb000408, JWpic-000171 and LoC 2022654047 put it; outline from A2004-002.312.
    # y, south end, north end, street side, back
    nz=noise(5);prof=[(40.9,-157.6,-187.2,16.6,37.5),(47,-158.,-186.6,16.8,36.),(52.,-158.6,-184.5,17.2,35.),(55.2,-159.2,-178.,17.6,34.),(57.2,-159.8,-172.6,18.,33.),(61.,-161.,-170.8,18.4,31.5),(68.,-162.2,-170.4,18.8,29.),(73.5,-163.4,-169.9,19.2,27.5),(77.,-164.6,-169.4,19.8,26.4),(79.,-165.6,-168.8,20.8,25.2)];Ys=np.arange(40.9,79.,1.25);cr=[];N=32
    for y in Ys:
        a,b,f,h=[np.interp(y,[p[0] for p in prof],[p[i] for p in prof]) for i in(1,2,3,4)];row=[]
        for i in range(N): t=2*math.pi*i/N;k=1+.62*nz(8.*math.cos(t)+9,y*.55+7*math.sin(t));e=lambda x:math.copysign(abs(x)**.55,x);row.append(((a+b)/2+(a-b)/2*e(math.cos(t))*(1+.6*(k-1)),y+1.2*nz(i*1.7,y),(f+h)/2+(h-f)/2*e(math.sin(t))*k))
        cr.append(row)
    for j in range(len(cr)-1):
        for i in range(N):
            k=(i+1)%N;q=[cr[j][i],cr[j][k],cr[j+1][k],cr[j+1][i]];mt=('rock','rock3','rock4','rock3')[int(abs(nz(i*.9,j*.8))*17)%4];m.poly(mt,[q[0],q[1],q[2]],two_sided=True);m.poly(mt,[q[0],q[2],q[3]],two_sided=True)
    m.poly('rock2',cr[-1],two_sided=True);k=EAST(m,16.2)
    tri(k,'dark',arch(-162.7,1.2,55.8,60.4),0);m.poly('dark',[(-163.9,55.8,16.3),(-163.9,60.,16.3),(-163.9,60.,19.),(-163.9,55.8,19.)],two_sided=True);ring(k,'rock4',-162.7,1.2,60.4,-1.4,.3,.4,n=10);tri(k,'dark',rect(-161.7,-159.4,46.4,51.4),.0);k.box('rock4',-165.,-159.,55.2,55.7,-1.2,.3)
    for g in(-1,1): k.box('rock3',*sorted((-162.7+g*1.2,-162.7+g*1.75)),55.7,60.4,-1.6,.15)
    # rockwork from the wall round the canted corner to Fair Japan, with the cave mouth
    pts=[(-156.4,0.),(-164.,-.2),(-187.8,7.),(-193.,-1.2)];L=[0]
    for a,b in zip(pts[:-1],pts[1:]): L.append(L[-1]+math.dist(a,b))
    top=lambda s:float(np.interp(s,[0,3,9,14,L[2]-6,L[2],L[3]],[44.6,46.,44.,45.5,49.,52.,53.]));cave=arch(4.6,3.1,Y,36.4,4.2,20)
    ss=np.arange(0,L[3]+.01,L[3]/44);yy=np.linspace(0,1,17);nz=noise(11)
    at=lambda s:(float(np.interp(s,L,[p[0] for p in pts])),float(np.interp(s,L,[p[1] for p in pts])))
    def Q(s,f): y=Y+(top(s)+1.1*nz(s*2.,3.)-Y)*f;x,z=at(s);b=2.3*nz(s,y)+.9*math.sin(s*.9+y*.35)*.6;return (x,y,min(z,z-b*(.25+.75*math.sin(math.pi*min(1,f*.9+.05)))))
    for i in range(44):
        for j in range(16):
            s,f=(ss[i]+ss[i+1])/2,(yy[j]+yy[j+1])/2
            if cave.contains(Point(s,Q(s,f)[1])): continue
            q=[Q(ss[i],yy[j]),Q(ss[i+1],yy[j]),Q(ss[i+1],yy[j+1]),Q(ss[i],yy[j+1])];mt=('rock','rock3','rock4','rock3')[int(abs(nz(i*.8,j*.9))*19)%4];m.poly(mt,q[:3],two_sided=True);m.poly(mt,[q[0],q[2],q[3]],two_sided=True)
    # a string of bulbs along the rock's upper ledge, battlements to Fair Japan: INFERRED (A2004-002.312 shows a pale ledge over the cave, no separate bulbs)
    for s in np.arange(.6,L[3]-.3,1.):
        h=lambda t:np.clip(1-1.5/(top(t)-Y),0,1);near=[Q(t,h(t)) for t in np.clip([s-.8,s-.4,s,s+.4,s+.8],0,L[3])];x=near[2][0];y=float(np.mean([p[1] for p in near]));z=min(p[2] for p in near)-.15
        m.box('bulb',x-.11,x+.11,y-.11,y+.11,z-.11,z+.11)
    lining(m,'dark',-156.6,-164.4,Y,42.5,.9,4.5)
    m.poly('dark',[(-156.6,Y,4.5),(-164.4,Y,4.5),(-164.4,42.5,4.5),(-156.6,42.5,4.5)],two_sided=True)
# ------------------------------------------------------------------ Infant Incubators, Mirror Maze, Venice passage
def incub(m):
    v=7.8;w=EAST(m,v);Y=D(-90);E=41.8;S,N=-56.3,-126.6;G=[(-65.7,-61.4,2),(-73.3,-66.8,3),(-78.6,-74.4,2),(-111.2,-107.4,2),(-118.4,-112.2,3),(-123.5,-119.6,2)];dr=(-100.5,-83.2)
    panel(w,'stucco2',rect(N,S,Y,E),[rect(a,b,36.4,40.5) for a,b,_ in G]+[rect(*dr,Y+.7,39.4)],thick=.6)
    for a,b,n in G:
        w.face('glass',R4(a,b,36.4,40.5),-.35);[w.box('trim',x-.11,x+.11,36.4,40.5,-.35,.05) for x in np.linspace(a,b,n+1)];w.box('trim',a,b,40.4,40.7,-.3,.1);w.box('trim',a,b,38.4,38.55,-.35,-.2)
    for a,b in((-79.2,-60.9),(-124.,-106.9)): w.box('trim',a,b,35.95,36.35,0,.4)
    for a,b in((-78.,-62.2),(-122.7,-107.3)):
        g=box(a,33.6,b,35.4).buffer(.2);paint(w,'band',g,.03);paint(w,'trim',g.buffer(-.1),.06);c=(a+b)/2;T(w,'INFANT INCUBATORS',c,34.85,.8,.09,'ebony',(b-a)*.86);T(w,'WITH LIVING INFANTS',c,34.0,.5,.09,'ebony',(b-a)*.6)
    dark(w,*dr,Y,39.5,-7.,'shade');dark(w,-95.5,-88,Y,38.6,-6.95,'dark');[m.poly('stucco',[w.P(s,Y,-.6),w.P(s,39.5,-.6),w.P(s,39.5,-7),w.P(s,Y,-7)],two_sided=True) for s in dr];m.box('floor',*dr,Y,Y+.7,-1.,15)
    # shingled roof, ridge along the street
    R,rv,bv,ev=50.,17.5,27.3,6.2
    for a,b in(((E,ev),(R,rv)),((R,rv),(E,bv))): m.poly('roof',[(N,a[0],a[1]),(S,a[0],a[1]),(S,b[0],b[1]),(N,b[0],b[1])],two_sided=True)
    for i in range(1,14): t=i/14;y,z=E+(R-E)*t,ev+(rv-ev)*t;m.poly('shade',[(N,y+.05,z),(S,y+.05,z),(S,y+.1,z+.07),(N,y+.1,z+.07)],two_sided=True)
    m.box('roof',N,S,R-.1,R+.25,rv-.25,rv+.25);m.poly('trim',[(N,E-.05,ev),(S,E-.05,ev),(S,E-.05,v),(N,E-.05,v)],two_sided=True);m.box('trim',N,S,E-.35,E+.12,ev-.25,ev);n=int(S-N)//2;bulbs(EAST(m,ev-.25),[(N+1+i*2,E-.45) for i in range(n)],0,r=.1)
    for s in(N,S): m.poly('stucco',[(s,E,v),(s,E,bv),(s,R,rv)],two_sided=True)
    # portico
    a,b=-102.5,-80.2;c=-91.35;f=EAST(m,-.7);F=EAST(m,-1.2);PE,PA=41.6,46.8
    m.box('floor',-102.4,-80.4,Y-.1,Y+.7,-1.2,v);m.box('trim',-102.,-80.7,39.9,41.4,-.7,v);m.box('trim',a,b,41.35,PE+.15,-1.4,v)
    for s in(-82.6,-85.,-97.9,-100.6):
        lathe(m,'trim',(s,0.),[(.72,Y+.7),(.72,Y+1.1),(.52,Y+1.3),(.55,Y+4),(.45,39.2),(.7,39.5)],14);m.box('trim',s-.72,s+.72,39.5,39.95,-.72,.72)
        k=(s,6.9);m.box('trim',k[0]-.4,k[0]+.4,Y+.7,39.9,k[1]-.4,k[1]+.9)
    T(f,'INFANT INCUBATORS',c,40.65,.95,.05,'ebony',14.4,face='serif')
    tri(F,'stucco2',Polygon([(a+1,PE),(b-1,PE),(c,PA-.45)]),-.3);tri(F,'dark',AF.scale(Point(-91.6,43.8).buffer(1.),1.55,.72),-.24);[F.box('trim',-92.9,-90.3,43.35+.3*i,43.45+.3*i,-.24,-.12) for i in range(4)]
    ry=lambda y:ev+(y-E)/(R-E)*(rv-ev)
    for g,e in((-1,a),(1,b)):
        F.solid('trim',[(c,PA+.25),(e+g*.3,PE+.1),(e+g*.3,PE-.3),(c,PA-.45)],-.3,.35);m.poly('roof',[(c,PA+.3,-1.5),(e+g*.4,PE+.12,-1.5),(e+g*.4,PE+.12,ry(PE+.12)),(c,PA+.3,ry(PA+.3))],two_sided=True)
        n=13;bulbs(F,[(c+(e-c)*i/n,PA-.1+(PE-PA-.05)*i/n) for i in range(1,n)],.35,r=.1)
    n=22;bulbs(F,[(a+.6+i*(b-a-1.2)/(n-1),PE-.05) for i in range(n)],.2,r=.1);pole(m,(-97.,10.),45,65.6,'us',L=6.);m.cyl('gold',(-97.,65.6,10.),(-97.,66.1,10.),.3,seg=8,cap='gold')
    # planters with vines
    rs=np.random.RandomState(3)
    for a,b in((-80.,-56.5),(-126.4,-103.)):
        m.box('trim',a,b,Y-.2,Y+1.1,4.5,4.9);m.poly('leaf',[(a,Y+1.,4.9),(b,Y+1.,4.9),(b,Y+1.,v),(a,Y+1.,v)],two_sided=True)
        for s in np.arange(a+.5,b,.8): h=.35+.5*rs.rand();m.cyl('leaf',(s,Y+.9,5.4+rs.rand()*1.6),(s+.2,Y+1.+h,5.5+rs.rand()*1.4),.32,seg=5,cap='leaf')
    for s,h in((-58.3,5.),(-59.7,3.6),(-60.8,4.2),(-79.,5.2),(-80.6,6.),(-104.6,5.6),(-106.,4.4),(-125.2,5.8)):
        for i in range(int(h*2.4)): y=Y+1.2+i*.42;x=s+.35*math.sin(i*1.3+s);m.poly('leaf',[(x-.3,y,v-.08-.1*(i%2)),(x+.3,y+.1,v-.08),(x+.05,y+.55,v-.1)],two_sided=True)
    m.box('trim',-92.8,-90.,Y+.7,Y+4.3,1.,2.6)
def maze(m):
    """seen only end-on in the two parade views: a scrolled gable over one arch, tall flagpoles; outline by eye between measured heights"""
    w=EAST(m,.95);Y=D(-41);c=-41.1;n=14;cv=lambda p,q,k:[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*(t**k)) for t in np.linspace(0,1,n)]
    half=[(15.2,45.),(12.4,45.)]+cv((12.4,45.),(8.4,49.6),2.4)+cv((7.6,49.6),(3.2,53.),.45)+[(3.2,53.)];pts=[(c-x,y) for x,y in half]+[(c+2.6*math.cos(a),53.+1.4*math.sin(a)) for a in np.linspace(math.pi,0,10)]+[(c+x,y) for x,y in half[::-1]]
    g=Polygon([(c-15.2,Y)]+pts+[(c+15.2,Y)]).buffer(0);A=arch(c,4.3,Y,38.6,4.7,24);panel(w,'stucco2',g,[A],thick=1.);ring(w,'trim',c,4.3,38.6,0,.4,.9,4.7,24);bulbs(w,arcpts(c,5.5,38.6,5.9,22),.1)
    q=[(x,y) for x,y in pts]
    for a,b in zip(q[:-1],q[1:]):
        if math.dist(a,b)>.05: w.solid('trim',[a,b,(b[0],b[1]-.55),(a[0],a[1]-.55)],-.2,.4)
    for x in(-9.4,9.4): [ring(w,'trim',c+x,r,47.2,0,.35,.35,n=14,a1=360) for r in(1.6,.7)]
    tri(w,'band',AF.scale(Point(c,49.6).buffer(1.),1.5,1.9),.05);ring(w,'trim',c,1.5,49.6,0,.4,.4,1.9,n=20,a1=360)
    for x in(-13.7,13.7,-7.6,7.6): w.box('trim',c+x-.7,c+x+.7,Y,44.6,0,.35);w.box('trim',c+x-.95,c+x+.95,44.,44.7,0,.55)
    dark(w,c-4.4,c+4.4,Y,43.5,-5);[m.poly('shade',[w.P(s,Y,-1),w.P(s,43.4,-1),w.P(s,43.4,-5),w.P(s,Y,-5)],two_sided=True) for s in(c-4.35,c+4.35)]
    for x,h in((11.,64.),(0.,76.),(-11.,66.)): pole(m,(c+x,1.6),45,h,'us',L=6.)
def venice(m):
    for v,E in((36.2,EAST),(47.5,lambda m,v:Wall(m,'z',v,1))): panel(E(m,v),'photo',rect(-25.9,-.4,D(-13),64.),[arch(-13.1,5.2,D(-13),43.,n=20)],thick=.5)
    A=[(x,y) for x,y in arch(-13.1,5.2,D(-13),43.,n=20).exterior.coords]
    for a,b in zip(A[:-1],A[1:]):
        if abs(a[1]-b[1])+abs(a[0]-b[0])<9: m.poly('photo',[(a[0],a[1],36.2),(b[0],b[1],36.2),(b[0],b[1],47.5),(a[0],a[1],47.5)],two_sided=True)
def beef(m):
    """the finished roast beef stand, set in as it is"""
    b=(Path(__file__).resolve().parents[2]/'roast-beef-model/out/roast_beef.glb').read_bytes();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
    MP=dict(wall='stucco',trim='trim',post='trim',inside='shade',ceil='shade',floor='floor',tile='trim',iron='ebony',fire='red',meat='band',brass='gold',roof='roof',sign='ebony',text='trim',paper='trim',pole='trim',flag='red',flagw='trim',flagb='blue',chair='wood',cloth='trim')
    def acc(i,t,c): a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
    for p in J['meshes'][0]['primitives']:
        I=J['accessors'][p['indices']];ix=acc(p['indices'],np.uint32 if I['componentType']==5125 else np.uint16,1).ravel();X=acc(p['attributes']['POSITION'],np.float32,3)/.3048*[50.9/51.3,1,1]+[-.4,30.2,.7]
        for t in X[ix].reshape(-1,3,3): m.poly(MP[J['materials'][p['material']]['name']],[tuple(map(float,q)) for q in t])
    m.poly('shade',[(49.75,30.7,1.2),(49.75,45.6,1.2),(49.75,45.6,28.5),(49.75,30.7,28.5)],two_sided=True)
# ------------------------------------------------------------------ Midnight Sun, Temple of Mirth
def sun(m):
    w=EAST(m,.6);Y=D(71);c,R,sp,ri=72.9,12.3,36.8,11.3;A=arch(c,R,33.7,sp,ri,40).union(rect(68.,81.9,Y,33.8));TOP=56.6
    panel(w,'stucco',rect(50.5,92.9,Y,TOP),[A],thick=1.2);ring(w,'stucco2',c,R,sp,0,.4,1.,ri,40);bulbs(w,arcpts(c,R+.5,sp,ri+.5,40),.4,r=.12)
    for a,b in((81.9,85.2),(60.6,68.)): w.box('stucco2',a,b,33.6,33.95,-1.4,.3)
    m.box('trim',49.9,93.,57.1,58.7,-1.8,.8);w.box('trim',50.5,92.9,54.9,57.1,0,.3)
    for s in np.arange(52.,93,3.05): w.box('band',s-.4,s+.4,55.6,57.05,.3,1.);w.box('band',s-.4,s+.4,56.3,57.05,1.,2.1)
    ar=lambda k:(lambda t:(c-(R+k)*math.sin(t/(R+k)),sp+(ri+k)*math.cos(t/(R+k))));arctext(w,'LAND OF THE MIDNIGHT SUN',ar(1.75),1.5,.06,'band',-1,38.5)
    for i in range(33):                                        # the sun's rays, painted broken lines
        a=math.radians(12+156*i/32)
        for k in range(5):
            q=R+4.+k*1.15;p=[(c+(q+d)*math.cos(a)+e*math.sin(a),sp+(ri/R)*(q+d)*math.sin(a)-e*math.cos(a)) for d,e in((0,-.09),(.8,-.09),(.8,.09),(0,.09))]
            if all(55.5<x<88.4 and y<50.2 for x,y in p): w.face('band',p,.05)
    bulbs(w,[(55.+i*1.17,50.9) for i in range(30)]+[(s,37+i*1.17) for s in(55.,88.9) for i in range(12)],.0,r=.11);w.box('stucco2',54.4,89.5,51.2,51.45,0,.12)
    # recess: ice blue back cloth, floor, ticket booth
    k=EAST(m,14.);dark(k,60.4,85.4,Y,48.2,0,'sky');k.solid('glass',[(60.4,Y),(85.4,Y),(85.4,36.),(80,38.4),(76,35.6),(71,39.4),(66,36.4),(60.4,38.)],.05,.1)
    X=[(x,y) for x,y in arch(c,R+.2,Y,sp,ri+.2,24).exterior.coords]
    for a,b in zip(X[:-1],X[1:]):
        if a[1]>Y+.1 or b[1]>Y+.1: m.poly('stucco',[(a[0],a[1],1.8),(b[0],b[1],1.8),(b[0],b[1],14),(a[0],a[1],14)],two_sided=True)
    m.box('floor',60.4,85.4,Y-.1,Y+.15,.5,14);m.box('siding',70.4,77.2,Y,35.4,-1.2,1.4);m.box('trim',70.1,77.5,35.4,35.75,-1.5,1.7);[EAST(m,-1.2).box('trim',s-.1,s+.1,Y,35.4,0,.1) for s in(70.5,73.8,77.1)]
def lady(m,w,s,Y):
    w.box('stucco2',s-1.75,s+1.75,Y,34.6,-.5,.5);w.box('trim',s-1.95,s+1.95,34.5,35.0,-.5,.7)
    w.solid('stucco',[(s-1.5,35.),(s+1.5,35.),(s+1.7,37.),(s+.7,38.4),(s-.7,38.4),(s-1.7,37.)],0,.55);tri(w,'dark',arch(s,.5,35.1,35.9,.9,8),.6)
    for g in(-1,1):                                            # hair falling either side, a globe lamp on each side (Sights and Scenes p. 81)
        for i in range(7): a,b=(s+g*(1.55+.12*math.sin(i*1.4)),41.9-i*.72),(s+g*(1.55+.12*math.sin((i+1)*1.4)),41.9-(i+1)*.72);m.cyl('band',w.P(*a,.55),w.P(*b,.55),.42-.03*i,seg=6,cap=None)
        m.cyl('ebony',w.P(s+g*1.8,41.7,0),w.P(s+g*1.8,41.7,.7),.12,seg=6,cap=None);sphere(m,'bulb',w.P(s+g*1.8,41.7,1.),.38,10,6)
    m.cyl('stucco',w.P(s,37.8,.5),w.P(s,39.6,.6),.7,seg=10,cap=None);q=blob(w,s,40.9,1.7,2.35,1.3,.2,'trim',14,16,lambda x,y:.3*G2(x,y,0,-.02,.13,.22)+.1*G2(x,y,0,-.42,.3,.1))
    q(EL(0,0,1,1).difference(EL(0,-.2,.8,.86)).union(EL(-.5,.62,.5,.2)).union(EL(.5,.62,.5,.2)).intersection(box(-1,-.75,1,1)),'band',.12)
    for g in(-1,1): q(EL(g*.33,.16,.17,.05),'ebony');q(CV([(g*.13,.3),(g*.34,.38),(g*.58,.28)],.035),'band')
    q(CV([(-.32,-.36),(0,-.5),(.32,-.36)],.075),'red')
def mirth(m):
    w=EAST(m,.6);Y=D(118);c=117.85;A=[(134.4,4.7,41.,4.1),(117.9,8.,41.9,5.3),(101.3,4.9,40.9,4.1)]
    top=[(142.7,54.6),(140,54.2),(138.6,56.),(136,56.9),(133.6,56.7),(131.4,58.6),(127,59.1),(110,59.1),(108.,59.4),(105.6,58.9),(104.4,57.2),(101.5,57.1),(99.,57.4),(96.2,56.6),(93.,56.8)];top=[(x,y-.7) for x,y in top]
    g=Polygon([(142.7,Y)]+top+[(93.,Y)]);panel(w,'stucco',g,[arch(a,b,Y-.1,s,r,26) for a,b,s,r in A],thick=1.)
    for a,b,s,r in A:
        ring(w,'stucco2',a,b,s,0,.25,.35,r,26);fence(w,a,b,s,r,42.3 if b>6 else 41.9,-.3)
        for x in(a-b,a+b): m.poly('shade',[w.P(x,Y,-1),w.P(x,s+1,-1),w.P(x,s+1,-9),w.P(x,Y,-9)],two_sided=True)
    dark(w,93.2,142.5,Y,48.,-9.);w.box('ebony',115.6,120.2,Y,43.,-8.9,-6.);m.box('trim',113.8,122.2,Y,36.6,3.4,5.8)
    for a,b in((139.,129.8),(125.7,110.),(106.1,96.5)):        # low trellis barriers
        k=EAST(m,2.2);a,b=min(a,b),max(a,b);k.box('wood',a,b,36.,36.3,-.1,.1);k.box('wood',a,b,Y+.5,Y+.8,-.1,.1);n=round((b-a)/2.6)
        for i in range(n): p,q=a+(b-a)*i/n,a+(b-a)*(i+1)/n;[beam(m,'wood',k.P(p,y0,0),k.P(q,y1,0),.09) for y0,y1 in((Y+.6,36.1),(36.1,Y+.6))]
    for s in(141.2,127.8,107.9,94.5): lady(m,w,s,Y)
    def swirl(p,wd,mat):                                       # painted ribbon scrolls
        p=np.array(p,float)-[0,.7];t=np.linspace(0,len(p)-1,len(p)*7);from_=__import__('scipy.interpolate',fromlist=['x']).CubicSpline(np.arange(len(p)),p);q=from_(t)
        f=lambda i:wd*(.25+.75*math.sin(math.pi*min(1,.08+.9*i/len(q))));paint(w,mat,shapely.union_all([LineString(q[i:i+2]).buffer(f(i),quad_segs=3) for i in range(len(q)-1)]).intersection(g.buffer(-.05)).simplify(.04),.03 if mat=='roofs' else .06)
    for p,wd in(([(141.9,51.),(139.,50.3),(137.8,52.),(139.6,53.4),(142.,52.4)],.45),([(142.4,54.),(138.6,53.8),(135.4,55.),(133.,54.2),(134.2,52.8),(136.,53.6)],.5),([(134.,55.8),(130.8,57.6),(127.4,57.9)],.4),([(108.4,57.9),(106.8,56.6),(103.6,55.2),(100.6,56.2),(98.2,54.6),(99.4,53.),(101.2,53.8)],.55),([(100.6,55.4),(97.,55.6),(94.6,53.6),(95.2,51.4),(93.9,49.8)],.55)): swirl(p,wd,'roofs');swirl([(a-.05,b+.1) for a,b in p],wd*.45,'sand')
    rs=np.random.RandomState(8);hole=shapely.union_all([arch(a,b+.5,Y-1,s,r+.5,16) for a,b,s,r in A]+[Point(c,59.1).buffer(9.8),rect(130.5,107,47.1,49.8)])
    for _ in range(80):                                        # crazed plaster
        x,y,a=rs.uniform(94,142),rs.uniform(36.5,56.3),rs.uniform(0,6.3);p=[(x,y)]
        for _ in range(4): a+=rs.uniform(-.8,.8);p.append((p[-1][0]+.9*math.cos(a),p[-1][1]+.9*math.sin(a)))
        k=LineString(p).buffer(.035,cap_style=2,join_style=2).difference(hole).intersection(g.buffer(-.1));paint(w,'sand',k,.02)
    T(w,'TEMPLE OF MIRTH',118.7,48.4,1.9,.12,'band',22.4)
    # the clown: pleated spotted ruff, modelled face, horn
    cy=59.1;R0,R1=4.2,9.0;n=44;P=w.P;f=EAST(m,.6)
    q=lambda r,i:(c+r*math.cos(2*math.pi*i/n),cy+r*math.sin(2*math.pi*i/n),(1.3 if i%2 else 2.1)*(1.25-.4*(r-R0)/(R1-R0)))
    for i in range(n): m.poly('trim' if i%2 else 'stucco2',[P(*q(R0,i)),P(*q(R1,i)),P(*q(R1,i+1)),P(*q(R0,i+1))],two_sided=True)
    rr=[9.7+.35*math.sin(i*2.3)+.2*math.sin(i*5.1) for i in range(n)]
    for i in range(n): a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;w.solid('ebony',[(c+8.7*math.cos(a),cy+8.7*math.sin(a)),(c+rr[i]*math.cos(a),cy+rr[i]*math.sin(a)),(c+rr[(i+1)%n]*math.cos(b),cy+rr[(i+1)%n]*math.sin(b)),(c+8.7*math.cos(b),cy+8.7*math.sin(b))],1.0,2.2)
    w.solid('ebony',[(c+8.9*math.cos(a),cy+8.9*math.sin(a)) for a in np.linspace(0,2*math.pi,33)[:-1]],-.2,1.)
    for r,k,o in((5.6,11,.3),(6.9,15,.8),(8.1,19,.1)):
        for i in range(k): a=2*math.pi*(i+o)/k;x,y=c+r*math.cos(a),cy+r*math.sin(a);z=2.45-.75*(r-R0)/(R1-R0);p=[P(x+.27*math.cos(t),y+.27*math.sin(t),z+.12) for t in np.linspace(0,2*math.pi,9)[:-1]];m.poly('red',p,two_sided=True)
    q=blob(w,c,60.3,4.7,6.,4.3,1.,'stucco2',34,40,lambda x,y:1.5*G2(x,y,0,-.02,.19,.17)+.9*G2(x,y,0,.17,.14,.22)+.45*(G2(x,y,-.45,-.05,.2,.2)+G2(x,y,.45,-.05,.2,.2))+.6*G2(x,y,0,-.31,.4,.12)+.7*G2(x,y,0,-.68,.2,.13)-.35*(G2(x,y,-.36,.27,.16,.09)+G2(x,y,.36,.27,.16,.09)))
    q(box(-1,-1,1,-.42).difference(EL(0,-.12,.74,.5)),'band',.13)
    q(CV([(-.52,-.17),(0,-.39),(.52,-.17)],.135),'red',.12);q(CV([(-.42,-.17),(0,-.35),(.42,-.17)],.06),'trim',.2);q(CV([(-.3,.0),(-.56,-.06),(-.66,-.24)],.018),'band',.08);q(CV([(.3,.0),(.56,-.06),(.66,-.24)],.018),'band',.08)
    for g in(-1,1):
        q(EL(g*.36,.27,.215,.1),'ebony');q(EL(g*.36,.27,.185,.075),'trim',.1);q(EL(g*.34,.265,.07,.07),'ebony',.14);q(CV([(g*.12,.4),(g*.36,.52),(g*.64,.38)],.05),'band')
        q(Polygon([(g*.6,.2),(g*.84,.16),(g*.93,-.05),(g*.84,-.3),(g*.62,-.44),(g*.74,-.2),(g*.72,.02)]),'ebony',.08);q(Polygon([(g*.3,.6),(g*.54,.58),(g*.44,.82)]),'band')
        [q(CV([(g*.16,-.68+.05*k),(g*.26,-.67+.075*k),(g*.36,-.64+.1*k)],.014),'ebony',.1) for k in(-1,0,1)]
    q(EL(0,-.02,.11,.09),'ebony',.12);q(EL(0,-.68,.12,.095),'ebony',.1);q(EL(0,.84,.3,.1),'band')
    a=P(c+.3,64.4,3.7);m.cyl('ebony',a,(a[0],a[1]+.45,a[2]-.1),1.15,seg=12,cap='ebony');lathe(m,'stucco2',(a[0],a[2]),[(.75,64.8),(.6,66.9),(.4,68.7),(0,69.)],10)
    for s in(142.2,93.6): pole(m,(s,.2),D(s),82,None,'ebony')
    for y0,y1 in((79.,72.),(76.,69.),(71.5,64.5)):              # pennant strings between the poles
        L=[(142.2+(93.6-142.2)*t,y0-9.5*t*(1-t)*.6,.2-3.2*math.sin(math.pi*t)*0) for t in np.linspace(0,1,25)]
        if y0<72: L=[p for p in L if not 107<p[0]<129]
        for i,(a,b) in enumerate(zip(L[:-1],L[1:])):
            if abs(a[0]-b[0])>3: continue
            beam(m,'wood',a,b,.04);x=(a[0]+b[0])/2;y=(a[1]+b[1])/2;m.poly(('red','trim','blue')[i%3],[(x-.5,y,.2),(x+.5,y,.2),(x,y-1.1,.0)],two_sided=True)
# ------------------------------------------------------------------ Galveston Flood and shops
def along(L,d):                                                # points every d ft or so along a line
    k=LineString(L);n=max(1,round(k.length/d));return [k.interpolate(i/n,normalized=True).coords[0] for i in range(n+1)]
def lining(m,mat,a,b,y0,y1,v0,v1,lid=True):
    for s in(a,b): m.poly(mat,[(s,y0,v0),(s,y1,v0),(s,y1,v1),(s,y0,v1)],two_sided=True)
    if lid: m.poly(mat,[(a,y1,v0),(b,y1,v0),(b,y1,v1),(a,y1,v1)],two_sided=True)
def shop(m,a,b,top,cor,s0,s1,words,awn):
    w=EAST(m,.6);Y=D((a+b)/2);panel(w,'stucco2',rect(a,b,Y,top),[rect(a+1.1,b-1.1,Y+.2,s0-1.2)],thick=.6);w.box('trim',a,b,cor,top,0,.9);w.box('trim',a,b,cor-.4,cor,0,.45);w.box('ebony',a+.2,b-.2,s0,s1,0,.15);w.box('trim',a,b,s0-.8,s0-.25,0,.9)
    for x,y,h,wd in words: T(w,x,(a+b)/2,y,h,.2,'trim',wd)
    dark(w,a+.8,b-.8,Y,s0-.9,-6.,'shade');lining(m,'shade',a+.8,b-.8,Y,s0-.9,1.21,6.6);[m.poly('wood',[w.P(s,Y,-.6),w.P(s,s0-1.2,-.6),w.P(s,s0-1.2,-6),w.P(s,Y,-6)],two_sided=True) for s in(a+1.1,b-1.1)];w.box('wood',a+1.1,(a+b)/2+1.4,Y,Y+3.4,-2.5,-.6);w.box('trim',a+1.,(a+b)/2+1.5,Y+3.4,Y+3.6,-2.7,-.3)
    for i in range(3): w.box('wood',a+1.4,b-1.4,Y+5.+1.6*i,Y+5.12+1.6*i,-5.9,-5.2);[w.box(('red','gold','blue','trim')[(j+i)%4],a+1.8+j*.9,a+2.3+j*.9,Y+5.12+1.6*i,Y+6.+1.6*i,-5.8,-5.4) for j in range(int((b-a-3.4)/.9))]
    if awn: awning(w,a+.8,b-.8,s0-1.3,.05,s0-3.6,4.2,.8)
def galveston(m):
    v=.6;w=EAST(m,v);Y=33.;S,N,c=203.8,156.4,180.1;WN=[199.4,192.3,168.9,161.9];cv=[(c+11.6,72.7),(c+9.6,73.1),(c+7.6,74.6),(c+6.,76.6),(c+4.,78.),(c,78.7)]
    pts=[(S,72.7)]+cv+[(2*c-x,y) for x,y in cv[:-1][::-1]]+[(N,72.7)];A=arch(181.5,5.2,Y,44.6,n=26);niche=arch(c+.4,2.9,57.,59.2,3.1,18)
    panel(w,'stucco2',Polygon([(S,43.)]+pts+[(N,43.)]),[A,niche]+[rect(s-1.1,s+1.1,53.4,59.6) for s in WN],thick=.9)
    for a,b in zip(pts[:-1],pts[1:]): w.solid('trim',[a,b,(b[0],b[1]-.55),(a[0],a[1]-.55)],-.9,.55);w.solid('trim',[(a[0],a[1]-.55),(b[0],b[1]-.55),(b[0],b[1]-1.),(a[0],a[1]-1.)],-.1,.25)
    for a,b in((187.4,S+2.6),(N-1.6,172.6)):                      # broken cornices on brackets
        for y0,y1,o in((67.6,68.3,2.4),(67.,67.6,2.),(64.4,65.,.5)): w.box('trim',a,b,y0,y1,0,o)
        n=round((b-a)/1.9)
        for i in range(n): s=a+.9+i*(b-a-1.8)/(n-1);w.solid('trim',[(s-.32,67),(s+.32,67),(s+.32,65.6),(s-.32,65.6)],0,1.8);w.box('trim',s-.28,s+.28,64.9,65.7,0,.9)
    for s in WN:
        window(w,s,53.4,2.2,6.2,-.5,(1,2));w.box('trim',s-2.1,s+2.1,52.7,53.3,0,.8);[w.box('trim',s+g*1.6-.25,s+g*1.6+.25,51.4,52.7,0,.55) for g in(-1,1)];[w.box('trim',s+g*1.45-.22,s+g*1.45+.22,53.3,59.9,0,.25) for g in(-1,1)]
        w.box('trim',s-2.1,s+2.1,59.9,60.4,0,.7);g=1 if s>c else -1;w.solid('trim',[(s-2.1,60.4),(s+2.1,60.4),(s+1.2,61.2),(s+.55,62.6),(s-.55,62.6),(s-1.2,61.2)],0,.4);tri(w,'stucco',Point(s,61.4).buffer(.45),.45)
    # niche with a half-bowl balcony
    ring(w,'trim',c+.4,2.9,59.2,0,.5,.9,3.1,18);dark(w,c-3,c+3.8,56.8,62.6,-1.6,'shade');pr=[(0,53.2),(.8,53.5),(2.3,54.8),(3.7,56.5),(4.2,57.6),(4.35,58.4),(4.35,59.),(4.0,59.)];q=(c+.4,v)
    for (r0,y0),(r1,y1) in zip(pr[:-1],pr[1:]):
        for i in range(14): a,b=-math.pi*i/14,-math.pi*(i+1)/14;m.poly('trim',[(q[0]+r*math.cos(t),y,q[1]+r*.85*math.sin(t)) for r,y,t in((r0,y0,a),(r1,y1,a),(r1,y1,b),(r0,y0,b)) if r>.01 or t==a],two_sided=True)
    m.poly('floor',[(q[0]+4*math.cos(-math.pi*i/14),58.2,q[1]+3.4*math.sin(-math.pi*i/14)) for i in range(15)],two_sided=True)
    for g in(-1,1):                                            # long scrolls falling beside the niche; plaster drops above, by eye
        L=[(c+.4+g*x,y) for x,y in((3.9,63.4),(5.2,61.5),(5.,58.6),(4.6,56.),(5.2,53.),(6.3,50.6),(6.,48.6))]
        for a,b in zip(L[:-1],L[1:]): m.cyl('trim',w.P(*a,.1),w.P(*b,.1),.42,seg=6,cap='trim')
        bulbs(w,along(L,1.25),.5)
        for x,y0,y1 in((4.,65.5,72.),): w.solid('stucco',[(c+g*x-.5,y1),(c+g*x+.5,y1),(c+g*x+.25,y0),(c+g*x-.25,y0)],0,.35);w.box('trim',c+g*x-.7,c+g*x+.7,y1,y1+.5,0,.5)
    tri(w,'stucco',AF.scale(Point(c,65.6).buffer(1.),1.6,1.1),.3);ring(w,'trim',c,1.6,65.6,0,.45,.35,1.1,n=18,a1=360)
    # the lit outline (day close-ups): a tall spike over the niche, and a peak over the entrance arch
    w.solid('trim',[(c+.4-2.3,62.8),(c+.4+2.3,62.8),(c+.4+.35,75.6),(c+.4-.35,75.6)],0,.9)
    for g in(-1,1): bulbs(w,along([(c+.4+g*.25,75.4),(c+.4+g*2.2,63.)],1.25),.9);bulbs(w,along([(181.5+g*.5,53.6),(181.5+g*4.4,50.6),(181.5+g*7.1,45.9)],1.25),.45);w.solid('trim',[(181.5+g*.2,54.),(181.5+g*4.7,51.),(181.5+g*4.3,50.4),(181.5+g*.2,53.2)],0,.45);w.solid('trim',[(181.5+g*4.7,51.),(181.5+g*7.5,45.8),(181.5+g*6.8,45.8),(181.5+g*4.3,50.4)],0,.45)
    bulbs(w,arcpts(181.5,4.95,44.6,n=15),.7);bulbs(w,arcpts(c+.4,2.75,59.2,2.95,9),.1)
    # entrance arch and the two porches of square piers
    ring(w,'trim',181.5,5.2,44.6,0,1.1,1.5,n=26);ring(w,'stucco',181.5,5.5,44.6,1.1,1.25,.7,n=26);w.solid('trim',[(180.4,49.),(182.6,49.),(183.6,51.6),(181.5,53.),(179.4,51.6)],0,1.5)
    for a,b in((187.,S+.3),(N-.3,176.)):
        w.box('trim',a,b,43.3,43.9,-.4,1.);w.box('stucco2',a,b,43.9,45.,-.4,.7);w.box('trim',a,b,45.,45.7,-.4,1.3);[w.box('trim',s,s+.35,44.55,45.,.7,1.05) for s in np.arange(a+.3,b-.4,.95)]
    for a,b in((201.9,204.),(195.2,198.1),(187.4,190.3),(173.3,176.),(165.6,168.4),(156.2,159.)): w.box('stucco2',a,b,Y-1,43.3,-.9,.6);w.box('trim',a-.25,b+.25,Y-1,Y+2.2,-1.1,.85);w.box('trim',a-.2,b+.2,42.5,43.3,-1.1,.8)
    for y in(Y,): m.box('floor',N,S,y-.9,y+.1,v,v+14)
    bulbs(w,[(s,43.12) for a,b in((190.8,194.8),(198.5,201.5),(159.4,165.2),(168.8,172.9)) for s in np.arange(a,b,1.15)],.2)      # hanging under the porch lintels
    lining(m,'stucco',N+.65,S-.65,32.,43.35,v+.95,v+14,False);k=EAST(m,v+14);dark(k,N,S,32,50,0,'shade');dark(k,177.5,185.5,33,44,.05,'dark');[dark(k,s-1.6,s+1.6,33,41,.05,'wood') for s in(196,166)];m.poly('stucco',[(N,43.4,v),(176.3,43.4,v),(176.3,43.4,v+14),(N,43.4,v+14)],two_sided=True);m.poly('stucco',[(186.7,43.4,v),(S,43.4,v),(S,43.4,v+14),(186.7,43.4,v+14)],two_sided=True)
    X=list(arch(181.5,5.2,43.,44.6,n=20).exterior.coords)
    for a,b in zip(X[:-1],X[1:]):
        if abs(a[0]-b[0])<4: m.poly('stucco',[(a[0],a[1],v+.9),(b[0],b[1],v+.9),(b[0],b[1],v+14),(a[0],a[1],v+14)],two_sided=True)
    for s in(194.75,166.2): w.box('ebony',s-5.4,s+5.4,46.3,48.4,.1,.4);T(w,'THE GREAT GALVESTON FLOOD',s,47.7,.85,.44,'trim',9.8);T(w,'A REPRODUCTION OF THE DISASTER',s,46.75,.5,.44,'trim',8.6) if 0 else w.box('trim',s-4.6,s+4.6,46.65,46.72,.4,.44)
    w.box('band',185.,187.,Y+.1,Y+4.,-3.,-1.);w.box('trim',184.8,187.2,Y+4.,Y+4.2,-3.2,-.8)
    for s,t in((203.6,96.),(187.6,97.),(172.6,97.),(156.6,96.)): m.cyl('gold',(s,72.8,1.),(s,74.2,1.),.75,seg=10,cap='gold');pole(m,(s,1.),73,t);m.cyl('gold',(s,t,1.),(s,t+.7,1.),.4,seg=8,cap='gold')
    shop(m,203.85,217.55,49.4,48.4,44.9,48.,[('Hazelwood',47.1,1.3,7.6),('ICE CREAM',45.6,.85,5.6)],False);bulbs(w,[(s,43.5) for s in np.arange(205.6,216.4,1.15)],-.3);shop(m,142.75,156.35,48.2,47.,43.9,46.7,[('WHORLEY',46.05,.8,5.6),('CIGARS',44.8,1.15,7.)],True)
# ------------------------------------------------------------------ Alaska-Klondike placer mine
KP=[(319.5,71.),(300.4,81.4),(269.,84.8),(237.4,81.4),(217.6,71.)]       # gambrel, read on klon and parade
def klondike(m):
    v=.6;w=EAST(m,v);Y=33.4;A=[(314.4,4.2,4.5),(303.8,4.4,4.6),(292.6,4.2,4.5),(281.2,4.3,4.5),(267.9,6.8,6.4),(255.3,4.1,4.5),(244.5,4.2,4.5),(233.8,4.,4.5),(222.9,3.7,4.5)];sp=42.8;W4=[299.2,276.5,255.4,235.4];V3=[281.4,268.1,255.6]
    panel(w,'stucco',Polygon([(319.5,Y)]+KP+[(217.6,Y)]),[arch(a,r,Y,sp,h,22) for a,r,h in A]+[rect(s-2.3,s+2.3,61.8,67.3) for s in W4]+[rect(s-1.9,s+1.9,53.1,56.8) for s in V3],thick=1.)
    for a,r,h in A: ring(w,'stucco2',a,r,sp,0,.2,.6,h,22)
    for a,r,h in A:                                             # bulbs round the arches and down their sides, and a sparser row inside
        n=round(math.pi*(r+h)/2/1.2);bulbs(w,arcpts(a,r+.3,sp,h+.3,n)+[(a+g*(r+.3),y) for g in(-1,1) for y in np.arange(sp-1.2,35,-1.2)],.2);bulbs(w,arcpts(a,r-.25,sp,h-.25,max(6,n//2)),-.6,r=.1)
    bulbs(w,along([(a,y-.75) for a,y in KP],1.27),.3);bulbs(w,[(x,y) for x in(319.2,217.9) for y in np.arange(69.,35,-1.27)],.05)
    for a,r,h in A[:4]+A[5:]: fence(w,a,r,sp,h,44.2,-.25)
    for s in W4: window(w,s,61.8,4.6,5.5,-.5,(2,2));awning(w,s-2.7,s+2.7,68.,.05,66.3,1.7,.7,.5)
    for s in V3: window(w,s,53.1,3.8,3.7,-.5,(3,2));awning(w,s-2.3,s+2.3,57.4,.05,56.1,1.4,.6,.5)
    T(w,'ALASKA-KLONDIKE EXHIBIT',268.8,78.1,2.4,.07,'ebony',57.6);T(w,'PLACER MINE IN OPERATION',270.3,72.6,3.1,.07,'ebony',69.8);T(w,'$10,000. CLEAN-UP PURE GOLD DUST.',269.3,60.,2.2,.07,'ebony',96.,face='serif')
    for s,x in((303.5,('FAIRY FLOSS CANDY','MADE OF PURE SUGAR  10¢ BOX')),(289.,('CREAM PUFF TAFFIES','ELECTRIC CANDY PULLER'))): [T(w,z,s,52.6-1.1*i,.7,.07,'ebony',10.2) for i,z in enumerate(x)]
    for (a,r,h) in A[:4]+A[5:]: w.box('wood',a-r,a+r,Y,37.6,-1.4,-.4);w.box('trim',a-r,a+r,37.6,37.9,-1.7,-.2)
    w.box('wood',277.,319.,Y,37.4,.3,2.4);w.box('trim',276.8,319.2,37.4,37.7,.1,2.7)
    dark(w,217.8,319.3,Y,50,-10.,'dark');lining(m,'shade',218.3,318.4,Y,50.,1.65,10.6);m.box('floor',217.6,319.5,Y+.05,Y+.15,v,v+11)
    # south side: a row of arches under a row of windows
    s=Wall(m,'x',319.5,1);vs=[7.+14.25*i for i in range(11)];ys=34.5;H=71.
    panel(s,'stucco',rect(.6,152.9,ys-.6,H),[arch(a,4.7,ys,41.5,4.9,18) for a in vs if a<150]+[rect(a-1.7,a+1.7,61.4,65.3) for a in vs],thick=1.)
    for a in vs: ring(s,'stucco2',a,4.7,41.5,0,.2,.55,4.9,18);window(s,a,61.4,3.4,3.9,-.5,(2,2))
    dark(s,.6,152.8,ys-.5,50,-9.);s.box('trim',.6,153,70.4,71.,0,1.2)
    e=.9
    for (a,ya),(b,yb) in zip(KP[:-1],KP[1:]): w.solid('trim',[(a,ya+.35),(b,yb+.35),(b,yb-.3),(a,ya-.3)],0,e)
    for q,t,f in(((319.2,1.2),92,None),((269.,1.2),103,'us'),((217.9,1.2),92,None)): pole(m,q,71,t,f)
def build(m,cas_t): japan(m);castle(m,cas_t);incub(m);maze(m);venice(m);beef(m);sun(m);mirth(m);galveston(m);klondike(m)

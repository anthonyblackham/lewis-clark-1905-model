"""Stage 3, the rest of the Trail's east side: Streets of Cairo (60), White Swan / Cascades / Baltimore Fire (61), toilets and
Darkness and Dawn (62), Diving Elk (63), Trip to Niagara Falls (64). Numbers read with measure.py on cairo, casc, elk, parade, street,
street1, camels, north; 'by eye' where noted. u, y, v feet."""
import math,random
import numpy as np
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
import shapely.affinity as AF
from kit import *
from kit import EAST,WEST,NORTH,Wall
D=lambda u: float(np.interp(u,[20,150,330],[30,32,35]))
class Line:
    """A wall on any line a -> b; s runs from a, o stands out to the side a viewer reading left to right looks from."""
    def __init__(self,m,a,b): self.m=m;self.a=np.array(a,float);d=np.subtract(b,a);self.L=float(np.hypot(*d));self.d=d/self.L;self.nn=np.array([-self.d[1],self.d[0]])
    def P(self,s,y,o): q=self.a+self.d*s+self.nn*o;return (q[0],y,q[1])
    def face(self,mat,pts,o=0.): self.m.poly(mat,[self.P(s,y,o) for s,y in pts],two_sided=True)
    def solid(self,mat,pts,o0,o1):
        self.face(mat,pts,o1)
        for (a,b),(c,e) in zip(pts,pts[1:]+pts[:1]): self.m.poly(mat,[self.P(a,b,o0),self.P(c,e,o0),self.P(c,e,o1),self.P(a,b,o1)],two_sided=True)
    def box(self,mat,s0,s1,y0,y1,o0,o1): self.solid(mat,[(s0,y0),(s1,y0),(s1,y1),(s0,y1)],o0,o1);self.face(mat,[(s0,y0),(s1,y0),(s1,y1),(s0,y1)],o0)
R4=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
def paint(w,mat,g,o):
    for a in (g.geoms if hasattr(g,'geoms') else [g]):
        if a.geom_type=='Polygon' and a.area>.02: tri(w,mat,a,o)
def stripes(w,s0,s1,y0,y1,h,o=.06,mat='ablaq'):
    y=y0
    while y<y1: w.face(mat,R4(s0,s1,y,min(y+h,y1)),o);y+=2*h
def beam(m,mat,a,b,t=.3):
    m.cyl(mat,a,b,t,seg=4,cap=None)
def parch(c,r,y0,spring,rise,n=10):
    """pointed arch"""
    L=[(c-r+r*(1-math.cos(t))*1.0,spring+rise*math.sin(t)) for t in np.linspace(0,math.pi/2,n)];Q=[(2*c-x,y) for x,y in L[::-1]][1:]
    return Polygon([(c-r,y0)]+L+Q+[(c+r,y0)])
def figure(w,s,y0,h,o,mat='band',mat2='gold',face=1):
    """a standing Egyptian, by eye"""
    f=lambda p:[(s+face*x*h,y0+y*h) for x,y in p]
    for mt,p in((mat,[(-.1,0),(.12,0),(.1,.42),(-.08,.42)]),(mat2,[(-.13,.3),(.13,.3),(.08,.55),(-.08,.55)]),(mat,[(-.11,.55),(.11,.55),(.17,.78),(-.17,.78)]),(mat,[(-.06,.8),(.08,.8),(.08,.94),(-.06,.94)]),(mat2,[(-.09,.9),(.07,.9),(.03,1.02),(-.07,1.02)]),(mat,[(.15,.77),(.34,.6),(.32,.56),(.12,.7)])): w.face(mt,f(p),o)
def pylon(m):
    c=-39.3;vf=-56.5;vb=-75.6;Y0=30.;w=WEST(m,vf);hb,ht,TY=19.9,10.9,64.7;hw=lambda y:hb+(ht-hb)*(y-Y0)/(TY-Y0);dc=c-.1;dh=7.2;DT=50.2
    panel(w,'stucco',Polygon([(c-hb,Y0),(c+hb,Y0),(c+ht,TY),(c-ht,TY)]),[rect(dc-dh,dc+dh,Y0,DT)],thick=vf-vb,reveal='stucco2',back='stucco')
    for y0,y1,mt in((38.7,39.5,'band'),(55.3,59.8,'red'),(46.9,47.7,'band')):
        if mt=='red' : w.face(mt,[(c-hw(y0)+.7,y0),(c+hw(y0)-.7,y0),(c+hw(y1)-.7,y1),(c-hw(y1)+.7,y1)],.08)
        else:
            for sg in(-1,1): w.face(mt,[(c+sg*(dh+1.2),y0),(c+sg*(hw(y0)-.7),y0),(c+sg*(hw(y1)-.7),y1),(c+sg*(dh+1.2),y1)],.08)
    line(w,'BEAUTIFUL ORIENT',c,58.2,1.5,.14,'trim',20.4);line(w,'STREETS OF CAIRO',c+1.2,56.4,1.25,.14,'trim',14);line(w,'AND',c-7.6,56.4,.8,.14,'trim',2.)
    for sg in(-1,1):                                           # checked angle strips, door jamb strips
        for i in range(24):
            a,b=Y0+4+(TY-Y0-4)*i/24,Y0+4+(TY-Y0-4)*(i+1)/24;w.face('band' if i%2 else 'trim',[(c+sg*hw(a),a),(c+sg*(hw(a)-.6),a),(c+sg*(hw(b)-.6),b),(c+sg*hw(b),b)],.07)
        for i in range(12): y=Y0+3+1.6*i;w.face('band',R4(dc+sg*(dh+.25),dc+sg*(dh+1.05),y,y+1.2),.07);w.face('gold',R4(dc+sg*(dh+.45),dc+sg*(dh+.85),y+.2,y+.7),.1)
        figure(w,c+sg*11.6,40.,6.4,.09,face=-sg);figure(w,c+sg*10.6,48.,5.8,.09,face=-sg)
        t=c+sg*10.45;w.face('stucco2',R4(t-3,t+3,36.8,38.1),.09);line(w,'Admission 10¢',t,37.45,.6,.13,'dark',5.);tri(w,'dark',arch(t,1.15,34.2,35.4,n=8),.09);ring(w,'band',t,1.15,35.4,.0,.14,.22,n=8);w.box('wood',t-1.6,t+1.6,33.9,34.15,0,.8)
        for j,y in enumerate((31.9,33.8,36.)):                                  # painted ashlar
            w.face('shade',R4(*sorted((c+sg*(dh+.2),c+sg*(hw(y)-.2))),y,y+.08),.07)
            for k in range(3): s=c+sg*(dh+2.+k*4+2*(j%2)); s<c+hw(y) and s>c-hw(y) and w.face('shade',R4(s,s+.08,y-1.9,y),.07)
    w.box('band',dc-dh-.1,dc+dh+.1,51.6,51.9,0,.1);w.face('stucco2',R4(dc-dh,dc+dh,52,55.2),.07)
    for i in range(6): figure(w,dc-6+i*2.3,52.2,2.6,.1,face=1 if i<3 else -1)
    for i in range(15): s=dc-6.8+i*.97;w.face('band',R4(s-.05,s+.05,50.6,51.5),.08);w.face('band',R4(s-.18,s+.18,50.4,50.75),.09)
    paint(w,'gold',Polygon([(c+.95*math.cos(t),62.1+.95*math.sin(t)) for t in np.linspace(0,2*math.pi,18)]),.12)                    # winged disc
    for sg in(-1,1):
        for i in range(9): x=.9+i*.6;w.face('blue' if i%2 else 'band',[(c+sg*x,62.9-.05*i),(c+sg*(x+.55),62.9-.06*i),(c+sg*(x+.4),60.9+.13*i),(c+sg*(x-.05),60.75+.13*i)],.1)
        x=c+sg*8.6;w.face('band',R4(x-.2,x+.2,60.4,62.2),.1);w.face('band',R4(x-.75,x+.75,61.7,62.1),.1);paint(w,'band',arch(x,.45,62.2,62.8,n=8),.1)
    # cavetto: grows out and up on all four sides
    H=lambda t:(ht+5.5*(1-math.cos(t*math.pi/2)),TY+5.*math.sin(t*math.pi/2),8.6*(1-math.cos(t*math.pi/2)));N=7;cb,cf=vb+2.6,vf
    q=lambda t:(lambda h,y,o:[(c-h,y,cf+o),(c+h,y,cf+o),(c+h,y,cb-o*.55),(c-h,y,cb-o*.55)])(*H(t))
    for i in range(N):
        a,b=q(i/N),q((i+1)/N)
        for j in range(4): m.poly('band',[a[j],a[(j+1)%4],b[(j+1)%4],b[j]],two_sided=True)
    for k in range(17):                                         # painted lotus arches as pale ribs, front and N and S faces
        f=(k+.5)/17
        for t0,t1,tw in((0,.75,.16),):
            for sd in(0,1,3):
                g=lambda t,df:(lambda h,y,o:((c-h+2*h*(f+df),y-.06,cf+o+.06) if sd==0 else ((c+h+.06 if sd==1 else c-h-.06),y-.06,cf+o-(cf-cb+1.55*o)*(f+df))))(*H(t))
                for i in range(4): a,b=t0+(t1-t0)*i/4,t0+(t1-t0)*(i+1)/4;m.poly('stucco2',[g(a,-.012),g(a,.012),g(b,.012*(1-i/5)),g(b,-.012*(1-i/5))],two_sided=True)
    h,y,o=H(1);m.box('trim',c-h-.3,c+h+.3,y,y+.7,cb-o*.55-.3,cf+o+.3);m.box('roof',c-h,c+h,y+.7,y+.8,cb-o*.55,cf+o)
    # bulbs (UO b228 00112): round the cornice, up its corner ridges, and down the front corners as far as the shops' cornices, where they stop
    n=round(2*h/1.33);bulbs(WEST(m,cf+o+.3),[(c-h+2*h*(i+.5)/n,y+.35) for i in range(n)],0,r=.1)
    z0,z1=cb-o*.55-.3,cf+o+.3;n=round((z1-z0)/1.33)
    for sg in(-1,1): bulbs(Wall(m,'x',c+sg*(h+.3),sg),[(z0+(z1-z0)*(i+.5)/n,y+.35) for i in range(n)],0,r=.1)
    dot=lambda x,y,z,r=.1:m.box('bulb',x-r,x+r,y-r,y+r,z-r,z+r)
    for sg in(-1,1):
        for t in np.linspace(.1,.93,8): hh,yy,oo=H(t);dot(c+sg*(hh+.08),yy-.12,cf+oo+.08)
        for yy in np.arange(TY-.2,50.7,-1.25): dot(c+sg*(hw(yy)+.08),yy,cf+.1)
def sidewalls(m):
    """The Trail shops either side of the pylon: painted cornice, striped awnings (Macedonian Bazaar N, Candy S)."""
    for a,b,v,T,ops,nm in((-143.6,-58.,-66.35,51.6,[(-142,-120),(-118,-92),(-90,-62.2)],['ORIENTAL GOODS','TURKISH COFFEE','MACEDONIAN BAZAAR.']),(-20.8,9.6,-65.55,52.8,[(-15.,8.6)],['CANDY.'])):
        w=WEST(m,v);w.face('stucco',R4(a,b,30,T-1.2),.08);w.solid('band',R4(a,b,T-4.2,T-1.2),0,.5);w.box('trim',a,b,T-1.2,T,0,1.7);bulbs(w,[(x,T-.6) for x in np.arange(a+.7,b,1.4)],1.7,r=.1);w.face('stucco2',R4(a,b,T-6.,T-4.2),.12)
        for i in range(int((b-a)/1.6)): s=a+.8+i*1.6;paint(w,'gold' if i%2 else 'trim',parch(s,.62,T-3.9,T-3.,1.3,5),.55);w.face('band',R4(s-.25,s+.25,T-5.4,T-4.5),.16)
        for (s0,s1),t in zip(ops,nm):
            w.face('dark',R4(s0,s1,30,41.5),.14);w.box('wood',s0+1,s1-1,30,33.4,.2,3.);ah=42.6 if a<-60 else 40.4;awning(w,s0,s1,ah,.2,ah-4.4,7.6,1.4,1.5,('trim','red'));w.box('red',s0,s1,ah-5.3,ah-4.3,7.62,7.72);line(w,t,(s0+s1)/2,ah-4.8,.8,7.78,'trim',min(s1-s0-3,len(t)*.95))
            for s in(s0,s1): m.cyl('wood',(s,30,v+7.4),(s,ah-4.4,v+7.4),.12,seg=5,cap=None)
def screen(w,s0,s1,y0,y1,wd):
    """mashrabiya bay"""
    w.box('wood',s0,s1,y0,y1,0,wd)
    for i in range(1,5): s=s0+(s1-s0)*i/5;w.box('band',s-.06,s+.06,y0+.3,y1-.3,wd,wd+.08)
    for j in range(1,7): y=y0+(y1-y0)*j/7;w.box('band',s0+.1,s1-.1,y-.05,y+.05,wd,wd+.08)
    w.box('band',s0-.3,s1+.3,y1,y1+.4,0,wd+.4)
    for s in(s0+.2,s1-.5): w.solid('wood',[(s,y0),(s+.3,y0),(s+.3,y0-1.6)],0,wd*.6)
def cairo_inner(m,T):
    # Oriental Theatre, the angled canvas front (street1): pointed door, slit window, stage box over the street
    a=(-82.0,-160.4);b=(-57.4,-196.8);w=Line(m,a,b);L=w.L;TH=58.2;[w.face(mt,R4(0,L,30,TH),o) for mt,o in(('stucco',.1),('inner',-.6))];w.box('trim',0,L,TH,TH+.2,-.6,.9);w.box('band',0,L,TH-.9,TH+.2,0,.9)
    w.box('stucco2',12.4,24.6,30,46.2,.1,1.);paint(w,'dark',parch(19.,3.9,30,37.5,6.2),1.04);w.box('band',11.4,24.6,46.2,46.9,0,3.);arctext(w,'ORIENTAL THEATRE',lambda t:(19+t,45.2-.07*t*t),.85,1.08,'band',1,9.6)
    screen(w,14.,19.7,49.6,57.3,1.8);[paint(w,'dark',parch(x,1.2,48,52,2.6),.2) for x in(4,9,29,37)]
    s0,s1,o=25.5,39.9,8.;w.box('band',s0,s1,30,34,0,o);f=Line(m,w.P(0,0,o)[::2],w.P(L,0,o)[::2]);panel(f,'stucco2',rect(s0,s1,34,48),[arch((s0+s1)/2,6.6,34.6,40.4,3.8,18)],thick=.5);line(f,'BIG STREET SHOW',(s0+s1)/2,31.6,1.1,.08,'trim',11.5)
    for s in(s0,s1): w.m.poly('stucco2',[w.P(s,30,0),w.P(s,30,o),w.P(s,48,o),w.P(s,48,0)],two_sided=True);sd=Line(m,w.P(s,0,0)[::2],w.P(s,0,o)[::2]);[tri(sd,'dark',parch(o/2,2.4,34.4,40.4,4.),q) for q in(-.06,.06)]
    w.face('dark',R4(s0,s1,34,48),.3);w.box('floor',s0,s1,33.8,34,0,o);w.box('band',s0-2,s1+2,47.6,48.1,0,o+2.2);w.box('stucco2',s0+.6,s1-.6,48.1,52.5,0,o-.8);[w.box('wood',s-1,s+1,48.8,51.6,o-.8,o-.6) for s in(s0+3.6,s1-3.6)];w.box('roof',s0+.4,s1-.4,52.5,52.7,0,o-.6)
    # minaret: Sanborn's six-sided booth; stages from LoC 2022653981 (two balconies) and 2022654051 (upper stages)
    c=(-54.5,-217.);n=8;r8=math.pi/8;lathe(m,'stucco',c,[(5.7,20),(5.7,47.1)],n,r8);y=21.
    while y<46: lathe(m,'sand',c,[(5.75,y),(5.75,min(y+1.5,47))],n,r8);y+=3.
    for y0,y1,r,rb in((47.1,58.7,4.9,8.4),(58.7,69.,4.1,6.9),(69,79,3.4,5.2),(79,89,2.7,4.2)):
        lathe(m,'stucco',c,[(r,y0),(r,y1)],n,r8);y=y0+2.
        while y<y1-1: lathe(m,'sand',c,[(r+.05,y),(r+.05,min(y+1.4,y1))],n,r8);y+=3.
        lathe(m,'band',c,[(r+.6,y0-2.2),(rb,y0-.4),(rb,y0),(0,y0)],n,r8);pts=[(c[0]+(rb-.2)*math.cos(r8+2*math.pi*i/n),c[1]+(rb-.2)*math.sin(r8+2*math.pi*i/n)) for i in range(n+1)]
        for p,q in zip(pts[:-1],pts[1:]):
            for h in(.9,1.9): beam(m,'band',(p[0],y0+h,p[1]),(q[0],y0+h,q[1]),.13)
            for k in(0,.33,.67): u,v=p[0]+(q[0]-p[0])*k,p[1]+(q[1]-p[1])*k;beam(m,'band',(u,y0,v),(u,y0+1.9,v),.1)
    lathe(m,'dome2',c,[(3.2,88.6),(3.4,89.4),(3.3,91.5),(2.5,94),(1.1,96.4),(.25,97.5),(.12,101),(0,101.3)],12)
    # south side of the inner street: striped house with bays (seen through the gate)
    s=Line(m,(-10.55,-190.1),(-8.75,-115.));T1=T['cai_baz'];s.face('stucco',R4(0,s.L,30,T1),.1);stripes(s,0,s.L,30.4,T1-1.5,1.2,.13);s.box('band',0,s.L,T1-.9,T1+.3,0,1.2)
    for x in(12,34,58): screen(s,x-3,x+3,45,52.,1.8)
    for x in(6,20,27,45,51,68): paint(s,'dark',parch(x,1.2,46,49,2.4),.2)
    for x in range(5,72,11): paint(s,'dark',parch(x+1,3.2,30,36,3.6),.2);s.box('band',x-3.4,x+5.4,40.4,40.8,0,1.2)
    r=Line(m,(-78.5,-121.),(-56.,-78.7));q=Line(m,(-56.,-78.7),(-78.5,-121.));T2=T['cai_rest'];q=Line(m,(-78.5,-121.),(-56.,-78.7)) if Line(m,(-78.5,-121.),(-56.,-78.7)).nn[0]>0 else q
    q.face('stucco2',R4(0,q.L,30,T2),.1);q.box('band',0,q.L,T2-1.4,T2,0,.9)
    for i in range(5): paint(q,'dark',parch(5+i*9.4,3.3,30,36.5,4.),.16);paint(q,'red',parch(5+i*9.4,4.,36.6,37,4.6).difference(parch(5+i*9.4,3.3,30,36.5,4.)),.2)
    q=Line(m,(-78.5,-121.),(-82.6,-152.3));q.face('stucco2',R4(0,q.L,30,T2),.1);q.box('band',0,q.L,T2-1.4,T2,0,.9)
    for i in range(3): paint(q,'dark',parch(5.5+i*9.6,3.3,30,36.5,4.),.16);paint(q,'red',parch(5.5+i*9.6,4.,36.6,37,4.6).difference(parch(5.5+i*9.6,3.3,30,36.5,4.)),.2)
GATE=-362.4                                                       # Esplanade gate stands 10 ft behind the Sanborn line, its shops in front (LoC 2022654015)
FL=lambda v:float(np.interp(v,[-373,-363,-323,-292,-245,-225],[33.2,33.8,35.9,38.,41.,42.]))      # wing gallery floor, stepping down to the lake (same stereograph + A2004-002.309)
def cairo_wings(m,T):
    """Low wings on a blank base over the water: gallery, one storey under a pent roof. Heights agree in bb000403, LoC 2022654015 and A2004-002.309."""
    LOW=21.1;ed=lambda a,b:(lambda v:a+(b-a)*(v+225)/(-148.))          # Sanborn edge lines, u at v
    for out,inn,sg,units in((ed(-56.5,-49.5),ed(-44.5,-38.),-1,[-343+24.5*i for i in range(5)]),(ed(-2.5,3.),ed(-15.,-8.5),1,[-351.5+24.5*i for i in range(6)])):
        P=lambda v,y,o:(out(v)+sg*o,y,v)                                # o = feet out from the base wall
        q=lambda mt,a,b,y0,y1,o:m.poly(mt,[P(a,y0,o),P(b,y0,o),P(b,y1,o),P(a,y1,o)],two_sided=True)
        f=lambda mt,a,b,y0,o0,y1,o1:m.poly(mt,[P(a,y0,o0),P(b,y0,o0),P(b,y1,o1),P(a,y1,o1)],two_sided=True)
        cap=lambda mt,v,pts:m.poly(mt,[P(v,y,o) for y,o in pts],two_sided=True)
        n=11;E=[GATE+(-225.-GATE)*i/n for i in range(n+1)];last=None
        for a,b in zip(E[:-1],E[1:]):
            y=FL((a+b)/2);q('stucco2',a,b,17.,y-.5,0);f('floor',a,b,y,.7,y,-3.5);f('floor',a,b,y-.5,.7,y-.5,-3.5);q('trim',a,b,y-.55,y+.05,.72)
            q('stucco2',a,b,y,y+8.6,-3.5);f('roof',a,b,y+8.2,.1,y+10.,-5.);f('board',a,b,y+8.,.1,y+9.8,-5.);q('trim',a,b,y+7.95,y+8.35,.12);q('stucco2',a,b,y+10.,y+12.4,-5.)
            m.poly('roof',[P(a,y+12.2,-5.),P(b,y+12.2,-5.),(inn(b),y+12.2,b),(inn(a),y+12.2,a)],two_sided=True);m.poly('stucco',[(inn(a),LOW,a),(inn(b),LOW,b),(inn(b),y+12.4,b),(inn(a),y+12.4,a)],two_sided=True)
            for h in(1.8,3.3): beam(m,'trim',P(a,y+h,.5),P(b,y+h,.5),.09)
            for v in(a,(a+b)/2): beam(m,'trim',P(v,y,.5),P(v,y+3.4,.5),.11)
            for v in(a,b): cap('stucco2',v,[(y,-3.5),(y+8.6,-3.5),(y+10,-5.),(y+12.4,-5.)]);m.poly('stucco2',[P(v,y+10,-5.),P(v,y+12.4,-5.),(inn(v),y+12.4,v),(inn(v),y+10,v)],two_sided=True);cap('trim',v,[(y-.55,.7),(y+.05,.7),(y+.05,-3.5),(y-.55,-3.5)])
        for v in(E[0],E[-1]): y=FL(v);m.poly('stucco2',[P(v,17.,0),P(v,y,0),(inn(v),y,v),(inn(v),17.,v)],two_sided=True);m.poly('stucco2',[P(v,y,-3.5),P(v,y+10,-3.5),(inn(v),y+12,v),(inn(v),y,v)],two_sided=True)
        for c in units:
            for d,door in((-7.9,0),(-3.4,1),(3.4,1),(7.9,0)):
                v=c+d
                if not GATE+2<v<-228: continue
                k=min(int((v-GATE)/(E[1]-E[0])),n-1);y=FL((E[k]+E[k+1])/2);q('dark',v-1.3,v+1.3,y+(.05 if door else 3.),y+(6.9 if door else 6.6),-3.4)
        q('dark',-323.,-319.,26.6,30.2,.06)                             # the one opening in the base, south side
        w=Line(m,(inn(-225),-225.),(inn(GATE),GATE))
        if w.nn[0]*sg>0: w=Line(m,(inn(GATE),GATE),(inn(-225),-225.))
        for i in range(12):                                             # street side: awninged booths below, windows above (street1, camels)
            s=6+i*(w.L-12)/11;v=w.P(s,0,0)[2];y=FL(v)
            paint(w,'dark',rect(s-3.6,s+3.6,LOW,30.6),.12);awning(w,s-4,s+4,32.6,.1,30.2,4.,.8,1.,('trim','red'),False);paint(w,'dark',parch(s,1.4,y+3.,y+6.6,2.) if i%3 else rect(s-1.5,s+1.5,y+2.,y+7.6),.14)
        if sg<0: s=w.L-34 if w.P(0,0,0)[2]>w.P(w.L,0,0)[2] else 22;y=FL(w.P(s+6,0,0)[2]);screen(w,s,s+12,y+3.,y+11.,2.2)
    for v in(-290.6,-321.6):                                            # segmental arch that carries the chute over the street, cut off under the incline
        und=lambda u:17.4+(u+190)*(80.7-17.4)/248-1.5
        panel(WEST(m,v),'stucco2',Polygon([(-45,LOW),(-45,und(-45)),(-7.5,und(-7.5)),(-7.5,LOW)]),[arch(-26.,17.,LOW,44.,min(9.3,und(-34)-46.),24)],thick=.6)
    gate(m)
def gate(m):
    """STREETS OF CAIRO from the Esplanade: ablaq stripes, wide arch, two dark bays (OHS bb000403)."""
    LOW=21.1;a,b,T=-50.6,.4,46.4;c,r=-25.3,7.3;A=arch(c,r,LOW,29.,5.1,24);e=EAST(m,GATE);panel(e,'trim',rect(a,b,17.,T),[A],thick=1.)
    out=arch(c,r+2.6,LOW,29.,9.,24);y=LOW+.9
    while y<42.5: tri(e,'ebony',rect(a,b,y,y+1.12).difference(out.buffer(.05)),.05);y+=1.92
    tri(e,'ebony',out.difference(A),.12);[e.box('trim',x-.12,x+.12,y,y+.5,.1,.2) for x,y in [(c+(r+1.3)*math.cos(t),29.+7.*math.sin(t)) for t in np.linspace(.15,math.pi-.15,15)]]
    e.box('board',a,b,43.,45.4,0,.2)                                    # painted frieze
    for i in range(25): x=a+1+i*(b-a-2)/24;paint(e,'trim',Polygon([(x-.55,44.2),(x,45.),(x+.55,44.2),(x,43.4)]),.24)
    e.box('ebony',a-.4,b+.4,45.4,46.4,-1.2,.9);e.box('trim',a-.5,b+.5,46.4,46.7,-1.2,1.1)
    for x0,x1 in((-15.3,-11.9),(-39.3,-36.)): screen(e,x0,x1,37.,45.6,1.5)
    for x0,x1 in((-10.4,2.8),(-50.,-37.9)):                             # shops under a corrugated lean-to
        for u in(x0,x1): m.poly('stucco2',[(u,17.,GATE),(u,33.,GATE),(u,30.8,-372.8),(u,17.,-372.8)],two_sided=True)
        k=EAST(m,-372.6);k.box('stucco2',x0,x1,17.,LOW+.8,-.4,0);k.face('dark',R4(x0+.6,x1-.6,LOW+.8,29.6),-1.5);k.box('trim',x0,x1,29.6,30.8,-.4,0);k.box('wood',x0+.5,x1-.5,LOW+.8,LOW+3.6,-1.2,.2)
        m.poly('shade',[(x0-.5,33.2,GATE-.1),(x1+.5,33.2,GATE-.1),(x1+.5,30.6,-374.6),(x0-.5,30.6,-374.6)],two_sided=True)
        for x in np.arange(x0,x1,1.1): beam(m,'stucco2',(x,33.3,GATE-.2),(x,30.7,-374.5),.09)
    line(EAST(m,GATE-.3),'STREETS OF CAIRO',c,48.2,2.1,0,'trim',29.,-1)
    for x in np.linspace(-38,-12.5,6): beam(m,'wood',(x,46.6,GATE+.2),(x,49.,GATE+.2),.08)
    w=WEST(m,GATE+1.);line(w,'STREETS OF CAIRO',c,48.2,1.7,.1,'band',25);[line(w,t,-35.8,y,1.,.1,'red',wd) for t,y,wd in(('FREE',43.6,4),('TO THE',41.8,5),('EGYPTIAN',40.,8),('TEMPLE',38.2,6.5))]
def cascades_back(m):
    """Lake side of the Cascades, painted for the Esplanade (OHS bb000403)."""
    e=EAST(m,-145.2);e.box('stucco2',9.8,80.2,17.,53.6,0,.3);e.box('trim',9.6,80.4,53.2,53.9,0,.7)
    for x0,x1,y0,y1,t,h in((20.8,74.6,42.6,51.4,'CASCADES',5.4),(24.,71.,33.7,38.2,'AND COLONNADE OF STATES',2.4)): e.box('ebony',x0,x1,y0,y1,.3,.5);line(e,t,(x0+x1)/2,(y0+y1)/2,h,.55,'trim',(x1-x0)*.9,-1)
    for t,y,s,wd in(('FROM ST. LOUIS',29.6,43.7,25.),('EXPOSITION',25.4,43.7,25.)): line(e,t,s,y,2.3,.34,'shade',wd,-1)
def statue(m,c,y,h):
    lathe(m,'trim',c,[(.95*h/6,y),(.9*h/6,y+.25*h),(.6*h/6,y+.55*h),(.8*h/6,y+.72*h),(.62*h/6,y+.8*h),(.2*h/6,y+.83*h),(.36*h/6,y+.9*h),(.3*h/6,y+.97*h),(0,y+h)],10)
def swan(m,a,b,sg,name,vf,door):
    w=WEST(m,vf);Y0=D((a+b)/2);c=(a+b)/2;t,led,s0,s1=sg;w.box('stucco2',a,b,led,t,-.8,0);w.box('trim',a-.1,b+.1,led-.35,led,-.8,.5);w.box('band',a+.1,b-.1,s0,s1,-.2,.25);line(w,name,c,(s0+s1)/2,(s1-s0)*.62,.3,'trim',(b-a)*.9)
    n0,n1=c-2.7,c+2.7;w.box('stucco',n0,n1,led,led+.9,0,1.2);[w.box('stucco2',x0,x1,led+.9,led+5.2,0,.7) for x0,x1 in((n0,n0+1.1),(n1-1.1,n1))];w.face('shade',R4(n0+1.1,n1-1.1,led+.9,led+5.),.05);statue(m,(c,vf+.7),led+.9,6.4)
    if door:
        for x in(a+1.,b-1.4): lathe(m,'trim',(x,vf+.1),[(.85,Y0),(.85,Y0+.8),(.62,Y0+1),(.55,s0-1.),(.8,s0-.3),(.85,s0)],12)
        w.face('dark',R4(a,b,Y0,s0),-.7);d0,d1=a+1.9,b-2.2;w.box('trim',d0,d1,Y0,39.2,-.6,-.35)
        for x in(d0+.3,(d0+d1)/2+.15):
            for i in range(5): y=Y0+.5+i*1.7;w.box('stucco',x,x+(d1-d0)/2-.45,y,y+1.35,-.35,-.28)
    else:
        w.face('dark',R4(a,b,Y0,s0),-.2);[w.box('ebony',a+1.5,b-1.5,Y0+.3+i*1.1,Y0+1.1+i*1.1,-.2,-.05) for i in range(8)];[w.box('stucco2',x0,x1,Y0,s0,-.3,.1) for x0,x1 in((a,a+1),(b-1,b))]
def eagle(m,u,y,v):
    P=lambda x,yy,z:(u+x,y+yy,v+z)
    for sg in(-1,1): m.poly('gold',[P(0,1.6,0),P(sg*1.6,2.3,.1),P(sg*4.2,2.9,0),P(sg*2.3,1.2,.1),P(0,.7,0)],two_sided=True)
    lathe(m,'gold',(u,v),[(0,y-.6),(.9,y),(.5,y+.7),(.75,y+1.4),(.35,y+2.1),(.3,y+2.5),(0,y+2.7)],8)
def cascades(m):
    v=-61.55;w=WEST(m,v);A,B=20.1,69.1
    for a,b,big in((20.1,26.,1),(63.5,69.1,1)):
        Y0=D(a);c=(a+b)/2;w.box('stucco2',a,b,Y0,55.3,-5,.9);w.box('stucco2',a-.4,b+.4,Y0,Y0+1.3,-5,1.2);w.box('trim',a-.5,b+(1.4 if big and a<30 else .5),55.3,57.8,-5,2.);w.box('stucco',c-2.4,c+2.4,57.8,62.5,-.6,1.2)
        st=[(c+(1.9 if i%2==0 else .78)*math.sin(i*math.pi/5),60.1+(1.9 if i%2==0 else .78)*math.cos(i*math.pi/5)) for i in range(10)];f=WEST(m,v+1.2);tri(f,'gold',Polygon(st),.12);bulbs(f,st[::2],.12);f.box('band',c-1.9,c+1.9,62.7,64.3,-.6,-.1);line(f,'1905',c,63.5,1.1,0.,'trim',3.);eagle(m,c,65.2,v+.7)
        g=WEST(m,v+.9)
        for i in range(24):
            t=2*math.pi*i/24;x,y=c+1.25*math.sin(t),51.7+1.55*math.cos(t);g.box('jungle',x-.28,x+.28,y-.28,y+.28,0,.3)
        line(g,'THE',c,43.,1.2,.08,'band',2.6);line(g,'CASCADES',c,41.2,1.2,.08,'band',5.2);[g.box('gold',c-2.2+i*.9,c-1.6+i*.9,54.3,54.8,0,.25) for i in range(5)]
        bulbs(g,[(x,y) for x in(a+.3,b-.3) for y in np.arange(Y0+3,54.5,1.6)],0,r=.11)
    a,b=26.,63.5;w.box('dark',a-.4,b+.4,53.6,57.3,-4,1.9)                       # the dark sign board leans over the front
    s=WEST(m,v+1.8)
    for x0,x1,y0,y1,words in((26.9,63.3,57.2,62.7,'CASCADES'),(40.2,50.4,62.9,67.2,'THE')):
        for p,q in(((x0,y0),(x1,y0)),((x0,y1),(x1,y1)),((x0,y0),(x0,y1)),((x1,y0),(x1,y1))): beam(m,'band',(*p,v+1.7),(*q,v+1.7),.16)
        line(s,words,(x0+x1)/2,(y0+y1)/2,(y1-y0)*.8,0,'gold',(x1-x0)*.94);line(WEST(m,v+1.55),words,(x0+x1)/2+.12,(y0+y1)/2-.12,(y1-y0)*.86,0,'red',(x1-x0)*.965)
    w.box('stucco2',a,b,49.9,53.6,-1.2,.1);w.box('trim',a,b,49.9,50.5,0,1.5);w.box('trim',a,b,53.1,53.6,0,.7);bulbs(w,[(x,50.2) for x in np.arange(a+.6,b,1.1)],1.5,r=.11)
    for x0,x1 in((27,36),(38.6,49),(51.4,62.6)): w.face('dark',R4(x0,x1,51,52.8),.13);[w.box('trim',x,x+.1,51,52.8,.1,.2) for x in np.arange(x0+2,x1,2.2)]
    for x in(37.3,50.2): paint(w,'gold',Polygon([(x+.75*math.sin(t),51.9+.9*math.cos(t)) for t in np.linspace(0,2*math.pi,14)]),.2)
    P3=((26.6,35.4),(39.5,49.3),(52.2,60.3))
    for x0,x1 in P3: w.box('trim',x0-.3,x1+.3,39.7,40.1,-.2,.4)
    w.face('dark',R4(a,b,30,39.8),-1.);w.box('stucco2',a,b,38.8,49.9,-1.,-.1)
    for x0,x1 in((35.5,36.7),(38.2,39.4),(49.4,50.4),(51.2,52.1),(60.4,63.5)): w.box('stucco2',x0,x1,D(x0),49.9,-1.,.35);w.box('gold',x0-.15,x1+.15,48.4,49.6,0,.7);bulbs(w,[((x0+x1)/2,y) for y in np.arange(41,48.2,1.3)],.35,r=.1)
    for (x0,x1),k in zip(P3,range(3)):                          # painted pictures, simplified
        g=x1-x0;w.face(('sky','trim','sky')[k],R4(x0,x1,40.1,48.4),.05);X=lambda p:[(x0+g*i,40.1+8.3*j) for i,j in p]
        if k==0: w.face('sand',X([(0,0),(1,0),(1,.3),(0,.22)]),.08);w.face('trim',X([(.18,.35),(.75,.4),(.95,.68),(.8,.72),(.62,.58),(.2,.58)]),.11);[w.face('trim',X([(p,.12),(p+.06,.12),(p+.12,.42),(p,.42)]),.1) for p in(.2,.32,.6,.72)];w.face('blue',X([(.36,.52),(.5,.52),(.5,.78),(.38,.78)]),.13);w.face('red',X([(.38,.79),(.48,.79),(.48,.9),(.38,.9)]),.13)
        if k==1: w.face('stucco',X([(.05,.0),(.95,0),(.95,.45),(.05,.45)]),.08);[w.face('shade',X([(p,.05),(p+.05,.05),(p+.05,.38),(p,.38)]),.1) for p in np.arange(.1,.9,.12)];w.face('stucco',X([(.35,.45),(.65,.45),(.6,.72),(.5,.86),(.4,.72)]),.09)
        if k==2:
            for i in range(9): t=math.pi*(i+.5)/9;w.face('gold',X([(.5,.3),(.5+.62*math.cos(t-.07)*.75,.3+.68*math.sin(t-.07)),(.5+.62*math.cos(t+.07)*.75,.3+.68*math.sin(t+.07))]),.08)
            w.face('jungle',X([(0,0),(1,0),(1,.26),(0,.3)]),.09);[w.face('band',X([(p,.12),(p+.12,.12),(p+.1,.6),(p+.02,.6)]),.12) for p in(.36,.6)]
    awning(w,37.4,52.4,40.4,.4,38.6,5.,.7,.8);[m.cyl('wood',(x,D(x),v+4.9),(x,38.6,v+4.9),.1,seg=5,cap=None) for x in(37.6,52.2)]
    m.box('wood',21.6,26.,30.,35.2,-59.6,-57.);m.box('ebony',21.2,26.4,35.2,35.5,-59.9,-56.7);[m.box('wood',x,x+.3,35.5,38.4,-57.4,-57.1) for x in(21.7,25.6)];m.box('trim',21,26.6,38.4,38.7,-60,-56.4)
    f=WEST(m,v+.9);f.box('trim',64.9,68.,34.6,38.,0,.2);f.face('dark',R4(65.3,67.6,35,37.6),.24)
    for x in(37.9,51.3): pole(m,(x,v-1.5),52,90,1,L=9.)
    swan(m,9.7,20.,(51.,45.1,42.4,44.7),'WILD WHITE SWAN',-61.55,1);swan(m,69.3,80.7,(50.,44.3,41.7,43.7),'GREAT BALTIMORE FIRE',-61.55,0)
def toilets(m):
    w=WEST(m,-61.55);a,b=80.9,110.8;w.box('trim',a,b,43.2,44.4,-.4,1.3);w.box('stucco2',a,b,41.1,43.2,-.4,.4);w.face('stucco2',R4(a,b,D(95),41.1),.08)
    for i in range(7): x=a+.7+i*(b-a-1.4)/6;w.box('trim',x-.35,x+.35,D(x),41.1,.1,.8);i<6 and w.face('dark' if i in(1,4) else 'glass',R4(x+1.2,x+3.7,D(x) if i in(1,4) else 34.8,39.4),.13)
def dawn(m):
    """Reid no. 6: square front, fringe in a wide dark mouth, five tiered spires (about .054 ft/px off the Princess Trixie board)."""
    v=-61.55;w=WEST(m,v);a,b=125.,150.6;Y0=D(138);panel(w,'stucco',rect(a,b,Y0,45.),[rect(130.,144.7,Y0,43.6)],thick=1.2);w.face('dark',R4(130,144.7,Y0,43.6),-3.);w.box('trim',a-.6,b+.4,45,46.,-9,1.);w.box('stucco2',a-.2,b,46,47,-8,.3);w.box('stucco2',a,a+1.6,Y0,45,0,.5);w.box('stucco2',b-1.6,b,Y0,45,0,.5)
    w.face('stucco2',R4(111,a,31,44.7),0);r=random.Random(4)
    for i in range(16): x=130+.92*i;w.face('gold' if i%3 else 'red',[(x,43.6),(x+.92,43.6),(x+.8,42.4),(x+.46,41.-r.random()*1.4),(x+.1,42.3)],-.3)
    c=v-3.4
    for u,t,big in((128.3,57.6,0),(133.3,60.4,1),(138.1,61.6,1),(143.3,60.4,1),(148.4,58.6,0)):
        k=2.35 if big else 1.55;h=t-47;y=47.
        for j,(q,z) in enumerate(((1.,.18),(.84,.14),(.68,.12))):
            m.box('stucco2',u-k*q,u+k*q,y,y+h*z*.62,c-k*q,c+k*q);y+=h*z*.62;m.box('trim',u-k*q-.35,u+k*q+.35,y,y+.3,c-k*q-.35,c+k*q+.35)
            for sx in(-1,1):
                for sz in(-1,1): lathe(m,'gold',(u+sx*k*q,c+sz*k*q),[(.28,y+.3),(.2,y+.9),(0,y+1.9)],5)
            y+=h*z*.38
        lathe(m,'stucco2',(u,c),[(k*.72,y),(k*.55,y+(t-y)*.25),(k*.5,y+(t-y)*.28),(k*.3,y+(t-y)*.6),(k*.26,y+(t-y)*.63),(.06,t-.2),(0,t+.6)],8,math.pi/8)
        for sx in(-1,1):                                        # bulbs up the street-side edges, about 1.2 ft apart (OHS bb000390)
            n=round((t-2.2-47.6)/1.2)
            for i in range(n+1): f=i/n;yy=47.6+(t-2.2-47.6)*f;e=next((k*q+.42 for q,z1 in((1.,47+h*.18),(.84,47+h*.32),(.68,47+h*.44)) if yy<z1),0) or .71*np.interp(yy,[y,y+(t-y)*.25,y+(t-y)*.28,y+(t-y)*.6,y+(t-y)*.63,t],[k*.72,k*.55,k*.5,k*.3,k*.26,.06])+.1;m.box('bulb',u+sx*e-.1,u+sx*e+.1,yy-.1,yy+.1,c+e-.1,c+e+.1)
    m.box('trim',111.2,124.8,44.7,45.2,-70,-60.6)
def noise(seed):
    r=np.random.RandomState(seed);K=[(r.uniform(.12,.95),r.uniform(.12,.95),r.uniform(0,6.3),r.choice([-1,1])) for _ in range(16)]
    return lambda x,y:sum(abs(math.sin(a*x*.8+s*b*y+p))/(1+2.2*math.hypot(a,b)) for a,b,p,s in K)/5-.6
def fir(m,c,y,h,seed=0):
    m.cyl('wood',(c[0],y-1,c[1]),(c[0],y+h*.5,c[1]),.12,seg=5,cap=None)
    for i in range(5): f=i/5;lathe(m,'leaf',c,[(h*.24*(1-f)+.1,y+h*(.12+.8*f)),(h*.08*(1-f),y+h*(.3+.8*f)),(0,y+h*(.34+.8*f))],7,seed+i)
def elk(m):
    v=-63.3;w=WEST(m,v);Y0=32.6;N=noise(7);X=[148.6,150.5,155,160,167,171.5,174,177,178.6,187,192,198,203,205.8,206.6];TP=[62,65.6,65.8,66.2,67.4,64,61.5,65.5,69.2,68.6,68.,66.6,63.5,61,57]
    top=lambda u:float(np.interp(u,X,TP));cave=Polygon([(153.6,53.6),(156,56.6),(155.2,60),(153.4,62.4),(160,64),(167.6,64),(169,60),(167,56.5),(163.6,53.6)])
    us=np.linspace(148.6,206.6,59);n=22;gr={}
    from shapely.geometry import Point
    for i,u in enumerate(us):
        for j in range(n+1):
            y=50.7+(top(u)+1.1*N(u*1.7,3)-50.7)*j/n;o=1.-(y-50)*.24+5.2*N(u*.75,y*1.15)*min(1,(y-49.7)/3.5)
            if cave.contains(Point(u,y)): o=-8.5
            gr[i,j]=(u,y,v+o)
    for i in range(len(us)-1):
        for j in range(n):
            q=[gr[i,j],gr[i+1,j],gr[i+1,j+1],gr[i,j+1]];deep=min(p[2] for p in q)<v-7.;uu,yy=(q[0][0]+q[1][0])/2,(q[0][1]+q[2][1])/2;ds=N(uu*.75,yy*1.15);mt='shade' if deep else 'rock2' if ds<-.42 else 'rock3' if ds<-.22 else 'rock'
            m.poly(mt,q[:3],two_sided=True);m.poly(mt,[q[0],q[2],q[3]],two_sided=True)
    for i in range(len(us)-1): a,b=gr[i,n],gr[i+1,n];m.poly('rock',[a,b,(b[0],60,-90),(a[0],60,-90)],two_sided=True);a,b=gr[i,0],gr[i+1,0];m.poly('shade',[a,b,(b[0],50.6,-75.2),(a[0],50.6,-75.2)],two_sided=True)
    for i in(0,len(us)-1): m.poly('rock2',[gr[i,j] for j in range(n+1)]+[(us[i],60,-90),(us[i],49.6,-75.2)],two_sided=True)
    for x0,x1 in((149.3,168.9),(185.1,206.3)):                                  # the low stage with its palisade
        for i in range(int((x1-x0)/.62)): x=x0+.31+i*.62;m.cyl('log',(x,Y0-.1,v),(x,36.4+.12*math.sin(i*2.1),v),.33,seg=6,cap=None)
        m.box('sand',x0,x1,35.8,36.2,-75.2,v);pt=np.linspace(x0+.2,x1-.2,3)
        for x in pt: m.cyl('log',(x,36,v+.5),(x,40.4 if x0>180 else 38.5,v+.5),.2,seg=6,cap=None)
        for y in((38.3,) if x0<180 else(38.3,40.2)): beam(m,'log',(x0,y,v+.5),(x1,y,v+.5),.2)
    for i in range(18): y=33+.8*i;beam(m,'log',(150,y,-74.9),(206,y,-74.9),.45)
    b=WEST(m,-74.4);b.face('dark',R4(171,184.6,Y0,40.),.1);b.face('dark',R4(189,194,36.2,43.5),.1)
    for x in(152.4,171.7,185.9): lathe(m,'log',(x,v-.2),[(.55,Y0),(.48,48.4),(.95,49),(1.1,50.2)],8)
    for x0,x1,y0,y1 in((149.7,170.8,48.2,50.3),(184.3,206.,48.2,50.4)): w.box('band',x0,x1,y0,y1,1.9,2.2);[w.box('trim',x0,x1,y,y+.1,2.2,2.25) for y in(y0+.08,y1-.18)]
    s=WEST(m,v+2.25);line(s,'PRINCESS·TRIXIE',157.2,49.2,1.3,0,'trim',13.4);line(s,'EDUCATED',167.4,49.75,.62,0,'trim',5.2);line(s,'NOT·TRAINED.',167.4,48.75,.62,0,'trim',5.2);line(s,'FAMOUS',186.7,49.5,.85,0,'trim',3.8);line(s,'DIVING ELK',196.,49.25,1.4,0,'trim',13.6)
    st=[(204.4+(.75 if i%2==0 else .3)*math.sin(i*math.pi/8),49.3+(.75 if i%2==0 else .3)*math.cos(i*math.pi/8)) for i in range(16)];tri(s,'trim',Polygon(st),0)
    c=178.4;h=WEST(m,v+1.6);cv=[(c+(5.1-1.0*max(0,(y-0))*1.)*0,0) for y in(0,)]                      # horseshoe
    out=[(c+5.15*math.cos(t),44.6+5.0*math.sin(t)) for t in np.linspace(-.72,math.pi+.72,30)];inn=[(c+3.15*math.cos(t),44.5+3.3*math.sin(t)) for t in np.linspace(math.pi+.98,-.98,30)]
    panel(h,'trim',Polygon(out+inn),thick=.5,back='trim');bulbs(h,[(c+4.75*math.cos(t),44.6+4.6*math.sin(t)) for t in np.linspace(-.65,math.pi+.65,32)],0,r=.1);arctext(h,'TRIXIE',lambda t:(c+4.05*math.sin(t/4.05),44.6+3.95*math.cos(t/4.05)),.95,.06,'red',1,5.2)
    for t,y in(('W.H.BARNES',46.2),('EDUCATED',44.5),('HORSE',42.8)): wd=4.2 if t!='HORSE' else 3.6;h.box('band',c-wd/2,c+wd/2,y-.45,y+.45,-.3,-.15);line(h,t,c,y,.55,-.1,'trim',wd*.88)
    m.box('log',175.9,180.,Y0,38.3,v-2.4,v+1.6);m.box('trim',175.4,180.5,38.3,38.6,v-2.7,v+2.);[m.box('log',x,x+.25,38.6,41.2,z,z+.25) for x in(176,179.7) for z in(v-2.3,v+1.3)];m.box('trim',175.2,180.7,41.2,41.6,v-2.9,v+2.2)
    m.box('wood',169.2,184.9,Y0-.1,33.5,v-3,v+3);m.box('wood',169.6,184.5,33.5,34.5,v-3,v+1.9)
    for x in(178.2,187.4): m.box('wood',x-.2,x+.2,60,72.5,-73,-72.6);m.box('wood',x-.2,x+.2,60,72.5,-80,-79.6)
    m.box('wood',178,187.6,72.1,72.5,-73,-72.6);m.box('wood',178,187.6,70.,70.5,-80,-72.6);beam(m,'wood',(166,52,v+1),(179,71,v-3),.2)
    for x,y,z,h1 in((150.6,64.5,-67,5.5),(172.5,63,-69,4),(155,52.6,-66,4.2),(158.8,52.4,-67,4.8),(196,67,-72,4),(203.,63.5,-70,5.5)): fir(m,(x,z),y,h1,x)
    pole(m,(206.5,-66),50,82,1,L=6)
def niagara(m):
    v=-64.65;w=WEST(m,v);A,B,T=212.2,271.4,58.6;Y0=33.;cs=((219.3,6.4,37.6,4.6),(240.4,7.9,37.,8.),(264.8,5.2,37.6,5.1));holes=[arch(c,r,Y0-.5,s,h) for c,r,s,h in cs]+[rect(233.7,250.,47.,T+1)]
    body=rect(A,B,Y0-.5,T);panel(w,'rock2',body,holes,thick=1.4,reveal='rock');b=WEST(m,-68.6);b.face('stucco2',R4(233.7,250,47,52.6),0);b.face('dark',R4(233.7,250,52.6,T),0);w.box('stucco2',233.4,250.3,46.6,47.1,-4,.7)
    [m.poly('rock',[(x,47,v),(x,47,-68.6),(x,T,-68.6),(x,T,v)],two_sided=True) for x in(233.7,250.)];b.face('dark',R4(A+.3,B-.3,Y0-.5,46.5),.1)
    free=body;[free:=free.difference(q) for q in [arch(c,r+2.1,Y0-1,s,h+2.1) for c,r,s,h in cs]+[rect(233.4,250.3,46.4,T+1)]];r=random.Random(11);y=Y0+1;row=0
    while y<T+1.5:                                                # painted boulders
        x=A-1+(row%2)*1.4;hh=3.5+r.random()*.8
        while x<B+1:
            ww=r.uniform(1.15,1.75);g=AF.rotate(Polygon([(x+ww+ww*.97*math.cos(t)*(1+.08*math.sin(3*t+x)),y+1.02*hh*.62*math.sin(t)) for t in np.linspace(0,2*math.pi,14)[:-1]]),r.uniform(-16,16)).intersection(free)
            paint(w,'rock' if r.random()<.72 else 'rock4',g,.06);x+=2*ww+.12
        y+=hh*1.05;row+=1
    for c,rr,s,h in cs:                                           # painted voussoirs
        n=15
        for i in range(n):
            t0,t1=math.pi*(i+.07)/n,math.pi*(i+.93)/n;w.face('rock4' if i%2 else 'rock',[(c+(rr+k)*math.cos(t),s+(h+k)*math.sin(t)) for k,t in((.1,t0),(2.,t0),(2.,t1),(.1,t1))],.1)
        for sg in(-1,1): w.face('rock',R4(*sorted((c+sg*(rr+.1),min(c+sg*(rr+1.9),B) if sg>0 else max(c+sg*(rr+1.9),A))),Y0,s),.09)
        bulbs(w,arcpts(c,rr+.05,s,h,18),.12,r=.1)
    y=50.;z0,z1=v+1.6,v+3.4                                         # the model rope bridge on its hooks
    for z in(z0,z1): beam(m,'wood',(220,49.7,z),(256.3,50.1,z),.14);[beam(m,'wood',(220+36.3*i/12,49.7,z),(220+36.3*i/12,51.3,z),.06) for i in range(13)];beam(m,'wood',(220,51.3,z),(256.3,51.6,z),.09)
    for i in range(48): u=220.3+i*.76;m.box('floor',u,u+.45,49.75,49.95,z0,z1)
    for u in(227.,252.6):
        for z in(z0,z1): beam(m,'ebony',(u,54.,(z0+z1)/2),(u-2,51.4,z),.07);beam(m,'ebony',(u,54.,(z0+z1)/2),(u+2,51.4,z),.07)
        beam(m,'ebony',(u,54.,(z0+z1)/2),(u,57.4,v+1.6),.1);beam(m,'ebony',(u,57.4,v+1.6),(u,58.2,v),.12)
    # roof walk carried above the wall, with bridge towers
    z0,z1=-72.6,v+.4;Yd=62.8;m.box('wood',A-.6,B+.6,Yd-1.1,Yd,z0,z1);m.box('floor',A-.4,B+.4,Yd,Yd+.1,z0+.2,z1-.2);us=(212.6,231.8,251.,270.6);m.box('dark',A+.2,B-.2,T,Yd-1.1,-68.9,-68.7)
    for x in us:
        m.box('rock',x-.6,x+.6,T-.1,Yd-1.1,v-1.3,v);k=x in(us[0],us[-1]);tp=73.4
        for z in(z0+.4,z1-.4):
            if k: m.box('band',x-.35,x+.35,Yd,tp,z-.65,z+.65)
            else: [m.box('band',x+q-.1,x+q+.1,Yd-1,tp,z-.12,z+.12) for q in(-.8,.8)];[beam(m,'band',(x-.8,Yd+i*2.2,z),(x+.8,Yd+2.2+i*2.2,z),.07) for i in range(5)]
        if k:
            f=Wall(m,'x',x+.35,1);zc=(z0+z1)/2;hw=(z1-z0)/2-1.05;panel(f,'band',rect(z0-.25,z1+.25,tp-3,tp),[arch(zc,hw,tp-5,tp-3,2.)],thick=.7,back='band')
        else:
            for q in(-.8,.8): [beam(m,'band',(x+q,y,z0+.4),(x+q,y,z1-.4),.14) for y in(tp-.1,tp-3.2)];beam(m,'band',(x+q,tp-3.2,z0+.4),(x+q,tp-.1,z1-.4),.1);beam(m,'band',(x+q,tp-.1,z0+.4),(x+q,tp-3.2,z1-.4),.1)
    for z in(z0+.3,z1-.3): rail(WEST(m,z),A,B,Yd,Yd+3.6,0,'band',1.)
    for x0,x1 in zip(us[:-1],us[1:]):                             # suspension cables with bulbs
        p=[(x0+(x1-x0)*i/8,73.6-7.2*(1-(2*i/8-1)**2)) for i in range(9)]
        for z in(z0+.4,z1-.4): [beam(m,'ebony',(*a,z),(*b2,z),.06) for a,b2 in zip(p[:-1],p[1:])]
        for z in(z0+.4,z1-.4): [m.box('bulb',x-.08,x+.08,y-.28,y-.12,z-.08,z+.08) for x in np.arange(x0+1.2,x1-.8,1.25) for y in [np.interp(x,[q[0] for q in p],[q[1] for q in p])]]
    bulbs(w,[(s,Yd-.2) for s in np.arange(A+.4,B,2.)],.42)            # the row on the front beam, about 2 ft apart (day close-up)
    for i in range(9): m.box('wood',272+i*.95,273+i*.95,Yd-.9-i*.95,Yd-.7-i*.95,z0,z0+3.4)
    [beam(m,'wood',(272,Yd-1.1,z),(280.6,Yd-9.7,z),.2) for z in(z0,z0+3.4)]
    s=Wall(m,'x',273.55,1)                                           # the bare board side wall
    for i in range(12): y=47.5+i*.93;s.box('board',-132,-64.7,y+.03,min(y+.9,T),0,.06)
    s.box('dark',-132,-64.7,47.5,T,-.02,.01);window(s,-68.,49.4,2.6,3.,.06,(2,2),'trim')
    awning(w,258.8,271.2,45.9,.2,43.9,5.5,1.2,1.,('trim','red'));[m.cyl('wood',(x,Y0,v+5.4),(x,43.9,v+5.4),.12,seg=5,cap=None) for x in(259,271)]
def build(m,T):
    pylon(m);sidewalls(m);cairo_inner(m,T);cairo_wings(m,T);cascades(m);cascades_back(m);toilets(m);dawn(m);elk(m);niagara(m)

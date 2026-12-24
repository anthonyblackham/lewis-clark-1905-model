"""Homer Davenport's Farm and the Holland Bakery at the end of the Trail. python scripts/build_davenport.py [--fast: no ground]
Plan: scripts/plan.py. Heights and everything the Sanborn leaves out: scripts/camera_match.py + review/rays.py (four photographs)."""
import json,math,sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,Point,LineString
R0=Path(__file__).resolve().parents[1];sys.path[:0]=[str(R0/'scripts'),str(R0.parent/'building-kit'),str(R0.parent/'trail-model/scripts')]
import plan as P,kit as K
from mesh import Mesh,write_glb
from furniture import tube
Q=json.load(open(R0/'data/dims.json'));S=Q['S'];BT,RT,U2,U3=Q['BT'],Q['RT'],Q['U2']-.3,Q['U3']-.45
g=lambda u,v=0:Q['g0']+Q['s']*(u-410)
MATS={'bark':([.27,.19,.13,1],1.),'bark2':([.34,.25,.17,1],1.),'log':([.43,.35,.26,1],1.),'logend':([.72,.58,.40,1],1.),'board':([.36,.29,.21,1],1.),'board2':([.30,.24,.175,1],1.),'timber':([.29,.235,.18,1],1.),'canvas':([.90,.87,.79,1],1.),'sky':([.80,.82,.78,1],1.),'hill':([.52,.58,.55,1],1.),'meadow':([.50,.55,.36,1],1.),'conifer':([.20,.29,.19,1],1.),
 'wire':([.55,.55,.52,.20],.7),'tar':([.24,.23,.22,1],1.),'roofc':([.45,.40,.33,1],1.),'under':([.25,.21,.17,1],1.),'jute':([.55,.44,.30,1],1.),'clap':([.62,.58,.50,1],.95),'lap':([.42,.38,.32,1],1.),'trim':([.93,.91,.85,1],.85),'glass':([.13,.16,.17,1],.25),'dark':([.07,.06,.05,1],1.),'letter':([.94,.92,.85,1],.9),'bulb':([1.,.95,.75,1],.4),
 'red':([.68,.16,.15,1],.9),'blue':([.13,.18,.38,1],.9),'shake':([.50,.44,.36,1],1.),'rock':([.62,.60,.55,1],1.),'rock2':([.48,.46,.42,1],1.),'water':([.25,.33,.33,1],.12),'gravel':([.62,.55,.44,1],1.),'soil':([.33,.26,.19,1],1.),'lawn':([.34,.44,.22,1],1.),'leaf':([.27,.38,.19,1],1.),'leaf2':([.40,.49,.27,1],1.),'fur':([.80,.74,.62,1],1.),'fur2':([.16,.12,.09,1],1.),'curtain':([.78,.73,.62,1],1.),'awnA':([.90,.87,.78,1],1.),'awnB':([.60,.24,.18,1],1.),'context':([.74,.72,.67,1],1.),'step':([.52,.43,.32,1],1.)}
class L:
    """A wall plane between two plan points; s runs from a to b, o outward (toward the point `to`)."""
    def __init__(s,m,a,b,to): s.m=m;s.a=np.array(a,float);d=np.array(b,float)-s.a;s.len=math.hypot(*d);s.d=d/s.len;n=np.array([-s.d[1],s.d[0]]);s.nn=n if n@(np.array(to,float)-s.a)>0 else -n;s.n=np.array([s.nn[0],0,s.nn[1]])
    def P(s,t,y,o): q=s.a+s.d*t+s.nn*o;return (q[0],y,q[1])
    def quad(s,mat,pts): p=[s.P(*q) for q in pts];n=sum(np.cross(np.subtract(p[i],p[0]),np.subtract(p[i+1],p[0])) for i in range(1,len(p)-1));s.m.poly(mat,p if n@s.n>0 else p[::-1])
    def face(s,mat,pts,o=0.): s.quad(mat,[(t,y,o) for t,y in pts])
    def solid(s,mat,pts,o0,o1):
        s.face(mat,pts,o1);s.m.poly(mat,[s.P(t,y,o0) for t,y in pts],two_sided=True)
        for (a,b),(c,e) in zip(pts,pts[1:]+pts[:1]): s.m.poly(mat,[s.P(a,b,o0),s.P(c,e,o0),s.P(c,e,o1),s.P(a,b,o1)],two_sided=True)
    def box(s,mat,t0,t1,y0,y1,o0,o1): s.solid(mat,K.R4(t0,t1,y0,y1) if hasattr(K,'R4') else [(t0,y0),(t1,y0),(t1,y1),(t0,y1)],o0,o1)
    def at(s,t,o=0): q=s.a+s.d*t+s.nn*o;return (float(q[0]),float(q[1]))
rng=np.random.default_rng(1905)
def beam(m,mat,p,q,r=.2):
    """square timber"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;d/=np.linalg.norm(d);a=np.cross(d,[0,1,0]);a=np.array([1.,0,0]) if np.linalg.norm(a)<.01 else a/np.linalg.norm(a);b=np.cross(d,a)
    c=[(a*x+b*y)*r for x,y in((1,1),(-1,1),(-1,-1),(1,-1))]
    for i in range(4): j=(i+1)%4;m.poly(mat,[p+c[i],p+c[j],q+c[j],q+c[i]],two_sided=True)
    m.poly(mat,[p+k for k in c],two_sided=True);m.poly(mat,[q+k for k in c],two_sided=True)
log=lambda m,p,q,r=.3,mat='log':m.cyl(mat,p,q,r,seg=8,cap='logend')
def plank(w,mats,t0,t1,y0,y1,o,wd=.8,lap=None,thick=.12):
    """upright slabs of uneven width; lap: courses of bark slabs"""
    t=t0;ys=[(y0,y1)] if not lap else [(y0+(y1-y0)*i/lap,y0+(y1-y0)*(i+1)/lap) for i in range(lap)]
    for a,b in ys:
        t=t0
        while t<t1-.05: e=min(t1,t+wd*rng.uniform(.7,1.35));w.box(mats[rng.integers(len(mats))],t,e,a-(.1 if lap else 0),b+(rng.uniform(0,.25) if lap else 0),o,o+thick*rng.uniform(.6,1.5));t=e
def painted(w,t0,t1,y0,y1,o,trees=1.):
    """a painted landscape cloth"""
    n=max(3,int((t1-t0)/4));h=y1-y0;ts=np.linspace(t0,t1,n+1);a=y0+h*(.42+.10*np.sin(ts*.31+t0)+.05*np.sin(ts*.9));w.face('sky',[(t0,y0),(t1,y0),(t1,y1),(t0,y1)],o)
    for i in range(n): w.face('hill',[(ts[i],y0),(ts[i+1],y0),(ts[i+1],a[i+1]),(ts[i],a[i])],o+.03);w.face('meadow',[(ts[i],y0),(ts[i+1],y0),(ts[i+1],y0+h*.22),(ts[i],y0+h*.22)],o+.05)
    for _ in range(int((t1-t0)*.35*trees)):
        c,k,r=rng.uniform(t0+1,t1-1),rng.uniform(.35,.85)*h,rng.uniform(.5,1.1);b=y0+h*rng.uniform(.05,.2);w.face('conifer',[(c-r,b),(c+r,b),(c,min(y1-.1,b+k))],o+.07+rng.uniform(0,.02))
def shed(m,F,B,yf,yb,ov,mat='tar',front=.35):
    """a lean-to roof between its front edge and back wall, thick enough to show"""
    for i in range(len(F)-1):
        a,b,c,d=F[i],F[i+1],B[i+1],B[i];t=[(a[0],yf(a)+front,a[1]),(b[0],yf(b)+front,b[1]),(c[0],yb(c)+front,c[1]),(d[0],yb(d)+front,d[1])];m.poly(mat,t,two_sided=True);m.poly('under',[(x,y-front,z) for x,y,z in t],two_sided=True);m.poly('board',[t[0],t[1],(b[0],yf(b),b[1]),(a[0],yf(a),a[1])],two_sided=True)
    for a,d in((F[0],B[0]),(F[-1],B[-1])): m.poly('board',[(a[0],yf(a)+front,a[1]),(d[0],yb(d)+front,d[1]),(d[0],yb(d),d[1]),(a[0],yf(a),a[1])],two_sided=True)
def inset(F,B,d):
    """front edge moved back under the roof (mitred)"""
    ls=[]
    for i in range(len(F)-1): w=L(None,F[i],F[i+1],B[i]);ls.append((w.a+w.nn*d,w.d))
    o=[tuple(ls[0][0])]
    for (p,d1),(q,d2) in zip(ls[:-1],ls[1:]): t=np.linalg.solve(np.c_[d1,-d2],q-p);o.append(tuple(p+d1*t[0]))
    w=L(None,F[-2],F[-1],B[-1]);o.append(w.at(w.len,d));return o
def flag(m,c,y0,y1,L=6.,d=(-.76,-.65)):
    """staff and flag, blown toward the north-east as in the photographs"""
    K.pole(m,c,y0,y1,mat='trim');h=L*.55;n=6;top=y1-.4;X=lambda s:(c[0]+d[0]*L*s-d[1]*.35*math.sin(s*5),c[1]+d[1]*L*s+d[0]*.35*math.sin(s*5));Y=lambda s,t:top-h*t-L*.16*s-.12*math.sin(s*6)
    for i in range(7):
        for k in range(n):
            a,b=k/n,(k+1)/n;p,q=X(a),X(b)
            if i<4 and b<=.51: m.poly('blue',[(p[0],Y(a,i/7),p[1]),(q[0],Y(b,i/7),q[1]),(q[0],Y(b,(i+1)/7),q[1]),(p[0],Y(a,(i+1)/7),p[1])],two_sided=True)
            else: m.poly('red' if i%2==0 else 'trim',[(p[0],Y(a,i/7),p[1]),(q[0],Y(b,i/7),q[1]),(q[0],Y(b,(i+1)/7),q[1]),(p[0],Y(a,(i+1)/7),p[1])],two_sided=True)
def birdhouse(m,F,B,hf,hb,ov,cell=12.,scenes=(),ends=('wire','wire')):
    yf,yb=(lambda p:g(*p)+hf),(lambda p:g(*p)+hb);shed(m,F,B,yf,yb,ov);C=inset(F,B,ov)
    for i in range(len(F)-1):
        w=L(m,C[i],C[i+1],F[i]);b=L(m,B[i],B[i+1],F[i]);n=max(1,round(w.len/5.85));y=lambda t:g(*w.at(t));top=lambda t:yf(w.at(t))-ov*(hf-hb)/14
        w.solid('board',[(0,y(0)-.6),(w.len,y(w.len)-.6),(w.len,y(w.len)+1.25),(0,y(0)+1.25)],-.08,.08);w.face('wire',[(0,y(0)+1.25),(w.len,y(w.len)+1.25),(w.len,top(w.len)),(0,top(0))],0);w.m.poly('wire',[w.P(0,y(0)+1.25,-.02),w.P(0,top(0),-.02),w.P(w.len,top(w.len),-.02),w.P(w.len,y(w.len)+1.25,-.02)])
        w.solid('timber',[(0,top(0)-.55),(w.len,top(w.len)-.55),(w.len,top(w.len)),(0,top(0))],-.12,.12)
        for k in range(n+1): t=w.len*k/n;w.box('timber',max(0,t-.15),min(w.len,t+.15),y(t)-.5,top(t),-.17,.17)
        for t in(.33,.62): w.solid('timber',[(0,y(0)+1.25+(hf-2)*t),(w.len,y(w.len)+1.25+(hf-2)*t),(w.len,y(w.len)+1.35+(hf-2)*t),(0,y(0)+1.35+(hf-2)*t)],-.04,.04)
        yb0=lambda t:yb(b.at(t));b.solid('board',[(0,g(*B[i])-.6),(b.len,g(*B[i+1])-.6),(b.len,yb0(b.len)),(0,yb0(0))],-.12,0);nc=max(1,round(b.len/cell))
        for k in range(nc+1):
            t=k/nc;p,q=w.at(w.len*t,-.1),b.at(b.len*t)
            if 0<k<nc or i>0: v=L(m,q,p,w.at(w.len*t+5));yy=g(*q);v.solid('board2',[(0,yy),(v.len*.62,yy),(v.len*.62,yy+4.2),(0,yy+4.2)],-.06,.06);v.face('wire',[(v.len*.62,yy),(v.len,yy),(v.len,yy+hb),(v.len*.62,yy+hb)],0)
            if k<nc:
                t0,t1=b.len*k/nc+.3,b.len*(k+1)/nc-.3;yy=g(*b.at(t0))
                if (i,k) in scenes: painted(b,t0-.25,t1+.25,yy+.2,yy+hb-.5,.05)
                else:
                    for r in(2.6,4.4): log(m,b.P(t0,yy+r,2.2+r*.3),b.P(t1,yy+r,2.2+r*.3),.09)                      # perches (assumed)
                    b.box('board2',t0+1,t0+4,yy+4.6,yy+6.3,0,1.2);b.box('dark',t0+2.1,t0+2.9,yy+5.,yy+5.8,1.2,1.22)
                j=w.len*(k+.5)/nc;w.box('trim',j-.18,j+.18,y(j)+5.,y(j)+5.6,.05,.09)                                 # number card on the wire
    for e,(i,j) in zip(ends,((0,0),(-1,-1))):
        v=L(m,B[i],C[i],np.array(C[i])*2-np.array(C[1 if i==0 else -2]));yy=g(*C[i]);p=[(0,yy-.6),(v.len,yy-.6),(v.len,yy+hf-ov*(hf-hb)/14),(0,yy+hb)]
        if e=='board': v.solid('board',p,-.08,.08)
        else: v.solid('board',[p[0],p[1],(v.len,yy+1.25),(0,yy+1.25)],-.08,.08);v.face('wire',[(0,yy+1.25),(v.len,yy+1.25),p[2],p[3]],0);v.m.poly('wire',[v.P(*c,-.01) for c in([(0,yy+1.25),(v.len,yy+1.25),p[2],p[3]][::-1])]);[v.box('timber',t-.15,t+.15,yy,yy+hb,-.15,.15) for t in(.2,v.len*.5)]
    return C
def poles_on(m,C,at,y1,y0h):
    line=LineString(C)
    for k in at: p=line.interpolate(k);flag(m,(p.x,p.y),g(p.x)+y0h,y1,5.6)
def west(m):
    hb=Q['HW']-3.2;C=birdhouse(m,P.W_FRONT,P.W_BACK,Q['HW'],hb,Q['ov'],scenes={(0,0),(0,1)});poles_on(m,C,(.2,11.8,23.6,32.6,42.5,53.2,64.),49.2,Q['HW']-1)
    D=[P.W_BACK[-1]]+[C[-1]];pts=[C[0],C[1],C[2]]
    for a,b in((C[0],C[1]),(C[1],C[2]),(C[2],P.W_BACK[-1])):                                                       # the white canvas above the roof edge
        w=L(m,a,b,(395,130) if b!=P.W_BACK[-1] else (366,175));lo=lambda t,b=b,w=w:g(*w.at(t))+(Q['HW']+.1 if b!=P.W_BACK[-1] else Q['HW']-3.0*t/w.len);w.solid('canvas',[(0,lo(0)),(w.len,lo(w.len)),(w.len,(40.2 if b!=P.W_BACK[-1] else 39.)),(0,40.2)],-.05,.05)
        for t in np.arange(0,w.len,5.3): w.box('timber',t,t+.15,lo(t),40.,-.3,-.05)
def east(m): C=birdhouse(m,P.E_FRONT,P.E_BACK,Q['HE']-.1,Q['HE']-2.8,Q['ov'],scenes={(0,0),(0,1)});poles_on(m,C,(.2,11.6,23.3,35.5,47.),50.4,Q['HE']-1)
def south(m): C=birdhouse(m,P.S_FRONT,P.S_BACK,Q['HS'],Q['HS']-2.6,2.2,scenes={(1,0),(1,1),(0,8)},cell=11.8);poles_on(m,C,(6,25,44,63,82,100,112,123),50.,Q['HS']-1)
def aviary(m):
    c=np.array(P.AVIARY);a0=math.atan2(171.5-c[1],370.3-c[0]);y=g(*c);E,A=y+Q['AE'],y+Q['AP'];pt=lambda r,k:tuple(c+r*np.array([math.cos(a0+k*math.pi/4),math.sin(a0+k*math.pi/4)]))
    for k in range(8):
        a,b=pt(P.AV_R,k),pt(P.AV_R,k+1);w=L(m,a,b,pt(20,k+.5));w.box('board',0,w.len,y-1.,y+1.5,-.1,.1);w.box('board2',0,w.len,y+1.4,y+1.6,-.12,.2);w.face('wire',[(0,y+1.5),(w.len,y+1.5),(w.len,E),(0,E)],0);w.m.poly('wire',[w.P(0,y+1.5,-.02),w.P(0,E,-.02),w.P(w.len,E,-.02),w.P(w.len,y+1.5,-.02)])
        m.cyl('board',(a[0],y-1,a[1]),(a[0],E+.6,a[1]),.3,seg=6,cap=None);w.box('timber',w.len/2-.1,w.len/2+.1,y+1.5,E,-.08,.08);w.box('timber',0,w.len,y+5.8,y+5.95,-.05,.05);w.box('timber',0,w.len,E-.2,E+.5,-.12,.12)
        p,q=pt(P.AV_R+2.3,k),pt(P.AV_R+2.3,k+1);r=[(p[0],E,p[1]),(q[0],E,q[1]),(c[0],A,c[1])];m.poly('roofc',r,two_sided=True);m.poly('under',[(x,v-.12,z) for x,v,z in r],two_sided=True);m.poly('board',[(p[0],E-.35,p[1]),(q[0],E-.35,q[1]),(q[0],E+.05,q[1]),(p[0],E+.05,p[1])],two_sided=True)
    m.cyl('timber',(c[0],y,c[1]),(c[0],A,c[1]),.25,seg=6,cap=None);flag(m,tuple(c),A-.3,A+17,8.)
    for h in(3.5,6.): log(m,(c[0]-6,y+h,c[1]),(c[0]+6,y+h,c[1]),.1);log(m,(c[0],y+h+.4,c[1]-6),(c[0],y+h+.4,c[1]+6),.1)
FR=(445.,525.,165.,179.3,35.5,40.4)
def frame(m):
    """the open timber frame down the middle of the yard (not on the Sanborn)"""
    u0,u1,v0,v1,E,A=FR;c=(v0+v1)/2;us=np.linspace(u0,u1,6)
    for u in us:
        for v in(v0,v1): beam(m,'timber',(u,g(u)-.5,v),(u,E,v),.3)
        beam(m,'timber',(u,E-.2,v0),(u,E-.2,v1),.28)
        for s,v in((1,v0),(-1,v1)): beam(m,'timber',(u,E,v-s*.9),(u,A,c),.24);beam(m,'timber',(u,E-3.4,v),(u,E-.3,v+s*3.2),.17)
        for s in(-1,1): beam(m,'timber',(u,E,c+s*3.4),(u,A-2.4,c+s*4.),.13)
    for v,y in((v0,E),(v1,E),(c,A)): beam(m,'timber',(u0-.3,y,v),(u1+.3,y,v),.24)
    for v in(v0,v1):
        for u in np.arange(u0+8,u1,16): beam(m,'timber',(u,g(u)-.3,v),(u,E,v),.18)
        w=L(m,(u0,v),(u1,v),(480,v+(9 if v==v1 else -9)));w.face('wire',[(0,g(u0)),(w.len,g(u1)),(w.len,g(u1)+5),(0,g(u0)+5)]);w.m.poly('wire',[w.P(0,g(u0),0),w.P(0,g(u0)+5,0),w.P(w.len,g(u1)+5,0),w.P(w.len,g(u1),0)]);beam(m,'timber',(u0,g(u0)+5,v),(u1,g(u1)+5,v),.1)
    w=L(m,(u1+.4,v0),(u1+.4,v1),(500,170));beam(m,'timber',(u1,g(u1)+3.,v0),(u1,g(u1)+3.,v1),.2);painted(w,0,w.len,g(u1)+3.2,E-1.2,0,.3);m.poly('board',[w.P(0,g(u1)+3.2,-.06),w.P(0,E-1.2,-.06),w.P(w.len,E-1.2,-.06),w.P(w.len,g(u1)+3.2,-.06)],two_sided=True)
def stable(m):
    F,B=P.ST_FRONT,P.ST_BACK;hf,hb=38.45-g(480),9.2;w=L(m,*F,(480,170));b=L(m,*B,(480,170));X=lambda o,y:[(w.at(-1.5,o)),(w.at(w.len+1.,o))]
    ed=[w.at(-1.5,1.5),w.at(w.len+1,1.5)];bk=[b.at(-1.5,-.4),b.at(b.len+1,-.4)];shed(m,ed,bk,lambda p:g(*p)+hf,lambda p:g(*p)+hb,1.5);G=lambda t:g(*w.at(t));T=w.len*P.ST_ROOM;top=lambda t:G(t)+hf-.25
    b.solid('board',[(0,g(*B[0])-.6),(b.len,g(*B[1])-.6),(b.len,g(*B[1])+hb),(0,g(*B[0])+hb)],-.15,0)
    for p,q,to in((F[0],B[0],(400,205)),(F[1],B[1],(560,195)),(w.at(T),b.at(b.len*P.ST_ROOM),(400,200))): v=L(m,p,q,to);yy=g(*p);v.solid('board',[(0,yy-.6),(v.len,yy-.6),(v.len,yy+hb),(0,yy+hf-.3)],-.1,.1)
    # stalls: 12 ft bays with a middle post, wired doors over a boarded foot
    n=5;bw=T/n
    for k in range(n):
        t0,t1=k*bw,(k+1)*bw;y=G(t0)
        for t in(t0,t0+bw/3,t0+bw*2/3): w.box('timber',t-.13,t+.13,y-.5,top(t),-.15,.15)
        w.box('board',t0,t1,y-.4,y+3.7,-.1,0);w.box('timber',t0,t1,y+3.6,y+3.85,-.12,.16);w.box('timber',t0,t1,y+6.8,y+7.05,-.12,.16);w.face('wire',[(t0,y+3.85),(t1,y+3.85),(t1,y+6.8),(t0,y+6.8)],.02);w.box('timber',t0+bw/3-.45,t0+bw/3-.2,y,y+6.9,0,.12)
        w.box('dark',t0+bw*.42,t0+bw*.62,y+7.1,y+7.5,.16,.2);w.box('letter',t0+bw*.48,t0+bw*.56,y+7.6,y+8.05,.16,.2)
        v=L(m,w.at(t1,-.2),b.at(b.len*P.ST_ROOM*(k+1)/n),w.at(t1+4))
        if k<n-1: v.solid('board2',[(0,y),(v.len,y),(v.len,y+6.),(0,y+7.)],-.06,.06)
        if k%2==0: s=t0+bw*.5;w.box('board',s-1.8,s+1.8,y+1.4,y+1.55,.5,1.5);[w.box('board',s+q-.1,s+q+.1,y,y+1.4,.6,1.4) for q in(-1.5,1.5)];w.box('board',s-1.8,s+1.8,y+2.1,y+2.5,.45,.55)
    # exhibit room: board and batten, a door each side of a card, a window
    o=[(T+a,T+b,c,d) for a,b,c,d in((15.,18.,0,7.4),(28.8,32.,0,7.),(35.2,38.2,0,6.7))];y=G(T+20);op=[K.rect(a,b,y+c,y+d) for a,b,c,d in o[1:]]+[K.rect(T+15.3,T+18.3,y+3.2,y+7.2)];
    K.panel(w,'board',Polygon([(T,G(T)-.5),(w.len,G(w.len)-.5),(w.len,top(w.len)),(T,top(T))]),op,thick=.25,reveal='timber',back='board2')
    for t in np.arange(T+.5,w.len,.95):
        if not any(q.bounds[0]-.05<t<q.bounds[2]+.05 for q in op): w.box('board2',t-.07,t+.07,G(t),top(t),0,.08)
    K.window(w,T+16.8,y+3.2,3.,4.,-.1,panes=(3,4),mat='timber');w.box('trim',T+27.9,T+30.2,y+7.4,y+8.4,.05,.1)
    for t,y1 in((-.8,50.4),(22.4,50.5),(47.7,50.2),(71.9,50.),(96.7,50.6)): c=w.at(t,-1.);flag(m,c,G(t)+hf,y1,8. if t<40 else 6.)
def cabin(m):
    C=P.CABIN;cen=np.mean(C,0);yb=26.1-.7;N=10;pitch=.86;r=.45;E=yb+N*pitch
    names=['S','W','N','E'];holes={'S':[(3.55-1.6,3.55+3.2+.0),(23.2-3.2-.0,23.2+.2)],'E':[(9.,12.4)]}
    walls=[L(m,C[i],C[(i+1)%4],2*np.array(C[i])-cen) for i in range(4)]
    win=[(11.2,14.5),(24.3,27.6)];o=walls[0]
    # windows by the picture rays: v 195.0-198.2 and 208.3-211.5
    win=[(8.1,11.3),(21.4,24.6)]
    for i,w in enumerate(walls):
        cut=win if i==0 else [(10.,13.4)] if i==3 else [];w_lo,w_hi=(27.8,32.7) if i==0 else (yb-1,32.6)
        for k in range(N+1):
            y=yb+(k+.5*(i%2))*pitch;seg=[(-1.0,w.len+1.0)]
            for a,b in cut:
                if w_lo-.1<y<w_hi: seg=[z for p,q in seg for z in((p,min(q,a)),(max(p,b),q)) if z[1]-z[0]>.05]
            for a,b in seg: log(m,w.P(a,y,-.45),w.P(b,y,-.45),r*rng.uniform(.9,1.05))
        w.face('dark',[(0,yb),(w.len,yb),(w.len,E),(0,E)],-.55);
        for a,b in cut:
            w.box('timber',a-.25,a,w_lo,w_hi,-.6,.08);w.box('timber',b,b+.25,w_lo,w_hi,-.6,.08);w.box('timber',a-.25,b+.25,w_hi,w_hi+.25,-.6,.08);w.box('timber',a-.4,b+.4,w_lo-.2,w_lo,-.6,.2)
            if i==0:
                w.face('curtain',[(a,w_lo),(b,w_lo),(b,w_hi),(a,w_hi)],-.3);[w.box('timber',a+(b-a)*q/3-.05,a+(b-a)*q/3+.05,w_lo,w_hi,-.28,-.2) for q in(1,2)];[w.box('timber',a,b,w_lo+(w_hi-w_lo)*q/4-.05,w_lo+(w_hi-w_lo)*q/4+.05,-.28,-.2) for q in(1,2,3)]
            else: w.box('board2',a,b,w_lo,w_hi,-.4,-.3)
    # shake roof
    EV=g(377)+Q['CE'];RG=g(377)+Q['CR'];f=np.array(C,float);ax=(f[1]-f[0])/np.linalg.norm(f[1]-f[0]);cr=np.array([ax[1],-ax[0]]);cr=cr if cr@(f[0]-f[3])>0 else -cr;p0,p1=(f[0]+f[3])/2-ax*.9,(f[1]+f[2])/2+ax*1.2;half=np.linalg.norm(f[0]-f[3])/2+1.1;nc=6
    for s in(1,-1):
        for k in range(nc):
            a,b=1-k/nc,1-(k+1.25)/nc;b=max(b,0);ya,yc=EV+(RG-EV)*(1-a),EV+(RG-EV)*(1-b);t=0;Ln=np.linalg.norm(p1-p0)
            while t<Ln-.05:
                e=min(Ln,t+rng.uniform(.45,.85));dy=rng.uniform(0,.08);q=[p0+ax*t+cr*s*half*a,p0+ax*e+cr*s*half*a,p0+ax*e+cr*s*half*b,p0+ax*t+cr*s*half*b];h=[ya+.22+dy,ya+.22+dy,yc+.1,yc+.1];V=[(c[0],y,c[1]) for c,y in zip(q,h)];m.poly('shake',V if s*1>0 else V[::-1],two_sided=True);m.poly('board2',[V[0],V[1],(V[1][0],ya+.02,V[1][2]),(V[0][0],ya+.02,V[0][2])],two_sided=True);t=e
        for t in(.9,14,Ln-1.2): c=p0+ax*t;beam(m,'log',(c[0],RG-.15,c[1]),(*(c+cr*s*half)[:1],EV-.15,(c+cr*s*half)[1]),.13)
    for e,p in((0,(f[0],f[3])),(1,(f[1],f[2]))):
        w=L(m,p[0],p[1],2*p[0]-f[1-e] if 0 else np.array(p[0])*2-f[1 if e==0 else 0]);M=w.len/2
        for k in range(1,6):
            y=E+(k-.4)*.72;hw=M*(1-(y-EV)/(RG-EV))
            if hw>.4: log(m,w.P(M-hw,y,-.45),w.P(M+hw,y,-.45),.36)
        w.face('dark',[(0,E),(w.len,E),(M,RG)],-.6)
    # porch at the east end
    a,b=P.PORCH;w=L(m,a,b,(370,170));yp=26.1;
    for t in(0,w.len/2,w.len): c=w.at(t);log(m,(c[0],yp-.8,c[1]),(c[0],31.8,c[1]),.33)
    log(m,w.P(-1.,31.9,0),w.P(w.len+1,31.9,0),.28);h=[f[0]+cr*.9,f[3]-cr*.9];n=26
    for k in range(n):
        s,t=k/n,(k+1)/n;p,q=h[0]+(h[1]-h[0])*s,h[0]+(h[1]-h[0])*t;x,z=np.array(w.at(-1+(w.len+2)*s,1.)),np.array(w.at(-1+(w.len+2)*t,1.));m.poly('shake',[(x[0],31.95+.05*(k%2),x[1]),(z[0],31.95+.05*(k%2),z[1]),(q[0],34.,q[1]),(p[0],34.,p[1])],two_sided=True)
    m.poly('board',[(*a[:1],yp-.35,a[1]),(b[0],yp-.35,b[1]),(f[3][0],yp-.35,f[3][1]),(f[0][0],yp-.35,f[0][1])],two_sided=True)
    for p,q in((a,tuple(f[0])),(b,tuple(f[3])),(a,w.at(w.len*.32)),(w.at(w.len*.68),b)):
        for y in(yp+.6,yp+2.6): log(m,(p[0],y,p[1]),(q[0],y,q[1]),.14)
        log(m,(p[0],yp+.6,p[1]),((p[0]+q[0])/2,yp+2.6,(p[1]+q[1])/2),.11);log(m,((p[0]+q[0])/2,yp+2.6,(p[1]+q[1])/2),(q[0],yp+.6,q[1]),.11)
    # pelts on the south wall: a pale one and a big dark one
    w=walls[0];sk=lambda c,y,k,mat:w.solid(mat,[(c+x*k,y+z*k) for x,z in((-.35,1.5),(-.9,1.25),(-.75,.8),(-.5,.7),(-.55,-.5),(-.95,-1.1),(-.7,-1.35),(-.25,-.95),(0,-1.5),(.25,-.95),(.7,-1.35),(.95,-1.1),(.55,-.5),(.5,.7),(.75,.8),(.9,1.25),(.35,1.5),(0,1.9))],.05,.14);sk(16.9,30.9,1.05,'fur');sk(4.7,30.4,1.5,'fur2')
def fences(m):
    def boards(a,b,to,h=10.,canvas=0.,scene=False):
        w=L(m,a,b,to);y=lambda t:g(*w.at(t))
        for t in np.arange(0,w.len,1.): e=min(w.len,t+.97);w.box('board' if int(t)%3 else 'board2',t,e,y(t)-.8,y(t)+h,-.1,0)
        if scene: painted(w,0,w.len,y(0)+.3,y(0)+h-1.8 if h<9 else 33.,.1)
        return w
    for ln in P.FENCE[1:]:
        for a,b in zip(ln[:-1],ln[1:]): boards(a,b,(470,170))
    a,b=(357.2,184.),P.W_BACK[-1];w=boards(a,b,(400,165),8.,scene=False);painted(w,0,w.len,g(358)+.2,33.05,.1,1.3);w.solid('canvas',[(0,33.),(w.len,33.),(w.len,39.),(0,38.8)],.04,.12)                       # canvas over the painted mountains, cabin to bird house
    boards(P.CABIN[2],P.PORCH[1],(400,200),8.)
    a,b=P.YARD[-1],P.W_BACK[0];w=L(m,a,b,(405,72));y=g(385);[w.box('board',t,min(w.len,t+.95),y-.6,y+8.3,-.12,0) for t in np.arange(0,w.len,1.)];painted(w,0,w.len,y+.2,y+8.2,.06,1.4)
def yucca(m,x,z,y,s=1.,n=26):
    for _ in range(n): a,e=rng.uniform(0,2*math.pi),rng.uniform(.35,1.35);l=s*rng.uniform(1.6,2.6);d=np.array([math.cos(a)*math.cos(e),math.sin(e),math.sin(a)*math.cos(e)])*l;q=np.array([-math.sin(a),0,math.cos(a)])*.09*s;b=np.array([x,y+.2,z]);m.poly('leaf2' if rng.random()<.5 else 'leaf',[b-q,b+q,b+d],two_sided=True)
def bush(m,x,z,y,r,h,n=70):
    for _ in range(n): v=rng.normal(size=3);v/=np.linalg.norm(v);c=np.array([x,y+h*.5,z])+v*[r,h*.5,r]*rng.uniform(.5,1.);a,b=rng.normal(size=(2,3))*.3;m.poly('leaf' if rng.random()<.6 else 'leaf2',[c-a,c-b,c+a],two_sided=True)
def rocks(m,pts,s0=.4,s1=1.):
    for x,z,y in pts:
        r=rng.uniform(s0,s1);k=rng.uniform(.6,1.,8);t=[(x+r*k[i]*math.cos(i*1.05),y+r*rng.uniform(-.2,.15),z+r*k[i]*math.sin(i*1.05)) for i in range(6)];q=(x+rng.uniform(-.2,.2)*r,y+r*rng.uniform(.55,.95),z+rng.uniform(-.2,.2)*r)
        for i in range(6): m.poly('rock' if rng.random()<.7 else 'rock2',[t[i],q,t[(i+1)%6]],two_sided=True)
POND=[(408.7,168.8),(406.7,175.7),(398.5,177),(390.5,183),(389.5,197),(409,202),(430.5,198.5),(428.7,186.3),(426,178.1)];PEN=[(413.1,165.5),(432.5,176),(441.9,178.3),(445,179.3),(445,165),(428,162.5)]
def rustic(m,ring,h=2.9,solid=(),mesh=True):
    n=len(ring)
    for i in range(n):
        a,b=np.array(ring[i],float),np.array(ring[(i+1)%n],float);l=math.hypot(*(b-a));k=max(1,round(l/8.5));y=lambda p:g(*p);log(m,(a[0],y(a)-.8,a[1]),(a[0],y(a)+h+.1,a[1]),.33);d=(b-a)/l
        log(m,(*(a-d*.7)[:1],y(a)+h,(a-d*.7)[1]),(*(b+d*.7)[:1],y(b)+h,(b+d*.7)[1]),.23)
        for j in range(1,k): p=a+(b-a)*j/k;log(m,(p[0],y(p)-.8,p[1]),(p[0],y(p)+h,p[1]),.27)
        m.poly('wire',[(a[0],y(a),a[1]),(b[0],y(b),b[1]),(b[0],y(b)+h,b[1]),(a[0],y(a)+h,a[1])],two_sided=True)
        if i in solid: L(m,a,b,a+[5,5]).box('board',0,l,y(a)-.3,y(a)+.8,-.1,.1)
def grounds(m):
    rustic(m,POND,solid=(0,7));rustic(m,PEN);c=(409.5,189.);W=lambda k,n=40:[(c[0]+16*k*math.cos(t)*(1+.08*math.sin(3*t)),c[1]+9*k*math.sin(t)*(1+.08*math.cos(2*t))) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
    y=g(410);m.poly('soil',[(x,g(x)+.05,z) for x,z in Polygon(POND).buffer(-.3).exterior.coords[:-1]],two_sided=True);m.poly('water',[(x,y+.22,z) for x,z in W(.92)],two_sided=True)
    rocks(m,[(x+rng.uniform(-.6,.6),z+rng.uniform(-.6,.6),y+.1) for x,z in W(.97,64)]);rocks(m,[(417+rng.normal()*2.4,190.5+rng.normal()*1.2,y+.15) for _ in range(38)],.5,1.1)
    for x,z,s in((404.5,178,1.),(409.5,173.5,1.3),(412,176.5,1.1),(418,177.5,1.2),(423.5,181,1.3),(426,184,1.),(395,195,1.),(428,193,1.)): yucca(m,x,z,g(x),s)
    for x,z,r,h in((417,190,1.6,4.),(396,199,1.3,4.),(425.5,196.5,1.4,3.),(394,184,1.2,2.5)): bush(m,x,z,g(x),r,h)
    for x,z in((417,166.5),(421,168),(426,170),(431,172.5),(436,175),(441,175),(438,169),(432,166.5),(427,165)): yucca(m,x,z,g(x),1.1)
    for i in range(5): x=411.2+i*3.6;z=167.6+i*2.05;log(m,(x-1.1,g(x)+.02,z+1.8),(x+1.1,g(x)+.02,z-1.8),.16)                       # log path between the pens
    # the flower bed: a grass diamond, a round of soil, one big plant
    c=(392.5,132.);y=g(c[0]);d=[(c[0]+5.4*math.copysign(abs(math.cos(t))**1.35,math.cos(t)),c[1]+8.8*math.copysign(abs(math.sin(t))**1.35,math.sin(t))) for t in np.linspace(0,2*math.pi,32,endpoint=False)];m.poly('lawn',[(x,y+.22,z) for x,z in d],two_sided=True)
    for p,q in zip(d,d[1:]+d[:1]): m.poly('soil',[(p[0],y-.2,p[1]),(q[0],y-.2,q[1]),(q[0],y+.22,q[1]),(p[0],y+.22,p[1])],two_sided=True)
    m.poly('soil',[(c[0]+2.8*math.cos(t),y+.3,c[1]+3.6*math.sin(t)) for t in np.linspace(0,2*math.pi,24,endpoint=False)],two_sided=True);bush(m,*c,y+.2,1.9,1.4,60);m.cyl('bark',(c[0],y,c[1]),(c[0],y+3.4,c[1]),.1,seg=5,cap=None)
    for k in range(5): a=k*1.3;p=np.array([c[0],y+2.+k*.35,c[1]]);e=np.array([math.cos(a),0,math.sin(a)]);q=np.array([-e[2],0,e[0]]);m.poly('leaf',[p,p+e*1.+q*.7-[0,.3,0],p+e*1.8-[0,1.1,0],p+e*1.-q*.7-[0,.3,0]],two_sided=True)
    m.cyl('bark2',(404.6,g(404)-1,142.3),(404.6,g(404)+34,142.3),.55,seg=10,cap='logend');bush(m,402.6,143.5,g(402),1.5,3.2)
    for (a,b) in(((407.5,58),(408.5,68)),((409,69),(410,78))): w=L(m,a,b,(395,60));y=g(405);w.box('board',0,w.len,y+1.4,y+1.55,0,1.2);[w.box('board2',t,t+.15,y,y+1.4,.1,1.1) for t in(.8,w.len-1)]
    # the striped stand by the west bird house
    c=np.array([391.5,72.]);y=g(390);m.cyl('timber',(c[0],y,c[1]),(c[0],y+8.6,c[1]),.12,seg=6,cap=None)
    for k in range(16):
        a,b=[2*math.pi*(k+i)/16 for i in(0,1)];p,q=[(c[0]+4.4*math.cos(t),y+6.6,c[1]+4.4*math.sin(t)) for t in(a,b)];mt='awnA' if k%2 else 'awnB';m.poly(mt,[p,q,(c[0],y+8.6,c[1])],two_sided=True);m.poly(mt,[p,q,(q[0],y+5.9,q[2]),(p[0],y+5.9,p[2])],two_sided=True)
    m.box('board',c[0]-1.8,c[0]+1.8,y+2.6,y+2.8,c[1]-1,c[1]+1);[m.box('board2',c[0]+a-.1,c[0]+a+.1,y,y+2.6,c[1]+b-.1,c[1]+b+.1) for a in(-1.6,1.6) for b in(-.8,.8)]
# ---- the gate
STROKE={'H':[[(0,0),(0,1)],[(1,0),(1,1)],[(0,.5),(1,.5)]],'O':[[(.25,0),(0,.22),(0,.78),(.25,1),(.75,1),(1,.78),(1,.22),(.75,0),(.25,0)]],'M':[[(0,0),(0,1),(.5,.2),(1,1),(1,0)]],'E':[[(1,1),(0,1),(0,0),(1,0)],[(0,.5),(.65,.5)]],'R':[[(0,0),(0,1),(.7,1),(1,.82),(1,.62),(.7,.45),(0,.45)],[(.55,.45),(1,0)]],'D':[[(0,0),(0,1),(.65,1),(1,.75),(1,.25),(.65,0),(0,0)]],'A':[[(0,0),(.5,1),(1,0)],[(.22,.4),(.78,.4)]],'V':[[(0,1),(.5,0),(1,1)]],'N':[[(0,0),(0,1),(1,0),(1,1)]],'P':[[(0,0),(0,1),(.7,1),(1,.82),(1,.62),(.7,.45),(0,.45)]],'T':[[(0,1),(1,1)],[(.5,1),(.5,0)]],'F':[[(0,0),(0,1),(1,1)],[(0,.52),(.65,.52)]]}
def sign(w,word,s0,s1,y0,y1):
    n=len(word);p=(s1-s0)/(n-.3);cw=p*.7
    for i,ch in enumerate(word):
        for ln in STROKE[ch]:
            q=[(s0+i*p+x*cw,y0+y*(y1-y0)) for x,y in ln]
            for a,b in zip(q[:-1],q[1:]):
                l=math.hypot(b[0]-a[0],b[1]-a[1]);nx,ny=-(b[1]-a[1])/l*.13,(b[0]-a[0])/l*.13;w.solid('bark',[(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)],.25,.4);k=max(2,round(l/.62));K.bulbs(w,[(a[0]+(b[0]-a[0])*(j+.5)/k,a[1]+(b[1]-a[1])*(j+.5)/k) for j in range(k)],.4,r=.09)
def gate(m):
    f=np.array([-.748,.664]);p0=np.array([398.4,27.2]);p3=p0+f*32.4;w=L(m,p0,p3,(350,20));a,b=Q['a'],Q['b'];lg=lambda s0,y0,s1,y1,r=.3,o=0:log(m,w.P(s0,y0,o),w.P(s1,y1,o),r)
    for s,t in((0,U2+.7),(a,U3+.9),(b,U3+.9),(32.4,U2+.7)): lg(s,S-2,s,t,.42)
    lg(a-1,U3,b+1,U3,.32,.3)
    for y,s0,s1 in((U2,-.8,33.2),(RT,-.8,33.2),(BT,-.8,33.2)): lg(s0,y,s1,y,.32,.35)
    lg(3.6,U2,a,U3-.2,.24);lg(28.8,U2,b,U3-.2,.24)
    for s0,s1 in((0,a),(b,32.4)): c=(s0+s1)/2;lg(s0+.4,BT,c,RT,.22);lg(s1-.4,BT,c,RT,.22);lg(c,BT,c,RT,.24);lg(s0,S+3.9,s1,S+3.9,.26,.2)
    sign(w,'HOMER',9.4,24.,U2+.35,U3-.6);sign(w,'DAVENPORT',2.9,30.9,RT+.35,U2-.6);sign(w,'FARM',10.2,22.9,BT+.3,RT-.6)
    plank(w,('bark','bark2'),0,a,S-.6,BT,-.15,.75,2);tk=(27.1,28.9,37.6,39.7)
    for q in((b,tk[0],S-.6,BT),(tk[1],32.4,S-.6,BT),(tk[0],tk[1],S-.6,tk[2]),(tk[0],tk[1],tk[3],BT)): plank(w,('bark','bark2'),*q,-.15,.75,1)
    w.face('dark',[(tk[0],tk[2]),(tk[1],tk[2]),(tk[1],tk[3]),(tk[0],tk[3])],-.4);w.box('board',tk[0]-.2,tk[1]+.2,tk[2]-.15,tk[2],-.2,.6);lg(b+.5,S+.3,34.5,S+.1,.4,.9)
    # the two booths behind it, bark-slabbed, with a log balustrade
    A=[p0+f*0,np.array([411.5,40.1]),np.array([404.4,47.6]),p0+f*a];B=[p0+f*b,np.array([395.,55.]),np.array([387.5,62.1]),p3]
    for bx in(A,B):
        cen=np.mean(bx,0)
        for i in range(3):
            v=L(m,bx[i],bx[i+1],2*np.array(bx[i+1])-cen if i==1 else 2*(bx[i]+bx[i+1])/2-cen);n=max(1,round(v.len/6));ch=lambda s0,y0,s1,y1,r=.2,o=.1:log(m,v.P(s0,y0,o),v.P(s1,y1,o),r)
            for y in(BT,RT): ch(-.6,y,v.len+.6,y,.26,.2)
            foot=g(400)-.8 if i==1 else S-9;plank(v,('bark','bark2'),0,v.len,foot,BT,-.1,.85,3)
            for k in range(n): s0,s1=v.len*k/n,v.len*(k+1)/n;c=(s0+s1)/2;ch(s0+.2,BT,c,RT);ch(s1-.2,BT,c,RT);ch(c,BT,c,RT);k and ch(s0,BT,s0,RT)
            ch(0,g(400)-1.,0,RT+.3,.36,.1);ch(v.len,g(400)-1.,v.len,RT+.3,.36,.1)
        m.poly('board',[(q[0],BT-.6,q[1]) for q in bx],two_sided=True)
        m.poly('board',[(q[0],S,q[1]) for q in bx],two_sided=True)
    # steps down to the yard, 8 ft
    d=np.array([.71,.704]);q0,q1=p0+f*a,p0+f*b;lo=g(400);n=13;T0,T1=6.5,21.5;pl=lambda t,e:(q0 if e==0 else q1)+d*t
    m.poly('board',[(*pl(t,e)[:1],S,pl(t,e)[1]) for t,e in((-1,0),(-1,1),(T0,1),(T0,0))],two_sided=True)
    for k in range(n):
        t0,t1=T0+(T1-T0)*k/n,T0+(T1-T0)*(k+1)/n;y=S-(S-lo)*(k+1)/(n+1);gr=lambda e,t:pl(t,e)+(f*.9*(1 if e else -1) if t>18 else 0);c=[gr(0,t0),gr(1,t0),gr(1,t1),gr(0,t1)];m.poly('step',[(p[0],y,p[1]) for p in c],two_sided=True);m.poly('board2',[(c[0][0],y,c[0][1]),(c[1][0],y,c[1][1]),(c[1][0],y+(S-lo)/(n+1),c[1][1]),(c[0][0],y+(S-lo)/(n+1),c[0][1])],two_sided=True)
    e=pl(T1,0);e2=pl(T1,1);m.poly('board2',[(e[0],lo-.3,e[1]),(e2[0],lo-.3,e2[1]),(e2[0],lo+(S-lo)/(n+1),e2[1]),(e[0],lo+(S-lo)/(n+1),e[1])],two_sided=True)
    v=L(m,A[2],A[3],q1);[v.solid('awnA' if k%2 else 'awnB',[(1+k*.45,BT+2.5),(1.45+k*.45,BT+2.5),(1.2+k*.3,S+3),(.9+k*.3,S+3)],.35,.4) for k in range(7)]                                          # striped bunting in the passage
    v=L(m,A[1],A[2],(405,60));v.box('trim',5.6,8.,33.2,35.2,.3,.36);[v.box('lap',5.9,7.7,33.6+.28*k,33.68+.28*k,.36,.38) for k in range(5)]
    # boarding from the gate to the bakery, a painted cloth hung under it and under the bakery wall
    p,q=A[1],np.array([417.9,38.6]);v=L(m,p,q,(400,60));plank(v,('board','board2'),0,v.len,33.,BT-.2,-.1,.7);v.box('bark',-.2,v.len,BT-.2,BT+.1,-.2,.2);y=g(412);painted(v,0,v.len,y+.2,33.1,.02,1.2);v=L(m,q,P.E_BACK[0],(400,60));painted(v,0,v.len,y+.2,34.2,.35,1.4)
BILL=[(.6,57.8),(9.1,61.),(16.4,64.),(20.6,67.2),(24.5,63.9),(28.8,60.9),(35.8,57.9),(44.9,57.9)]                                  # where each step starts along the wall, its top
def billboard(m,V,Vb):
    """The stepped false front on the tall wall, seen from behind in LoC 2022654047 and from the Trail in UO PH037 b216 00474 and Z01516.
    It is not in the gate and pens photographs. Only the south part of the street face shows: three letters, read as BLA (README), and a pale tapering mark."""
    w=L(m,V,Vb,(400,-20));y0=54.9;X=BILL
    for (a,t),(b,_) in zip(X,X[1:]):
        w.box('board',a,b,y0,t,.1,.22);w.box('timber',a,b,t-.3,t,-.12,.1)
        [w.box('timber',s,s+.22,y0,t,-.2,.1) for s in np.arange(a,b-.2,1.75)]
        for y in np.arange(y0+1.,t-.3,1.): w.box('board2',a,b,y,y+.06,.22,.24)
    for c,s,h in(('B',42.2,2.2),('L',39.4,2.7),('A',36.5,2.)): K.line(w,c,s,56.15,2.3,.26,'letter',wide=h,dirn=-1,face='serif')
    w.solid('letter',[(36.1,59.35),(35.4,58.45),(30.3,58.5),(30.3,58.8),(33.2,58.85)],.24,.27)
    for s,y,o in((10.5,60.6,-6.5),(24.,62.6,-11.),(37.,60.,-5.)): beam(m,'timber',w.P(s,y,-.1),w.P(s,55.,o),.14)
def bakery(m):
    B,T,FL=P.BAKERY,Q['BK'],34.4;cen=np.mean(B,0);V,Vb=P.BK_WALL;nw=B[3];sw=B[2]
    w=L(m,V,nw,(400,60));win=[(v-33.1)/(81.1-33.1)*w.len for v in(38.7,49.6,62.4,74.9)];K.panel(w,'jute',K.rect(0,w.len,FL,T),[K.rect(c-1.5,c+1.5,38.3,45.1) for c in win],thick=.3,reveal='timber',back='board2')
    for c in win: K.window(w,c,38.3,3.,6.8,-.15,panes=(2,4),mat='timber');[w.box('timber',a,b,p,q,0,.14) for a,b,p,q in((c-2.05,c-1.5,37.9,45.6),(c+1.5,c+2.05,37.9,45.6),(c-1.5,c+1.5,45.1,45.6),(c-1.5,c+1.5,37.9,38.3))]
    K.line(w,'HOLLAND',9.3,53.6,1.9,.05,'letter',wide=11.5,dirn=1,face='serif');K.line(w,'BAKERY',9.3,50.9,2.7,.05,'letter',wide=16.6,dirn=1,face='serif');w.box('timber',0,w.len,T-.1,T+.15,-.4,.18);w.box('timber',0,w.len,FL-.4,FL,-.2,.15)
    w.box('timber',w.len-2.6,w.len-.4,49.6,50.2,0,.8)
    s=L(m,nw,sw,(460,110));e=L(m,sw,Vb,(500,30))                                            # west and south walls: windows read off LoC 2022654047 (centre, sill, head, width)
    WW=[(7.8,40.2,46.2,3.),(17.2,40.,46.2,3.),(32.5,39.6,46.,3.6),(38.8,39.4,43.8,2.7),(47.6,39.5,44.,2.7),(57.2,41.,46.3,3.)];SW=[(c,42.9,45.7,2.9) for c in(6.5,19.3,32.5,46.4,60.7)]
    for q,c in((s,WW),(e,SW)):
        K.panel(q,'jute',K.rect(0,q.len,FL,T),[K.rect(x-h/2,x+h/2,a,b) for x,a,b,h in c],thick=.3,reveal='timber',back='board2');q.box('timber',0,q.len,T-.1,T+.15,-.4,.18);q.box('timber',0,q.len,FL-.4,FL,-.2,.15)
        for i,(x,y0,y1,h) in enumerate(c):
            K.window(q,x,y0,h,y1-y0,-.15,panes=(2,2 if y1-y0<5 else 4),mat='timber');h/=2;[q.box('timber',a,b,p,r,0,.14) for a,b,p,r in((x-h-.4,x-h,y0-.35,y1+.4),(x+h,x+h+.4,y0-.35,y1+.4),(x-h,x+h,y1,y1+.4),(x-h,x+h,y0-.35,y0))]
            if q is e and i>2: q.box('curtain',x-h+.1,x+h-.1,y0+(.1 if i==3 else 1.3),y1-.1,-.2,-.12)                                                # white blinds in the two eastern ones
    m.poly('roofc',[s.P(30.2,46.8,.1),s.P(35.,46.8,.1),s.P(35.,44.6,3.6),s.P(30.2,44.6,3.6)],two_sided=True);[beam(m,'timber',s.P(t,43.2,.1),s.P(t,44.6,3.4),.07) for t in(30.4,34.8)]      # the hood over the third west window
    K.line(e,'HOLLAND',61.,52.9,1.4,.05,'letter',wide=11.3,dirn=1,face='serif');K.line(e,'BAKERY',60.7,49.7,2.6,.05,'letter',wide=15.6,dirn=1,face='serif')
    billboard(m,V,Vb)
    # front wall of the hall over the veranda, clapboards
    v=L(m,V,Vb,(400,-20));vl=v.len;K.panel(v,'clap',K.rect(0,vl,FL,T),[K.rect(vl*.5-3,vl*.5+3,FL+.1,43)],thick=.3,reveal='timber',back='board2');v.box('dark',vl*.5-3,vl*.5+3,FL,43,-.5,-.4)
    for y in np.arange(51.9,T,.55): v.box('lap',0,vl,y,y+.05,0,.05)
    v.box('timber',0,vl,T-.1,T+.15,-.4,.18)
    # veranda: solid boarded to 44 ft, open above, striped drapes
    a,b=B[0],B[1];o=L(m,a,b,(400,-40));m.poly('tar',[(a[0],50.9,a[1]),(b[0],50.9,b[1]),(Vb[0],51.9,Vb[1]),(V[0],51.9,V[1])],two_sided=True);m.poly('under',[(a[0],50.5,a[1]),(b[0],50.5,b[1]),(Vb[0],51.5,Vb[1]),(V[0],51.5,V[1])],two_sided=True)
    for q,l0,l1,op in((o,50.5,50.5,True),(L(m,a,V,(400,40)),50.5,51.5,False),(L(m,b,Vb,(500,-10)),50.5,51.5,False)):
        n=max(2,round(q.len/9));q.solid('trim',[(0,l0),(q.len,l1),(q.len,l1+.45),(0,l0+.45)],-.1,.12)
        for k in range(n+1): t=q.len*k/n;q.box('timber',max(0,t-.18),min(q.len,t+.18),24.5 if t<1 or k==n else FL-3,l0+(l1-l0)*t/q.len,-.36,0)
        h0=[(0,q.len)] if not op else [(0,q.len/2-3.4),(q.len/2+3.4,q.len)]
        for p,r in h0:
            q.box('clap',p,r,FL-1.,40. if op else 44.4,-.15,-.03);[q.box('lap',p,r,y,y+.05,-.03,.03) for y in np.arange(FL-.6,40. if op else 44.,.6)];q.box('timber',p,r,(40. if op else 44.4),(40.25 if op else 44.65),-.25,.1)
        for k in range(n):                                                                                        # drapes, tied to the posts
            for z,sg in((q.len*k/n+.2,1),(q.len*(k+1)/n-.2,-1)):
                tp=l0+(l1-l0)*z/q.len
                for i in range(4): x=lambda i,r:z+sg*i*r;q.solid('awnA' if i%2 else 'awnB',[(x(i,.62),tp-.1),(x(i+1,.62),tp-.1),(x(i+1,.22),(tp+44.)/2-.5),(x(i,.22),(tp+44.)/2-.5)],-.6,-.55)
        if op: q.box('step',q.len/2-3.4,q.len/2+3.4,FL-1.2,FL,-.2,1.2);q.box('step',q.len/2-3.4,q.len/2+3.4,FL-2.,FL-.9,1.2,2.4)
    m.poly('board',[(p[0],FL,p[1]) for p in B],two_sided=True);rf=lambda d:[(p[0],y-d,p[1]) for p,y in((V,T-3.6),(Vb,T-.3),(sw,T-.3),(nw,T-3.6))];m.poly('roofc',rf(0),two_sided=True);m.poly('under',rf(.4),two_sided=True)      # rises to the south, the north wall standing 3.5 ft over it
    # basement: posts and boarding down to the ground (the Sanborn's '1B')
    for q in(L(m,V,nw,(400,60)),s,e,o,L(m,b,Vb,(500,-10))):
        [q.box('board' if int(t)%4 else 'board2',t,min(q.len,t+.97),24.,FL-.4,-.3,-.15) for t in np.arange(0,q.len,1.)]
def context(m):
    u0,u1,v0,v1=218.5,320.5,-3,149.5;c=269.;pr=[(u0,24),(u1,24),(u1,71),(u1-12,78),(c+20,82.5),(c,84.8),(c-20,82.5),(u0+12,78),(u0,71)];m.prism('context',pr,'z',v0,v1)
def ground(m):
    import importlib;a=np.loadtxt(R0.parent/'trail-model/data/ground_10ft.xyz');xs,ys=np.unique(a[:,0]),np.unique(a[:,1]);Z=np.full((len(ys),len(xs)),np.nan);Z[np.searchsorted(ys,a[:,1]),np.searchsorted(xs,a[:,0])]=a[:,2]
    from scipy.interpolate import RegularGridInterpolator as RG;G=RG((ys,xs),Z,bounds_error=False,fill_value=None);yard=Polygon(P.YARD).buffer(0);bk=Polygon(P.BAKERY);apr=Polygon([(330,-70),(425,-70),(476,-16),(414,19),(398.4,27.2),(374.2,48.7),(364,58),(330,58)])
    def z(u,v):
        p=Point(u,v);n=float(G(P.to_world(u,v)[::-1]))
        if yard.buffer(.6).contains(p): return g(u)-.02
        k=max(0,1-apr.distance(p)/9);n=n*(1-k)+(S-.35)*k if k else n;d=yard.distance(p);k=max(0,1-d/14)*(1-k);return n*(1-k)+g(u)*k if d<14 else n
    us,vs=np.arange(330,602,2.),np.arange(-60,252,2.);H=np.array([[z(u,v) for u in us] for v in vs]);keep=yard.buffer(.6)
    for lay in('lawn','gravel'):
        I=[];idx={};V=[]
        for j in range(len(vs)-1):
            for i in range(len(us)-1):
                c=Point(us[i]+1,vs[j]+1);t='gravel' if keep.contains(c) or apr.contains(c) else 'lawn'
                if t!=lay: continue
                q=[]
                for a,b in((j,i),(j+1,i),(j+1,i+1),(j,i+1)):
                    if (a,b) not in idx: idx[a,b]=len(V);V.append((us[b],H[a,b],vs[a]))
                    q.append(idx[a,b])
                I+=[q[0],q[1],q[2],q[0],q[2],q[3]]
        V=np.array(V);e=np.gradient(H,2.);N=np.array([[-e[1][a,b],1,-e[0][a,b]] for a,b in idx]);N/=np.linalg.norm(N,axis=1)[:,None];m.add(lay,V,N,I)
def shift(m):
    for k,(p,n,i) in m.parts.items():
        for j in range(len(p)): p[j]=p[j]-np.array(P.O3)
def main():
    m=Mesh(MATS);K.R4=lambda a,b,c,d:[(a,c),(b,c),(b,d),(a,d)]
    west(m);east(m);south(m);aviary(m);frame(m);stable(m);cabin(m);fences(m);grounds(m);gate(m);bakery(m);m2=[k for k in m.parts if m.parts[k][0]]
    shift(m);print('model',write_glb(m,R0/'out/davenport.glb',0.,'davenport','davenport-model/build_davenport.py'))
    for k,(p,n,i) in m.parts.items():
        for j in range(len(p)): p[j]=p[j]+np.array(P.O3)
    if '--fast' not in sys.argv:
        context(m);ground(m);shift(m);print('review',write_glb(m,R0/'out/davenport_review.glb',0.,'davenport','davenport-model/build_davenport.py'))
    o=P.to_world(O3[0],O3[2]) if 0 else P.to_world(P.O3[0],P.O3[2]);w=lambda p,z:[round(c,2) for c in P.to_world(*p)]+[round(z,2)]
    json.dump({'crs':'EPSG:2913 (NAD83(HARN) / Oregon North, ft)','origin_e':round(o[0],2),'origin_n':round(o[1],2),'origin_note':"GLB origin = Trail frame u 450, v 120 (middle of the yard's east side)",'rotation_ccw_deg':round(90-168.73,2),'glb_axes':'GLB +X = u (south), +Y up, +Z = v (west). Metres.','grade_ft':P.O3[1],'grade_note':'city datum; yard about 25.5, gate about 33.4 (photo fit)','plan_source':'Sanborn June 1905 sheet 2 (scripts/plan.py); features 375 and 234',
     'spot_surfaces_2913':[{'ring':[w(p,0)[:2] for p in P.YARD],'spots':[w(p,g(p[0])-.02) for p in P.YARD[6:]+[(400,80),(400,150),(480,170),(520,170),(405,62)]],'pins':[],'feather_ft':10}],'grade_order':4},open(R0/'out/placement.json','w'),indent=1)
if __name__=='__main__': main()

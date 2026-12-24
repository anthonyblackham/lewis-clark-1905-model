"""The Aeronautic Concourse of the 1905 fair: airship shed, ticket entrance and stairs, Portland Concession Co. office, board fence, balloon
platform and hoist shelter, the airships Gelatine (on its trestles) and City of Portland (just up), and the captive balloon.
    python build_airship.py          out/airship.glb with a patch of ground
    --fair   out/airship_fair.glb for the fair viewer: no ground or drive; booth and gate moved onto the perimeter line; the balloon apart
             (out/captive_balloon.glb, about its basket's floor), because the viewer sends it up and down its cable
    --site   out/airship_site.glb for the public model: as --fair without the balloon and airships, which move there and are
             written apart as out/gelatine.glb, city_of_portland.glb, captive_balloon.glb (each about its own origin)
Frame: scripts/frame.py (feet, y = elevation on the city datum)."""
import sys,json,math,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H/'scripts'),str(H.parent/'trail-model/scripts'),str(H.parent/'building-kit')]
from mesh import Mesh,write_glb
from kit import WEST as SOUTH,EAST as NORTHF,NORTH as WESTF,Wall,panel,arch,rect,line,arctext,rail,lathe
import frame as F;from ground import g;import craft as K
SITE='--site' in sys.argv;FAIR=SITE or '--fair' in sys.argv
c=lambda r,g_,b,a=1.:([r,g_,b,a],.9)
MATS=dict(board=c(.52,.45,.36),board2=c(.46,.40,.32),boardv=c(.56,.48,.38),timber=c(.45,.38,.29),roof=c(.66,.62,.55),roofd=c(.50,.44,.37),dark=c(.09,.085,.08),white=c(.90,.88,.82),ink=c(.10,.09,.09),
 plank=c(.62,.54,.43),brown=c(.42,.31,.22),brown2=c(.37,.27,.19),sign=c(.91,.89,.83),signd=c(.16,.13,.11),silk=([.74,.65,.44,1],.45),silkcap=([.80,.72,.53,1],.5),seam=c(.55,.47,.30),net=c(.83,.78,.66),
 spruce=c(.60,.47,.30),screw=c(.70,.60,.42),wire=c(.35,.34,.33),iron=([.20,.20,.21,1],.5),brass=([.66,.50,.22,1],.4),canvas=c(.91,.88,.79),sack=c(.60,.52,.38),wicker=c(.55,.41,.24),red=c(.68,.14,.13),blue=c(.13,.18,.40),trim=c(.93,.91,.86),
 inner=c(.62,.58,.52),glass=([.18,.21,.23,1],.3),paintb=c(.52,.46,.38),paintd=c(.33,.28,.23),ground=c(.42,.47,.28),water=([.42,.52,.56,1],.3))
m=Mesh(MATS)
def post(p,q,r=.3,mat='timber',seg=4): m.cyl(mat,p,q,r,seg=seg,cap=None)
def boards(a,b,y0,y1,mat='board',w=.9,th=.12,out=None,cap=True,top2=None):
    """Upright boards from plan point a to b; y0,y1 functions of 0..1; out = plan offset of the face."""
    a,b=np.array(a,float),np.array(b,float);L=np.hypot(*(b-a));n=max(1,round(L/w));d=(b-a)/L;s=np.array([-d[1],d[0]])*th
    for i in range(n):
        t,u=i/n,(i+1)/n-.025/L;p,q=a+(b-a)*t,a+(b-a)*u;lo,hi=(y0(t),y0(u)),(y1(t),y1(u));mt=mat if i%2 else (top2 or mat)
        for o,fl in((s*0,1),(s,-1)):
            k=[(p[0]+o[0],lo[0],p[1]+o[1]),(q[0]+o[0],lo[1],q[1]+o[1]),(q[0]+o[0],hi[1],q[1]+o[1]),(p[0]+o[0],hi[0],p[1]+o[1])];m.poly(mt,k if fl>0 else k[::-1])
        if cap: m.poly(mt,[(p[0],hi[0],p[1]),(q[0],hi[1],q[1]),(q[0]+s[0],hi[1],q[1]+s[1]),(p[0]+s[0],hi[0],p[1]+s[1])],two_sided=True)
def flag(p,y0,y1,ang=200.,kind='us',L=5.):
    """A flag hanging nearly slack, as in the photos."""
    m.cyl('timber',(p[0],y0,p[1]),(p[0],y1,p[1]),.1,seg=6,cap=None)
    a=math.radians(ang);ux,uz=math.cos(a),math.sin(a);h=L*.6
    def P(s,t,o=0.):
        w=.32*math.sin(6*s+t)*min(1,3*s);return (p[0]+ux*s*L*.42-uz*(w+o),y1-.4-t*h-s*L*.74,p[1]+uz*s*L*.42+ux*(w+o))
    n=13 if kind=='us' else 1;S=8
    for i in range(n):
        for j in range(S): s,u=j/S,(j+1)/S;m.poly(('red' if i%2==0 else 'trim') if kind=='us' else 'trim',[P(s,i/n),P(u,i/n),P(u,(i+1)/n),P(s,(i+1)/n)],two_sided=True)
    for off in(.04,-.04):
        if kind=='us':
            for j in range(3): s,u=j/S,(j+1)/S;m.poly('blue',[P(s,0,off),P(u,0,off),P(u,7/13,off),P(s,7/13,off)],two_sided=True)
        else: m.poly('red',[P(.5+.2*math.cos(t),.5+.3*math.sin(t),off) for t in np.linspace(0,2*math.pi,14,endpoint=False)],two_sided=True)
# ------------------------------------------------------------------ the shed: 81 x 59 ft (Sanborn), parapet 57.5, eaves 53.3, ridge 57 along the middle
U1,V0,TE,TF,TR=80.8,-59.1,53.3,57.5,57.2;VM=V0/2
def long_wall(v,sg):
    y=TE;lo=min(g(0,v),g(U1,v),g(40,v))-1;n=int((y-lo)/.95)
    for i in range(n):                                                                    # wide boards laid level, a little uneven in colour
        a=y-(i+1)*(y-lo)/n;b=y-i*(y-lo)/n-.03;m.box(('board','board2','boardv')[(i*7+i//3)%3],0,U1,a,b,v-(.14 if sg<0 else 0),v+(.14 if sg>0 else 0))
    m.box('dark',.2,U1-.2,lo,y-.1,v-sg*.12-.02,v-sg*.12+.02)
long_wall(0,1);long_wall(V0,-1)
yb=lambda v:g(0,v)-.8;OPEN=-19.6;HD=51.5
boards((-.05,0),(-.05,V0),lambda t:HD-.2,lambda t:TF,'boardv',w=.75,th=.25,top2='board')                    # the high band over them
boards((U1,V0),(U1,0),lambda t:g(U1,V0*(1-t))-.8,lambda t:TE+(TR-TE)*(1-abs(2*t-1)),'boardv',w=.75,th=.2,top2='board')
for a,b in((V0-1.,VM),(0+1.,VM)): m.poly('roof',[(0,TE-.05-(TR-TE)/(-VM),a),(U1+.8,TE-.05-(TR-TE)/(-VM),a),(U1+.8,TR,b),(0,TR,b)] if a<b else [(0,TR,b),(U1+.8,TR,b),(U1+.8,TE-.05-(TR-TE)/(-VM),a),(0,TE-.05-(TR-TE)/(-VM),a)],two_sided=True)
for i in range(1,14):                                                                     # the roof boards' joints
    for s in(1,-1): v=VM+s*i*2.2;y=TR-(TR-TE)*(i*2.2)/(-VM)+.04;m.box('roofd',0,U1+.8,y-.02,y+.03,v-.05,v+.05)
for u in np.linspace(9,72,8):                                                              # posts and roof trusses inside
    for v in(-.6,V0+.6): m.box('timber',u-.35,u+.35,g(u,v)-1,TE,v-.35,v+.35)
    post((u,TE-3.2,-.6),(u,TE-3.2,V0+.6),.22);post((u,TE-.6,-.6),(u,TR-.5,VM),.2);post((u,TE-.6,V0+.6),(u,TR-.5,VM),.2)
    for v in(-15,-29.5,-44): post((u,TE-3.2,v),(u,TR-.6-(TR-TE)*abs(v-VM)/(-VM),v),.15)
m.box('timber',-.1,.5,yb(OPEN),HD,OPEN-.35,OPEN+.35);m.box('timber',-.1,.5,HD-.6,HD,V0,0);m.box('timber',-.1,.5,yb(0),HD,-.7,0);m.box('timber',-.1,.5,yb(V0),HD,V0,V0+.7)
def leaf(hinge,ang,Ln):
    """A door leaf 19.5 ft wide standing open; ang from closed (degrees)."""
    a=math.radians(ang);d=np.array([-math.sin(a),math.cos(a)]);h=np.array(hinge);e=h+d*Ln;y0=max(g(*h),g(*e),g(*(h+d*Ln/2)))+.5
    boards(tuple(h),tuple(e),lambda t:y0,lambda t:HD+.1,'boardv',w=.75,th=.15,top2='board');s=np.array([d[1],-d[0]])
    for o in(-.22,.32):
        k=-s*o
        for y in(y0+1,(y0+HD)/2,HD-1): post((h[0]+k[0],y,h[1]+k[1]),(e[0]+k[0],y,e[1]+k[1]),.2)
        for y in((y0+1,(y0+HD)/2),((y0+HD)/2,HD-1)): post((e[0]+k[0],y[0],e[1]+k[1]),(h[0]+k[0],y[1],h[1]+k[1]),.17)
        for q in(h,e): post((q[0]+k[0],y0,q[1]+k[1]),(q[0]+k[0],HD,q[1]+k[1]),.2)
leaf((-.4,-.2),96,19.);leaf((-.4,V0+.2),58,19.5);leaf((-.4,OPEN-19.8),88,19.5)                                       # hung at the north corner, and between the two bays (00871, JWpic-000168)
for i in range(3): a=2.1*i;post((41+1.1*math.cos(a),TR-.4,VM+1.1*math.sin(a)),(41-.35*math.cos(a),TR+3.4,VM-.35*math.sin(a)),.13)
m.box('timber',40.2,41.8,TR-.3,TR+.9,VM-.8,VM+.8)                                              # the little tripod on the ridge (00871)
for i in range(8):                                                                       # raking shores with ladder braces along the north wall (00899)
    u=4+i*10.4;gy=g(u,V0-9);t=(u,43.,V0-.3);f=(u,gy-.3,V0-10.5);b=(u,g(u,V0)-.5,V0-.5)
    for du in(-.7,.7):
        post((u+du,t[1],t[2]),(u+du,f[1],f[2]),.2);post((u+du,b[1],b[2]),(u+du,t[1],t[2]),.18)
        for k in(.22,.44,.66,.86): p=np.array(t)+(np.array(f)-t)*k;post((u+du,p[1],p[2]),(u+du,p[1]-1.4,V0-.3),.12)
    for k in np.linspace(.06,.96,9): p=np.array(t)+(np.array(f)-t)*k;post((u-.7,p[1],p[2]),(u+.7,p[1],p[2]),.09)
for u in(2.,16,31,46,61,76): post((u,42.4,.2),(u-1.,g(u,8)-.4,8.),.3);post((u,g(u,.5),.4),(u,42.4,.3),.22)       # single shores on the south (00472)
# ------------------------------------------------------------------ ticket entrance (LoC stereograph 2002722167; UO 00472; MCL 168)
D=34.4;ZF=101.7                                                                          # deck and the plane of the ticket fronts
for i in range(74): u=-31+i*.98;m.box('plank',u,u+.94,D-.25,D,91.5 if 4<u<31 else 97.,112.)        # planked walk, joints toward the road
for u in(-30,-15,5,14,23,31,40): 
    for z in(92.5 if 4<u<31 else 98,104,111): m.box('timber',u-.35,u+.35,min(g(u,z),D-1)-1,D-.25,z-.35,z+.35)
PY=((5.9,3.6),(17.6,3.45));DP=3.6
def tower(u0,w,lab,sub,kind):
    u1=u0+w;mid=(u0+u1)/2;f=SOUTH(m,ZF);yt=44.6
    hole=arch(mid,.72,D+2.4,D+4.0,.95);panel(f,'white',rect(u0,u1,D,yt),[hole],0,.25,'white')
    m.poly('dark',[(u0+.1,D+1.6,ZF-1.2),(u1-.1,D+1.6,ZF-1.2),(u1-.1,D+7,ZF-1.2),(u0+.1,D+7,ZF-1.2)],two_sided=True)
    f.box('white',mid-.95,mid+.95,D+2.15,D+2.35,-.1,.75);f.box('white',mid-.12,mid+.12,D+1.5,D+2.15,0,.45)
    for i in range(11):                                                                    # brown boards round the sides and back
        a,b=D+i*(yt-D)/11,D+(i+1)*(yt-D)/11-.05
        for x0,x1 in((u0,u0+.15),(u1-.15,u1)): m.box('brown' if i%2 else 'brown2',x0-.02,x1+.02,a,b,ZF-DP,ZF-.02)
        m.box('brown' if i%2 else 'brown2',u0,u1,a,b,ZF-DP,ZF-DP+.15)
    m.box('brown2',u0-.45,u1+.45,yt-.35,yt+.25,ZF-DP-.45,ZF+.45);m.box('brown',u0-.85,u1+.85,yt+.25,yt+1.75,ZF-DP-.85,ZF+.85);m.box('brown2',u0-1.,u1+1.,yt+1.75,yt+1.95,ZF-DP-1.,ZF+1.)
    s=SOUTH(m,ZF+.85);s.box('sign',u0-.85,u1+.85,yt+.27,yt+1.73,0,.08);line(s,lab,mid,yt+1.,.95,.12,'ink',wide=w*.98 if len(lab)<9 else w*1.25)
    s=SOUTH(m,ZF+.45);s.box('signd',u0-.45,u1+.45,yt-.33,yt+.23,0,.05);line(s,sub,mid,yt-.05,.42,.09,'sign',wide=w*.82)
    arctext(f,'TICKETS',lambda t:(mid+2.6*math.sin(t/2.6),D+2.75+2.6*math.cos(t/2.6)),.52,.04,'ink',1,2.3)
    if kind=='balloon':                                                                     # painted balloon, hoop and basket
        q=[(mid+1.25*r*math.cos(a),D+8.75+1.3*math.sin(a)) for a in np.linspace(-.35,math.pi+.35,26) for r in(1,)]+[(mid-.2,D+6.75),(mid+.2,D+6.75)]
        f.face('paintb',q,.03)
        for r in(-.75,-.4,0,.4,.75): f.face('paintd',[(mid+r*1.2-.02,D+8.7),(mid+r*1.2+.02,D+8.7),(mid+r*.22+.02,D+6.8),(mid+r*.22-.02,D+6.8)],.045)
        f.solid('paintd',[(mid+.6*math.cos(a),D+6.4+.17*math.sin(a)) for a in np.linspace(0,2*math.pi,16,endpoint=False)],0,.035)
    else:                                                                                   # painted airship and its car
        f.face('paintb',[(mid+1.5*math.cos(a)*(1 if abs(math.cos(a))<.8 else 1.04),D+8.95+.7*math.sin(a)) for a in np.linspace(0,2*math.pi,30,endpoint=False)],.03)
        f.face('paintd',[(mid-1.05,D+7.4),(mid-.8,D+7.58),(mid+.7,D+7.62),(mid+1.,D+7.45),(mid+.7,D+7.22),(mid-.8,D+7.2)],.03);f.box('paintd',mid+1.02,mid+1.1,D+7.0,D+7.85,0,.035)
tower(*PY[0],'CAPTIVE','BALLOON.','balloon');tower(*PY[1],'CAPT. BALDWIN','AIR SHIP','ship')
a0,a1=PY[0][0]+PY[0][1],PY[1][0];mid=(a0+a1)/2;f=SOUTH(m,ZF-.35);hw=(a1-a0)/2                  # ENTRANCE board over a low arch, with lamps along it
panel(f,'signd',rect(a0,a1,D+6.1,D+9.9),[arch(mid,hw-.02,D+3,D+6.1,1.75,24)],0,.2,'signd');f.box('sign',a0,a1,D+9.9,D+10.05,-.2,.15)
for i in range(9): f.box('ink',a0+.3+i*(a1-a0-.6)/9,a0+.55+i*(a1-a0-.6)/9,D+9.92,D+10.03,.15,.17)
from kit import glyphs,tri
import shapely.affinity as SA
G,W=glyphs('ENTRANCE');kx=(a1-a0-.5)/W                                                     # letters all reach the top, their feet follow the arch
for x,gl in G:
    s=mid+(x-W/2)*kx;q=SA.translate(SA.scale(gl,kx,1/73.,origin=(0,0)),s,0).segmentize(.15)
    foot=lambda s_:D+6.35+1.75*math.sqrt(max(0,1-((s_-mid)/hw)**2))
    import shapely
    tri(f,'sign',shapely.transform(q,lambda P:np.c_[P[:,0],[foot(a)+(D+9.6-foot(a))*b for a,b in P]]),.05)
arcp=[(mid-hw*math.cos(math.pi*i/8),D+5.9+1.75*math.sin(math.pi*i/8)) for i in range(1,8)]
for p,q in zip(arcp[:-1],arcp[1:]): m.cyl('trim',(p[0],p[1],ZF+.1),(q[0],q[1],ZF+.1),.04,seg=5,cap=None)
for p in arcp: m.box('trim',p[0]-.1,p[0]+.1,p[1]-.32,p[1],ZF,ZF+.2)
for x,sg in((a0,1),(a1,-1)):                                                                # passage walls, panelled doors standing open, flat roof
    m.box('brown',x-.1,x+.1,D,D+8,93.5,ZF-.4);m.box('brown2',x+sg*.12,x+sg*.3,D+.1,D+6.7,96.6,ZF-.9)
    for y0,y1 in((D+.6,D+1.6),(D+2.,D+3.)): m.box('trim',x+sg*.3,x+sg*.33,y0,y0+.06,97.2,ZF-1.5);m.box('trim',x+sg*.3,x+sg*.33,y1,y1+.06,97.2,ZF-1.5)
m.box('ink',a0+.3,a0+.36,D+3.4,D+5.6,97.6,ZF-1.9);nt=Wall(m,'x',a0+.36,1)
for t,y,hh in(('ADMISSION TO',5.25,.2),('AIRSHIPS',4.8,.36),('AND',4.45,.18),('CAPTIVE BALLOON',4.05,.28)): line(nt,t,98.7,D+y,hh,.02,'sign',wide=1.9 if hh>.25 else 1.2,dirn=-1)
m.box('roofd',a0-.3,a1+.3,D+8,D+8.25,93.,ZF-.35)
def turnstile(u0,u1,z):
    """Stacked white bars on each side of the entrance."""
    um=(u0+u1)/2;m.box('trim',um-.13,um+.13,D,D+6.2,z-.13,z+.13)
    for i in range(10): y=D+1.+i*.55;(m.box('trim',u0,u1,y-.06,y+.06,z-.35 if i%2 else z+.23,z-.23 if i%2 else z+.35))
turnstile(21.3,26.8,100.9);turnstile(1.4,5.7,100.9)
# billboard on two posts at the road, as in the stereograph (AIRSHIPS AND BALLOONS.)
b0,b1=-19.8,-.1;zb=102.6;w=SOUTH(m,zb)
for u in(b0,-10.,b1): m.box('timber',u-.3,u+.3,D-1,50.4,zb-.5,zb+.05)
w.box('sign',b0-.2,b1+.2,45.6,50.2,.05,.2);w.box('brown2',b0-.3,b1+.3,50.2,50.45,0,.3);w.box('brown2',b0-.3,b1+.3,45.4,45.6,0,.3)
line(w,'AIR SHIPS',-10.6,49.25,1.6,.24,'ink',wide=16.4);line(w,'AND',-14.4,48.,.7,.24,'ink');line(w,'BALLOONS.',-7.9,46.75,1.6,.24,'ink',wide=13.8)       # only SHIPS / ND / BALLOONS. is inside the picture
w.box('ink',-10.6,-6.8,47.95,48.05,.2,.23)
for k in range(8): a=math.pi*k/4;w.solid('ink',[(-8.7+.13*math.cos(a+1.57),48.+.13*math.sin(a+1.57)),(-8.7+.5*math.cos(a),48.+.5*math.sin(a)),(-8.7+.13*math.cos(a-1.57),48.+.13*math.sin(a-1.57))],.2,.24)
um=(b0+b1)/2
n=NORTHF(m,zb-.1);n.box('sign',b0-.2,b1+.2,45.6,50.2,.05,.2);line(n,'AIR SHIPS',um,49.05,1.6,.24,'ink',wide=10.5,dirn=-1);line(n,'AND',um,47.6,.65,.24,'ink',dirn=-1);line(n,'CAPTIVE BALLOON',um,46.55,1.4,.24,'ink',wide=16,dirn=-1)   # its field side (00899)
for p,k in(((7.7,ZF-1.8),'us'),((19.3,ZF-1.8),'us')): flag(p,46.5,57.6,200,'us',6.4)
flag((b0,zb-.2),50.4,56.8,150,'us',4.2);flag((b1,zb-.2),50.4,57,150,'jp',4.2);flag((24.5,99.5),D,46,170,'us',4.8)
# two flights down to the field, either side (Sanborn; 00899)
for u0,u1 in((5.9,13.1),(21.9,29.1)):
    gy=min(g(u0,72),g(u1,72));n_=int((D-gy)/.62)
    for i in range(n_): z=91.5-i*(91.5-74)/n_;y=D-(i+1)*(D-gy)/n_;m.box('plank',u0,u1,y,y+.16,z-1.15,z);m.box('timber',u0,u1,y-.5,y,z-.12,z)
    for u in(u0,u1):
        m.poly('timber',[(u,D-.1,91.5),(u,D-1.2,91.5),(u,gy-.6,74),(u,gy+.3,74)],two_sided=True)
        for o in(3.,1.6): post((u,D+o,91.5),(u,gy+o,74),.11)
        for k in(0,.33,.66,1): z=91.5-17.5*k;y=D+(gy-D)*k;m.box('timber',u-.15,u+.15,y-.3,y+3.05,z-.15,z+.15)
rail(Wall(m,'z',91.7,-1),13.1,21.9,D,D+3.,0,'timber',gap=9)
# ------------------------------------------------------------------ board fence: ~7 ft, white to the road, plain inside, braced (928, 2774, 168)
def fence(pts,h=7.,white=True):
    for a,b in zip(pts[:-1],pts[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1]);k=max(1,round(L/8));P=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k+1)];fl=lambda p:max(g(*p),D-.3 if -31<p[0]<40 else -99)
        for p,q in zip(P[:-1],P[1:]):
            y0,y1=fl(p),fl(q);boards(p,q,lambda t:min(g(*p),g(*q),y0)-.4,lambda t:y0+(y1-y0)*t+h,'board',w=.8,top2='board2')
            d=np.array([q[0]-p[0],q[1]-p[1]]);d/=np.hypot(*d);s=np.array([-d[1],d[0]])
            if white: m.poly('white',[(p[0]+s[0]*.16,y0-.2,p[1]+s[1]*.16),(q[0]+s[0]*.16,y1-.2,q[1]+s[1]*.16),(q[0]+s[0]*.16,y1+h,q[1]+s[1]*.16),(p[0]+s[0]*.16,y0+h,p[1]+s[1]*.16)],two_sided=True)
            i=-s;post((p[0]+i[0]*.15,g(*p)-.5,p[1]+i[1]*.15),(p[0]+i[0]*.15,y0+h-.2,p[1]+i[1]*.15),.2);post((p[0]+i[0]*.2,y0+h-1.5,p[1]+i[1]*.2),(p[0]+i[0]*4.5,g(p[0]+i[0]*4.5,p[1]+i[1]*4.5)-.2,p[1]+i[1]*4.5),.14)
            for y in(1.2,h-1.2): post((p[0]+i[0]*.1,y0+y,p[1]+i[1]*.1),(q[0]+i[0]*.1,y1+y,q[1]+i[1]*.1),.12)
# West of the office it follows the field side of the inn's drive, bare boards, and turns down to the foot of the inn's deck, its top level with the deck there (LoC stereo 2022653994 through a solved camera; 00928, 00930, JWpic-000168)
WF=[tuple(F.to_plan(*q)) for q in((7634664,690459),(7634671,690420),(7634681,690390),(7634690,690369),(7634702,690348),(7634720,690324),(7634737,690304),(7634755,690287),(7634777,690269),(7634800,690252),(7634829,690235),(7634870,690214))]
fence(WF,h=8.,white=False);fence([WF[-1],*[tuple(F.to_plan(*q)) for q in((7634900,690202),(7634938,690187))],(-60,98.5),(-31,99.5)]);fence([(-11,100.6),(1.2,100.8)]);fence([(27,100.9),(60,103.2),(86,105.5)])
# ------------------------------------------------------------------ Portland Concession Co. office (Sanborn 'Off.', 20 x 28 ft): false front on the road, low gable, on posts behind
o=Mesh(MATS);M=m;m=o;OW,OL,FL=20.,28.,34.7;ey,ry=41.9,44.6
def opening(w,s0,s1,y0,y1,door=False):
    w.face('dark' if door else 'glass',[(s0,y0),(s1,y0),(s1,y1),(s0,y1)],.05)
    for x0,x1,p,q in((s0-.3,s0,y0-.2,y1+.3),(s1,s1+.3,y0-.2,y1+.3),(s0,s1,y1,y1+.3),(s0,s1,y0-.2,y0)): w.box('trim' if w.sign>0 and w.axis=='z' else 'timber',x0,x1,p,q,0,.16)
    if not door: w.box('trim',s0,s1,(y0+y1)/2-.06,(y0+y1)/2+.06,.05,.12)
south,north,west,east=Wall(o,'z',OL,1),Wall(o,'z',0,-1),Wall(o,'x',0,-1),Wall(o,'x',OW,1);pk=.44
gable=[(0,FL),(OW,FL),(OW,ey),(OW*pk,ry),(0,ey)];north.face('board',gable)
for w,l in((west,OL),(east,OL)): w.face('board',[(0,FL),(l,FL),(l,ey),(0,ey)])
for i in range(1,10): 
    y=FL+i*.75;north.box('board2',0,OW,y-.03,y+.03,0,.05)
    for w in(west,east): w.box('board2',0,OL,y-.03,y+.03,0,.05)
TP=43.8;south.face('white',[(-.3,FL-.4),(OW+.3,FL-.4),(OW+.3,TP),(-.3,TP)],.3);o.box('white',-.3,OW+.3,FL-.4,TP,OL,OL+.29);south.box('timber',-.6,OW+.6,TP,TP+.3,0,.9)
fr=Wall(o,'z',OL+.3,1);line(fr,'PORTLAND CONCESSION CO.',OW/2,TP-.95,1.05,.05,'ink',wide=18.2);line(fr,'AERIAL NAVIGATION',3.9,TP-2.1,.42,.05,'ink',wide=6.4);line(fr,'ROLLER CHAIRS',16.1,TP-2.15,.42,.05,'ink',wide=5.4)
opening(fr,2.7,5.5,FL,FL+6.1,True);opening(fr,8.4,10.8,FL+2.8,FL+6.);opening(fr,14.1,16.9,FL+2.6,FL+6.1);line(fr,'OFFICE',7.,FL+4.6,.55,.05,'ink',wide=1.9)
opening(north,3.4,6.4,FL+2,FL+5.6);opening(north,12.6,15.6,FL+2,FL+5.6);opening(west,12.,15.,FL+2,FL+5.6)
for a,b in((-.9,OW*pk),(OW+.9,OW*pk)): ya=ey-(ry-ey)*.9/(OW*pk);p=[(a,ya,-1.),(b,ry+.05,-1.),(b,ry+.05,OL),(a,ya,OL)];o.poly('roof',p if a>b else p[::-1],two_sided=True)
for z in(3,8.6,14.2,19.8,25.4): 
    for a in(-.9,OW+.9): post((a,ey-.2,z),(OW*pk,ry+.1,z),.05,'roofd')
o.box('timber',-.1,OW+.1,FL-.8,FL,0,OL);b=math.radians(-2.6);OO=(-29.3,71.4)
for u in(.4,OW/2,OW-.4):
    for z in(.4,9.5,18.5): x=OO[0]+u*math.cos(b)+z*math.sin(b);zz=OO[1]-u*math.sin(b)+z*math.cos(b);o.box('timber',u-.3,u+.3,g(x,zz)-.8,FL-.7,z-.3,z+.3)
m=M;K.merge(m,o,yaw=-2.6,at=(OO[0]+.8,0,OO[1]))
for i in range(12): m.box('board' if i%2 else 'board2',-8.4,4.6,FL-2+i*.75,FL-2+i*.75+.72,84.,84.2)                   # plain board room between the office and the gate (00899)
for x in(-8.4,4.5): m.box('board',x,x+.15,FL-2,FL+7,84.,99.)
m.poly('roof',[(-8.8,FL+7,83.6),(5,FL+7,83.6),(5,FL+7.8,100),(-8.8,FL+7.8,100)],two_sided=True)
for x in(-8,-2,4): m.box('timber',x-.25,x+.25,g(x,84)-.8,FL-2,84,84.5)
# ------------------------------------------------------------------ hip-roofed booth and picket gate across the road (JWpic-000168, 00472)
SH=-13. if FAIR else 0.                                                                  # the photo sets it 13 ft beyond the Sanborn's line
bu,bv,by=-35.6,158.6+SH,g(-35.6,158.6+SH);W2=3.3
for sx,sz in((1,0),(-1,0),(0,1),(0,-1)):
    w=Wall(m,'x' if sx else 'z',(bu if sx else bv)+(sx or sz)*W2,sx or sz);mm=bv if sx else bu;panel(w,'white',rect(mm-W2,mm+W2,by-1,by+7.4),[rect(mm-1.1,mm+1.1,by+2.9,by+6.2)],0,.25,'trim')
    e=5.6;P=[(bu+x*e,by+7.1,bv+z*e) for x,z in((sx or -1 if sx else -1,sz if sz else -1),(sx if sx else 1,sz if sz else 1))];m.poly('roofd',[*P,(bu,by+10.1,bv)],two_sided=True)
m.box('dark',bu-W2+.3,bu+W2-.3,by,by+2.8,bv-W2+.3,bv+W2-.3)
px0,px1=-58.,-41.2;pz=lambda u:145+(u+28)*.426 if FAIR else 152.5                          # on the perimeter line in the fair
def bar(a,b,y0,y1,r): post((a,g(a,pz(a))+y0,pz(a)-.15),(b,g(b,pz(b))+y1,pz(b)-.15),r)
for i in range(17): u=px0+.5+(px1-px0-1)*i/16;y=g(u,pz(u));m.box('board',u-.22,u+.22,y+.2,y+6.,pz(u)-.08,pz(u)+.08)
for y in(1.2,3,5.2): bar(px0,px1,y,y,.12)
bar(px0,px1,.8,7.4,.13)
for u in(px0,px1): m.box('timber',u-.35,u+.35,g(u,pz(u))-1,g(u,pz(u))+(10.3 if FAIR else 8.2),pz(u)-.35,pz(u)+.35)
FP=[(-160,122.5),(-123.7,133.7),(-94.8,142.1),(-73.2,147.7),(-58.2,150.5)]                      # the tall dark board fence along the road, 10 ft (JWpic-000168, 00472)
for a,b in ([] if FAIR else zip(FP[:-1],FP[1:])): boards(a,b,lambda t:min(g(*a),g(*b))-.6,lambda t:g(*a)+(g(*b)-g(*a))*t+10.,'timber',w=.9,top2='brown2')
# ------------------------------------------------------------------ balloon platform and the Fairbanks-Morse hoist (AWC2774, AWC2775, 00473)
B=(-115.,11.);PL=(-133.,-97.,-7.,29.);PY_=28.1
n=44
for i in range(n): z0=PL[2]+i*(PL[3]-PL[2])/n;m.box('plank',PL[0],PL[1],PY_-.18,PY_,z0,z0+(PL[3]-PL[2])/n-.05)
for a in np.linspace(PL[0]+.5,PL[1]-.5,7): m.box('timber',a-.3,a+.3,PY_-1,PY_-.18,PL[2],PL[3])
for a in np.linspace(PL[0]+.5,PL[1]-.5,5):
    for z in(PL[2]+.4,B[1]): m.box('timber',a-.35,a+.35,g(a,z)-.8,PY_-.9,z-.35,z+.35)
for s,z in((-1,PL[2]),(1,PL[3])): m.box('timber',PL[0],PL[1],PY_-.95,PY_-.05,z-.1,z+.1)
for x in(PL[0],PL[1]): m.box('timber',x-.1,x+.1,PY_-.95,PY_-.05,PL[2],PL[3])
m.cyl('iron',(B[0],PY_,B[1]),(B[0],PY_+.5,B[1]),.8,seg=14,cap='iron')
b=Mesh(MATS);K.balloon(b)
if not FAIR: K.merge(m,b,at=(B[0],PY_+1.6,B[1]));K.tube(m,'wire',(B[0],PY_+.4,B[1]),(B[0],PY_+1.8,B[1]),.07)
for i in range(16): a=2*math.pi*i/16+.2;m.cyl('sack',(B[0]+5.6*math.cos(a),PY_,B[1]+5.6*math.sin(a)),(B[0]+5.6*math.cos(a),PY_+1.2,B[1]+5.6*math.sin(a)),.42,seg=8,cap='sack')
h0,h1,z0,z1=-134.,-100.,58.,74.;yh=lambda u,z:g(u,z)
hy=g(h1,z0);HT,LT=hy+11.4,hy+7.6                                                               # lean-to: high side to the field
for u in np.linspace(h0,h1,5):
    m.box('timber',u-.22,u+.22,g(u,z0)-.8,HT,z0-.22,z0+.22);m.box('timber',u-.22,u+.22,g(u,z1)-.8,LT+.2,z1-.22,z1+.22);post((u,HT-.1,z0-1.2),(u,LT-.1,z1+1),.18)
for k in np.linspace(0,1,8): z=z0-1.2+(z1+1-z0+1.2)*k;y=HT+(LT-HT)*k+.15;m.box('timber',h0-.8,h1+.8,y-.1,y+.1,z-.12,z+.12)
m.poly('roof',[(h0-.9,HT+.3,z0-1.3),(h1+.9,HT+.3,z0-1.3),(h1+.9,LT+.3,z1+1.1),(h0-.9,LT+.3,z1+1.1)],two_sided=True)
e=Mesh(MATS)                                                                             # the engine: hopper-cooled, two flywheels, geared drum (a generic Fairbanks-Morse)
e.box('timber',-4.5,4.5,0,.6,-1.6,1.6);e.box('iron',-3.2,-.6,.6,2.6,-.7,.7);e.cyl('iron',(-.6,2.,0),(1.4,2.,0),.6,seg=14,cap='iron');e.box('iron',.2,1.4,2.3,3.4,-.6,.6)
for z in(-1.15,1.15): e.cyl('iron',(-2.4,2.1,z-.12),(-2.4,2.1,z+.12),1.7,seg=26,cap='iron')
e.cyl('wire',(3.1,1.9,-1.3),(3.1,1.9,1.3),1.05,seg=18,cap='iron');e.cyl('iron',(3.1,1.9,1.3),(3.1,1.9,1.5),1.5,seg=22,cap='iron')
K.merge(m,e,yaw=90,at=(-115,g(-115,66)-.1,66.5));K.tube(m,'wire',(-115,g(-115,66)+1.9,63.),(B[0],PY_+.1,PL[3]),.05);K.tube(m,'wire',(B[0],PY_+.12,PL[3]),(B[0],PY_+.12,B[1]),.05)
sg=NORTHF(m,z0-.3);su=h1-8.;sy=HT-4.5;hw=4.6;sg.box('signd',h1-8.-hw,h1-8.+hw,sy,sy+4.2,.05,.2)
for t,y,hh,wd in(('FAIRBANKS-MORSE',3.45,.72,8.),('GASOLINE GEARED HOIST',2.5,.5,7.4),("OPERATING CAPT. BALDWIN'S",1.75,.4,7.),('CAPTIVE BALLOON',1.1,.42,5.),('FAIRBANKS, MORSE & CO.',.45,.32,5.)): line(sg,t,su,sy+y,hh,.24,'sign',wide=wd,dirn=-1)
# ------------------------------------------------------------------ the airships
G0=(-62.,-92.);yaw=172;a=Mesh(MATS);K.airship(a,K.CITY);gy=max(g(G0[0]+d*math.cos(math.radians(yaw)),G0[1]-d*math.sin(math.radians(yaw))) for d in(-14,0,14))+3.1
city=a
if not SITE:
    K.merge(m,a,yaw=yaw,at=(G0[0],gy,G0[1]))
    for d in(-10.,1.,12.):                                                                       # sawhorse trestles
        t=Mesh(MATS);t.box('timber',-.25,.25,-.35,0,-2.4,2.4)
        for sx in(-1,1):
            for z in(-2,2): t.cyl('timber',(sx*.1,-.2,z),(sx*1.2,-3.5,z*1.15),.13,seg=4,cap=None)
        x=G0[0]+d*math.cos(math.radians(yaw));z=G0[1]-d*math.sin(math.radians(yaw));K.merge(m,t,yaw=yaw,at=(x,gy+.05,z))
a=Mesh(MATS);K.airship(a,K.GEL);gel=a
if not SITE: K.merge(m,a,yaw=66.7,pitch=-8.6,at=(-134.5,74.2,-123.9))            # Gelatine coming in, solved from the stereograph 2002722167
if not FAIR:                                                                              # the planked drive in front (Sanborn PLANKED DRIVE)
    for i in range(190): u=-90+i;m.poly('plank',[(u,D-.1,112),(u,min(D-.1,g(u,150)+.4),150),(u+.95,min(D-.1,g(u+.95,150)+.4),150),(u+.95,D-.1,112)])
if not FAIR:
    us=np.arange(-560,341,12.);vs=np.arange(-640,261,12.);P=np.array([(u,min(g(u,v),D-1.2 if (-95<u<105 and 92<v<155) else 99)-.03,v) for v in vs for u in us]);n=len(us);I=[]
    for i in range(len(vs)-1):
        for j in range(n-1): k=i*n+j;I+=[k,k+n,k+1,k+1,k+n,k+n+1]
    Q=P.reshape(len(vs),n,3);du=np.gradient(Q[:,:,1],12,axis=1);dv=np.gradient(Q[:,:,1],12,axis=0);N=np.dstack([-du,np.ones_like(du),-dv]);N/=np.linalg.norm(N,axis=2)[:,:,None];m.poly('water',[(-560,18.05,-640),(-560,18.05,150),(340,18.05,150),(340,18.05,-640)]);m.add('ground',P,N.reshape(-1,3),I)
out=H/'out'/('airship_site.glb' if SITE else 'airship_fair.glb' if FAIR else 'airship.glb');t,b_=write_glb(m,out,0,'aeronautic_concourse','airship-model/scripts/build_airship.py');print(out.name,t,'triangles',round(b_/1e6,1),'MB')
if FAIR and not SITE: write_glb(b,H/'out/captive_balloon.glb',0,'captive_balloon','airship-model/scripts/build_airship.py')
if SITE:
    for x,n in((gel,'gelatine'),(city,'city_of_portland'),(b,'captive_balloon')): t,b_=write_glb(x,H/f'out/{n}.glb',0,n,'airship-model/scripts/build_airship.py');print(n,t,round(b_/1e6,2),'MB')
    print('platform',F.to_world(*B),'top',PY_)
(H/'out/placement.json').write_text(json.dumps(dict(crs='EPSG:2913 (NAD83(HARN) / Oregon North, ft)',origin_e=F.O[0],origin_n=F.O[1],origin_note="GLB origin = the shed's SW corner on the Sanborn, y 0 = the city datum's zero",rotation_ccw_deg=6.9,
 glb_axes='GLB +X = u (bearing 83.1), +Y up, +Z = v (south). Metres.',grade_ft=0.,balloon=dict(at_2913=[round(q,2) for q in F.to_world(*B)],basket_ft=PY_+1.6,winch_ft=PY_+.4),plan_source='Sanborn June 1905 sheet 2 (Air-Ships Ho., Off., entrance and stairs)'),indent=1))

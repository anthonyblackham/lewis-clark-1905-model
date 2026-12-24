"""The flying things, each built about its own origin: Baldwin's two airships (x forward, y up from the car's keel, z starboard) and the captive
balloon (y up from the platform). Sizes are scaled from the aeronauts and crew in the photos (about +-10 %); the balloon from two matched cameras."""
import math,sys,numpy as np
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[2]/'trail-model/scripts')]
from kit import glyphs
import shapely,shapely.affinity as A
def merge(m,s,yaw=0.,pitch=0.,at=(0,0,0)):
    """Add mesh s to m: pitched nose-up about z, turned by yaw (degrees, x toward -z), then moved."""
    a,b=math.radians(yaw),math.radians(pitch);Rz=np.array([[math.cos(b),-math.sin(b),0],[math.sin(b),math.cos(b),0],[0,0,1]]);Ry=np.array([[math.cos(a),0,math.sin(a)],[0,1,0],[-math.sin(a),0,math.cos(a)]]);R=Ry@Rz
    for k,(P,N,I) in s.parts.items():
        if P: m.add(k,np.vstack(P)@R.T+np.array(at),np.vstack(N)@R.T,np.concatenate(I))
def tube(m,mat,p,q,r=.05,seg=5): m.cyl(mat,p,q,r,seg=seg,cap=None)
def curve(prof,n):
    t=np.array([p[0] for p in prof]);r=np.array([p[1] for p in prof]);a=np.linspace(0,1,n);s=a-np.sin(2*math.pi*a)/(2*math.pi)*.75      # rings closer together at the ends
    from scipy.interpolate import PchipInterpolator as Q
    return s,np.sqrt(np.maximum(Q(t,r*r)(s),0))
def revolve(m,mat,axis,c,L,R,prof,nl=44,nr=48,bands=None):
    """Smooth body of revolution. axis 'x' (nose at +x) or 'y' (crown at the top); returns surf(t,angle,off)."""
    s,r=curve(prof,nl);r=r*R;ang=np.linspace(0,2*math.pi,nr,endpoint=False);ds=np.gradient(r,s*L)
    def at(ss,rr,a,o=0.):
        k=rr+o;return (c[0]-ss*L,c[1]+k*math.cos(a),c[2]+k*math.sin(a)) if axis=='x' else (c[0]+k*math.cos(a),c[1]-ss*L,c[2]+k*math.sin(a))
    P=[at(s[i],r[i],a) for i in range(nl) for a in ang];N=[]
    for i in range(nl):
        for a in ang: n=np.array((ds[i],math.cos(a),math.sin(a)) if axis=='x' else (math.cos(a),ds[i],math.sin(a)));N.append(n/np.linalg.norm(n))
    for i in range(nl-1):
        I=[]
        for j in range(nr):
            a,b,d,e=i*nr+j,i*nr+(j+1)%nr,(i+1)*nr+j,(i+1)*nr+(j+1)%nr;I+=[a,b,e,a,e,d]
        I=np.array(I);p=np.array(P);T=I.reshape(-1,3);f=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]);g=np.array(N)[T].sum(1)
        if (f*g).sum()<0: I=I.reshape(-1,3)[:,::-1].ravel()
        k=np.unique(I);rm={v:n for n,v in enumerate(k)};m.add(bands(i/(nl-1)) if bands else mat,p[k],np.array(N)[k],[rm[v] for v in I])
    fr=lambda t:float(np.interp(t,s,r));return lambda t,a,o=0.:np.array(at(t,fr(t),a,o)),fr
def ribbon(m,mat,pts,w,nrm):
    """A flat cord lying on a surface."""
    pts=np.array(pts);T=np.gradient(pts,axis=0);S=np.cross(T,nrm);S/=np.linalg.norm(S,axis=1)[:,None]+1e-9;a,b=pts-S*w/2,pts+S*w/2;n=len(pts);I=[]
    for i in range(n-1): I+=[i,i+1,n+i+1,i,n+i+1,n+i]
    m.add(mat,np.vstack([a,b]),np.vstack([nrm,nrm]),I);m.add(mat,np.vstack([a,b]),np.vstack([nrm,nrm]),np.array(I).reshape(-1,3)[:,::-1].ravel())
def net(m,mat,surf,t0,t1,n,turn,steps,w=.05,off=.05):
    for d in(1,-1):
        for i in range(n):
            q=[];N=[]
            for k in range(steps+1): t=t0+(t1-t0)*k/steps;a=2*math.pi*i/n+d*turn*k/steps;p=surf(t,a,off);q.append(p);N.append(surf(t,a,off+1)-p)
            ribbon(m,mat,q,w,np.array(N))
GEL=dict(L=52.,R=11.6,prof=[(0,0),(.012,.12),(.049,.45),(.112,.74),(.195,.93),(.258,.985),(.42,1),(.62,.98),(.707,.935),(.81,.80),(.906,.52),(.97,.2),(1,0)],name='GELATINE.')
CITY=dict(L=55.,R=10.2,prof=[(0,0),(.012,.24),(.05,.48),(.10,.67),(.17,.85),(.28,.98),(.4,1),(.6,.98),(.74,.89),(.86,.70),(.93,.50),(.985,.24),(1,0)],name=None)
def decal(m,mat,words,surf,L,R,xm,am,h,side):
    G,W=glyphs(words);k=h/73.;tr=[]
    wd=[g.bounds[2]-g.bounds[0] for _,g in G];fit=[1.-.9*(words[i:i+2] in('AT','LA')) for i in range(len(G)-1)];gap=(540-sum(wd))/sum(fit);x=0.;Z=[]      # even gaps as painted; the word 13.7 ft long
    for i,(_,g) in enumerate(G): Z.append((x-g.bounds[0],g));x+=wd[i]+(gap*fit[i] if i<len(fit) else 0)
    G,W=Z,x
    for x,g in G:
        g=A.affine_transform(g,[k,0,0,k,(x-W/2)*k,-h/2]).segmentize(.7)
        for t in shapely.constrained_delaunay_triangles(g).geoms:
            p=[]
            for X,Y in list(t.exterior.coords)[:3]: p.append(surf((xm-side*X)/L,side*(am-Y/R),.07))      # reads left to right from outside
            m.poly(mat,p,two_sided=True)
def airship(m,K,rudder_end=True):
    """y=0 is the car's keel. The car is a three-pole spruce frame 37 ft long and 3.3 ft deep, the screw at the front, the rudder behind."""
    L,R=K['L'],K['R'];gap=2.3;cy=3.3+gap+R;x0=L/2+1.5
    bands=(lambda t:'silkcap' if t<.1 or t>.9 else 'silk') if K is CITY else None
    surf,fr=revolve(m,'silk','x',(x0,cy,0),L,R,K['prof'],bands=bands)
    for i in range(16): a=2*math.pi*i/16;t=np.linspace(.03,.97,30);p=np.array([surf(q,a,.02) for q in t]);ribbon(m,'seam',p,.07,np.array([surf(q,a,1.02) for q in t])-p)
    if K is GEL:                                                                            # pale tapes at the end caps (stereograph 2002722167)
        for q in(.075,.88): a=np.linspace(0,2*math.pi,40);p=np.array([surf(q,v,.07) for v in a]);ribbon(m,'trim',p,.45,np.array([surf(q,v,1.07) for v in a])-p)
    # the net: cords round the bag over the top, others along it, gathered at a rope just below the middle
    low=math.radians(127 if K is GEL else 112)
    for t in np.linspace(.07,.93,38):
        a=np.linspace(-low,low,28);p=np.array([surf(t,q,.05) for q in a]);ribbon(m,'net',p,.045,np.array([surf(t,q,1.05) for q in a])-p)
    for a in np.linspace(-low,low,25): t=np.linspace(.07,.93,34);p=np.array([surf(q,a,.05) for q in t]);ribbon(m,'net',p,.045 if abs(a)<low-.01 else .16,np.array([surf(q,a,1.05) for q in t])-p)
    if K['name']:
        for s in(1,-1): decal(m,'ink',K['name'],surf,L,R,L*.446,math.radians(122.8),1.85,s)      # size and place from the field photo (match_lettering.py)
    # the car
    C=37.;xs=np.linspace(-C/2,C/2,13);dep=lambda x:3.3*max(0,1-(abs(x)/(C/2))**2.6);wd=lambda x:1.35*max(0,1-(abs(x)/(C/2))**2.6);xs=xs+2.
    top=[(x,1.6+dep(x-2)*.52,0) for x in xs];bl=[[(x,1.6-dep(x-2)*.48,s*wd(x-2)) for x in xs] for s in(1,-1)]
    for line in(top,*bl):
        for a,b in zip(line[:-1],line[1:]): tube(m,'spruce',a,b,.075)
    for i in range(1,12):
        for a,b in((top[i],bl[0][i]),(top[i],bl[1][i]),(bl[0][i],bl[1][i])): tube(m,'spruce',a,b,.05)
        if i<11:
            for s in(0,1): tube(m,'wire',top[i],bl[s][i+1],.018,3);tube(m,'wire',bl[s][i],top[i+1],.018,3)
    # suspension cords from the net rope to the car
    for s in(1,-1):
        for i,t in enumerate(np.linspace(.12,.9,21)):
            p=surf(t,s*low,.05);q=min(max(p[0]*.68+.6,xs[1]),xs[-2]);k=np.interp(q,xs,range(13));j=int(round(k));tube(m,'net',p,top[j] if i%2 else bl[0 if s>0 else 1][j],.028,3)
    # engine, shaft and the two-bladed screw at the front
    ex=8.6;m.box('iron',ex-.75,ex+.75,.55,1.05,-.45,.45)
    for x in(ex-.35,ex+.35): m.cyl('iron',(x,1.0,0),(x,2.25,0),.24,seg=10,cap='iron')
    m.cyl('iron',(ex-1.1,.95,0),(ex-1.0,.95,0),.8,seg=16,cap='iron');m.cyl('brass',(ex-3.4,2.35,-.35),(ex-3.4,2.35,.35),.42,seg=12,cap='brass')
    nose=xs[-1];tube(m,'iron',(ex,1.35,0),(nose+.9,1.6,0),.06,6);px=nose+.8;m.cyl('screw',(px-.1,1.6,0),(px+.25,1.6,0),.2,seg=10,cap='screw')
    for s in(1,-1):
        tube(m,'screw',(px,1.6,0),(px,1.6+s*1.6,0),.07);w=[(1.4,.35),(2.2,.55),(3.6,.62),(4.6,.5)]
        for (r0,a),(r1,b) in zip(w[:-1],w[1:]): m.poly('screw',[(px-.3*a,1.6+s*r0,-a),(px+.3*a,1.6+s*r0,a),(px+.3*b,1.6+s*r1,b),(px-.3*b,1.6+s*r1,-b)],two_sided=True)
    # canvas rudder: a long panel with a blunt point, on a post braced from the car
    tx=xs[0];y0,y1=1.3,6.4;o=[(tx-.3,y0),(tx-6.6,y0),(tx-8.4,(y0+y1)/2-.2),(tx-6.6,y1),(tx-.3,y1)]
    m.poly('canvas',[(x,y,0) for x,y in o],two_sided=True)
    for a,b in zip(o,o[1:]+o[:1]): tube(m,'spruce',(*a,0),(*b,0),.055)
    tube(m,'spruce',(tx-3.4,y0,0),(tx-3.4,y1,0),.045);tube(m,'spruce',(tx-.3,(y0+y1)/2,0),(tx-8.4,(y0+y1)/2-.2,0),.045)
    for x in(tx-2.2,tx-5): tube(m,'spruce',(x,3.9,-1.2),(x,3.9,1.2),.04)
    for s in(0,1): tube(m,'wire',(tx-.3,y1,0),bl[s][4],.03,3)
    tube(m,'spruce',(tx-.3,y1,0),top[3],.05)
    # filling necks hanging from the bag, sandbags
    for x,l in((L*-.17,2.0),(L*.17,1.5)):
        t=(x0-x)/L;b=surf(t,math.pi);m.cyl('silkcap',tuple(b+[0,.3,0]),tuple(b+[-.35,-l,0]),.42,seg=8,cap='silkcap')
    for x in(-9.5,-6.4,-5.7,-4.3): m.cyl('sack',(x,.12,.35),(x,1.35,.35),.3,seg=8,cap='sack')
def balloon(m,ring=6.6,bask=0.):
    """The captive balloon: a 29 ft pear of varnished silk in a net, hoop, and a wicker basket walled with netting. y=0 = the basket's floor."""
    R,H=14.5,32.6;top=ring+2.6+H;pr=[(0,0),(.004,.13),(.03,.40),(.075,.61),(.14,.80),(.235,.95),(.36,1.),(.47,.965),(.6,.84),(.72,.67),(.84,.47),(.93,.31),(.965,.20),(.985,.10),(1,.07)]
    surf,fr=revolve(m,'silk','y',(0,top,0),H,R,pr,nl=48,nr=56)
    for i in range(20): a=2*math.pi*i/20;t=np.linspace(.02,.97,34);p=np.array([surf(q,a,.02) for q in t]);ribbon(m,'seam',p,.07,np.array([surf(q,a,1.02) for q in t])-p)
    net(m,'net',surf,.03,.62,36,1.5,30,.055)
    a=np.linspace(0,2*math.pi,60);p=np.array([surf(.62,q,.06) for q in a]);ribbon(m,'net',p,.18,np.array([surf(.62,q,1.06) for q in a])-p)
    yb=surf(1,0)[1];m.cyl('silkcap',(0,yb+.4,0),(0,yb-1.9,0),.75,seg=12,cap=None)
    hoop=[(1.45*math.cos(2*math.pi*i/18),ring,1.45*math.sin(2*math.pi*i/18)) for i in range(18)]
    for i in range(18): tube(m,'spruce',hoop[i],hoop[(i+1)%18],.1)
    for i in range(18): q=surf(.62,2*math.pi*i/18,.06);mid=surf(.9,2*math.pi*i/18,.12);tube(m,'net',q,mid,.035,3);tube(m,'net',mid,hoop[i],.035,3)
    r0,r1=1.75,1.95;n=20                                            # the wicker, with a rolled rim, then cage of cord up to the hoop
    from kit import lathe
    lathe(m,'wicker',(0,0),[(0.01,bask+.15),(r0-.1,bask+.15),(r0,bask),(r1,bask+1.5),(r1+.12,bask+1.6),(r1,bask+1.7),(r1-.15,bask+1.6),(r0-.1,bask+.2)],n=n)
    P=lambda i,y:np.array((r1*(1+.12*math.sin(math.pi*(y-1.6)/4.2))*math.cos(2*math.pi*i/n),y+bask,r1*(1+.12*math.sin(math.pi*(y-1.6)/4.2))*math.sin(2*math.pi*i/n)))
    for i in range(0,n,2): tube(m,'net',P(i,1.6),P(i,5.4),.045,4);tube(m,'net',P(i,5.4),hoop[int(i*18/n)%18],.045,4)
    for i in range(n): tube(m,'spruce',P(i,5.4),P(i+1,5.4),.06,4)
    ys=np.linspace(1.6,4.6,7)
    for k in range(6):
        for i in range(n): tube(m,'net',P(i+.5*(k%2),ys[k]),P(i+.5*(k%2)+.5,ys[k+1]),.022,3);tube(m,'net',P(i+.5*(k%2),ys[k]),P(i+.5*(k%2)-.5,ys[k+1]),.022,3)

import sys,json,math,cv2,numpy as np
from scipy.optimize import least_squares
sys.path[:0]=['small-buildings-model/scripts','trail-model/scripts','trail-model/data']
from kit import ground,rect,At
import frame as F, photo_points as M
S='logs/gd/'
d=json.load(open('trail-model/data/fitted_dims.json'))
c,br,L,Dd=rect(237);Q=At((7636300.,690000.),*c,br,0.);a,b=L/2-5,Dd/2-2
cor={}
for s in(-a,a):
    for t in(-b,b): w=Q.world(s,t);cor[('S' if w[1]<c[1] else 'N')+('W' if w[0]<c[0] else 'E')]=w
g=lambda e,n:(e,n,ground(e,n))
# name, world, px at 1400 wide, sigma x, sigma y
N=[('perg SW',g(*cor['SW']),651,1178,3,6),('perg SE',g(*cor['SE']),751,1181.6,3,6),('perg NE',g(*cor['NE']),899.7,1078,3,6),
 ('yard SE',(7635491.6,689962.2,ground(7635491.6,689962.2)),905,955,4,6),('yard SW',(7635413.2,689939.6,ground(7635413.2,689939.6)),605,951,5,6),
 ('fountain',(7635477,689857,ground(7635477,689857)+1),784,990,6,6),('wc',g(7635395,689936),552,963,6,8)]
for p in M.POINTS['hill']:
    n,u,y,v,px,py=p
    uu=d[u] if isinstance(u,str) else u; yy=d[y]; e=F.to_world(uu,v); N.append((n,(*e,yy),px*.875,py*.875 if py else None,4,5))
f0=json.load(open('trail-model/data/cams_raw.json'))['hill']
def cam(x): return dict(o=x[:3],yaw=x[3],pit=x[4],roll=x[5],f=x[6])
CX,CY=700+f0[7]*1400,867*.875+f0[8]*1400
def basis(x):
    y,p,r=x[3:6];f=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]);R=np.array([math.cos(y),-math.sin(y),0]);U=np.cross(R,f);return f,R*math.cos(r)+U*math.sin(r),U*math.cos(r)-R*math.sin(r)
def proj(x,w):
    f,R,U=basis(x);v=np.asarray(w,float)-x[:3];z=v@f;return CX+x[6]*(v@R)/z,CY-x[6]*(v@U)/z
O=np.array([7635600.,689000.,0])
def res(q,full=False):
    x=q.copy();x[:3]=q[:3]*100+O;x[3:6]=q[3:6]/10;x[6]=q[6]*1000;o=[]
    for n,w,px,py,sx,sy in N:
        X,Y=proj(x,w);o+=[(X-px)/sx]+([(Y-py)/sy] if py else [])
    return np.array(o)
best=None
for n0 in(-1,0,1):
  for yw in(-.2,-.1,0.,.1):
    r=least_squares(res,[0,n0,1.2,yw*10,-.5,0,3.5],loss='soft_l1');best=r if best is None or r.cost<best.cost else best
q=best.x;x=q.copy();x[:3]=q[:3]*100+O;x[3:6]=q[3:6]/10;x[6]=q[6]*1000
print('cost',best.cost,'cam',x[:3].round(1),'yaw pit roll',np.degrees(x[3:6]).round(2),'f',x[6].round(0),'ground at cam',ground(*x[:2]))
for n,w,px,py,*_ in N: X,Y=proj(x,w);print(f'{n:14s} {X-px:7.1f} {Y-(py or Y):7.1f}')
json.dump(dict(x=x.tolist(),cx=CX,cy=CY,width=1400),open(S+'cam.json','w'))

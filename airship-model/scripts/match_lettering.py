"""Where GELATINE. sits on the bag: the side view on the field (UO PH037 print, 1182 px copy) solved against the model airship,
then the word's corners cast back on to the bag. Prints size and position in decal()'s terms."""
import sys, math, numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1]; sys.path[:0]=[str(H/'scripts'),str(H.parent/'trail-model/scripts'),str(H.parent/'building-kit')]
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import craft as K
from mesh import Mesh
L,R=52.,11.6; CY=3.3+2.3+R; X0=L/2+1.5; S=np.array([p[0] for p in K.GEL['prof']]); RR=np.array([p[1] for p in K.GEL['prof']])*R
tx=-16.5; PT=[((X0,CY,0),(1048,350)),((X0-L,CY,0),(175,407)),((19.3,1.6,0),(972,632)),((tx-.3,1.3,0),(332,653)),((tx-.3,6.4,0),(330,562)),((tx-6.6,6.4,0),(203,574)),((tx-6.6,1.3,0),(207,656))]
A=np.array([p[0] for p in PT],float); B=np.array([p[1] for p in PT],float)
def proj(q,P):
    c=Ro.from_rotvec(q[:3]).apply(P-np.array([0,CY,0]))+q[3:6]; f=q[6]*1000; return np.c_[591+f*c[:,0]/c[:,2],452+f*c[:,1]/c[:,2]]
an=np.linspace(0,2*math.pi,72,endpoint=False); t=np.linspace(0,1,80); r=np.interp(t,S,RR)
SK=np.array([(X0-u*L,CY+k*math.cos(a),k*math.sin(a)) for u,k in zip(t,r) for a in an])
def tilt(P,a,inv=False):                       # the bag hung nose-up against the car: turn about its middle
    a=-a if inv else a; d=P-np.array([1.5,CY,0]); c,n=math.cos(a),math.sin(a); return np.c_[c*d[:,0]-n*d[:,1],n*d[:,0]+c*d[:,1],d[:,2]]+np.array([1.5,CY,0])
def eye(q): return Ro.from_rotvec(q[:3]).inv().apply(-q[3:6])+np.array([0,CY,0])
def horizon(q):                                 # image height of the horizon under the middle: the far crowd's heads, about y 660
    d=Ro.from_rotvec(q[:3]).apply([0,1,0]); return 452-q[6]*1000*d[2]/d[1]
def res(q):
    up=np.array([0,q[8],0]); s=proj(q,tilt(SK,q[7])+up); a=A.copy(); a[:2]=tilt(A[:2],q[7])+up; return np.r_[(proj(q,a)-B).ravel(),s[:,1].min()-156,s[:,1].max()-566,(q[6]-1.6)*4,q[7]*20,(horizon(q)-660)*.5,(eye(q)[1]-2)*4,q[8]*2]
best=None
for yaw in (-.4,0,.4):
    for f in (1.2,2.):
        r0=Ro.from_euler('yx',[yaw,0])*Ro.from_matrix(np.diag([1,-1,-1])); o=least_squares(res,[*r0.as_rotvec(),0,0,f*62,f,0.,0.],loss='soft_l1',f_scale=6)
        if best is None or o.cost<best.cost: best=o
q=best.x; print('residuals px',np.round(res(q),1),'focal',round(q[6]*1000),'yaw deg',np.round(Ro.from_rotvec(q[:3]).as_euler('yxz',degrees=True),1),'dist',round(q[5]),'bag tilt',round(math.degrees(q[7]),1),'bag up',round(q[8],1),'eye',np.round(eye(q),1),'horizon',round(horizon(q)))
Ri=Ro.from_rotvec(q[:3]).inv(); C=Ri.apply(-q[3:6])+np.array([0,CY,0])
def hit(x,y):
    d=Ri.apply([(x-591)/(q[6]*1000),(y-452)/(q[6]*1000),1]); s=np.linspace(q[5]-30,q[5]+10,8001); p=C+s[:,None]*d; p=tilt(p-np.array([0,q[8],0]),q[7],True); rad=np.hypot(p[:,1]-CY,p[:,2]); u=(X0-p[:,0])/L; k=np.nonzero(rad<np.interp(u,S,RR,left=0,right=0))[0][0]; p=p[k]
    return u[k],p[0],math.degrees(math.acos((p[1]-CY)/rad[k]))
for n,x,y in (('G top',640,425),('G foot',640,459),('G middle',655,442),('word middle',771,433),('E top right',888,406),('E foot right',888,440),('period',905,430)):
    u,x_,a=hit(x,y); print(f'{n:14s} from nose {u:.3f} of the length, x-x0 {x_-X0+L/2:6.2f} ft, {a:5.1f} deg from the top')
for x in (450,520,590): print('net rope at',x,np.round(hit(x,460),2))

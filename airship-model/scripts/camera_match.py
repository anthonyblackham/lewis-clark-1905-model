"""Cameras of the photos, solved together with a few shared unknown points. Pixels are full-scan; the plan comes from the Sanborn, landmarks
from the finished neighbour models (scripts/known.py).  python camera_match.py [--write]"""
import sys,json,math,numpy as np
from pathlib import Path
from scipy.optimize import least_squares
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H/'scripts'));import frame as F
W=lambda e,n:F.to_plan(7635000+e,690000+n)
NW,SW,SE,NE=W(39.7,320.9),(0.,0.),W(125.7,271.9),W(118.6,330.7)
OSW,OSE,OW,ONE=W(27.2,160.5),W(47.1,161.1),W(25.5,187.3),W(45.2,192.0)
T1,T2=(235.5,297,-2558),(483,297,-2653.5)
esp=lambda u:(u,21.,-564-.0733*(u+960))
# free scalars: name (start, sigma)
D=dict(TF=(60,15),TE=(52,15),oh=(50,8),e1=(-420,80),e2=(150,400),e3=(-300,400),e4=(100,400))
P=dict(
 mcl168=[((2480,1330),T1),((2933,1339),T2),((302,2033),(-428.5,43.7,-584.3)),((562,2150),'esp(e1)'),((2900,2143),'esp(e2)'),
   ((3351,2216),'(0,TF,0)'),((3216,2172),'(NW[0],TF,NW[1])'),((3351,2259),'(0,TE,0)'),((3300,2493),'(OSW[0],oh,OSW[1])'),((3543,2496),'(OSE[0],oh,OSE[1])')],
 u472=[((3723,3516),T1),((4222,3532),T2),((1400,4290),'esp(e3)'),((4500,4294),'esp(e4)'),
   ((4921,4096),'(0,TF,0)'),((4684,4090),'(NW[0],TF,NW[1])'),((4921,4165),'(0,TE,0)'),((4928,4424),'(OSW[0],oh,OSW[1])'),((5362,4424),'(OSE[0],oh,OSE[1])')])
SZ=dict(mcl168=(3963,2757),u472=(6293,4888))
C0=dict(mcl168=(100,110,430,-1.65,-.02,0,4500),u472=(60,90,330,-1.6,.05,0,6500))   # u,h,v,yaw,pitch,roll,f
def cam(p,X,c):
    u,h,v,yaw,pit,rol,f=p;d=np.asarray(X,float)-[u,h,v];f3=np.array([math.cos(yaw)*math.cos(pit),math.sin(pit),math.sin(yaw)*math.cos(pit)]);r3=np.array([-math.sin(yaw),0,math.cos(yaw)]);u3=np.cross(r3,f3)
    z=d@f3;x=f*(d@r3)/z;y=-f*(d@u3)/z;a,b=math.cos(rol),math.sin(rol);return np.stack([c[0]+a*x-b*y,c[1]+b*x+a*y],-1)
def ray(p,px,c):
    u,h,v,yaw,pit,rol,f=p;x,y=px[0]-c[0],px[1]-c[1];a,b=math.cos(rol),math.sin(rol);x,y=a*x+b*y,-b*x+a*y
    f3=np.array([math.cos(yaw)*math.cos(pit),math.sin(pit),math.sin(yaw)*math.cos(pit)]);r3=np.array([-math.sin(yaw),0,math.cos(yaw)]);return np.array([u,h,v]),f3+x/f*r3-y/f*np.cross(r3,f3)
def on(p,px,c,**k):
    """The point of a picture ray on a plane u=, y= or v=."""
    (a,t),=k.items();i='uyv'.index(a);o,d=ray(p,px,c);return o+d*(t-o[i])/d[i]
G=dict(NW=NW,SW=SW,SE=SE,NE=NE,OSW=OSW,OSE=OSE,OW=OW,ONE=ONE,esp=esp,W=W)
def solve(ids,D=D,P=P,wt={},C0=C0,loss=3.):
    ks=list(D);c={i:(SZ[i][0]/2,SZ[i][1]/2) for i in ids};S=np.array([1,1,1,.02,.02,.005,100.])
    def un(x): return dict(zip(ks,x)),{i:x[len(ks)+7*j:len(ks)+7*j+7] for j,i in enumerate(ids)}
    def err(x):
        d,q=un(x);n={**G,**d};o={}
        for i in ids: X=[eval(e,{},n) if isinstance(e,str) else e for _,e in P[i]];o[i]=cam(q[i],X,c[i])-np.array([a for a,_ in P[i]])
        return o
    def res(x):
        e=err(x);d,q=un(x);return np.concatenate([(e[i]/(SZ[i][0]/1000*wt.get(i,1.))).ravel() for i in ids]+[[(d[k]-D[k][0])/D[k][1] for k in ks]]+[[q[i][5]/.02] for i in ids])
    x0=np.r_[[D[k][0] for k in ks],np.concatenate([C0[i] for i in ids])];s=least_squares(res,x0,loss='soft_l1',f_scale=loss,x_scale=np.r_[[D[k][1] for k in ks],np.tile(S,len(ids))],max_nfev=3000)
    return un(s.x)+(err(s.x),)
def show(d,q,e,P=P):
    print({k:round(float(v),1) for k,v in d.items()})
    for i in q: print(i,q[i].round(3).tolist(),'world',[round(t) for t in F.to_world(q[i][0],q[i][2])]);print('   px err',[(str(P[i][j][1])[:18],*map(int,r.round())) for j,r in enumerate(e[i])])
if __name__=='__main__':
    d,q,e=solve(['mcl168','u472']);show(d,q,e)
    if '--write' in sys.argv: (H/'data/cams_raw.json').write_text(json.dumps({'dims':{k:float(v) for k,v in d.items()},**{i:list(map(float,v)) for i,v in q.items()}},indent=1))

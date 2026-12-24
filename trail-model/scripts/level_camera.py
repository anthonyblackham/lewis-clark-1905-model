"""One street photo with a level camera (no roll): position, yaw, pitch, focal + the heights, from many starts. Seeds jointfit's START."""
import sys,json,math,numpy as np,cv2
from pathlib import Path
from scipy.optimize import least_squares
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'building-kit'),str(H/'data')]
import camfit,photo_points as M
def raw(q,W):
    pos=np.array(q[:3]);y,p,f=q[3],q[4],q[5]*W; z=np.array([-math.cos(y)*math.cos(p),math.sin(p),-math.sin(y)*math.cos(p)])   # yaw 0 = north (-u), + = east (-v)
    x=-np.cross([0,1.,0],z);x/=np.linalg.norm(x);R=np.array([x,np.cross(z,x),z]); return np.r_[cv2.Rodrigues(R)[0].ravel(),-R@pos,f,0,0]
def solve(i,free,known,starts,W=1600):
    h=cv2.imread(str(H/f'viewer/photos/{i}.jpg')).shape[0];K=list(free);pts=M.POINTS[i];U=np.array([[np.nan if a is None else a for a in p[4:6]] for p in pts],float);ok=~np.isnan(U);best=None
    def res(x,full=False):
        ns={**known,**dict(zip(K,x[6:]))};X=np.array([[eval(str(e),{},ns) for e in p[1:4]] for p in pts],float);r=camfit.project(raw(x[:6],W),X,W,h)-U
        return r if full else np.r_[r[ok]/4,[(ns[k]-free[k][0])/free[k][1] for k in K]]
    for s in starts:
        try:r=least_squares(res,[*s,*[free[k][0] for k in K]],loss='soft_l1',f_scale=2,x_scale=[10,5,10,.1,.05,.2]+[5]*len(K),max_nfev=300)
        except Exception: continue
        if best is None or r.cost<best.cost: best=r
    x=best.x;print(i,'cost',round(best.cost,1),'cam u,y,v',np.round(x[:3],1),'yaw',round(math.degrees(x[3]),1),'pitch',round(math.degrees(x[4]),1),'f/w',round(x[5],2),dict(zip(K,np.round(x[6:],1))))
    for p,e in zip(pts,res(x,True)): print('   ',p[0],np.round(e,0))
    return x,raw(x[:6],W),dict(zip(K,x[6:]))
if __name__=='__main__':
    d=json.loads((H/'data/_d.json').read_text());i=sys.argv[1]
    S=[(u,y,v,a,0,f) for u in(-90,-120,-150,-180) for y in(38,48) for v in(-30,-5,15) for a in(.3,.6) for f in(.7,1.2)]
    x,r,dd=solve(i,{'JB':(65,6),'PF':(52,8),'KT':(52,6),'GS':(30,.5)},{'GT':d['GT'],**{}},S); json.dump({'raw':list(map(float,r)),**{k:float(v) for k,v in dd.items()}},open(H/f'data/level_{i}.json','w'))

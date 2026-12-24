"""Stage 3 cameras: street + parade together (replaces the old 'street' camera, which took the Niagara wall's N corner for the Elk's),
then Cairo gate, Cascades, Elk, Chutes tower, Chutes side view, each with its own dims. python camera_east.py [ids] [--write]"""
import sys,json,math,numpy as np,cv2
from pathlib import Path
from scipy.optimize import least_squares
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'building-kit'),str(H/'data'),str(H/'scripts')]
import camfit;from jointfit import start_cam;from photo_points import c,T,GW,GE
from points_east import GROUPS
from points_west import GROUPS as WEST
from points_venice import GROUPS as VEN;from points_wash import GROUPS as WSH
GROUPS={**GROUPS,**WEST,**VEN,**WSH}
SZ={i:cv2.imread(str(H/f'viewer/photos/{i}.jpg')).shape[1::-1] for g in GROUPS.values() for i in g['photos']}
def ev(e,q): return eval(e,{'math':math},q) if isinstance(e,str) else e
def solve(name,verbose=True):
    G=GROUPS[name];ids=list(G['photos']);K=list(G['dims']);pr=G['dims'];n=9*len(ids)
    def res(x,full=False):
        q=dict(zip(K,x[n:]));o=[];E={}
        for j,i in enumerate(ids):
            ph=G['photos'][i];p=ph['pts'];cam=x[9*j:9*j+9];X=np.array([[ev(e,q) for e in r[1:4]] for r in p],float);U=np.array([[np.nan if a is None else a for a in r[4:6]] for r in p],float)
            e=camfit.project(cam,X,*SZ[i])-U;E[i]=(e,p);W=np.array([[r[6] if len(r)>6 else 1]*2 for r in p],float);o.append((e/W)[~np.isnan(U)]/ph.get('sig',4))   # r[6]: looser point
            o.append(cam[7:9]/ph.get('sc',.03));R=cv2.Rodrigues(cam[:3])[0];pos=-R.T@cam[3:6]
            for k,(a,s) in enumerate(ph['pos']):
                if a is not None: o.append([(pos[k]-ev(a,q))/s])
            for (r0,s0) in ph.get('roll',[]): o.append([R[0][1]/s0])
        o.append([(q[k]-pr[k][0])/pr[k][1] for k in K]);return (E,q) if full else np.concatenate(o)
    best=None
    for t in range(G.get('tries',3)):
        x0=[]
        for i in ids: ph=G['photos'][i];a,b,f=ph['start'];x0.append(start_cam((a,b,f*(1+.25*(t-1))),*SZ[i],(0,0)))
        x0=np.r_[np.concatenate(x0),[pr[k][0] for k in K]]
        s=least_squares(res,x0,x_scale=np.r_[np.tile([.05,.05,.05,5,5,5,200,.05,.05],len(ids)),[pr[k][1] for k in K]],loss='soft_l1',f_scale=2,max_nfev=250)
        if best is None or s.cost<best.cost: best=s
    E,q=res(best.x,True);x=best.x;print('==',name,'cost',round(best.cost,1),{k:round(float(v),1) for k,v in q.items()})
    for j,i in enumerate(ids):
        k=x[9*j:9*j+9];R=cv2.Rodrigues(k[:3])[0];print(i,'pos',np.round(-R.T@k[3:6],1),'f/w',round(k[6]/1600,2),'c',np.round(k[7:],3),'roll',round(math.degrees(math.asin(R[0][1])),1));e,p=E[i];print('   ','  '.join(f'{r[0]} {a:.0f},{b:.0f}' for r,(a,b) in zip(p,np.nan_to_num(e))))
    return {i:x[9*j:9*j+9] for j,i in enumerate(ids)},q
if __name__=='__main__':
    a=[v for v in sys.argv[1:] if v[0]!='-'] or list(WEST);C={};Q={}
    for g in a: k,q=solve(g);C.update(k);Q[g]={a:round(float(b),2) for a,b in q.items()}
    if '--write' in sys.argv:
        for f,g in((H/'data/cams_raw.json',lambda i,k:list(map(float,k))),(H/'viewer/cams.json',lambda i,k:camfit.viewer_cam(k,*SZ[i],0))):
            J=json.loads(f.read_text());J.update({i:g(i,k) for i,k in C.items()});f.write_text(json.dumps(J,indent=1 if 'viewer' in str(f) else None))
        f=H/'data/dims_east.json';J=json.loads(f.read_text()) if f.exists() else {};J.update(Q);f.write_text(json.dumps(J,indent=1))

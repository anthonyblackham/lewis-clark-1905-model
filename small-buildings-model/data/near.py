import sys,json,math,numpy as np,cv2,os
sys.path[:0]=['lakefront-model/scripts','building-kit']
from scipy.optimize import least_squares
import frame as F
J=json.load(open('camps-model/data/cam_165.json'));q0=np.array(J['cam']);O=np.array(J['origin']);W,H=J['size']
def pr(q,p): Y=(np.atleast_2d(p)-O)@cv2.Rodrigues(q[:3])[0].T+q[3:6];return Y[:,:2]/Y[:,2:3]*q[6]+[W/2,H/2+q[7]]
b=lambda x,y:(7000+x/.55,4500+y/.55)
w=lambda x,y:(4300+x*3.49,4000+y*3.4884)
P=[('finial',(0,0,53.5),w(783,8),1),('pA',(-41,116,54),b(67,258),1),('pB',(-15.6,106.5,54),b(305,213),1),('pC',(15.6,106.5,54),b(657,217),1),('pD',(41,116,54),b(1092,272),1),
('ftW',(-44.5,199.5,54),b(312,400),1),('ftE',(44.5,199.5,54),b(1138,355),1),('vpW',(-14,216.5,62),b(746,352),1),('vpE',(14,216.5,62),b(970,385),1)]
X=np.array([(*F.to_world(p[1][0],p[1][1]),p[1][2]) for p in P]);U=np.array([p[2] for p in P])
def fit(free,sel=None,tilt=1):
    s=np.arange(len(P)) if sel is None else np.array(sel)
    C0=-cv2.Rodrigues(q0[:3])[0].T@q0[3:6]
    def un(v): r=cv2.Rodrigues(q0[:3]+v[:3])[0];C=C0+v[3:6]*20;return np.r_[q0[:3]+v[:3],-r@C,q0[6]*math.exp(v[6]),q0[7]+v[7]*500]
    def res(v): return np.r_[((pr(un(v),X[s])-U[s])/8).ravel(),v[3:6]*np.array([.5,.5,1])*free,v[6]*20*free,v[7]*free]
    r=least_squares(res,np.zeros(8),loss='soft_l1',x_scale=[.02,.02,.02,1,1,1,.05,.3]);q=un(r.x);C=-cv2.Rodrigues(q[:3])[0].T@q[3:6]+O;return q,C,pr(q,X)-U
if __name__=='__main__':
    print('old',[(p[0],*d) for p,d in zip(P,(pr(q0,X)-U).round())])
    for f in(1,.2):
        q,C,E=fit(f);print(f,C.round(1),'f',q[6].round(),q[7].round());print([(p[0],*d) for p,d in zip(P,E.round())])
    json.dump(dict(cam=q.tolist()),open(os.environ['SP']+'/lo/near.json','w'))

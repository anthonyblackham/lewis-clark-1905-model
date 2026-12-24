import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from near import *
def look(C,T):
    z=np.array(T,float)-C;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1]);x/=np.linalg.norm(x);return np.array([x,np.cross(z,x),z])
def solve(X,U,w,best=None):
    for cx in(-500,-300,-150):
        for cz in(450,650,900):
            for f in(9000,16000):
                C=np.array([*F.to_world(cx,cz),150.]);R=look(C,(*F.to_world(20,60),30.))
                v0=np.r_[cv2.Rodrigues(R)[0].ravel(),-R@(C-O),f,0]
                r=least_squares(lambda q:np.r_[((pr(q,X)-U)*w[:,None]/10).ravel(),(q[7]/1500)],v0,loss='soft_l1',x_scale=[.02,.02,.02,20,20,20,1000,200],max_nfev=300)
                if best is None or r.cost<best.cost:best=r
    q=best.x;return q,-cv2.Rodrigues(q[:3])[0].T@q[3:6]+O,pr(q,X)-U,best.cost
if __name__=='__main__':
    q,C,E,c=solve(X,U,np.ones(len(X)));print(round(c,1),C.round(1),F.to_local(*C[:2]),'f',q[6].round(),'shift',q[7].round());print([(p[0],*map(int,d)) for p,d in zip(P,E)])
    json.dump(dict(cam=q.tolist()),open(os.environ['SP']+'/lo/near.json','w'))

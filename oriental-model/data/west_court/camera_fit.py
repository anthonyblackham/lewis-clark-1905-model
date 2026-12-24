import sys,numpy as np,cv2,math
sys.path[:0]=['scripts','oriental-model/scripts']
from scipy.optimize import least_squares
import plan as PL
P=[('pav far eave',(1240,562),(-94.9,38.5,-81)),('centre bay eave',(1462,560),(-127.7,38.5,-84.5)),('transept eave',(600,568),(61,38.5,-81)),('hall-trans eave',(729,568),(61,38.5,-64)),
('pav far base',(1233,1032),(-94.9,0,-80.5)),('pav far plinth',(1236,958),(-94.9,3,-80.5)),('transept plinth',(601,819),(61,3,-80.5)),('hall-trans plinth',(729,815),(61,3,-63.5)),
('door1 mid',(1197,868),(-58.9,10,-63.5)),('door2 mid',(861,803),(17.7,10,-63.5)),('transept door',(530,800),(85,8,-83.8))]
W=np.array([1,1,1,1,0,.7,.7,.7,.5,.5,.3]); U=np.array([p[1] for p in P],float); X=np.array([p[2] for p in P],float)
def pr(p,X):
    R=cv2.Rodrigues(p[:3])[0]; Y=(np.atleast_2d(X)-p[3:6])@R.T; return np.c_[p[6]*Y[:,0]/Y[:,2]+800,p[6]*Y[:,1]/Y[:,2]+p[7]]
best=None
for f in (1200,2000,3000):
  for C in ((-204,35,-181),(-150,38,-260),(-260,38,-150)):
    C=np.array(C,float); z=np.array([-10,20,-63.])-C; z/=np.linalg.norm(z); x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); R=np.array([x,np.cross(z,x),z])
    def F(p):
        e=pr(p,X)-U; e[8:,1]*=.1; return np.r_[(e*W[:,None]/3).ravel(),(p[7]-679)/200]
    r=least_squares(F,np.r_[cv2.Rodrigues(R)[0].ravel(),C,f,679],x_scale=np.r_[[.01]*3,[1]*3,50,50],loss='soft_l1',max_nfev=3000)
    if best is None or r.cost<best.cost: best=r
p=best.x
def ray(u,v):
    R=cv2.Rodrigues(p[:3])[0]; d=R.T@np.array([(u-800)/p[6],(v-p[7])/p[6],1.]); return p[3:6],d/np.linalg.norm(d)
def on_plane(u,v,axis,val):
    C,d=ray(u,v); t=(val-C[axis])/d[axis]; return C+t*d
if __name__=='__main__':
    print('cam',p[3:6].round(1),'world',np.round(PL.to_world(p[3],p[5])),'f,cy',p[6:].round())
    for q,e in zip(P,pr(p,X)-U): print(f'  {q[0]:18}',e.round(1))
    print('ground at walls (x,y,z):')
    for nm,uv,ax,v in (('hall by door2 R',(895,900),2,-63.5),('hall mid',(950,915),2,-63.5),('hall by door1 L',(1080,943),2,-63.5),('pav edge',(1235,1032),2,-80.5),('pav 1300',(1310,1060),2,-83.8),('pav right',(1460,1107),2,-83.8),('transept c',(601,865),2,-80.5)):
        print('  ',nm,on_plane(*uv,ax,v).round(1))
    import build_walks as B; g=B.ground()
    for x,z in ((-110,-85),(-40,-66),(30,-66),(-150,-110),(-100,-115),(-50,-120),(0,-120),(50,-120),(100,-120),(-100,-140),(0,-140),(100,-140)): print((x,z),round(float(g(*PL.to_world(x,z)))-110,1),end=' ')

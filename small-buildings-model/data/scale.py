import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from near2 import look,F,O,W,H,cv2,np,math,least_squares,pr
from itertools import product
bx=lambda x,y:(7000+x/.55,4500+y/.55)
r=30/2/math.cos(math.pi/8);cor=[(r*math.sin(math.radians(a)),r*math.cos(math.radians(a))) for a in(-67.5,-22.5,22.5,67.5)]
# bandstand points (dx,dy above 21,dz) scaled by s about its centre at the plaza level
BS=[((0,33.5,0),(7030,4085))]+[((c[0],4.8,c[1]),u) for c,u in zip(cor,((6697,4828),(6977,4862),(7268,4862),(7395,4805)))]+[((c[0],16.5,c[1]),u) for c,u in zip(cor,((6697,4530),(6977,4568),(7268,4568),(7395,4555)))]
FX=[('shL',(-78,-88.5,21),(5412,4665)),('shR',(-60.5,-80.5,21),(5760,4695)),('off',(3.4,-101,21),(6535,4612)),('offL',(-.8,-99,21),(6475,4612)),('offR',(7.5,-105,21),(6595,4612)),
('l1',(-55.2,-92.1,21),(5845,4697)),('l2',(-57.2,-46.3,21),(5962,4800)),('l3',(-59.3,-.4,21),(6090,4905)),
('vpW',(-14,216.5,62),bx(746,352)),('vpE',(14,216.5,62),bx(1138,355)),('pB',(-15.6,106.5,54),bx(305,213)),('pC',(15.6,106.5,54),bx(657,217)),('pA',(-41,116,54),bx(67,258)),('pD',(41,116,54),bx(1092,272))]
def run(use,free_s=True,show=True):
    L=[p for p in FX if p[0] in use];XF=np.array([(*F.to_world(p[1][0],p[1][1]),p[1][2]) for p in L]);UF=np.array([p[2] for p in L],float);UB=np.array([b[1] for b in BS],float)
    def XB(s): return np.array([(*F.to_world(-1.2+p[0]*s,p[2]*s),21+p[1]*s) for p,_ in BS])
    def res(v): s=v[8] if free_s else 1.;return np.r_[((pr(v[:8],np.vstack([XF,XB(s)]))-np.vstack([UF,UB]))/12).ravel(),v[7]/3000]
    best=None
    for d,b in product((600,800,1000),(-30,-18,-8)):
        C=np.array([*F.to_world(d*math.sin(math.radians(b)),d*math.cos(math.radians(b))),150.]);R=look(C,(*F.to_world(30,20),25.))
        a=least_squares(res,np.r_[cv2.Rodrigues(R)[0].ravel(),-R@(C-O),15*d,0,1.2],loss='soft_l1',x_scale=[.02,.02,.02,20,20,20,1000,200,.1],max_nfev=250)
        if best is None or a.cost<best.cost:best=a
    v=best.x;C=-cv2.Rodrigues(v[:3])[0].T@v[3:6]+O;print('\nscale',round(v[8],3) if free_s else 'fixed 1','cost',round(best.cost,1),'cam',C.round(0),np.round(F.to_local(*C[:2])),'f',v[6].round(),'sh',v[7].round())
    print('  used',[(p[0],*map(int,e)) for p,e in zip(L,pr(v[:8],XF)-UF)]);print('  band',(pr(v[:8],XB(v[8] if free_s else 1))-UB).round().astype(int).tolist())
    R=[p for p in FX if p[0] not in use]
    if R: X=np.array([(*F.to_world(p[1][0],p[1][1]),p[1][2]) for p in R]);print('  held out',[(p[0],*map(int,e)) for p,e in zip(R,pr(v[:8],X)-np.array([p[2] for p in R]))])
    return v
if __name__=='__main__':
    k=sys.argv[1];pl=['shL','shR','off','offL','offR','l1','l2','l3'];vp=['vpW','vpE'];pa=['pA','pB','pC','pD']
    {'a':lambda:run(pl+vp),'b':lambda:run(pl+vp+pa),'c':lambda:run(pl+vp+pa,False),'d':lambda:run(pl)}[k]()

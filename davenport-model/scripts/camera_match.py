"""Four cameras + unknown heights in one fit (Trail frame: u south, v west, y = city elevation, feet).  python camera_match.py [--write]"""
import sys,json,numpy as np,cv2
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'trail-model/scripts'),str(H.parent/'building-kit')]
import camera_east as C,camfit
g=lambda q,u,v:q['g0']+q['s']*(u-410)
def Y(k,u,v,o=0): return lambda q:g(q,u,v)+(q[k] if k else 0)+o
P0=np.array([398.4,27.2]);f=np.array([-.748,.664]);n=np.array([.71,.704])
def L(d,dep=0): return (lambda q:(P0+f*(q[d] if isinstance(d,str) else d)+n*dep)[0]),(lambda q:(P0+f*(q[d] if isinstance(d,str) else d)+n*dep)[1])
def K(k): return lambda q:q[k]
C.ev=lambda e,q:e(q) if callable(e) else e
def gp(nm,d,yk,x,y,w=1,dep=0): a,b=L(d,dep);return (nm,a,K(yk),b,x,y,w)
G={'tries':3,'dims':{'g0':(26.2,1.),'BV':(33,8),'s':(.018,.006),'HW':(9,1.5),'PW':(14,2.5),'HE':(9,1.5),'HS':(9,1.5),'ST':(10,1.5),'AE':(9,1.5),'AP':(15,3),'CE':(8,1.2),'CR':(11,1.5),'S':(33.3,1.5),'BT':(41,2),'RT':(45,2.5),'U2':(49,3),'U3':(53,3),'a':(10,1.5),'b':(22.5,1.5),'BK':(54,5),'BKF':(33,2.5),'EC':(1.,.4),'vN':(150,10),'ov':(3.2,.8)},
'photos':{
'pens':{'start':((395,31.5,180),(397,34,80),1.),'pos':[(395,12),(Y(None,390,175,5),.5),(180,14)],'roll':[(0,.02)],'pts':[
 ('Wnear',lambda q:378.6-(q['vN']-114)*.116,Y('HW',377,140),K('vN'),180,360,1.5),('Wbend',378.6,Y('HW',380,112),114,525,600),('Wfar',392,Y('HW',393,84),85,815,663),
 ('PWbend',lambda q:378.6-q['ov'],Y('PW',377,113),113,432,492,2),('PWfar',lambda q:392-q['ov'],Y('PW',389,84),84,757,597,1.5),
 ('Efar',405.5,Y('HE',404,82),83,1038,661),('Enear',410.5,Y('HE',409,133),131.5,1552,547),('Epost',lambda q:405.5+q['ov'],Y(None,408,83),83.5,1089,866),
 ('BKn',425.6,K('BK'),81.1,1348,423),('BKf',lambda q:414.4+(q['BV']-19.3)*.181,K('BK'),K('BV'),1048,523),('BKfoot',lambda q:414.4+(q['BV']-19.3)*.181,K('BKF'),K('BV'),1052,735,2),
 ('Aback',404,K('RT'),47.5,935,590),('AbackB',404,K('BT'),47.5,935,637),('Abase',404,Y(None,404,47),47.5,935,857),('Acorner',411.5,K('RT'),40.1,993,597),('Bback',395,K('RT'),55,817,565),('BbackB',395,K('BT'),55,817,617),
 gp('P2top','b','U3',686,478,1.5),gp('P1top','a','U3',806,503,2)]},
'gate':{'start':((351,34.8,26),(385,41,40),1.),'pos':[(351,8),(lambda q:q['S']+5,.5),(26,8)],'roll':[(0,.04)],'pts':[
 gp('P0S',0,'S',65,1210,1.5),gp('P1S','a','S',372,1208,1.5),gp('P0B',0,'BT',62,826),gp('P1B','a','BT',368,808),gp('P2B','b','BT',1078,765),gp('P3B',32.4,'BT',1500,722,1.5),
 gp('P0R',0,'RT',65,650),gp('P1R','a','RT',366,628),gp('P2R','b','RT',1074,545),gp('P3R',32.4,'RT',1505,497,1.5),gp('P0U',0,'U2',70,466),gp('P1U','a','U2',362,430),gp('P2U','b','U2',1056,328),gp('P3U',32.4,'U2',1455,276,1.5),gp('P1T','a','U3',360,235),gp('P2T','b','U3',1046,117),
 ('Aback',404,K('BT'),47.5,690,845),('AbackR',404,K('RT'),47.5,686,712),('BKf',lambda q:414.4+(q['BV']-19.3)*.181,K('BK'),K('BV'),139,493)]},
'yard':{'start':((388,31.5,172),(520,34,162),1.),'pos':[(388,12),(Y(None,380,172,5),.5),(172,12)],'roll':[(0,.02)],'pts':[
 ('Scorn',543.3,Y('HS',543,136),136,502,660),('Send',543.5,Y('HS',543,153),153.5,680,662),
 ('Afar',422,Y('AP',422,148),148,92,352,2),('Tfar',531,Y('ST',530,190),189.7,1067,645),('Tmid',490,Y('ST',490,194),193.5,1188,608),('Troom',490,None,195.2,1195,None),('Tcorn',529.5,None,191.5,1073,None)]},
'cabin':{'start':((450,31.5,186),(372,35,178),1.05),'pos':[(450,12),(Y(None,455,188,5),.5),(186,12)],'roll':[(0,.03)],'pts':[
 ('KLe',320.5,71,149.5,1050,258,6),('KLr',269,84.8,149.5,1003,197,8),('CEr',378,Y('CE',377,186),185.5,697,608),('CEl',375.5,Y('CE',375,216),216.5,25,618,1.5),('CRr',366.5,Y('CR',367,185),185,712,551),('CRl',364.5,Y('CR',365,215),215.5,112,562,1.5),
 ('Clog',376.8,Y(None,377,186),186.5,672,797,1.5),('Cporch',378.5,None,180,790,None),('Wnear',373.6,Y('HW',375,155),154.5,1305,578,1.5),('Wback',359,None,154,1230,None),('Tnear',431,Y('ST',431,198),198,145,290,2.5)]}}}
for ph in G['photos'].values(): ph['pts']=[(r[0],r[1],0 if r[2] is None else r[2],*r[3:]) for r in ph['pts']]
# a point whose height is not known only fixes the picture's x: keep y at eye level
for i in('yard','cabin'): G['photos'][i]['pts']=[(r[0],r[1],31.5 if r[2]==0 else r[2],*r[3:]) for r in G['photos'][i]['pts']]
SZ={i:cv2.imread(str(H/f'viewer/photos/{i}.jpg')).shape[1::-1] for i in G['photos']}
from scipy.optimize import least_squares
def solve(F0=1.05,SF=.12):
    """as trail-model/scripts/camera_east.py, plus a prior on the lens (all three yard plates look like one camera)"""
    ids=list(G['photos']);D=G['dims'];ks=list(D);n=9*len(ids)
    def res(x,full=False):
        q=dict(zip(ks,x[n:]));o=[];E={}
        for j,i in enumerate(ids):
            ph=G['photos'][i];cam=x[9*j:9*j+9];X=np.array([[C.ev(e,q) for e in r[1:4]] for r in ph['pts']],float);U=np.array([[np.nan if a is None else a for a in r[4:6]] for r in ph['pts']],float)
            e=camfit.project(cam,X,*SZ[i])-U;E[i]=e;W=np.array([[r[6] if len(r)>6 else 1]*2 for r in ph['pts']],float);o.append((e/W)[~np.isnan(U)]/5);R=cv2.Rodrigues(cam[:3])[0];pos=-R.T@cam[3:6]
            o.append(cam[7:9]/.02);o.append([(cam[6]/1600-F0)/SF,R[0][1]/.015]);o.append([(pos[k]-C.ev(a,q))/s for k,(a,s) in enumerate(ph['pos'])])
        o.append([(q[k]-D[k][0])/D[k][1] for k in ks]);return (E,q) if full else np.concatenate(o)
    x0=np.r_[np.concatenate([C.start_cam(ph['start'],*SZ[i],(0,0)) for i,ph in G['photos'].items()]),[D[k][0] for k in ks]]
    lo,hi=np.full(len(x0),-np.inf),np.full(len(x0),np.inf);lo[6:n:9]=.8*1600;hi[6:n:9]=1.5*1600
    r=least_squares(res,x0,bounds=(lo,hi),x_scale=np.r_[np.tile([.05,.05,.05,5,5,5,200,.05,.05],len(ids)),[D[k][1] for k in ks]],loss='soft_l1',f_scale=2,max_nfev=400);E,q=res(r.x,True)
    print('cost',round(r.cost,1),{k:round(float(v),2) for k,v in q.items()});cams={}
    for j,i in enumerate(ids):
        k=cams[i]=r.x[9*j:9*j+9];R=cv2.Rodrigues(k[:3])[0];print(i,'pos',np.round(-R.T@k[3:6],1),'f/w',round(k[6]/1600,2),'shift',np.round(k[7:],3),'roll',round(float(np.degrees(R[0][1])),1));print('   ','  '.join(f'{p[0]} {a:.0f},{b:.0f}' for p,(a,b) in zip(G['photos'][i]['pts'],np.nan_to_num(E[i]))))
    return cams,q
C.SZ=SZ
if __name__=='__main__':
    cams,q=solve()
    if '--write' in sys.argv:
        json.dump({i:list(map(float,k)) for i,k in cams.items()},open(H/'data/cams_raw.json','w'));json.dump({i:camfit.viewer_cam(k,*C.SZ[i],0) for i,k in cams.items()},open(H/'viewer/cams.json','w'),indent=1);json.dump({k:round(float(v),2) for k,v in q.items()},open(H/'data/dims.json','w'),indent=1)

"""Jabour's two photos together: door, balcony and arch centred on the front, the close-up's photographer held to the street
(solved free it landed inside Siberia). Prints the recess dims, saves both cameras. Run after camera_street.py."""
import sys,json,numpy as np,cv2
from pathlib import Path
from scipy.optimize import least_squares
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'building-kit'),str(H/'data'),str(H/'scripts')]
import camfit;from jointfit import start_cam;from photo_points import c,T,GE
d=json.loads((H/'data/fitted_dims.json').read_text());F=-61.8;C=-209.95;n=c('jab_front',3)[0];n_=None
raw=json.loads((H/'data/cams_raw.json').read_text());SZ={'jab':(1600,1281),'jabour':(1600,1210)};BT=T['bis_t2'];kN,kS,pN,pS=[c(*a) for a in(('bis_kit',3),('bis_kit',2),('paix',3),('paix',2))]
pr={'IA':(-236.2,1),'PT':(46.7,.6),'AC':(63.8,1.5),'JB':(67,1.5),'BW':(9,2),'BV':(-66,3),'BY':(41.9,1.5),'BR':(45,1.5),'DW':(4.6,1),'DY':(40,1.5),'DV':(-71,2.5),'CR':(-222,3),'CV':(-67,3),'CT':(42.3,1.5),'CB':(34.8,1.5),'KT':(d['KT'],.6),'PF':(d['PF'],.8)};K=list(pr)
def pts(q):
    m=lambda u:2*C-u
    return {'jab':[('N edge',n,45,F,35,n_),('N pier foot',q['IA'],30,F,376,1145),('N pier cap',q['IA'],q['PT'],F,362,706),('S pier foot',m(q['IA']),30,F,1537,1088),('S pier cap',m(q['IA']),q['PT'],F,1497,745),('crown',C,q['AC'],F,n_,348),
      ('balc L',C-q['BW'],q['BY'],q['BV'],760,850),('balc R',C+q['BW'],q['BY'],q['BV'],1138,850),('rail R',C+q['BW'],q['BR'],q['BV'],1138,785),('door TL',C-q['DW'],q['DY'],q['DV'],875,890),('door TR',C+q['DW'],q['DY'],q['DV'],1062,890),
      ('cage R top',q['CR'],q['CT'],q['CV'],668,850),('cage R bot',q['CR'],q['CB'],q['CV'],665,1012),('S cage L top',m(q['CR']),q['CT'],q['CV'],1210,850)],
     'jabour':[('gov E',GE[0],d['GT'],GE[1],42,408),('N top',n,q['JB'],F,868,312),('N foot',n,30,F,868,832),('paix N',pN[0],q['PF'],pN[1],603,482),('paix S',pS[0],q['PF'],pS[1],862,430),('turret',BT[0],77.2,BT[1],414,430),('kit N',kN[0],q['KT'],kN[1],383,533),('kit S',kS[0],q['KT'],kS[1],436,522),
      ('N pier in cap',q['IA'],q['PT'],F,958,594),('N cap',n,q['PT'],F,882,596),('balc L',C-q['BW'],q['BY'],q['BV'],1245,665),('balc R',C+q['BW'],q['BY'],q['BV'],1565,672),('rail R',C+q['BW'],q['BR'],q['BV'],1565,612),('door TL',C-q['DW'],q['DY'],q['DV'],1343,703),('cage R top',q['CR'],q['CT'],q['CV'],1238,668),('cage R bot',q['CR'],q['CB'],q['CV'],1232,790)]}
def res(x,full=False):
    q=dict(zip(K,x[18:]));o=[];E={}
    for j,i in enumerate(('jab','jabour')):
        p=pts(q)[i];cam=x[9*j:9*j+9];U=np.array([[np.nan if a is None else a for a in r[4:6]] for r in p],float);e=camfit.project(cam,np.array([r[1:4] for r in p],float),*SZ[i])-U;E[i]=(e,p);o.append(e[~np.isnan(U)]/4);o.append(cam[7:9]/.04)
    R=cv2.Rodrigues(x[:3])[0];ce=-R.T@x[3:6];Rj=cv2.Rodrigues(x[9:12])[0];cj=-Rj.T@x[12:15];o.append([(ce[2]+1.5)/1.,(ce[1]-36)/2,(cj[2]+2.)/.6]);o.append([(q[k]-pr[k][0])/pr[k][1] for k in K]);return (E,q,ce) if full else np.concatenate(o)
best=None
for u in(-240,-225,-212):
    for f in(.6,.75):
        x0=np.r_[start_cam(((u,36,0),(-210,46,-62),f),*SZ['jab'],(0,0)),raw['jabour'],[pr[k][0] for k in K]]
        s=least_squares(res,x0,x_scale=np.r_[np.tile([.05,.05,.05,5,5,5,200,.05,.05],2),[pr[k][1] for k in K]],loss='soft_l1',f_scale=2,max_nfev=300)
        if best is None or s.cost<best.cost: best=s
E,q,ce=res(best.x,True);x=best.x;R=cv2.Rodrigues(x[9:12])[0];print(round(best.cost,1),'jab cam',np.round(ce,1),'f/w',np.round(x[[6,15]]/1600,2),'jabour cam',np.round(-R.T@x[12:15],1),{k:round(float(v),1) for k,v in q.items()})
for i,(e,p) in E.items(): print(i,'  '.join(f'{r[0]} {a:.0f},{b:.0f}' for r,(a,b) in zip(p,np.nan_to_num(e))))
if '--write' in sys.argv:
    for f,g in((H/'data/cams_raw.json',lambda i,k:list(map(float,k))),(H/'viewer/cams.json',lambda i,k:camfit.viewer_cam(k,*SZ[i],0))):
        J=json.loads(f.read_text())
        for j,i in enumerate(('jab','jabour')): J[i]=g(i,x[9*j:9*j+9])
        f.write_text(json.dumps(J,indent=1 if 'viewer' in str(f) else None))

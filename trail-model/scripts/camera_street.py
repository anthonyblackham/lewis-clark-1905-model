"""Bridge end, street side: five photos solved together, tied to the Bismarck close-up's scale (stage 1 had these fronts about 15% low). Writes cams + dims."""
import sys,json,types
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'building-kit'),str(H/'data')]
import jointfit,points_bridge as Q
from photo_points import pt,c,T,GE
FN=[H/f for f in('data/fitted_dims.json','viewer/cams.json','data/cams_raw.json')];b=[json.loads(f.read_text()) for f in FN];d,_,raw=b
P={i:list(Q.S[i]['pts']) for i in('bis','scene','south','jab')}
P['jab']=[tuple(str(e).replace('(IA+IB)/2','-209.95').replace('IB','(-419.9-IA)') if j else e for j,e in enumerate(p[:4]))+p[4:] for p in P['jab']]
P['jabour']=[pt('gov E',GE,'GT',42,408),pt('jab N top',c('jab_front',3),'JB',868,312),pt('jab N foot',c('jab_front',3),'GS',868,832),pt('paix N top',c('paix',3),'PF',603,482),pt('paix S top',c('paix',2),'PF',862,430),
 pt('turret W',T['bis_t2'],'BT',414,430),pt('kit N',c('bis_kit',3),'KT',383,533),pt('kit S',c('bis_kit',2),'KT',436,522),('N pier in cap','IA','PT',-61.8,958,594),pt('N pier cap',c('jab_front',3),'PT',882,596)]
P['bis']+=[pt('kit eave',c('bis_kit',3),'KT',1590,517),('col top 1',-439,'VC',-63.2,862,672)]
P['south']+=[pt('jab N cap',c('jab_front',3),'PT',527,945)]
M=types.SimpleNamespace(POINTS=P,PRIORS={'GT':(275,1.5),'GS':(30,.3),'BT':(76,.7),'KT':(56,3),'PF':(56,4),'JB':(66,5),'PRT':(59,4),'VC':(43,2),'AC':(60,4),'IA':(-238,3),'PT':(45,3)},FIXED={},START={i:raw[i] for i in P},CENTRE={},LINES=lambda n:Q.LINES({**d,**n}))
ns,vc=jointfit.solve(H,M,True,sig_c=.03);n=[json.loads(f.read_text()) for f in FN];n[0]={k:v for k,v in n[0].items() if k not in('GT','GS')}
for f,o,q in zip(FN,b,n): f.write_text(json.dumps({**o,**q},indent=None if 'raw' in f.name else 1))

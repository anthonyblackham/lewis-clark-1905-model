"""Fits the flat roof deck, its length, width and height, and the entrance cross hips to the three day photos. Prints only."""
import sys,json,cv2,importlib.util,re
from pathlib import Path
R=Path(str(__import__('pathlib').Path(__file__).resolve().parents[1])).resolve();sys.argv=['x'];sys.path.insert(0,str(R.parent/'building-kit'))
src=open(R/'scripts/camera_match.py',encoding='utf-8').read().split("\ndef main()")[0].replace('Path(__file__).resolve().parents[1]',f"Path(r'{R}')")
exec(src)
EXTRA={'M864':[('deck NE',[1117,292],['XE','H','ZN']),('deck SW',[345,409],['XW','H','ZS']),('cross apex',[533,374],['CX','CY','CZ'])],
'CAT':[('deck NW',[1168,222],['XW','H','ZN']),('deck SE',[385,326],['XE','H','ZS']),('cross apex',[634,297],['-CX','CY','CZ'])],
'JW124':[('cross foot E',[805,484],['CF','EAVE','D+OV'])]}
EXTRA['JW124'].append(('cross apex',[676,395],['CX','CY','CZ']))
P=dict(PRIORS);P.pop('RIDGE');P.pop('RL');P.update({'H':(46.,8.),'XE':(65.,15.),'XW':(-65.,15.),'ZS':(66.,8.),'ZN':(34.,8.),'CX':(0.,.5),'CY':(42.,8.),'CZ':(80.,8.),'CF':(35.,10.)})
import os
if os.environ.get('H'):P['H']=(float(os.environ['H']),.3)
A=json.load(open(R/'data/photo_points.json',encoding='utf-8'))
def add(pid,L):A[pid]['points']=[p for p in A[pid]['points'] if 'ridge' not in p['name']]+[dict(name=n,px=px,ft=ft) for n,px,ft in L]
add('JW124',[('deck SW',[342,416],['XW','H','ZS']),('deck SE',[1160,319],['XE','H','ZS']),('deck NE',[1212,334],['XE','H','ZN'])]+EXTRA.get('JW124',[]) if (EXTRA:=globals().get('EXTRA',{})) is not None else [])
add('M864',[('deck SE',[955,258],['XE','H','ZS'])]+EXTRA.get('M864',[]))
add('CAT',[('deck SW',[1092,208],['XW','H','ZS'])]+EXTRA.get('CAT',[]))
ph=[]
for pid,v in A.items():
    if pid[0]=='_':continue
    h,w=cv2.imread(str(R/'viewer/photos'/f'{pid}.jpg')).shape[:2];ph.append({'id':pid,'pts':[p for p in v['points'] if not p.get('off')],'w':w,'h':h,'mirrored':v.get('mirrored',False),'probe':[]})
res,dims,cams=camfit.fit(ph,P,FIXED,list(P));ns=dict(FIXED);ns.update(dims)
print({k:round(v,1) for k,v in dims.items()})
for p,c in zip(ph,cams):
    r,e=camfit.report(p,c,ns);print(p['id'],round(r,1),[(q['name'],round(float(x),1)) for q,x in zip(p['pts'],e)])

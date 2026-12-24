import json,glob,math,numpy as np,os
from pathlib import Path
M=.3048
QUAD=[(7636954.8,690547.1),(7637091.7,690567.5),(7637100.9,690508.1),(7636965.6,690466.9)]
def cams():
    for f in glob.glob('*-model/**/cams.json',recursive=True):
        root=Path(f).parts[0]
        if 'out' in Path(f).parts[1:2]: continue
        d=Path(f).parent.parent if Path(f).parent.name=='viewer' else Path(f).parent
        for pf in (d/'out/placement.json',Path(root)/'out/placement.json'):
            if pf.exists(): break
        else: continue
        pl=json.load(open(pf,encoding='utf-8'));C=json.load(open(f,encoding='utf-8'));P=Path(f).parent/'photos/photos.json'
        ph={p['id']:p for p in json.load(open(P,encoding='utf-8'))} if P.exists() else {}
        for i,c in C.items():
            if isinstance(c,dict) and 'pos' in c and i in ph: yield str(d),i,c,ph[i],pl,Path(f).parent/f'photos/{i}.jpg'
def project(c,p,pl,E,N,Z):
    a=math.radians(pl['rotation_ccw_deg']);dx,dy=E-pl['origin_e'],N-pl['origin_n']
    x=dx*math.cos(a)+dy*math.sin(a);y=-dx*math.sin(a)+dy*math.cos(a);X=np.array([x*M,(Z-pl.get('grade_ft',0))*M,-y*M])
    pos=np.array(c['pos']);f=np.array(c['look'])-pos;f/=np.linalg.norm(f);r=np.cross(f,c['up']);r/=np.linalg.norm(r);u=np.cross(r,f);d=X-pos;z=d@f
    if z<1: return None
    w,h=p['w'],p['h'];F=h/2/math.tan(math.radians(c['fov'])/2);s=c.get('shift') or [0,0]
    return w/2+F*(d@r)/z+s[0]*w, h/2-F*(d@u)/z+s[1]*w, z/M

"""Solve the cameras: the six open views together, then Jabour's front alone against the heights they give.  --write saves."""
import sys,json
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'building-kit'),str(H/'data')]
import jointfit,photo_points as M
W='--write' in sys.argv; ALL=dict(M.POINTS); D=H/'data/fitted_dims.json'; C=H/'viewer/cams.json'; R=H/'data/cams_raw.json'
if '--jabour' not in sys.argv:
    M.POINTS={k:v for k,v in ALL.items() if k!='jabour'}; ns,vc=jointfit.solve(H,M,W); json.dump({k:float(v) for k,v in ns.items()},open(H/'data/_d.json','w'))
if '--open' not in sys.argv:
    d=json.loads((H/'data/_d.json').read_text()); a=C.read_text() if W else None; b=R.read_text() if W else None; dd=D.read_text() if W else None
    M.POINTS={'jabour':ALL['jabour']}; M.PRIORS={k:(d[k],4 if k in('JB','PF') else 1.) for k in ('GT','JB','GS','PF','KT')}
    ns,vj=jointfit.solve(H,M,W,sig_c=.05)
    if W:
        raw={**json.loads(b),**json.loads(R.read_text())}; dd=json.loads(dd); dd.update({k:round(float(ns[k]),3) for k in('JB','PF','KT')})
        C.write_text(json.dumps({**json.loads(a),**vj},indent=1)); R.write_text(json.dumps(raw)); D.write_text(json.dumps(dd,indent=1))

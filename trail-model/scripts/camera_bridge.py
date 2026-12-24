"""Solve the bridge-end photos one at a time against data/fitted_dims.json (points_bridge.py). --write merges cams and new dims."""
import sys,json,types
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H.parent/'building-kit'),str(H/'data')]
import jointfit,points_bridge as Q
W='--write' in sys.argv;ids=[a for a in sys.argv[1:] if a[0]!='-'] or list(Q.S);F=[H/'data/fitted_dims.json',H/'viewer/cams.json',H/'data/cams_raw.json']
for i in ids:
    old=[json.loads(f.read_text()) for f in F];d=old[0];s=Q.S[i];used={n for p in s['pts'] for n in d if any(str(e)==n for e in p[1:4])}
    M=types.SimpleNamespace(POINTS={i:s['pts']},PRIORS={**{k:(d[k],.4) for k in used},**{k:(d[k],.4) if k in d and W and 0 else v for k,v in s['P'].items()}},FIXED={},START={i:s['start']},CENTRE={i:s.get('centre',(0,0))},LINES=lambda n:Q.LINES({**d,**n}))
    ns,vc=jointfit.solve(H,M,W,sig_c=.04)
    if W:
        new=[json.loads(f.read_text()) for f in F];F[0].write_text(json.dumps({**d,**{k:round(float(ns[k]),3) for k in s['P']}},indent=1));F[1].write_text(json.dumps({**old[1],**new[1]},indent=1));F[2].write_text(json.dumps({**old[2],**new[2]}))

"""World landmarks for the cameras, read off the finished neighbour models' GLBs, in this model's frame (ft)."""
import json,struct,math,sys,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];R=H.parent;sys.path.insert(0,str(H/'scripts'));import frame as F
def verts(folder,glb):
    p=R/folder/'out';b=(p/glb).read_bytes();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:];pl=json.loads((p/'placement.json').read_text());o={}
    c,s=math.cos(math.radians(pl['rotation_ccw_deg'])),math.sin(math.radians(pl['rotation_ccw_deg']))
    for q in J['meshes'][0]['primitives']:
        a=J['accessors'][q['attributes']['POSITION']];v=J['bufferViews'][a['bufferView']];P=np.frombuffer(B,np.float32,a['count']*3,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,3)/.3048
        x,y=P[:,0],-P[:,2];E=pl['origin_e']+c*x-s*y;N=pl['origin_n']+s*x+c*y;u,w=F.to_plan(E,N);o[J['materials'][q['material']]['name']]=np.c_[u,P[:,1]+pl['grade_ft'],w]
    return o

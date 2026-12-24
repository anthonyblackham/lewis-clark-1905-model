"""Read (u, y) on a wall plane v = const (or (v, y) on u = const) from a pixel, with the solved cameras."""
import json,sys,cv2,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];RAW=json.loads((H/'data/cams_raw.json').read_text());SZ={i:cv2.imread(str(H/f'viewer/photos/{i}.jpg')).shape[1::-1] for i in RAW}
def ray(i,px,py):
    c=np.array(RAW[i]);w,h=SZ[i];R=cv2.Rodrigues(c[:3])[0];o=-R.T@c[3:6];d=R.T@np.array([(px-w/2-c[7]*w)/c[6],(py-h/2-c[8]*w)/c[6],1.]);return o,d
def on(i,px,py,v=None,u=None):
    o,d=ray(i,px,py);k,q=(2,v) if v is not None else (0,u);p=o+d*(q-o[k])/d[k];return (round(float(p[0 if v is not None else 2]),1),round(float(p[1]),1))

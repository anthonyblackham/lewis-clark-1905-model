"""The 1902-03 ground (combined_dem.tif) in this model's frame."""
import sys,cv2,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2];sys.path.insert(0,str(Path(__file__).parent));import frame as F
_d=cv2.imread(str(R/'qgis/terrain/combined_dem.tif'),-1)
def g(u,v):
    x,y=F.to_world(u,v);i=(696778.27-y)/2;j=(x-7631785.7)/2;a,b=int(i),int(j);s,t=i-a,j-b
    return float(_d[a,b]*(1-s)*(1-t)+_d[a+1,b]*s*(1-t)+_d[a,b+1]*(1-s)*t+_d[a+1,b+1]*s*t)

"""Sanborn sheet 2 squared to the Trail's frame with a grid, for reading walls (needs gdalwarp's clip, 0.2 ft/px).
   python sanborn_uv.py CLIP OUTDIR name u0 u1 v0 v1 ppf"""
import sys, sqlite3, cv2, numpy as np
from pathlib import Path
sys.path[:0]=[str(Path(__file__).parent), str(Path(__file__).resolve().parents[2]/'building-kit')]
import frame as F, place
E0,N1,R=7635000,691250,.2
src=cv2.imread(sys.argv[1]); out=sys.argv[2]
def crop(name,u0,u1,v0,v1,k):
    # picture: right = +u (south), down = +v (west)
    W,H=int((u1-u0)*k),int((v1-v0)*k)
    px=lambda u,v:((F.to_world(u,v)[0]-E0)/R,(N1-F.to_world(u,v)[1])/R)
    M=cv2.getAffineTransform(np.float32([(0,0),(W,0),(0,H)]),np.float32([px(u0,v0),px(u1,v0),px(u0,v1)]))
    a=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255))
    for u in range(int(np.ceil(u0/10))*10,int(u1)+1,10):
        x=int((u-u0)*k); cv2.line(a,(x,0),(x,H),(200,120,0) if u%50 else (0,0,220),1)
        if u%50==0 or k>=5: cv2.putText(a,str(u),(x+2,14),0,.5,(0,0,220),1)
    for v in range(int(np.ceil(v0/10))*10,int(v1)+1,10):
        y=int((v-v0)*k); cv2.line(a,(0,y),(W,y),(200,120,0) if v%50 else (0,0,220),1)
        if v%50==0 or k>=5: cv2.putText(a,str(v),(2,y-2),0,.5,(0,0,220),1)
    cv2.imwrite(f'{out}/{name}.png',a)
if __name__=='__main__':
    a=sys.argv[3:]
    for i in range(0,len(a),6): crop(a[i],*map(float,a[i+1:i+6]))

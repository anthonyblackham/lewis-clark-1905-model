"""Photo sources and a tick-marked crop for picking points:  python photos.py ID x0 y0 x1 y1 scale out.png"""
import sys,glob,cv2,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'sources'
SRC=dict(mcl168='mcl/downloads/JWpic-000168.jpg',mcl107='mcl/downloads/JWpic-000107.jpg',
 u472='uo/PH037/ph037_b216_00472*_full.jpg',u473='uo/PH037/ph037_b216_00473*_full.jpg',u871='uo/PH037/ph037_b216_00871*_full.jpg',u872='uo/PH037/ph037_b228_00872*_full.jpg',
 u898='uo/PH037/ph037_b216_00898*_full.jpg',u899='uo/PH037/ph037_b216_00899*_full.jpg',u928='uo/PH037/ph037_b216_00928*_full.jpg',
 gate='loc/stereographs/previews/2002722167_1600.jpg',asc='loc/stereographs/previews/2002722168_1600.jpg',
 **{f'w{i}':f'uw/ph-coll-391/AWC{i}.jpg' for i in range(2772,2778)},gel='loc/stereographs/previews/2005696159_1_1600.jpg',gel2='loc/stereographs/previews/2022654000_1600.jpg')
def load(i): return cv2.imdecode(np.fromfile(sorted(glob.glob(str(R/SRC[i])))[0],np.uint8),1)
def crop(i,x0,y0,x1,y1,k,out):
    a=load(i);x0,y0,x1,y1=[int(t) for t in(x0,y0,min(x1,a.shape[1]),min(y1,a.shape[0]))];c=cv2.resize(a[y0:y1,x0:x1],None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA)
    st=next(s for s in(5,10,20,50,100,200,500) if s*k>=45)
    for x in range(-(-x0//st)*st,x1,st): X=int((x-x0)*k);cv2.line(c,(X,0),(X,9),(0,0,255),1);cv2.putText(c,str(x),(X+2,20),0,.4,(0,0,255),1)
    for y in range(-(-y0//st)*st,y1,st): Y=int((y-y0)*k);cv2.line(c,(0,Y),(9,Y),(0,0,255),1);cv2.putText(c,str(y),(11,Y+4),0,.4,(0,0,255),1)
    cv2.imwrite(out,c);return a.shape
if __name__=='__main__': a=sys.argv;print(crop(a[1],*map(float,a[2:6]),float(a[6]),a[7]))

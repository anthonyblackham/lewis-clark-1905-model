"""Viewer copies (1600 px wide) + review/g_<id>.jpg with a pixel grid."""
import cv2,json,glob,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];R=H.parent;U='sources/uo/PH037/ph037_b228_0056%d_*_full.jpg'
P={'yard':('sources/mcl/downloads/JWpic-000152.jpg',(0,0,1,1),'The yard toward the hill (Multnomah County Library JWpic-000152)'),
'gate':('sources/uw/ph-coll-391/AWC2883.jpg',(0,0,1,.952),'The gate from the Trail (UW AWC2883)'),
'pens':(U%1,(.1135,.1665,.966,.8505),'The bird houses and the back of the gate (UO PH037 b228 00561)'),
'cabin':(U%2,(.047,.178,.895,.852),'The log cabin and the pond (UO PH037 b228 00562)')}
o=[]
for i,(k,b,t) in P.items():
    f=glob.glob(str(R/k))[0];a=cv2.imdecode(np.fromfile(f,np.uint8),1);h,w=a.shape[:2];a=a[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)];s=1600/a.shape[1];a=cv2.resize(a,(1600,round(a.shape[0]*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    cv2.imwrite(str(H/f'viewer/photos/{i}.jpg'),a,[1,90]);o.append({'id':i,'label':t,'title':t,'file':f'{i}.jpg','w':1600,'h':a.shape[0]});print(i,a.shape)
    for x in range(0,1600,50): cv2.line(a,(x,0),(x,a.shape[0]),(0,0,255) if x%500==0 else (255,160,0),1);x%100 or cv2.putText(a,str(x),(x+2,12),0,.42,(0,0,255),1)
    for y in range(0,a.shape[0],50): cv2.line(a,(0,y),(1600,y),(0,0,255) if y%500==0 else (255,160,0),1);y%100 or cv2.putText(a,str(y),(2,y-2),0,.42,(0,0,255),1)
    cv2.imwrite(str(H/f'review/g_{i}.jpg'),a)
json.dump(o,open(H/'viewer/photos/photos.json','w'),indent=1)

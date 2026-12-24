"""Model edges over each photo (review/over_<id>.jpg), hidden lines removed by a depth buffer; draws the GLB's own triangles."""
import json,struct,sys,cv2,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];RAW=json.loads((H/'data/cams_raw.json').read_text());b=(H/'out/davenport_review.glb').read_bytes();n=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+n]);B=b[28+n:]
def acc(i,t,c): a=J['accessors'][i];v=J['bufferViews'][a['bufferView']];return np.frombuffer(B,t,a['count']*c,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,c)
TR=[]
for p in J['meshes'][0]['primitives']:
    nm=J['materials'][p['material']]['name']
    if nm in('water','wire','lawn','leaf','leaf2'): continue
    I=J['accessors'][p['indices']];ix=acc(p['indices'],np.uint32 if I['componentType']==5125 else np.uint16,1).ravel();TR.append((nm,(acc(p['attributes']['POSITION'],np.float32,3)/.3048+np.array([450,26,120]))[ix].reshape(-1,3,3)))
def render(i):
    c=np.array(RAW[i]);img=cv2.imread(str(H/f'viewer/photos/{i}.jpg'));h,w=img.shape[:2];R=cv2.Rodrigues(c[:3])[0];Z=np.full((h,w),1e9,np.float32);ID=np.zeros((h,w,3),np.float32)
    low=(-R.T@c[3:6])[1]<60
    for nm,t in TR:
        if False: continue
        q=t@R.T+c[3:6];ok=q[:,:,2].min(1)>2.5;q=q[ok]
        X=q[:,:,0]/q[:,:,2]*c[6]+w/2+c[7]*w;Y=q[:,:,1]/q[:,:,2]*c[6]+h/2+c[8]*w;on=(X.max(1)>=0)&(X.min(1)<=w-1)&(Y.max(1)>=0)&(Y.min(1)<=h-1);q=q[on];ok=np.flatnonzero(ok)[on]      # skip triangles off the picture
        N=np.cross(t[ok][:,1]-t[ok][:,0],t[ok][:,2]-t[ok][:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-9
        for a,nn in zip(q,N):
            px=np.c_[a[:,0]/a[:,2]*c[6]+w/2+c[7]*w,a[:,1]/a[:,2]*c[6]+h/2+c[8]*w];x0,y0=np.floor(px.min(0)).astype(int);x1,y1=np.ceil(px.max(0)).astype(int);x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,w-1),min(y1,h-1)
            if x1<x0 or y1<y0: continue
            A=px[1]-px[0];C=px[2]-px[0];det=A[0]*C[1]-A[1]*C[0]
            if abs(det)<1e-6: continue
            X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));dx,dy=X-px[0][0],Y-px[0][1];s=(dx*C[1]-dy*C[0])/det;r=(dy*A[0]-dx*A[1])/det;m=(s>=-1e-3)&(r>=-1e-3)&(s+r<=1.001)
            z=1/((1-s-r)/a[0,2]+s/a[1,2]+r/a[2,2]);sub=Z[y0:y1+1,x0:x1+1];m&=z<sub-.02;sub[m]=z[m];k=nn if nn@[.3,.9,.2]>0 else -nn;ID[y0:y1+1,x0:x1+1][m]=k
    lz=np.where(Z<1e8,1/np.minimum(Z,1e8),0);e=(cv2.morphologyEx(ID,cv2.MORPH_GRADIENT,np.ones((2,2))).max(2)>.25)|(cv2.morphologyEx(lz.astype(np.float32),cv2.MORPH_GRADIENT,np.ones((2,2)))>.012*np.maximum(lz,1e-6)*3)
    o=(img*.9).astype(np.uint8);o[e]=(40,40,255);cv2.imwrite(str(H/f'review/over_{i}.jpg'),o);print(i)
if __name__=='__main__': render(sys.argv[1])

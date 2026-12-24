"""measure: intersect photo pixels with vertical planes. frame Majestic: s along west wall from SW corner to north, t into building (east)."""
import sys,json;S=sys.argv[1];sys.path.insert(0,S);sys.argv=sys.argv[:2]
from solve8 import *;import proj as PJ;from scipy.optimize import fsolve
c8=json.load(open(S+'/u8cam.json'));CM={}
for d,i,c,p,pl,f in PJ.cams():
    if i in('J109','SS58','J112','J113') and (i!='J113' or 'illinois' in d): CM[i]=(c,p,pl)
def px(i,E,N,Z):
    if i=='U8': return proj(c8,(E,N,Z))[0]
    q=PJ.project(*CM[i],E,N,Z);return np.array(q[:2]) if q else np.array([1e5,1e5])
class Fr:
    def __init__(s,O,X): s.O=np.array(O);d=np.array(X)-s.O;s.L=np.hypot(*d);s.a=d/s.L;s.n=np.array([s.a[1],-s.a[0]])   # n: 90 deg clockwise of a
    def w(s,u,v): return s.O+s.a*u+s.n*v
def onplane(i,uv,F,v=None,u=None,g=(20,95)):
    """pixel -> (along, z) on plane v=const, or (depth, z) on plane u=const"""
    h=(lambda q:px(i,*F.w(q[0],v),q[1])-uv) if v is not None else (lambda q:px(i,*F.w(u,q[0]),q[1])-uv)
    r=least_squares(h,g);return r.x.round(1),round(float(np.hypot(*r.fun)),1)
MJ=Fr((7637076.7,690402.3),(7637067,690472.2)); DP=Fr((7636965.6,690466.9),(7636954.8,690547.1))
b8=lambda x,y:np.array([3408.5+x*.6733,2163.8+y*.6733]);a8=lambda x,y:np.array([.47*6312+x*.54704,.47*4704+y*.54704])
j9=lambda x,y:np.array([(.8+x/1088*.2)*1600,(.5+y/1500*.38)*1162]);s5r=lambda x,y:np.array([1180+x/2.5476,400+y/2.5455]);s5l=lambda x,y:np.array([x/3.5,560+y/3.5])

import sys,json,math,numpy as np;from scipy.optimize import least_squares
Y=json.load(open('ywca-model/data/fitted_dims.json'))
def en(o,rot,u,v): a=math.radians(rot);return (o[0]+u*math.cos(a)+v*math.sin(a),o[1]+u*math.sin(a)-v*math.cos(a))
def yw(u,y,v): return (*en((7636988.5,690389.6),98.2,u,v),83+y)
def ny(u,y,v): return (*en((7636855.06,690489.54),122.01,u,v),74.5+y)
B=lambda x,y:(3408.5+x*.6733,2163.8+y*.6733)
W=lambda x,y:(2050+x*1.3056,2150+y*1.3056)
d=Y;P=[('G3',yw(d['G3'],d['GY'],-d['GO']),B(253,235)),('G2',yw(d['G2'],d['GY'],-d['GO']),B(458,232)),('G1',yw(d['G1'],d['GY'],-d['GO']),B(655,226)),
('tN',yw(d['W']+d['GS'],d['EY'],-d['GO']),B(125,332)),('v32',yw((d['G2']+d['G3'])/2,d['VY'],-d['GO']),B(350,300)),('v21',yw((d['G1']+d['G2'])/2,d['VY'],-d['GO']),B(553,302)),
('tS',yw(-d['GS'],d['EY'],-d['GO']),B(787,322)),('tSE',yw(-d['GS'],d['EY'],d['D']+d['GO']),B(967,320)),('rS',yw(d['RS'],d['RY'],d['D']/2),B(805,182)),('rN',yw(d['RN'],d['RY'],d['D']/2),B(298,190)),
('pole',yw(d['FU'],d['FT'],d['FVV']),B(465,38)),('poleb',yw(d['FU'],d['FB'],d['FVV']),B(466,222)),('chim',yw(d['CU'],d['CT'],d['CV']),B(213,197))]
def proj(c,p):
    px,py,pz,yaw,pit,rol,f=c;p=np.atleast_2d(p)-[px,py,pz]
    F=np.array([math.sin(yaw)*math.cos(pit),math.cos(yaw)*math.cos(pit),math.sin(pit)]);R=np.array([math.cos(yaw),-math.sin(yaw),0]);U=np.cross(R,F)
    z=p@F;x=f*(p@R)/z;y=-f*(p@U)/z;return np.c_[2980+x*math.cos(rol)-y*math.sin(rol),2320+x*math.sin(rol)+y*math.cos(rol)]
if __name__=='__main__':
    extra=json.loads(sys.argv[2]) if len(sys.argv)>2 else []
    for n,u,y,v,x,yy in extra: P.append((n,ny(u,y,v),W(x,yy)))
    X=np.array([p[1] for p in P]);U=np.array([p[2] for p in P]);best=None
    for px,py,pz,b,f in [(7636371,689975,125,50,6000),(7636300,690000,140,55,7000),(7636450,690000,120,50,5000)]:
        r=least_squares(lambda c:((proj(c,X)-U)/4).ravel(),[px,py,pz,math.radians(b),0,0,f],x_scale=[50,50,10,.05,.05,.05,500],loss='soft_l1',max_nfev=2000)
        if best is None or r.cost<best.cost: best=r
    c=best.x;e=proj(c,X)-U;print(best.cost,c.round(3),'bearing',math.degrees(c[3]))
    for p,q in zip(P,e): print(p[0],q.round(1))
    json.dump(c.tolist(),open(sys.argv[1]+'/u8cam.json','w'))

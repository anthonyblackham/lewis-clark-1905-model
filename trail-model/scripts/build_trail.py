"""Trail pier set: deck, piles, stairs, and every building as a plain volume with its shared walls.
Plan = plan.py (Sanborn). Heights = H below: 'photo' read with the solved cameras (measure.py / fitted_dims.json), else storeys as
printed x the storey heights measured on the photographed ones. x = u, y = Sanborn elevation, z = v, feet."""
import json,math,sys
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union,split
from shapely import set_precision
H0=Path(__file__).resolve().parents[1];sys.path[:0]=[str(H0/'scripts'),str(H0.parent/'building-kit')]
import plan as P, frame as F
import kit,fronts_east,fronts_west,fronts_east2,fronts_west2,chutes,lakerow
from mesh import Mesh,write_glb
rd=P.rd;d=json.loads((H0/'data/fitted_dims.json').read_text())
MATS={'canvas':([.80,.76,.66,1],.95),'photo':([.86,.82,.73,1],.95),'storey':([.72,.62,.47,1],.95),'guess':([.55,.56,.58,1],.95),'party':([.72,.27,.18,1],.95),'inner':([.80,.72,.60,1],.95),
 'roof':([.44,.41,.37,1],.95),'dome':([.36,.24,.19,1],.8),'deck':([.62,.52,.39,1],.95),'pile':([.33,.27,.21,1],1.),'skirt':([.80,.77,.70,1],.95),'rail':([.88,.86,.80,1],.9),
 'stucco':([.85,.80,.69,1],.95),'stucco2':([.93,.89,.80,1],.9),'siding':([.88,.85,.77,1],.95),'trim':([.95,.93,.87,1],.85),'glass':([.17,.21,.24,1],.25),'dark':([.07,.06,.06,1],1.),'shade':([.33,.29,.25,1],1.),'ebony':([.10,.085,.08,1],.7),
 'gold':([.86,.70,.36,1],.6),'red':([.55,.14,.11,1],.9),'blue':([.13,.17,.33,1],.9),'band':([.46,.33,.24,1],.95),'wood':([.42,.31,.22,1],.95),'floor':([.55,.45,.33,1],.95),'awnA':([.93,.90,.82,1],1.),'awnB':([.42,.30,.25,1],1.),'awnA_day':([.93,.90,.82,1],1.),'awnB_day':([.42,.30,.25,1],1.),'bulb':([1.,.96,.82,1],.4),
 'mural':([.30,.27,.27,1],1.),'jungle':([.15,.19,.12,1],1.),'sand':([.69,.60,.45,1],1.),'dome2':([.62,.50,.40,1],.8),
 'rock':([.72,.67,.57,1],1.),'rock2':([.44,.40,.34,1],1.),'rock3':([.60,.55,.46,1],1.),'rock4':([.63,.58,.49,1],1.),'log':([.52,.41,.29,1],1.),'leaf':([.17,.25,.14,1],1.),'ablaq':([.66,.42,.32,1],.95),'sky':([.62,.70,.72,1],1.),'board':([.40,.35,.29,1],1.),'roofs':([.46,.36,.29,1],1.),'roofc':([.91,.88,.80,1],1.),
 'grotb':([.45,.55,.66,1],.95),'brick':([.50,.33,.26,1],1.),'lead':([.50,.52,.51,1],.7),'rockw':([.90,.87,.80,1],1.),'rockw2':([.83,.80,.73,1],1.),
 'context':([.70,.66,.58,1],1.),'ground':([.42,.45,.32,1],1.),'water':([.33,.42,.45,1],.35)}
WATER=18.;LOW=round(d['LOW'],1);BED=11.
def D(u): return float(np.interp(u,[20,150,330],[30,32,35]))       # 30 bridge end (Sanborn; 30.1 photo), 32 at the Diving Elk (photo), 35 shore (Sanborn)
ST={'1':13.,'1=1 1/2':18.,'1 1/2':18.,'2':24.,'1=2':24.,'1=2 1/2':29.,'2=2 1/2':29.,'3':35.,'1=3':35.}
g=lambda k,n=1: round(d[k],1)
DETAIL={55:'siding',56:'stucco',57:'stucco',58:'stucco',72:'siding',73:'stucco',74:'siding',60:'stucco',61:'stucco2',62:'stucco2',63:'board',64:'board',75:'stucco2',78:'rock3',79:'stucco',113:'stucco',67:'stucco',68:'stucco',69:'stucco',70:'stucco2',71:'stucco',171:'siding'}      # bridge end: fronts_east.py, fronts_west.py
H={ # measured tops
'bis_ver':45.15,'bis_mon':57.6,'bis_kit':g('KT'),'par_back':g('PES'),'par_house':67.5,'par_main':59.5,'par_rms':61,'paix':g('PF'),'jab_front':66.9,'jab_arena':g('XE'),'jab_ring':g('RE'),'cai_gate':30.05,'cai_rest':51.3,'cai_shops_n':51.3,'cai_shops_s':52.5,'cai_off':54.,'cai_baz':55.,'cai_wing_n':51.6,'cai_wing_s':51.6,'dawn':44.7,'cai_thea':g('CTE'),'casc':52,
'elk_front':32.6,'elk':60,'niag':58.6,'haus_ver':g('HE'),'haus':g('HE'),'swing':62.6,'candy':50.5,'sib_twr_n':66.8,'sib_twr_s':66.8,'sib_front':62.2,'sib_hall':0,'jap_rest':0,'jap_3':65,'jap_thea':g('TE'),'jap_baz':0,'jap_vb1':40.5,'jap_vb2':40.5,
'jap_bal':51.9,'cas':41.2,'cas_up':g('CU'),'inc':41.8,'inc_porch':41.4,'maze':45,'maze_2':57.5,'ven_ent':64,'beef':48.9,'sun':56.6,'sun_st':g('MSE'),'mirth':53.2,'mir_s':48.2,'galv_front':71.7,'galv':62,'galv_sc':g('GSE'),'galv_s':49.4,'klon':0,'tozier':48.}
GUESS={'plant','tele','shoot','harem'}
GABLE={'sib_hall':(d['SPU'],g('SP'),g('SEN'),g('SES')),'klon':(269.,84.8,71.,71.),'jap_rest':(None,68.4,53.,53.),'jap_baz':(-206.5,67.,54.8,49.5)}
BREAKS={'klon':[(237.4,81.4),(300.4,81.4)]}                     # gambrel
NOROOF={'inc','beef','tozier'}                                              # drawn by fronts_west2
CHILD={'bis_mon','par_rms','jab_ring','dawn_2a','dawn_2b','cas_up','cas_box'}
SKIP={'jap_br','jap_tea','cas_box','cai_wing_n','cai_wing_s'}
OVERWATER=set()
def clean(q): return set_precision(q.buffer(0),.02)
for c in P.CELLS:                                                  # Siberia's towers are 9.8 ft wide on the photo, not the sheet's 11-12
    if c[0].startswith('sib_') and c[0]!='sib_hall':
        for q in c[4]: q[0]=-299.4 if abs(q[0]+301.6)<.5 else -331. if abs(q[0]+329.6)<.5 else q[0]
RAW={c[0]:Polygon(c[4]) for c in P.CELLS};INFO={c[0]:c for c in P.CELLS};GEO={};used=Polygon()
for k in sorted(RAW,key=lambda k:(k not in CHILD,)):              # raised parts first, their parents get what is left
    if k in SKIP: continue
    q=clean(RAW[k]).difference(used); q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda a:a.area); GEO[k]=clean(q); used=unary_union([used,GEO[k].buffer(.06,join_style=2)]) if 0 else unary_union([used,GEO[k]])
GEO['tozier']=clean(box(lakerow.TOZ[0],lakerow.TOZ[2],lakerow.TOZ[1],lakerow.TOZ[3]).difference(GEO['harem']))      # see lakerow.tozier
GEO['niag']=clean(GEO['niag'].intersection(box(-999,-999,999,-69.)))      # the wall stands 3 ft behind the Sanborn line in two photos
def base(k): return 17. if k in OVERWATER else D(GEO[k].centroid.x)
def top(k,u,v):
    if k in GABLE:
        r,yr,a,b=GABLE[k];x0,_,x1,_=GEO[k].bounds;r=(x0+x1)/2 if r is None else r
        if k in BREAKS: q=sorted([(x0,a),(r,yr),(x1,b)]+BREAKS[k]);return float(np.interp(u,[e[0] for e in q],[e[1] for e in q]))
        return a+(yr-a)*(u-x0)/(r-x0) if u<=r else b+(yr-b)*(x1-u)/(x1-r)
    if k in H: return H[k]
    return base(k)+ST[INFO[k][3]]
WEST2={'jap_baz','jap_rest','jap_vb1','jap_vb2','cas','inc','inc_porch','maze','ven_ent','beef','sun','mirth','mir_s','galv_front','galv_s','klon'}
def cut(k,mu,mv):
    """outer walls the fronts draw themselves"""
    if k in('swan','casc','balt','dawn') and mv>-62.2: return True
    if k=='jap_baz' and mu>-188.2 and mv<9: return True
    if k in WEST2 and (mv<1.1 or k in('beef','ven_ent') or (k=='cas' and mv<8.7) or (k in('inc','inc_porch') and mv<7.9) or (k=='klon' and mu>319)): return True
    return k in('bis_ver','haus_ver','swing','candy','paix','jab_front','par_main','sib_front') and (k in('bis_ver','haus_ver') or (k in('swing','candy','sib_front') and mv<1) or (k in('paix','jab_front') and mv>-62.5) or (k=='par_main' and mv>-69))
def src(k): return DETAIL[INFO[k][1]] if INFO[k][1] in DETAIL else 'guess' if k in GUESS else 'photo' if k in H else 'storey'
def ridges(k):
    _,z0,_,z1=GEO[k].bounds;return [ridge(k)]+[LineString([(u,z0-1),(u,z1+1)]) for u,_ in BREAKS.get(k,[])]
def parts(k):
    q=[GEO[k]]
    for l in ridges(k): q=[b for a in q for b in split(a,l).geoms]
    return q
def ridge(k):
    r=GABLE[k][0];x0,z0,x1,z1=GEO[k].bounds;r=(x0+x1)/2 if r is None else r;return LineString([(r,z0-1),(r,z1+1)])
def simple(q):
    """polygons without holes"""
    q=clean(q);out=[]
    for a in (q.geoms if hasattr(q,'geoms') else [q]):
        if a.geom_type!='Polygon' or a.area<.3: continue
        if a.interiors:
            c=a.interiors[0].centroid;x0,z0,x1,z1=a.bounds
            for b in split(a,LineString([(c.x,z0-1),(c.x,z1+1)])).geoms: out+=simple(b)
        else: out.append(a)
    return out
def face(m,mat,q,y,up=True,both=False):
    for a in simple(q):
        p=list(a.exterior.coords)[:-1]
        if a.exterior.is_ccw==up: p=p[::-1]               # x right, z down: CCW in (x, z) looks down
        m.poly(mat,[(u,y(u,v),v) for u,v in p],two_sided=both)
def wall(m,mat,a,b,ya0,yb0,ya1,yb1):
    if max(ya1-ya0,yb1-yb0)<.05: return
    if min(ya1-ya0,yb1-yb0)<.02:                          # a triangle
        p=[(a[0],ya0,a[1]),(b[0],yb0,b[1]),(b[0],yb1,b[1])] if yb1-yb0>ya1-ya0 else [(a[0],ya0,a[1]),(b[0],yb0,b[1]),(a[0],ya1,a[1])]
    else: p=[(a[0],ya0,a[1]),(b[0],yb0,b[1]),(b[0],yb1,b[1]),(a[0],ya1,a[1])]
    m.poly(mat,p,two_sided=True)
STATS={}
def volumes(m):
    keys=list(GEO);lines=[GEO[k].boundary for k in keys]+[l.intersection(GEO[k]) for k in GABLE for l in ridges(k)];net=unary_union(lines)
    from shapely.strtree import STRtree
    T=STRtree([GEO[k] for k in keys]);at=lambda u,v:next((keys[i] for i in T.query(Point(u,v)) if GEO[keys[i]].contains(Point(u,v))),None)
    Ls=0;share={}
    for ln in net.geoms:
        cs=list(ln.coords)
        for a,b in zip(cs[:-1],cs[1:]):
            L=math.hypot(b[0]-a[0],b[1]-a[1])
            if L<.3: continue
            n=(-(b[1]-a[1])/L*.12,(b[0]-a[0])/L*.12);mu,mv=(a[0]+b[0])/2,(a[1]+b[1])/2;s=[at(mu+n[0],mv+n[1]),at(mu-n[0],mv-n[1])]
            if s[0]==s[1]: continue
            ks=[k for k in s if k];t=lambda k,q:top(k,*q)
            if len(ks)==1 and cut(ks[0],mu,mv): continue
            if len(ks)==1: k=ks[0];wall(m,src(k),a,b,base(k),base(k),t(k,a),t(k,b));continue
            lo,hi=sorted(ks,key=lambda k:t(k,(mu,mv)));A,B=min(t(lo,a),t(hi,a)),min(t(lo,b),t(hi,b));same=INFO[lo][1]==INFO[hi][1]
            if not same: Ls+=L;q=tuple(sorted((INFO[lo][1],INFO[hi][1])));share[q]=share.get(q,0)+L
            if not same:
                w=(n[0]*4,n[1]*4);p,q=[(e[0]+w[0],e[1]+w[1]) for e in(a,b)],[(e[0]-w[0],e[1]-w[1]) for e in(a,b)];z=-.08      # about 1 ft thick, so it shows with the roofs off
                for r in(p,q): wall(m,'party',*r,base(lo),base(lo),A+z,B+z)
                m.poly('party',[(p[0][0],A+z,p[0][1]),(p[1][0],B+z,p[1][1]),(q[1][0],B+z,q[1][1]),(q[0][0],A+z,q[0][1])],two_sided=True)
            elif hi not in CHILD and set(ks)!={'inc','inc_porch'}: wall(m,'inner',a,b,base(lo),base(lo),A,B)
            wall(m,src(hi),a,b,A,B,max(A,t(hi,a)),max(B,t(hi,b)))
    for k in keys:
        q=GEO[k]
        for part in (parts(k) if k in GABLE else [] if k in NOROOF else [q]): face(m,'roof',part,lambda u,v,k=k:top(k,u,v))
    STATS['shared_ft']=round(Ls);STATS['shared']={f'{a}/{b}':round(x) for (a,b),x in sorted(share.items()) if x>3}
def lathe(m,mat,c,prof,n=16):
    for (r0,y0),(r1,y1) in zip(prof[:-1],prof[1:]):
        for i in range(n):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;q=[(c[0]+r*math.cos(t),y,c[1]+r*math.sin(t)) for r,y,t in((r0,y0,a),(r1,y1,a),(r1,y1,b),(r0,y0,b))]
            if r1<.01: q=[q[0],q[1],q[3]]
            m.poly(mat,q,two_sided=True)
def stairs(m,mat,u0,u1,v0,v1,y0,y1,rise=.62):
    n=max(2,round(abs(y0-y1)/rise))
    for i in range(n): a,b=v0+(v1-v0)*i/n,v0+(v1-v0)*(i+1)/n;y=y0+(y1-y0)*(i+1)/n;m.box(mat,u0,u1,y-.35,y,a,b)
R=lambda *a:Polygon(P.R(*a));PP=lambda *p:Polygon(P.P(*p))
YARDS=[R(-456,330,-64,2),R(-456,-350,-203.5,-58),R(-303,-250,-137.5,-58),R(-174,-120,-107,-58),PP((-142,-215),(-60,-215),(12.5,-217),(9.5,-62),(-145,-62)),PP((79.5,-62),(80,-176),(154,-176),(152,-166),(213.5,-166),(213.5,-62)),
 R(262,277,-251,-168),R(-352,-340,4,50.5),R(-260,-186,2,157),R(-127,-25,1,48),R(-26,0,1,48),PP((-19,47),(-9,141),(-6,155),(10,155),(-2,58),(3,47)),R(143,158,-1,99),R(204,219,-2,150),R(-456,-380,5,151)]
TEA=unary_union([Polygon(INFO[k][4]) for k in('jap_br','jap_tea')])
CROSS=PP((-489,-203),(-456,-203),(-456,151),(-489,151));ARM=PP((-489,-235),(-456,-235),(-457,-302),(-383,-374),(3,-374),(3,-406),(-397,-406),(-489,-316))
CAIRO_LOW=PP((-57,-225),(-3,-225),(3,-374),(-50,-374))
def is_open(u,v): return (v<-61.5 and -360<u<14 and not(u<-347 and v<-161)) or (v>49 and -26<u<12)
def ground():
    a=np.loadtxt(H0/'data/ground_10ft.xyz');xs=np.unique(a[:,0]);ys=np.unique(a[:,1]);Z=np.full((len(ys),len(xs)),np.nan);Z[np.searchsorted(ys,a[:,1]),np.searchsorted(xs,a[:,0])]=a[:,2]
    from scipy.interpolate import RegularGridInterpolator as RG;return RG((ys,xs),Z,bounds_error=False,fill_value=None)
G=ground();gz=lambda u,v:float(G((F.to_world(u,v)[1],F.to_world(u,v)[0])))
def pier(m):
    body=unary_union([q.buffer(.4,join_style=2) for q in [GEO[k] for k in GEO if k not in OVERWATER]+YARDS]).buffer(1.2,join_style=2).buffer(-1.6,join_style=2);body=max(body.geoms,key=lambda a:a.area) if hasattr(body,'geoms') else body
    STATS['deck_sqft']=round(body.area);STATS['deck_len_ft']=round(body.bounds[2]-body.bounds[0]);y=lambda u,v:D(u)
    for a,b in((-600,20),(20,150),(150,330),(330,400)): face(m,'deck',body.intersection(box(a,-600,b,400)),lambda u,v:D(u)-.02,both=True)
    face(m,'pile',body,lambda u,v:D(u)-1.,up=False) if 0 else None
    for ring in [body.exterior,*body.interiors]:
        cs=list(ring.coords);carry=0
        for a,b in zip(cs[:-1],cs[1:]):
            L=math.hypot(b[0]-a[0],b[1]-a[1]);u,v=(a[0]+b[0])/2,(a[1]+b[1])/2
            if L<.2: continue
            if is_open(u,v):
                wall(m,'pile',a,b,D(a[0])-1.3,D(b[0])-1.3,D(a[0]),D(b[0]));n=max(1,round(L/10));w=[(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n) for i in range(n+1)]
                for i,q in enumerate(w): m.cyl('pile',(q[0],D(q[0])-1.2,q[1]),(q[0],min(BED+3,gz(*q))-1,q[1]),.55,seg=6,cap=None)
                for i in range(0,n,3):
                    p,q=w[i],w[i+1]
                    if L>9: m.cyl('pile',(p[0],D(p[0])-2,p[1]),(q[0],WATER,q[1]),.22,seg=4,cap=None);m.cyl('pile',(q[0],D(q[0])-2,q[1]),(p[0],WATER,p[1]),.22,seg=4,cap=None)
            else: wall(m,'skirt',a,b,min(gz(*a),18)-2,min(gz(*b),18)-2,D(a[0]),D(b[0]))
    x0,z0,x1,z1=body.bounds;inner=body.buffer(-2);n=0
    for u in np.arange(x0+5,x1,12.):
        for v in np.arange(z0+5,z1,12.):
            if inner.contains(Point(u,v)): m.cyl('pile',(u,D(u)-1,v),(u,gz(u,v)-1,v),.5,seg=5,cap=None);n+=1
    STATS['piles_drawn']=n
    face(m,'deck',TEA,lambda u,v:27.2,both=True);c=list(TEA.exterior.coords)
    for a,b in zip(c[:-1],c[1:]): wall(m,'rail',a,b,29.9,29.9,30.2,30.2);wall(m,'rail',a,b,28.4,28.4,28.6,28.6);[m.cyl('rail',(a[0]+(b[0]-a[0])*t,27.2,a[1]+(b[1]-a[1])*t),(a[0]+(b[0]-a[0])*t,30.2,a[1]+(b[1]-a[1])*t),.15,seg=4,cap=None) for t in np.linspace(0,1,5)[:-1]]
    for u in np.linspace(-216,-196,3):
        for v in(178,190,201): q=rd(u,v);m.cyl('pile',(q[0],27.1,q[1]),(q[0],BED,q[1]),.45,seg=6,cap=None)
    for q,yy in((CROSS,30.),(ARM,LOW),(CAIRO_LOW,LOW)):
        mt='deck' if q is CAIRO_LOW else 'context';face(m,mt,q.difference(body),lambda u,v:yy-.03,both=True);b=q.bounds
        for u in np.arange(b[0]+4,b[2],12.):
            for v in np.arange(b[1]+4,b[3],12.):
                if q.contains(Point(u,v)) and not body.contains(Point(u,v)): m.cyl('pile',(u,yy-1,v),(u,BED,v),.45,seg=5,cap=None)
        c=list(q.exterior.coords);[wall(m,'pile',a,e,yy-1.2,yy-1.2,yy-.03,yy-.03) for a,e in zip(c[:-1],c[1:])]
    s=lambda u0,u1,v0,v1,*r:stairs(m,*r[:1],*(rd(u0,v0)[0],rd(u1,v0)[0]),rd((u0+u1)/2,v0)[1],rd((u0+u1)/2,v1)[1],*r[1:])
    s(-489,-456,-203,-235,'context',30,LOW);s(-57,-46,-215,-225,'deck',30,LOW);s(-19,-7,-216.5,-225,'deck',30,LOW);s(-46,-19,-216,-225,'deck',30,LOW)
    s(-165,-139,105,111.5,'deck',30,19.5,.9);s(55,73,-146,-152,'deck',D(64),20,1.2)
def context(m):
    us,vs=np.arange(-560,441,20.),np.arange(-570,371,20.);Z=np.array([[gz(u,v) for u in us] for v in vs])
    for j in range(len(vs)-1):
        for i in range(len(us)-1):
            if max(Z[j,i],Z[j,i+1],Z[j+1,i],Z[j+1,i+1])<17: continue
            a,b,c,e=[(us[x],Z[y,x],vs[y]) for y,x in((j,i),(j+1,i),(j+1,i+1),(j,i+1))];
            cell=box(us[i],vs[j],us[i+1],vs[j+1])
            if not cell.intersects(lakerow.ENC): m.poly('ground',[a,b,c]);m.poly('ground',[a,c,e]);continue
            for t in([a,b,c],[a,c,e]):                                # Venice has its own level ground
                q=Polygon([(x[0],x[2]) for x in t]).difference(lakerow.ENC);M=np.linalg.solve([[x[0],x[2],1] for x in t],[x[1] for x in t])
                face(m,'ground',q,lambda u,v,M=M:float(M@[u,v,1]))
    m.poly('water',[(-560,WATER,-570),(-560,WATER,370),(440,WATER,370),(440,WATER,-570)])
def labels():
    o={}
    for k,q in GEO.items(): o.setdefault((INFO[k][1],INFO[k][2].split(',')[0]),[]).append(k)
    r=[];seen={}
    for (gp,n),ks in o.items(): seen.setdefault(gp,[]).append((n,ks))
    for gp,a in seen.items():
        ks=[k for _,x in a for k in x];big=max(ks,key=lambda k:GEO[k].area);n=max(a,key=lambda x:sum(GEO[k].area for k in x[1]))[0];c=GEO[big].representative_point();r.append({'gp':gp,'name':n,'p':[round(c.x*.3048,2),round((max(top(k,GEO[k].centroid.x,0) for k in ks)+6)*.3048,2),round(c.y*.3048,2)],'src':src(big)})
    r+=[{'gp':g,'name':n,'p':[round(x*.3048,2) for x in p],'src':'photo'} for g,n,p in((66,'Carnival of Venice',(150,92,300)),(0,'Blue Grotto',(300,76,-346)),(0,'Pumping Station',(312,62,-390)),(158,'Roofing Exhibit',(295,60,-451)))]
    r.append({'gp':54,'name':'Shooting the Chutes','p':[round(97*.3048,2),round(114*.3048,2),round(-301*.3048,2)],'src':'photo'})
    return r
FAIR=(sys.argv+[''])[1]
def fair(m):
    """--fair: the copy the fair viewer draws (its terrain, lake and Esplanade replace this page's) and where it goes."""
    for k in('context','ground'): m.parts[k]=([],[],[])
    m.mats['canal']=m.mats['water'];m.parts['canal']=m.parts.pop('water');m.parts['water']=([],[],[])
    w=lambda q:[[round(x,2) for x in F.to_world(*p)] for p in list(q.exterior.coords)[:-1]]
    st=[F.to_world(0,0),F.to_world(100,0)];low=lambda q,y,fe:{'ring':w(q),'axis':[[round(x,2) for x in p] for p in st],'profile':[[0,y],[1,y]],'feather_ft':fe,'lower_only':True}
    pl={'crs':'EPSG:2913 (NAD83(HARN) / Oregon North, ft)','origin_e':F.O[0],'origin_n':F.O[1],'origin_note':"GLB origin = u 0, v 0 (the roast beef stand's NE corner), y 0 = the city datum's zero",
        'rotation_ccw_deg':round(90-168.73,2),'glb_axes':'GLB +X = u (south along the street), +Y up, +Z = v (west). Metres.','grade_ft':0.0,
        'grade_note':'heights in the GLB are elevations (Sanborn / city datum: lake 18, Trail deck 30 to 35)','plan_source':'Sanborn June 1905 sheets 1 and 2 (scripts/plan.py)','grade_order':3,
        # Venice has its own level court and canal: the hillside is only ever lowered under them
        'profile_polygons_2913':[low(lakerow.ENC.buffer(-1),21.4,4.),low(lakerow.CANAL.buffer(8,join_style=2).intersection(lakerow.ENC.buffer(-6)),18.6,4.),
            # the way in from the grounds: the 1902 survey lies 4 to 9 ft under the deck's south end (35); filled to meet it, assumed
            {**low(box(331,-62,344,2),33.6,40.),'lower_only':False}]}
    json.dump(pl,open(H0/'out/placement.json','w'),indent=1)
if __name__=='__main__':
    m=Mesh(MATS);pier(m);volumes(m);fronts_west.HALLW=GEO['sib_hall'].bounds[3];fronts_east.build(m);fronts_west.build(m);fronts_east2.build(m,H);fronts_west2.build(m,next(t[3] for t in P.TURRETS if t[0]=='cas_t'));chutes.build(m);lakerow.build(m,gz);FAIR=='--fair' or context(m);FAIR=='--fair' and fair(m);r=write_glb(m,H0/('out/trail_fair.glb' if FAIR=='--fair' else 'out/trail.glb'),0,'TrailPier1905','trail-model/build_trail.py');print(r,STATS)
    if FAIR=='--fair': sys.exit()
    json.dump(labels(),open(H0/'viewer/labels.json','w'),indent=0);json.dump(STATS,open(H0/'out/stats.json','w'),indent=1)
    from collections import Counter;print(Counter(src(k) for k in GEO)); print({k:(round(base(k),1),round(top(k,GEO[k].centroid.x,0),1),src(k)) for k in GEO if src(k)!='photo'})

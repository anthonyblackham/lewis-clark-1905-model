"""Stage 5, the row by the lake: Bolossy Kiralfy's Carnival of Venice (66) and the Blue Grotto with its neighbours.
Plan = Sanborn sheet 2 (canal, seats, back rooms, walls). Heights and set pieces = photos venice, ven2, gond (data/points_venice.py), hill and
far for the outside, tower + Reid's panorama for the Grotto. 'by eye' where noted. u, y, v feet."""
import math,random
import numpy as np
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from kit import *
from fronts_east2 import Line,R4,paint,beam,parch
Q,W=22.9,19.7                                                       # quay and canal water, solved from the photos
ENC=Polygon([(-8,155),(318,151),(298,326),(219,327),(208,333),(150,334),(138,328),(-8,328)])
TOZ=(228.,332.,-320.6,-277.)                                          # Sanborn, but the side by the Grotto 7 ft farther out: roof edge on photo auto
CANAL=Polygon([(34,232),(75,210),(109,203),(111,207.6),(237,207),(240,201.6),(290,218.4),(283.4,268),(238,254),(188.6,254.4),(188,247),(153,247.4),(153,255.4),(97,256),(95.8,274),(93,310),(86,313),(58,313),(58,291),(81,291),(82,274),(84,258.4),(35,274.4)])
SEATS=Polygon([(29,180),(50,171),(287,171),(312,171),(311,206),(290,213),(240,199),(110,200),(75,206),(32,226)])
SY=lambda v: 25+.36*(203-v)                                           # rake: from the hill, and from where the ven2 camera sat, +-3 ft
def flatpoly(m,mat,g,y):
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        p=list(t.exterior.coords)[:3];p=p if t.exterior.is_ccw is False else p[::-1];m.poly(mat,[(u,y,v) for u,v in p],two_sided=True)
def fence(m,mat,pts,y0,y1,t=.5):
    for a,b in zip(pts[:-1],pts[1:]):
        w=Line(m,a,b);w.box(mat,0,w.L,y0,y1,-t,0)
def braces(w,s0,s1,y0,y1,o=-1.):
    """backs of the scenery: posts and struts (seen from Willamette Heights)"""
    n=max(1,round((s1-s0)/9))
    for i in range(n+1): s=s0+(s1-s0)*i/n;beam(w.m,'board',w.P(s,y0,o),w.P(s,y1,o),.28);beam(w.m,'board',w.P(s,y0+(y1-y0)*.7,o),w.P(s,y0,o-7),.25)
    for y in np.linspace(y0+4,y1-.6,max(2,round((y1-y0)/9))): beam(w.m,'board',w.P(s0,y,o),w.P(s1,y,o),.25)
def statue(m,c,y0,h,mat='trim'):
    lathe(m,mat,c,[(h*.2,y0),(h*.2,y0+h*.14),(h*.1,y0+h*.16),(h*.17,y0+h*.4),(h*.12,y0+h*.62),(h*.19,y0+h*.76),(h*.06,y0+h*.86),(h*.085,y0+h*.92),(0,y0+h)],7)
def ground(m):
    flatpoly(m,'sand',ENC.difference(CANAL),Q-.03);flatpoly(m,'water',CANAL,W)
    c=list(CANAL.exterior.coords)
    for a,b in zip(c[:-1],c[1:]):                                     # quay faces, painted as stone courses, light coping
        for y0,y1,mt in((W-1,Q-.5,'stucco'),(Q-.5,Q,'trim')): m.poly(mt,[(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1])],two_sided=True)
        m.poly('shade',[(a[0],W+1.5,a[1]),(b[0],W+1.5,b[1]),(b[0],W+1.62,b[1]),(a[0],W+1.62,a[1])],two_sided=True) if 0 else None
    cop=CANAL.buffer(1.3,join_style=2).difference(CANAL);flatpoly(m,'trim',cop.intersection(ENC),Q)
def seats(m):
    d=2.6;v=171.
    while v<224:
        g=SEATS.intersection(box(-50,v,400,v+d));y=max(SY(v+d/2),Q+.3)
        for a in (g.geoms if hasattr(g,'geoms') else [g]):
            if a.geom_type!='Polygon' or a.area<3: continue
            flatpoly(m,'floor',a,y);c=list(a.exterior.coords)
            for p,q in zip(c[:-1],c[1:]): m.poly('board',[(p[0],Q-.5,p[1]),(q[0],Q-.5,q[1]),(q[0],y,q[1]),(p[0],y,p[1])],two_sided=True)
            x0,_,x1,_=a.bounds;n=max(1,round((x1-x0)/38))
            for i in range(n):
                s,t=x0+(x1-x0)*i/n+1.7,x0+(x1-x0)*(i+1)/n-1.7;b=a.intersection(box(s,v+.3,t,v+1.3))
                if b.area>2: s,_,t,_=b.bounds;m.box('wood',s,t,y+1.25,y+1.42,v+.3,v+1.3);[m.box('board',e-.12,e+.12,y,y+1.25,v+.6,v+1.) for e in np.linspace(s+1,t-1,4)]
        v+=d
    # canvas "partly over" the seats: ridge, eaves and front pole from the hill, its two ends from Willamette Heights
    F,B=150.,113.;n=3;prof=[(154,35.5),(163,40.),(171,45.),(179,53.),(188,45.5),(196,40.5),(205,36.)];sk=lambda u:(F-u)/(F-B)*6.
    for i in range(n):
        a,b=F+(B-F)*i/n,F+(B-F)*(i+1)/n
        for (v0,y0),(v1,y1) in zip(prof[:-1],prof[1:]): m.poly('roofc',[(a,y0,v0+sk(a)),(b,y0,v0+sk(b)),(b,y1,v1+sk(b)),(a,y1,v1+sk(a))],two_sided=True)
    for u in np.linspace(F,B,n+1): m.cyl('wood',(u,SY(179),179+sk(u)),(u,53.1,179+sk(u)),.3,seg=6,cap=None);[m.cyl('wood',(u,24,v+sk(u)),(u,y,v+sk(u)),.18,seg=4,cap=None) for v,y in(prof[0],prof[-1])]
def diamonds(w,L,y0,y1,holes,p=3.0,mat='trim',o=.1):
    """the painted lozenge pattern of the Doge's Palace"""
    g=box(0,y0,L,y1)
    for h in holes: g=g.difference(h.buffer(.25))
    H=y1-y0
    for k in range(int(-H*.8/p)-1,int(L/p)+2):
        for sg in(1,-1):
            x=k*p if sg>0 else k*p+H*.8;q=LineString([(x,y0),(x+sg*H*.8,y1)]).buffer(.13,cap_style=2).intersection(g);paint(w,mat,q,o)
def palace(m):
    w=Line(m,(146.7,280.),(90.6,280.));u0=146.7;S=lambda u:u0-u;L=w.L;T=64.8
    low=[142.5,136.8,131.4,125.7,120.3,114.9,109.7,104.4,99.3,94.1];up=[142.5,139.5,136.8,134.,131.2,128.5,125.8,123.,120.3,117.6,115.,112.4,109.9,107.2,104.6,102.,99.3,96.7,94.1,91.7]
    w.solid('stucco',[(0,Q),(L,Q),(L,T),(0,T)],-.6,0);braces(w,2,L-2,Q,T,-.9)
    w.face('shade',R4(.4,L-.4,Q,30.4),.04)                               # ground arcade: dark painted voids, light piers
    for u in low: paint(w,'shade',parch(S(u),2.3,30.3,30.4,3.1),.05);c=S(u);[w.solid('trim',[(c-2.5+a,y),(c-2.2+a,y),(c-2.2+b,z),(c-2.5+b,z)],.05,.2) for a,b,y,z in((0,.35,30.4,31.9),(.35,1.2,31.9,33),(1.2,2.35,33,33.8))];[w.solid('trim',[(c+2.5-a,y),(c+2.2-a,y),(c+2.2-b,z),(c+2.5-b,z)],.05,.2) for a,b,y,z in((0,.35,30.4,31.9),(.35,1.2,31.9,33),(1.2,2.35,33,33.8))]
    for u in [(a+b)/2 for a,b in zip(low[:-1],low[1:])]+[145.6,91.6]: w.box('stucco2',S(u)-.45,S(u)+.45,Q,29.6,0,.35);w.box('trim',S(u)-.75,S(u)+.75,29.6,30.4,0,.5)
    w.box('stucco2',0,L,34.,35.,0,.9);[w.box('band',x-.25,x+.25,34.3,34.8,.9,.94) for x in np.arange(.8,L,1.1)]
    w.face('shade',R4(0,L,35,43.2),.04);w.face('band',R4(0,L,43.2,46.6),.05);w.box('trim',0,L,46.6,47.1,0,.5)
    for u in up:
        c=S(u);w.box('trim',c-.22,c+.22,35,42.3,.3,.75);w.box('trim',c-.5,c+.5,42.2,42.8,.2,.85);ring(w,'stucco2',c,.95,44.8,.05,.2,.25,n=12,a1=360)
        for dx,dy in((.35,0),(-.35,0),(0,.35),(0,-.35)): w.face('shade',R4(c+dx-.24,c+dx+.24,44.8+dy-.24,44.8+dy+.24),.1)
    rail(w,0,L,35,36.8,.75,gap=.9)
    hs=[arch(S((a+b)/2),(a-b)/2,50.6,59.3-(a-b)/2,n=8) for a,b in((140.2,136.8),(133.5,129.9),(126.6,123.1),(105.7,101.6),(98.1,94.4))];ce=arch(S(114.25),2.85,50.1,53.35,n=12);rd=[Point(S(u),61.).buffer(.75) for u in(142.4,134.7,128,121.1,108.4,99.3)]
    diamonds(w,L,47.1,T-.8,hs+[ce]+rd+[box(S(120.2),47.1,S(109),58.5)])
    for h in hs+[ce]:
        a,b,c,d_=h.bounds;paint(w,'shade',h.buffer(.25),.06);paint(w,'sky',h,.1);x=(a+c)/2;n=1 if h is not ce else 3
        for i in range(n): X=x+(i-(n-1)/2)*1.5;w.face('band',[(X-.7,b+.5),(X+.7,b+.5),(X+.35,b+4.4),(X-.35,b+4.4)],.12);paint(w,'mural',Point(X,b+5.).buffer(.45),.13)
    w.box('trim',S(118),S(110.5),48.3,49.9,0,1.5);w.box('band',S(117.6),S(110.9),48.6,49.6,1.5,1.55)     # the balcony
    for r in rd: paint(w,'band',r,.1);x,y=r.centroid.coords[0];ring(w,'trim',x,.6,y,.1,.2,.25,n=10,a1=360)
    w.box('trim',0,L,T-.7,T,-.6,.35)
    spk=lambda w,L: [w.solid('trim',[(x-.32,T),(x+.32,T),(x,T+(1.7 if i%2 else 1.2))],-.2,.05) for i,x in enumerate(np.arange(.5,L,1.15))]
    spk(w,L);x=S(114);w.box('stucco2',x-1.5,x+1.5,T,66.9,-.5,.4);w.solid('stucco2',[(x-1.1,66.9),(x+1.1,66.9),(x+.12,70.7),(x-.12,70.7)],-.3,.3)
    # south side: darker canvas, with real slots the sky shows through; it splays outward to the back
    s=Line(m,(152.3,300.7),(146.7,280.));L2=s.L;X=lambda x:L2-x;sl=[arch(X(x),.5,a,b-.5,n=6) for x,a,b in((2.1,50.6,59.4),(5.,50.7,59.6),(7.5,51,59.8),(14.4,51.5,60.2),(16.6,51.5,60.3),(18.6,51.7,60.6),(10.8,51.5,56.),(8.1,60.7,63.))]
    panel(s,'band',box(0,Q,L2,T),sl,thick=.5,back='stucco');s.box('trim',0,L2,T-.6,T,-.6,.3);spk(s,L2);s.box('stucco',0,L2,34,35,0,.7);s.box('stucco',0,L2,46.7,47.1,0,.3);s.face('shade',R4(0,L2,35,43),.04)
    for x in np.arange(1.2,L2,1.75): s.box('stucco',x-.16,x+.16,35,42.6,.1,.4);ring(s,'stucco',x,.6,44.8,.03,.12,.18,n=8,a1=360)
    for x in np.arange(2.4,L2,4.1): paint(s,'shade',parch(x,1.7,Q,30.4,2.7),.05)
    s.box('stucco',X(15),X(10.2),47.4,48.9,0,1.4);x=X(11.4);s.box('stucco2',x-1.2,x+1.2,T,69,-.4,.3);s.solid('stucco2',[(x-.8,69),(x+.8,69),(x,73.2)],-.2,.2)
    n=Line(m,(90.6,280.),(90.8,290.));n.solid('stucco',[(0,Q),(10,Q),(10,T),(0,T)],-.6,0);n.face('shade',R4(0,10,Q,34),.04);n.box('stucco2',0,10,34,35,0,.7);n.face('shade',R4(0,10,35,46.6),.04);diamonds(n,10,47.1,T-.8,[box(1.5,50.5,8.5,58)]);[n.box('trim',x-.2,x+.2,35,43,.1,.5) for x in(1,3,5,7,9)];paint(n,'sky',arch(5,2.2,50.6,56,n=10),.1);spk(n,10)
def marks(m):
    """St Mark's: two painted flats that meet at an angle, with framed domes behind"""
    a=Line(m,(190.,306.),(167.3,298.4));b=Line(m,(167.3,298.4),(152.3,300.7));K=a.L;T=57.6
    for w in(a,b): w.solid('stucco',[(0,Q),(w.L,Q),(w.L,T),(0,T)],-.6,0);braces(w,1,w.L-1,Q,T,-.9);w.box('trim',0,w.L,43.6,45.4,0,.6);w.box('shade',0,w.L,44.1,44.9,.6,.63);w.box('trim',0,w.L,T-.5,T,-.6,.3)
    def bay(w,c,r,y0,sp,rise,mat,wd=.5):
        paint(w,mat,arch(c,r,y0,sp,rise,n=12),.06);ring(w,'trim',c,r,sp,.05,.35,wd,rise,n=12)
    for c,r,sp in((20.,1.6,52.4),(14.4,3.1,53.4),(8.7,1.7,52.4),(4.,2.,52.2)): bay(a,K-c,r,46,sp,r,'sky');paint(a,'gold',arch(K-c,r*.7,46.5,sp-.5,r*.7,n=8),.1)
    for c,r in((19.8,1.3),(14.4,2.4),(8.2,1.6),(3.,2.)): bay(a,K-c,r,37.2,39.5,r*1.2,'gold')
    a.face('shade',R4(.5,K-.5,Q,36.2),.05);a.box('trim',0,K,36.2,36.8,0,.5)
    for x in np.linspace(.8,K-.8,9): a.box('stucco2',x-.35,x+.35,Q,36.2,0,.5)
    bay(b,8.5,5.2,52,53,5.,'band',.7);paint(b,'sky',arch(8.5,3.,52,53,3.,n=10),.12);b.face('shade',R4(3.2,13.8,45.4,52),.05);[b.box('trim',x-.25,x+.25,45.4,52,.1,.5) for x in np.linspace(3.6,13.4,7)]
    bay(b,8.4,4.6,29,36.8,5.6,'gold',.7);b.face('shade',R4(3.8,13.,Q,36.4),.1);b.face('band',R4(5.6,11.2,Q,28.6),.14);[b.box('stucco2',x-.35,x+.35,Q,36.8,0,.6) for x in(1.2,2.6,14.3)]
    for w,x in((a,.6),(a,K-11.3),(a,K-6.2),(b,.2),(b,14.6)): w.box('trim',x-.5,x+.5,T,60.2,-.4,.4);w.solid('trim',[(x-.5,60.2),(x+.5,60.2),(x,63.4)],-.3,.3)
    m.box('stucco',157,186,T-1,62.,304.5,313);m.box('roof',156.5,186.5,62,62.3,304,313.5)
    dome=lambda c,r,y0,y1,n=16:[(r,y0-2),(r*1.03,y0)]+[(r*math.cos(t)**.85+.05,y0+(y1-y0)*math.sin(t)) for t in np.linspace(.12,1.45,8)]
    for c,r,y1,cap,tip in(((178,309),5.9,74.2,75.6,78.4),((167,306),6.4,74.4,76.,80.)): lathe(m,'lead',c,dome(c,r,65.,y1),18);lathe(m,'trim',c,[(1.1,y1-.6),(1.1,cap-.6),(1.4,cap-.5),(.1,cap+.4),(.08,tip),(0,tip)],8)
    c=(148.8,306);lathe(m,'lead',c,dome(c,7.6,64.,74.6),18);lathe(m,'lead',c,[(1.5,74),(1.5,75.6),(3.,76),(4.4,77.8),(4.2,79.4),(2.6,81),(.6,81.8),(.1,82.2),(.08,84.7),(0,84.7)],14)
    c=(155.5,318);lathe(m,'lead',c,dome(c,5.,64.,77.),14);lathe(m,'lead',c,[(1.,76.5),(1.,78),(2.2,79.4),(1.4,81.6),(.1,82.6),(.08,86.8),(0,86.8)],10)
    for q,r in(((150,307),6),((155.5,318),4)): m.box('board',q[0]-r,q[0]+r,Q,62,q[1]-.2,q[1]+.2)
def library(m):
    """the Library of St Mark: painted flat; the photos stop at u 222, the south end (to u 247) repeats the same bay by eye"""
    w=Line(m,(247.,280.2),(203.6,280.2));L=w.L;S=lambda u:247.-u;P=5.25;cs=[209.+P*i for i in range(8) if 209+P*i<245]
    w.solid('stucco',[(0,Q),(L,Q),(L,48),(0,48)],-.6,0);braces(w,1,L-1,Q,48,-.9);r=Line(m,(203.6,280.2),(202.8,289.));r.solid('stucco2',[(0,Q),(r.L,Q),(r.L,51),(0,51)],-.6,0);r.box('trim',0,r.L,33.8,34.4,0,.5);r.box('band',.4,3.,45.5,49.5,0,.1);paint(r,'shade',arch(5,1.9,Q,30,n=8),.05);ring(r,'trim',6,1.3,38.5,0,.2,.3,n=14,a1=360)
    w.box('trim',0,L,47.2,48,-.6,1.2);rail(w,0,L,48,50.1,.7,gap=.55);w.box('trim',0,L,34.4,35.2,0,.9);rail(w,0,L,35.1,36.4,.75,gap=.6);w.box('trim',0,L,33.4,34,0,.5);w.box('stucco2',0,L,44.6,47.2,0,.25)
    for u in cs:
        c=S(u);paint(w,'sky',arch(c,1.75,36.4,41.3,n=12),.07);ring(w,'trim',c,1.75,41.3,.05,.4,.4,n=12);w.face('gold',[(c-.7,37),(c+.7,37),(c+.4,41),(c-.4,41)],.1)
        paint(w,'shade',arch(c,1.85,Q,30.,n=12),.07);ring(w,'trim',c,1.85,30,.05,.35,.4,n=12)
        pts=[(c-1.7+.34*i,46.4-1.*math.sin(math.pi*i/10)) for i in range(11)];[w.solid('trim',[p,q,(q[0],q[1]+.35),(p[0],p[1]+.35)],.25,.5) for p,q in zip(pts[:-1],pts[1:])]
    for u in [cs[0]-P/2]+[c+P/2 for c in cs]:
        c=S(u)
        if c<.6: continue
        for y0,y1 in((36.4,43.6),(Q,32.4)): w.box('trim',c-.38,c+.38,y0,y1,.2,.9);w.box('trim',c-.6,c+.6,y1,y1+.8,0,1.1);w.box('trim',c-.55,c+.55,y0,y0+.6,.1,1.05)
        w.box('trim',c-.6,c+.6,48,50.4,.2,1.3);statue(m,w.P(c,0,.7)[::2],50.4,4.1)
    # the distant arcaded building that closes the square
    b=Line(m,(212.,316.),(190.,306.));b.solid('stucco2',[(0,Q),(b.L,Q),(b.L,46.5),(0,46.5)],-.6,0);braces(b,1,b.L-1,Q,46.5,-.9);b.box('trim',0,b.L,34.8,35.4,0,.4);b.box('trim',0,b.L,45.8,46.5,0,.4)
    for x in np.arange(1.8,b.L-1,2.7): [paint(b,'shade',arch(x,.85,y0,y1,n=8),.06) for y0,y1 in((Q,28.5),(30.4,32.8),(37,42.5))]
def campanile(m):
    c=(220.,310.);h=6.4;y0=Q-1;sq=lambda a,b,r,mt:m.box(mt,c[0]-r,c[0]+r,a,b,c[1]-r,c[1]+r)
    sq(y0,72.2,h-.35,'brick');sq(Q,25.5,h+.3,'stucco')
    for k in(-1,-.5,0,.5,1):                                             # flat brick pilasters up the shaft
        for sg in(-1,1): x=k*(h-.55);m.box('band',c[0]+x-.55,c[0]+x+.55,25.5,70.6,c[1]+sg*(h-.35),c[1]+sg*h);m.box('band',c[0]+sg*(h-.35),c[0]+sg*h,25.5,70.6,c[1]+x-.55,c[1]+x+.55)
    sq(70.6,72.2,h,'band');sq(72.2,73.4,h+.8,'trim');sq(73.4,75.4,h+.2,'stucco2');fr=[(WEST(m,c[1]+h),c[0]),(EAST(m,c[1]-h),c[0]),(Wall(m,'x',c[0]-h,-1),c[1]),(Wall(m,'x',c[0]+h,1),c[1])]
    for w,s in fr: panel(w,'stucco2',rect(s-h,s+h,75.4,83.2),[arch(s+k*2.9,1.05,76.,79.2,n=10) for k in(-1.5,-.5,.5,1.5)],thick=.6,back='stucco');w.box('trim',s-h-.3,s+h+.3,79.9,80.2,0,.12) if 0 else None;paint(w,'gold',Point(s,87.2).buffer(1.4),.0)
    sq(75.3,75.5,h,'floor');sq(83.2,84.5,h+.9,'trim');sq(84.5,89.2,h-.1,'brick');sq(89.2,89.8,h+.5,'trim')
    lathe(m,'lead',c,[(h*1.36,89.8),(.35,101.6),(.12,101.8),(.1,103.1),(0,103.1)],4,math.pi/4)
    for w,s in fr: ring(w,'trim',s,1.2,86.9,-.1,.15,.35,n=14,a1=360)
def columns(m):
    for c,cap,top,lion in(((197.4,281.7),49.4,54.7,0),((152.6,282.7),48.7,51.6,1)):
        for y0,y1,r in((Q,23.7,3.),(23.7,24.5,2.5),(24.5,25.8,2.)): m.box('stucco2',c[0]-r,c[0]+r,y0,y1,c[1]-r,c[1]+r)
        lathe(m,'stucco',c,[(1.9,25.8),(1.55,26.6),(1.4,cap-2.6),(1.75,cap-2.4),(1.45,cap-2.1),(2.,cap-1.1)],14);m.box('trim',c[0]-2.15,c[0]+2.15,cap-1.1,cap,c[1]-2.15,c[1]+2.15)
        if lion:                                                       # winged lion, by eye
            u,v=c;m.box('mural',u-1.7,u+1.5,cap+1.,cap+2.1,v-.5,v+.5);[m.box('mural',u+x-.22,u+x+.22,cap,cap+1.1,v+z-.2,v+z+.2) for x in(-1.4,1.2) for z in(-.35,.35)];lathe(m,'mural',(u-2.,v),[(0,cap+1.7),(.8,cap+2.2),(.7,cap+3.),(0,cap+3.3)],8);m.poly('mural',[(u-.8,cap+2,v),(u+1.,cap+2,v),(u+1.9,cap+4.,v),(u+.2,cap+3.6,v)],two_sided=True);beam(m,'mural',(u+1.4,cap+1.8,v),(u+2.3,cap+2.8,v),.15)
        else: statue(m,c,cap,top-cap,'mural');beam(m,'mural',(c[0]-1.1,cap+.4,c[1]-.5),(c[0]-1.1,top+.3,c[1]-.5),.1)
def bridge(m):
    """the humped footbridge over the canal arm (gond): painted brick on canvas"""
    f=lambda u: float(np.interp(u,[77.8,85.7,91.8,99.8],[27.,32.6,32.6,26.6]));P=[(77.8,Q),(77.8,27.),(85.7,32.6),(91.8,32.6),(99.8,26.6),(99.8,Q)];hole=arch(88.75,6.95,Q-3.5,23.,6.1,n=20)
    w0=Wall(m,'z',274.,-1);w1=Wall(m,'z',281.,1)
    for w in(w0,w1): panel(w,'brick',Polygon(P).difference(hole),(),thick=.6,back='brick');ring(w,'trim',88.75,6.95,23.,0,.15,.5,6.1,n=20)
    A=[(88.75+6.95*math.cos(t),23+6.1*math.sin(t)) for t in np.linspace(0,math.pi,17)]
    for p,q in zip(A[:-1],A[1:]): m.poly('shade',[(p[0],p[1],274),(q[0],q[1],274),(q[0],q[1],281),(p[0],p[1],281)],two_sided=True)
    for a,b in zip(P[1:4],P[2:5]):
        for v in(274.3,280.7): m.poly('trim',[(a[0],a[1]+.02,v-.6),(b[0],b[1]+.02,v-.6),(b[0],b[1]+.02,v+.6),(a[0],a[1]+.02,v+.6)],two_sided=True);[m.poly('trim',[(a[0],a[1]-.4,z),(b[0],b[1]-.4,z),(b[0],b[1],z),(a[0],a[1],z)],two_sided=True) for z in(v-.6,v+.6)]
    y=lambda u:f(u)-2.7
    for a,b in((77.8,85.7),(91.8,99.8)): n=8;[m.box('floor',a+(b-a)*i/n,a+(b-a)*(i+1)/n,max(Q,min(y(a+(b-a)*i/n),y(a+(b-a)*(i+1)/n))-.4),max(y(a+(b-a)*i/n),y(a+(b-a)*(i+1)/n))-.3,274.6,280.4) for i in range(n)]
    m.box('floor',85.7,91.8,29.5,29.9,274.6,280.4)
def backset(m):
    """beyond the footbridge: the Bridge of Sighs over a painted side canal, then the lower palace fronts to the north"""
    s=Line(m,(91.,296.),(76.8,296.));L=s.L;T=58.;s.solid('sky',[(0,W),(L,W),(L,T),(0,T)],-.6,0);braces(s,1,L-1,Q,T,-.9)
    s.face('mural',[(4.5,W),(9.2,W),(8.7,45),(4.5,45)],.05);s.face('stucco',[(8.9,W),(L,W),(L,34.5),(8.7,42.5)],.07);s.face('stucco2',[(0,W),(4.6,W),(4.6,43),(2,43.5),(0,41.5)],.07)
    for i,x in enumerate((9.7,11.,12.4)): [s.face('mural',R4(x-.35,x+.35,y,y+2.),.1) for y in(23.5,27.5,31.-.3*i)]
    w=Line(m,(91.,293.),(76.8,293.));U=lambda x:43.4+1.3*math.sin(math.pi*x/L);xs=np.linspace(0,L,13);pts=[(x,U(x)) for x in xs]+[(L,50.6),(0,50.6)]
    w.solid('stucco2',pts,-2.4,0);w.box('trim',-.2,L+.2,50.4,51.,-2.6,.4);w.solid('stucco2',[(0,51.)]+[(L/2-L/2*math.cos(t),51.+4.4*math.sin(t)) for t in np.linspace(0,math.pi,13)]+[(L,51.)],-1.,-.4)
    for x in(3.4,L-3.4): w.box('trim',x-1.5,x+1.5,45.6,50.,0,.3);w.face('mural',R4(x-1.1,x+1.1,46.1,49.6),.33);[w.box('trim',x-1.1+.44*i-.05,x-1.1+.44*i+.05,46.1,49.6,.33,.45) for i in range(1,5)]
    for y in(45.8,47.3,48.8): w.box('shade',L/2-2,L/2+2,y,y+.12,0,.05)
    f=Line(m,(77.,279.6),(49.,279.6));d=Line(m,(77.,299.),(77.,279.6));H=50.3
    for w,mt in((f,'stucco2'),(d,'band')):
        w.solid(mt,[(0,Q),(w.L,Q),(w.L,H),(0,H)],-.6,0);braces(w,1,w.L-1,Q,H,-.9);[w.box('trim',0,w.L,y,y+.5,0,.4) for y in(H-.5,41.6,33.)]
        for y,h in((35.2,4.6),(43.4,4.6),(26.5,4.2)): [paint(w,'glass' if mt!='band' else 'shade',arch(x,.8,y,y+h-.8,n=8),.06) or ring(w,'trim',x,.8,y+h-.8,.03,.2,.22,n=8) for x in np.arange(2.2,w.L-1,3.4)]
    for x in(.6,15.): f.box('trim',x-.5,x+.5,H,H+1.6,-.4,.3);statue(m,f.P(x,0,0)[::2],H+1.6,2.2)
    g=Line(m,(49.,279.6),(29.5,279.6));g.solid('stucco2',[(0,Q),(g.L,Q),(g.L,42.4),(0,42.4)],-.6,0);[g.box('trim',0,g.L,y,y+.4,0,.3) for y in(42,33.5)];[paint(g,'shade',arch(x,.9,35.4,39.3,n=8),.06) for x in np.arange(2.5,18,3.6)]
    k=Line(m,(29.5,275.),(29.5,264.));k.solid('stucco2',[(0,Q),(k.L,Q),(k.L,42.4),(0,42.4)],-.6,0)
    fence(m,'board',[(29.5,264.),(29.5,206.)],Q,31.);fence(m,'board',[(29.5,328.),(29.5,275.)],Q,31.)
def pit(m):
    m.box('floor',153,188.6,20.8,21,247.2,254.4)
    for a,b in(((188.6,247.),(153,247.)),((153,247.),(153,255.)),((188.6,254.4),(188.6,247.))):
        w=Line(m,a,b);w.box('trim',0,w.L,23.3,23.6,-.2,.2);w.box('trim',0,w.L,W-.3,W+.1,-.1,.1);w.face('shade',R4(0,w.L,W,20.9),-.05)
        g=box(0,W,w.L,23.4)
        for k in np.arange(-4,w.L,.9): [paint(w,'trim',LineString([(x,W),(x+e*3.7,23.4)]).buffer(.07,cap_style=2).intersection(g),.02) for x,e in((k,1),(k+3.7,-1))]
    for i in range(5): m.box('trim',142.+0*i,149.,W-.2,Q-.55*i,254.6-1.25*i,255.9-1.25*i)        # steps to the water beside the pit
    m.box('trim',201.3,207.5,W-.5,Q-.9,252.9,255.5)                       # landing block
def gondola(m,c,an,L=26.):
    """by eye"""
    ca,sa=math.cos(an),math.sin(an);f=lambda s,y,o:(c[0]+ca*s-sa*o,W+y,c[1]+sa*s+ca*o);n=12;R=[]
    for i in range(n+1): t=-1+2*i/n;R.append((t*L/2,2.3*(1-t*t)**.7+.06,1.1+2.6*abs(t)**3.2,.0+1.6*abs(t)**3))
    for (s0,w0,h0,k0),(s1,w1,h1,k1) in zip(R[:-1],R[1:]):
        for sg in(-1,1): m.poly('ebony',[f(s0,k0-.2,sg*w0*.55),f(s1,k1-.2,sg*w1*.55),f(s1,h1,sg*w1),f(s0,h0,sg*w0)],two_sided=True)
        m.poly('floor' if abs(s0+s1)<L*.55 else 'ebony',[f(s0,h0-.45,-w0*.92),f(s1,h1-.45,-w1*.92),f(s1,h1-.45,w1*.92),f(s0,h0-.45,w0*.92)],two_sided=True)
    for sg,h in((1,5.6),(-1,4.4)): m.poly('trim',[f(sg*L/2,2.9,0),f(sg*(L/2+.7),2.9,0),f(sg*(L/2+.8),h,0),f(sg*(L/2-.3),h,0)],two_sided=True)
    for s in(-3.,0.,3.): a,b=f(s-.4,.9,-1.7),f(s+.4,.9,1.7);m.poly('red',[f(s-.5,1.5,-1.8),f(s+.5,1.5,-1.8),f(s+.5,1.5,1.8),f(s-.5,1.5,1.8)],two_sided=True)
def outside(m,gz):
    """white board wall round the show; the lettering faces the lake drive (hill), the windows the back (far)"""
    g=lambda p:min(gz(*p),Q)-1.5
    for a,b,y in(((-8,155),(-8,328),32.),((-8,328),(138,328),32.7),((138,328),(150,334),32.7),((150,334),(208,333),33.),((208,333),(219,327),33.2),((219,327),(298,326),33.6)):
        w=Line(m,a,b);w=Line(m,b,a) if Point(w.P(w.L/2,0,3)[::2]).within(ENC) else w;w.box('trim',0,w.L,min(g(a),g(b)),y,-.5,0);w.box('stucco',-.2,w.L+.2,y,y+.25,-.8,.4)
        for u in((113.,117.8,123.4,134.3) if a==(-8,328) else (275.1,283.8,292.,300.) if b==(298,326) else ()):
            s=(w.a[0]-u)*(1 if w.d[0]<0 else -1)
            if 1<s<w.L-1: w.face('dark',R4(s-1.3,s+1.3,26.4,29.2),.04);[w.box('stucco',*q,.0,.12) for q in((s-1.5,s+1.5,29.2,29.4),(s-1.5,s+1.5,26.2,26.4))]
    w=Line(m,(298,326),(318,151));K=w.L;sv=lambda v:(326-v)/175*K;j=sv(194.);w.box('trim',0,j,27,38.6,-.5,0);w.box('trim',j,K,27,41.4,-.5,0);w.box('stucco',-.2,j,38.6,38.9,-.8,.4);w.box('stucco',j,K+.2,41.4,41.7,-.8,.4)
    s0,s1=sv(303.4-(660-560)/8.79),sv(303.4-(1180-560)/8.79);line(w,'VENICE',(s0+s1)/2,34.7,4.2,.08,'mural',wide=s1-s0,face='sans');a,b=sv(302.8),sv(298.2);w.face('dark',R4(a,b,31.5,37.),.05);w.face('board',R4(a+(b-a)*.62,b,31.5,37.),.09)
    for v,r in((171.5,3.4),(156.8,2.6)): paint(w,'dark',arch(sv(v),r,36.8,36.9,2.6,n=12),.05)
    fence(m,'trim',[(10,152.5),(318,151)],Q,33.) if 0 else None
    for q,y in(((30,99,319,327.4),32.),((99,138,303,327.4),32.5),((219,246,313,326.4),32.5),((246,285,301,325.8),33.),((-7,1,171,204),31.5),((13,30,175,190),32.),((17,29.3,211,230),32.),((3,12,214,224),30.),((20,29.3,303,327.4),32.),((1,7,135,152),33.)):
        a,b,c,e=q;m.box('stucco',a,b,Q-2,y,c,e);m.box('roof',a-.4,b+.4,y,y+.3,c-.4,e+.4)
    # "Rest." building with the dark hip roof (hill, ven2)
    x0,x1,z0,z1=2,20,248,280;m.box('stucco2',x0,x1,Q-1,37.4,z0,z1);r=2.4;E=[(x0-r,37.2,z0-r),(x1+r,37.2,z0-r),(x1+r,37.2,z1+r),(x0-r,37.2,z1+r)];A,B=(11,42.6,z0+8),(11,42.6,z1-8)
    for p in([E[1],E[0],A],[E[2],E[1],A,B],[E[3],E[2],B],[E[0],E[3],B,A]): m.poly('roofs',p,two_sided=True)
    m.poly('shade',E,two_sided=True);w=Wall(m,'x',x1,1);w.face('dark',R4(256,274,26,34.5),.05);[w.box('trim',v-.3,v+.3,Q,37.2,0,.5) for v in(249,255.5,274.5,279)]
    # the way down from the Trail
    for i in range(14): m.box('deck',-7+1.1,8,Q-.2,30-(i+1)*.5,155+1.05*i,155+1.05*(i+1))
    for x in(-6.4,8): m.poly('trim',[(x,Q,155),(x,Q,170),(x,26,170),(x,33,155)],two_sided=True)
def rockmass(m,gz,O,C,H,seed=5,sub=2,jit=.05,foot=None,tilt=0.):
    """plasterwork rock: outline O drawn in ring by ring towards C; H = (scale, height, wobble in feet)"""
    rnd=random.Random(seed);pts=[(a[0]+(b[0]-a[0])*i/sub,a[1]+(b[1]-a[1])*i/sub) for a,b in zip(O,O[1:]+O[:1]) for i in range(sub)];N=[];n=len(pts)
    for k,y,j in H:
        r=[k*(1+rnd.uniform(-jit,jit)*(y is not None and k>0)) for _ in pts]
        N.append([(C[0]+(p[0]-C[0])*q,(gz(*p)-1.5 if foot is None else foot) if y is None else y+rnd.uniform(-j,j)+tilt*min(0,p[0]*q+C[0]*(1-q)-225),C[1]+(p[1]-C[1])*q) for p,q in zip(pts,r)])
    for a,b in zip(N[:-1],N[1:]):
        for i in range(n):
            j=(i+1)%n;mt=rnd.choice(['rockw','rockw','rockw2']);m.poly(mt,[a[i],a[j],b[j]],two_sided=True)
            if b is not N[-1] or H[-1][0]: m.poly(mt,[a[i],b[j],b[i]],two_sided=True)
def crest(w,c,y,h,o):
    """a pair of scalloped plaster wings on a small base (auto, Reid)"""
    k=h/7.4;w.box('trim',c-2.3*k,c+2.3*k,y,y+.8*k,o-.5,o+.5)
    for sg in(-1,1):
        n=22;pts=[]
        for i in range(n):
            t=2*math.pi*i/n;r=1.+(.09 if i%2 else -.05);x,z=1.42*r*math.cos(t),3.05*r*math.sin(t)*(1. if math.sin(t)>0 else .98);x*=1.12 if z>0 else .8;an=.2
            pts.append((c+sg*k*(2.25+x*math.cos(an)+z*math.sin(an)),y+k*(4.15+z*math.cos(an)-x*math.sin(an))))
        w.solid('trim',pts,o-.2,o+.2)
        for i in range(3): beam(w.m,'stucco',w.P(c+sg*k*(1.3+.5*i),y+k*(1.6+.2*i),o+.25),w.P(c+sg*k*(1.9+.75*i),y+k*(6.3-.5*i),o+.25),.1)
def flagdown(w,s,y,d,o):
    """a small flag hanging from a slanted staff"""
    d=1 if d>0 else -1
    for i in range(5): w.face('red' if i%2==0 else 'trim',[(s-d*.36*i,y-.1-.1*i),(s-d*.36*(i+1),y-.1-.1*(i+1)),(s-d*.36*(i+1)-.3*d,y-3.4),(s-d*.36*i-.3*d,y-3.4)],o)
    w.face('blue',[(s,y-.1),(s-d*.8,y-.3),(s-d*.8,y-1.5),(s-.1*d,y-1.4)],o-.05)
def grotto_back(m,w,L,c,LB,gy,gz,q):
    """What stands behind the lettered front: LoC 2022653985 ('auto'), taken from the Chutes platform over the lake side. s as on the front, B = 12.5 ft behind it."""
    B=-12.5;S0,S1=c-9.4+.0,c+6.6;S0=12.8;S1=28.8;E0,E1=-1.7,45.4;EV=lambda s:51.2+4.*(min((s-E0)/(S0-E0),1) if s<c else min((E1-s)/(E1-S1),1))          # the wings' back eaves climb toward the middle
    wall_=Polygon([(E0,39.6),(E1,39.6),(E1,51.2),(S1,55.2),(S1,61.3),(S0,61.3),(S0,55.2),(E0,51.2)])
    win=[(38.7,41.4,47.1,50.4),(33.,35.6,47.1,50.4),(8.9,11.3,47.7,50.7),(.7,3.,48.,50.8)]
    ar=[Polygon([(a,39),(b,39),(b,40.2)]+[(b+(a-b)*t,40.2+h*math.sin(math.pi*t)**.75+e) for t,e in((.07,0),(.18,.2),(.33,-.15),(.47,.3),(.58,-.1),(.72,.1),(.84,-.2),(.94,0))]+[(a,40.2)]).buffer(0) for a,b,h in((31.7,41.,2.8),(16.1,26.6,3.),(1.4,11.8,1.6))]
    panel(w,'stucco',wall_,[box(13.7,LB,28.1,55.3),box(17.,57.3,20.5,61.)]+[box(a,y,b,z) for a,b,y,z in win]+ar,o=B,thick=.5,back='stucco',reveal='shade')
    w.face('canvas',R4(17.,18.8,57.3,61.),B+.35);w.face('canvas',R4(33.9,35.4,47.3,50.7),B+.35)                                            # curtains
    P=w.P;F=-1.25
    m.poly('board',[P(c-10.2,68.1,F),P(c+10.2,68.1,F),P(S1+.4,61.4,B-.8),P(S0-.4,61.4,B-.8)],two_sided=True)                                  # middle roof falls to the back
    for a,b in((c-9.8,S0),(c+9.8,S1)): m.poly('stucco',[P(a,54.,F),P(a,67.9,F),P(b,61.3,B),P(b,54.,B)],two_sided=True)
    for sg,e,i in((1,E1,S1),(-1,E0,S0)):                                                                                                         # the wings' roofs, warped from the curve of the shoulder to the straight eave
        k=q(0,math.pi/2,sg);xs=[e]+[x for x,_ in k];ys=[53.5]+[y-.15 for _,y in k];n=len(xs)
        for j in range(n-1):
            t0,t1=j/(n-1),(j+1)/(n-1);a,b=e+(i-e)*t0,e+(i-e)*t1;r=[P(xs[j],ys[j],F),P(xs[j+1],ys[j+1],F),P(b,EV(b)+.1,B-.6),P(a,EV(a)+.1,B-.6)];m.poly('roof',[r[0],r[1],r[2]],two_sided=True);m.poly('roof',[r[0],r[2],r[3]],two_sided=True)
        m.poly('stucco',[P(e,LB-2,F),P(e,53.4,F),P(e,51.2,B),P(e,LB-2,B)],two_sided=True)
    w.box('floor',E0,E1,LB-1.4,LB-.9,B,F);w.box('floor',E0-.2,E1+.2,gy-1.5,gy+.15,B,.3)                                                          # upper floor, porch floor
    for s in(13.7,28.1): m.poly('stucco2',[P(s,LB-1,B),P(s,55.3,B),P(s,55.3,F),P(s,LB-1,F)],two_sided=True)
    m.poly('stucco2',[P(13.7,55.3,B),P(28.1,55.3,B),P(28.1,55.3,F),P(13.7,55.3,F)],two_sided=True)
    for a,b in((25.4,27.6),(26.6,24.6),(27.8,25.8)): beam(m,'board',P(a,LB,-7.),P(b,54.,-6.),.2)                                              # loose framing left of the opening
    for v in(-323.8,-338.4,-352.,-367.2): lathe(m,'trim',(330.,v),[(1.3,gy),(1.3,gy+.8),(.85,gy+1.2),(.75,41.8),(1.3,43),(1.3,LB-1.5)],12)
    for n,(a,b) in enumerate(((41.4,45.2),(26.7,31.4),(11.9,15.9),(-2.2,1.))):                                                                   # rough plaster piers
        O=[P(s,0,o)[::2] for s,o in((a,B-.9),(b,B-.9),(b,B+3.2),(a,B+3.2))];C=P((a+b)/2,0,B+1.1)[::2]
        rockmass(m,gz,O,C,[(1.06,None,0),(.96,33.5,.5),(1.05,35.6,.5),(.95,38.,.5),(1.1,40.4,.4),(1.2,41.6,.2),(0,41.8,0)],21+n,sub=3,jit=.1)
    # balcony and boarded stair: solid white sides
    o0,o1=B-3.6,B-.1;m.poly('trim',[P(29.5,43.9,o0),P(29.5,48.4,o0),P(10.7,47.4,o0),P(10.7,43.3,o0)],two_sided=True);w.box('deck',10.6,29.5,43.4,43.8,o0,o1);m.poly('trim',[P(29.5,43.7,o0),P(29.5,48.4,o0),P(29.5,48.4,o1),P(29.5,43.7,o1)],two_sided=True)
    for o in(o0,o1): m.poly('trim',[P(10.7,43.3,o),P(10.7,47.4,o),P(1.9,41.,o),P(1.9,36.9,o)],two_sided=True)
    for i in range(10): w.box('deck',10.6-.92*(i+1),10.6-.92*i,43.4-.66*(i+1),43.6-.66*(i+1),o0,o1)
    w.box('deck',-2.6,1.4,36.6,37.,o0,o1);m.poly('trim',[P(1.4,36.5,o0),P(1.4,40.5,o0),P(1.2,40.5,o0),P(1.2,36.5,o0)],two_sided=True)
    for s in(-2.4,1.3): w.box('trim',s-.2,s+.2,gz(314.5,-324)-1,37. if s<0 else 40.6,o0,o0+.4)
    g1=gz(306,-322);n=max(3,round((36.8-g1)/.66));[w.box('deck',-2.6,1.2,36.8-(36.8-g1)*(i+1)/n-.2,36.8-(36.8-g1)*(i+1)/n,o0-.95*(i+1),o0-.95*i) for i in range(n)]                       # last flight is hidden behind Tozier's roof: assumed
    # ends of the front: a carved figure at the east, an urn at the west
    x=E1+1.;lathe(m,'trim',P(x,0,-.7)[::2],[(1.2,50.),(1.3,52.6),(.9,53.),(1.05,54.),(1.35,55.2),(.9,56.),(.95,56.8),(.4,57.5),(0,58.)],7);w.box('trim',E1-.6,E1+2.,48.4,53.8,-1.5,.3)
    x=E0+.5;w.box('trim',x-.9,x+.9,53.2,53.7,-1.6,.2);lathe(m,'trim',P(x,0,-.7)[::2],[(.7,53.6),(.55,55.6),(1.05,55.8),(1.05,56.2),(.6,56.4),(.95,57.1),(.8,57.6),(.2,58.1),(0,58.3)],10)
def tozier(m):
    """Tozier's Indian Collection. The one stretch seen is the boarded roof edge beside the Grotto (auto) and a pale back wall with a small window (JWpic-000119).
    Low gable along the building, its slope assumed; the two 2-storey corners on the road are Sanborn's, shape unknown."""
    u0,u1,v0,v1=TOZ;E,R=48.,54.;vm=(v0+v1)/2
    for v,o in((v0,-.9),(v1,.9)):
        for i in range(13): a,b=u0-.8+(u1-6-u0+.8)*i/13,u0-.8+(u1-6-u0+.8)*(i+1)/13;m.poly('siding' if i%2 else 'trim',[(a,E-.25,v+o),(b,E-.25,v+o),(b,R,vm),(a,R,vm)],two_sided=True)
    for u in(u0,u1-6): m.poly('siding',[(u,E,v0),(u,E,v1),(u,R,vm)],two_sided=True)
    b=Line(m,(u0,v0),(u0,v1));b=b if b.nn[0]<0 else Line(m,(u0,v1),(u0,v0));K=b.L;b.face('dark',R4(K*.4-1.3,K*.4+1.3,40.,43.4),.06);b.box('trim',K*.4-1.6,K*.4+1.6,39.6,40.,0,.2);b.box('trim',K*.4-1.6,K*.4+1.6,43.4,43.8,0,.2)
    for a,e in((v0,v0+14.),(v1-13.,v1)): m.box('guess',u1-14,u1+.3,35.,57.,a,e)
def grotto(m,gz):
    """Blue Grotto: a tall lettered front on the road edge of Sanborn's 45 ft entrance strip, and the plaster mountain behind it.
    Heights and shapes = the two stereographs from the Washington Building (tower for the front, wash for the mountain);
    porch, recessed arch, pale letters and flagpoles = the small front view in Reid (refs/reid11.jpg)."""
    w=Line(m,(331.,-323.),(331.,-368.));L=45.;c=22.4;LB=47.2;gy=gz(330,-346)
    q=lambda a,b,sg:[(c+sg*(9.2+7.6*(1-math.sin(t))),53.6+8.2*(1-math.cos(t))) for t in np.linspace(a,b,9)]
    E0,E1=-1.7,45.4;out=Polygon([(E0,LB),(E1,LB),(E1,53.6)]+q(0,math.pi/2,1)+[(c+9.4,65.5),(c-9.4,65.5)]+q(math.pi/2,0,-1)+[(E0,53.6)]).buffer(0)
    panel(w,'grotb',out,[arch(c,8.,LB+.6,50.3,8.,n=24)],thick=1.2,back='stucco',reveal='trim');panel(w,'stucco2',arch(c,8.2,LB+.5,50.3,8.2,n=24),[arch(c,3.6,LB+1.6,50.3,3.6,n=20)],o=-1.2,thick=.4,back='stucco',reveal='shade')
    for r,o0,o in((3.6,-1.2,-.7),(5.4,-1.2,-.9),(8.,0,.5)): ring(w,'trim',c,r,50.3,o0,o,.6,r)
    rail(w,c-3.4,c+3.4,LB+1.6,LB+3.4,-1.)
    for a,b,y0,y1,o in((10.2,10.2,64.6,65.5,.5),(11.4,11.4,65.5,66.2,.9),(12.3,13.1,66.2,68.3,1.5)): w.solid('trim',[(c-a,y0),(c+a,y0),(c+b,y1),(c-b,y1)],-1.4,o)
    for x in(-7.5,-2.5,2.5,7.5): w.box('stucco',c+x-.45,c+x+.45,63.2,65.5,0,.9)
    for sg in(-1,1):
        w.box('stucco',c+sg*11.6-.6,c+sg*11.6+.6,68.3,70.9,-.7,.5);w.box('trim',c+sg*11.6-.75,c+sg*11.6+.75,70.9,71.2,-.85,.65)
        x=c+sg*19.4;k=[(x+(2.-.2*i)*math.cos(math.pi*i/5)*sg,54.6+(2.-.2*i)*math.sin(math.pi*i/5)) for i in range(9)]        # shoulder scrolls
        for a,b in zip(k[:-1],k[1:]): beam(m,'trim',w.P(*a,.3),w.P(*b,.3),.8)
        w.box('stucco2',x-2.4,x+2.4,48.2,51.9,0,.4)
    w.box('trim',E0-.6,E1+.6,LB-2.,LB,-1.2,1.);w.box('trim',c-3.6,c+3.6,LB+1.4,LB+1.9,-.6,.5)
    arctext(w,'BLUE GROTTO',lambda t:(c+9.3*math.sin(t/9.3),50.3+9.3*math.cos(t/9.3)),2.9,.25,'trim',1,29.5,'serif')
    for sg in(-1,1): pole(m,w.P(c+sg*11.2,0,-.1)[::2],71.,86.4,'us',L=5.5)
    crest(w,c,68.6,7.4,-.2);w.box('board',c-.2,c+.2,58.,73.8,-1.6,-1.25)
    grotto_back(m,w,L,c,LB,gy,gz,q)
    # canvas-hung roof on the mountain's entrance, with a second pair of wings and three flags (auto); the arched sign on its road side (wash)
    rockmass(m,gz,[(258,-343.5),(258,-359),(268,-360),(277,-359),(277.6,-352),(277,-345),(268,-343)],(268,-351.5),[(1.,None,0),(1.,37.,.7),(.97,40.2,.5),(.6,41.2,.2),(0,41.3,0)],9)
    g=Line(m,(278.6,-344.5),(278.6,-359.5));K=g.L;g.box('canvas',-.3,K+.3,41.3,41.7,-9.,.3)
    for i in range(6): a,b=K*i/6,K*(i+1)/6;g.face('canvas',[(a,41.5),(b,41.5),(b-.3,40.7),((a+b)/2,39.7+.5*(i%2)),(a+.3,40.7)],.35)
    crest(g,4.7,41.6,6.2,-1.5)
    for x,y in((6.6,49.8),(3.7,50.3),(1.8,49.2)): beam(m,'trim',g.P(4.7+(x-4.7)*.25,43.2,-1.7),g.P(x,y,-1.7),.1);flagdown(g,x,y-.2,x-4.6 if x!=3.7 else -1,-1.7)
    O=[(175,-372),(181,-377),(189,-388),(203,-393),(217,-394),(230,-391),(242,-386),(247,-369),(258,-360),(266,-354),(265,-341),(259,-335),(243,-330),(223,-330),(204,-342),(188,-353),(176,-359)]
    C=(221.,-351.);rockmass(m,gz,O,C,[(1.,None,0),(.97,27.,1.2),(1.,34.,1.2),(.99,38.2,.9),(.94,40.8,.6),(.8,42.4,.4),(.5,44.2,.3),(.2,46.2,.2),(0,46.6,0)],5,sub=3,jit=.035,tilt=.17)      # broad flat-topped lump
    S=[(C[0]+a,C[1]+b) for a,b in((6.5,0),(4.6,4.8),(0,6.8),(-4.6,4.6),(-6.2,0),(-4.4,-4.8),(0,-7.),(4.8,-4.8))]                            # the peak, on a ledge
    rockmass(m,gz,S,C,[(.72,None,0),(1.,46.8,.5),(1.,48.4,.5),(.74,52.,.4),(.5,55.5,.4),(.36,58.4,.3),(.17,60.4,.2),(0,61.4,0)],3,jit=.09,foot=44.)
    m.poly('dark',[(C[0]+7.2,45.2,C[1]+5),(C[0]+7.2,45.2,C[1]-.5),(C[0]+7,46.9,C[1]-.5),(C[0]+7,46.9,C[1]+5)],two_sided=True)
    a,b=np.array((222.,53.2,-346.4)),np.array((231.,44.2,-340.2));e=np.array((.55,0,.8))*.8                                                  # ladder
    for z in(-1,1): beam(m,'board',a+e*z,b+e*z,.22)
    for t in np.linspace(.05,.95,12): beam(m,'board',a+(b-a)*t-e,a+(b-a)*t+e,.16)
def pumphouse(m,gz):
    """Pumping Station: Sanborn's footprint; boarded gable to the road, its roof falling away from the gable's peak to both back corners. Set by wash and auto together."""
    dt=np.array((-.959,.283));a=np.array((328.,-374.))+dt*10;b=np.array((319.,-404.5))+dt*10;w=Line(m,a,b);w=w if w.nn[0]>0 else Line(m,b,a);X,Y=16.7,51.1;KS=.67
    s=lambda k:k if np.allclose(w.a,a) else w.L-k;y0=gz(327,-390)-2;dk=(b-a)/np.linalg.norm(b-a);A_=lambda k,t:a+dk*k+dt*t
    for P in([a,b,A_(31.8,31.),A_(0,31.)],[A_(.3,31.),A_(28.8,31.),A_(28.8,47.),A_(.3,47.)]):
        for p,q in zip(P,P[1:]+P[:1]):
            z=Line(m,p,q);z.face('stucco',R4(0,z.L,min(y0,gz(*p)-1,gz(*q)-1),37.2),0);z.face('siding',R4(0,z.L,37.2,40.),0)
            if p is not a:
                for x in np.arange(6,z.L-3,8.): [z.face('shade',R4(x-1.2,x+1.2,30.,35.),o) for o in(-.06,.06)]
    top=lambda k:Y-1.1-abs(k-X)*KS;T=[(s(0),37.2),(s(w.L),37.2),(s(w.L),top(w.L)),(s(X),top(X)),(s(0),top(0))];w.face('siding',T,.08)
    for k in np.arange(1,w.L,1.9): w.box('board',s(k)-.09,s(k)+.09,37.2,max(37.6,top(k)-.2),.08,.2)
    for y in np.arange(38.6,50.,1.75):
        h=min(X,(Y-1.1-y)/KS);w.box('board',*sorted((s(max(0,X-h)),s(min(w.L,X+h)))),y-.09,y+.09,.08,.2)
    w.face('trim',[(s(X-3.3),47.8),(s(X+3.3),47.8),(s(X),top(X))],.24);w.face('dark',R4(*sorted((s(X-.9),s(X+1.1))),45.7,47.5),.24);w.box('trim',-.3,w.L+.3,36.9,37.4,0,.35)
    for k,v in((16.8,1.7),(7,2.4),(25.5,2.4)): w.face('dark',R4(s(k)-v,s(k)+v,y0+2 if k==16.8 else 31.2,36.2 if k==16.8 else 35.4),.06);w.box('trim',s(k)-v-.3,s(k)+v+.3,36.2 if k==16.8 else 35.4,36.8 if k==16.8 else 35.8,0,.2)
    e=lambda k,y,t:(A_(k,t)[0],y,A_(k,t)[1])                                 # short ridge; the sides run on to the back corners (wash), a ribbed slope between them, a lower gable over the lake room (auto)
    a0,a1=e(X,Y,-1.6),e(X,Y-.4,5.);he=17.6;ye=Y-he*KS;B=[e(X+sg*15.4,40.4,48.) for sg in(-1,1)];F=[e(X+sg*he,ye,-1.6) for sg in(-1,1)]
    for b_,f_ in zip(B,F): m.poly('roof',[f_,a0,a1],two_sided=True);m.poly('roof',[f_,a1,b_],two_sided=True);beam(m,'board',a0,f_,.55);beam(m,'board',a1,b_,.4)
    m.poly('siding',[a1,B[0],B[1]],two_sided=True);mix=lambda p,q,t:tuple(np.array(p)*(1-t)+np.array(q)*t);up=np.array((0,.15,0))
    for t in np.linspace(.15,.95,6): beam(m,'board',np.array(mix(a1,B[0],t))+up,np.array(mix(a1,B[1],t))+up,.13)
    for t in np.linspace(.06,.94,15): r=1-abs(2*t-1);q=mix(B[0],B[1],t);p=mix(B[0] if t<.5 else B[1],a1,r);beam(m,'board',np.array(q)+up,np.array(p)+up,.1)
    R2,E2,t0,t1=45.6,38.2,18.,49.
    for sg in(-1,1): m.poly('roof',[e(X,R2,t0),e(X+sg*15.6,E2,t0),e(X+sg*15.6,E2,t1),e(X,R2,t1)],two_sided=True);beam(m,'board',e(X,R2,t1),e(X+sg*15.6,E2,t1),.45)
    m.poly('siding',[e(X-15,E2,47.2),e(X+15,E2,47.2),e(X,R2-.3,47.2)],two_sided=True);f=lambda k:R2-.3-abs(k-X)*(R2-E2)/15.6
    for k in np.arange(X-13.6,X+14,1.94): m.cyl('board',e(k,E2,47.35),e(k,f(k),47.35),.09,seg=4,cap=None)
    for y in(39.6,41.7,43.8): h=15.6*(R2-.3-y)/(R2-E2);m.cyl('board',e(X-h,y,47.35),e(X+h,y,47.35),.09,seg=4,cap=None)
def neighbours(m,gz):
    """What stood to the right of the Grotto (wash): the portable house, the rockwork, the domed roofing kiosk, the hut on the Esplanade."""
    # 'Portable House / Sash, Doors ...': a small gabled house behind a shaped signboard. Place and depth from the two sides seen (wash, auto): lettered AUTOMOBILE HOUSES toward the lake.
    w=Line(m,(300.,-415.6),(295.4,-429.2));L=w.L;c=L/2;U=298.;y0=gz(U,-420)-1.5;R=lambda k,e=0:44.4-abs(k-c)*.72+e
    w.box('siding',.4,L-.4,y0,39.4,-13.8,-.1);w.face('board',[(0,34.),(L,34.),(L,R(L)),(c,R(c)),(0,R(0))],0)
    for sg in(-1,1): m.poly('roof',[w.P(c,44.7,.9),w.P(c+sg*(c+.9),44.7-(c+.9)*.72,.9),w.P(c+sg*(c+.9),44.7-(c+.9)*.72,-13.8),w.P(c,44.7,-13.8)],two_sided=True);beam(m,'trim',w.P(c,44.7,1.),w.P(c+sg*(c+.9),44.7-(c+.9)*.72,1.),.55)
    w.face('trim',[(c+4*math.cos(t),43.4+1.8*math.sin(t)) for t in np.linspace(0,math.pi,12)],.95);w.box('trim',c-.3,c+.3,42.,44.6,.9,1.1)
    sh=unary_union([arch(c,4.2,y0,38.2,4.2),box(1.9,y0,L-1.9,38.7),Polygon([(.7,y0),(L-.7,y0),(L-.7,35.4),(L-1.4,37.),(L-2.8,37.6),(2.8,37.6),(1.4,37.),(.7,35.4)])]);panel(w,'trim',sh,[box(c+1.2,y0,c+4.2,33.4)],o=1.4,thick=.3,back='board')
    z=Line(m,w.P(L,0,-13.9)[::2],w.P(0,0,-13.9)[::2]);panel(z,'trim',sh,[box(2.2,y0,4.6,37.4)],o=.3,thick=.3,back='board');z.face('dark',R4(2.2,4.6,y0+1.4,37.4),-.05)      # lake side (auto)
    arctext(z,'AUTOMOBILE',lambda t:(c+.2+13*math.sin(t/13),26.6+13*math.cos(t/13)),1.15,.34,'mural',1,9.2);line(z,'HOUSES',c+2.,38.3,1.1,.34,'mural',wide=5.6)
    arctext(w,'PORTABLE',lambda t:(c+3.05*math.sin(t/3.05),38.3+3.05*math.cos(t/3.05)),.95,1.46,'mural',1,7.2);line(w,'HOUSE',c,39.6,.9,1.46,'mural',wide=3.4);line(w,'SASH, DOORS',c-.6,35.9,.95,1.46,'mural',wide=8.6)
    # white rockwork with a thin peak, an exhibit of some kind; not on the sheet
    g=gz(280,-434)
    rockmass(m,gz,[(287,-429),(285,-425.5),(279,-424.5),(274,-428),(273,-434),(277,-440),(283,-441),(288,-437)],(280,-429.6),[(1.,None,0),(1.,g+4,.8),(.86,30.,.8),(.62,33.2,.8),(.4,35.6,.5),(.17,38.,.3),(.13,40.,.2),(0,41.9,0)],11,jit=.12)
    # Paraffine Paint Co.'s kiosk, Sanborn 'Roofing Exhibit' (f158): shape and signs from UO PH037 00488, heights from wash
    K=[np.array(p,float) for p in((304.6,-444.8),(301.,-460.6),(285.4,-457.),(289.,-441.2))];cu,cv=np.mean(K,0);F0=30.4;pl=[np.array((cu,cv))+(p-(cu,cv))*1.16 for p in K]
    in_=lambda f:[np.array((cu,cv))+(p-(cu,cv))*f for p in K]
    m.poly('board',[(p[0],F0,p[1]) for p in pl],two_sided=True)
    for f,y0_,y1,mt in((1.04,42.9,43.7,'trim'),(.98,42.4,42.9,'trim'),(.9,40.5,42.4,'stucco')):
        q=in_(f);m.poly(mt,[(p[0],y1,p[1]) for p in q],two_sided=True);m.poly('shade',[(p[0],y0_,p[1]) for p in q],two_sided=True)
        for a,b in zip(q,q[1:]+q[:1]): Line(m,a,b).face(mt,R4(0,math.dist(a,b),y0_,y1),0)
    for a,b in zip(pl,pl[1:]+pl[:1]): Line(m,a,b).face('stucco',R4(0,math.dist(a,b),min(gz(*a),gz(*b))-1.5,F0),0)
    q=in_(.86)
    for i,(a,b) in enumerate(zip(q,q[1:]+q[:1])):
        z=Line(m,a,b);o=1 if z.nn@((a+b)/2-(cu,cv))>0 else -1;z=z if o>0 else Line(m,b,a);S=z.L
        for x in(0,S): z.box('trim',x-.65,x+.65,F0,40.5,-.65,.65);z.box('trim',x-.95,x+.95,39.8,40.5,-.95,.95)
        for x in np.arange(1.2,S,1.9): z.box('trim',x-.18,x+.18,41.,42.3,.35,.62)
        for k in((-.4,S*.36),(S*.64,S+.4)) if i!=2 else((-.4,S+.4),): z.box('stucco',*k,F0,33.1,-1.1,.35);z.box('trim',k[0]-.2,k[1]+.2,33.1,33.5,-1.4,.7)
        if i==2:                                                         # back wall with the posters
            z.box('siding',.6,S-.6,33.5,40.5,-.3,.1);[(z.box('trim',x-2.4,x+2.4,35.4,38.8,-.42,-.3),z.box('lead',x-2.1,x+2.1,35.7,38.1,-.5,-.42)) for x in(S*.28,S*.72)]
        else:
            z.box('trim',S*.24,S*.76,37.6,39.2,.1,.3);line(z,'THE PARAFFINE PAINT CO.',S/2,38.75,.5,.33,'mural',wide=S*.46);line(z,'P & B',S/2,38.,.55,.33,'mural',wide=1.8)
            for x in(1.95,S-1.95):
                for y in np.arange(35.,40.2,.86): z.box('trim',x-1.15,x+1.15,y,y+.62,.1,.25)
        if i==0: z.box('dark',1.2,S-1.2,40.7,42.2,.62,.7);line(z,'MALTHOID ROOFING',S/2,41.75,.75,.74,'trim',wide=S*.72);line(z,'NEVER LEAKS',S/2,40.95,.6,.74,'trim',wide=S*.38)
    lathe(m,'dark',(cu,cv),[(7.5,43.7)]+[(7.5*math.cos(t),43.7+7.3*math.sin(t)) for t in np.linspace(.12,1.46,11)]+[(.9,51.),(.85,52.),(1.25,53.2),(1.,53.4),(0,53.5)],28)
    # hut on its own platform at the lake edge of the Esplanade
    m.box('board',2.,15.2,18.,21.1,-392.9,-374.7);m.box('trim',4.5,12.6,21.1,24.4,-386.6,-378.2);m.box('board',4.7,12.4,24.4,28.4,-386.4,-378.4)
    E=[(16.,28.3,-374.2),(16.,28.3,-393.),(.6,28.3,-393.),(.6,28.3,-374.2)];A,B=(8.3,32.2,-381.6),(8.3,32.2,-385.6)
    for p in((E[0],E[1],B,A),(E[1],E[2],B),(E[2],E[3],A,B),(E[3],E[0],A)): m.poly('roofs',list(p),two_sided=True)
    m.poly('shade',E,two_sided=True)
    for u in(14.6,): 
        for v in(-375.2,-392.4): m.box('trim',u-.25,u+.25,21.1,25.4 if v<-380 else 25.4,v-.25,v+.25)
    for y in(23.2,25.): m.box('trim',14.5,14.7,y,y+.2,-378.2,-375.2);m.box('trim',14.5,14.7,y,y+.2,-392.4,-386.6)
    for u in(3.,14.):
        for v in(-376.,-391.6): m.box('board',u-.4,u+.4,14,28.3 if u<4 else 18.2,v-.4,v+.4)
def build(m,gz):
    n0=0
    for f in(ground,seats,palace,marks,library,campanile,columns,bridge,backset,pit):
        f(m);n1=sum(c[2] for c in m._count.values());print(f.__name__,n1-n0);n0=n1
    for c,an,L in(((193,246.6),.65,17.),((168,240.5),1.93,16.),((94,246.5),2.53,17.),((80,252.6),2.53,17.)): gondola(m,c,an,L)
    outside(m,gz);grotto(m,gz);tozier(m);pumphouse(m,gz);neighbours(m,gz)

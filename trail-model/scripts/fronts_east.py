"""Bridge end, east row: Bismarck Cafe, Gay Paree, Cafe de la Paix, Jabour's. Dimensions from the matched photos (README, stage 2)."""
import math,json
from pathlib import Path
from kit import *
import plan as P
d=json.loads((Path(__file__).resolve().parents[1]/'data/fitted_dims.json').read_text())
KT,PF,JB,BT=d['KT'],d['PF'],d['JB'],77.
def bismarck(m):
    N,W=-452.6,-63.2;E=-164.8;S=-385.1;D=30.;C=43.5;Rf=45.2;w=NORTH(m,N);q=WEST(m,W);e=Wall(m,'z',E,-1)
    nv=[-164.2,-151.7,-137.4,-123.7,-121.7,-107.6,-105.6,-91.3,-77.1,-63.8];wu=[-439.,-425.7,-412.5,-399.7,-385.8]
    def col(u,v,r=.5): m.box('trim',u-r,u+r,D,C-.4,v-r,v+r);m.box('trim',u-r-.18,u+r+.18,D,D+3.1,v-r-.18,v+r+.18);m.box('trim',u-r-.25,u+r+.25,C-1.3,C-.4,v-r-.25,v+r+.25)
    for v in nv: col(N+.6,v)
    for u in wu: col(u,W-.6);col(u,E+.6)
    for k,(a,b) in((w,(E,W)),(q,(N,S)),(e,(N,S))):                       # beam, cornice with dentils, balustrade
        k.box('trim',a,b,C-.5,C+.7,-1.1,0);k.box('trim',a-1.2*(k is not e),b+1.2*(k is w),C+.7,Rf-.4,-1.1,.8);k.box('trim',a-1.7*(k is w),b+1.7*(k is w),Rf-.4,Rf+.05,-1.1,1.6)
        n=int((b-a)/1.1);[k.box('trim',a+i*1.1,a+i*1.1+.5,C+.75,C+1.15,.8,1.15) for i in range(n)]
    def bal(k,pts):
        for a,b in zip(pts[:-1],pts[1:]):
            rail(k,a+.4,b-.4,Rf,48.4,-.3);c=(a+b)/2
            for sg in(1,-1): k.solid('trim',[(c-1.4,Rf+.4+(2.6 if sg<0 else 0)),(c-1.15,Rf+.4+(2.6 if sg<0 else 0)),(c+1.4,Rf+.4+(2.6 if sg>0 else 0)),(c+1.15,Rf+.4+(2.6 if sg>0 else 0))],-.42,-.12)
        for a in pts: k.box('trim',a-.42,a+.42,Rf,48.9,-.72,.12);k.box('trim',a-.6,a+.6,48.9,49.2,-.9,.3)
    bal(w,[E+.4,-151.7,-137.4,-124]);bal(w,[-105.3,-91.3,-77.1,W-.4]);bal(q,[N+.4,*wu[:-1],S-.6]);bal(e,[N+.4,*wu[:-1],S-.6])
    w.solid('trim',[(-124.9,Rf),(-104.4,Rf),(-114.65,51.)],-1.2,1.9);w.face('siding',[(-122.3,Rf+.6),(-107,Rf+.6),(-114.65,49.8)],1.94);lathe_c=(-114.65,47.2);w.box('trim',-115.5,-113.8,46.4,48.1,1.94,2.1);pole(m,(N+2,-114.65),49,61,mat='trim')
    # dining room behind an 11 ft veranda on three sides
    a,b,c=N+11,E+11,W-11
    for k,s0,s1,cx in((NORTH(m,a),b,c,[b+5+i*7.7 for i in range(10)]),(WEST(m,c),a,S,[a+5+i*7.6 for i in range(7)]),(Wall(m,'z',b,-1),a,S,[a+5+i*7.6 for i in range(7)])):
        dr={4,5} if k.axis=='x' else {3};panel(k,'siding',rect(s0,s1,D,C),[rect(s-1.7,s+1.7,D,D+8.6) if i in dr else rect(s-1.9,s+1.9,D+2.6,D+9.2) for i,s in enumerate(cx) if s<s1-2],thick=.5)
        for i,s in enumerate(cx):
            if s<s1-2 and i not in dr: window(k,s,D+2.6,3.8,6.6,-.3,(3,4))
    m.poly('roof',[(N,C,E),(S,C,E),(S,C,W),(N,C,W)],two_sided=True)
    ad=('awnA_day','awnB_day');awning(q,N+.8,S-.4,C-.1,.3,37.7,6.,mats=ad);awning(w,-104.8,W-.8,C-.1,.3,37.7,6.,mats=ad)      # rolled up in the night picture (b228 00134): the viewer hides *_day at night
    # the two bell turrets
    for t in(('bis_t1',-149.8),('bis_t2',-79.1)):
        cc=(-435.,t[1]);A=[math.pi/8+math.pi/4*i for i in range(8)];p=[(cc[0]+7.1*math.cos(x),cc[1]+7.1*math.sin(x)) for x in A]
        for i in range(8):
            u,v=p[i];m.cyl('trim',(u,Rf,v),(u,59.2,v),.5,seg=8,cap=None);u2,v2=p[(i+1)%8];L=math.hypot(u2-u,v2-v);f=lambda s,y:(u+(u2-u)*s/L,y,v+(v2-v)*s/L);r=L/2-.5
            top=[(L/2-r*math.cos(math.pi*j/12),56.+r*math.sin(math.pi*j/12)) for j in range(13)]
            for (s0,y0),(s1,y1) in zip(top[:-1],top[1:]): m.poly('trim',[f(s0,y0),f(s1,y1),f(s1,59.4),f(s0,59.4)],two_sided=True)
            for s in(0,L-.5): m.poly('trim',[f(s,55),f(s+.5,55),f(s+.5,59.4),f(s,59.4)],two_sided=True)
            for yy in(48.2,45.7): m.poly('trim',[f(0,yy),f(L,yy),f(L,yy+.35),f(0,yy+.35)],two_sided=True)
            for j in range(1,7): s=L*j/7;m.poly('trim',[f(s-.09,46),f(s+.09,46),f(s+.09,48.2),f(s-.09,48.2)],two_sided=True)
        lathe(m,'trim',cc,[(7.1,59.2),(7.7,59.4),(7.7,60.8),(9.,61.1),(9.7,61.5),(9.7,61.9)],8,math.pi/8);lathe(m,'dome',cc,[(9.6,61.9),(8.1,63.6),(7.2,66.2),(6.6,69.2),(5.6,72.4),(3.9,75.1),(1.8,76.6),(0,BT)],16,math.pi/8);m.cyl('floor',(cc[0],61.7,cc[1]),(cc[0],61.8,cc[1]),9.2,seg=8,cap='floor')
        for x in A:
            pr=[(9.7,62.),(8.2,63.7),(7.3,66.3),(6.7,69.3),(5.7,72.5),(4.,75.2),(1.8,76.7)]
            for (r0,y0),(r1,y1) in zip(pr[:-1],pr[1:]): m.cyl('trim',(cc[0]+r0*math.cos(x),y0,cc[1]+r0*math.sin(x)),(cc[0]+r1*math.cos(x),y1,cc[1]+r1*math.sin(x)),.1,seg=4,cap=None)
        pole(m,cc,BT-.3,BT+13,'us',L=5.)
    # raised middle with its strip of windows, hipped roof, roof sign
    x0,x1,z0,z1=-422.1,-398.6,-136.8,-93.3;ey=57.6
    for k,s0,s1,n in((NORTH(m,x0),z0,z1,12),(WEST(m,z1),x0,x1,6),(Wall(m,'z',z0,-1),x0,x1,6)):
        for i in range(n): window(k,s0+(s1-s0)*(i+.5)/n,50.3,2.4,5.2,0,(2,2))
    o=3.;q4=[(x0-o,z0-o),(x1+o,z0-o),(x1+o,z1+o),(x0-o,z1+o)];r0,r1=(-410.35,-125.),(-410.35,-105.)
    for a,b,rr in((q4[0],q4[3],(r1,r0)),(q4[1],q4[2],(r1,r0)),(q4[0],q4[1],(r0,)),(q4[3],q4[2],(r1,))): m.poly('roof',[(a[0],ey,a[1]),(b[0],ey,b[1]),*[(r[0],64.3,r[1]) for r in rr]],two_sided=True);m.cyl('trim',(a[0],ey,a[1]),(b[0],ey,b[1]),.35,seg=4,cap=None)
    s=NORTH(m,-410.6);s.box('dark',-124.2,-105.8,65.,69.8,-.2,.2);line(s,'BISMARCK CAFE',-115,67.4,2.6,.24,'gold',16.5);[m.cyl('wood',(-410.5,63.5,v),(-410.5,70,v),.15,seg=5,cap=None) for v in(-124.4,-105.6)]
    # kitchen block: cornice, blind windows to the street, windows over the veranda roof, roof sign
    k=WEST(m,W);k.box('trim',S-1.4,-360.1,KT-1.,KT+.1,0,1.5);n=NORTH(m,S);n.box('trim',E,W+1.5,KT-1.,KT+.1,0,1.5)
    for u in(-380.6,-374.8,-368.4):
        for y in(33.,46.6): k.box('siding',u-1.3,u+1.3,y,y+7.6,0,.12);k.box('trim',u-1.5,u+1.5,y+7.6,y+7.95,0,.3)
    for v in(-159,-153.5,-148,-87.5,-82,-73.5,-67.5): window(n,v,48.3,2.7,6.2,0,(2,2))
    k=WEST(m,W-.8);k.box('dark',-381.3,-361.,KT+.5,63.2,-.25,.15);line(k,'BISMARCK RESTAURANT',-371.1,KT+3.,2.4,.2,'trim',19.);m.cyl('ebony',(-384.,KT,-70.5),(-384.,63.,-70.5),.45,seg=10,cap='ebony');m.cyl('ebony',(-384.,63.4,-70.5),(-384.,64.,-70.5),.95,seg=10,cap='ebony')
    # the beer garden's arcade towards the bridge
    a=NORTH(m,N);panel(a,'stucco',rect(-207.3,-165.2,D,43.6),[arch(c,4.25,D,36.8) for c in(-202.6,-192.1,-181.5,-170.9)],thick=1.2,back='stucco');a.box('trim',-207.8,-165.2,43.6,44.3,-1.7,.5)
def paree(m):
    v=-62.;w=WEST(m,v);D=30.;T=62.3
    for a,b,nc in((-353.2,-344.7,-350.6),(-313.2,-302.2,-307.7)):
        c=nc;panel(w,'stucco',rect(a,b,D,T),[arch(c,2.35,D,34.8),arch(c,.85,43.6,47.7,n=10)],thick=2.4);w.face('dark',[(c-.9,43.5),(c+.9,43.5),(c+.9,48.7),(c-.9,48.7)],-2.3)
        for s in(a,b): sg=1 if s==b else -1;m.poly('stucco',[(s,D,v),(s,D,-68.5),(s,T,-68.5),(s,T,v)],two_sided=True)
        ring(w,'stucco2',c,.85,47.7,0,.35,.45,n=12);w.box('stucco2',c-2.6,c+2.6,42.3,43.1,0,1.5);w.box('stucco2',c-2.1,c+2.1,41.4,42.3,0,1.1);w.box('stucco2',c-1.4,c+1.4,40.5,41.4,0,.7)
        mid=(a+b)/2;m.box('stucco2',a-.9,b+.9,T,T+.5,-69,v+.9);m.box('stucco2',a-1.4,b+1.4,T+.5,T+1.2,-69.3,v+1.4);m.box('stucco2',a,b,T+1.2,T+2.6,-68.5,v)
        m.box('stucco2',a-.9,b+.9,T+2.6,T+3.1,-69,v+.9);m.box('stucco2',a+.3,b-.3,T+3.1,T+3.9,-68.2,v-.3);m.box('stucco2',a+1.4,b-1.4,T+3.9,66.9,-67.6,v-1.1)
        # garland band under the upper cornice, and the cornice's row of bulbs, front and sides (LoC stereograph 1s46435)
        for k,s0,s1 in((w,a,b),(Wall(m,'x',a,-1),-68.5,v),(Wall(m,'x',b,1),-68.5,v)):
            n=round((s1-s0)/2.1)
            for i in range(n):
                q=s0+(s1-s0)*(i+.5)/n;P=[(q+.85*t,T+2.2-.55*(1-t*t)) for t in np.linspace(-1,1,9)]
                for p0,p1 in zip(P[:-1],P[1:]): m.cyl('stucco2',k.P(*p0,.04),k.P(*p1,.04),.09,seg=4,cap=None)
            bulbs(k,[(t,T+2.85) for t in np.linspace(s0-.5,s1+.5,round((s1-s0+1)/1.2)+1)],.9)
        bulbs(w,[(c+g*x,y) for g in(-1,1) for x,y in((.8,45.6),(.8,47.),(.62,48.2))],.3)      # the window's bulbs, on short brackets
        for g in(-1,1):
            for x,y in((.8,45.6),(.8,47.),(.62,48.2)): m.cyl('trim',w.P(c+g*(x+.3),y,0),w.P(c+g*x,y,.32),.05,seg=4,cap=None)
        m.box('stucco2',mid-.8,mid+.8,66.9,67.6,-65.6,-64);lathe(m,'stucco2',(mid,-64.8),[(1.65*math.sin(t),69.1-1.65*math.cos(t)) for t in[math.pi*i/10 for i in range(11)]],14)
        bulbs(w,[(s,y) for s in(a+.35,b-.35) for y in range(32,62,2)],0)
    r=WEST(m,-64.8);c=-328.95;x0,x1=-344.7,-313.2;hw=11.9;sp=53.;ri=8.6
    top=[(x0,59.6)]+[(c+(hw+3.4)*math.cos(math.pi*(1-i/24)),sp+(ri+3.4)*math.sin(math.pi*(1-i/24))) for i in range(3,22)]+[(x1,59.6)]
    panel(r,'stucco',Polygon([(x0,D),*top,(x1,D)][::1]),[rect(x0+1.4,x1-1.4,D,39.9),arch(c,hw,sp,sp,ri,28),arch(c+.6,3.4,45.7,46.6,rise=3.4,n=14)],thick=1.)
    ring(r,'stucco2',c,hw,sp,0,1.3,1.6,ri,30);ring(r,'stucco2',c,hw+2.4,sp,0,.6,1.,ri,30);r.box('stucco2',c-hw-.4,c+hw+.4,sp-1.,sp,0,1.)
    b=WEST(m,-68.);tri(b,'shade',arch(c,hw+.5,sp-1,sp,ri+.4,28),0);k=WEST(m,-66.6);tri(k,'stucco',arch(c,hw-.2,sp,sp,4.4,28),0)      # shadowed niche, a light conch in its lower half
    arctext(b,'GAY PAREE',lambda t:(c+t,57.7+3.4*(1-(t/9.5)**2)*.62),2.3,.1,'gold',1,15.5);WEST(m,-65.9).face('dark',[(c-3,45.6),(c+4.2,45.6),(c+4.2,50.4),(c-3,50.4)])
    bulbs(r,arcpts(c,hw+.8,sp,ri+.8,34),1.3);bulbs(r,arcpts(c+.6,3.4,46.6,3.4,11),.05);m.box('dark',x0+1.4,x1-1.4,D,40,-71.9,-71.8);r.box('wood',x0+1.4,x1-1.4,D,D+.6,-1,3.);r.box('trim',x0+1,x1-1,39.9,40.6,0,.7)
def paix_hall(m):
    """The room behind the middle opening, read off UO PH037 b225 00645 (60 px a foot at the front; depths by assuming the camera 35 ft off): a splayed wall with a door
    each side, three arches along each side of the hall, all edged with bulbs, three shaded pendants. What the men hide is assumed."""
    c,D,f,B=-275.2,30.,-64.4,-108.;m.box('floor',c-12,c+12,D,D+.1,B,f);m.box('dark',c-14,c+14,46.3,46.5,B,f)
    for g in(-1,1):
        P=lambda t,y,o=0.:(c+g*(12-1.7*t-o*.97),y,f-6.7*t+o*.25)      # the splay: t 0 at the front, 1 at the hall; o out of the wall
        q=lambda mat,t0,t1,y0,y1,o=0.:m.poly(mat,[P(t0,y0,o),P(t1,y0,o),P(t1,y1,o),P(t0,y1,o)],two_sided=True)
        q('stucco',0,1,D,46.4);q('ebony',.2,.9,D,41.7,.04);q('dark',.28,.82,D,41.2,.08)
        for t,y in [(t,y) for t in(.24,.86) for y in np.arange(36.,41.2,1.2)]+[(t,41.5) for t in np.linspace(.24,.86,6)]: x=P(t,y,.2);m.box('bulb',x[0]-.12,x[0]+.12,y-.12,y+.12,x[2]-.12,x[2]+.12)
        k=Wall(m,'x',c+g*10.3,-g);bay=(f-6.7-B)/3;vs=[f-6.7-bay*(i+.5) for i in range(3)];r=bay/2-.45
        panel(k,'ebony',rect(B,f-6.7,D,46.4),[arch(v,r,D,40.9,2.8) for v in vs],thick=.5)
        for v in vs: bulbs(k,arcpts(v,r+.12,40.9,2.92,11)+[(v+h*(r+.12),y) for h in(-1,1) for y in(39.9,38.7,37.5)],.04,r=.1)
        m.box('dark',c+g*13.4-.05,c+g*13.4+.05,D,46.4,B,f-6.7)
        m.box('band',c+g*3.1-.35,c+g*3.1+.35,D,46.3,B,B+.6)
        for y in(38.4,39.6,40.8): [m.box('bulb',x-.1,x+.1,y-.1,y+.1,B+.6,B+.8) for x in(c+g*3.1-.3,c+g*3.1+.3)]
        m.poly('gold',[(c+g*7.4+1.*math.cos(t),39.+2.6*math.sin(t),B+.1) for t in np.linspace(0,2*math.pi,21)[:-1]],two_sided=True)      # the painted ovals
    for u in(c-7.7,c,c+7.7): m.cyl('ebony',(u,46.3,f-1.5),(u,41.75,f-1.5),.03,seg=4,cap=None);lathe(m,'trim',(u,f-1.5),[(.45,41.3),(.12,41.75)],10);m.box('bulb',u-.14,u+.14,41.05,41.33,f-1.64,f-1.36)
def paix(m):
    w=WEST(m,-61.8);a,b=-301.3,-249.4;D=30.;T=PF;pil=[(a,-299.7),(-292.4,-287.2),(-263.2,-258.),(-251.2,b)]
    low=rect(a,b,D,44.4);panel(w,'stucco',low,[rect(p[1],q[0],D,43.8) for p,q in zip(pil[:-1],pil[1:])],thick=2.6)
    w.box('ebony',a,b,44.4,46.6,-2.6,.5);w.box('ebony',a,b,46.6,47.1,-2.6,1.1);w.box('ebony',a,b,47.1,49.2,-2.6,.2)      # sign band, ledge with lamps, parapet of the upper room
    for s0,s1 in((a,-299.9),(-290.,-287.),(-263.,-260.),(-250.8,b)): w.box('ebony',s0,s1,49.2,55.6,-2.6,.1)
    w.box('ebony',a,b,55.6,57.3,-2.6,.3);w.box('ebony',a-.4,b+.2,57.3,T,-2.6,1.5);[w.box('ebony',s,s+.3,56.3,57.3,.3,1.3) for s in np.arange(a+.5,b,2.1)]
    line(w,'CAFÉ DE LA PAIX',-275.2,45.5,1.35,.54,'gold',21.);line(w,"H. WEINHARD'S BEER.",-294.4,45.4,.75,.54,'gold',11.);line(w,"H. WEINHARD'S BEER.",-255.8,45.4,.75,.54,'gold',11.)
    bulbs(w,[(s,57.6) for s in np.arange(a+1,b,1.35)],1.5)                                    # the same row along the upper cornice (day close-up)
    bulbs(w,[(s,46.85) for s in np.arange(a+1,b,1.35)],1.1);m.box('dark',a+.5,b-.5,47.2,57,-76,-75.9);m.box('floor',a,b,46.6,46.9,-76,-64.4);[m.box('dark',x,y,D,46.6,-90,-89.9) for x,y in((a+.5,-288.6),(-261.8,b-.5))];m.box('dark',-288.7,-261.7,D,46.5,-108.1,-108)
    for p,q in((-299.7,-292.4),(-287.2,-263.2),(-258.,-251.2)): awning(w,p,q,43.7,.15,42.1,.9,1.1);
    paix_hall(m)
    for s in(-300.5,-289.8,-260.6,-250.3): w.box('dark',s-.55,s+.55,33.6,35.4,0,.08)
    # the two roof domes
    for cu,cv,r,ft in DOMES: lathe(m,'dome',(cu,cv),[(r+.5,T-.2),(r+.5,T+1.)]+[(r*math.cos(t),T+1.+(ft-T-1.)*math.sin(t)) for t in[math.pi/2*i/9 for i in range(10)]],24);pole(m,(cu,cv),ft-.2,ft+14,'us',L=5.5)
DOMES=[(-301.,-72.,9.6,67.8),(-259.,-69.5,7.3,66.)]
def jabour(m):
    w=WEST(m,-61.8);a,b=-249.4,-170.5;c=(a+b)/2;D=30.;hw=27.;sp=47.;ri=17.
    prof=[(a,67.5),(a+9,67.9),(a+14,69.),(a+20,70.7),(a+27,72.),(c,72.5)];prof=prof+[(2*c-s,y) for s,y in prof[-2::-1]]
    panel(w,'stucco',Polygon([(a,D),*prof,(b,D)]),[arch(c,hw,D,sp,ri,40)],thick=1.)
    for (s0,y0),(s1,y1) in zip(prof[:-1],prof[1:]):
        for k0,k1,o in((-2.3,-1.7,.5),(-1.7,-.9,1.),(-.9,-.3,1.5),(-.3,.25,1.9)): w.solid('stucco2' if o!=1. else 'stucco',[(s0,y0+k0),(s1,y1+k0),(s1,y1+k1),(s0,y0+k1)],-1.,o)
    ring(w,'stucco2',c,hw,sp,0,.9,.9,ri,44);ring(w,'stucco2',c,hw+.9,sp,0,.5,.7,ri,44);bulbs(w,arcpts(c,hw+.5,sp,ri+.5,60),.9,r=.17)
    bulbs(w,[(s,np.interp(s,[p[0] for p in prof],[p[1] for p in prof])-1.3) for s in np.arange(a+.8,b-.5,1.5)],1.);bulbs(w,[(s,y) for s in(a+.35,b-.35) for y in np.arange(48.6,64.9,1.8)],0)      # under the cornice, and up both edges above the piers
    arctext(w,"JABOUR'S TRAINED WILD ANIMAL ARENA",lambda t:(c+t*.985,66.7-7.4*(t/32.5)**2),3.1,.06,'ebony',1,66.)
    for s,sg in((a,1),(b,-1)):
        x0,x1=sorted((s,s+12.4*sg));m.box('stucco',x0,x1,D,45.9,-72.5,-61.75);w.box('stucco2',x0-.5*(sg<0),x1+.5*(sg>0),45.9,46.6,-10.,.6);w.box('stucco2',x0-.9*(sg<0),x1+.9*(sg>0),46.6,47.5,-10.,1.1)
        w.box('stucco2',x0+1.2,x1-1.2,31.,45.1,.05,.35);w.box('trim',x0+2.,x1-2.,31.8,44.3,.3,.45);cc=(x0+x1)/2;W_=x1-x0-5.2
        T=(("ANIMAL KINGDOM",1.05),("150 FEROCIOUS",.8),("WILD BEASTS",1.25),("FROM MANY JUNGLES",.75),("DIFFICULT",1.3),("PARADOXICAL",1.),("CIRCUS",.8),("MAXIMUS.",.8)) if sg>0 else (("THE WONDERFUL",.8),("150 ACTORS",1.2),("FROM THE",.75),("HIPPODROME",1.2),("OF PARIS",.75),("GREATEST",1.),("ANIMAL SHOW",1.2),("ON EARTH",1.))
        y=43.5
        for t,h in T: y-=h;line(w,t,cc,y+h/2,h*.92,.5,'red' if h>1.15 else 'ebony',min(W_,len(t)*h*.72));y-=.42
    # painted jungle behind the arch, cages, band balcony over the door
    k=WEST(m,-72.5);k.face('mural',[(c-hw-.3,D),(c+hw+.3,D),(c+hw+.3,66.7),(c-hw-.3,66.7)],0);hill=[(c-hw-.2,43.6),(c-20,47.6),(c-12,51.),(c-4,53.),(c+4,53.),(c+12,51.),(c+20,47.6),(c+hw+.2,43.6)];k.face('sand',[(c-hw-.2,D),(c+hw+.2,D),*hill[::-1]],.1)
    k.box('stucco',c-hw,c+hw,D,42.,.1,.9);k.box('stucco2',c-hw,c+hw,42.,42.5,.1,1.3);bulbs(k,[(s,43.9+9.2*(1-((s-c)/hw)**2)) for s in np.linspace(c-hw+1,c+hw-1,38)],.12)
    rng=np.random.default_rng(5)
    for s,y,h in((c-21,45.5,6.5),(c-17,47,3.5),(c-13.5,48.5,3),(c-9,50,6),(c-7,50.5,5),(c+13,48.5,4),(c+17,47.5,5.5),(c+21,46,6)):   # palms
        k.box('jungle',s-.14,s+.14,y,y+h,.05,.12)
        for t in np.linspace(-.5,math.pi+.5,9): L=h*.42*rng.uniform(.8,1.2);p=[(s,y+h),(s+L*.5*math.cos(t)-.1*math.sin(t),y+h+L*.5*math.sin(t)*.7+.25),(s+L*math.cos(t),y+h+L*math.sin(t)*.55-.5),(s+L*.5*math.cos(t)+.1*math.sin(t),y+h+L*.5*math.sin(t)*.7-.15)];k.face('jungle',p,.12)
    for x0,x1 in((c-hw,-224.9),(-195.,c+hw)):
        z=.9;o=2.4;k.box('stucco',x0,x1,D,34.6,z,o);k.box('dark',x0+.2,x1-.2,34.6,41.6,z,o-.3);k.box('stucco2',x0-.2,x1+.3,41.6,42.5,z,o+.4);k.box('trim',x0,x1,34.6,34.95,o-.3,o+.2)
        for s in np.arange(x0+.3,x1,.42): k.box('ebony',s-.04,s+.04,34.9,41.6,o-.25,o-.12)
        for y in(37.2,39.5): k.box('ebony',x0,x1,y-.05,y+.05,o-.28,o-.1)
        for s in(x0+.2,(x0+x1)/2,x1-.2): k.box('trim',s-.17,s+.17,34.6,41.6,o-.4,o)
        for s in(x0+.6,(x0+x1)/2,x1-.6): m.cyl('ebony',(s,D,-72.5+o+4),(s,D+3.2,-72.5+o+4),.09,seg=5,cap=None)
        k.box('ebony',x0+.6,x1-.6,D+3.05,D+3.2,o+3.93,o+4.07)
    k.face('dark',[(-214.7,D),(-205.2,D),(-205.2,40.6),(-214.7,40.6)],.93);k.box('stucco2',-215.6,-214.6,D,40.9,.9,1.2);k.box('stucco2',-205.3,-204.3,D,40.9,.9,1.2);k.box('stucco2',-215.6,-204.3,40.,40.9,.9,1.2)
    k.box('stucco2',c-10.6,c+10.6,42.,42.8,.9,4.);k.box('stucco2',c-10.,c+10.,41.2,42.,.9,3.4);[k.box('stucco2',s-.6,s+.6,38.,41.3,.9,2.2) for s in(c-9.2,c+9.2)]
    rail(k,c-10.3,c+10.3,42.8,46.,3.7,'ebony',.55)
    for s in(c-10.3,c+10.3): m.box('ebony',s-.1,s+.1,45.75,46,-71.5,-68.8);[m.box('ebony',s-.06,s+.06,42.8,45.8,z-.06,z+.06) for z in np.arange(-71.4,-68.8,.6)]
    tri(k,'dark',arch(c,6.8,42.8,46.2,5.4),1.);ring(k,'stucco2',c,6.8,46.2,.9,1.4,.8,5.4);n=30                                      # hooded awning
    for i in range(n):
        s0,s1=[c-10.2+20.4*j/n for j in(i,i+1)];mt='awnA' if i%2 else 'awnB';prv=None
        for j in range(5):
            t=math.pi/2*j/4;q=lambda s:k.P(c+(s-c)*(.80+.20*math.sin(t)),52.6-2.4*(1-math.cos(t))-.5*((s-c)/10)**2,1.+3.4*math.sin(t));cur=(q(s0),q(s1))
            if prv: m.poly(mt,[prv[0],prv[1],cur[1],cur[0]],two_sided=True)
            prv=cur
        m.poly(mt,[prv[0],prv[1],(prv[1][0],prv[1][1]-.8,prv[1][2]),(prv[0][0],prv[0][1]-.8,prv[0][2])],two_sided=True)
    for i in range(9):
        s=a+5+(b-a-10)*i/8;y=np.interp(s,[p[0] for p in prof],[p[1] for p in prof]);m.cyl('wood',(s,y,-61),(s+.4,y+5,-60.2),.09,seg=4,cap=None)
        for j in range(5): m.poly('red' if j%2==0 else 'trim',[(s+.4,y+4.9-j*.42,-60.2),(s+3.6,y+4.7-j*.42,-59.8),(s+3.6,y+4.28-j*.42,-59.8),(s+.4,y+4.48-j*.42,-60.2)],two_sided=True)
def build(m): bismarck(m);paree(m);paix(m);jabour(m)

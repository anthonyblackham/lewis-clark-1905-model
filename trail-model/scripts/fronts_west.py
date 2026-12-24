"""Bridge end, west row: Deutsches Haus, Haunted Swing, candy shop, Trip to Siberia. Dimensions from the matched photos (README, stage 2)."""
from kit import *
V=-.1
def haus(m):
    D=30.;N=-454.5;S=-381.1;Wv=142.3;F2=40.6;R0=53.4;R1=55.
    n=NORTH(m,N);e=EAST(m,V);w=Wall(m,'z',Wv,1)
    cn=[.5,16.,30.5,45.,59.,73.,87.,101.,115.,128.5,141.8]
    def deck(k,a,b,cs,solid):
        k.box('trim',a,b,F2-1.1,F2+.3,-1.,.25);k.box('trim',a,b,R0-1.,R0,-1.,.1)
        for s in cs: k.box('trim',s-.42,s+.42,D,R0-1,-.95,-.1);k.box('trim',s-.6,s+.6,D,D+2.6,-1.1,.05);k.box('trim',s-.62,s+.62,R0-1.7,R0-1,-1.15,.1);k.box('trim',s-.62,s+.62,F2-1.6,F2-1.1,-1.15,.1)
        for p,q in zip(cs[:-1],cs[1:]):
            if solid: k.box('siding',p+.4,q-.4,F2+.3,43.6,-.6,-.35);k.box('trim',p+.4,q-.4,43.6,43.9,-.75,-.2)
            else: rail(k,p+.4,q-.4,F2+.3,43.9,-.5,gap=.7)
            for s,g in((p+.42,1),(q-.42,-1)): k.solid('trim',[(s,R0-1),(s+g*2.2,R0-1),(s,R0-3.4)],-.6,-.4)                                 # brackets
    deck(n,V,Wv,cn,False);ce=[N+.6,-441.5,-428.5,-411.,-398.,S+.5];deck(e,N,S,ce,True)
    bulbs(e,[(u,F2-.4) for u in np.arange(S-.9,N+.5,-1.9)],.25)     # the row along the street side's deck beam (Reid no. 15); no photo resolves the bridge side
    m.box('floor',N,S,F2-.3,F2+.28,V+.3,11.9);m.box('floor',N,-442.6,F2-.3,F2+.28,11.9,Wv);m.box('floor',-442.6,-402.8,F2-.3,F2+.28,130.,Wv)
    # roof edge
    for a,b,c,f in((N-1.8,S,V-1.8,V+.4),(N-1.8,-402,Wv-.4,Wv+1.8)): m.box('trim',a,b,R0,R1,c,f)
    m.box('trim',N-1.8,N+.4,R0,R1,V-1.8,Wv+1.8)
    # the street side is closed below from the entrance on, with small-paned windows
    lo=WEST(m,V+.9);k=EAST(m,V+.7);panel(k,'siding',rect(-411,S,D,F2-1.1),[rect(s-1.5,s+1.5,33.2,38.2) for s in(-407,-402,-394.5,-389.5,-384.8)],thick=.4)
    for s in(-407,-402,-394.5,-389.5,-384.8): window(k,s,33.2,3.,5.,-.2,(3,3))
    # inner walls: doors and windows on both floors
    i=NORTH(m,-442.7)
    for j,v in enumerate(np.arange(27.5,120,7.4)):
        for f in(D,F2+.3): window(i,v,f+(.2 if j%4==1 else 2.6),3.,(8.2 if j%4==1 else 5.8),0,(2,3))
    i=EAST(m,11.8)
    for j,u in enumerate(np.arange(-430.5,S-2,7.2)):
        for f in(D,F2+.3): window(i,u,f+(.2 if j%3==1 else 2.6),3.,(8.2 if j%3==1 else 5.8),0,(2,3))
    i=Wall(m,'z',Wv,1)
    i.box('siding',-411.4,-401,F2,R0,-.7,0);i.box('siding',-421.4,-401,D,F2,-.7,0)                       # lake side: open bays, then a windowed wall (far)
    for u in(-406.7,-400.8,-386.4): window(i,u,44.2,2.4,5.,.02,(2,2))
    for u in(-416.,-406.7,-400.8,-386.4): window(i,u,33.,2.4,5.2,.02,(2,2))
    i.face('dark',[(-395.,D+.3),(-392.2,D+.3),(-392.2,37.6),(-395.,37.6)],.04)
    for u in(-453.9,-439.5,-425.,-411.6):
        i.box('trim',u-.42,u+.42,D if u<-421 else F2,R0-1,-.85,0);i.box('trim',u-.62,u+.62,R0-1.7,R0-1,-1.,.1)
    i.box('trim',-454.4,-411,F2-1.1,F2+.3,-1.,.2);i.box('trim',-454.4,S,R0-1.,R0,-1.,.1)
    for p0,p1 in((-453.4,-440),(-439,-425.5),(-424.5,-412.1)): rail(i,p0,p1,F2+.3,43.9,-.4,gap=.7);rail(i,p0,min(p1,-421.6),D+.2,33.2,-.4,gap=.7)
    haus_roof(m,N,S)
def haus_roof(m,N,S):
    """Low hipped roof with flared eaves, ridge running back from the street spire over the central hall; canvas skylights on it (west, far, north).
    Two square witch's hats with a gablet on every side (awc2888, far). Ridge height +-1.5 ft; skylight sizes by eye."""
    ub=[N-1.8,-446.,-436.,-417.];us=[S,-388.,-398.,-417.];vb=[144.2,135.,122.,105.];Y=[55.08,55.6,57.1,60.2];E=V-3.
    for k in range(3):
        a,b=k,k+1
        m.poly('roof',[(ub[a],Y[a],E),(ub[a],Y[a],vb[a]),(ub[b],Y[b],vb[b]),(ub[b],Y[b],E)],two_sided=True)
        m.poly('roof',[(us[a],Y[a],E),(us[b],Y[b],E),(us[b],Y[b],vb[b]),(us[a],Y[a],vb[a])],two_sided=True)
        m.poly('roof',[(ub[a],Y[a],vb[a]),(us[a],Y[a],vb[a]),(us[b],Y[b],vb[b]),(ub[b],Y[b],vb[b])],two_sided=True)
    pr=list(zip(ub,Y))+list(zip(us,Y))[::-1][1:]
    m.poly('siding',[(u,y-.1,V-.1) for u,y in pr],two_sided=True)                                     # street gable under the verge
    for (a,ya),(b,yb) in zip(pr[:-1],pr[1:]): m.poly('trim',[(a,ya-.7,E),(b,yb-.7,E),(b,yb+.1,E),(a,ya+.1,E)],two_sided=True);m.poly('trim',[(a,ya-.7,E),(b,yb-.7,E),(b,yb-.7,V),(a,ya-.7,V)],two_sided=True)
    for v0,v1 in((34.,64.),(80.,114.)):                                                                 # skylights, their ends open and dark
        A,B,C=-427.,-416.5,-406.;e,r=60.3,62.1
        for q in([(A,e,v0),(A,e,v1),(B,r,v1),(B,r,v0)],[(C,e,v0),(B,r,v0),(B,r,v1),(C,e,v1)]): m.poly('trim',q,two_sided=True)
        for v in(v0+.5,v1-.5): m.poly('dark',[(A+.5,56.,v),(C-.5,56.,v),(C-.5,e,v),(B,r-.2,v),(A+.5,e,v)],two_sided=True)
        for u in(A+.5,C-.5): m.poly('glass',[(u,56.,v0+.5),(u,56.,v1-.5),(u,e,v1-.5),(u,e,v0+.5)],two_sided=True)
    m.box('lead',-386.4,-385.6,55,60.5,109.6,110.4)                                                    # stove pipe
    hat(m,(-417.5,3.6),4.6,55.,58.4,71.5,[(5.3,0),(4.2,2.2),(2.1,7.6),(.45,12.),(0,13.1)],3.9,'us')
    hat(m,(-450.8,69.5),4.7,54.4,55.6,71.8,[(5.3,0),(3.9,2.6),(2.3,8.2),(.7,12.4),(.25,14.8),(0,16.2)],3.7,None)
def hat(m,c,h,y0,ye,ap,prof,gh,flag):
    cu,cv=c;m.box('siding',cu-h,cu+h,y0,ye,cv-h,cv+h)
    lathe(m,'dome',c,[(r*math.sqrt(2),ye+y) for r,y in prof],4,math.pi/4)
    for du,dv in((1,0),(-1,0),(0,1),(0,-1)):
        P=lambda s,y,o:(cu+du*o-dv*s,y,cv+dv*o+du*s);o=h+.7;w=2.9;b=ye-.5
        m.poly('siding',[P(-w,b,o),P(w,b,o),P(0,ye+gh,o)],two_sided=True)
        for sg in(-1,1):
            m.poly('dome',[P(sg*(w+.7),b-.9,o+.5),P(0,ye+gh+.2,o+.5),P(0,ye+gh+.2,1.5),P(sg*(w+.7),b-.9,h-.6)],two_sided=True)
            m.poly('wood',[P(sg*(w+.7),b-.9,o+.52),P(sg*(w+.7),b-.2,o+.52),P(0,ye+gh+.2,o+.52),P(0,ye+gh-.7,o+.52)],two_sided=True)
    pole(m,c,ap-.4,ap+9,flag,L=4.)
def swing(m):
    w=EAST(m,V);a,b=-381.1,-352.3;D=30.;T=63.8;c=-366.7
    ho=[arch(c,6.9,D,37.4),arch(-356.4,2.15,D,38.4),arch(-377.,2.15,D,38.4)]
    panel(w,'stucco',rect(a,b,D,T),ho+[rect(s-1.35,s+1.35,50.,55.6) for s in(-356.6,-376.8)],thick=.9)
    for cc,r,sp in((c,6.9,37.4),(-356.4,2.15,38.4),(-377.,2.15,38.4)): ring(w,'stucco2',cc,r,sp,0,.35,.7)
    m.box('dark',a+.4,b-.4,D,46,7.9,8.);w.box('stucco2',a,b,T-1.3,T-.7,0,.7);w.box('stucco2',a-.2,b+.4,T-.7,T,-.9,1.3)
    def frame(s0,s1,y0,y1,cut=1.1):
        P=[(s0+cut,y0),(s1-cut,y0),(s1,y0+cut),(s1,y1-cut),(s1-cut,y1),(s0+cut,y1),(s0,y1-cut),(s0,y0+cut)];I=Polygon(P);tri(w,'band',I.difference(I.buffer(-.38,join_style=2)),.1);R=I.buffer(-.19,join_style=2).exterior;n=round(R.length/1.8);bulbs(w,[R.interpolate(i/n,normalized=True).coords[0] for i in range(n)],.1,r=.11)      # beads 1.8 ft apart on all three frames (Reid no. 15)
    frame(-359.9,-353.5,42.6,62.2);frame(-379.9,-373.5,42.6,62.2);frame(-372.6,-360.8,46.2,61.)
    for s in(-356.6,-376.8): window(w,s,50.,2.7,5.6,-.3,(1,4))
    arctext(w,'HAUNTED',lambda t:(c-t*.98,56.6-.62*(t/2.2)**2*.55),2.1,.12,'ebony',-1,10.4);tri(w,'ebony',shapely.geometry.Point(c,53.4).buffer(.85),.12);line(w,'SWING',c,49.7,2.1,.12,'ebony',8.4,-1)
    for cu,cv,r,y0,n in((-357.3,5.6,5.,T,6),(-376.4,5.2,4.1,T,5),(-368.,19.,3.8,T,5)):                                                  # stepped pagoda tops
        for i in range(n):
            q=r*(1-.62*i/(n-1));y=y0+i*1.42;m.box('stucco',cu-q*.8,cu+q*.8,y,y+1.12,cv-q*.8,cv+q*.8);m.box('stucco2',cu-q-.35,cu+q+.35,y+1.12,y+1.42,cv-q-.35,cv+q+.35)
def candy(m):
    w=EAST(m,V);a,b=-352.3,-340.7;c=(a+b)/2;D=30.
    panel(w,'stucco',rect(a,b,D,51.),[rect(a+1,b-1,33.6,39.1)],thick=.6);w.box('stucco2',a,b,50.6,51.2,0,.7);w.box('trim',a+.8,b-.8,45.9,50.3,0,.22);line(w,'NIAGARA FALLS',c,49.,1.3,.26,'red',9.3,-1);line(w,'CANDY KITCHEN',c,47.1,1.3,.26,'red',9.3,-1)
    w.box('glass',a+.8,b-.8,39.4,41.6,0,.25);[w.box('trim',s-.06,s+.06,39.4,41.6,.2,.35) for s in np.arange(a+1.6,b-1,1.1)];w.box('trim',a+.6,b-.6,39.1,39.4,0,.9);w.box('trim',a+.6,b-.6,33.2,33.6,0,1.)
    for s in np.linspace(a+1.2,b-1.2,4): w.box('trim',s-.1,s+.1,33.6,39.1,0,.2)
    for i in range(3): s=a+1.4+i*3.2;w.box('siding',s,s+2.8,30.8,32.8,0,.15)
    m.box('dark',a+.3,b-.3,D,42,6,6.1)
def siberia(m):
    D=30.;f=EAST(m,V);t=EAST(m,V-.55);c=-315.1
    out=Polygon([(-299.4,D),(-299.4,65.5),(-302.4,65.5),(-302.4,62.5),(-306.1,62.5),(-306.1,65.5),(-324.2,65.5),(-324.2,62.5),(-328.,62.5),(-328.,65.5),(-331.,65.5),(-331.,D)])
    panel(f,'stucco',out,[arch(c,10.9,D,44.2,n=36)],thick=1.1)
    for s0,s1,y in((-302.4,-299.4,65.5),(-306.1,-302.4,62.5),(-324.2,-306.1,65.5),(-328.,-324.2,62.5),(-331.,-328.,65.5)): f.box('stucco2',s0-.25,s1+.25,y-.45,y+.12,-1.4,.45)
    ring(f,'stucco2',c,10.9,44.2,0,.35,.9,n=40);bulbs(f,arcpts(c,10.6,44.2,n=34),-.3)
    # recess, inner arch, dark beyond
    b=EAST(m,10.);panel(b,'stucco',rect(-326.2,-304.,D,56.),[arch(c,4.1,D,43.2)],thick=.5);ring(b,'stucco2',c,4.1,43.2,0,.2,.45);bulbs(b,arcpts(c,4.25,43.2,n=18),.2);m.box('dark',c-9,c+9,D,50,19.9,20.)
    for s in(-326.1,-304.1): m.poly('stucco',[(s,D,1.),(s,D,10),(s,56,10),(s,56,1.)],two_sided=True)
    m.poly('stucco',[(-326.2,55.6,1),(-304,55.6,1),(-304,55.6,10),(-326.2,55.6,10)],two_sided=True)
    line(f,'A TRIP TO SIBERIA',c,58.75,2.1,.55,'trim',18.8,-1);line(f,'A TRIP TO SIBERIA',c-.12,58.6,2.25,.2,'ebony',19.2,-1)
    ar=lambda R:(lambda s:(c-R*math.sin(s/R),44.2+R*math.cos(s/R)));arctext(f,'GREAT SIBERIAN. R. R.',ar(12.),1.35,.06,'ebony',-1,22.)
    for s,L in((-301.9,('BATTLE FIELDS','MUKDEN','PORT','ARTHUR')),(-328.3,('MOSCOW','LAKE BAIKAL','URAL','MOUNTAINS'))):
        for i,x in enumerate(L): line(f,x,s,56.6-1.35*i,.85,.05,'ebony',min(4.6,len(x)*.62),-1)
    line(f,'OVER THE',-306.9,57.0,.6,.05,'ebony',3.2,-1)
    for a,bb in((-299.4,-289.6),(-340.7,-331.)):
        cc=(a+bb)/2;T=66.9
        m.box('stucco',a,bb,D,T,V-.55,V+13.6)
        for s0,s1 in((a+.2,a+1.5),(bb-1.5,bb-.2)): t.box('stucco2',s0,s1,47.9,T-.9,0,.16)
        t.box('stucco2',a,bb,46.9,47.9,0,.55);t.box('stucco2',a+.2,bb-.2,T-1.7,T-.9,0,.16);window(t,cc,49.4,2.3,7.,0,(1,2));t.solid('stucco2',[(cc-1.8,56.8),(cc+1.8,56.8),(cc,57.9)],0,.35);t.box('stucco2',cc-1.7,cc+1.7,48.7,49.2,0,.5)
        z0,z1=V-.55,V+13.6
        for k,y0,y1 in((.6,T,T+.5),(1.2,T+.5,T+1.1),(1.6,T+1.1,T+1.5),(.7,T+1.5,69.9)): m.box('stucco2',a-k,bb+k,y0,y1,z0-k,z1+k)
        bulbs(t,[(s,T+.78) for s in np.linspace(a-.9,bb+.9,10)],1.2)     # Sights and Scenes p. 87
        dm=[(4.3,69.9),(5.3,71.3),(5.75,73.),(5.6,74.8),(4.8,76.5),(3.4,77.8),(1.9,78.8),(1.,80.1),(.45,81.8),(.18,83.4)];ce=(cc,(z0+z1)/2)
        for i in range(24):                                                                # gores in two tones, as the photographs show
            g0,g1=2*math.pi*i/24,2*math.pi*(i+1)/24;mt='dome' if (i//2)%2 else 'dome2'
            for (r0,y0),(r1,y1) in zip(dm[:-1],dm[1:]): m.poly(mt,[(ce[0]+r0*math.cos(g0),y0,ce[1]+r0*math.sin(g0)),(ce[0]+r1*math.cos(g0),y1,ce[1]+r1*math.sin(g0)),(ce[0]+r1*math.cos(g1),y1,ce[1]+r1*math.sin(g1)),(ce[0]+r0*math.cos(g1),y0,ce[1]+r0*math.sin(g1))],two_sided=True)
        lathe(m,'dome',ce,[(.85*math.sin(x),84.2-.85*math.cos(x)) for x in[math.pi*i/8 for i in range(9)]],12)
        # booth at the foot, with its pediment
        s0,s1=(a-3.6,bb-.3) if a>-310 else (a+.3,bb+3.6);k=EAST(m,V-.6);bc=(a+bb)/2;o=2.6
        for s in(s0+.5,s1-.5): k.box('wood',s-.5,s+.5,D,41.,o-1.,o);k.box('wood',s-.8,s+.8,40.4,41.1,o-1.3,o+.3)
        k.box('wood',s0-.3,s1+.3,41.1,42.4,0,o+.4);k.solid('dark',[(bc-4.6,42.4),(bc+4.6,42.4),(bc,44.7)],0,o+.1);k.solid('trim',[(bc-5.3,42.4),(bc-4.6,42.4),(bc,44.7),(bc+4.6,42.4),(bc+5.3,42.4),(bc,45.2)],0,o+.6)
        k.box('trim',s0+.9,s1-.9,31.,36.3,o-1.2,o-.7);k.box('wood',s0+.6,s1-.6,36.3,36.7,o-1.8,o);k.box('dark',s0+.6,s1-.6,36.7,41.1,.05,.1);k.box('trim',bc-2.9,bc+2.9,39.9,42.2,o+.42,o+.5)
    pole(m,(-321.8,2.),63,82,'us',L=6.)
    # the lake end of the long hall: two windows and a round vent under the ridge
    q=Wall(m,'z',HALLW,1)
    for s in(-317.5,-311.): window(q,s,36.,2.3,6.2,.02,(2,2))
    tri(q,'dark',shapely.geometry.Point(-314.,61.5).buffer(1.),.06)
HALLW=190.
def build(m): haus(m);swing(m);candy(m);siberia(m)

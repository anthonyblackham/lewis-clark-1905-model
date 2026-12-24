"""Front-building helpers for the Trail: wall panels with openings, arches, arched lettering, awnings, balustrades, lathes. Feet."""
import math,sys
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Polygon,box
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'building-kit'))
from detail import Wall,text
WEST=lambda m,v:Wall(m,'z',v,1)     # east row's street face, looks west; text reads along +u
EAST=lambda m,v:Wall(m,'z',v,-1)    # west row's street face, looks east; text reads along -u
NORTH=lambda m,u:Wall(m,'x',u,-1)   # looks north; text reads along +v
def arch(c,r,y0,spring,rise=None,n=20):
    rise=r if rise is None else rise
    return Polygon([(c-r,y0),(c+r,y0)]+[(c+r*math.cos(math.pi*i/n),spring+rise*math.sin(math.pi*i/n)) for i in range(n+1)])
rect=lambda a,b,y0,y1:box(min(a,b),y0,max(a,b),y1)
def tri(w,mat,g,o,back=None,thick=0):
    for t in shapely.constrained_delaunay_triangles(g).geoms:
        p=list(t.exterior.coords)[:3];w.face(mat,p,o)
        if back: w.m.poly(back,[w.P(s,y,o-thick) for s,y in p],two_sided=True)
def panel(w,mat,outer,holes=(),o=0.,thick=.8,reveal=None,back='inner'):
    """A wall of some thickness with openings cut right through."""
    g=outer
    for h in holes: g=g.difference(h)
    for a in (g.geoms if hasattr(g,'geoms') else [g]):
        if a.geom_type!='Polygon' or a.area<.05: continue
        a=a.simplify(.01);tri(w,mat,a,o,back,thick)
        for r in [a.exterior,*a.interiors]:
            c=list(r.coords)
            for p,q in zip(c[:-1],c[1:]): w.m.poly(reveal or mat,[w.P(*p,o),w.P(*q,o),w.P(*q,o-thick),w.P(*p,o-thick)],two_sided=True)
def ring(w,mat,c,r,spring,o0,o1,wd=1.,rise=None,n=24,a0=0,a1=180):
    """Archivolt: an arched band, wd wide, standing proud of the wall."""
    rise=r if rise is None else rise;f=lambda k,t:(c+(r+k)*math.cos(t),spring+(rise+k)*math.sin(t))
    for i in range(n):
        s,t=[math.radians(a0+(a1-a0)*j/n) for j in(i,i+1)];w.solid(mat,[f(0,s),f(wd,s),f(wd,t),f(0,t)],o0,o1)
def bulbs(w,pts,o,mat='bulb',r=.13):
    for s,y in pts: w.box(mat,s-r,s+r,y-r,y+r,o,o+2*r)
arcpts=lambda c,r,spring,rise=None,n=28:[(c+r*math.cos(math.pi*i/n),spring+(r if rise is None else rise)*math.sin(math.pi*i/n)) for i in range(n+1)]
def window(w,s,y0,wd,h,o=0.,panes=(2,2),mat='trim',arched=False,glass='glass'):
    a,b=s-wd/2,s+wd/2;w.face(glass,[(a,y0),(b,y0),(b,y0+h),(a,y0+h)],o+.04)
    for x0,x1,p,q in((a-.3,a,y0-.3,y0+h+.3),(b,b+.3,y0-.3,y0+h+.3),(a,b,y0-.3,y0),(a,b,y0+h,y0+h+.3)): w.box(mat,x0,x1,p,q,o,o+.16)
    for i in range(1,panes[0]): x=a+wd*i/panes[0];w.box(mat,x-.05,x+.05,y0,y0+h,o,o+.1)
    for j in range(1,panes[1]): y=y0+h*j/panes[1];w.box(mat,a,b,y-.05,y+.05,o,o+.1)
def awning(w,s0,s1,yh,oh,yf,of,val=.9,st=.62,mats=('awnA','awnB'),ends=True):
    """Striped canvas from its head on the wall down to a hanging valance."""
    n=max(2,round((s1-s0)/st));P=w.P
    for i in range(n):
        a,b=s0+(s1-s0)*i/n,s0+(s1-s0)*(i+1)/n;mt=mats[i%2]
        w.m.poly(mt,[P(a,yf,of),P(b,yf,of),P(b,yh,oh),P(a,yh,oh)],two_sided=True)
        w.m.poly(mt,[P(a,yf,of),P(b,yf,of),P(b,yf-val*.75,of),P((a+b)/2,yf-val,of),P(a,yf-val*.75,of)],two_sided=True)
    if ends:
        k=max(3,round((yh-yf)/st))
        for s in(s0,s1):
            for i in range(k):
                t,u=i/k,(i+1)/k;f=lambda q:(yf+(yh-yf)*q,of+(oh-of)*q);p=[P(s,f(t)[0],f(t)[1]),P(s,f(u)[0],f(u)[1]),P(s,f(u)[0],oh),P(s,f(t)[0],oh)];w.m.poly(mats[i%2],p,two_sided=True)
def rail(w,s0,s1,y0,y1,o,mat='trim',gap=.6,posts=(),cross=False,hb=.1):
    w.box(mat,s0,s1,y1-.25,y1,o-.2,o+.2);w.box(mat,s0,s1,y0+.15,y0+.35,o-.14,o+.14);n=max(1,round((s1-s0)/gap))
    for i in range(n): s=s0+(s1-s0)*(i+.5)/n;w.box(mat,s-.09,s+.09,y0+.35,y1-.25,o-hb*.6,o+hb*.6)
def lathe(m,mat,c,prof,n=16,rot=0.):
    for (r0,y0),(r1,y1) in zip(prof[:-1],prof[1:]):
        for i in range(n):
            a,b=rot+2*math.pi*i/n,rot+2*math.pi*(i+1)/n;q=[(c[0]+r*math.cos(t),y,c[1]+r*math.sin(t)) for r,y,t in((r0,y0,a),(r1,y1,a),(r1,y1,b),(r0,y0,b))]
            if r1<.01: q=[q[0],q[1],q[3]]
            elif r0<.01: q=[q[0],q[1],q[2]]
            m.poly(mat,q,two_sided=True)
def pole(m,c,y0,y1,flag=None,mat='wood',L=6.):
    m.cyl(mat,(c[0],y0,c[1]),(c[0],y1,c[1]),.16,seg=6,cap=None)
    if flag:
        h=L*.55
        for i in range(7): a,b=y1-.4-h*i/7,y1-.4-h*(i+1)/7;m.poly('red' if i%2==0 else 'trim',[(c[0],a,c[1]),(c[0]+L,a-.4,c[1]+.8),(c[0]+L,b-.4,c[1]+.8),(c[0],b,c[1])],two_sided=True)
        m.poly('blue',[(c[0]-.02,y1-.38,c[1]+.06),(c[0]+L*.42,y1-.55,c[1]+.4),(c[0]+L*.42,y1-.55-h*.55,c[1]+.4),(c[0]-.02,y1-.4-h*.55,c[1]+.06)],two_sided=True)
def glyphs(words,face='sans',weight='bold'):
    from matplotlib.font_manager import FontProperties
    from matplotlib.textpath import TextPath
    P=FontProperties(family={'sans':'DejaVu Sans','serif':'DejaVu Serif'}[face],weight=weight);x=0.;o=[]
    for ch in words:
        if ch==' ': x+=36.;continue
        g=Polygon()
        for r in sorted((Polygon(p).buffer(0) for p in TextPath((0,0),ch,size=100,prop=P).to_polygons() if len(p)>3),key=lambda r:-r.area): g=g.symmetric_difference(r)
        a,_,b,_=g.bounds;g=shapely.affinity.translate(g,-(a+b)/2,0);o.append((x+(b-a)/2,g));x+=b-a+9.
    return o,x-9.
import shapely.affinity
def arctext(w,words,curve,h,o,mat,dirn=1,span=None,face='sans',sq=1.):
    """Letters stood along curve(t) -> (s,y), t in feet of arc from the middle, reading left to right. span = overall length."""
    G,L=glyphs(words,face);k=h/73.;kx=span/L if span else k*sq
    for x,g in G:
        t=(x-L/2)*kx;s,y=curve(t);a,b=curve(t-.2),curve(t+.2);an=math.atan2(b[1]-a[1],abs(b[0]-a[0]))
        q=shapely.affinity.rotate(shapely.affinity.scale(g,kx*.96,k,origin=(0,0)),an,origin=(0,0),use_radians=True)
        q=shapely.affinity.translate(shapely.affinity.scale(q,dirn,1,origin=(0,0)),s,y);tri(w,mat,q.simplify(.01),o)
def line(w,words,s,y,h,o,mat,wide=None,dirn=1,face='sans'): arctext(w,words,lambda t:(s+dirn*t,y-h/2),h,o,mat,dirn,wide,face)

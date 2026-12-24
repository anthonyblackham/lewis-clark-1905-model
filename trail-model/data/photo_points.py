"""Picked points (px in the 1600-wide viewer copies) for jointfit. y = Sanborn elevation. Government towers from government-model/out/placement.json."""
import math,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import frame as F, plan as P
rd=P.rd
def gov(x):
    a=math.radians(28.028); X,Y=x,-(225.7-123.85); return F.to_plan(7635040.786+X*math.cos(a)-Y*math.sin(a), 692982.057+X*math.sin(a)+Y*math.cos(a))
GW,GE=gov(-132.9),gov(132.9)
def c(k,i): return P.BY[k][4][i]
def pt(n,uv,y,x,yy): return (n,round(uv[0],2),y or 38,round(uv[1],2),x,yy)
e=lambda x,y:(x*.4329,479.6+y*.4329); w=lambda x,y:(1152+x*.26353,695.6+y*.26353); h=lambda x,y:(334+x*.7228,722.5+y*.7228)
f=lambda x,y:(350+x*.25,200+y*.25); g=lambda x,y:(780+x*.36047,200+y*.36047)
SH=lambda i:c('sib_hall',i); CA=P.BY['cas'][4]; T={t[0]:t[3] for t in P.TURRETS}
sib_mid="(SPU)"
POINTS={
'east':[pt('gov W',GW,'GT',667,348),pt('gov E',GE,'GT',865,345),
 pt('garden SE top',rd(-351,-203.5),'GD',*e(1150,655)),pt('garden SE water',rd(-351,-203.5),'WE',*e(1155,778)),
 pt('garden NE top',rd(-456,-203),'GD',*e(1358,531)),pt('garden NE water',rd(-456,-203),'WE',*e(1360,625)),
 pt('garden SW top',rd(-351,-161),'GD',*e(722,655)),pt('garden SW water',rd(-351,-161),'WE',*e(722,778)),
 pt('stair foot',rd(-456,-235),'LOW',*e(1610,595)),pt('espl bend 1',rd(-457,-302),'LOW',950,742),pt('espl bend 2',rd(-383,-374),'LOW',1257,781),
 pt('paree S eave',c('par_back',1),'PES',*e(515,465)),pt('paree N eave',c('par_back',0),'PEN',*e(722,405)),
 pt('jab NE eave',c('jab_arena',0),'XE',*e(575,655)),pt('jab SE eave',c('jab_arena',1),'XE',*e(58,845)),pt('jab NE floor',c('jab_arena',0),'FLB',*e(588,850)),
 pt('jab ring NE top',c('jab_ring',0),'RE',*e(376,592)),pt('jab ring SE top',c('jab_ring',1),'RE',*e(30,705)),pt('theatre NE top',c('cai_thea',0),'CTE',*e(165,1000)),
 pt('turret W',T['bis_t2'],'BT',*e(270,180)),pt('turret E',T['bis_t1'],'BT',*e(818,165))],
'west':[pt('gov W',GW,'GT',331,541),pt('gov E',GE,'GT',428,538),
 pt('sib NW water',SH(3),'WW',*w(378,495)),pt('sib NW eave',SH(3),'SEN',*w(378,385)),pt('sib SW water',SH(2),'WW',*w(528,512)),pt('sib SW eave',SH(2),'SES',*w(528,350)),
 ('sib peak W','SPU','SP',round(SH(2)[1],2),*w(472,305)),
 pt('thea W water',c('jap_thea',3),'WW',*w(597,500)),pt('thea W eave',c('jap_thea',3),'TE',*w(597,385)),
 pt('castle SW water',CA[3],'WW',*w(1200,542)),pt('castle SW eave',CA[3],'CE',*w(1200,430)),pt('castle NW water',CA[4],'WW',*w(1012,527)),pt('castle NW eave',CA[4],'CE',*w(1010,415)),
 pt('castle tower',T['cas_t'],'CT',*w(1367,293)),pt('turret E',T['bis_t1'],'BT',*w(768,187)),pt('turret W',T['bis_t2'],'BT',*w(645,200)),
 pt('jabour N',c('jab_front',3),'JB',*w(1125,285)),pt('haus SW water',c('haus',2),'WW',*w(375,463))],
'hill':[pt('gov W',GW,'GT',926,525),pt('gov E',GE,'GT',1180,522),pt('klon SW eave',c('klon',2),'KE',*h(750,210)),pt('klon SE eave',c('klon',1),'KE',*h(1447,210)),
 pt('sib SW eave',SH(2),'SES',*h(635,145)),('sib peak W','SPU','SP',round(SH(2)[1],2),*h(635,98)),pt('castle tower',T['cas_t'],'CT',*h(1217,95))],
'far':[pt('haus NW water',c('haus_ver',9),'WW',*f(80,425)),pt('haus SW water',c('haus',2),'WW',*f(415,428)),pt('haus NW eave',c('haus_ver',9),'HE',*f(85,262)),
 pt('sib NW water',SH(3),'WW',*f(588,452)),pt('sib NW eave',SH(3),'SEN',*f(588,305)),pt('sib SW water',SH(2),'WW',*f(840,452)),pt('sib SW eave',SH(2),'SES',*f(840,250)),
 ('sib peak W','SPU','SP',round(SH(2)[1],2),*f(738,185)),pt('thea S water',c('jap_thea',2),'WW',*f(1138,440)),pt('thea S eave',c('jap_thea',2),'TE',*f(1138,278)),
 pt('bal S water',c('jap_bal',2),'WW',*f(1337,440)),pt('castle NW water',CA[4],'WW',*f(1342,415)),pt('castle SW water',CA[3],'WW',*f(1625,420)),pt('castle SW eave',CA[3],'CE',*f(1622,278)),
 pt('castle up SW',c('cas_up',4),'CU',*f(1565,205)),pt('castle up NW',c('cas_up',5),'CU',*f(1330,207)),pt('castle tower',T['cas_t'],'CT',*f(1573,100)),
 pt('turret E',T['bis_t1'],'BT',*f(280,75)),pt('turret W',T['bis_t2'],'BT',*f(252,95)),
 pt('klon SW eave',c('klon',2),'KE',*g(1603,150)),pt('klon NW eave',c('klon',3),'KE',*g(1148,140)),pt('klon peak',rd(269.5,149.5),'KP',*g(1310,92)),
 pt('galv SW top',c('galv_sc',2),'GSE',*g(1143,105)),pt('sun NW top',c('sun_st',3),'MSE',*g(545,108)),pt('sun SW top',c('sun_st',2),'MSE',*g(708,108))],
'japan':[('bazaar S foot','BS','GS',2.6,85,1018),pt('bazaar N foot',c('jap_baz',0),'GS',607,1000),('bazaar S soffit','BS','JZ',2.6,82,470),pt('bazaar N soffit',c('jap_baz',0),'JZ',615,632),
 pt('sib S dome',rd(-295.2,10),'SD',1062,465),pt('sib N dome',rd(-334.7,10),'SD',1186,553),
 pt('rest S',c('jap_rest',1),None,975,None),pt('rest N',c('jap_rest',0),None,1118,None),pt('haus corner',rd(-454,6),None,1398,None)],
'jabour':[pt('gov E',GE,'GT',42,408),pt('jab N top',c('jab_front',3),'JB',868,312),pt('jab N foot',c('jab_front',3),'GS',868,830),pt('paix N top',c('paix',3),'PF',603,482),
 pt('kit N',c('bis_kit',3),'KT',383,527),pt('kit S',c('bis_kit',2),'KT',436,522),pt('paree N',c('par_main',7),None,452,None),pt('paree pier',c('par_main',6),None,478,None),pt('paix foot',c('paix',2),'GS',850,803)],
'street':[pt('gov W',GW,'GT',670,476),pt('gov E',GE,'GT',850,478),pt('castle tower',T['cas_t'],'CT',592,503),pt('elk N foot',c('elk_front',3),'GSS',1215,832),pt('galv N',c('galv_front',0),None,420,None),pt('klon N',c('klon',0),None,234,None)],
}
PRIORS={'BS':(-190,4),'KT':(52,8),'GS':(30,.5),'GSS':(32,2),'JZ':(48,8),'SD':(75,15),'PF':(52,10),'GT':(274.6,1.5),'GD':(30.5,1.5),'WE':(18,1),'WW':(18,1),'LOW':(21.5,1),'FLB':(29.5,1.5),'PES':(52,12),'PEN':(52,12),'XE':(42,10),'BT':(62,15),'SEN':(48,12),'SES':(52,12),'SP':(62,15),
 'SPU':(-314,8),'TE':(45,12),'CE':(45,12),'CT':(65,15),'JB':(65,15),'KE':(60,15),'RE':(46,10),'CTE':(42,10),'HE':(52,8),'CU':(60,10),'KP':(75,12),'GSE':(65,12),'MSE':(62,12)}
FIXED={}
START={'east':((-60,75,-290),(-700,40,-150),1.1),'west':((400,170,1430),(-700,30,150),1.1),'hill':((720,120,250),(-700,60,20),1.6),'far':((-485,330,2231),(-100,30,80),1.6),'japan':((-150,35,-40),(-260,45,2),.9),'jabour':((-119,45,2),(-271,45,-62),1.31),'street':((335,42,-28),(-300,42,-32),.95)}
CENTRE={'far':(-.5,-.059)}
def LINES(d):
    o=[]
    for k,g,n,s,p in P.CELLS:
        o.append([(u,30,v) for u,v in p+p[:1]])
    a,b=GW,GE; o+=[[(q[0],27,q[1]),(q[0],d['GT'],q[1])] for q in (a,b)]
    o.append([(u,18,v) for u,v in P.WATER_E]); return o

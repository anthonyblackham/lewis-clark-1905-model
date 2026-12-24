"""Stage 2 picks (bridge end). Each photo is solved alone in the stage 1 frame: known heights tight, new dims loose. Same form as photo_points.py."""
from photo_points import P,pt,c,rd,T,GW,GE,LINES
B=P.BY
v0=B['bis_ver'][4]; NW,NE=v0[3],v0[0]                       # Bismarck veranda corners at the bridge end: street side, bay side
bay=lambda i:(NW[0]+i*(B['bis_ver'][4][2][0]-NW[0])/5,NW[1])
HN=c('haus_ver',0)
S={
'north':dict(P={'TEV':(-150,6),'NEV':(-164.8,6)},start=((GW[0],170,250),(-454,-70,-450),4.2),centre=(-.600,.252),pts=[
  ('turret E',-434.6,'BT','TEV',870,163),pt('turret W',T['bis_t2'],'BT',1112,173),('ver NE foot',-452.6,'GS','NEV',809,328),pt('ver NW foot',NW,'GS',1168,342),
  pt('haus NE foot',HN,'GS',1406,354),pt('haus NE top',HN,'HE',1404,268),pt('sib N dome',rd(-334.7,10),'SD',1445,171),pt('espl stair head',rd(-489,-203),'GS',625,322)]),
'bis':dict(P={'VC':(42,3)},start=((-500,36,-25),(-420,42,-75),.9),pts=[
  pt('corner foot',NW,'GS',563,1006),pt('corner col top',NW,'VC',572,628),*[pt(f'col {i} foot',bay(i),'GS',x,y) for i,x,y in((1,862,1000),(2,1095,995),(3,1285,991),(4,1440,988))],
  pt('kit wall',bay(5),'GS',1590,985),pt('turret W',T['bis_t2'],'BT',763,72),pt('turret E',T['bis_t1'],'BT',388,393)]),
'south':dict(P={'PRT':(61,4)},start=((-375,44,2),(-250,44,-45),1.1),pts=[
  pt('paix N top',c('paix',3),'PF',222,728),pt('paix S top',c('paix',2),'PF',527,793),pt('paix S foot',c('paix',2),'GS',524,1182),pt('jab S',c('jab_front',2),None,748,None),
  pt('paree pier',rd(-314,-58),'PRT',140,628)]),
'scene':dict(P={},start=((-440,37,-15),(-330,42,-50),1.1),pts=[
  pt('kit N',c('bis_kit',3),'KT',250,180),pt('kit S',c('bis_kit',2),'KT',485,240),pt('kit S foot',c('bis_kit',2),'GS',485,700),pt('paix N top',c('paix',3),'PF',772,315),pt('paix S top',c('paix',2),'PF',905,357),
  ]),
'sib':dict(P={'TW':(66,4),'TWW':(10.5,1)},start=((-262,36,-28),(-315,46,5),1.),pts=[
  pt('S twr S top',c('sib_twr_s',1),'TW',412,165),('S twr N top','-289.6-TWW','TW',-.1,655,215),('N twr S top','-340.7+TWW','TW',-.1,1180,375),pt('N twr N top',c('sib_twr_n',0),'TW',1303,395),
  pt('N dome',rd(-334.7,10),'SD',1133,82),pt('N twr N foot',c('sib_twr_n',0),'GS',1310,1062),pt('swing N of candy',c('swing',1),None,1428,None)]),
'jab':dict(P={'AC':(58,4),'AS':(45,4),'IA':(-240,3),'IB':(-186,3),'PT':(45,3)},start=((-215,35,12),(-210,46,-59),1.05),pts=[
  pt('N edge',c('jab_front',3),None,35,None),('N pier in foot','IA','GS',-59.,376,1145),('N pier top in','IA','PT',-59.,362,706),('S pier in','IB','GS',-59.,1537,1088),('S pier top','IB','PT',-59.,1497,745),
  ('crown','(IA+IB)/2','AC',-59.,915,348),pt('N edge pier foot',c('jab_front',3),'GS',35,1160)]),
}

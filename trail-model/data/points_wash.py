"""Stage 5b: the two LoC stereographs from the Washington Building, solved together. wash = 2022654015 (right half), tower = 2022653997.
Near control = Sanborn's Roofing Exhibit (kiosk) and Pumping Station; far = Government towers, Chutes platform, Esplanade corner."""
from points_east import gw,ge
_=None
D={'FL':(82,1.5),'CX':(80,12),'KT':(40,8),'KA':(60,10),'PR':(60,10)}
S=lambda k:[('kiosk L',305.6,'KT',-443.6,*k[0]),('kiosk R',302.2,'KT',-461.4,*k[1]),('pump apex',327,'PR',-389.7,*k[2]),('kiosk crown',295.4,'KA',-450.7,*k[3])]
GROUPS={'wash':dict(dims=D,photos={
 'wash':dict(sig=5,sc=.05,start=((710,150,-525),(-100,40,-420),1.7),pos=((715,40),(145,40),(-522,25)),pts=[('gov W x',*gw(0,0)[1:4],930,_),('gov E x',*ge(0,0)[1:4],1212,_),('house SE',136,'FL',-321,421,311),('plat NE',58,'FL',-323,554,283),('wing SE water',3,18.3,-373,862,566),('espl corner',-397,21.1,-406,1225,384)]+S([(929,745),(1063,745),(456,659),(988,640)])),
 'tower':dict(sig=5,start=((690,150,-525),(-100,60,-290),1.9),pos=((715,40),(145,40),(-522,25)),pts=[gw(1101,28),ge(1338,28),('house SW',136,'FL',-280.5,487,362),('house SE',136,'FL',-321,655,374),('plat NE',58,'FL',-323,757,346),('wing SE water',3,18.3,-373,1000,590),('wing SE top',3,'CX-37',-373,997,462),('garden NE',-456,30,-203,872,358)]+S([(1052,739),(1163,739),(658,665),(1104,668)]))})}
# LoC 2022653985 (left half): from the Chutes platform over the lake side of the Blue Grotto front. Control = Washington Building (its own model) + the
# front's cornice and end as fixed by tower. GROUND 105.5 and the building's heights come from washington-model.
import math as _m
def WB(x,z,y):
    a=_m.radians(180.28);e=7636177.6+x*_m.cos(a)+z*_m.sin(a)-7635496.5;n=689881.95+x*_m.sin(a)-z*_m.cos(a)-690534.;b=_m.radians(-78.73)
    return (e*_m.cos(b)+n*_m.sin(b),105.5+y,-(-e*_m.sin(b)+n*_m.cos(b)))
_w=lambda n,x,z,y,px,py,s=1:(n,*WB(x,z,y),px,py,s)
GROUPS['auto']=dict(dims={'CT':(68.3,.05)},photos={'auto':dict(sig=4,sc=.05,start=((105,90,-300),(700,115,-500),1.15),pos=((98,20),(86.,4.),(-300,12)),pts=[
 _w('NE eave',-87.6,68.85,38.7,336,580),_w('N ped E apex',-70.25,68.85,46.2,383,547),_w('N ped W apex',70.25,68.85,46.2,901,518),_w('NW eave',87.6,68.85,38.7,961,551),
 _w('W wing S eave',99.2,-46,38.7,1222,592,2),
 ('cornice E',331,'CT',-358.5,1108,1015,1.5),('cornice W',331,'CT',-332.3,1437,1024,1.5),
 ('pump apex',313,51.6,-386.,692,1262,2.5),('hut ridge',300,44.5,-422.,233,1335,2.5),('E finial foot',330.5,53.6,-369.2,980,1200,2.5),('W end eave',318.5,51.2,-322.,1560,1262,2.5)])})

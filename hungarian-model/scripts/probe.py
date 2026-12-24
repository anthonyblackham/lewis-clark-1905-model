import json,numpy as np,camera_match as C
F=json.load(open(C.ROOT/'data'/'fit.json'));d,k,j=F['dims'],F['K'],F['J']
A=lambda x,y:(x+2350,y+1500);B=lambda x,y:(x+3300,y+1500);G=lambda x,y:(x+4100,y+1500);H=lambda x,y:(x/1.5+3150,y/1.5+1150)
s=lambda q:np.round(q,1).tolist()
print('gable plane u=0 (u,y,v)')
for n,p in dict(door_tl=(186,678),door_br=(250,848),win_tl=(660,590),win_br=(710,702),win2_tl=(873,592),win2_br=(977,652),csarda_l=(495,455),csarda_r=(752,462),csarda_top=(612,372),little_l=(355,540),little_r=(575,545),hung_l=(682,545),hung_r=(935,545),hungtop=(682,495),rest_l=(475,583),rest_r=(780,585),rest_top=(475,548),arms_t=(622,455),arms_l=(585,518),arms_r=(665,520)).items(): print(' ',n,s(C.hit(k,A(*p),'u',0)))
print('espl edge v=68'); 
for p in((340,250),(425,320),(480,375),(540,430),(612,485),(920,745),(1075,870)): print(' ',s(C.hit(k,G(*p),'v',68)))
print('gangway near rail/deck v free: plane y=0'); 
for p in((640,650),(640,610),(535,548),(535,515),(260,645)): print('  y0',s(C.hit(k,G(*p),'y',0)),'y3',s(C.hit(k,G(*p),'y',3)))
for p in((635,585),(890,650),(890,740),(765,550),(535,490)): print('  rail v68',s(C.hit(k,G(*p),'v',68)))
print('sign letters u=49',[s(C.hit(k,G(*p),'u',49)) for p in((265,650),(645,720),(700,650))])
print('counter base y0',[s(C.hit(k,B(*p),'y',0)) for p in((735,880),(905,885),(1000,855),(1060,800),(1062,760))])
for y in(3,3.5): print('counter top',y,[s(C.hit(k,B(*p),'y',y)) for p in((735,795),(830,795),(930,775),(1040,745),(1085,710))])
for y in(8,9,10): print('bar eave',y,[s(C.hit(k,B(*p),'y',y)) for p in((700,658),(860,655),(960,640),(1060,625),(1105,595))])
u1=d['u1'];a=d['a'];b=d['b']
print('T1 window on u1-a',[s(C.hit(k,B(*p),'u',u1-a)) for p in((566,662),(638,762))],'arms',[s(C.hit(k,B(*p),'u',u1-b)) for p in((558,503),(637,540))],'band',s(C.hit(k,B(610,648),'u',u1-a)),'base',s(C.hit(k,B(500,895),'u',u1-a)))
print('T1 arches',[s(C.hit(k,B(*p),'u',u1-b)) for p in((480,455),(480,405),(545,405),(565,405),(622,405),(647,405),(705,405))])
print('T1 turret: eave L/R',[s(C.hit(k,B(*p),'u',u1-d['c']+1.2)) for p in((453,320),(527,325),(490,185),(475,345),(510,345))])
print('T1 pole top',s(C.hit(k,H(1097,190),'u',u1)),'T2 pole',s(C.hit(k,H(1627,165),'u',d['u2'])))
sl=lambda px:min((C.hit(k,px,'v',v) for v in np.arange(-36,-18,.1)),key=lambda q:abs(q[1]-(d['EH']+(q[2]+36.6)/18.3*(d['RH']-d['EH']))))
q=sl(A(347,425));print('chimney at',s(q),'brick top',s(C.hit(k,A(347,276),'u',q[0])),'pipe top',s(C.hit(k,(2697,1316),'u',q[0])))
print('ridge chimney',[s(C.hit(k,p,'v',-18.3)) for p in(A(880,55),H(116,493))],'ridge cap',[s(C.hit(k,A(*p),'v',-18.3)) for p in((612,297),(905,25))])
Z=dict(cx=1393,cy=1018.5)
print('gate v=37',[s(C.hit(j,C.jp(*p),'v',37,**Z)) for p in((560,640),(765,605),(572,765),(750,745),(622,740),(700,740),(660,655))])
print('J bar eave y9',[s(C.hit(j,C.jp(*p),'y',9,**Z)) for p in((115,770),(150,780),(290,805),(150,700))])
print('J hall SW windows u=110',[s(C.hit(j,C.jp(*p),'u',110,**Z)) for p in((797,880),(830,955),(1115,940))],'side v=-36.6',[s(C.hit(j,C.jp(*p),'v',-36.6,**Z)) for p in((1552,905),(1645,990),(1240,930),(1310,1020))])
print('hall side v=0 door',[s(C.hit(k,B(*p),'v',0)) for p in((165,625),(165,655),(222,655),(222,840))])

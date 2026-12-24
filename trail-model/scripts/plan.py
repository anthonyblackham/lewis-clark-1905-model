"""Every wall of the Trail from the Sanborn (June 1905, sheet 2), feet. Numbers were READ on a grid turned 0.735 deg from
the street (the roast beef stand's bearing); rd() turns them to the street frame (frame.py) and snap() makes neighbours
share one wall. Cell: (id, ground-plan no., name, storeys as printed, polygon). East row v < 0, west row v > 0."""
import math
_c,_s=math.cos(math.radians(.735)),math.sin(math.radians(.735))
rd=lambda u,v:(u*_c-v*_s, v*_c+u*_s)
def R(u0,u1,v0,v1):
    a=rd(u0,(v0+v1)/2)[0];b=rd(u1,(v0+v1)/2)[0];c=rd((u0+u1)/2,v0)[1];d=rd((u0+u1)/2,v1)[1]
    return [[a,c],[b,c],[b,d],[a,d]]
P=lambda *p:[list(rd(*q)) for q in p]
CELLS=[
# ---- east row, bridge to shore
('bis_ver',55,'Bismarck Cafe, dining veranda','1',R(-454,-386.5,-159,-58)),
('bis_mon',55,'Bismarck Cafe, raised middle','1=2',R(-423.5,-400,-131.5,-88)),
('bis_kit',55,'Bismarck Cafe, kitchen and bar','2',R(-386.5,-361.5,-161,-58)),
('par_back',56,'Gay Paree, stage end','1',R(-352.5,-300.5,-161,-135)),
('par_house',56,'Gay Paree, theatre','1=2',R(-353,-301,-135,-102)),
('par_main',56,'Gay Paree, front','1=2',P((-353,-102),(-302,-102),(-303,-58.5),(-314,-58.5),(-314,-64),(-345.5,-64),(-345.5,-58),(-354,-58))),
('par_rms',56,'Gay Paree, rooms','3',R(-353,-341.5,-113,-80)),
('paix',57,'Cafe de la Paix','2',R(-302.5,-251.5,-127,-58.5)),
('paix_back',57,'Cafe de la Paix, back room','1',R(-300.5,-250.5,-137.5,-127)),
('jab_front',58,"Jabour's, front",'1=3',R(-252,-173.5,-70,-59)),
('jab_arena',58,"Jabour's, arena",'1',R(-250.5,-171.5,-189,-70)),
('jab_ring',58,"Jabour's, raised ring",'1=1 1/2',P((-229,-180),(-182,-180),(-184,-70),(-240,-70),(-239,-147),(-229,-158))),
('rad_front',59,'California Radium, front','1',R(-173.5,-145,-70,-59)),
('rad',59,'California Radium','1',R(-172.5,-145,-107,-70)),
('cai_shops_n',60,'Cairo, shops north of the gate','1',R(-144.5,-120.5,-82,-65)),
('cai_rest',60,'Cairo, restaurant','1',P((-120.5,-65),(-52,-65.5),(-57,-78),(-80,-120),(-84.5,-151),(-118,-151),(-120,-82))),
('cai_shed1',60,'Cairo, sheds','1',R(-138,-120.5,-97,-82)),
('cai_shed2',60,'Cairo, sheds','1',R(-134,-119,-139,-107)),
('cai_gate',60,'Cairo, pylon gate','3',[[-50,-68],[-30,-68],[-30,-51],[-50,-51]]),   # where two photos put it (street + bb000408), 10 ft W of the Sanborn's u -52..-26.5, v -77..-61.5
('cai_shops_s',60,'Cairo, shops south of the gate','1',R(-26.5,8.5,-78,-65.5)),
('cai_off',60,'Cairo, offices','2',R(-10,9,-115,-78)),
('cai_baz',60,'Cairo, bazaar and restaurant','1',P((-12,-115),(-11,-190),(-18,-217),(12.5,-217),(9,-115))),
('cai_thea',60,'Cairo, Oriental theatre','1=1 1/2',P((-141.5,-214),(-60,-215),(-60,-196),(-84,-159),(-134,-159),(-134,-194),(-141.5,-194))),
('cai_wing_n',60,'Cairo, booth wing over the water','2',[[-49.5,-373],[-38,-373],[-44.5,-225],[-56.5,-225]]),
('cai_wing_s',60,'Cairo, booth wing over the water','2',[[-8.5,-373],[3,-373],[-2.5,-225],[-15,-225]]),
('swan',61,'Wild White Swan','1',R(8.5,21,-119,-62)),
('casc',61,'The Cascades','1',R(21,68,-119,-62)),
('balt',61,'Baltimore Fire','1',R(68,79.5,-119,-62)),
('casc_sc',61,'The Cascades, scenery','1=1 1/2',R(10,80,-145,-119)),
('wc',62,'Toilets','1',R(79.5,110,-93,-62.5)),
('dawn',62,'Darkness and Dawn','1',P((110,-63),(150,-64),(154,-176),(96,-176),(94,-94),(110,-94))),
('dawn_2a',62,'Darkness and Dawn, raised room','2',R(101,113.5,-169,-129)),
('dawn_2b',62,'Darkness and Dawn, raised room','2',R(138.5,151,-106.5,-91)),
('elk_front',63,'Diving Elk, front','2',R(150.5,205,-77.5,-64)),
('elk',63,'Diving Elk, theatre','1=2',R(152,206,-166,-77.5)),
('niag',64,'Trip to Niagara Falls','1=1 1/2',R(212,272,-135.5,-65)),
('plant',48,'Old Plantation','1',P((272.5,-65),(325,-66),(326.5,-168),(264.5,-168),(264.5,-136),(272.5,-136))),
('tele',65,'Televue','2',R(264.5,327,-209.5,-168)),
('shoot',155,'Shooting Gallery','1',R(277,327.5,-251,-209.5)),
('harem',156,'Glimpse of the Harem','1',R(277,329,-277,-251)),
('tozier',171,"Tozier's Indian Collection",'1=1 1/2',R(228,332,-328,-277)),
# ---- west row, bridge to shore
('haus_ver',72,'Deutsches Haus, two-deck veranda','2',P((-454,6),(-380.5,5),(-380.5,17),(-434,17),(-442.5,27),(-441,130),(-433,135.5),(-401,135.5),(-401,147.5),(-453,148))),
('haus',72,'Deutsches Haus','2',P((-434,17),(-380.5,17),(-380,147.5),(-401,147.5),(-401,135.5),(-433,135.5),(-441,130),(-442.5,27))),
('swing',73,'Haunted Swing','1',R(-380.5,-352,4.5,50.5)),
('candy',73,'Candy and ketchup shops','1',R(-352,-340,4.5,40)),
('sib_twr_n',74,'Trip to Siberia, north tower','3',R(-340,-329.5,4,16)),
('sib_twr_s',74,'Trip to Siberia, south tower','3',R(-301.5,-289,3.5,16)),
('sib_front',74,'Trip to Siberia, front','1=2',P((-329.5,4),(-301.5,3.5),(-301.5,16),(-289,16),(-289,25),(-340,25),(-340,16),(-329.5,16))),
('sib_hall',74,'Trip to Siberia, hall','1=2 1/2',R(-339.5,-288.5,25,187.5)),
('jap_rest',75,'Fair Japan restaurant','1=1 1/2',R(-288.5,-258.5,3.5,78)),
('jap_kit',75,'Fair Japan, kitchen','2',R(-288.5,-258.5,78,107)),
('jap_3',75,'Fair Japan, rooms','3',R(-288.5,-258.5,107,126)),
('jap_vb1',75,'Fair Japan, front booth','1',R(-258.5,-248,3,41)),
('jap_bo1',75,'Fair Japan, booths','1',R(-258.5,-248,52,105)),
('jap_thea',75,'Fair Japan theatre','1=1 1/2',R(-288,-228,126,157)),
('jap_vb2',75,'Fair Japan, front booth','1',R(-230,-219,2.5,41)),
('jap_bo2',75,'Fair Japan, booths','1',R(-229.5,-219,52,95)),
('jap_baz',75,'Fair Japan bazaar','1=1 1/2',R(-219,-187,2,84.5)),
('jap_pass',75,'Fair Japan, back passage','1',P((-219,84.5),(-187,84.5),(-186.5,119),(-196,119),(-196,110),(-202,102),(-202,94.5),(-219,94.5))),
('jap_rm',75,'Fair Japan, back room','1',R(-204,-186.5,119,135.5)),
('jap_bal',75,'Fair Japan, tea balcony','2',R(-228,-186.5,135.5,157)),
('jap_br',75,'Tea garden bridge','0',R(-211,-201,157,175.5)),
('jap_tea',75,'Tea garden','1',R(-219,-193,175.5,203)),
('cas',78,'Haunted Castle','1',P((-187,11),(-163,2),(-126.5,2),(-125.5,105),(-187,105))),
('cas_up',78,'Haunted Castle, Trip to Venus','2=2 1/2',P((-187,41),(-158,41),(-158,31),(-137,31),(-137,94),(-187,94))),
('cas_box',78,'Haunted Castle, ruin','3',R(-182,-162,20,29)),
('inc_porch',79,'Infant Incubators, porch','1',R(-101.5,-81,.5,9)),
('inc',79,'Infant Incubators','1',R(-126,-56,9,28.5)),
('inc_b1',79,'Infant Incubators, back','1',R(-126,-97,28.5,48)),
('inc_b2',79,'Infant Incubators, back','1',R(-97,-56,28.5,40)),
('maze',113,'Mirror Maze','1',R(-56,-25.5,1.5,30)),
('maze_2',113,'Mirror Maze, back rooms','2',R(-56,-25.5,30,40)),
('maze_b',113,'Mirror Maze, lean-to','1',R(-56,-25.5,40,48)),
('ven_ent',66,'Venice entrance, rooms over the passage','2',R(-25.5,-.5,36.5,48)),
('beef',67,'Roast Beef Sandwiches','1',R(0,51,0,47)),
('beef_b',67,'Roast Beef Sandwiches, back','1',R(2,51,47,60.5)),
('sun',68,'Land of the Midnight Sun','1=1 1/2',R(51,93.5,0,86.5)),
('sun_st',68,'Midnight Sun, stage and scenery','1=3',R(51.5,94,86.5,113)),
('mirth',69,'Temple of Mirth','1',R(93.5,143,-.5,50)),
('mir_s',69,'Shops','1',R(143,158,-1,15)),
('galv_front',70,'Galveston Flood, front','2',R(158,204,-1.5,27)),
('galv',70,'Galveston Flood, theatre','1=2',R(157,207.5,27,90)),
('galv_sc',70,'Galveston Flood, scenery','1=3',R(156.5,207.5,90,131.5)),
('galv_s',70,'Shops','1',R(204,218.5,-2,19)),
('klon',71,'Alaska-Klondike Mine','1=3',R(218.5,320.5,-3,149.5)),
]
TURRETS=[('bis_t1',55,'2',rd(-436.5,-144.5),8.0,8),('bis_t2',55,'2',rd(-436.5,-73.5),8.0,8),('cas_t',78,'3',rd(-133.8,10),7.6,20)]
OPEN={'gazebo':rd(-402,-181)}
# deck outline of the pier: heavy "water" line of the sheet; the street is 62 ft between building lines
WATER_E=P((-456,-203),(-351,-203.5),(-352,-161),(-300,-161),(-300,-137.5),(-251,-137.5),(-250,-189),(-171,-189),(-172.5,-107),(-145,-107),(-141.5,-215),(-61.5,-215))
def snap(cells,tol=1.6):
    """merge nearly equal wall lines between cells, axis by axis (union-find over close, overlapping edges)"""
    for ax in (0,1):
        E=[]
        for i,(k,g,n,s,p) in enumerate(cells):
            for j in range(len(p)):
                a,b=p[j],p[(j+1)%len(p)]
                if abs(a[ax]-b[ax])<1.3: E.append((i,j,(a[ax]+b[ax])/2,min(a[1-ax],b[1-ax]),max(a[1-ax],b[1-ax])))
        par=list(range(len(E)))
        def f(x):
            while par[x]!=x: x=par[x]
            return x
        for x in range(len(E)):
            for y in range(x):
                if abs(E[x][2]-E[y][2])<tol and E[x][0]!=E[y][0] and min(E[x][4],E[y][4])-max(E[x][3],E[y][3])>-1.7: par[f(x)]=f(y)
        gr={}
        for x in range(len(E)): gr.setdefault(f(x),[]).append(x)
        for g in gr.values():
            w=[E[x][4]-E[x][3] for x in g]; m=sum(E[x][2]*q for x,q in zip(g,w))/sum(w)
            for x in g:
                p=cells[E[x][0]][4]; j=E[x][1]; p[j][ax]=m; p[(j+1)%len(p)][ax]=m
    return cells
CELLS=snap(CELLS)
BY={c[0]:c for c in CELLS}
def draw(clip,out,k=2.4,u0=-520,u1=420,v0=-400,v1=220):
    import cv2,numpy as np,frame as F
    src=cv2.imread(clip); W,H=int((u1-u0)*k),int((v1-v0)*k); px=lambda u,v:((F.to_world(u,v)[0]-7635000)/.2,(691250-F.to_world(u,v)[1])/.2)
    M=cv2.getAffineTransform(np.float32([(0,0),(W,0),(0,H)]),np.float32([px(u0,v0),px(u1,v0),px(u0,v1)]))
    a=cv2.warpAffine(src,M,(W,H),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderValue=(255,255,255)); dark=(a.max(2)<140)
    d=cv2.distanceTransform((~dark).astype(np.uint8),cv2.DIST_L2,5)/k; bad=[]
    for c in CELLS:
        q=np.array([((u-u0)*k,(v-v0)*k) for u,v in c[4]]); e=[]
        for j in range(len(q)):
            for t in np.linspace(.1,.9,15):
                x,y=q[j]*(1-t)+q[(j+1)%len(q)]*t; e.append(d[min(H-1,max(0,int(y))),min(W-1,max(0,int(x)))])
        bad.append((round(float(np.mean(e)),2),round(float(np.percentile(e,90)),1),c[0])); cv2.polylines(a,[q.astype(int)],True,(0,0,230),1,cv2.LINE_AA)
    for t in TURRETS: cv2.circle(a,(int((t[3][0]-u0)*k),int((t[3][1]-v0)*k)),int(t[4]*k),(230,0,200),1)
    cv2.imwrite(out,a); bad.sort(reverse=True); print('mean gap to ink, ft',round(float(np.mean([b[0] for b in bad])),2)); print(bad[:14])
if __name__=='__main__':
    import sys; draw(sys.argv[1],sys.argv[2])

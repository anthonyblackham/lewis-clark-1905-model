"""Viewer copies (crop, 1600 px wide) of the photos that fix the shell. grid=True also writes review/g_<id>.jpg with pixel ticks."""
import json,sys,cv2,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];R=H.parent;F=json.loads((H/'photo_files.json').read_text('utf-8'))
P={ # id: (key, crop box as fractions, title)
'street':('b216-00476',(.085,.065,.975,.955),'The street from the shore end (UO PH037 b216 00476)'),
'japan':('awc2888',(0,0,1,.955),'Fair Japan to the bridge (UW AWC2888)'),
'jabour':('awc2882',(0,0,1,.955),"Jabour's to the bridge (UW AWC2882)"),
'east':('2002-2269'.replace('2002-','002-'),(0,0,1,1),'East backs and the beer garden (City of Portland Archives AP/7592)'),
'west':('jwpic-000171',(0,0,1,1),'West backs from the hill (Multnomah County Library JWpic-000171)'),
'far':('bb000408',(.5,.3,1,.85),'The pier from Willamette Heights (OHS bb000408)'),
'hill':('@../sources/loc/stereographs/full/1s46466u.tif',(.035,.02,.49,.98),'From the hill to the south (LoC 2022654047)'),
# stage 2, bridge end
'north':('@../sources/loc/stereographs/full/1s46470u.tif',(.31,.30,.50,.44),'The bridge end from the Government Building (LoC 2022654051)'),
'south':('@../sources/loc/stereographs/full/1s46435u.tif',(.094,.055,.498,.87),'South from the bridge end (LoC 2022654016)'),
'bis':('b228-00111',(.170,.222,.982,.836),'Bismarck Cafe (UO PH037 b228 00111)'),
'jab':('b228-00116',(.140,.187,.962,.866),"Jabour's arena (UO PH037 b228 00116)"),
'paix':('b225-00645',(.018,.068,.986,.978),'Cafe de la Paix (UO PH037 b225 00645)'),
'scene':('@refs/ss73.jpg',(.118,.083,.915,.849),'Scene on the Trail (Sights and Scenes, p. 73)'),
'sib':('@refs/ss87.jpg',(.111,.089,.908,.856),'A Trip to Siberia (Sights and Scenes, p. 87)'),
# stage 3, rest of the east side and the Chutes
'parade':('bb000390',(0,0,1,1),'Parade on the Trail (OHS bb000390)'),
'cairo':('b228-00112',(.128,.167,.978,.878),'Streets of Cairo gate (UO PH037 b228 00112)'),
'casc':('awc2886',(0,0,1,.945),'The Cascades (UW AWC2886)'),
'elk':('z01513',(.132,.19,.98,.86),'Princess Trixie and the Diving Elk (UO PH037 Z01513)'),
'chute':('002-309',(0,.22,1,1),'Shooting the Chutes (City of Portland Archives A2004-002.309)'),
'tower':('@../sources/loc/stereographs/full/1s46416u.tif',(.09,.36,.49,.80),'The Chutes tower from the Washington Building (LoC 2022653997)'),
'street1':('2022653972',(.073,.07,.494,.855),'Inside the Streets of Cairo (LoC 2022653972)'),
'camels':('2022653981',(.075,.065,.499,.865),'Camel parade, Streets of Cairo (LoC 2022653981)'),
# stage 4, rest of the west side
'rest':('b225-00644',(.110,.160,.930,.868),'Fair Japan restaurant staff (UO PH037 b225 00644)'),
'castle':('002-312',(.004,.004,.996,.97),'Haunted Castle (City of Portland Archives A2004-002.312)'),
'inc':('set049',(0,0,1,1),'Infant Incubators (OSU set 049, slide 24)'),
'sun':('@refs/ss81.jpg',(.119,.088,.910,.850),'Land of the Midnight Sun (Sights and Scenes, p. 81)'),
'mirth':('002-311',(0,0,1,.965),'Temple of Mirth (City of Portland Archives A2004-002.311)'),
'galv':('@refs/ss89.jpg',(.090,.090,.862,.880),'The Galveston Flood (Sights and Scenes, p. 89)'),
'klon':('@refs/ss90.jpg',(.108,.090,.899,.854),'Alaska-Klondike mine (Sights and Scenes, p. 90)'),
# stage 5, the lake row
'wash':('@../sources/loc/stereographs/full/1s46434u.tif',(.508,.293,.9146,.847),'Blue Grotto and the Pumping Station from the Washington Building (LoC 2022654015)'),
'kiser':('@../sources/ohs/orglot140-a3/bb000403.jpg',(0.805, 0.33, 0.995, 0.6),'Cairo gate, Cascades back and the Chutes tower (OHS bb000403, Kiser)'),
'auto':('@../sources/loc/stereographs/full/1s46404u.tif',(.0975,.065,.5118,.851),'Behind the Blue Grotto front, toward the Washington Building (LoC 2022653985)'),
'venice':('ohs-ba020848',(.012,.008,.985,.985),"Carnival of Venice, the stage (OHS ba020848, Kiser)"),
'ven2':('awc2302',(0,0,1,.945),'Carnival of Venice with its gangway (UW AWC2302)'),
'gond':('awc2880',(0,0,1,.950),'Gondolas and the bridge, Carnival of Venice (UW AWC2880)'),
}
if __name__=='__main__':
    out=[]
    only=sys.argv[1:]
    for i,(k,b,t) in P.items():
        if only and i not in only: continue
        f=[str((H/k[1:]).resolve())] if k[0]=='@' else [v for n,v in F.items() if k in n]; assert len(f)==1,(k,f)
        a=cv2.imdecode(np.fromfile(str(R/f[0]),np.uint8),1);h,w=a.shape[:2];a=a[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)]
        s=1600/a.shape[1];a=cv2.resize(a,(1600,round(a.shape[0]*s)),interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
        cv2.imwrite(str(H/f'viewer/photos/{i}.jpg'),a,[1,88]); out.append({'id':i,'title':t,'file':f'{i}.jpg'}); print(i,a.shape,round(1/s,2))
        for x in range(0,1600,100): cv2.line(a,(x,0),(x,a.shape[0]),(0,0,255) if x%500==0 else (255,160,0),1);cv2.putText(a,str(x),(x+2,12),0,.42,(0,0,255),1)
        for y in range(0,a.shape[0],100): cv2.line(a,(0,y),(1600,y),(0,0,255) if y%500==0 else (255,160,0),1);cv2.putText(a,str(y),(2,y-2),0,.42,(0,0,255),1)
        cv2.imwrite(str(H/f'review/g_{i}.jpg'),a)
    f=H/'viewer/photos/photos.json';old=[p for p in json.loads(f.read_text('utf-8')) if p['id'] not in {o['id'] for o in out}];json.dump(old+out,open(f,'w'),indent=1)

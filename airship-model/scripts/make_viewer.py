"""viewer/index.html (from the police row's viewer), the photo crops with their cameras, and the review page in out/artifact/."""
import json,math,cv2,sys,shutil,base64,re,numpy as np
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H/'scripts'));import photos as PH,camera_match as C
Q=json.loads((H/'data/cams_raw.json').read_text());M=.3048
SHOTS=[('gate','The ticket entrance (LoC stereograph 2002722167)',(8,300,1352,1410)),('mcl168','Airship up, balloon moored (MCL JWpic-000168)',(1700,1650,3930,2720)),
 ('mcl168w','The whole of JWpic-000168',(40,30,3930,2720)),('u472','Balloon up, over the entrance (UO PH037 00472)',(2300,3300,6150,4690)),('u899','Gelatine on the field (UO PH037 00899) - rough match',(80,340,5770,4380)),
 ('w2774','Balloon, office and hoist shelter (UW AWC2774)',(2,2,766,596)),('w2775','Balloon and hoist from the field (UW AWC2775)',(2,2,476,598))]
SRC={'mcl168w':'mcl168'}
ph,cams=[],{};(H/'viewer/photos').mkdir(parents=True,exist_ok=True)
for i,label,(x0,y0,x1,y1) in SHOTS:
    k=SRC.get(i,i)
    if k not in Q: continue
    a=PH.load(k);sh,sw=a.shape[:2];c=a[y0:y1,x0:x1];h,w=c.shape[:2];W=min(w*(2 if w<900 else 1),1700);c=cv2.resize(c,(W,round(W*h/w)),interpolation=cv2.INTER_AREA if W<w else cv2.INTER_CUBIC);cv2.imwrite(str(H/f'viewer/photos/{i}.jpg'),c,[1,86])
    u,hh,v,yaw,pit,rol,f=Q[k];f3=np.array([math.cos(yaw)*math.cos(pit),math.sin(pit),math.sin(yaw)*math.cos(pit)]);r3=np.array([-math.sin(yaw),0,math.cos(yaw)]);u3=np.cross(r3,f3);up=math.cos(rol)*u3-math.sin(rol)*r3;pos=np.array([u,hh,v])*M
    cams[i]=dict(pos=pos.round(4).tolist(),look=(pos+f3*60).round(4).tolist(),up=up.round(6).tolist(),fov=round(math.degrees(2*math.atan(h/2/f)),4),shift=[round((sw/2-x0-w/2)/w,5),round((sh/2-y0-h/2)/w,5)],mirrored=False)
    ph.append(dict(id=i,label=label,w=W,h=c.shape[0]))
(H/'viewer/photos/photos.json').write_text(json.dumps(ph,indent=1));(H/'viewer/cams.json').write_text(json.dumps(cams,indent=1))
s=(H.parent/'police-row-model/viewer/index.html').read_text(encoding='utf-8')
def cut(a,b,new):
    global s;i=s.index(a);j=s.index(b,i);s=s[:i]+new+s[j:]
cut('<title>','</title>','<title>The Aeronautic Concourse 1905 - airships and captive balloon')
cut('<meta name="claude:search"','>','<meta name="claude:search" content="Interactive 3D model of the Aeronautic Concourse at the 1905 Lewis and Clark Exposition in Portland: the airship shed, the ticket entrance with its painted balloon and airship, the Portland Concession Co. office, the captive balloon on its platform with the Fairbanks-Morse hoist, and Captain Baldwin\'s airships Gelatine and City of Portland, with archival photographs to lay over it."')
s=s.replace('</style>',"""  button[aria-pressed=true] { border-color:var(--acc); color:var(--acc); }
  @media (max-width:760px) { #wrap { flex-direction:column; } #stage { flex:none; height:58vh; } #side { width:auto; flex:1; border-left:0; border-top:1px solid var(--line); } }
</style>""")
cut('<h1>','<label for="view">',"""<h1>The Aeronautic Concourse, 1905</h1>
    <div class="sub">Captain Baldwin's airship ground, between the American Inn and the Trail. The shed, office, entrance and stairs stand on the June 1905 Sanborn plan; their heights come from three photographs matched together. The ticket entrance follows the Library of Congress stereograph. The balloon's size and mooring come from two photographs. At that size it holds about 12,600 cubic feet, less than the 16,000 the Oregonian printed. The airships are scaled from the men aboard, so their sizes are good to about 10 percent. <i>Gelatine</i> flies where the stereograph caught it, solved from that picture; <i>City of Portland</i> rests on trestles at a spot I chose. The billboard's left end, outside the picture, is a guess. The shed's back wall, the hoist engine and all colors are assumed.</div>
    """)
s=s.replace('../out/police_row.glb','../out/airship.glb').replace("{ left:-30, right:30, top:30, bottom:-30, near:1, far:300 }","{ left:-85, right:60, top:75, bottom:-60, near:1, far:500 }").replace("sun.position.set(-120, 180, -150)","sun.position.set(-90, 170, 130)").replace("sun.shadow.normalBias = 0.05","sun.shadow.normalBias = 0.12")
cut("const VIEWS = {","};","""const VIEWS = {
  'The ticket entrance': { p:[4.6, 12.6, 44.5], t:[3.9, 12.6, 30], fov:52 },
  'Entrance and office from the road': { p:[4, 15, 56], t:[-4, 12, 30], fov:55 },
  'The field from the south-west': { p:[-82, 24, 38], t:[-22, 14, -8], fov:55 },
  'The airship shed': { p:[-29, 10.5, 2], t:[4, 11.4, -9], fov:52 },
  'Shed from the north-west': { p:[-9, 11, -58], t:[11, 11, -12], fov:52 },
  'Gelatine coming in': { p:[-18, 20, -22], t:[-41, 26, -38], fov:46 },
  'City of Portland on its trestles': { p:[-29, 9, -47], t:[-19, 12.4, -28], fov:62 },
  'City of Portland: the car': { p:[-26, 8.4, -36.5], t:[-19.5, 8.2, -28], fov:58 },
  'The captive balloon': { p:[-54, 11.5, 15], t:[-35, 14.5, 3.4], fov:62 },
  'Balloon basket and platform': { p:[-28.5, 10.6, -3.6], t:[-35, 10.4, 3.4], fov:50 },
  'Fairbanks-Morse hoist': { p:[-41, 10.6, 9], t:[-34, 10, 20], fov:62 },
  'Stairs behind the entrance': { p:[-3, 11, 8], t:[4, 10.5, 28], fov:58 },
  'Aerial': { p:[-70, 70, 85], t:[-22, 8, 0], fov:45 },
""")
s=s.replace("model.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });","model.traverse(o => { if (o.isMesh) { o.castShadow = o.material.name !== 'ground'; o.receiveShadow = true; } });")
s=s.replace("aspect = p.w / p.h;","aspect = p.w / p.h;")
(H/'viewer/index.html').write_text(s,encoding='utf-8')
out=H/'out/artifact';shutil.rmtree(out,ignore_errors=True);(out/'photos').mkdir(parents=True)
for p in ph: shutil.copy(H/f"viewer/photos/{p['id']}.jpg",out/'photos')
(out/'airship.glb.b64.txt').write_text(base64.b64encode((H/'out/airship.glb').read_bytes()).decode())
(out/'index.html').write_text(s.replace('<script type="importmap">',f'<script>window.MODEL_GLB = "airship.glb.b64.txt";window.MODEL_PHOTOS = {json.dumps(ph)};window.MODEL_CAMS = {json.dumps(cams)};</script>\n<script type="importmap">',1),encoding='utf-8');print([p['id'] for p in ph])

"""viewer/index.html for the Trail, from the police row's viewer: adds roof/label/ground switches, a legend and names; phone layout."""
import json,math,cv2,sys
from pathlib import Path
H=Path(__file__).resolve().parents[1];sys.path.insert(0,str(H/'scripts'));import frame as F
s=(H.parent/'police-row-model/viewer/index.html').read_text(encoding='utf-8');ST=json.loads((H/'out/stats.json').read_text())
def cut(a,b,new,inc=False):
    global s;i=s.index(a);j=s.index(b,i)+(len(b) if inc else 0);s=s[:i]+new+s[j:]
cut('<title>','</title>','<title>The Trail 1905 - street, Chutes, Venice and Blue Grotto')
cut('<meta name="claude:search"','>','<meta name="claude:search" content="Interactive 3D model of the Trail, the amusement street built on a pier over Guild\'s Lake at the 1905 Lewis and Clark Exposition in Portland: the pile-built deck, detailed fronts along the east side (Bismarck Cafe, Gay Paree, Cafe de la Paix, Jabour\'s arena, Streets of Cairo, Wild White Swan, The Cascades, Great Baltimore Fire, Darkness and Dawn, Diving Elk, Trip to Niagara Falls), the west side from Deutsches Haus through Siberia, Fair Japan, the Haunted Castle, Infant Incubators, Mirror Maze, Midnight Sun, Temple of Mirth, Galveston Flood and the Alaska-Klondike mine, Shooting the Chutes over its lagoon, the Carnival of Venice with its canal, the Blue Grotto with the Pumping Station and Malthoid roofing kiosk beside it, the shows behind as plain volumes, and thirty-four archival photographs to lay over it."')
s=s.replace('</style>',"""  .key { list-style:none; margin:12px 0 0; padding:0; font-size:12px; } .key li { display:flex; gap:8px; align-items:center; margin:3px 0; } .key i { flex:none; width:14px; height:14px; border-radius:3px; border:1px solid #0006; }
  #tags { position:absolute; inset:0; overflow:hidden; pointer-events:none; } #tags span { position:absolute; left:0; top:0; white-space:nowrap; font-size:11px; line-height:1; padding:3px 6px; border-radius:4px; background:rgba(27,25,22,.82); color:var(--ink); }
  button[aria-pressed=true] { border-color:var(--acc); color:var(--acc); }
  @media (max-width:760px) { #wrap { flex-direction:column; } #stage { flex:none; height:58vh; } #side { width:auto; flex:1; border-left:0; border-top:1px solid var(--line); } }
</style>""")
s=s.replace('<img id="photo" alt="">','<img id="photo" alt=""><div id="tags"></div>')
cut('<h1>','<label for="view">',f"""<h1>The Trail, 1905: the street, the Chutes and Venice</h1>
    <div class="sub">Both street fronts, the Chutes, the Carnival of Venice, the Blue Grotto and its neighbours are modelled from photographs, on the June 1905 Sanborn plan. The buildings behind the street fronts are plain boxes. So are the Old Plantation, Televue, Shooting Gallery and Harem, because no photo found so far shows them clearly. Tozier's is known only from the edge of its roof beside the Grotto and a glimpse of its back wall: its roof slope and its road front are guesses. Venice is shown without the gangway that a later photo has across its canal. The Mirror Maze front is partly a guess: no photo shows it straight on. The Portable House and the white rockwork beside the Pumping Station are not on the Sanborn. The house (AUTOMOBILE HOUSES on its lake side) is placed from the two photos that show it; the rockwork's distance from the road is estimated. The Grotto's back, stair and winged crest follow a photo taken from the Chutes; the porch on its road side follows one small print in Reid's 1905 guide. The Pumping Station is drawn 10 ft farther from the road than on the Sanborn, where two photos put it. Colours are assumed: the photographs are black and white. Turn the roofs off to see the walls that shows share.</div>
    """)
s=s.replace('<div id="cam"></div>','''<div class="row"><button id="bRoof" aria-pressed="true">Roofs</button><button id="bTag" aria-pressed="true">Names</button></div>
    <ul class="key"><li><i style="background:#dcd1ba"></i>Plain box, height from the photos</li><li><i style="background:#b89e78"></i>Plain box, height from the storey count</li><li><i style="background:#8c8f94"></i>Plain box, no photo: guessed</li><li><i style="background:#b8452e"></i>Wall shared by two shows</li><li><i style="background:#b3a894"></i>Esplanade, for context</li></ul>
    <div id="cam"></div>''')
s=s.replace("../out/police_row.glb","../out/trail.glb")
s=s.replace("new THREE.Fog(0xcfd6d8, 900, 2500)","new THREE.Fog(0xcfd6d8, 1200, 4000)")
s=s.replace("{ left:-30, right:30, top:30, bottom:-30, near:1, far:300 }","{ left:-190, right:190, top:150, bottom:-150, near:1, far:600 }").replace("sun.position.set(-120, 180, -150)","sun.position.set(120, 190, 90)").replace("sun.shadow.normalBias = 0.05","sun.shadow.normalBias = 0.2")
cut("for (const x of [-20, 0, 20])","const sun =","")
s=s.replace("const inside = isInside(); fill.intensity = inside ? 0.35 : 0.0; insideLights.forEach(l => l.intensity = inside ? 45 : 0);","tags();").replace("function isInside() { return false; }\n","")
cut("const VIEWS = {","};","""const VIEWS = {
  'Carnival of Venice, from the seats': { p:[62, 11.6, 58], t:[43, 14.6, 88], fov:74 },
  "Venice: Doge's Palace and St Mark's": { p:[30, 12.5, 62], t:[46, 14, 88], fov:62 },
  'Venice: footbridge and Bridge of Sighs': { p:[21, 9.3, 65], t:[28.5, 11.5, 88], fov:60 },
  'Venice from the air': { p:[95, 62, 20], t:[42, 8, 74], fov:55 },
  'Venice from the hill (lettered wall)': { p:[190, 26, 70], t:[80, 11, 72], fov:30 },
  'Venice: behind the scenery': { p:[62, 30, 140], t:[50, 11, 88], fov:55 },
  'Deutsches Haus roof': { p:[-172, 30, -22], t:[-128, 16.5, 16], fov:44 },
  'Blue Grotto front': { p:[128, 18.5, -112], t:[100, 16, -105.5], fov:52 },
  'Behind the Blue Grotto, from the Chutes': { p:[62, 21, -100], t:[97, 13.5, -106], fov:50 },
  "Tozier's roof beside the Grotto": { p:[66, 27, -112], t:[92, 13, -95], fov:52 },
  'Pumping Station from the lake': { p:[58, 20, -130], t:[92, 12, -118], fov:44 },
  'Blue Grotto and Pumping Station': { p:[142, 30, -152], t:[82, 11, -114], fov:46 },
  'Portable House and roofing kiosk': { p:[118, 15, -140], t:[88, 11.3, -132], fov:52 },
  'Fair Japan: bazaar and torii gate': { p:[-58, 11.8, -17], t:[-71, 15.2, 0], fov:70 },
  'Fair Japan restaurant': { p:[-83.6, 11.2, -14], t:[-83.6, 13.8, 0], fov:62 },
  'Haunted Castle': { p:[-42, 11.6, -16.8], t:[-46, 16.6, 0], fov:80 },
  'Infant Incubators and Mirror Maze': { p:[-19, 11.6, -17.5], t:[-23, 13.4, 0], fov:70 },
  'Roast beef stand and Midnight Sun': { p:[13, 11.6, -13.8], t:[14, 13.6, 0], fov:86 },
  'Temple of Mirth': { p:[35.5, 11.6, -17], t:[36, 15.2, 0], fov:66 },
  'The Galveston Flood': { p:[59, 12, -18], t:[55, 16.8, 0], fov:68 },
  'Alaska-Klondike mine': { p:[108, 13, -21], t:[86, 17, 2], fov:58 },
  'Streets of Cairo gate': { p:[-14, 11.5, -1.2], t:[-12, 15.6, -18], fov:74 },
  'Inside Cairo: theatre and minaret': { p:[-6, 11.5, -26], t:[-19.5, 13.8, -57], fov:66 },
  'Wild White Swan to Baltimore Fire': { p:[11, 11.5, 0], t:[13.5, 14.8, -19], fov:76 },
  'Darkness and Dawn, Diving Elk': { p:[52, 12.2, -1.4], t:[51, 15.6, -19], fov:78 },
  'A Trip to Niagara Falls': { p:[93, 12, -4], t:[74, 16, -20], fov:60 },
  'Cairo gate from the Esplanade': { p:[-8, 10, -142], t:[-6, 11, -110], fov:70 },
  'Under the Chutes from the south-east': { p:[70, 24, -150], t:[2, 12, -92], fov:46 },
  'Haunted Castle rock from above': { p:[-28, 34, -26], t:[-51, 17, 9], fov:52 },
  'Shooting the Chutes, from the lagoon': { p:[-112, 13, -76], t:[-22, 14, -96], fov:52 },
  'From the Chutes platform': { p:[27, 27.2, -87], t:[-55, 11, -80], fov:62 },
  'Bridge end, from the bridge': { p:[-182, 27, -34], t:[-110, 14.5, -8], fov:48 },
  "East fronts: Gay Paree to Jabour's": { p:[-72, 13, -1.2], t:[-90, 15.2, -20], fov:72 },
  "Jabour's arena": { p:[-66, 11.5, -1.2], t:[-64, 15.8, -20], fov:72 },
  'Bismarck Cafe corner': { p:[-150, 12, 0], t:[-131, 14, -24], fov:50 },
  'West fronts: Haus, Swing, Siberia': { p:[-108, 12.5, -17.5], t:[-108, 15, 0], fov:78 },
  'A Trip to Siberia': { p:[-92, 11.5, -17], t:[-97, 16.5, 0], fov:58 },
  'Bridge end from the lake (west)': { p:[-150, 32, 95], t:[-108, 12, 15], fov:45 },
  'Aerial from the lake (south-west)': { p:[60, 120, 190], t:[-25, 8, 0], fov:45 },
  'Aerial from the bridge': { p:[-225, 85, -20], t:[-40, 8, -8], fov:45 },
  'East side, over the chutes lagoon': { p:[-20, 60, -190], t:[-30, 8, -20], fov:50 },
  'West side from above': { p:[30, 44, -64], t:[8, 12, 0], fov:72 },
  'On the street, looking north': { p:[92, 11.5, -9], t:[0, 11.8, -9], fov:50 },
  'Under the deck, east side': { p:[-52, 7.2, -66], t:[-90, 7.6, -45], fov:55 },
  'Straight down': { p:[-18, 330, -18.01], t:[-18, 0, -18], fov:45 },
""".rstrip()+"\n")
s=s.replace("    e.matrixAutoUpdate","    e.matrixAutoUpdate").replace("model.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });","model.traverse(o => { if (o.isMesh) { o.castShadow = o.material.name !== 'water'; o.receiveShadow = true; } });")
s=s.replace("// ---- photo comparison","""// ---- roofs and names
const isRoof = o => o.isMesh && /^(roof|dome)/.test(o.material.name);
const press = (b, on) => b.setAttribute('aria-pressed', on);
let roofs = true, names = true;
document.getElementById('bRoof').onclick = e => { roofs = !roofs; press(e.currentTarget, roofs); if (model) model.traverse(o => { if (isRoof(o)) o.visible = roofs; }); };
document.getElementById('bTag').onclick = e => { names = !names; press(e.currentTarget, names); };
const tagBox = document.getElementById('tags');
const TAGS = LABELS.map(l => { const el = document.createElement('span'); el.textContent = l.name; tagBox.append(el); return { el, v:new THREE.Vector3(...l.p) }; });
function tags() {
  const W = renderer.domElement.clientWidth, H = renderer.domElement.clientHeight, used = [], q = new THREE.Vector3();
  const order = TAGS.map(t => { q.copy(t.v).project(camera); return { t, x:(q.x + 1) / 2 * W, y:(1 - q.y) / 2 * H, z:q.z }; }).sort((a, b) => a.z - b.z);
  for (const o of order) {
    const w = o.t.w || (o.t.w = o.t.el.offsetWidth || 90), x0 = o.x - w / 2, y0 = o.y - 9;
    const ok = names && !aspect && o.z < 1 && x0 > 0 && x0 + w < W && y0 > 0 && o.y < H && !used.some(r => x0 < r[1] + 4 && x0 + w > r[0] - 4 && y0 < r[3] + 3 && y0 + 18 > r[2] - 3);
    o.t.el.style.visibility = ok ? 'visible' : 'hidden';
    if (ok) { used.push([x0, x0 + w, y0, y0 + 18]); o.t.el.style.transform = `translate(${x0}px,${y0}px)`; }
  }
}

// ---- photo comparison""",1)
s=s.replace("const CAMS = window.MODEL_CAMS || null;","const CAMS = window.MODEL_CAMS || null;\nconst LABELS = window.MODEL_LABELS || [];")
s=s.replace('viewBox="-30 -30 60 60" width="64" height="64"','viewBox="-38 -38 76 76" width="80" height="80"')
s=s.replace("const sun = new THREE","const sky = new THREE.DirectionalLight(0xe9eef4, 0.9); sky.position.set(-40, 90, -160); scene.add(sky);   // soft light on the fronts that face away from the sun\nconst sun = new THREE",1)
s=s.replace('0x4a4235, 1.1','0x6a6050, 1.7').replace('bias = -0.0005','bias = -0.001').replace('normalBias = 0.2','normalBias = 0.35')
nu,nv=F.to_plan(F.O[0],F.O[1]+1);cut("const nx =",";",f"const nx = {nu:.5f}, nz = {nv:.5f}");cut("  // north arrow:","\n","  // north arrow: true north in the model's axes (scripts/frame.py)")
k='  camera.updateProjectionMatrix();\n}\naddEventListener';assert s.count(k)==1;s=s.replace(k,"  camera.near = shift && document.getElementById('photoSel').value === 'auto' ? 29 : 0.1;   // that photo was taken from inside the Chutes platform: leave its timbers out\n"+k)
(H/'viewer/index.html').write_text(s,encoding='utf-8')
T=json.loads((H/'viewer/photos/photos.json').read_text());o=[]
for p in T: h,w=cv2.imread(str(H/f"viewer/photos/{p['id']}.jpg")).shape[:2];o.append({'id':p['id'],'label':p.get('title') or p['label'],'title':p.get('title') or p['label'],'w':w,'h':h})
(H/'viewer/photos/photos.json').write_text(json.dumps(o,indent=1))

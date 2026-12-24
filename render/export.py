"""Step 1: the finished model out of the fair viewer, as one GLB, with the solved camera of JWpic-000168 beside it.
    python render/export.py WORKDIR
Opens dist/fair in a headless Edge; the page writes the scene back here with three.js's own exporter."""
import sys,json,math,http.server,pathlib
import numpy as np
S=pathlib.Path(sys.argv[1]); S.mkdir(parents=True,exist_ok=True); FAIR=pathlib.Path('dist/fair').resolve(); C={}
BROWSER=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
V=lambda e,n,z:[327.752+(e-7636000)*.3048, z*.3048, 792.561-(n-690300)*.3048]
_Q=json.load(open('airship-model/data/cams_raw.json'))['mcl168']; _P=json.load(open('airship-model/out/placement.json')); _t=math.radians(_P['rotation_ccw_deg']); _a,_b=math.cos(_t),math.sin(_t)
_D=lambda v:[float(_a*v[0]+_b*v[2]),float(v[1]),float(-_b*v[0]+_a*v[2])]; _u,_h,_v,_y,_p,_r,_f=_Q
_F=np.array([math.cos(_y)*math.cos(_p),math.sin(_p),math.sin(_y)*math.cos(_p)]); _R=np.array([-math.sin(_y),0,math.cos(_y)]); _U=np.cross(_R,_F); _up=math.cos(_r)*_U-math.sin(_r)*_R; _rt=np.cross(_F,_up)
_o=V(_P['origin_e'],_P['origin_n'],0); C['G168']=dict(pos=[a+b*.3048 for a,b in zip(_o,_D([_u,_h,_v]))],right=_D(_rt),down=_D(-_up),fwd=_D(_F),f=_f*1600/3963,cx=800,cy=556.5,w=1600,h=1113)
json.dump(C,open(S/'cams.json','w'),indent=1)
html=(FAIR/'index.html').read_text(encoding='utf-8'); L="renderer.setAnimationLoop(() => { moveThings(performance.now() / 1000); moveFrame(); hoverFrame(); renderer.render(scene, camera); });"; assert html.count(L)==1
JS='''
const PC=%s; let shot=0;
renderer.setAnimationLoop(() => { const V=a=>new THREE.Vector3(...a); renderer.setPixelRatio(1); renderer.setSize(PC.w,PC.h,false);
 camera.matrixAutoUpdate=false; const b=new THREE.Matrix4().makeBasis(V(PC.right),V(PC.down).negate(),V(PC.fwd).negate()).setPosition(V(PC.pos)); camera.position.copy(V(PC.pos)); camera.quaternion.setFromRotationMatrix(b); camera.matrix.copy(b); camera.matrixWorld.copy(b); camera.matrixWorldInverse.copy(b).invert(); camera.matrixWorldAutoUpdate=false;
 const n=PC.near||1,f=30000; camera.near=n; camera.far=f; camera.projectionMatrix.set(2*PC.f/PC.w,0,1-2*PC.cx/PC.w,0, 0,2*PC.f/PC.h,2*PC.cy/PC.h-1,0, 0,0,-(f+n)/(f-n),-2*f*n/(f-n), 0,0,-1,0); camera.projectionMatrixInverse.copy(camera.projectionMatrix).invert();
 if(window.__go) renderer.render(scene,camera);
 if(!shot && window.__go){ shot=1; sendScene('%s'); } });
async function sendScene(n){ try{
 const {GLTFExporter}=await import('three/addons/exporters/GLTFExporter.js'); scene.updateMatrixWorld(true); const L=[]; let i=0;
 scene.traverseVisible(o=>{ if(o.isMesh){ const m=o.material; L.push([o.name,o.isInstancedMesh?o.count:0,o.geometry.attributes.position.count,Array.isArray(m)?'multi':[m.type,m.name,m.color&&m.color.getHexString(),!!m.map,m.vertexColors,m.transparent,m.opacity,m.side]]);} });
 await fetch('/log?'+encodeURIComponent('meshes '+L.length)); await fetch('/save/list_'+n,{method:'POST',body:JSON.stringify(L)});
 const b=await new GLTFExporter().parseAsync(scene,{binary:true,onlyVisible:true,maxTextureSize:4096}); await fetch('/save/glb_'+n,{method:'POST',body:new Blob([b])});
 }catch(e){fetch('/log?'+encodeURIComponent('ERR '+e.stack));} }
let quiet=0; setInterval(()=>{const ok=model&&coming.of&&coming.n+coming.lost>=coming.of&&more.hidden&&status.hidden; quiet=ok?quiet+1:0; window.__st=coming.n+'/'+coming.of; if(quiet>8)window.__go=1; if(!window.__go)fetch('/log?'+window.__st+more.textContent).catch(()=>{})},500);
'''
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory=str(FAIR),**k)
    def do_GET(s):
        q=s.path.split('?')[0].strip('/').split('/')
        if len(q)>2 and q[0] in C:
            if q[2] in('','index.html'):
                b=html.replace(L,JS%(json.dumps(C[q[0]]),q[0]+'_'+q[1])).encode(); s.send_response(200); s.send_header('Content-Type','text/html; charset=utf-8'); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.wfile.write(b); return
            s.path='/'+'/'.join(q[2:])
        if q[0]=='log': print(s.path,flush=True); s.send_response(204); s.end_headers(); return
        super().do_GET()
    def do_POST(s):
        n=s.path.rsplit('/',1)[1]; assert n.replace('_','').isalnum(); (S/('scene.glb' if n.startswith('glb_') else 'scene_list.json')).write_bytes(s.rfile.read(int(s.headers['Content-Length']))); s.send_response(204); s.end_headers()
    def log_message(s,*a): pass
http.server.ThreadingHTTPServer.request_queue_size=128; srv=http.server.ThreadingHTTPServer(('127.0.0.1',8872),H)
import threading,time,subprocess,tempfile
threading.Thread(target=srv.serve_forever,daemon=True).start(); out=S/'scene.glb'; out.unlink(missing_ok=True); t0=time.time()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
    p=subprocess.Popen([BROWSER,'--headless=new','--use-angle=d3d11','--enable-gpu',f'--user-data-dir={prof}','--window-size=1600,1280','http://127.0.0.1:8872/G168/day/index.html'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    while not out.exists() and time.time()-t0<240: time.sleep(1)
    time.sleep(3); subprocess.run(['taskkill','/T','/F','/PID',str(p.pid)],capture_output=True)
print('scene.glb',out.stat().st_size if out.exists() else 'NOT WRITTEN',round(time.time()-t0),'s')

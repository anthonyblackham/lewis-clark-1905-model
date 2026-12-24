"""Step 3: materials, water, dressing, sky and lamps; then the picture. Run from the repository's folder:
    blender -b WORKDIR/fair.blend -P render/scene.py -- WORKDIR 2400 200 day|night OUT.png
Not from the survey model, and in a collection of their own: the far-shore trees, the bluff, the brush below the camera, sky and clouds.
Night: every lamp of night-lights/out/lights.csv is a glowing ball that really lights the scene. Dark blue sky, afterglow and stars are for looks."""
import bpy,sys,json,math,random,time; import numpy as np; from mathutils import Matrix,Vector
a=sys.argv[sys.argv.index('--')+1:]; S=a[0]; W=int(a[1]); SPP=int(a[2]); MODE=a[3]; OUT=a[4]; NIGHT=MODE=='night'; t0=time.time(); random.seed(5); rng=np.random.default_rng(5)
sc=bpy.context.scene; FT=.3048; P=json.load(open(S+'/cams.json'))['G168']; B=lambda v:Vector((v[0],-v[2],v[1]))
C=B(P['pos']); R,D,F=B(P['right']),B(P['down']),B(P['fwd']); f=P['f']
ray=lambda x,y:(F+R*((x-800)/f)+D*((y-556.5)/f))
cam=bpy.data.cameras.new('JW168'); co=bpy.data.objects.new('JW168',cam); sc.collection.objects.link(co); co.matrix_world=Matrix.Translation(C)@Matrix((R,-D,-F)).transposed().to_4x4()
cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=f*36/1600; cam.clip_start=1; cam.clip_end=40000; sc.camera=co
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
dress=bpy.data.collections.new('Dressing (not from the survey model)'); sc.collection.children.link(dress)
# ---- the two airships out of the merged concourse mesh; Gelatine back in where the photograph has it
import bmesh
bpy.context.view_layer.update(); root=bpy.data.objects['aeronautic_concourse']; RI=root.matrix_world.inverted(); n=0
for o in root.children_recursive:
    if o.type!='MESH': continue
    bm=bmesh.new(); bm.from_mesh(o.data); kill=[]; mw=RI@o.matrix_world
    for v in bm.verts:
        q=mw@v.co; x,z,y=q.x/FT,-q.y/FT,q.z/FT
        if (math.hypot(x+134.5,z+123.9)<36 and y>45) or (abs(x+62)<34 and abs(z+92)<14 and y<70 and y>19): kill.append(v)
    n+=len(kill)
    if kill: bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(o.data)
    bm.free()
print('cut',n,'verts of the merged airships')
old=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath='airship-model/out/gelatine.glb'); new=[o for o in bpy.data.objects if o not in old]; me=[o for o in new if o.type=='MESH']
for o in me:                                                         # the photograph shows no name on the bag
    mats=[m.name.split('.')[0] for m in o.data.materials]; bm=bmesh.new(); bm.from_mesh(o.data); k=[f_ for f_ in bm.faces if mats[f_.material_index]=='ink' and f_.calc_center_median().z>9*FT]
    print('lettering faces',len(k),mats); bmesh.ops.delete(bm,geom=k,context='FACES'); bm.to_mesh(o.data); bm.free()
bpy.context.view_layer.update()
V=[o.matrix_world@v.co for o in me for v in o.data.vertices]; lo=[min(v[i] for v in V) for i in range(3)]; hi=[max(v[i] for v in V) for i in range(3)]; print('gelatine box ft',[round(x/FT,1) for x in lo+hi])
top=[o for o in new if o.parent is None]; e=bpy.data.objects.new('Gelatine_fly',None); sc.collection.objects.link(e)
for o in top: o.parent=e
d=f*52*FT/257; v=ray(381,440); bagc=C+v*d                      # centre of the bag
yaw=8; fwd=(-R*math.cos(math.radians(yaw))-F*math.sin(math.radians(yaw))); fwd.z=0; fwd.normalize(); up=Vector((0,0,1)); p=math.radians(8.3)
X=fwd*math.cos(p)+up*math.sin(p); Zu=up*math.cos(p)-fwd*math.sin(p); Y=Zu.cross(X)
M=Matrix((X,Y,Zu)).transposed().to_4x4()
bag=Vector(((lo[0]+hi[0])/2,0,hi[2]-11.6*FT)); e.matrix_world=Matrix.Translation(bagc-M@bag)@M
def mat(name,col,rough=.9):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; return m
def cyl(p,q,r,m):
    q=Vector(q);p=Vector(p); g=(q-p); bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=g.length,vertices=8,location=(p+q)/2,rotation=g.to_track_quat('Z','Y').to_euler()); o=bpy.context.object; o.data.materials.append(m); return o
if not NIGHT: cyl(C+ray(440,535)*d,C+ray(411,1040)*d,.018,mat('rope',(.12,.1,.08)))
# the captive balloon rides up and down in the viewer: here where the photograph has it, over its own hoist, top of the bag at y 845
hub=next(o for o in bpy.data.objects if o.name.split('.')[0]=='captive_balloon').parent; be,bn=json.load(open('airship-model/out/placement.json'))['balloon']['at_2913'][:2]
q=Vector((327.752+(be-7636000)*FT,-(792.561-(bn-690300)*FT),0)); h_=ray(883,845); zt=C.z+h_.z/math.hypot(h_.x,h_.y)*math.hypot(q.x-C.x,q.y-C.y)
v=q-C; w_=v.dot(F); hub.matrix_world=Matrix.Translation(Vector((q.x,q.y,zt-12.7))); print('balloon: hoist at photo x',round(800+f*v.dot(R)/w_),'(883 in the photograph), basket',round((zt-12.7)/FT),'ft')
if NIGHT:                                                            # no record of a flight after dark
    for o in me: o.hide_render=True
# ---- materials: weathered staff, richer grass, water
WATER=bpy.data.objects['Mesh_2']
def noise_on(m,scale,amt,sat=1.,val=1.,bump=0.,hue=.5):
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    if not b: return
    N=nt.nodes.new; L=nt.links.new; i=b.inputs['Base Color']; src=i.links[0].from_socket if i.links else None
    hs=N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=sat; hs.inputs['Hue'].default_value=hue
    if src: L(src,hs.inputs['Color'])
    else: hs.inputs['Color'].default_value=i.default_value[:]
    g=N('ShaderNodeNewGeometry'); t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.65; L(g.outputs['Position'],t.inputs['Vector'])
    r=N('ShaderNodeMapRange'); r.inputs['From Min'].default_value=.3; r.inputs['From Max'].default_value=.7; r.inputs['To Min'].default_value=val*(1-amt); r.inputs['To Max'].default_value=val*(1+amt); L(t.outputs[0],r.inputs['Value']); L(r.outputs[0],hs.inputs['Value']); L(hs.outputs[0],i)
    if bump: u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.3; L(t.outputs[0],u.inputs['Height']); L(u.outputs[0],b.inputs['Normal'])
def boards(m,wide,col,amt,gap,axis=None,rough=.85):
    '''separate boards of width `wide` m: each its own tone, dark gaps, streaks of grain. axis None = upright boards on any wall'''
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; g=N('ShaderNodeNewGeometry')
    dt=N('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L(g.outputs['Position'],dt.inputs[0])
    if axis is None:
        cx=N('ShaderNodeVectorMath'); cx.operation='CROSS_PRODUCT'; L(g.outputs['True Normal'],cx.inputs[0]); cx.inputs[1].default_value=(0,0,1); nz=N('ShaderNodeVectorMath'); nz.operation='NORMALIZE'; L(cx.outputs[0],nz.inputs[0]); L(nz.outputs[0],dt.inputs[1])
    else: dt.inputs[1].default_value=axis
    def M(op,a,b_=None):
        n=N('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,b_)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    u=M('DIVIDE',dt.outputs['Value'],wide); fl=M('FLOOR',u); fr=M('FRACT',u); wn=N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='1D'; L(fl,wn.inputs['W'])
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,9,.6) if axis is None else (3,3,3); L(g.outputs['Position'],mp.inputs['Vector']); t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=6; L(mp.outputs[0],t.inputs['Vector'])
    big=N('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=.16; L(g.outputs['Position'],big.inputs['Vector'])
    val=M('ADD',M('ADD',M('MULTIPLY',wn.outputs['Value'],amt),1-amt/2),M('ADD',M('MULTIPLY',M('SUBTRACT',t.outputs[0],.5),.9),M('MULTIPLY',M('SUBTRACT',big.outputs[0],.5),.7)))
    edge=M('GREATER_THAN',M('ABSOLUTE',M('SUBTRACT',fr,.5)),.5-gap); val=M('MULTIPLY',val,M('SUBTRACT',1,M('MULTIPLY',edge,.75)))
    hs=N('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*col,1); L(val,hs.inputs['Value']); L(hs.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
at=lambda x,y,z:(lambda v:C+v*((z*FT-C.z)/v.z))(ray(x,y)); walk_dir=(at(1400,861,21)-at(300,861,21)).normalized(); print('walk dir',walk_dir)
PLANKED={}
for root_,nm,args in(('Fence1905','board',(.2,(.060,.043,.030),.75,.06)),('Lakefront1905','planks',(.3,(.235,.175,.120),.55,.07,tuple(walk_dir))),('Lakefront1905','fascia',(.9,(.265,.205,.145),.5,.03)),
  ('aeronautic_concourse','boardv',(.25,(.105,.076,.052),.6,.06)),('aeronautic_concourse','board2',(.25,(.085,.062,.043),.6,.06)),('BridgeOfNations','plank',(.3,(.235,.18,.125),.5,.07,tuple(walk_dir)))):
    for o in bpy.data.objects[root_].children_recursive:
        if o.type=='MESH' and o.data.materials[0].name.split('.')[0]==nm: boards(o.data.materials[0],*args); PLANKED[o.data.materials[0].name]=o
# the walk's lagoon side is a closed board face nearly down to the water in the photograph, not open piles
k_=0
for o in bpy.data.objects['Lakefront1905'].children_recursive:
    if o.type=='MESH' and o.data.materials[0].name.startswith('fascia'):
        mw=o.matrix_world; zs=[(mw@v.co).z/FT for v in o.data.vertices]; print('fascia z ft',sorted(set(round(z,1) for z in zs))[:14])
        for v,z in zip(o.data.vertices,zs):
            if 18.6<z<20.45: v.co.z-=(z-18.35)*FT; k_+=1
print('board face verts lowered',k_)
for m in list(bpy.data.materials):
    if m.name in PLANKED: continue
    if not m.use_nodes: continue
    k=m.name.split('.')[0]; b=m.node_tree.nodes.get('Principled BSDF')
    if not b: continue
    b.inputs['Roughness'].default_value=max(b.inputs['Roughness'].default_value,.75) if k not in('glass','silk') else .35
    if k in('staff','trim','wall','plaster','stucco','stucco2','plaster2','relief','statue','cream','staff2'): noise_on(m,.25,.09,.9,.80)
    elif k in('grass','turf','turf_face','leaf','leaf2','leaf3','bush','low','needle','needle2','fir'): noise_on(m,.12,.35,1.25,.42,0,.455)
    elif k.rstrip('0123456789') in('board','fence','timber','wood','pile','shed','plank','post','batten','siding','gate','shingle','lattice','boardv','brown','paintb','timber'): noise_on(m,1.5,.35,1.1,.24)
    elif k in('walk','walk_draft','road','drive'): noise_on(m,.3,.14,.9,.50)
for o in (bpy.data.objects.get('mesh_0.001'),bpy.data.objects.get('mesh_0')):
    if o:
        for m in o.data.materials: print('GROUND',o.name,m.name,len(o.data.polygons)); 
for nm in('Material_0','Material_3'): 
    m=bpy.data.materials.get(nm); m and noise_on(m,.06,.38,1.1,.40,.5,.39)
w=bpy.data.materials.new('lake'); w.use_nodes=True; nt=w.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.018,.035,.036,1); b.inputs['Roughness'].default_value=.045; b.inputs['IOR'].default_value=1.33
N=nt.nodes.new;L=nt.links.new; g=N('ShaderNodeNewGeometry'); h=None
mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.,1); L(g.outputs['Position'],mp.inputs['Vector'])
for s,dist,st in((.9,.05,.13),(.05,.6,.10)):
    t=N('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=4; L(mp.outputs[0],t.inputs['Vector']); u=N('ShaderNodeBump'); u.inputs['Strength'].default_value=st; u.inputs['Distance'].default_value=dist; L(t.outputs[0],u.inputs['Height'])
    if h: L(h.outputs[0],u.inputs['Normal'])
    h=u
L(h.outputs[0],b.inputs['Normal']); WATER.data.materials.clear(); WATER.data.materials.append(w); lakez=(WATER.matrix_world@WATER.data.vertices[0].co).z; print('lake z ft',lakez/FT)
# ---- dressing: trees of leaf cards, shared meshes
def crown(kind,seed,n,lf=1.):
    r=np.random.default_rng(seed); q=[]
    if kind=='broad':
        cs=r.normal(size=(16,3)); cs/=np.linalg.norm(cs,axis=1)[:,None]; cs=cs*[.27,.27,.26]*r.uniform(.5,1,(16,1))+[0,0,.6]; c=cs[r.integers(0,16,n)]; dd=r.normal(size=(n,3)); dd/=np.linalg.norm(dd,axis=1)[:,None]; p=c+dd*r.uniform(.08,.17,(n,1)); s=r.uniform(.018,.038,n)*lf
    else:
        z=r.beta(1.,1.5,n)*.88+.1; ang=r.uniform(0,2*np.pi,n); layer=.75+.25*np.cos(z*70); rad=(1-z)**.85*.21*layer*np.sqrt(r.uniform(.25,1,n))+.008; p=np.c_[rad*np.cos(ang),rad*np.sin(ang),z-rad*.35]; s=r.uniform(.014,.03,n)
    A=r.normal(size=(n,3)); A/=np.linalg.norm(A,axis=1)[:,None]; Q=np.cross(A,r.normal(size=(n,3))); Q/=np.linalg.norm(Q,axis=1)[:,None]; s=s[:,None]
    vs=np.stack([p-A*s,p+Q*s*.7,p+A*s,p-Q*s*.7],1).reshape(-1,3); fs=[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)]
    k=len(vs); w_=.012; tr=np.array([(-w_,-w_,0),(w_,-w_,0),(w_,w_,0),(-w_,w_,0),(0,0,.7)]); vs=np.r_[vs,tr]; tf=[(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)]
    m=bpy.data.meshes.new(f'{kind}{seed}'); m.from_pydata(vs.tolist(),[],fs+tf); m.materials.append(LM[kind]); m.materials.append(BARK); m.polygons.foreach_set('material_index',[0]*len(fs)+[1]*4); return m
def leafmat(name,c1,c2):
    m=mat(name,c1,.8); nt=m.node_tree; o=nt.nodes.new('ShaderNodeObjectInfo'); g=nt.nodes.new('ShaderNodeNewGeometry'); ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.65
    x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.inputs[6].default_value=(*c1,1); x.inputs[7].default_value=(*c2,1); K=nt.links.new; K(g.outputs['Random Per Island'],ad.inputs[0]); K(o.outputs['Random'],mu.inputs[0]); K(mu.outputs[0],ad.inputs[2]); K(ad.outputs[0],x.inputs[0]); K(x.outputs[2],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
LM={'broad':leafmat('dress_leaf',(.022,.040,.013),(.085,.110,.036)),'fir':leafmat('dress_needle',(.010,.024,.010),(.03,.05,.022))}; BARK=mat('dress_bark',(.09,.07,.05))
T={k:[crown(k,i,2600) for i in range(5)] for k in LM}; NEAR=[crown('broad',50+i,60000,.36) for i in range(4)]; SPRIG=[crown('broad',70+i,5000,.42) for i in range(4)]
def plant(m,p,h,wd):
    o=bpy.data.objects.new('dress',m); o.location=p; o.rotation_euler=(0,0,random.uniform(0,6.28)); o.scale=(h*wd,h*wd,h); dress.objects.link(o)
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
hF=Vector((F.x,F.y,0)).normalized(); hR=Vector((R.x,R.y,0)).normalized()
def ground(x,y,top=400):
    ok,p,nn,i,o,_=sc.ray_cast(dg,Vector((x,y,top)),Vector((0,0,-1))); return (p,o.name) if ok else (None,None)
# where the model's own land lies behind the lake
from collections import Counter; seen=Counter(); cnt=0
for i in range(26000):
    dist=rng.uniform(850,3400); lat=rng.uniform(-.36,.36)*dist; q=C+hF*dist+hR*lat; p,o=ground(q.x,q.y); seen[(o,int(dist//400))]+=1
    if p is None or o=='Mesh_2' or p.z<lakez+.4 or (o not in('mesh_0.001','mesh_0','Mesh_4')): continue
    if -10<lat+0 and lat<560 and dist<1050: continue            # keep off the government peninsula
    cl=math.sin(q.x/61)+math.sin(q.y/83+q.x/140)+math.sin(q.x/27+2)*.6
    if cl<rng.uniform(-1.6,.6): continue
    k='broad' if rng.random()<.93 else 'fir'; plant(random.choice(T[k]),p-Vector((0,0,.3)),(rng.uniform(9,24)+3*cl) if k=='broad' else rng.uniform(17,30),rng.uniform(.85,1.4)); cnt+=1
print('far trees on the model ground',cnt,seen.most_common(25))
# the bluff of the Peninsula beyond the river: a long low rise, 150 ft, with standing timber
br=[]; 
for i in range(5200):
    lat=rng.uniform(-1900,1900); dep=rng.uniform(0,350); q=C+hF*(3700+dep)+hR*lat; z=lakez+30+dep*.05+9*math.sin(lat/330)+6*math.sin(lat/113+1); k='fir' if rng.random()<.6 else 'broad'; plant(random.choice(T[k]),Vector((q.x,q.y,z-1)),rng.uniform(20,40)*(1.25 if (abs(lat-10)<90) else 1),rng.uniform(.9,1.3))
vs=[];fs=[]
for j in range(61):
    lat=-2400+80*j
    for dep,z in((-500,-6),(0,30+9*math.sin(lat/330)+6*math.sin(lat/113+1)),(1500,60)): q=C+hF*(3700+dep)+hR*lat; vs.append((q.x,q.y,lakez+z))
    if j: k=3*j; fs+=[(k-3,k,k+1,k-2),(k-2,k+1,k+2,k-1)]
m=bpy.data.meshes.new('bluff'); m.from_pydata(vs,[],fs); m.materials.append(mat('dress_bluff',(.05,.075,.03))); dress.objects.link(bpy.data.objects.new('bluff',m))
# brush on the slope below the camera, along the photograph's outline
prof=[(0,965),(60,955),(160,960),(300,965),(420,940),(460,925),(520,950),(640,965),(740,945),(800,985),(850,1040)]; near=0
for i in range(330):
    x=rng.uniform(-40,850); dist=rng.uniform(38,115); v=ray(x,900); v=Vector((v.x,v.y,0)).normalized(); q=C+v*dist; p,o=ground(q.x,q.y)
    if p is None or o=='Mesh_2': continue
    sprig=i%6==0; yt=np.interp(x,*zip(*prof))+(rng.uniform(-22,30) if sprig else 22+14*math.sin(x/23)+18*math.sin(x/61+1)+rng.uniform(5,110)); r_=ray(x,yt); zt=C.z+dist*r_.z/math.hypot(r_.x,r_.y); h=zt-p.z
    if h<1.2: continue
    h=min(h,9.); plant(random.choice(SPRIG if sprig else NEAR),p-Vector((0,0,h*.12)),h*1.1,rng.uniform(.35,.6) if sprig else rng.uniform(.7,1.3)); near+=1
print('brush',near)
# ---- lamps, dusk sky
def lamps():
    import csv
    I,K=[],[]
    for q in csv.DictReader(open('night-lights/out/lights.csv',encoding='utf-8')):
        e,n,z=float(q['e']),float(q['n']),float(q['elev_ft']); p=Vector((327.752+(e-7636000)*FT,-(792.561-(n-690300)*FT),z*FT)); v=p-C; w_=v.dot(F)
        if w_<5 or abs(v.dot(R)/w_*f)>1100: continue
        I.append((*p,max(float(q['globe_ft']),.3)*FT/2*1.06)); K.append(float(q['cp']))
    I=np.array(I); K=np.array(K); print('lamps in view',len(I)); kinds={}
    o6=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)],float); f8=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    L_=K/(math.pi*I[:,3]**2); b_=np.round(np.log2(L_)*2).astype(int)          # one glowing material per half stop of brightness
    for k_ in np.unique(b_):
        s_=I[b_==k_]; n=len(s_); vs=(s_[:,None,:3]+o6[None]*s_[:,None,3:]).reshape(-1,3); fs=(f8[None]+np.arange(n)[:,None,None]*6).reshape(-1,3)
        m=bpy.data.meshes.new(f'lamps{k_}'); m.from_pydata(vs.tolist(),[],fs.tolist()); w_=bpy.data.materials.new(f'lamp{k_}'); w_.use_nodes=True; nt=w_.node_tree; nt.nodes.clear(); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(1,.56,.22,1); em.inputs[1].default_value=2**(k_/2)*LAMP; ou=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],ou.inputs[0])
        try: w_.cycles.emission_sampling='FRONT'
        except Exception as ex: print(ex)
        m.materials.append(w_); sc.collection.objects.link(bpy.data.objects.new(f'lamps{k_}',m))
LAMP=.32
if NIGHT:
    lamps(); wd=bpy.data.worlds.new('sky'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; N=nt.nodes.new;L=nt.links.new; bg=nt.nodes['Background']
    tc=N('ShaderNodeTexCoord'); sep=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sep.inputs[0]); cr=N('ShaderNodeValToRGB'); L(sep.outputs[2],cr.inputs[0]); e_=cr.color_ramp.elements
    e_[0].position=0; e_[0].color=(.052,.058,.080,1); e_[1].position=.6; e_[1].color=(.0022,.0042,.013,1); q=e_.new(.10); q.color=(.017,.026,.052,1); q=e_.new(.28); q.color=(.006,.011,.029,1)
    st=N('ShaderNodeTexVoronoi'); st.inputs['Scale'].default_value=170; L(tc.outputs['Generated'],st.inputs['Vector']); lt=N('ShaderNodeMapRange'); lt.inputs['From Min'].default_value=.0; lt.inputs['From Max'].default_value=.075; lt.inputs['To Min'].default_value=1; lt.inputs['To Max'].default_value=0; L(st.outputs['Distance'],lt.inputs['Value'])
    sp=N('ShaderNodeSeparateColor'); L(st.outputs['Color'],sp.inputs[0]); pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=9; L(sp.outputs[0],pw.inputs[0]); hi_=N('ShaderNodeMapRange'); hi_.inputs['From Min'].default_value=.06; hi_.inputs['From Max'].default_value=.3; L(sep.outputs[2],hi_.inputs['Value'])
    a1=N('ShaderNodeMath'); a1.operation='MULTIPLY'; L(lt.outputs[0],a1.inputs[0]); L(pw.outputs[0],a1.inputs[1]); a2=N('ShaderNodeMath'); a2.operation='MULTIPLY'; L(a1.outputs[0],a2.inputs[0]); L(hi_.outputs[0],a2.inputs[1])
    mxs=N('ShaderNodeMix'); mxs.data_type='RGBA'; L(a2.outputs[0],mxs.inputs[0]); L(cr.outputs[0],mxs.inputs[6]); mxs.inputs[7].default_value=(.75,.8,.9,1); L(mxs.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1
    mo=bpy.data.lights.new('moon','SUN'); mo.energy=.045; mo.color=(.62,.75,1); mo.angle=math.radians(2); so=bpy.data.objects.new('moon',mo); sc.collection.objects.link(so); so.rotation_euler=(Vector((-F.x-.8*R.x,-F.y-.8*R.y,0)).normalized()+Vector((0,0,.8))).to_track_quat('Z','Y').to_euler()
else:
    wd=bpy.data.worlds.new('sky'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; N=nt.nodes.new;L=nt.links.new; bg=nt.nodes['Background']; sky=N('ShaderNodeTexSky')
    print('sky types',[i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items]); sky.sun_elevation=math.radians(27); sky.sun_disc=False
    az=math.atan2(-F.x-.95*R.x,-F.y-.95*R.y); sky.sun_rotation=az; sky.altitude=30
    for k_,v_ in(('aerosol_density',1.6),('air_density',1.)): 
        if hasattr(sky,k_): setattr(sky,k_,v_)
    tc=N('ShaderNodeTexCoord'); sep=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sep.inputs[0])
    ma=N('ShaderNodeMath'); ma.operation='ADD'; ma.inputs[1].default_value=.09; L(sep.outputs[2],ma.inputs[0]); dv=N('ShaderNodeVectorMath'); dv.operation='DIVIDE'; L(tc.outputs['Generated'],dv.inputs[0]); L(ma.outputs[0],dv.inputs[1])
    cl=N('ShaderNodeTexNoise'); cl.inputs['Scale'].default_value=.75; cl.inputs['Detail'].default_value=10; cl.inputs['Roughness'].default_value=.58; cl.inputs['Distortion'].default_value=.4; L(dv.outputs[0],cl.inputs['Vector'])
    cr=N('ShaderNodeMapRange'); cr.interpolation_type='SMOOTHSTEP'; cr.inputs['From Min'].default_value=.43; cr.inputs['From Max'].default_value=.72; cr.inputs['To Max'].default_value=.85; L(cl.outputs[0],cr.inputs['Value'])
    mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(cr.outputs[0],mx.inputs[0]); L(sky.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(9.6,8.7,7.6,1); L(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=.115
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=5.2; sun.color=(1,.84,.64); sun.angle=math.radians(1.2); so=bpy.data.objects.new('sun',sun); sc.collection.objects.link(so)
    el=math.radians(27); sd=Vector((-F.x*1-.95*R.x,-F.y-.95*R.y,0)).normalized()*math.cos(el)+Vector((0,0,math.sin(el))); so.rotation_euler=sd.to_track_quat('Z','Y').to_euler()
# ---- render
sc.render.engine='CYCLES'; cy=sc.cycles; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); 
for d_ in pr.devices: d_.use=d_.type=='OPTIX'; print('device',d_.name,d_.type,d_.use)
cy.device='GPU'; cy.samples=SPP; cy.use_denoising=True; cy.max_bounces=6; cy.transparent_max_bounces=8
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast' if NIGHT else 'AgX - High Contrast'; sc.view_settings.exposure=.6 if NIGHT else -.12
if NIGHT: cy.use_light_tree=True; cy.sample_clamp_indirect=4
sc.render.resolution_x=W; sc.render.resolution_y=round(W*1113/1600); sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x=0,1; sc.render.border_max_y=1-262/1113; sc.render.border_min_y=1-1062/1113; sc.render.resolution_percentage=100; sc.render.filepath=OUT
vl=sc.view_layers[0]; vl.use_pass_mist=True; wd.mist_settings.start=350; wd.mist_settings.depth=5200
try:
    ng=bpy.data.node_groups.new('comp','CompositorNodeTree'); sc.compositing_node_group=ng; ng.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    rl=ng.nodes.new('CompositorNodeRLayers'); mi=ng.nodes.new('ShaderNodeMix'); mi.data_type='RGBA'; mm=ng.nodes.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=.45 if NIGHT else .34; out=ng.nodes.new('NodeGroupOutput'); al=ng.nodes.new('ShaderNodeMath'); al.operation='LESS_THAN'; al.inputs[1].default_value=.995; m2=ng.nodes.new('ShaderNodeMath'); m2.operation='MULTIPLY'
    K=ng.links.new; K(rl.outputs['Mist'],mm.inputs[0]); K(rl.outputs['Mist'],al.inputs[0]); K(mm.outputs[0],m2.inputs[0]); K(al.outputs[0],m2.inputs[1]); K(m2.outputs[0],mi.inputs[0]); K(rl.outputs['Image'],mi.inputs[6]); mi.inputs[7].default_value=(.014,.019,.034,1) if NIGHT else (.62,.70,.80,1)
    if NIGHT:                                                        # the soft glow round each lamp
        gl=ng.nodes.new('CompositorNodeGlare'); print('GLARE',[(i.name,getattr(i,'default_value',None)) for i in gl.inputs])
        for k_,v_ in (('Type','Bloom'),('Threshold',1.2),('Strength',.3),('Size',.35)):
            try: gl.inputs[k_].default_value=v_
            except Exception as ex: print('glare',k_,ex)
        K(mi.outputs[2],gl.inputs['Image']); K(gl.outputs['Image'],out.inputs[0])
    else: K(mi.outputs[2],out.inputs[0])
except Exception as ex: print('COMP',ex)
print('SETUP',round(time.time()-t0)); t1=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',round(time.time()-t1),'s')

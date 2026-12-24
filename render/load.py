"""Step 2: scene.glb into a Blender file.   blender -b -P render/load.py -- WORKDIR"""
import bpy,sys,time,collections; S=sys.argv[-1]; t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=S+'/scene.glb',merge_vertices=False)
print('IMPORT',round(time.time()-t),'s',len(bpy.data.objects),'objects',len(bpy.data.meshes),'meshes',len(bpy.data.materials),'mats')
bpy.ops.wm.save_as_mainfile(filepath=S+'/fair.blend',compress=False); print('DONE',round(time.time()-t))

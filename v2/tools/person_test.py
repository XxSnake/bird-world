import bpy,sys,os,time,math
R='/home/user/microsoft/microsoft-rocketbox/Assets/';o='/home/user/bird-world/v2/people/'
bpy.ops.wm.read_factory_settings(use_empty=True)
t=time.time();av=sys.argv[1];an=sys.argv[2]
import glob
f=glob.glob(R+f'Avatars/*/{av}/Export/*.fbx');print(f)
bpy.ops.wm.fbx_import(filepath=sorted(f)[0]);print('import %.1f'%(time.time()-t))
for x in bpy.data.objects: print(x.type,x.name,x.dimensions[:],len(x.data.vertices) if x.type=='MESH' else (len(x.data.bones) if x.type=='ARMATURE' else ''),[m.name for m in getattr(x.data,'materials',[])] if x.type=='MESH' else '')
print([ (i.name,i.size[:],i.filepath) for i in bpy.data.images])
a=glob.glob(R+f'Animations/*/{an}.max.fbx');print(a);n=set(bpy.data.objects);bpy.ops.wm.fbx_import(filepath=a[0])
for x in set(bpy.data.objects)-n: print('anim',x.type,x.name,x.animation_data.action.frame_range[:] if x.animation_data and x.animation_data.action else None)
print('fps',bpy.context.scene.render.fps)

import bpy,sys,os,time,math,glob,mathutils
R='/home/user/microsoft/microsoft-rocketbox/Assets/'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def load(av,an,fr,x,y,rot):
    n0=set(bpy.data.objects);i0=set(bpy.data.images);d=glob.glob(R+f'Avatars/*/{av}')[0]
    bpy.ops.wm.fbx_import(filepath=[f for f in glob.glob(d+'/Export/*.fbx') if 'facial' not in f][0]);new=[o for o in bpy.data.objects if o not in n0];arm=[o for o in new if o.type=='ARMATURE'][0];me=[o for o in new if o.type=='MESH'][0]
    for im in set(bpy.data.images)-i0: im.filepath=d+'/Textures/'+os.path.basename(im.filepath);im.reload()
    n1=set(bpy.data.objects);bpy.ops.wm.fbx_import(filepath=glob.glob(R+f'Animations/*/{an}.max.fbx')[0]);an_=[o for o in bpy.data.objects if o not in n1];A=[o for o in an_ if o.type=='ARMATURE'][0]
    arm.animation_data_create();arm.animation_data.action=A.animation_data.action
    try: arm.animation_data.action_slot=A.animation_data.action_slot
    except Exception as e: print('slot',e)
    for o in an_: bpy.data.objects.remove(o)
    e=bpy.data.objects.new('p',None);S.collection.objects.link(e);e.location=(x,y,0);e.rotation_euler=(0,0,rot)
    for o in (arm,me):
        if o.parent is None: o.parent=e
    for m in me.data.materials:
        b=[q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'][0];print(av,m.name,[l.to_socket.name for l in m.node_tree.links if l.to_node==b]);b.inputs['Roughness'].default_value=.75
    return arm,me
import random
P=[('Female_Adult_05','f_walk_neutral_01'),('Female_Adult_07','f_take_picture'),('Female_Adult_14','f_cell_phone_textmessage'),('Female_Adult_15','f_walk_stroll_01'),('Male_Adult_04','m_walk_neutral_01'),('Male_Adult_05','m_take_picture'),('Male_Adult_07','m_walk_stroll_01'),('Male_Adult_12','m_idle_look_around_01'),('Male_Adult_14','m_cell_phone_textmessage'),('Female_Child_01','f_walk_neutral_01'),('Male_Child_01','m_idle_look_around_01')]
for i,(a,b) in enumerate(P):
    try: load(a,b,12,(i-5)*1.0,0,random.Random(i).uniform(-.6,.6))
    except Exception as e: print('FAIL',a,b,e)
S.frame_set(14)
bpy.ops.mesh.primitive_plane_add(size=60);g=bpy.data.materials.new('g');g.use_nodes=True;g.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.2,.19,.18,1);bpy.context.object.data.materials.append(g)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;nt=w.node_tree;sk=nt.nodes.new('ShaderNodeTexSky');print([t.identifier for t in sk.bl_rna.properties['sky_type'].enum_items]);sk.sun_elevation=math.radians(34);sk.sun_rotation=math.radians(140);nt.links.new(sk.outputs[0],nt.nodes['Background'].inputs[0]);nt.nodes['Background'].inputs[1].default_value=.12
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.lens=50;co.location=(0,-15,1.9);co.rotation_euler=(math.radians(86.5),0,0)
S.render.engine='CYCLES';S.cycles.samples=48;S.cycles.use_denoising=True;S.render.resolution_x=1600;S.render.resolution_y=420;S.view_settings.view_transform='AgX';S.render.filepath='/home/user/bird-world/v2/people/try.png';c.shift_y=-.0;c.sensor_width=36
t=time.time();bpy.ops.render.render(write_still=True);print('render %.1f'%(time.time()-t))

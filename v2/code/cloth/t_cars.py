"""t_cars.py out uid:len ... - look at downloaded vehicles before they are let on the road: size, materials, and which way they face (red post stands at +x)"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth')
from lib import *;from basin import oglb
import time
out=sys.argv[1]
for q in sys.argv[2:]:
    u,l=q.split(':');bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=480,300;S.view_settings.view_transform='Standard'
    o=oglb(u,l=float(l));v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);print(u,'dims',np.ptp(v,0).round(2),'min',v.min(0).round(3),'faces',len(o.data.polygons),flush=True);mi=np.empty(len(o.data.polygons),'i4');o.data.polygons.foreach_get('material_index',mi);n=np.bincount(mi,minlength=len(o.data.materials))
    for i,m in enumerate(o.data.materials):
        b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if m and m.use_nodes else None;print('   ',i,m.name[:36] if m else None,n[i],None if b is None else ('tex' if b.inputs['Base Color'].links else [round(x,2) for x in b.inputs['Base Color'].default_value[:3]],'metal',round(b.inputs['Metallic'].default_value,2),'rough',round(b.inputs['Roughness'].default_value,2),'alpha',round(b.inputs['Alpha'].default_value,2),'tr',round(b.inputs['Transmission Weight'].default_value,2)))
    g=NT('red');mesh('post',[(3.6,-.1,0),(3.8,-.1,0),(3.8,.1,0),(3.6,.1,0),(3.6,-.1,1.5),(3.8,-.1,1.5),(3.8,.1,1.5),(3.6,.1,1.5)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],g.done(g('BsdfPrincipled',Base_Color=(.9,0,0))));g=NT('gr');mesh('gr',[(-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.12,.12,.12),Roughness=.9)))
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8;su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.2;su.rotation_euler=(.7,.4,0);S.collection.objects.link(su)
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.lens=45;L_=float(l);from mathutils import Vector
    for k,p in enumerate([(1.5*L_,-1.45*L_,1.05*L_),(-1.5*L_,-1.0*L_,1.5*L_)]): c.location=p;c.rotation_euler=(Vector((0,0,.6))-Vector(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'{out}/{u[:6]}_{k}.png';bpy.ops.render.render(write_still=True)

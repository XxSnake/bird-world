"""t_fleet.py out.png - the whole fleet on a car park, all of them must face right (+x)"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest')
from lib import *;import fleet
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=1500,1000;S.view_settings.view_transform='Standard'
V=fleet.variants()
for i,(o,w,l) in enumerate(V): o.location=((i%6)*7.5-18,(i//6)*4.2-10,0)
print(len(V),sum(len(o.data.polygons) for o,_,_ in V),flush=True)
g=NT('gr');mesh('gr',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.12,.12,.12),Roughness=.9)))
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.65,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8;su=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));su.data.energy=3.2;su.rotation_euler=(.9,.4,0);S.collection.objects.link(su)
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.lens=38;c.location=(8,-36,24);c.rotation_euler=(Vector((0,1,0))-c.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=sys.argv[1];bpy.ops.render.render(write_still=True)

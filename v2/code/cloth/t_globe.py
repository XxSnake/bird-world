import sys;sys.path.insert(0,'.');from lib import *;import bpy,math,numpy as np,westgate
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
m=westgate.opal()
for i,x in enumerate((-.35,.35)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.21,location=(x,0,5));o=bpy.context.object;o.data.materials.append(m);bpy.ops.object.shade_smooth()
bpy.ops.object.light_add(type='SUN',rotation=(math.radians(55),0,math.radians(150)));bpy.context.object.data.energy=9.;bpy.context.object.data.color=(1,.87,.62)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.5,.8,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.1
bpy.ops.object.camera_add(location=(0,-3,4.6),rotation=(math.radians(97),0,0));S.camera=bpy.context.object;S.camera.data.lens=70
S.render.engine='CYCLES';S.cycles.samples=24;S.render.resolution_x=640;S.render.resolution_y=300;S.view_settings.view_transform='AgX';S.render.image_settings.file_format='JPEG';S.render.filepath='/tmp/claude-0/s/765087100334/scratchpad/b2/globe.jpg';bpy.ops.render.render(write_still=True)

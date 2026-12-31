import sys;sys.path.insert(0,'.');import os;os.environ['QUICK']='1';import film,bpy,math,numpy as np
from lib import reset
from mathutils import Vector
reset();S=film.SHOTS['rise']();from lib import camera,aim
o=camera((0,0,0),(0,1,0),S.lens);t=600/24;aim(o,np.array(S.cam(t)),np.array(S.look(t)),S.roll(t));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();sc=bpy.context.scene
for u,v in((.24,.34),(.20,.35),(.27,.335),(.05,.49),(.30,.45)):
    x=(u-.5)*36/S.lens;y=-(v-.5)*36*9/16/S.lens;d=(o.matrix_world.to_quaternion()@Vector((x,y,-1))).normalized();r=sc.ray_cast(dg,o.matrix_world.translation,d)
    ob=r[4];print((u,v),ob and ob.name,[m.name for m in ob.data.materials][:3] if ob else '',[round(c) for c in r[1]],'n',[round(c,2) for c in r[2]],'dist',round((r[1]-o.matrix_world.translation).length))

"""t_face.py out [W H N] [VAR=..] - the bird's face by itself, seen from the front or the side, and (WATER=1) as the bird sees it: in still water below its beak"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from lib import *
import bird,os
a=[q for q in sys.argv[1:] if '=' not in q];V=dict(q.split('=') for q in sys.argv[1:] if '=' in q);E=lambda k,d:float(V.get(k,d));reset();sky('syferfontein_18d_clear_puresky',E('LA',226))
W,H,N=[int(q) for q in (a[1:4] or (640,360,32))];o=camera((0,0,0),(0,1,0),E('LN',34));o.data.dof.use_dof=True;o.data.clip_start=.004
TO=bird.torso() if E('TO',1) else [];[q.data.transform(__import__('mathutils').Matrix.Translation((0,E('DN',-.0008),0))) for q in TO];O=[bird.bill()]+bird.head()+TO;e=bpy.data.objects.new('hd',None);bpy.context.scene.collection.objects.link(e)
for q in O: q.parent=e
d=E('D',.10);z=math.radians(E('AZ',0));y=math.radians(E('EL',0));aim(e,np.zeros(3),np.array([0,1.,0]),0.);c=d*np.array([math.sin(z)*math.cos(y),math.cos(z)*math.cos(y),math.sin(y)]);aim(o,c,np.array([0,.004,E('CY',-.006)]),0.);o.data.dof.focus_distance=d-.006;o.data.dof.aperture_fstop=E('FN',16.)
output(a[0],W,H,N);sc=bpy.context.scene;sc.render.use_motion_blur=False;bpy.ops.render.render(write_still=True)

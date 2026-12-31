"""t_inst.py n - what n instances of a roof tile cost in memory"""
import sys;sys.path.insert(0,'.')
from lib import *;import bai,resource
n=int(sys.argv[1]);reset();r=np.random.default_rng(1);P=np.c_[r.uniform(-50,50,(n,2)),r.uniform(0,2,n)];bai.tile_instances(P,np.tile([1.,0,0],(n,1)),np.tile([0,1.,.4],(n,1)))
S=bpy.context.scene;c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.location=(0,0,60);S.cycles.samples=1;S.render.resolution_x,S.render.resolution_y=320,180;S.render.use_motion_blur=True;S.render.filepath='/tmp/claude-0/s/765087100334/scratchpad/x.png';q=lambda:int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])//1024
a=q();bpy.ops.render.render(write_still=False);print('N',n,'before',a,'after',q(),'peak',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)

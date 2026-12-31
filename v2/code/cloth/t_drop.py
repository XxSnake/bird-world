"""t_drop.py - build the climb once, then take things away group by group and see what the renderer's memory does"""
import sys,ctypes;sys.path.insert(0,'.');import film,bpy
from lib import reset
reset();S=film.SHOTS['rise']();sc=bpy.context.scene;sc.render.use_persistent_data=False;libc=ctypes.CDLL('libc.so.6');q=lambda:int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])//1024
import threading,time
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(c);sc.camera=c;c.location=(0,0,900);sc.cycles.samples=1;sc.cycles.use_denoising=False;sc.render.resolution_x,sc.render.resolution_y=64,36;sc.render.use_motion_blur=True;sc.frame_set(300)
def shot(n):
    pk=[0];go=[1]
    def w():
        while go[0]: pk[0]=max(pk[0],q());time.sleep(.2)
    libc.malloc_trim(0);a=q();t=threading.Thread(target=w);t.start();bpy.ops.render.render(write_still=False);go[0]=0;t.join();print('DROP',n,'rest',a,'peak',pk[0],'renderer',pk[0]-a,flush=True)
shot('nothing')
def kill(f,n):
    k=0
    for o in [o for o in bpy.data.objects if o.type=='MESH' and f(o)]: bpy.data.objects.remove(o);k+=1
    bpy.ops.outliner.orphans_purge(do_recursive=True);shot(f'{n} ({k})')
import re
kill(lambda o:o.name.startswith('tile'),'tiles')
kill(lambda o:re.match(r'gn\d|lv\d|tr\d|litter',o.name),'ginkgos, litter')
kill(lambda o:o.data.shape_keys is not None or len(o.modifiers)>0 or 'fig' in o.name.lower() or 'adult' in o.name.lower(),'people, moving meshes')
kill(lambda o:re.match(r'(tr|fo|fh|orch|yard|rampart|foot|hw|avn|gv)',o.name) and (o.instance_type=='FACES' or o.parent is not None),'trees')
kill(lambda o:o.name.startswith('veh') or o.name.startswith('cars') or o.name.startswith('hwcar') or o.name.startswith('yecar'),'vehicles')
kill(lambda o:o.name in('in','out','buildings','slabs') ,'land, far buildings')
kill(lambda o:o.name.startswith('k_') or o.name.startswith('k2_'),'houses')

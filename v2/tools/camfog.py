"""camfog.py ascent-source outdir f1,f2.. - the camera of the last flight without its scene: writes fog.json so that mist can be tried on frames already rendered"""
import sys,json,os,textwrap;sys.path[:0]=['/home/user/bird-world/v2/scene'];os.environ.setdefault('BYTECOL','1')
import bpy,numpy as np,math
import ascent,film as f
from mathutils import Vector
src,out,fr=sys.argv[1:4];s=open(src).read();b=s[s.index('    KEY=np.array('):s.index('    keep=[];rq=')];ns=dict(vars(ascent));ns.update(f=f,n1=f.noise1,part=2);exec(textwrap.dedent(b),ns)
bpy.ops.wm.read_factory_settings(use_empty=True);ascent.reset();ascent.sky('qwantani_late_afternoon_puresky',226,1.);from lib import SUN,SKY,camera,aim;from air import horizon
o=camera((0,0,0),(0,1,0),22);C={}
for k in map(int,fr.split(',')):
    t=k/24;aim(o,np.array(ns['cam'](t),float),np.array(ns['look'](t),float),ns['rol'](t));bpy.context.view_layer.update();C[str(k)]=dict(loc=list(o.location),rot=[list(r) for r in o.rotation_quaternion.to_matrix()])
q=f'{out}/fog.json';old=json.load(open(q))['cam'] if os.path.exists(q) else {}
json.dump(dict(cam={**old,**C},lens=22,sun=dict(SUN),sky=SKY['name'],k=SKY['k'],hz=[[float(x) for x in c] for c in horizon(SKY['name'],SKY['u'])],vis=30000.),open(q,'w'));print('cams',len(C))

"""t_pick.py shot frame path.json x,y x,y .. - names of what lies behind these pixels (1280x720) of a frame, without the town"""
import sys,os,json;sys.path.insert(0,'/home/user/bird-world/v2/code/mere');import film;from lib import *
from mathutils import Vector
reset() if 'reset' in globals() else None
S=film.SHOTS[sys.argv[1]]();J=json.load(open(sys.argv[3]))[sys.argv[2]];
if os.environ.get('GATE'): import street,westgate;K,P=street.build(s1=70.,tree_to=70.,gk=5,people=False);westgate.lanterns()
dg=bpy.context.evaluated_depsgraph_get();R=np.array(J['rot']);C=np.array(J['loc']);sc=bpy.context.scene
for q in sys.argv[4:]:
    x,y=[float(v) for v in q.split(',')];d=R@np.array([(x-640)/1280*36/J['lens'],-(y-360)/1280*36/J['lens'],-1.]);d/=np.linalg.norm(d);o=C+d*.2;out=[]
    for k in range(4):
        h,p,n,i,ob,m=sc.ray_cast(dg,Vector(o),Vector(d))
        if not h: out.append('sky');break
        me=ob.data;mt=me.materials[me.polygons[i].material_index].name if me and hasattr(me,'polygons') and i<len(me.polygons) and me.materials else '?';out.append(f'{ob.name}/{mt} {np.linalg.norm(np.array(p)-C):.1f}m s={np.dot(np.array(p)[:2],film.EX if hasattr(film,"EX") else [1,0]):.1f} z={p.z:.1f} n={[round(v,2) for v in n]}');o=np.array(p)+d*.01
    print('PICK',q,' | '.join(out),flush=True)

import sys,os;sys.path.insert(0,'.');import film,bpy,numpy as np
from lib import reset
reset();S=film.SHOTS[sys.argv[1]]()
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render: continue
    B=np.array([o.matrix_world@__import__('mathutils').Vector(b) for b in o.bound_box]);lo,hi=B.min(0),B.max(0)
    if (np.abs(lo[:2]).max()<9 and np.abs(hi[:2]).max()<9): print(o.name,o.data.name,'par',o.parent and o.parent.name,'inst',o.instance_type,len(o.data.polygons),lo.round(1),hi.round(1),'par polys',o.parent and o.parent.type=='MESH' and len(o.parent.data.polygons))

import sys;sys.path.insert(0,'.');import film,bpy,collections
from lib import reset
reset();S=film.SHOTS[sys.argv[1]]();c=collections.Counter()
SZ=dict(FLOAT=4,INT=4,FLOAT2=8,FLOAT_VECTOR=12,FLOAT_COLOR=16,BYTE_COLOR=4,BOOLEAN=1,INT32_2D=8,INT16_2D=4)
for m in bpy.data.meshes:
    for a in m.attributes: c[(a.name[:14],a.domain,a.data_type)]+=len(a.data)*SZ.get(a.data_type,8)
for k,v in c.most_common(14): print(round(v/1e6),k)
print('undo',bpy.context.preferences.edit.use_global_undo)

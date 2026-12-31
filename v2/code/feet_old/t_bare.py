import sys;sys.path.insert(0,'.');import film,bpy
from lib import reset
reset();S=film.SHOTS[sys.argv[1]]()
dg=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type=='MESH' and any(k in o.data.name for k in('bare','willow','pla','maple')): print('BARE',o.name,o.data.name,[round(q,1) for q in o.matrix_world.translation],'par',o.parent and o.parent.name,'hide',o.hide_render,'users',[c.name for c in o.users_collection],'inst',o.instance_type)
n=0
for i in dg.object_instances:
    q=i.matrix_world.translation
    if i.object.type=='MESH' and q.length<14 and not i.object.name.startswith(('tile','gn')): 
        n+=1
        if n<60: print('INST',i.object.name,i.object.data.name,len(i.object.data.polygons),i.is_instance,i.parent and i.parent.name,[round(x,1) for x in q],[round(x,1) for x in i.object.dimensions])

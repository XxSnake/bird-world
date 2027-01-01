import sys,os;sys.path.insert(0,'.');os.environ['QUICK']='1';import film,bpy
from lib import reset
reset();S=film.SHOTS['rise']();m=bpy.data.materials['ground'];t=m.node_tree
print([x.name for x in bpy.data.materials if 'ground' in x.name or 'soil' in x.name or 'slab' in x.name]);b=[n for n in t.nodes if n.type=='BSDF_PRINCIPLED'];print(len(b),b[0].inputs['Specular IOR Level'].default_value,b[0].inputs['Base Color'].links[0].from_node.name)
x=b[0].inputs['Base Color'].links[0].from_node;print(x.type,x.blend_type,[ (i.name,i.is_linked,getattr(i,'default_value',None) and str(tuple(i.default_value) if hasattr(i.default_value,'__len__') else i.default_value)) for i in x.inputs],[(l.from_node.name,[(i.name,i.default_value) for i in l.from_node.inputs if hasattr(i,'default_value') and not hasattr(i.default_value,'__len__')]) for l in x.inputs[0].links])
for o in bpy.data.objects:
    if o.type=='MESH' and any(q and q.name.startswith('ground') for q in o.data.materials): print(o.name,len(o.data.polygons),[q.name for q in o.data.materials])

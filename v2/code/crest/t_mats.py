import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest')
from basin import *
import fleet
reset();o=fleet.model('bus');n=np.zeros(len(o.data.polygons),'i4');o.data.polygons.foreach_get('material_index',n);z=np.array([p.center.z for p in o.data.polygons])
for i,m in enumerate(o.data.materials):
    b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None);print('MAT',i,m.name,[round(q,3) for q in b.inputs['Base Color'].default_value[:3]],bool(b.inputs['Base Color'].links),(n==i).sum(),z[n==i].mean().round(2) if (n==i).any() else '',round(b.inputs['Metallic'].default_value,2))

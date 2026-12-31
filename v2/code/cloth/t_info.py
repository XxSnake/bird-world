import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from lib import *
for n in sys.argv[1:]:
    reset()
    for o in ph_model(n):
        b=np.array(o.bound_box);c=np.zeros(len(o.data.polygons),'i4');o.data.polygons.foreach_get('material_index',c);print('INFO',n,o.name[:26],'poly',len(o.data.polygons),'size',(b.max(0)-b.min(0)).round(1),'min',b.min(0).round(1),[(m.name[:24],int((c==i).sum())) for i,m in enumerate(o.data.materials)])

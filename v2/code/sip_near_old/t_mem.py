"""t_mem.py - what a shot keeps in memory"""
import sys,resource;sys.path.insert(0,'.');import film,bpy,collections
from lib import reset
reset();S=film.SHOTS[sys.argv[1]]();r=lambda:int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])//1024
print('RSS after build',r(),'MB');I=[(i.size[0]*i.size[1]*(4 if not i.is_float else 16)/1e6,i.name,tuple(i.size)) for i in bpy.data.images];print('images',round(sum(q[0] for q in I)),'MB',len(I));[print(' ',round(a),b,c) for a,b,c in sorted(I,reverse=True)[:14]];c=collections.Counter(q[2] for q in I);print(c.most_common(8))
M=[(len(m.loops),len(m.vertices),len(m.polygons),m.name,m.users) for m in bpy.data.meshes];print('loops',sum(q[0] for q in M)/1e6,'M');[print(' ',q) for q in sorted(M,reverse=True)[:22]]
o=[q for q in bpy.data.objects if q.instance_type=='FACES'];print('instances',sum(len(q.data.polygons) for q in o)/1e3,'k');[print('  ',q.name,len(q.data.polygons),[c.data.name+':'+str(len(c.data.polygons)) for c in q.children if c.type=='MESH']) for q in sorted(o,key=lambda q:-len(q.data.polygons))[:14]]
un=[q.name for q in bpy.data.objects if q.type=='MESH' and q.parent is None and q.location.length<.01 and q.instance_type=='NONE' and max(abs(c) for b in q.bound_box for c in b)<40];print('near origin',un)

import sys;sys.path.insert(0,'.');import film,bpy,gc,numpy as np,collections
from lib import reset
reset();S=film.SHOTS[sys.argv[1]]();gc.collect();seen=set();c=collections.Counter()
import people
P=[o for o in gc.get_objects() if isinstance(o,people.Person)];print('persons',len(P),sum(p.v.nbytes for p in P)/1e6,'MB')
def base(a):
    while isinstance(a.base,np.ndarray): a=a.base
    return a
def walk(o,name,d=0):
    if isinstance(o,np.ndarray):
        b=base(o)
        if id(b) not in seen: seen.add(id(b));c[name]+=b.nbytes
    elif isinstance(o,(list,tuple)) and d<5: [walk(q,name,d+1) for q in o]
    elif isinstance(o,dict) and d<5: [walk(q,name,d+1) for q in o.values()]
    elif hasattr(o,'__dict__') and d<5 and type(o).__module__ in('people','close','film','air','lib','bai','basin','street','litter'): walk(vars(o),name+'.'+type(o).__name__,d+1)
for m in ('basin','people','air','trees2','lib','close','bai','assets','street','litter','roof','film','ascent','landmarks','sea'):
    if m in sys.modules: [walk(v,m+':'+k) for k,v in list(vars(sys.modules[m]).items())]
for f in [S.upd,S.cam,S.look]: [walk(x.cell_contents,'closure') for x in (f.__closure__ or [])]
for k,v in c.most_common(16): print(round(v/1e6),k)

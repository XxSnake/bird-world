"""polish.py - what two pairs of strange eyes found wrong in the street, put right for every shot that stands in it"""
from lib import *
def wires(k=.62):
    """a cable is a dull black line: no sheen at grazing sun, and thinner than it was drawn"""
    m=bpy.data.materials.get('wire')
    if m:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': n.inputs['Specular IOR Level'].default_value=.02;n.inputs['Roughness'].default_value=1.
    o=bpy.data.objects.get('wires')
    if o:
        v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,4,3);c=v.mean(1,keepdims=True);o.data.vertices.foreach_set('co',(c+(v-c)*k).ravel());o.data.update()
def company(P,EX,EN,seed=9,wide=4.6):
    """nobody strolls alone down the middle of the road: who is by himself there goes over to the pavement, or falls in beside somebody going his way"""
    r=np.random.default_rng(seed);at=lambda q,t=3.:np.asarray(q.path(q.speed*t)[0] if q.path else q.at)[:2];A=np.array([at(q) for q in P]) if P else np.zeros((0,2));n_=0
    for i,q in enumerate(P):
        m=float(A[i]@EN)
        if not q.path or abs(m)>wide: continue
        d=np.linalg.norm(A-A[i],axis=1);d[i]=99
        if d.min()<1.7: continue
        m2=(1 if m>0 else -1)*r.uniform(5.3,6.9);sh=EN*(m2-m);p0=q.path;q.path=(lambda p0,sh:lambda s:(np.asarray(p0(s)[0])+np.r_[sh,np.zeros(len(p0(s)[0])-2)],p0(s)[1]))(p0,sh);A[i]+=sh;n_+=1
    print('sent to the pavement',n_,'of',len(P))

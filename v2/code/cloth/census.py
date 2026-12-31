"""census.py - counts what really stands in a finished scene, for the making-of: every object, how often it is set up (instances included), how many leaves a crown has, where trees, tiles and people stand.
Reads only. One run per shot: making/census/<shot>.json + .npz; nothing here may ever stop a render, so every step is guarded."""
import builtins,sys,os,json,re,time,numpy as np
OUT='/home/user/bird-world/v2/making/census/';LOG=[];CNT={};HMS=[];_p=builtins.print
def listen():
    """keeps what the scene says while it is built (it reports its own numbers) and counts the houses that are put up"""
    def say(*a,**k):
        try:
            LOG.append(' '.join(str(q)[:160] for q in a));L=sys._getframe(1).f_locals
            if a and str(a[0]).startswith('ward houses') and 'HM' in L: CNT['ward']=CNT.get('ward',0)+len(L['HM']);HMS.extend([float(v) for v in h] for h in L['HM'])
        except Exception: pass
        _p(*a,**k)
    builtins.print=say
    try:
        import bai,roof
        def tally(o,n):
            f=getattr(o,n)
            def g(*a,**k): CNT[n]=CNT.get(n,0)+1;return f(*a,**k)
            setattr(o,n,g)
        tally(bai.Kit,'house');tally(roof,'flat_house')
    except Exception as e: _p('census:',e)
def free():
    return int(re.search(r'MemAvailable:\s+(\d+)',open('/proc/meminfo').read()).group(1))/1e6
def count(shot):
    import bpy;t=time.time();os.makedirs(OUT,exist_ok=True)
    if os.path.exists(OUT+shot+'.try'): return
    open(OUT+shot+'.try','w').write('1');builtins.print=_p;M={};PF={}
    def polys(me):
        if me.name not in PF: PF[me.name]=(len(me.polygons),len(me.vertices))
        return PF[me.name]
    def mult(o,d=0):
        if o.name in M: return M[o.name]
        p=o.parent;m=1
        if p is not None and d<8: m=mult(p,d+1)*(polys(p.data)[0] if p.type=='MESH' and p.instance_type=='FACES' else 1)
        M[o.name]=m;return m
    R=[]
    for o in bpy.data.objects:
        if o.type=='MESH': R.append([o.name,o.data.name,*polys(o.data),mult(o),o.parent.name if o.parent else '',o.instance_type,bool(o.hide_render),[round(float(q),1) for q in o.matrix_world.translation]])
    json.dump(dict(shot=shot,objects=R,log=LOG,calls=CNT),open(OUT+shot+'.json','w'));P={}
    for o in bpy.data.objects:                                                                # where they stand
        if o.type=='MESH' and o.instance_type=='FACES' and o.parent is None and len(o.data.polygons):
            n=len(o.data.polygons);c=np.empty(n*3,'f4');o.data.polygons.foreach_get('center',c);W=np.array(o.matrix_world,'f4');P[o.name]=(c.reshape(-1,3)@W[:3,:3].T+W[:3,3]).astype('f4')
    P['_houses']=np.array(HMS,'f4').reshape(-1,4)
    for f_ in('pitched','slabs'):
        if os.path.exists(f'/home/user/bird-world/v2/geo/tex/{f_}.npy'): P['_'+f_]=np.load(f'/home/user/bird-world/v2/geo/tex/{f_}.npy').astype('f4')
    np.savez_compressed(OUT+shot+'.npz',**P);P=None;LV={}
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    for n in sorted({r[1] for r in R if re.match(r'(gn\d|ever|euc|rust|gold|cyp|pine)',r[1])}):  # leaves of a crown: islands of the leaf material that have not been shrunk to nothing
        me=bpy.data.meshes.get(n)
        if me is None or len(me.vertices)>6e6 or free()<4.5: LV[n]=None;continue
        nv,nl,nf=len(me.vertices),len(me.loops),len(me.polygons);v=np.empty(nv*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);L=np.empty(nl,'i4');me.loops.foreach_get('vertex_index',L);lt=np.empty(nf,'i4');me.polygons.foreach_get('loop_total',lt);ls=np.empty(nf,'i4');me.polygons.foreach_get('loop_start',ls);mi=np.empty(nf,'i4');me.polygons.foreach_get('material_index',mi)
        pi=np.repeat(np.arange(nf),lt);nx=np.arange(nl)+1;e=ls+lt-1;nx[e]=ls;nc,lab=connected_components(coo_matrix((np.ones(nl,'i1'),(L,L[nx])),shape=(nv,nv)),directed=False);d=np.zeros(nc,'f4')
        for j in range(3): a=np.full(nc,1e9,'f4');b=np.full(nc,-1e9,'f4');np.minimum.at(a,lab,v[:,j]);np.maximum.at(b,lab,v[:,j]);d=np.maximum(d,b-a)
        ms=[m.name if m else '' for m in me.materials];cm=np.zeros(nc,'i4');cm[lab[L]]=mi[pi];fc=np.bincount(lab[L[ls]],minlength=nc);ok=(d>.004)&(fc>0);LV[n]=dict(materials=ms,islands=[int((ok&(cm==i)).sum()) for i in range(max(1,len(ms)))],faces=[float(np.median(fc[ok&(cm==i)])) if (ok&(cm==i)).any() else 0 for i in range(max(1,len(ms)))],size=[float(np.median(d[ok&(cm==i)])) if (ok&(cm==i)).any() else 0 for i in range(max(1,len(ms)))])
        v=L=lt=ls=mi=pi=nx=lab=None
    json.dump(dict(shot=shot,objects=R,log=LOG,calls=CNT,leaves=LV),open(OUT+shot+'.json','w'));_p('frame census',shot,len(R),'objects',round(time.time()-t,1),flush=True)

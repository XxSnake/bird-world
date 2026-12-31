"""neartree.py - the trees the bird passes within a few metres: the scans themselves (Poly Haven island_tree 01-03, CC0) with their photographed bark, every twig and most of the leaves on the twigs where they grew.
Limbs the scan ends in a stump are drawn out into a tapering shoot.  python3 neartree.py -> lib/neartree.blend (near0..2, each NORM metres high)"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from lib import *
NORM=12.
def img(p,c=True): i=bpy.data.images.load(p,check_existing=True);i.colorspace_settings.name='sRGB' if c else 'Non-Color';return i
def m_wood(m,tint=(1.,1.,1.),val=1.):
    """the photographed bark, with the grain of a close-up bark scan laid under it for the last centimetres"""
    g=NT('nw_'+m);M=g.math;d=R+f'ph/model/{m}/textures/{m}_';uv=g('UVMap',_set={'uv_map':'UVMap'}).outputs[0];P=g('TexCoord').outputs['Object'];c=g('TexImage',_set={'image':img(d+'diff_2k.jpg')},Vector=uv).outputs[0];c=g('HueSaturation',Hue=.5,Saturation=.80,Value=1.15*val,Fac=1.,Color=c).outputs[0];c=g.mix(1.,c,tint,'MULTIPLY')
    t=lambda n,s:g('TexImage',_set={'image':img(R+f'ph/tex/bark_willow_02/{n}.jpg',False),'projection':'BOX','projection_blend':.3},Vector=g.scale(P,(1/.55,1/.55,1/.8))).outputs[0]
    h=g('SeparateColor',i0=t('Displacement',0)).outputs[0];c=g.mix(1.,c,g.mix(h,(.62,.62,.63),(1.30,1.28,1.24)),'MULTIPLY');nm=g('NormalMap',_set={'uv_map':'UVMap'},Strength=1.3,Color=g('TexImage',_set={'image':img(d+'nor_gl_2k.jpg',False)},Vector=uv).outputs[0]).outputs[0]
    b=g('BsdfPrincipled',Base_Color=c,Roughness=.93,Normal=g('Bump',Strength=.8,Distance=.012,Height=h,Normal=nm).outputs[0]);b.inputs['Specular IOR Level'].default_value=.22;return g.done(b)
def m_leaf(m,hue=.5,sat=.9,val=1.):
    g=NT('nl_'+m);M=g.math;r=g('ObjectInfo').outputs['Random'];uv=g('UVMap',_set={'uv_map':'UVMap'}).outputs[0];P=g('NewGeometry').outputs['Position'];c=g('TexImage',_set={'image':img(R+f'ph/model/{m}/textures/{m}_leaves_diff_1k.jpg')},Vector=uv).outputs[0];v=g('NewGeometry').outputs['Random Per Island']
    c=g('HueSaturation',Hue=M('ADD',hue-.02,M('MULTIPLY',v,.035)),Saturation=sat,Value=M('MULTIPLY',val,M('ADD',.70,M('MULTIPLY',v,.6))),Fac=1.,Color=c).outputs[0];c=g.mix(1.,c,g.mix(g.noise(P,.7,4,.6),(.74,.80,.78),(1.22,1.14,.94)),'MULTIPLY');c=g.mix(g.ramp(v,.955,.97),c,(.26,.19,.055))
    b=g('BsdfPrincipled',Base_Color=c,Roughness=.42);b.inputs['Specular IOR Level'].default_value=.5;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.55,1.6,.55),'MULTIPLY'));s=g('MixShader');s.inputs[0].default_value=.36;g.put(s.inputs[1],b);g.put(s.inputs[2],t);return g.done(s)
def m_twig(): g=NT('ntwig');n=g.noise(g('TexCoord').outputs['Object'],9.,4,.6);return g.done(g('BsdfPrincipled',Base_Color=g.mix(n,(.036,.031,.025),(.098,.084,.068)),Roughness=.9))
def arr(d):
    n=len(d.polygons);q=np.empty(n*3,'i4');d.loops.foreach_get('vertex_index',q);v=np.empty(len(d.vertices)*3,'f4');d.vertices.foreach_get('co',v);u=np.empty(n*6,'f4');d.uv_layers[0].data.foreach_get('uv',u);mi=np.empty(n,'i4');d.polygons.foreach_get('material_index',mi);return v.reshape(-1,3).astype('f8'),q.reshape(-1,3),u.reshape(-1,3,2),mi
def weld(v,F,eps=1e-4):
    k=np.round(v/eps).astype('i8');_,i,j=np.unique(k,axis=0,return_index=True,return_inverse=True);return v[i],j.reshape(-1)[F]
def rims(v,F):
    """open ends of the wood: loops of edges that belong to one face only -> centre, radius, outward direction"""
    v,F=weld(v,F);e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);s=np.sort(e,1);_,j,c=np.unique(s,axis=0,return_inverse=True,return_counts=True);b=s[c[j.ravel()]==1];nb={}
    for a,q in b: nb.setdefault(a,[]).append(q);nb.setdefault(q,[]).append(a)
    seen=set();out=[]
    for a in nb:
        if a in seen: continue
        st=[a];L=[]
        while st:
            q=st.pop()
            if q in seen: continue
            seen.add(q);L.append(q);st+=nb[q]
        p=v[L];c=p.mean(0);rad=np.linalg.norm(p-c,axis=1).mean()
        if len(L)<5: continue
        _,_,vt=np.linalg.svd(p-c);n=vt[2];w=v[np.linalg.norm(v-c,axis=1)<max(.35,rad*4)].mean(0)-c;n=-n if n@w>0 else n;out.append((c,rad,n,len(L)))
    return out
def tube(P,Rr,k=9):
    P=np.asarray(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);a=np.arange(k)*2*np.pi/k;u=np.cross(T[0],[.3,.2,1.]);u/=np.linalg.norm(u);V=[]
    for p,t,r_ in zip(P,T,Rr): u=u-t*(u@t);u/=np.linalg.norm(u);w=np.cross(t,u);V.append(p+r_*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    V=np.concatenate(V);i=np.arange(len(P)*k).reshape(-1,k);A=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);return V,np.concatenate([A[:,[0,1,2]],A[:,[0,2,3]]])
def make(name,m,keep,leaf,twig=1.,seed=3,tint=(1,1,1),val=1.,down=0.,lv_=(.5,.9,1.)):
    r=np.random.default_rng(seed);d=ph_model(m)[0].data;v,F,U,mi=arr(d);nm=[x.name for x in d.materials];K=lambda f:np.isin(mi,[i for i,q in enumerate(nm) if f(q)]);lv=K(lambda q:'leaves' in q);br=K(lambda q:'branches' in q);wd=~lv&~br;top=np.percentile(v[F[lv][:,0]][:,2],99.8);k=NORM/top;v=v*k
    p=v[F];n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);nz=np.abs(n[:,2])/np.linalg.norm(n,axis=1).clip(1e-12);cz=p[:,:,2].mean(1);wd&=~((cz<.07*NORM)&(nz>.62))&(cz>.004*NORM)                              # the ground the scanner took along with the tree
    Fw=F[wd];uw=np.unique(Fw);E=[q for q in rims(v[uw],np.searchsorted(uw,Fw)) if q[0][2]>.16*NORM and q[1]>.012];print(name,'rims',[(np.round(q[0],1).tolist(),round(q[1],3)) for q in sorted(E,key=lambda q:-q[1])[:14]],flush=True)
    V,FF,UU,MI=[],[],[],[];nv=0
    def put(v_,f_,u_,i_):
        nonlocal nv;V.append(v_);FF.append(f_+nv);UU.append(u_);MI.append(np.full(len(f_),i_));nv+=len(v_)
    put(v[uw],np.searchsorted(uw,Fw),U[wd],0)
    def comp(F_):
        from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc;u,j=np.unique(F_,return_inverse=True);j=j.reshape(-1,3);N=len(u);A=coo_matrix((np.ones(len(j)*2),(np.r_[j[:,0],j[:,1]],np.r_[j[:,1],j[:,2]])),(N,N));c,l=cc(A,False);return c,l[j[:,0]],j,u
    c,l,j,u=comp(F[br]);cnt=np.bincount(l,minlength=c);ok=(r.random(c)<twig)|(cnt>=np.sort(cnt)[-max(1,c//4)]);s=ok[l];ub=np.unique(j[s]);print('twigs',c,'tris',int(s.sum()),flush=True);put(v[u[ub]],np.searchsorted(ub,j[s]),np.zeros((int(s.sum()),3,2),'f4'),2)
    c,l,j,u=comp(F[lv]);s=(r.random(c)<keep)[l];ub=np.unique(j[s]);q=v[u[ub]];lj=np.zeros(len(u),'i4');lj[j.ravel()]=np.repeat(l,3);lc=np.stack([np.bincount(lj,v[u][:,i],c) for i in range(3)],1)/np.bincount(lj,minlength=c)[:,None];q=lc[lj[ub]]+(q-lc[lj[ub]])*leaf;print('leaves',c,'tris',int(s.sum()),'length',float(np.median(np.linalg.norm(v[u]-lc[lj],axis=1))*2),flush=True);put(q,np.searchsorted(ub,j[s]),U[lv][s],1)
    tips=lc
    for c0,rad,n_,_ in E:                                                                     # drawn out: a limb never ends as thick as a wrist
        if rad<.035: continue
        n_=n_/np.linalg.norm(n_)
        for b in range(1 if rad<.06 else 3):
            L=(9 if b==0 else 6)*rad**.75*r.uniform(2.2,3.2);m_=10;t_=np.linspace(0,1,m_)[:,None];w=n_+(0 if b==0 else 1)*r.normal(0,.55,3)+[0,0,.35];w/=np.linalg.norm(w);wig=np.cumsum(r.normal(0,.05,(m_,3)),0)*L*.30;P=c0-n_*rad*.8+(n_*(1-t_)+w*t_)*t_*L+wig*t_;a_,f_=tube(P,(rad*(1.02 if b==0 else .62)*(1-t_[:,0])**.8+.006));put(a_,f_,np.zeros((len(f_),3,2),'f4'),2)
            i=np.argmin(np.linalg.norm(lc-c0,axis=1));i=np.argsort(np.linalg.norm(lc-lc[i],axis=1))[:int(130+900*rad)]                         # its own leaves, moved out along with it
            sel=np.isin(l,i);uu=np.unique(j[sel]);ce=lc[lj[uu]];at=P[r.integers(3,m_,c)[lj[uu]]]+r.normal(0,.16+.10*L,(c,3))[lj[uu]];put(at+(v[u][uu]-ce)*leaf,np.searchsorted(uu,j[sel]),U[lv][sel],1)
    fm=np.concatenate(MI);o=mesh(name,np.concatenate(V)-np.array([0,0,down]),np.concatenate(FF),[m_wood(m,tint,val),m_leaf(m,*lv_),bpy.data.materials.get('ntwig') or m_twig()],uv=np.concatenate(UU),fmat=fm);o.data.polygons.foreach_set('use_smooth',fm!=1);print(name,'tris',len(fm),'top',float(np.concatenate(V)[:,2].max()),flush=True);return o
def build():
    reset();K=[make('near0','island_tree_01',.62,1.0,.60,3,(.92,.95,1.),.86,.55,(.522,.82,.74)),make('near1','island_tree_02',.80,.88,.62,4,(.90,.93,1.),.80,.38,(.530,.80,.70))]
    bpy.data.libraries.write(R+'lib/neartree.blend',set(K),compress=False)
if __name__=='__main__': build()

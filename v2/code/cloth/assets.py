"""assets.py - prepares the plant library once: scanned skeletons, bare winter trees, ginkgos with real fan leaves on short spurs, evergreen firs / cypress."""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from lib import *
def vget(o): v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);return v.reshape(-1,3)
def drop(o,words):
    """remove every face whose material name contains one of the words"""
    import bmesh
    bad=[i for i,m in enumerate(o.data.materials) if any(w in m.name for w in words)];bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in bad],context='FACES');bm.to_mesh(o.data);bm.free();return o
def m_leaf(name='ginkgo_leaf',tint=(1,1,1)):
    g=NT(name);c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];uv=g('TexCoord').outputs['UV'];s=g('SeparateXYZ',Vector=uv);u,v=s.outputs[0],s.outputs[1]   # u angle across the fan, v radius
    vein=g.math('ABSOLUTE',g.math('SINE',g.math('MULTIPLY',u,46.)));p=g('NewGeometry').outputs['Position'];n=g.noise(p,60.,3)
    c=g.mix(1.,c,g.mix(vein,(.86,.84,.80),(1.04,1.03,1.0)),'MULTIPLY');edge=g.math('MULTIPLY',g.ramp(v,.80,1.02),g.ramp(n,.45,.7));c=g.mix(g.math('MULTIPLY',edge,.75),c,(.25,.13,.045));c=g.mix(1.,c,tint,'MULTIPLY')
    d=g('BsdfPrincipled',Base_Color=c,Roughness=.52,Normal=g.bump(vein,.0006));d.inputs['Specular IOR Level'].default_value=.35;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.10,.97,.44),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=.46;g.put(m.inputs[1],d);g.put(m.inputs[2],t);return g.done(m)
def fan(P,X,Y,Z,size,col,rng,seg=5,stalk=.72):
    """fan leaves: base P, X across, Y outward, Z normal; notch in the middle, wavy rim, cupped blade, thin stalk"""
    n=len(P);a=np.linspace(-1,1,seg+1)[None]*rng.uniform(.95,1.35,(n,1));r=size[:,None]*(1+.10*np.sin(a*3.1+rng.random((n,1))*6)+rng.normal(0,.03,(n,seg+1)));mid=np.exp(-(a/.16)**2);r=r*(1-mid*rng.uniform(.05,.55,(n,1)));cup=rng.uniform(-.14,.30,(n,1));fold=rng.uniform(.0,.24,(n,1))
    q=lambda rr,aa,z:P[:,None]+X[:,None]*(rr*np.sin(aa))[...,None]+Y[:,None]*(rr*np.cos(aa))[...,None]+Z[:,None]*z[...,None]
    st=size[:,None]*stalk;base=q(st*.0+st,np.zeros((n,1)),0*st);rim=q(r+st,a*1.02,cup*r*.26+fold*np.abs(np.sin(a))*r*.42+rng.normal(0,.04,(n,seg+1))*r);inn=q(r*.52+st,a*1.0,cup*r*.07+fold*np.abs(np.sin(a))*r*.20)
    stem=[P-X*.0007,P+X*.0007,base[:,0]+X*.0007];V=np.concatenate([base,inn,rim,np.stack(stem,1),base],1);k=V.shape[1];I=[];U=[]
    for i in range(seg): I+=[(0,1+i,2+i,2+i)];I+=[(1+i,seg+2+i,seg+3+i,2+i)]
    I=np.array([[a_ if a_!=d_ else a_,b_,c_,d_] for a_,b_,c_,d_ in I]);tri=[];ti=[]
    ang=np.concatenate([[0],np.linspace(-1,1,seg+1),np.linspace(-1,1,seg+1)]);rad=np.concatenate([[0],np.full(seg+1,.52),np.ones(seg+1)])
    T=[];
    for i in range(seg): T+=[(0,1+i,2+i),(1+i,seg+2+i,seg+3+i),(1+i,seg+3+i,2+i)]
    s0=2*seg+3;T=np.array(T);F=(T[None]+np.arange(n)[:,None,None]*k).reshape(-1,3);uv=np.stack([ang,rad],1)[T];uv=np.broadcast_to(uv,(n,)+uv.shape).reshape(-1,3,2)
    S=(np.array([[s0,s0+1,s0+2]])[None]+np.arange(n)[:,None,None]*k).reshape(-1,3);C=np.repeat(col,len(T),0);return V.reshape(-1,3),np.concatenate([F,S]),np.concatenate([uv,np.zeros((n,3,2))]),np.concatenate([C,col*.8])
def palette(n,rng,green=.12,brown=.05):
    a=np.array([.60,.415,.070]);b=np.array([.66,.50,.13]);g=np.array([.36,.38,.075]);d=np.array([.36,.20,.065]);t=rng.random((n,1));c=a*(1-t)+b*t;w=rng.random(n);c=np.where((w<green)[:,None],c*.45+g*.55,c);c=np.where((w>1-brown)[:,None],d*rng.uniform(.6,1.2,(n,1)),c);return c*rng.normal(1,.09,(n,1)).clip(.7,1.3)
def onb(d,rng):
    d=d/np.linalg.norm(d,axis=1,keepdims=True).clip(1e-6);r=rng.normal(size=d.shape);x=np.cross(d,r);x/=np.linalg.norm(x,axis=1,keepdims=True).clip(1e-6);return x,d,np.cross(x,d)
def ginkgo(skel,name,leaves,seed,mirror=1,bald=.25,green=.12):
    """skel: bare tree object already in metres; hang tufts of leaves on its thin twigs, with thin and bare patches"""
    rng=np.random.default_rng(seed);v=vget(skel);mi=np.empty(len(skel.data.polygons),'i4');skel.data.polygons.foreach_get('material_index',mi);li=np.empty(len(skel.data.loops),'i4');skel.data.loops.foreach_get('vertex_index',li);k=len(li)//len(mi);tw=[i for i,m in enumerate(skel.data.materials) if 'branch' in m.name];vi=np.unique(li.reshape(-1,k)[np.isin(mi,tw)])
    ctr=v.mean(0);ns=leaves//4;vx=np.floor(v[vi]/.035).astype('i8');_,fi=np.unique(vx[:,0]*73856093^vx[:,1]*19349663^vx[:,2]*83492791,return_index=True);c=v[vi[fi]];c=c[rng.permutation(len(c))];rep=int(math.ceil(ns*2./len(c)));c=np.concatenate([c+rng.normal(0,.02*(i>0),c.shape) for i in range(rep)])   # spurs spaced evenly along the twigs, whatever the mesh density
    dens=.5+.5*np.sin(c[:,0]*1.1+seed)*np.cos(c[:,1]*1.3+2*seed)*np.sin(c[:,2]*.9+seed*.7);kp=rng.random(len(c))>bald*1.6*(1-dens)*(.6+.8*(c[:,2]-v[:,2].min())/np.ptp(v[:,2]));c=c[kp][:ns];m=rng.integers(2,6,len(c));P=np.repeat(c,m,0)+rng.normal(0,.016,(m.sum(),3));out=c-ctr*np.array([1,1,.6]);out/=np.linalg.norm(out,axis=1,keepdims=True)
    D=np.repeat(out*.30+rng.normal(0,.45,c.shape),m,0)+rng.normal(0,.42,P.shape)+np.array([0,0,-.62]);X,Y,Z=onb(D,rng);sz=rng.normal(.0355,.007,len(P)).clip(.018,.052);V,F,UV,C=fan(P,X,Y,Z,sz,palette(len(P),rng,green),rng,seg=4);o=mesh(name+'_lv',V,F,bpy.data.materials.get('ginkgo_leaf') or m_leaf(),uv=UV,col=C);print(name,'leaves',len(P),'spur sites',len(fi));return o
if __name__=='__main__':
    import time;t=time.time();reset();keep=[]
    j=drop(ph_model('jacaranda_tree')[0],['leaves']);v0=vget(j)
    def var(nm,sx,sy,sz,rot):
        o=j.copy();o.data=j.data.copy();o.name=nm;bpy.context.scene.collection.objects.link(o);c,s=math.cos(rot),math.sin(rot);v=v0.copy();h=v[:,2]/19.5;x,y=v[:,0]*sx,v[:,1]*sy;v=np.stack([x*c-y*s,x*s+y*c,v[:,2]*sz],1)
        if sx*sy<0: o.data.flip_normals()
        o.data.vertices.foreach_set('co',v.astype('f4').ravel());o.data.update();return o
    m_=j.modifiers.new('d','DECIMATE');m_.ratio=.42;bpy.context.view_layer.objects.active=j;bpy.ops.object.modifier_apply(modifier='d');v0=vget(j);print('skeleton',len(j.data.polygons))
    S=[var('skel0',.44,.50,.66,0),var('skel1',-.40,.47,.60,1.9)];keep+=S
    for i,(s,n,b,g) in enumerate([(S[0],190000,.22,.10),(S[1],165000,.32,.16)]): keep.append(ginkgo(s,f'ginkgo{i}',n,i+3,bald=b,green=g))
    b=drop(ph_model('tree_small_02')[0],['leaves']);b.name='bare0';keep.append(b)
    f=[o for o in ph_model('fir_tree_01') if '_c_' in o.name][0];f.name='fir0';keep.append(f)
    for o in keep: print(o.name,len(o.data.polygons))
    bpy.data.libraries.write(R+'lib/plants.blend',set(keep),compress=False);print('saved',time.time()-t)

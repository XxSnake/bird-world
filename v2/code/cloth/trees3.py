"""trees3.py - middle-distance trees rebuilt from scanned ones (Poly Haven island_tree 01-03, tree_small_02; CC0): every leaf cluster keeps its measured place and tilt,
real limbs, gaps and dead tips stay, colour changes inside a crown.  Writes lib/trees3.blend with the same names trees2 uses, so every grove picks them up."""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from lib import *
from trees2 import m_bark
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
def vget(o): v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);return v.reshape(-1,3).astype('f8')
def m_crown(name,trans=.34,rough=.52):
    """leaf colour = per-spray colour x a slow drift through the crown x a turn of hue from tree to tree"""
    g=NT(name);c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];r=g('ObjectInfo').outputs['Random'];p=g('NewGeometry').outputs['Position'];M=g.math;f=lambda k:M('FRACT',M('MULTIPLY',r,k))
    c=g('HueSaturation',Hue=M('ADD',.468,M('MULTIPLY',f(1.),.05)),Saturation=M('ADD',.62,M('MULTIPLY',f(7.7),.45)),Value=M('ADD',.62,M('MULTIPLY',f(3.3),.75)),Fac=1.,Color=c).outputs[0]
    c=g.mix(1.,c,g.mix(g.noise(p,.45,5,.6),(.66,.74,.70),(1.36,1.24,1.02)),'MULTIPLY')
    b=g('BsdfPrincipled',Base_Color=c,Roughness=rough);b.inputs['Specular IOR Level'].default_value=.45;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.3,1.35,.55),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=trans;g.put(m.inputs[1],b);g.put(m.inputs[2],t);return g.done(m)
def split(o):
    """scan -> leaves as (centre, long axis, normal, size, tint) and wood as raw triangles"""
    d=o.data;v=vget(o);n=len(d.polygons);mi=np.empty(n,'i4');d.polygons.foreach_get('material_index',mi);lt=np.empty(n,'i4');d.polygons.foreach_get('loop_total',lt);assert lt.max()==3;li=np.empty(len(d.loops),'i4');d.loops.foreach_get('vertex_index',li);T=li.reshape(-1,3)
    nm=[m.name for m in d.materials];lf=T[np.isin(mi,[i for i,q in enumerate(nm) if 'leaves' in q])];wd=T[np.isin(mi,[i for i,q in enumerate(nm) if 'leaves' not in q and 'branches' not in q])];tw=T[np.isin(mi,[i for i,q in enumerate(nm) if 'branches' in q])]
    def comps(F): u,k=np.unique(F,return_inverse=True);k=k.reshape(-1,3);m=len(u);A=coo_matrix((np.ones(len(k)*2),(np.r_[k[:,0],k[:,1]],np.r_[k[:,1],k[:,2]])),(m,m));nc,l=connected_components(A,False);return u,l,nc
    u,l,nc=comps(lf);p=v[u];cnt=np.bincount(l,minlength=nc)[:,None];c=np.stack([np.bincount(l,p[:,i],nc) for i in range(3)],1)/cnt;q=p-c[l];S=np.zeros((nc,3,3))
    for i in range(3):
        for j in range(3): S[:,i,j]=np.bincount(l,q[:,i]*q[:,j],nc)
    w,E=np.linalg.eigh(S/cnt[...,None]);return dict(c=c,long=E[:,:,2],nor=E[:,:,0],size=np.sqrt(w[:,2].clip(0))*3.4,wood=(v,wd),twig=(v,tw,comps(tw)),n=nc)
def make(name,S,H,sx,sy,seed,base,mats,keep=52000,alt=None,part=.0,bare=.0,grow=1.):
    """one species variant: stretch the skeleton, thin the leaves, enlarge what is left to keep the crown closed"""
    r=np.random.default_rng(seed);c=S['c'];top=np.percentile(c[:,2],99.8);k=H/top;s=np.array([k*sx,k*sy,k]);a=r.random()*6.28;R_=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]);f=lambda p:(p*s)@R_.T
    P=f(c);n0=len(P);thin=.5+.5*np.sin(P[:,0]*1.3+seed)*np.sin(P[:,1]*1.1+2*seed)*np.sin(P[:,2]*.9);w=1-bare*(thin<.32)-.8*bare*(P[:,2]>H*.86);w=w.clip(.03);keep=int(min(keep,n0*(1-.35*bare)));i=r.choice(n0,keep,replace=False,p=w/w.sum());P=P[i];n=len(P);L=S['long'][i]@R_.T;N=S['nor'][i]@R_.T;N*=np.where(N[:,2:]<0,-1,1);sz=S['size'][i]*k*grow*math.sqrt(max(1,n0/n))**.8;sz=np.clip(sz,.04,.34)*r.uniform(.75,1.25,n)
    m2=max(1,int(round(95000/n)));P=np.repeat(P,m2,0);L=np.repeat(L,m2,0)+r.normal(0,.45,(n*m2,3));L/=np.linalg.norm(L,axis=1,keepdims=True);N=np.repeat(N,m2,0)+r.normal(0,.30,(n*m2,3));N-=L*(N*L).sum(1,keepdims=True);N/=np.linalg.norm(N,axis=1,keepdims=True);sz=np.repeat(sz,m2);P=P+r.normal(0,.42,P.shape)*sz[:,None];sz=sz*(.72 if m2==2 else .60 if m2>2 else 1.);n=len(P)
    X=np.cross(L,N);s_=sz[:,None];w_=s_*.62;d=s_*r.uniform(-.05,.28,(n,1));a_=P-L*s_*.5;b_=P+L*s_*.5-N*d*.6;m_=P-L*s_*.05;V=np.stack([a_,m_-X*w_*.5-N*d,b_,m_+X*w_*.5-N*d],1).reshape(-1,3);q=np.arange(n)[:,None]*4;F=np.concatenate([q+[0,2,1],q+[0,3,2]])
    C=np.array(base)*(.60+.85*r.random((n,1)))*r.normal(1,.10,(n,3)).clip(.7,1.3)
    if alt is not None: g_=.5+.5*np.sin(P[:,0]*.9+3*seed)*np.cos(P[:,1]*.8+seed)+.35*(P[:,2]/H-.5)+r.normal(0,.22,n);C=np.where((g_<part)[:,None],np.array(alt)*(.6+.8*r.random((n,1))),C)
    C=np.where(r.random((n,1))<.045,np.array([.15,.115,.05]),C);v,wd=S['wood'];q_=v[wd];nn_=np.cross(q_[:,1]-q_[:,0],q_[:,2]-q_[:,0]);nn_=np.abs(nn_[:,2])/np.linalg.norm(nn_,axis=1).clip(1e-9);cz_=q_[:,:,2].mean(1);wd=wd[~((cz_<.07*top)&(nn_>.62))&(cz_>.004*top)];u=np.unique(wd);M_=np.zeros(len(v),'i4');M_[u]=np.arange(len(u));Vw,Fw=f(v[u]),M_[wd]
    v,tw,(ut,lt,nt)=S['twig'];cs=np.bincount(lt,minlength=nt);ok=np.zeros(nt,bool);big=np.argsort(-cs)[:max(1,nt//5)];ok[big]=True;Mv=np.zeros(len(v),'i4');Mv[ut]=np.arange(len(ut));ft=Mv[tw];ft=ft[ok[lt[ft[:,0]]]];
    if len(ft)>70000: sel=np.unique(lt[ft[:,0]]);r.shuffle(sel);cc=np.bincount(lt[ft[:,0]],minlength=nt);take=sel[np.cumsum(cc[sel])<70000];kk=np.zeros(nt,bool);kk[take]=True;ft=ft[kk[lt[ft[:,0]]]]
    uu=np.unique(ft);Mu=np.zeros(len(ut),'i4');Mu[uu]=np.arange(len(uu));Vt=f(v[ut[uu]]);Ft=Mu[ft];nv,nw=len(V),len(Vw);FF=np.concatenate([F,Fw+nv,Ft+nv+nw]);o=mesh(name,np.concatenate([V,Vw,Vt]),FF,mats,col=np.concatenate([np.tile(C,(2,1)),np.full((len(Fw)+len(Ft),3),.1)]),fmat=np.r_[np.zeros(len(F)),np.ones(len(Fw)+len(Ft))]);print(name,'leaves',n,'of',n0,'tris',len(FF),'size',np.median(sz).round(3),flush=True);return o
def build():
    reset();E=[m_crown('ever3'),m_bark()];A=[m_crown('fall3',.44,.6),E[1]];Q=[]
    for m in('island_tree_01','island_tree_02','island_tree_03','tree_small_02'):
        o=ph_model(m)[0];Q.append(split(o));print(m,'clusters',Q[-1]['n'],flush=True)
    G=(.050,.076,.024);D=(.034,.056,.020);Y=(.40,.295,.060);O=(.070,.092,.045);K=[]
    for a in [('ever0',Q[0],12,1.,1.05,1,G),('ever1',Q[1],15,1.15,1.0,2,D),('ever2',Q[2],9.5,1.1,.95,3,(.064,.086,.025)),('ever3',Q[3],13,.95,.9,4,(.054,.072,.030)),('ever4',Q[0],16,.92,1.15,5,(.043,.064,.024)),('ever5',Q[2],13,.95,1.1,6,D)]: K.append(make(*a,E,bare=.45,alt=(.105,.115,.030),part=.16))
    K.append(make('euc0',Q[1],24,.52,.50,7,O,E,bare=.6,keep=46000,alt=(.12,.10,.05),part=.1));K.append(make('euc1',Q[0],21,.50,.55,8,O,E,bare=.7,keep=42000,alt=(.12,.10,.05),part=.12))
    K.append(make('gold0',Q[1],13,.95,1.,9,Y,A,alt=(.17,.19,.045),part=.36,bare=.6));K.append(make('gold1',Q[3],14,.8,.85,10,(.33,.25,.060),A,alt=(.11,.13,.040),part=.45,bare=.7));K.append(make('rust0',Q[2],11,1.,1.,11,(.150,.098,.045),A,alt=(.085,.095,.032),part=.42,bare=.7))
    bpy.data.libraries.write(R+'lib/trees3.blend',set(K),compress=False)
if __name__=='__main__': build()

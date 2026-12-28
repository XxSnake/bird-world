"""scanpine.py - Poly Haven pine_tree_01 (CC0) read straight from its file, so that its seventeen million triangles never have to be in memory: wood as scanned, every needle pair drawn as one thin blade.
python3 scanpine.py -> lib/scanpine.npz;  scanpine.get(mats) -> mesh, H metres high, standing at the origin"""
import json,numpy as np,sys
R='/home/user/bird-world/v2/'
def build(m='pine_tree_01',k=1,most=24):
    d=json.load(open(R+f'ph/model/{m}/{m}.gltf'));B=np.memmap(R+f'ph/model/{m}/{m}.bin',dtype='u1',mode='r')
    def acc(i): a=d['accessors'][i];b=d['bufferViews'][a['bufferView']];t={5126:'f4',5125:'u4',5123:'u2'}[a['componentType']];n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']];o=b.get('byteOffset',0)+a.get('byteOffset',0);return np.frombuffer(B[o:o+a['count']*n*np.dtype(t).itemsize],t).reshape(-1,n)
    up=lambda v:np.stack([v[:,0],-v[:,2],v[:,1]],1);W,FW=[],[];nv=0
    for p in d['meshes'][k]['primitives']:
        I=acc(p['indices']).reshape(-1,3).astype('i8');V=up(acc(p['attributes']['POSITION']))
        if 'twig' not in d['materials'][p['material']]['name']: W.append(V);FW.append(I+nv);nv+=len(V);continue
        mx=np.maximum.accumulate(I.max(1));s=np.where(np.r_[True,I.min(1)[1:]>mx[:-1]])[0];L=np.diff(np.r_[s,len(I)]);big=L>most;keep=np.repeat(big,L);t=I[keep];u,j=np.unique(t,return_inverse=True);W.append(V[u]);FW.append(j.reshape(-1,3)+nv);nv+=len(u)
        ok=~big&(L>=6);t=I[np.repeat(ok,L)];n=int(ok.sum());g=np.repeat(np.arange(n),L[ok]*3);P=V[t.ravel()];c=np.stack([np.bincount(g,P[:,i],n) for i in range(3)],1)/np.bincount(g)[:,None]
        def far(q): e=((P-q[g])**2).sum(1);o=np.lexsort((-e,g));f=np.r_[0,np.where(np.diff(g[o]))[0]+1];return P[o][f]
        a=far(c);b=far(a);print(p['material'],'needles',n,'length',np.percentile(np.linalg.norm(a-b,axis=1),[5,50,95]).round(3),'twigs',int(big.sum()))
    W=np.concatenate(W);FW=np.concatenate(FW);z0=W[:,2].min();b0=W[W[:,2]<z0+.3][:,:2].mean(0);o=np.r_[b0,z0+.08]
    np.savez_compressed(R+'lib/scanpine.npz',W=(W-o).astype('f4'),F=FW.astype('i4'),a=(a-o).astype('f4'),b=(b-o).astype('f4'));print('wood',len(FW))
def get(mats,H=None,width=.0030,seed=2,base=(.036,.056,.024),name='spine',other=False):
    from lib import mesh
    q=np.load(R+'lib/scanpine.npz');r=np.random.default_rng(seed);W,F,a,b=q['W'],q['F'],q['a'],q['b'];T_=(lambda p:p) if not other else (lambda p:np.stack([-p[:,0]*1.22+.07*p[:,2]**1.35+.35*np.sin(p[:,2]*.55),p[:,1]*.92-.25*np.sin(p[:,2]*.4+1.),p[:,2]*(1+.05*np.sin(p[:,0]*.9))],1).astype('f4'));W,a,b=T_(W),T_(a),T_(b);F=F[:,::-1] if other else F;k=(H or W[:,2].max())/W[:,2].max();n=len(a);d=b-a;l=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;w=np.cross(d/l,r.normal(size=(n,3)));w/=np.linalg.norm(w,axis=1,keepdims=True)+1e-9;w*=width*.5*r.uniform(.7,1.3,(n,1))
    V=np.stack([a-w*.5,a+w*.5,b+w,b-w],1).reshape(-1,3);i=np.arange(n)[:,None]*4;Fn=np.concatenate([i+[0,1,2],i+[0,2,3]],1).reshape(-1,3);C=np.array(base)*r.uniform(.6,1.45,(n,1))*r.normal(1,.08,(n,3)).clip(.8,1.2);C[r.random(n)<.05]=(.115,.075,.032)
    o=mesh(name,np.concatenate([V,W])*k,np.concatenate([Fn,F+len(V)]),mats,col=np.concatenate([np.repeat(C,2,0),np.full((len(F),3),.1)]),fmat=np.r_[np.zeros(len(Fn)),np.ones(len(F))]);print(name,'needles',n,'tris',len(Fn)+len(F));return o
if __name__=='__main__': build()

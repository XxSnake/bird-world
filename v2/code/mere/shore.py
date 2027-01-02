"""shore.py - the far edge of the pond as water leaves it: no cut stone, but a low bank of mud that runs in and out, dark where it is wet, with stones, dead leaves and a path worn along the top"""
import film as f
from film import *
def wob(s,k): return .55+.42*np.sin(s*.37+k)+.30*np.sin(s*.93+2.1*k+1.)+.17*np.sin(s*2.3+k*3.)+.07*np.sin(s*6.1+k)
def lips(P,lv,skip=None):
    """a strip along west, south and north: from the lawn half a metre behind the line down under the surface, its outer rim wandering up to a metre and a half into the water"""
    x0,y0,x1,y1=P;r=np.random.default_rng(91);V=[];F=[];C=[];nb=0;S=[]
    g=NT('mud');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];p=g('NewGeometry').outputs['Position'];n=g.noise(p,7.,5,.7);n2=g.noise(p,45.,4,.7);z=g.sep(p)[2] if hasattr(g,'sep') else None
    m=g.done(g('BsdfPrincipled',Base_Color=g.mix(1.,c,g.mix(n,(.55,.55,.55),(1.35,1.30,1.22)),'MULTIPLY'),Roughness=.62,Normal=g.bump(n2,.03)))
    for k,(o,d,nrm,L) in enumerate((((x0,y0),(0,1),(1,0),y1-y0),((x0,y0),(1,0),(0,1),x1-x0-26.),((x0,y1),(1,0),(0,-1),x1-x0-26.))):
        s=np.arange(-.8,L+.8,.16);t=np.linspace(0,1,16);w=np.maximum(wob(s,k*2.3),.10);a=-.95+t[None]*(w[:,None]+.95);u=np.repeat(s[:,None],16,1);h=lv+np.where(a<-.3,.035,.035-.075*((a+.3)/(w[:,None]+.3)).clip(0,1)**.8)+r.normal(0,.008,a.shape)*(a<w[:,None]-.25)+.02*np.sin(u*1.9+a*3.)*(t[None]<.8)
        q=np.stack([o[0]+d[0]*u+nrm[0]*a,o[1]+d[1]*u+nrm[1]*a,h],-1);i=np.arange(a.size).reshape(a.shape)+nb;fc=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);fc=fc if k!=1 else fc[:,::-1]
        wet=np.clip((a+.25)/(w[:,None]+.1),0,1);gr=(np.sin(u*1.1+k)+np.sin(u*.43+2)+r.normal(0,.6,a.shape)>.2)[...,None]*1.;dry=np.array([.115,.090,.052])*(1-gr)+np.array([.075,.080,.032])*gr;col=dry*(1-wet[...,None])+np.array([.028,.022,.014])*wet[...,None];V.append(q.reshape(-1,3));C.append(col.reshape(-1,3));F.append(fc);nb+=a.size
        m_=int(L*2.2);ss=r.uniform(0,L,m_);ok=np.sin(ss*.8+k)+r.normal(0,.5,m_)>.1;ss=ss[ok];aa=np.maximum(wob(ss,k*2.3),.1)*r.uniform(.3,1.15,len(ss));S.append(np.stack([o[0]+d[0]*ss+nrm[0]*aa,o[1]+d[1]*ss+nrm[1]*aa,np.full(len(ss),lv-.02)],1))
    V,F,C=np.concatenate(V),np.concatenate(F),np.concatenate(C);mesh('mudlip',V,F,m,col=C[F],smooth=True);stones(np.concatenate(S),r);return wob
def stones(P,r):
    from lib import instances
    g=NT('pebble');p=g('NewGeometry').outputs['Position'];n=g.noise(p,30.,5,.7);m=g.done(g('BsdfPrincipled',Base_Color=g.mix(1.,g.mix(n,(.10,.095,.085),(.30,.285,.26)),g.mix(g('ObjectInfo').outputs['Random'],(.5,.5,.48),(1.1,1.05,1.)),'MULTIPLY'),Roughness=.6))
    import bmesh
    for j in range(3):
        b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=3,radius=1.);v=np.array([q.co[:] for q in b.verts]);F=np.array([[q.index for q in t.verts] for t in b.faces]);b.free();k=r.normal(size=(4,3));v=v*(1+.16*np.sin(v@k.T*1.9+j).sum(1,keepdims=True)*.5)*np.array([1.,.72,.50]);o=mesh(f'pebble{j}',v,F,m,smooth=True);q=np.arange(len(P))%3==j;instances(o,P[q],r.random(q.sum())*6.28,r.lognormal(-2.45,.55,q.sum()).clip(.03,.30),f'peb{j}',tilt=.2,rng=r)
def fallen(at,z,n=5200,seed=5):
    """the leaves each ginkgo has let go of, thick under the crown and thinning out to the water"""
    r=np.random.default_rng(seed);V=[];C=[]
    for q in at:
        R=np.abs(r.normal(0,4.2,n));a=r.random(n)*6.283;V.append(np.stack([q[0]+R*np.cos(a),q[1]+R*np.sin(a)],1))
    c=np.concatenate(V);m=len(c);h=z(c[:,0],c[:,1])+r.uniform(.01,.05,m);t=r.random(m)*6.283;s=r.uniform(.024,.040,m);d=np.stack([np.cos(t),np.sin(t)],1)*s[:,None];e=np.stack([-d[:,1],d[:,0]],1);u=r.normal(0,.35,(m,2))*s[:,None];P=np.stack([np.c_[c-d,h-u[:,0]],np.c_[c+e,h+u[:,1]],np.c_[c+d,h+u[:,0]],np.c_[c-e,h-u[:,1]]],1).reshape(-1,3);col=np.array([[.50,.36,.05],[.42,.27,.045],[.30,.18,.05],[.52,.42,.09]])[r.choice(4,m)]*r.uniform(.7,1.1,(m,1))
    g=NT('fallen');k=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];mesh('fallen',P,np.arange(4*m).reshape(m,4),g.done(g('BsdfPrincipled',Base_Color=k,Roughness=.7)),col=np.repeat(col[:,None],4,1))

"""npine.py - a Yunnan pine that may stand close to the lens: leaning trunk, whorls of boughs with upturned ends, side twigs, short shoots, and on every shoot a brush of long thin needles. Lopsided, with gaps"""
import sys
from lib import *
def _u(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def tubes(P,r0,r1,k=5):
    """many tubes at once: P (m,n,3) centre lines, radii (m,) at both ends"""
    m,n=P.shape[:2];T=_u(np.gradient(P,axis=1));a=np.where(np.abs(T[...,2:])>.9,[1.,0,0],[0,0,1.]);X=_u(np.cross(T,a));Y=np.cross(T,X);t=np.linspace(0,1,n)[None,:];rad=(r0[:,None]*(1-t)**.8+r1[:,None]*(1-(1-t)**.8))[...,None,None];e=np.arange(k)*2*np.pi/k;V=(P[:,:,None]+rad*(X[:,:,None]*np.cos(e)[None,None,:,None]+Y[:,:,None]*np.sin(e)[None,None,:,None])).reshape(-1,3)
    b=(np.arange(m)[:,None,None]*n*k+np.arange(n-1)[None,:,None]*k);j=np.arange(k)[None,None,:];q=(j+1)%k;Q=np.stack([b+j,b+q,b+q+k,b+j+k],-1).reshape(-1,4);return V,np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]])
def make(name,H=15.,R=4.3,seed=1,mats=None,needles=52,base=(.034,.055,.022)):
    r=np.random.default_rng(seed);a0=r.random()*6.28;ph=r.random(4)*6.28
    axis=lambda z:np.stack([.026*H*np.sin(z/H*4.3+ph[0])+.035*np.maximum(z/H,0)**1.5*H*math.cos(a0+1.),.026*H*np.sin(z/H*3.6+ph[1])+.035*np.maximum(z/H,0)**1.5*H*math.sin(a0+1.),z],-1)
    zt=np.linspace(-.4,H*.975,22);VV,FF=[],[];nv=0
    def add(V,F):
        nonlocal nv
        VV.append(V);FF.append(F+nv);nv+=len(V)
    add(*tubes(axis(zt)[None],np.array([.0108*H]),np.array([.0016*H]),9))
    B=[];z=H*r.uniform(.24,.30)
    while z<H*.965:
        h=(z/H-.27)/.70;h=min(max(h,0.),1.);n=int(r.integers(2,6)) if h<.9 else 4;s=r.random()*6.28
        for i in range(n):
            if r.random()<.12: continue
            a=s+i*6.283/n+r.normal(0,.28);L=R*(.62+.50*math.sin(math.pi*h**.75))*(1-.80*h**3.2)*r.uniform(.42,1.12)*(1+.30*math.cos(a-a0)*(1-h));B.append((z+r.normal(0,.06),a,max(L,.35),math.radians(-6+44*h**1.4+r.normal(0,8)),r.uniform(.10,.42)))
        z+=H*r.uniform(.017,.040)*(1.25-.5*h)
    B=np.array(B);m=len(B);nb=9;t=np.linspace(0,1,nb);O=axis(B[:,0]);L=B[:,2];el=B[:,3][:,None]+B[:,4][:,None]*1.7*(t[None]-.35);az=B[:,1][:,None]+np.cumsum(r.normal(0,.055,(m,nb)),1);st=np.stack([np.cos(az)*np.cos(el),np.sin(az)*np.cos(el),np.sin(el)],-1)*(L/(nb-1))[:,None,None];P=O[:,None]+np.concatenate([np.zeros((m,1,3)),np.cumsum(st[:,:-1],1)],1);add(*tubes(P,.0075*L+.006,.0018*L+.003,5))
    # side twigs, left and right in turn, shorter towards the end
    A,D,LT=[],[],[]
    for i in range(m):
        k=max(4,int(L[i]*6.6));u=np.sort(r.uniform(.26,1.,k));f=u*(nb-1);j=np.minimum(f.astype(int),nb-2);w=(f-j)[:,None];p=P[i][j]*(1-w)+P[i][j+1]*w;d=_u(P[i][j+1]-P[i][j]);sd=_u(np.cross(d,[0,0,1.]))*np.where(np.arange(k)%2,1,-1)[:,None];an=np.radians(r.uniform(28,68,k))[:,None];q=_u(d*np.cos(an)+sd*np.sin(an)+np.array([0,0,1.])*r.uniform(-.10,.42,(k,1)));A.append(p);D.append(q);LT.append((.36*L[i]*(1.04-u)+.22)*r.uniform(.55,1.2,k))
        A.append(P[i][-2:-1]);D.append(_u(P[i][-1:]-P[i][-2:-1]));LT.append(np.array([L[i]/(nb-1)*1.05]))
    A,D,LT=np.concatenate(A),np.concatenate(D),np.concatenate(LT);k=len(A);tt=np.linspace(0,1,5);Q=A[:,None]+D[:,None]*(LT[:,None,None]*tt[None,:,None])+np.array([0,0,1.])*(LT[:,None,None]*(.16*tt**2)[None,:,None])+np.cumsum(np.concatenate([np.zeros((k,1,3)),r.normal(0,.018,(k,4,3))],1),1)*LT[:,None,None];add(*tubes(Q,.0042*LT+.0028,np.full(k,.0022),4))
    # shoots along the twigs
    c=np.maximum(2,(LT/.105).astype(int));I=np.repeat(np.arange(k),c);n=len(I);u=r.uniform(.22,1.,n)**.8;first=np.r_[0,np.cumsum(c)[:-1]];u[first]=1.;f=u*4;j=np.minimum(f.astype(int),3);w=(f-j)[:,None];p=Q[I,j]*(1-w)+Q[I,j+1]*w;d=_u(Q[I,j+1]-Q[I,j]);g=r.normal(size=(n,3));g=_u(g-d*(g*d).sum(1,keepdims=True));an=np.radians(np.where(u>=1.,0,r.uniform(25,62,n)))[:,None];sd=_u(d*np.cos(an)+g*np.sin(an)+np.array([0,0,1.])*r.uniform(.05,.45,(n,1)));sl=r.uniform(.10,.24,n);add(*tubes(np.stack([p,p+sd*sl[:,None]],1),np.full(n,.0026),np.full(n,.0018),3));nw=sum(len(q) for q in FF)
    # needles: long, a little limp, standing off the shoot in a brush; the older ones further back are gone
    M=needles;S=np.repeat(np.arange(n),M);N=len(S);v=r.uniform(.12,1.02,N);b=p[S]+sd[S]*(sl[S]*v)[:,None];g=r.normal(size=(N,3));g=_u(g-sd[S]*(g*sd[S]).sum(1,keepdims=True));an=np.radians(np.clip(r.normal(46,13,N)*(1.25-.62*v),6,88))[:,None];dn=_u(sd[S]*np.cos(an)+g*np.sin(an));ln=np.repeat(r.uniform(.115,.20,n),M)*r.uniform(.72,1.12,N);e=b+dn*ln[:,None]-np.array([0,0,1.])*(ln*r.uniform(.02,.22,N))[:,None];mid=(b+e)/2+dn*0+np.array([0,0,1.])*(ln*.045)[:,None];wd=_u(np.cross(dn,r.normal(size=(N,3))))*r.uniform(.0016,.0030,N)[:,None]
    Vn=np.stack([b-wd*.6,b+wd*.6,mid+wd,mid-wd,e],1).reshape(-1,3);i=np.arange(N)[:,None]*5;Fn=np.concatenate([i+[0,1,2],i+[0,2,3],i+[3,2,4]],1).reshape(-1,3);tint=np.repeat(r.uniform(.70,1.30,n),M)*r.uniform(.8,1.2,N);C=np.array(base)*tint[:,None]*np.repeat(r.normal(1,.07,(n,3)).clip(.8,1.2),M,0);old=np.repeat(r.random(n)<.05,M);C[old]=np.array([.115,.070,.030])*tint[old][:,None]
    Vw,Fw=np.concatenate(VV),np.concatenate(FF);o=mesh(name,np.concatenate([Vn,Vw]),np.concatenate([Fn,Fw+len(Vn)]),mats,col=np.concatenate([np.repeat(C,3,0),np.full((len(Fw),3),.1)]),fmat=np.r_[np.zeros(len(Fn)),np.ones(len(Fw))]);print(name,'boughs',m,'twigs',k,'shoots',n,'needles',N,'tris',len(Fn)+len(Fw),flush=True);return o
def swap(old,new):
    """every place of a library tree gets the new one instead"""
    n=0
    for o in bpy.data.objects:
        if o.type=='MESH' and o.data.name.split('.')[0]==old: o.data=new;n+=1
    print('swap',old,n);return n
if __name__=='__main__':
    import trees2
    reset();E=[trees2.m_spray('evergreen'),trees2.m_bark()];o=make('np0',15.,4.3,int(sys.argv[2]) if len(sys.argv)>2 else 1,E);q=make('np1',12.,3.9,7,E);q.location=(11,3,0)
    sky('table_mountain_2_puresky',121.5);import math as mt;d=np.array([math.sin(math.radians(100)),math.cos(math.radians(100))]);c=camera((5.5-d[0]*26,1-d[1]*26,5.),(5.5,1,7.5),38);output(sys.argv[1],1000,760,24);bpy.ops.render.render(write_still=True)

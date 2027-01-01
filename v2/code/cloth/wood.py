"""wood.py - limbs for the trees the lens comes close to. The library ginkgo's limbs are nine-sided tubes; here every one is laid anew: bark that has split as the wood grew, a collar where a limb leaves its parent,
scars of lopped twigs, lumps, a slight bend at every old node. Twigs and leaves stay where they were"""
import numpy as np,math
from lib import *
def vn(p,seed=0):
    """smooth value noise 0..1 at points (n,3)"""
    i=np.floor(p).astype('i8');f=p-i;f=f*f*(3-2*f);o=np.zeros(len(p))
    def h(x,y,z): q=(x*374761393+y*668265263+z*2147483647+seed*1274126177)&0xffffffff;q=((q^(q>>13))*1274126177)&0xffffffff;return ((q^(q>>16))&0xffff)/65535.
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): o+=h(i[:,0]+a,i[:,1]+b,i[:,2]+c)*(f[:,0] if a else 1-f[:,0])*(f[:,1] if b else 1-f[:,1])*(f[:,2] if c else 1-f[:,2])
    return o
def fb(p,seed,o=3): return sum(vn(p*2**i,seed+i)*.5**i for i in range(o))/sum(.5**i for i in range(o))
def rough(d,seed=5,fine=1.):
    from scipy.interpolate import PchipInterpolator as PI
    q=np.empty(len(d.loops),'i4');d.loops.foreach_get('vertex_index',q);F=np.empty(len(d.polygons),'i4');d.polygons.foreach_get('loop_total',F);assert (F==4).all();F=q.reshape(-1,4);v=np.empty(len(d.vertices)*3,'f4');d.vertices.foreach_get('co',v);v=v.reshape(-1,3).astype('f8');w=F[:,3]-F[:,0];n9=F[w==9].max()+1;R9=v[:n9].reshape(-1,9,3);c=R9.mean(1);rr=np.linalg.norm(R9-c[:,None],axis=2).mean(1)
    a0=np.unique(F[w==9][:,0]//9);cut=np.where(np.diff(a0)>1)[0];st=np.r_[a0[0],a0[cut+1]];en=np.r_[a0[cut]+1,a0[-1]+1];T=[(c[i:j+1],rr[i:j+1]) for i,j in zip(st,en)];r=np.random.default_rng(seed);V,G,H=[],[],[];nv=0
    for k_,(P,Q) in enumerate(T):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];R0=Q[min(1,len(Q)-1)];ds=(.010 if R0>.05 else .015)/fine;n=max(8,int(s[-1]/ds));x=np.linspace(0,s[-1],n);p=PI(s,P)(x);R=PI(s,Q)(x);k=int(np.clip(2*math.pi*R0/.0068*fine,14,112))
        if k_:                                                                               # the collar: wood heaped up where the limb leaves its parent
            dd=[(np.linalg.norm(A-P[0],axis=1).min(),j) for j,(A,_) in enumerate(T) if j!=k_];j=min(dd)[1];A,B=T[j];m=int(np.linalg.norm(A-P[0],axis=1).argmin());t0=A[min(m+1,len(A)-1)]-A[max(m-1,0)];t1=P[1]-P[0];si=np.linalg.norm(np.cross(t0,t1))/(np.linalg.norm(t0)*np.linalg.norm(t1)+1e-9);e=B[m]*1.02/max(si,.35);Rb=float(np.interp(e,x,R));R=R*(1+.62*np.exp(-np.maximum(x-e,0)/(1.25*Rb)));R=np.minimum(R,B[m]*.97+np.maximum(x-e,0)*.5)
        t=np.gradient(p,axis=0);t/=np.linalg.norm(t,axis=1,keepdims=True);X=np.cross(t,[.3,.2,1.]);X/=np.linalg.norm(X,axis=1,keepdims=True).clip(1e-6);Y=np.cross(t,X)
        nd=np.cumsum(r.uniform(.10,.30,int(s[-1]/.1)+2));kk=np.stack([np.interp(x,nd,r.normal(0,1,len(nd))) for _ in(0,1)],1)*np.minimum(R,.05)[:,None]*.16;p=p+X*kk[:,:1]+Y*kk[:,1:]
        a=np.arange(k)*2*math.pi/k;ca,sa=np.cos(a),np.sin(a);RR=np.repeat(R,k);ss=np.repeat(x,k);aa=np.tile(a,n);q=np.stack([np.tile(ca,n)*RR,np.tile(sa,n)*RR,ss],1)+np.array([0,0,k_*7.3]);g=np.clip(RR/.11,.16,1.15)                      # thin limbs are still smooth, the stem has split
        wp=(np.stack([fb(q*np.array([9,9,4.]),seed+30+i,2) for i in(0,1)],1)-.5)*.030*g[:,None];u=q.copy();u[:,:2]+=wp;wd=.021*np.sqrt(g)[:,None];f1=np.abs(vn(u/np.c_[wd,wd,wd*11.],seed+1)-.5)*2;f2=np.abs(vn(u/np.c_[wd,wd,wd*9]*2.1,seed+2)-.5)*2;f1=np.clip(f1/.27,0,1);f2=np.clip(f2/.5,0,1);f1=f1*f1*(3-2*f1);h=f1*(.72+.28*f2);pl=fb(q*np.array([60,60,38.]),seed+4,2)
        lump=fb(q/np.c_[RR*1.6,RR*1.6,RR*4.5],seed+5,2)-.5;dr=.0095*g*(h-.75)+.0028*g*(pl-.5)+.20*lump*RR;kn=np.zeros(len(q))
        for _ in range(int(r.poisson(1.1*s[-1]*(R0>.018)))):                                 # a twig was lopped here once: a lip of healed wood round a dark eye
            s0=r.uniform(.12,.9)*s[-1];a_=r.uniform(0,2*math.pi);z=float(np.interp(s0,x,R));sz=max(.010,z*r.uniform(.28,.55));dd_=np.hypot((ss-s0)/1.25,(np.abs((aa-a_+math.pi)%(2*math.pi)-math.pi))*RR)/sz;b=np.exp(-dd_**2)*.9;eye=np.exp(-(dd_/.42)**2);dr+=sz*(.52*b-.42*eye);kn=np.maximum(kn,eye)
        h=np.clip(h*(1-.85*kn),0,1);rad=(RR+dr)[:,None];vv=np.repeat(p,k,0)+(np.repeat(X,k,0)*np.tile(ca,n)[:,None]+np.repeat(Y,k,0)*np.tile(sa,n)[:,None])*rad;i=nv+np.arange(n*k).reshape(-1,k);V.append(vv);G.append(np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4));H.append(np.stack([h,np.clip(g/1.15,0,1),kn],1));nv+=n*k
    f=F[w!=9];V.append(v[n9:]);G.append(f-n9+nv);H.append(np.tile([.55,.10,0.],(len(v)-n9,1)));V,G,H=[np.concatenate(z) for z in(V,G,H)];o=mesh('wood',V,G,m_split(),col=H[G],smooth=True);me=o.data;bpy.data.objects.remove(o);print('wood',len(T),'limbs',len(V),'points');return me
def m_split():
    """grey-brown bark: pale plates, dark splits, lichen on the weather side, a little green towards the foot"""
    g=NT('split');M=g.math;P=g('NewGeometry').outputs['Position'];O=g('TexCoord').outputs['Object'];N=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs;s=g('SeparateColor',i0=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]).outputs;h,gr,kn=s[0],s[1],s[2]
    n=g.noise(O,38.,6,.66);l=g.noise(O,1.9,6,.68);c=g.mix(g.ramp(M('ADD',h,M('MULTIPLY',M('SUBTRACT',n,.5),.55)),.05,.95),(.066,.057,.046),(.182,.164,.139));c=g.mix(g.ramp(h,.55,1.,0.,.5),c,g.mix(n,(.15,.13,.105),(.29,.268,.235)));young=g.mix(n,(.105,.084,.060),(.185,.155,.118));c=g.mix(M('SUBTRACT',1.,g.ramp(gr,.10,.34)),c,young)
    c=g.mix(1.,c,g.mix(g.ramp(l,.33,.67),(.68,.68,.70),(1.20,1.16,1.10)),'MULTIPLY');li=M('MULTIPLY',g.ramp(g.noise(O,7.5,6,.72),.57,.62),g.ramp(g.noise(O,.9,3,.5),.45,.60));c=g.mix(M('MULTIPLY',li,.72),c,g.mix(n,(.24,.255,.20),(.40,.41,.345)));zz=g('SeparateXYZ',Vector=O).outputs[2];c=g.mix(M('MULTIPLY',g.ramp(M('ADD',zz,M('MULTIPLY',l,1.4)),2.4,.9),.45),c,g.mix(n,(.040,.046,.020),(.105,.115,.050)));c=g.mix(M('MULTIPLY',kn,.85),c,(.020,.016,.013))
    i=bpy.data.images.load(R+'ph/tex/bark_willow_02/Displacement.jpg',check_existing=True);i.colorspace_settings.name='Non-Color';t=g('SeparateColor',i0=g('TexImage',_set={'image':i,'projection':'BOX','projection_blend':.35},Vector=g.scale(O,(1/.6,1/.6,1/.9))).outputs[0]).outputs[0]
    b=g('BsdfPrincipled',Base_Color=c,Roughness=.90,Normal=g.bump(M('ADD',M('MULTIPLY',t,.0045),M('MULTIPLY',n,.0035)),1.,.9));b.inputs['Specular IOR Level'].default_value=.25;return g.done(b)

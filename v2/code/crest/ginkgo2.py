"""ginkgo2.py - ginkgos grown by their own habit: a leading stem, long straight ascending limbs, twigs along them, and leaves on short spurs all the way down every twig (never in terminal tufts)
writes lib/ginkgo.blend: gk0..2 (wood), gk0_lv..2 (leaves)"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from lib import *
import assets
def unit(v): return v/np.linalg.norm(v)
def limb(r,p,d,L,r0,up=.10,wob=.05,step=.22,taper=.85):
    """one shoot: nearly straight, bending slowly toward the light, small kinks at old nodes"""
    n=max(3,int(L/step)+1);P=[np.array(p,float)];d=unit(np.array(d,float))
    for i in range(n-1): d=unit(d+np.array([0,0,up*step])+r.normal(0,wob,3)*(1 if r.random()<.35 else .35));P.append(P[-1]+d*L/(n-1))
    P=np.array(P);t=np.linspace(0,1,n);return P,r0*(1-taper*t)
def around(d,ang,az):
    a=unit(np.cross(d,[.31,.17,1.]));b=np.cross(d,a);return unit(d*math.cos(ang)+(a*math.cos(az)+b*math.sin(az))*math.sin(ang))
def tubes(S,k):
    """many shoots -> one vertex block"""
    V,F=[],[];nv=0
    for P,R in S:
        T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);X=np.cross(T,[.3,.2,1.]);X/=np.linalg.norm(X,axis=1,keepdims=True).clip(1e-6);Y=np.cross(T,X);a=np.arange(k)*2*np.pi/k;v=(P[:,None]+(X[:,None]*np.cos(a)[None,:,None]+Y[:,None]*np.sin(a)[None,:,None])*R[:,None,None]).reshape(-1,3);i=nv+np.arange(len(v)).reshape(-1,k);V.append(v);F.append(np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4));nv+=len(v)
    return np.concatenate(V),np.concatenate(F)
def bark():
    g=NT('gk_bark');p=g('NewGeometry').outputs['Position'];M=g.math;q=g('SeparateXYZ',Vector=g('TexCoord').outputs['Object']);o=g('TexCoord').outputs['Object'];f=g.noise(g.scale(o,(9.,9.,1.5)),1.,7,.68,.5);n=g.noise(p,.8,6,.6);l=g.noise(p,3.1,7,.66);c=g.mix(g.ramp(f,.32,.62),(.030,.024,.019),(.150,.130,.108));c=g.mix(g.ramp(l,.56,.68,0,.65),c,(.215,.215,.185));c=g.mix(1.,c,g.mix(n,(.7,.7,.7),(1.2,1.17,1.12)),'MULTIPLY');return g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.92,Normal=g.bump(f,.05)))
def grow(name,H,seed,lean=.03,green=.05,bald=.20,clear=2.5,spread=.40,shape='cone',lop=.0,gaps=0,fork=0.,size=.0255):
    """shape: outline of the crown; lop: how much farther it reaches to one side; gaps: windows a storm or a saw has left; fork: height share where the leader splits"""
    f_=dict(cone=lambda q:(1-q)**.62,oval=lambda q:(.42+.95*math.sin(math.pi*min(1,.08+.86*q))**.8)*(1-q)**.18*.86,vase=lambda q:(.55+.75*q)*(1-q**4)**.6*.92,rag=lambda q:(1-q)**.45*(.72+.38*math.sin(9*q+1.3)))[shape]
    r=np.random.default_rng(seed);stem,Rs=limb(r,(0,0,-.3),(r.normal(0,lean),r.normal(0,lean),1),H*.97+.3,.150*H/10,up=.35,wob=.035,step=.35,taper=.93);big,mid,fine=[],[],[];big.append((stem,Rs*np.interp(stem[:,2],[-.3,.35,1.2],[1.75,1.18,1.])))
    hz=stem[:,2];ga=r.random()*6.28;h=clear;A=[];la=r.random()*6.28;gp=[(r.random()*6.28,r.uniform(.15,.8),r.uniform(.5,1.0),r.uniform(.10,.22)) for _ in range(gaps)]
    if fork:                                                                                 # second leader, as on trees cut back when they were moved to the street
        j=int(len(stem)*fork);d_=unit(stem[j+1]-stem[j]);az_=r.random()*6.28;b=limb(r,stem[j],around(d_,math.radians(r.uniform(14,22)),az_),(H-hz[j])*r.uniform(.80,.98),Rs[j]*.80,up=.30,wob=.05,step=.3);big.append(b);A.append((b[0],b[1],H*.30,1))
    while h<H*.95:
        q=(h-clear)/(H-clear);p=np.array([np.interp(h,hz,stem[:,i]) for i in range(3)]);el=math.radians(np.interp(q,[0,.4,1],[28,47,66])+r.normal(0,8));ga+=2.4+r.normal(0,.45);L=H*spread*f_(q)*r.uniform(.50,1.22)*(1+lop*math.cos(ga-la))+.35;d=(math.cos(ga)*math.cos(el),math.sin(ga)*math.cos(el),math.sin(el));r0=min(float(np.interp(h,hz,Rs))*.62,.012+.0155*L);cut=any(abs((ga-a_+math.pi)%6.283-math.pi)<w_ and abs(q-q_)<e_ for a_,q_,w_,e_ in gp)
        if cut: L*=r.uniform(.08,.35)
        b=limb(r,p,d,L,r0,up=.16,wob=.085,step=.24);big.append(b);A.append((b[0],b[1],L,1));h+=(.13+.09*r.random())*(1.15-.50*q)*H/10
        for _ in range(int(L>1.3)*(1+(L>2.4)+(L>3.4 and r.random()<.6))): j=int(len(b[0])*r.uniform(.22,.45));t=unit(b[0][j+1]-b[0][j]);c=limb(r,b[0][j],around(t,math.radians(r.uniform(24,38)),r.random()*6.28),L*(1-j/len(b[0]))*r.uniform(.7,1.),b[1][j]*.72,up=.20,wob=.07,step=.24);big.append(c);A.append((c[0],c[1],L*.6,1))
    SP=[]                                                                                    # spur sites: point, shoot direction
    def spurs(P,a0,gap):
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];x=np.arange(a0*s[-1]+r.random()*gap,s[-1]+.001,gap);x=x+r.normal(0,gap*.22,len(x));x=x.clip(0,s[-1]);p=np.stack([np.interp(x,s,P[:,i]) for i in range(3)],1);t=np.gradient(P,axis=0);d=np.stack([np.interp(x,s,t[:,i]) for i in range(3)],1);SP.append(np.c_[p,d/np.linalg.norm(d,axis=1,keepdims=True)])
    for P,R,L,_ in A:
        s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];spurs(P,.34,.036);x=s[-1]*.16+r.random()*.1;az=r.random()*6.28
        while x<s[-1]*.97:
            p=np.array([np.interp(x,s,P[:,i]) for i in range(3)]);j=min(np.searchsorted(s,x),len(P)-1);t=unit(P[j]-P[j-1]);az+=2.4+r.normal(0,.5);l=(.24+.40*(s[-1]-x)**.80)*r.uniform(.45,1.2);b=limb(r,p,around(t,math.radians(r.uniform(34,62)),az),l,.0035+.0050*l,up=.12,wob=.10,step=.14);mid.append(b);dead=r.random()<bald*.55
            if not dead: spurs(b[0],.10,.028)
            y=.10+r.random()*.10;sb=np.r_[0,np.cumsum(np.linalg.norm(np.diff(b[0],axis=0),axis=1))];z=r.random()*6.28
            while y<sb[-1]*.95:
                p2=np.array([np.interp(y,sb,b[0][:,i]) for i in range(3)]);z+=2.4+r.normal(0,.6);l2=(.10+.36*(sb[-1]-y))*r.uniform(.5,1.4);j2=min(np.searchsorted(sb,y),len(sb)-1);c=limb(r,p2,around(unit(b[0][j2]-b[0][j2-1]),math.radians(r.uniform(35,70)),z),l2,.0030,up=.05,wob=.12,step=.12);fine.append(c)
                if not dead and r.random()>bald*.5: spurs(c[0],.12,.028)
                y+=r.uniform(.075,.17)
            x+=r.uniform(.085,.185)
    S=np.concatenate(SP);wind=.5+.5*np.sin(S[:,0]*.9+seed)*np.cos(S[:,1]*1.1+2*seed)*np.sin(S[:,2]*.7+seed);keep=r.random(len(S))>bald*(1.5-1.3*wind)*(.45+.75*(S[:,2]/H).clip(0,1));S=S[keep];m=r.choice([1,2,3,4,5,6],len(S),p=[.20,.26,.24,.16,.09,.05]);P=np.repeat(S[:,:3],m,0);d=np.repeat(S[:,3:],m,0);o=r.normal(size=P.shape);o-=d*(o*d).sum(1,keepdims=True);o/=np.linalg.norm(o,axis=1,keepdims=True).clip(1e-6)
    D=o*.85+d*.18+r.normal(0,.22,P.shape)+np.array([0,0,-.70]);X,Y,Z=assets.onb(D,r);X=X*1.;n=len(P);sz=(r.normal(size,size*.24,n)*np.repeat(r.uniform(.72,1.22,len(S)),m)).clip(.010,.046);a=np.array([.74,.490,.062]);b=np.array([.79,.585,.145]);g=np.array([.42,.46,.09]);br=np.array([.33,.18,.060]);t=r.random((n,1));C=a*(1-t)+b*t
    sp=np.repeat(r.random(len(S)),m);u=(.5+.5*np.sin(P[:,0]*.7+3*seed)*np.sin(P[:,2]*.6+seed)+.25*r.normal(size=n));C=np.where(((u<.22+green)&(sp<.55+green*3))[:,None],C*.42+g*.58,C);C=np.where((sp>.965)[:,None],br*r.uniform(.6,1.3,(n,1)),C);C=C*np.repeat(r.normal(1,.12,len(S)),m)[:,None]*r.normal(1,.10,(n,1)).clip(.7,1.3)
    V,F,UV,C=assets.fan(P,X,Y,Z,sz,C,r,seg=3,stalk=r.uniform(.8,2.1,(n,1)));lv=mesh(name+'_lv',V,F,bpy.data.materials.get('ginkgo_leaf') or leaf(),uv=UV,col=C)
    v0,f0=tubes(big,9);v1,f1=tubes(mid,4);v2,f2=tubes(fine,3);n0,n1=len(v0),len(v0)+len(v1);w=mesh(name,np.concatenate([v0,v1,v2]),np.concatenate([f0,f1+n0,f2+n1]),bpy.data.materials.get('gk_bark') or bark(),smooth=True);print(name,'limbs',len(big),'twigs',len(mid),len(fine),'spurs',len(S),'leaves',n,'faces',len(F),len(f0)+len(f1)+len(f2),flush=True);return w,lv
def leaf():
    """thin blade: veins, browning rim, rust specks; every tree turns at its own pace"""
    g=NT('ginkgo_leaf');M=g.math;c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];uv=g('TexCoord').outputs['UV'];s=g('SeparateXYZ',Vector=uv);u,v=s.outputs[0],s.outputs[1];r=g('ObjectInfo').outputs['Random'];p=g('NewGeometry').outputs['Position'];f=lambda k:M('FRACT',M('MULTIPLY',r,k))
    c=g('HueSaturation',Hue=M('ADD',.488,M('MULTIPLY',f(1.),.034)),Saturation=M('ADD',.80,M('MULTIPLY',f(7.7),.22)),Value=M('ADD',.80,M('MULTIPLY',f(3.3),.38)),Fac=1.,Color=c).outputs[0]
    vein=M('ABSOLUTE',M('SINE',M('MULTIPLY',u,46.)));n=g.noise(p,60.,3);c=g.mix(1.,c,g.mix(vein,(.84,.82,.77),(1.04,1.03,1.0)),'MULTIPLY');edge=M('MULTIPLY',g.ramp(v,.78,1.02),g.ramp(n,.42,.7));c=g.mix(M('MULTIPLY',edge,.8),c,(.22,.11,.038));sp=g.ramp(g.noise(p,210.,3,.6),.66,.72);c=g.mix(M('MULTIPLY',sp,.7),c,(.16,.075,.03))
    d=g('BsdfPrincipled',Base_Color=c,Roughness=.60,Normal=g.bump(vein,.0006));d.inputs['Specular IOR Level'].default_value=.22;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.12,1.06,.50),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=.56;g.put(m.inputs[1],d);g.put(m.inputs[2],t);return g.done(m)
if __name__=='__main__':
    import time;t=time.time();reset();Q=[]
    for a,k in((('gn0',11.5,3,.03,.02,.26,2.5,.33),dict(shape='oval',lop=.22,gaps=2)),(('gn1',10.2,8,.05,.10,.38,2.4,.36),dict(shape='vase',lop=.15,gaps=2,fork=.38)),(('gn2',12.6,21,.03,.00,.22,2.7,.30),dict(shape='cone',lop=.18,gaps=3)),(('gn3',9.6,34,.07,.04,.62,2.3,.38),dict(shape='rag',lop=.38,gaps=3,fork=.5)),(('gn4',11.8,55,.05,.16,.30,2.6,.31),dict(shape='rag',lop=.30,gaps=4,fork=.30))): Q+=grow(*a,**k)
    bpy.data.libraries.write(R+'lib/ginkgo5.blend',set(Q),compress=False);print('saved',round(time.time()-t,1),os.path.getsize(R+'lib/ginkgo5.blend')//2**20,'MB')

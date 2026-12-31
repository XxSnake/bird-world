"""close.py - the intimate shots: waking among backlit ginkgo leaves; a dyer's yard full of indigo cloth; skimming the tiled roofs"""
from street import *
ROUND=0.;FINE=False;CURL=None;TINT=(.20,.03);VEIN=1.;AGE=1.;SWAY=1.
vn=lambda c:tuple(1-(1-q)*VEIN if q<1 else q for q in c)
def leaf_hi(n,rng,size,na=19,nr=7):
    """high-detail fans in leaf space: petiole along +y from the origin; returns (n,k,3) points, faces, uv"""
    if FINE and na==19: na,nr=37,12
    a=np.linspace(-1,1,na);v=np.linspace(0,1,nr)**.85;A,V=np.meshgrid(a,v);A,V=A.ravel(),V.ravel();ha=rng.uniform(.82,1.2,(n,1));ph=rng.random((n,4))*6.28;f=1+.045*np.sin(A*7+ph[:,:1])+.03*np.sin(A*17+ph[:,1:2])+.05*np.sin(A*2.2+ph[:,2:3])+(.022*np.sin(A*29+3*ph[:,1:2])*np.sin(A*5+ph[:,3:4])+.016*np.sin(A*47+2*ph[:,2:3]) if FINE else 0.);no=np.exp(-(A/rng.uniform(.03,.11,(n,1)))**2)*rng.uniform(0,.5,(n,1));f=f-no-.10*np.abs(A)**3-ROUND*np.abs(A)**5;rr=V*f;an=A*ha*((.55+.45*V) if not FINE else (.30+.70*V**.8))
    L=size[:,None];x=rr*np.sin(an);y=rr*np.cos(an)+.75;cup=rng.uniform(-.35,.45,(n,1));bend=rng.uniform(-.25,.5,(n,1));z=cup*x*x-bend*(rr**2)*.6+.035*V**3*np.sin(A*9+ph[:,3:4])*rng.uniform(.4,1.8,(n,1))+.05*np.sin(A*3+ph[:,:1])*V*V
    P=np.stack([x,y,z],-1)*L[...,None];i=np.arange(na*nr).reshape(nr,na);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);uv=np.stack([A,V],1)
    # petiole: a thin square tube bowing from the spur to the blade
    t=np.linspace(0,1,6);w=.018;st=np.zeros((n,24,3));bw=rng.uniform(-.12,.12,(n,1))
    for j,(dx,dz) in enumerate([(w,0),(0,w),(-w,0),(0,-w)]): st[:,j::4,0]=dx*(1-.3*t)+bw*4*t*(1-t);st[:,j::4,1]=t*.79;st[:,j::4,2]=dz*(1-.3*t)
    k=na*nr;q=np.arange(24).reshape(6,4)+k;F2=np.stack([q[:-1],np.roll(q[:-1],-1,1),np.roll(q[1:],-1,1),q[1:]],-1).reshape(-1,4);return np.concatenate([P,st*L[...,None]],1),np.concatenate([F,F2]),np.concatenate([uv,np.zeros((24,2))])
def m_leafhi():
    g=NT('leafhi');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];s=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);u,v=s.outputs[0],s.outputs[1];p=g('NewGeometry').outputs['Position'];M=g.math;w=g.noise(g('CombineXYZ',X=M('MULTIPLY',u,3.),Y=M('MULTIPLY',v,2.)),4.,3)
    ve=M('POWER',M('ABSOLUTE',M('SINE',M('ADD',M('MULTIPLY',u,62.),M('MULTIPLY',w,2.2)))),.55);sp=g.noise(p,85.,4,.62);lg=g.noise(p,26.,4,.6);c=g.mix(1.,c,g.mix(g.ramp(lg,.32,.68),(.80,.80,.72),(1.10,1.06,1.05)),'MULTIPLY');c=g.mix(M('MULTIPLY',g.ramp(u,.0,.0),0.),c,c)
    c1=g.mix(1.,c,g.mix(ve,vn((.80,.80,.62)),(1.03,1.02,1.)),'MULTIPLY');ir=g('NewGeometry').outputs['Random Per Island'];f=lambda k:M('FRACT',M('MULTIPLY',ir,k));ill=M('POWER',f(13.7),1.6/AGE);old=M('POWER',f(5.3),2./AGE)
    # every leaf ages on its own: green lingering along the inner veins, scorched rim, rust specks, a few insect holes and a torn margin
    c1=g.mix(M('MULTIPLY',M('MULTIPLY',g.ramp(v,.72,.05),g.ramp(f(9.1),.52-.30*(AGE-1),.95)),M('ADD',.35,M('MULTIPLY',ve,.45))),c1,(.30,.40,.06));lo=M('SUBTRACT',.93,M('MULTIPLY',ill,.30));rim=M('MULTIPLY',g.ramp(M('ADD',v,M('MULTIPLY',M('SUBTRACT',lg,.5),.34)),lo,M('ADD',lo,.10)),M('ADD',.35,M('MULTIPLY',ill,.65)));spk=g.ramp(sp,M('SUBTRACT',.715,M('MULTIPLY',ill,.105)),M('SUBTRACT',.745,M('MULTIPLY',ill,.10)));c1=g.mix(M('MULTIPLY',M('MAXIMUM',rim,spk),.88),c1,g.mix(lg,(.13,.055,.020),(.30,.155,.050)));c1=g.mix(M('MULTIPLY',old,.55),c1,g.mix(1.,c1,(.86,.62,.42),'MULTIPLY'))
    vo=g('TexVoronoi',Vector=p,Scale=75.);hole=M('MULTIPLY',M('LESS_THAN',M('ADD',vo.outputs['Distance'],M('MULTIPLY',M('SUBTRACT',sp,.5),.25)),.20),M('LESS_THAN',M('ADD',g('SeparateColor',i0=vo.outputs['Color']).outputs[0],M('SUBTRACT',1.,ill)),.36));tear=M('GREATER_THAN',M('ADD',v,M('MULTIPLY',M('SUBTRACT',g.noise(p,140.,3,.6),.5),.42)),M('SUBTRACT',1.19,M('MULTIPLY',ill,.16)));cut=M('MAXIMUM',hole,tear)
    d=g('BsdfPrincipled',Base_Color=c1,Roughness=.46,Normal=g.bump(M('ADD',M('MULTIPLY',ve,.25),M('MULTIPLY',lg,.8)),.0012));d.inputs['Specular IOR Level'].default_value=.4
    t=g('BsdfTranslucent',Color=g.mix(1.,g.mix(ve,g.mix(1.,c1,vn((.62,.60,.50)),'MULTIPLY'),c1),(1.25,1.02,.45),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=.55;g.put(m.inputs[1],d);g.put(m.inputs[2],t);z=g('MixShader');g.put(z.inputs[0],cut);g.put(z.inputs[1],m);g.put(z.inputs[2],g('BsdfTransparent'));return g.done(z)
def tube(P,r,k=9):
    """bark tube along points with radii"""
    P=np.asarray(P,float);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);X=np.cross(T,[.3,.2,1.]);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(T,X);a=np.arange(k)*2*np.pi/k;V=(P[:,None]+(X[:,None]*np.cos(a)[None,:,None]+Y[:,None]*np.sin(a)[None,:,None])*np.asarray(r)[:,None,None]).reshape(-1,3);i=np.arange(len(P)*k).reshape(-1,k);return V,np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)
class Hero:
    """a few real-size ginkgo shoots with knobbly spurs, 4-6 fans per spur; every leaf trembles about its stalk"""
    def __init__(s,shoots,seed=3,name='hero'):
        r=np.random.default_rng(seed);V,F=[],[];nv=0;B,D=[],[]
        for a,b,rad,dens in shoots:
            a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a);n=max(24,int(L/.012));t=np.linspace(0,1,n);w=np.cumsum(np.cumsum(r.normal(0,1,(n,3)),0),0);w-=t[:,None]*w[-1];w*=L*.05/np.abs(w).max();P=a+(b-a)*t[:,None]+w;rr=rad*(1-.72*t)*(1+.10*r.normal(size=n))
            if FINE: P=P+np.stack([0*t,0*t,.10*L*(4*t*(1-t)-.9*t**3)],1)+np.cumsum(np.repeat(r.normal(0,.0022,(n//5+1,3)),5,0)[:n],0)*np.minimum(1,4*t)[:,None];rr=rr*(1+.35*np.exp(-((t-.995)/.006)**2))     # arched by its own leaves, a little crooked at every bud, a bud at the tip
            v,f=tube(P,rr);V.append(v);F.append(f+nv);nv+=len(v);x=.03
            if FINE:
                T=P[-1]-P[-4];T/=np.linalg.norm(T)
                for _ in range(5): B.append(P[-1]);D.append(T*.8+r.normal(0,.5,3)+[0,0,-.3])
            while x<.99:
                i=int(x*(n-1));T=P[min(i+1,n-1)]-P[max(i-1,0)];T/=np.linalg.norm(T);u=np.cross(T,r.normal(size=3));u/=np.linalg.norm(u);u=u*.9+T*.3;h=r.uniform(.008,.022);Q=P[i]+u*np.linspace(0,1,7)[:,None]*(h+rr[i]);kn=.0030*np.array([1.,1.15,.95,1.2,1.,1.25,.7]);v,f=tube(Q,kn,8);V.append(v);F.append(f+nv);nv+=len(v)
                if r.random()<dens:
                    for _ in range(r.integers(3,7)): B.append(Q[-1]);D.append(u*.55+r.normal(0,.55,3)+[0,0,-.45])
                x+=r.uniform(.018,.05)/L
        g=NT('twigbark');p=g('NewGeometry').outputs['Position'];nn=g.noise(p,260.,4,.6);n2=g.noise(p,55.,4,.6);mesh(name+'_twig',np.concatenate(V),np.concatenate(F),g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(nn,.35,.7),(.060,.045,.034),(.21,.175,.14)),Roughness=.85,Normal=g.bump(g.math('ADD',nn,n2),.0016))),smooth=True)
        s.B=np.array(B);n=len(B);sz=r.normal(.039,.007,n).clip(.018,.055);s.L,F,uv=leaf_hi(n,r,sz) if CURL is None else s.curled(n,r,sz);Y=np.array(D);Y/=np.linalg.norm(Y,axis=1,keepdims=True);Z=np.cross(r.normal(size=(n,3)),Y);Z/=np.linalg.norm(Z,axis=1,keepdims=True);s.R=np.stack([np.cross(Y,Z),Y,Z],-1);s.ph=r.random((n,3))*6.28;s.w=r.uniform(3.,7.,(n,3));s.am=r.uniform(.4,1.5,(n,1));k=s.L.shape[1];import assets
        FF=(F[None]+np.arange(n)[:,None,None]*k).reshape(-1,4);C=assets.palette(n,r,*TINT);C=np.repeat(C if CURL is None else np.c_[C,s.dr],len(F),0);s.tw=bpy.data.objects.get(name+'_twig');s.o=mesh(name,s.pts(0.),FF,m_leafhi() if CURL is None else __import__('litter').m_dry(),uv=np.broadcast_to(uv[F],(n,)+uv[F].shape).reshape(-1,4,2),col=C,smooth=True);print('hero leaves',n)
    def curled(s,n,r,sz):
        """blades that have begun to dry on the tree (CURL: how far), hung by the end of their own stalks"""
        from litter import dry_fans
        s.dr=r.beta(1.2,2.6,n)*CURL;L,F,uv=dry_fans(n,r,sz,s.dr,61,18);tip=L[:,-5:].mean(1);L=L-tip[:,None];b=-tip;b/=np.linalg.norm(b,axis=1,keepdims=True);v=np.cross(b,[0,1.,0]);c=b[:,1];K=np.zeros((n,3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0];R_=np.eye(3)+K+K@K/(1+c).clip(.05)[:,None,None];return np.einsum('nij,nkj->nki',R_,L),F,uv
    def pts(s,t,gust=1.):
        w=(np.sin(s.w*t+s.ph)+.5*np.sin(2.3*s.w*t+2*s.ph))*s.am*.085*gust;w[:,0]+=.05*math.sin(1.1*t)*gust;K=np.zeros((len(w),3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-w[:,2],w[:,1],w[:,2],-w[:,0],-w[:,1],w[:,0];R_=np.eye(3)+K+.5*K@K;P=(np.einsum('nij,nkj->nki',R_@s.R,s.L)+s.B[:,None]+s.off(t,gust)).reshape(-1,3)
        if s.gnd: g=s.gnd(P[:,:2]);d=(P[:,2]-g)/.0035;P[:,2]=g+.0006+.0035*np.logaddexp(0,d.clip(-60,60))            # a fallen twig: what would hang below the stones is pressed flat on them
        return P
    gnd=None
    def off(s,t,gust): return np.array([.004*math.sin(1.7*t)+(SWAY-1)*.003*math.sin(4.1*t+1),.003*math.sin(1.3*t+1),.006*math.sin(1.9*t)+(SWAY-1)*.004*math.sin(3.3*t)])*gust*SWAY
    def update(s,t,gust=1.):
        if SWAY!=1.: s.tw.location=s.off(t,gust)
        morph(s.o,s.pts(t-.5/24,gust),s.pts(t+.5/24,gust),int(round((t if not s.rev else s.rev(t))*24)))
    rev=None
def thin(names,keep=.6,seed=4,k=13):
    """by December a good part of the crown lies on the street: fans go in clumps, most from the outside, until the sky shows through"""
    for i,nm in enumerate(names):
        me=next((o.data for o in bpy.data.objects if o.name.split('.')[0]==nm and o.type=='MESH'),None)
        if me is None or me.get('thin') or len(me.vertices)%k: continue
        v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,k,3);c=v.mean(1);H=np.ptp(c[:,2]);r=np.random.default_rng(seed+i);n=np.zeros(len(c))
        for w,a in((.30,.8),(.16,1.),(.085,.9),(.045,.6)):
            for _ in range(5): d=r.normal(size=3);d/=np.linalg.norm(d);n+=a*np.sin(2*np.pi*(c@d)/(H*w)+r.random()*6.28)/2.2
        n+=r.normal(0,.55,len(c));m=n>np.quantile(n,keep);v[m]=v[m][:,:1];me.vertices.foreach_set('co',v.astype('f4').ravel());me.update();me['thin']=1;print('thinned',nm,len(c),'to',int((~m).sum()))
class Flutter:
    """leaves on the trees shiver on their stalks, each in its own time, while the wood stands still (k: vertices per fan)"""
    def __init__(s,names,k=13,seed=2):
        s.Q=[];r=np.random.default_rng(seed)
        for nm in names:
            me=next((o.data for o in bpy.data.objects if o.name.split('.')[0]==nm and o.type=='MESH'),None)
            if me is None: print('no leaves',nm);continue
            v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,k,3) if len(v)//3%k==0 else None
            if v is None: print('odd fan',nm,len(me.vertices));continue
            b=v[:,k-4:k-3];d=v-b;L=np.linalg.norm(d,axis=2,keepdims=True);y=d[:,5:9].mean(1);y/=np.linalg.norm(y,axis=1,keepdims=True)+1e-9;x=d[:,8]-d[:,5];n_=np.cross(x,y);n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-9;x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9;m=len(v);s.Q.append((me,v,L,n_.astype('f4'),x.astype('f4'),r.uniform(3.,8.5,m).astype('f4'),(r.random(m)*6.28).astype('f4'),r.gamma(2.,.085,m).astype('f4')))
        print('flutter',[len(q[1]) for q in s.Q])
    def update(s,t,g=1.):
        for me,v,L,n_,x,w,ph,am in s.Q: a=(am*g*np.sin(w*t+ph))[:,None,None];b=(am*g*.6*np.sin(.7*w*t+2*ph))[:,None,None];me.vertices.foreach_set('co',(v+L*(a*n_[:,None]+b*x[:,None])).astype('f4').ravel());me.update()
class Fall:
    """ginkgo fans in the air: each turns on its own axis and slides sideways as it falls; a gust takes them all, faster the higher they are"""
    def __init__(s,lo,hi,n=2400,wind=(1.,0.),gust=lambda t:(0.,0.),seed=17,floor=None,name='fall',size=.034,dens=None):
        import assets;r=np.random.default_rng(seed);s.lo,s.hi=np.array(lo,float),np.array(hi,float);s.p=r.uniform(s.lo,s.hi,(n*(1 if dens is None else 12),3));s.p=s.p if dens is None else s.p[r.random(len(s.p))<dens(s.p)][:n];n=len(s.p);s.v=r.uniform(.75,1.45,n);s.w=np.r_[np.array(wind,float)[:2],0.];s.w/=np.linalg.norm(s.w);s.g=gust;s.f=r.uniform(.5,1.5,n);s.ph=r.random((n,3))*6.28;s.am=r.uniform(.08,.38,n);ax=r.normal(size=(n,3));s.ax=ax/np.linalg.norm(ax,axis=1,keepdims=True);s.sp=r.normal(0,1,n)*5.5+np.sign(r.normal(size=n))*2.;s.k=r.uniform(.7,1.35,n);s.L,F,uv=leaf_hi(n,r,r.normal(size,.006,n).clip(.018,.05),na=11,nr=5);s.L=s.L-s.L[:,:55].mean(1,keepdims=True);q=s.L.shape[1];s.floor=floor;s.o=mesh(name,s.pts(0.),(F[None]+np.arange(n)[:,None,None]*q).reshape(-1,4),m_leafhi() if bpy.data.materials.get('leafhi') is None else bpy.data.materials['leafhi'],uv=np.broadcast_to(uv[F],(n,)+uv[F].shape).reshape(-1,4,2),col=np.repeat(assets.palette(n,r,.10,.10),len(F),0),smooth=True);print('falling',n)
    def pts(s,t):
        d,v=s.g(t);sz=s.hi-s.lo;c=s.p+s.w*(d*s.k)[:,None];c[:,2]-=s.v*t*(1-.55*min(v/6.,1.))-.20*np.sin(2*np.pi*s.f*t+s.ph[:,0])*s.am;sd=np.array([-s.w[1],s.w[0],0]);c+=sd*(s.am*np.sin(2*np.pi*s.f*.5*t+s.ph[:,1]))[:,None]+s.w*(s.am*np.cos(2*np.pi*s.f*.5*t+s.ph[:,2]))[:,None]
        if v>.01 or d>0: c[:,2]+=.35*d/(1+.25*d)*np.sin(s.ph[:,1]+.8*d*.3)*s.am*2.
        s.wrap=np.floor((c-s.lo)/sz) if not hasattr(s,'_fix') else s._fix;c=c-s.wrap*sz;a=s.sp*t*(1+.12*v)+s.ph[:,0]+.9*np.sin(2*np.pi*s.f*.5*t+s.ph[:,1]);x=s.ax;ca,sa=np.cos(a)[:,None,None],np.sin(a)[:,None,None];K=np.zeros((len(a),3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-x[:,2],x[:,1],x[:,2],-x[:,0],-x[:,1],x[:,0];R_=np.eye(3)*ca+(1-ca)*x[:,:,None]*x[:,None,:]+sa*K;return (np.einsum('nij,nkj->nki',R_,s.L)+c[:,None]).reshape(-1,3)
    def update(s,t):
        s.pts(t);s._fix=s.wrap;a,b=s.pts(t-.5/24),s.pts(t+.5/24);del s._fix;morph(s.o,a,b,int(round(t*24)))
def P3(s,m,h): return np.array([*W2(s,m),float(gs(s))+h])
def ease(t,a,b): x=min(max((t-a)/(b-a),0),1);return x*x*(3-2*x)
def leaf_shot(home=False):
    """waking under one twig; home=True is the last shot: the same head turn run backwards, on another breath of wind"""
    import film as f
    sky('autumn_field_puresky',132);f.basin();buildings(0,0,3000,skip=lambda x,y:corridor(x,y,-34,345,20.));trees(-300,0,2000,skip=lambda x,y:corridor(x,y,-40,345,19.));forest((-5600,-3300,-180,3300),1/75.);K,P=build(s1=170.,tree_to=150.,tskip=lambda s,n:(n>0 and 46<s<84) or (n<0 and 66<s<80));C=P3(82.,2.2,6.1);sa=math.radians(90-132);sd=np.array([math.cos(sa),math.sin(sa),.30]);sd/=np.linalg.norm(sd);rt=np.cross(sd,[0,0,1.]);rt/=np.linalg.norm(rt);up=np.cross(rt,sd);A=lambda d,x,y:C+sd*d+rt*x+up*y;gate_=P3(-18,0,13.);gd=gate_-C;gd/=np.linalg.norm(gd);gr=np.cross(gd,[0,0,1.]);gr/=np.linalg.norm(gr);G=lambda d,x,y:C+gd*d+gr*x+np.array([0,0,1.])*y
    H=Hero([(A(.95,.55,.42),A(.62,-.42,-.06),.0065,.9),(A(1.15,-.6,.5),A(.8,.25,.05),.006,.85),(A(1.5,.9,-.15),A(1.05,-.1,-.32),.007,.85),(A(2.1,-1.1,.2),A(1.7,.6,.45),.009,.8),(G(.9,-.75,.42),G(.7,-.12,.21),.006,.9),(G(.85,.62,-.38),G(.62,.16,-.17),.0055,.85),(G(1.3,.9,.5),G(1.1,.25,.33),.007,.85)]);apply(vis=26000);n1=f.noise1
    foc=lambda t:.70+(60-.70)*ease(t,3.42,3.95)**3
    def look(t):
        k=ease(t,3.12,3.38);h=.03*n1(t,5,.5);j=.05*(ease(t,1.2,1.32)-ease(t,2.1,2.2));d=sd*(1-k)+gd*k+.35*k*(1-k)*np.array([0,0,1.])+np.array([0,0,1.])*(.02*k);x=rt*(1-k)+gr*k;d=d/np.linalg.norm(d);return C+d*10+x*(j*10+h*6)+np.array([0,0,1.])*(.25*n1(t,6,.6)+j*3)
    cam=lambda t:C+rt*.012*n1(t,1,.7)+np.array([0,0,1.])*(.008*math.sin(t*2*math.pi*1.6)*.5+.010*n1(t,2,.6))
    def upd(t): H.update(t,1.+.6*n1(t,9,.3));[p.update(t,PZ) for p in P]
    rol=lambda t:.10*(ease(t,1.2,1.32)-ease(t,3.1,3.3))+.01*n1(t,7,.5)
    if home: T=lambda t:max(4.55-t,.9);c0,l0,o0,r0=cam,look,foc,rol;cam,look,foc,rol=(lambda t:c0(T(t))),(lambda t:l0(T(t))),(lambda t:o0(T(t))),(lambda t:r0(T(t)));H.rev=lambda q:q-23.;u0=upd;upd=lambda t:u0(t+23.)
    return f.Shot(cam,look,52,rol,upd,dof=(foc,2.2),dur=7.5,shut=.12)
# ---------------------------------------------------------------- indigo yard
def dye_atlas():
    """eight whole lengths, 1.25 x 4.2 m, drawn at true scale: stitched and tied resists bleeding into indigo"""
    p=R+'geo/tex/zaran3.png'
    if os.path.exists(p): return p
    r=np.random.default_rng(12);W_,H_=640,2150;out=np.zeros((H_,W_*8,3),'f4');Y,X=np.mgrid[0:H_,0:W_].astype('f4')/512.
    def nz(c,o=5):
        a=np.zeros((H_,W_),'f4');k=1.
        for i in range(o): q=c/2**i;m=(max(3,int(W_/512./q)),max(3,int(H_/512./q)));a+=k*cv2.resize(r.standard_normal(m[::-1]).astype('f4'),(W_,H_),interpolation=cv2.INTER_CUBIC);k*=.55
        return a/a.std()
    def tie(M_,cx,cy,R_,pet=0,rings_=2,st=1.):
        """one knot: puckered rays and rings, open centre"""
        if r.random()<.05: return
        R_=R_*r.uniform(.72,1.22);st=st*r.uniform(.45,1.);cx+=r.normal(0,.14*R_);cy+=r.normal(0,.14*R_)
        x0,x1,y0,y1=[int(max(0,v)) for v in((cx-R_*1.4)*512,(cx+R_*1.4)*512,(cy-R_*1.4)*512,(cy+R_*1.4)*512)];x1,y1=min(x1,W_),min(y1,H_)
        if x1<=x0 or y1<=y0: return
        x,y=X[y0:y1,x0:x1]-cx,Y[y0:y1,x0:x1]-cy;a=np.arctan2(y,x);ph=r.random()*6;d=np.hypot(x,y)/R_*(1+(.17*np.cos(pet*a+ph) if pet else 0)+.05*np.sin(a*11+ph));o=np.zeros_like(x)
        for q in range(rings_): t=(q+.9)/rings_;o=np.maximum(o,np.exp(-((d-t)/(.13/rings_**.5))**2)*(.62+.38*np.sin(a*(17+q*6)+ph*q)))
        o=np.maximum(o,np.exp(-(d/.16)**2)*.95)*st*r.uniform(.75,1.05);M_[y0:y1,x0:x1]=np.maximum(M_[y0:y1,x0:x1],o)
    for c in range(8):
        M_=np.zeros((H_,W_),'f4');j=lambda k=.012:r.normal(0,k);deep=r.uniform(.25,.75)
        if c==0:
            for i,y in enumerate(np.arange(.08,4.2,.155)):
                for x in np.arange(.08+.09*(i%2),1.25,.18): tie(M_,x+j(),y+j(),.052*r.uniform(.85,1.15),5,1)
        elif c==1:
            for y in np.arange(.62,4.3,1.22): tie(M_,.625+j(),y+j(),.40,8,5);[tie(M_,.625+.52*math.cos(a),y+.56*math.sin(a),.07,5,1) for a in np.arange(0,6.28,.52)]
            for y in np.arange(.05,4.2,.085): tie(M_,.06+j(.004),y,.026,0,1);tie(M_,1.19+j(.004),y,.026,0,1)
        elif c==2:
            wv=.030*nz(1.3,3)+.008*nz(.25,3);k=np.sin((X+wv)*2*np.pi/.052);M_=np.clip((k-.45)*1.7,0,1)*(.45+.55*np.clip(.5+.5*nz(.10,3),0,1))
        elif c==3:
            for i,y in enumerate(np.arange(.07,4.2,.105)):
                for x in np.arange(.06+.055*(i%2),1.25,.11): tie(M_,x+j(.006),y+j(.006),.030,0,1)
        elif c==4:
            for y in np.arange(.14,4.2,.30):                                              # butterflies between running-stitch lines
                for x in np.arange(.16,1.25,.31): [tie(M_,x+sx*.045+j(.006),y+sy*.034+j(.006),.044 if sy<0 else .032,3,1) for sx in(-1,1) for sy in(-1,1)]
                for x in np.arange(.02,1.25,.021): tie(M_,x,y+.15+.012*math.sin(x*9)+j(.002),.0085,0,1,.9)
        elif c==5: M_=np.zeros_like(M_)
        elif c==6:
            for i,y in enumerate(np.arange(.12,4.2,.22)):
                for x in np.arange(.12*(1+(i%2)),1.25,.24): tie(M_,x+j(),y+j(),.088,6,2)
        else:
            for k in range(3):
                for t in np.arange(0,4.2,.034): tie(M_,.2+.42*k+.10*math.sin(t*4.2+k*2.1)+j(.004),t,.0135,0,1);tie(M_,.2+.42*k-.10*math.sin(t*4.2+k*2.1)+j(.004),t,.0135,0,1)
                for t in np.arange(.37,4.2,.748): tie(M_,.2+.42*k,t+.25*k,.058,5,2)
        M_=cv2.GaussianBlur(np.clip(M_,0,1),(0,0),1.5);bl=cv2.GaussianBlur(M_,(0,0),9);w=np.clip(.80*M_+.30*bl+.030*nz(.05,3)*(M_>.02),0,1)[...,None];dk=np.clip(deep+.26*nz(1.1,6)+.13*nz(.16,4)+(.55*(Y/4.2-.5)*1.6 if c==5 else 0),0,1)[...,None];ind=np.array([.006,.018,.070])*dk+np.array([.044,.098,.215])*(1-dk);out[:,c*W_:(c+1)*W_]=(ind*(1-w)+np.array([.52,.60,.67])*w)*(.94+.06*nz(.012,2)[...,None]*.5)
    s=np.where(out<.0031308,out*12.92,1.055*np.maximum(out,1e-5)**(1/2.4)-.055);cv2.imwrite(p,(np.clip(s,0,1)*255).astype('u1')[...,::-1]);return p
class Cloths:
    def __init__(s,rows,seed=4):
        """long dyed lengths thrown over high bamboo rails: (centre xy, direction, width, drop, top z, pattern). Folds start tight at the rail, merge and widen downward, hem swings most"""
        r=np.random.default_rng(seed);s.C=rows;s.nu,s.nv=110,120;u,v=np.meshgrid(np.linspace(0,1,s.nu),np.linspace(0,1,s.nv));s.u,s.v=u.ravel(),v.ravel();i=np.arange(s.nu*s.nv).reshape(s.nv,s.nu);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);n=len(rows);k=s.nu*s.nv;UV=[]
        for j,c in enumerate(rows): v0=r.uniform(0,max(0,1-c[3]/4.2));fl=r.random()<.5;uv=np.stack([(c[5]+.006+(1-s.u if fl else s.u)*.988*min(1,c[2]/1.25))/8,1-(v0+s.v*min(1,c[3]/4.2)*.998)],1);UV.append(uv[f])
        g=NT('zaran');uvn=g('TexCoord').outputs['UV'];im=g('TexImage',_set={'image':bpy.data.images.load(dye_atlas())},Vector=uvn).outputs[0];p=g('NewGeometry').outputs['Position'];cr=g.noise(p,7.,7,.62);im=g('HueSaturation',Hue=.492,Saturation=.92,Value=.90,Fac=1.,Color=im).outputs[0];im=g.mix(1.,im,g.mix(g.ramp(g.noise(p,1.3,5,.6),.3,.7),(.66,.70,.76),(1.10,1.08,1.04)),'MULTIPLY');sx=g('SeparateXYZ',Vector=uvn);wv=g.math('MULTIPLY',g.math('SINE',g.math('MULTIPLY',sx.outputs[0],9000.)),g.math('SINE',g.math('MULTIPLY',sx.outputs[1],5200.)));bp=g.bump(g.math('ADD',g.math('MULTIPLY',wv,.03),cr),.010);b=g('BsdfPrincipled',Base_Color=im,Roughness=.92,Normal=bp);b.inputs['Sheen Weight'].default_value=.2;t=g('BsdfTranslucent',Color=g('HueSaturation',Hue=.49,Saturation=.88,Value=.88,Fac=1.,Color=im).outputs[0]);m=g('MixShader');m.inputs[0].default_value=.34;g.put(m.inputs[1],b);g.put(m.inputs[2],t)
        s.ph=r.random((n,16))*6.28;s.fr=r.uniform(.75,1.35,(n,16));s.am=r.uniform(.6,1.4,(n,16));s.fk=np.where(r.random(n)<.7,r.uniform(.10,.40,n),r.uniform(.6,1.,n));s.o=mesh('zaran',s.pts(0.),np.concatenate([f+j*k for j in range(n)]),g.done(m),uv=np.concatenate(UV),smooth=True)
    def pts(s,t):
        O=[]
        for j,(c,a,w,h,z,_) in enumerate(s.C):
            p,q,m=s.ph[j],s.fr[j],s.am[j];u,v=s.u,s.v;x=u*w;U=x+.035*np.sin(5.*x*q[0]+p[0])+.05*np.sin(2.1*v*h*q[1]+p[1])*v;g=.5+.5*math.sin(.42*t+p[2]);A=v**1.5;op=np.clip(v*3.2,0,1)
            f1=np.sin(2*np.pi*U/.36*q[2]+p[3]+.9*np.sin(1.1*v*h*q[3]+p[4]));f2=np.sin(2*np.pi*U/.17*q[4]+p[5]+.7*np.sin(1.7*v*h+p[6]));f3=np.sin(2*np.pi*U/.74*q[5]+p[7]+.5*v*h)
            k_=s.fk[j];fold=.050*k_*m[0]*np.sign(f1)*np.abs(f1)**.8*op+.020*k_*m[1]*f2*(1-.55*op)+.085*m[2]*f3*v**.7+.012*np.sin(2*np.pi*U/.09+p[8])*np.exp(-v*9)
            bil=.24*(.35+.65*g)*A*(np.sin(1.25*t*q[6]+p[9]-1.9*v+x*.8)+.40*np.sin(2.7*t+p[10]-3.6*v+x*2.1))+.20*g*A;ed=.07*A*np.sin(3.9*t+p[11]-4.6*v)*np.exp(-np.minimum(u,1-u)*6);d=fold+bil+ed;lift=.22*np.abs(bil)*v;nar=1-.10*op*m[3]*v*(1-.3*v);X=(x-w/2)*nar+.05*np.sin(v*h*.9+p[12])*v;ca,sa=math.cos(a),math.sin(a);roll=np.clip(1-v*h/.03,0,1)
            O.append(np.stack([c[0]+X*ca-d*sa,c[1]+X*sa+d*ca,z-.03*np.sin(np.pi*u)+.02*roll-v*h+lift+.03*np.sin(7*x+p[13])*v],1))
        return np.concatenate(O)
    def update(s,t): s.o.data.vertices.foreach_set('co',s.pts(t).astype('f4').ravel());s.o.data.update()
def cloth_shot():
    import film as f
    sky('kloofendal_43d_clear_puresky',198);f.basin();S0,N0=560.,95.;c0=W2(S0,N0);buildings(*c0,2600,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<27);trees(*c0,1500,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<24);K=Kit();K.lan=[];r=K.rng;gz_=float(gs(S0))
    # yard: three houses and a screen wall
    K.house(S0-13,S0+13,N0+8.5,7.5,2,1,skirt=True);K.house(S0-12,S0+13,-(N0-9.6),6.5,1,-1,skirt=False);K.sg=1;K.org=gz_
    K.box('plaster',S0-15.6,S0-15.2,N0-8,N0+8,-.5,4.4);K.box('stone',S0-15.7,S0-15.1,N0-8.1,N0+8.1,-.6,.8);K.box('kerb',S0-15.75,S0-15.05,N0-8.2,N0+8.2,4.4,4.6)
    for q in(-1,1): patch(K,(S0-15.4+q*.8,N0-8.4*1,4.6),(S0-15.4+q*.8,N0+8.4,4.6),(S0-15.4,N0+8.4,5.05),(S0-15.4,N0-8.4,5.05),.06,.03)
    K.ridge(S0-15.5,S0-15.3,N0,5.);K.box('pave',S0-17,S0+17,N0-9,N0+9,-.3,.12)
    fx=S0-15.2;[K.box(m,fx,fx+q,N0-a,N0+a,z0,z1) for m,a,z0,z1,q in(('gband',7.,1.05,4.15,.015),('lime',6.85,1.2,4.0,.022),('gband',6.6,1.4,3.85,.028),('lime',6.5,1.5,3.75,.036))];t=np.linspace(0,2*np.pi,49)
    for a,b in zip(t[:-1],t[1:]): K.tri('gband',[[fx+.05,N0+1.02*math.cos(a),2.62+1.02*math.sin(a)],[fx+.05,N0+1.02*math.cos(b),2.62+1.02*math.sin(b)],[fx+.05,N0+.94*math.cos(b),2.62+.94*math.sin(b)],[fx+.05,N0+.94*math.cos(a),2.62+.94*math.sin(a)]]);K.tri('plaster2',[[fx+.045,N0+.94*math.cos(a),2.62+.94*math.sin(a)],[fx+.045,N0+.94*math.cos(b),2.62+.94*math.sin(b)],[fx+.045,N0,2.62],[fx+.045,N0,2.62]])
    a_=np.linspace(0,2*np.pi,33)[:-1];Vv=np.concatenate([np.stack([R_*np.cos(a_),R_*np.sin(a_),0*a_+z],1) for R_,z in((.36,0),(.46,.25),(.50,.55),(.46,.80),(.49,.84),(.44,.86),(.42,.80),(.01,.78))]);Fv=[(j*32+i,j*32+(i+1)%32,(j+1)*32+(i+1)%32,(j+1)*32+i) for j in range(7) for i in range(32)];vat=mesh('vat',Vv,Fv,[m_plain_('vatclay',(.10,.055,.035),.35),m_plain_('dye',(.004,.010,.035),.08)],fmat=np.r_[np.zeros(6*32),np.ones(32)],smooth=True);q=np.array([(S0-12.8,N0-5.2),(S0-11.6,N0-5.5),(S0-12.9,N0-4.0),(S0-8.2,N0+6.4),(S0-3.4,N0-6.3),(S0-2.2,N0-6.4)]);instances(vat,np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.12)],np.arange(len(q))*1.,np.array([1,.9,1.1,1,.95,1.]),'vats')
    rows=[];r=np.random.default_rng(8);V,F=[],[];nv=0;rail=[]
    for i,s in enumerate(np.arange(S0-10,S0+9,2.9)):                                       # rails run across the yard, 4.6-5.2 m up, lengths thrown over them at uneven gaps
        z=gz_+r.uniform(4.5,5.3);rail.append((s,z));x=-6.6+r.uniform(0,.5)
        while x<6.2:
            w=r.uniform(.95,1.5)
            if abs(x+w/2-.5*math.sin(i*1.3))>1.05+.12*(i%2): rows.append((W2(s+r.uniform(-.03,.03),N0+x+w/2),AX+np.pi/2+r.normal(0,.03),w,r.uniform(3.3,4.35),z+.035,int(r.integers(0,8))))
            x+=w+(r.uniform(.04,.22) if r.random()<.75 else r.uniform(.5,1.1))
    C=Cloths(rows);print('cloths',len(rows))
    def rod(P,r_): 
        nonlocal nv;v,q=tube(P,r_);V.append(v);F.append(q+nv);nv+=len(v)
    for s,z in rail:
        a,b=P3(s,N0-7.2,0),P3(s,N0+7.2,0);a[2],b[2]=z,z+.05;rod(np.linspace(a,b,22)+np.c_[np.zeros((22,2)),-.09*np.sin(np.linspace(0,np.pi,22))+r.normal(0,.006,22)],np.linspace(.040,.028,22)*(1+.12*(np.arange(22)%4==0)))
        for e in(a,b): rod(np.linspace(e*[1,1,0]+[r.normal(0,.05),r.normal(0,.05),gz_],e+[0,0,.35],10),np.full(10,.045))
    mesh('poles',np.concatenate(V),np.concatenate(F),m_wood('bamboo',(.62,.50,.30)),uv=np.zeros((sum(len(q) for q in F),4,2)),smooth=True)
    pt=ph_model('planter_box_02')[0];q=np.array([(S0-11,N0+6.6),(S0-6,N0+6.8),(S0+1,N0+6.7),(S0-14,N0-3),(S0-14,N0+4)]);instances(pt,np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.12)],np.full(len(q),AX),np.ones(len(q)),'pots');sh=[o for o in ph_model('searsia_lucida') if '_a_' in o.name or '_b_' in o.name];instances(sh[0],np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.4)],np.arange(len(q))*1.3,np.full(len(q),.62),'shr')
    from people import line,dress
    P=[dress(Person('Female_Adult_08','f_walk_stroll_01',5,path=line(W2(S0-3.6,N0+.55),W2(S0-10.6,N0+1.1),.05,3),h=1.62),21),dress(Person('Female_Adult_04','f_walk_stroll_01',9,path=line(W2(S0-4.3,N0+1.25),W2(S0-10.8,N0+1.75),.05,8),h=1.58),24)];K.lamps=[];K.flush();apply(vis=26000);n1=f.noise1
    cam=lambda t:P3(S0+11.5-2.6*t,N0+.45*math.sin((11.5-2.6*t)/2.9*1.3+2.2)+.12*n1(t,2,.4),2.35+.10*n1(t,3,.6)+.05*t);look=lambda t:P3(S0+11.5-2.6*t-8,N0+.4*n1(t,5,.4),3.05+.3*n1(t,6,.5)+.06*t)
    def upd(t): C.update(t);[p.update(t,lambda x,y:gz_+.12) for p in P]
    return f.Shot(cam,look,28,lambda t:.04*n1(t,7,.5),upd,dof=(lambda t:4.2,2.8),dur=6.5,shut=.10)

"""bird.py - what a white-eye (Zosterops simplex, 11 cm from bill to tail) sees of itself: its feet round the twig, the down of its breast, the tip of its bill; and the whole small bird, for the water to show.
Sizes in metres, as measured on the living bird: tarsus 16 mm, middle toe 11 mm, claw 4 mm, bill 11 mm"""
from lib import *
from close import tube
U=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def skin():
    """slate-blue horn plates with paler rims, dust in the furrows, yellowish pads below; Col = (furrow, pad, claw)"""
    g=NT('birdskin');M=g.math;c=g('SeparateColor',Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]);fu,pa,cl_=c.outputs[0],c.outputs[1],c.outputs[2];p=g('TexCoord').outputs['Object'];n1=g.noise(p,900.,4,.6);n2=g.noise(p,5200.,3,.6);v=g('TexVoronoi',Scale=4200.,Vector=p).outputs[0]
    tone=g.ramp(fu,0.,.26);rim=M('MULTIPLY',g.ramp(fu,.27,.31),g.ramp(fu,.40,.33));gap=g.ramp(fu,.45,.90);b=g.mix(M('ADD',M('MULTIPLY',tone,.62),M('MULTIPLY',g.ramp(n1,.30,.70),.38)),(.034,.038,.042),(.098,.104,.106));b=g.mix(M('MULTIPLY',g.ramp(n2,.50,.78),.34),b,(.17,.165,.15));b=g.mix(M('MULTIPLY',rim,M('MULTIPLY',g.ramp(n1,.44,.66),.15)),b,(.21,.20,.18));b=g.mix(M('MULTIPLY',gap,.90),b,(.020,.018,.016));b=g.mix(M('MULTIPLY',pa,.70),b,(.24,.20,.135));b=g.mix(cl_,b,g.mix(n1,(.020,.016,.013),(.070,.052,.038)))
    n3=g.noise(p,310.,5,.68);b=g.mix(M('MULTIPLY',M('MULTIPLY',g.ramp(n3,.50,.66),M('SUBTRACT',1.,cl_)),.50),b,(.205,.172,.128));b=g.mix(M('MULTIPLY',g.ramp(n3,.46,.30),.40),b,(.040,.043,.048))
    d=g('BsdfPrincipled',Base_Color=b,Roughness=g.mix(cl_,g.mix(g.ramp(n1,.34,.66),(.30,)*3,(.66,)*3),(.24,)*3),Normal=g.bump(M('ADD',M('MULTIPLY',v,M('ADD',.30,M('MULTIPLY',pa,.9))),M('ADD',M('MULTIPLY',n2,.55),M('MULTIPLY',g.noise(g.scale(p,(1.,1.,1.)),14000.,2,.6),.35))),.000060));d.inputs['Specular IOR Level'].default_value=.30;d.inputs['Subsurface Weight'].default_value=.04;d.inputs['Subsurface Radius'].default_value=(.6,.5,.42);d.inputs['Subsurface Scale'].default_value=.0006;return g.done(d)
def rod(P,N,r,sc=0.,pad=0.,claw=0.,k=22,flat=1.,rib=.055,seed=0):
    """a limb along P; N: which way its back looks; sc: length of one horn plate, each plate standing a little over the next"""
    P=np.asarray(P,float);n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.asarray(N,float);N=N-T*(N*T).sum(1,keepdims=True);N/=np.linalg.norm(N,axis=1,keepdims=True);X=np.cross(T,N);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];a=np.arange(k)*2*np.pi/k;r=np.broadcast_to(np.asarray(r,float),n);back=.5+.5*np.cos(a);R=r[:,None]*np.ones(k);fu=np.zeros((n,k))
    if sc:
        rg=np.random.default_rng(seed);e=np.cumsum(sc*rg.choice([.55,.8,1.1,1.5],int(s[-1]/sc*1.3)+6,p=[.22,.30,.30,.18])*rg.uniform(.85,1.15,int(s[-1]/sc*1.3)+6))-sc*.5;sa=(s[:,None]-sc*.20*np.cos(a)+sc*.16*np.sin(a+2.1*np.sin(s[:,None]*700.+seed))+sc*.07*np.sin(3*a+s[:,None]*1500.)+sc*.045*np.sin(5*a+s[:,None]*900.)).clip(0);j=np.searchsorted(e,sa);a0=np.r_[0,e][j];a1=np.r_[0,e][np.minimum(j+1,len(e))];w=np.clip((sa-a0)/np.maximum(a1-a0,1e-9),0,1);px=np.maximum(a1-a0,1e-9);d1=(1-w)*px;d0=w*px;cl_=.000045;h=.35+.65*w-np.exp(-(d1/cl_)**2)*.9-np.exp(-(d0/cl_)**2)*.7;fk=rg.uniform(.15,1.,len(e)+3);f=np.maximum(np.exp(-(d1/cl_)**2)*fk[j+1],np.exp(-(d0/(cl_*.8))**2)*fk[j]);h=h*(.4+.6*fk[j]);dv=np.clip((np.cos(a)+.25)/.35,0,1);tn=rg.random(len(e)+2)[j];R=R*(1+rib*h*dv)*(1+.012*np.sin(s[:,None]*5200+3*a)+.010*np.sin(s[:,None]*9100-2*a));edge=np.clip((w-.80)/.12,0,1);fu=(.24*tn*(1-edge)+.30*edge)*dv;fu=np.maximum(fu,f*dv);rows=np.exp(-((np.abs(np.sin(a))-.97)/.05)**2)*(np.cos(a)<.35);fu=np.maximum(fu,.55*rows)
    pd=np.clip((-np.cos(a)-.1)/.5,0,1)
    if pad: R=R*(1+pad*pd*(.5+.5*np.sin(s[:,None]/(sc or .001)*np.pi*.9)))
    V=P[:,None]+N[:,None]*(np.cos(a)*R)[...,None]+X[:,None]*(np.sin(a)*R*flat)[...,None];i=np.arange(n*k).reshape(n,k);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);C=np.stack([fu,np.broadcast_to(pd,(n,k)),np.full((n,k),float(claw))],-1);return V.reshape(-1,3),F,C.reshape(-1,3)
def foot(at,fw,up,side,R,lift=0.,spread=1.,seed=0):
    """one foot round a twig of radius R that runs along `side` through `at` (its axis); lift 0..1 opens the toes and raises them"""
    fw,up,side=U(fw),U(up),U(side);O=[];rg=np.random.default_rng(seed);nv=0;c0=lambda x,th,rad:at+side*x+(up*np.cos(th)+fw*np.sin(th))*rad
    for i,(L,r,x0,sp,sg,th0) in enumerate(((.0116,.00066,0.,.02,1,.04),(.0088,.00058,.00060,.48,1,.0),(.0096,.00059,-.00062,-.52,1,.0),(.0090,.00076,.0001,.05,-1,.0))):      # middle, inner, outer, hind toe
        L*=rg.uniform(.96,1.04);n=230;s=np.linspace(0,1,n);op=lift*(.55+.2*rg.random());rad=R+r*(.66+.20*lift);nj={0:3,1:2,2:4,3:1}[i];arch=.10*r*np.abs(np.sin(s*np.pi*nj))**1.5*np.clip(s*6,0,1);hi=op*.0055*np.sin(np.clip(s*1.25,0,1)*np.pi*.62)*(.35+.65*s);th=sg*(th0+s*L/rad*(1-.42*op));x=x0+sp*spread*L*s*(1-.25*s)
        N=np.stack([up*np.cos(t_)+fw*np.sin(t_) for t_ in th]);wv=np.sin(s*rg.uniform(9,14)+rg.uniform(0,6))+np.sin(s*rg.uniform(19,27)+rg.uniform(0,6));x=x+wv*.000045;jt=np.abs(np.cos(s*np.pi*nj))**10;rr=r*(1.06-.36*s)*(1+.17*jt*(s>.06))*(1+.018*wv+.022*jt*np.sin(s*L/.00016*6.283))*(.93+.05*np.cos(s*np.pi*nj*2));rr*=np.sqrt(np.clip((1.012-s)/.045,.10,1.));P=np.stack([c0(x_,t_,rad+a_+h_+lift*.0016) for x_,t_,a_,h_ in zip(x,th,arch,hi)]);O.append(rod(P,N,rr,.00100,.20,k=48,flat=1.13,rib=.034,seed=seed*7+i))
        # the claw: a sickle that lays its point on the bark
        m=26;q=np.linspace(0,1,m);lc=.0041 if sg>0 else .0050;tg=U(P[-1]-P[-3]);nn=N[-1];ro=lc/1.25;ph=q*1.25;Pc=P[-1]-tg*.0002+tg*(ro*np.sin(ph))[:,None]-nn*(ro*(1-np.cos(ph))*(1.-.5*op))[:,None]+nn*(.00012*np.sin(q*np.pi))[:,None];Nc=nn*np.cos(ph)[:,None]+tg*np.sin(ph)[:,None];O.append(rod(Pc,Nc,(.00050*(1-q)**.72+.00003)*(1+.0*q),claw=1.,k=16,flat=.62,seed=9))
    b=c0(0,0,R+.00075)+up*lift*.0016;O.append(rod(np.stack([b-fw*.0017,b-fw*.0010+up*.0003,b+up*.00045,b+fw*.0011+up*.0002,b+fw*.0019-up*.0002]),np.repeat(up[None],5,0),(.0003,.00050,.00054,.00052,.0003),k=28,flat=1.40,seed=3))                           # where the toes meet
    return O,b
def join(O):
    V,F,C=[],[],[];n=0
    for v,f,c in O: V.append(v);F.append(f+n);C.append(c);n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
def leg(b,heel,seed=0):
    """tarsus: seven large plates down the front, smooth behind; its upper end goes into the trousers"""
    n=260;s=np.linspace(0,1,n)[:,None];P=b+(heel-b)*s;d=U(heel-b);f=U(np.cross(np.cross(d,FW_[0]),d));return rod(P,np.repeat(f[None],n,0),.00070*(1+.26*np.exp(-(s[:,0]/.09)**2)+.30*np.exp(-((1-s[:,0])/.08)**2)),.0024,k=48,rib=.040,seed=seed)
FW_=[np.array([1.,0,0])]
def down(name,S,N,D,L,w,col,seed=0,seg=4,curl=.5):
    """soft plumage: one thin blade per barb, rooted at S, lying along D, lifted by N, its colour along its length"""
    r=np.random.default_rng(seed);n=len(S);t=np.linspace(0,1,seg+1)[None,:,None];D=D/np.linalg.norm(D,axis=1,keepdims=True);X=np.cross(D,N);X/=np.linalg.norm(X,axis=1,keepdims=True).clip(1e-9);j=r.normal(0,1,(n,2));D2=D+X*j[:,:1]*.22+N*(.16+.10*j[:,1:]);L=np.broadcast_to(L,n)[:,None,None]*r.uniform(.7,1.25,(n,1,1));P=S[:,None]+D2[:,None]*L*t+N[:,None]*L*curl*.35*(t-t*t)*2-N[:,None]*L*curl*.16*t**2+X[:,None]*L*.10*np.sin(t*4+j[:,None,:1]*3)
    W=np.broadcast_to(w,n)[:,None,None]*(1-t**2.2*.92)*.5;ro=r.normal(0,.5,(n,1));Y=(X*np.cos(ro)+N*np.sin(ro))[:,None];V=np.stack([P-Y*W,P+Y*W],2).reshape(-1,3);b=np.arange(n)[:,None]*(2*(seg+1));i=np.arange(seg)[None]*2;F=np.stack([b+i,b+i+1,b+i+3,b+i+2],-1).reshape(-1,4);tc=np.repeat(np.repeat((.40+.62*t[0,:,0])[None,:,None]*np.ones((n,1,1)),2,1).reshape(n,-1)[...,None],3,2);C=(col[:,None]*tc*r.normal(1,.10,(n,1,1)).clip(.7,1.3)).reshape(-1,3);return V,F,C
def spread(n,r,j=.35):
    """n points spread evenly over a sphere, a little out of order"""
    i=np.arange(n)+.5;z=1-2*i/n;a=i*2.399963;q=np.stack([np.sqrt(1-z*z)*np.cos(a),np.sqrt(1-z*z)*np.sin(a),z],1)+r.normal(0,j*1.9/np.sqrt(n),(n,3));return q/np.linalg.norm(q,axis=1,keepdims=True)
def coat(S,N,D,L,W,col,seed=0,nb=20,seg=5,lift=.10,dark=.62,fray=.10,wide=1.35):
    """contour feathers: each one a rounded vane of nb barbs that lie side by side and come loose at the tip, laid over the next like tiles. S root, N outward, D the way it lies, L length, W width"""
    r=np.random.default_rng(seed);n=len(S);D=D-N*(D*N).sum(1,keepdims=True);D=D/(np.linalg.norm(D,axis=1,keepdims=True)+1e-9);X=np.cross(D,N);a=r.normal(0,.11,(n,1));D,X=D*np.cos(a)+X*np.sin(a),X*np.cos(a)-D*np.sin(a)
    L=(np.broadcast_to(L,n)*r.uniform(.88,1.12,n))[:,None,None];W=np.broadcast_to(W,n)[:,None,None];f=(np.linspace(-1,1,nb)[None]+r.normal(0,.35/nb,(n,nb)))[:,:,None];t=np.linspace(0,1,seg+1)[None,None];e=1+r.normal(0,fray,(n,nb,1))*(.35+.65*r.random((n,nb,1)))
    x=W*.5*f*np.sin(np.minimum(t*1.25,1.)*np.pi/2)**.9*(1+r.normal(0,.10,(n,nb,1))*t**2);y=L*t*(1-.26*f*f)*e;z=L*(lift*np.sin(t*np.pi*.62)-.05*f*f*(W/L)*2+r.normal(0,.018,(n,nb,1))*t**2+r.normal(0,.03,(n,1,1))*t)
    P=S[:,None,None]+D[:,None,None]*y[...,None]+X[:,None,None]*x[...,None]+N[:,None,None]*z[...,None];w=(W/nb*wide*np.sin(np.minimum(t*1.25+.12,1.)*np.pi/2)*(1-.72*t**3.5))[...,None]*.5;ro=r.normal(0,.30,(n,nb,1,1));Y=X[:,None,None]*np.cos(ro)+N[:,None,None]*np.sin(ro);V=np.stack([P-Y*w,P+Y*w],3).reshape(-1,3)
    b=np.arange(n*nb)[:,None]*(2*(seg+1));i=np.arange(seg)[None]*2;F=np.stack([b+i,b+i+1,b+i+3,b+i+2],-1).reshape(-1,4);sh=(dark+(1-dark)*np.clip(t*1.5,0,1))*(1-.13*np.exp(-(f/.10)**2))*r.normal(1,.055,(n,nb,1)).clip(.8,1.2)*r.normal(1,.07,(n,1,1)).clip(.8,1.2)*np.ones((n,nb,seg+1));C=(col[:,None,None]*sh[...,None]);C=np.repeat(C[:,:,:,None],2,3).reshape(-1,3);return V,F,C
def plume():
    g=NT('plume');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];d=g('BsdfPrincipled',Base_Color=c,Roughness=.72);d.inputs['Specular IOR Level'].default_value=.18;d.inputs['Sheen Weight'].default_value=.12;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.06,1.,.86),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=.42;g.put(m.inputs[1],d);g.put(m.inputs[2],t);return g.done(m)
def body(c,ax,up,side,a,b,h,n=1500,seed=4,puff=1.,front=None):
    """breast and belly as an egg of down: c centre, half axes a (along ax), b (to the side), h (up). Yellow throat, pearl-grey flanks, white middle"""
    r=np.random.default_rng(seed);q=spread(n,r);M=np.stack([ax,side,up]);S=(q*[a,b,h]*.93)@M+c;N=(q/[a,b,h]);N/=np.linalg.norm(N,axis=1,keepdims=True);N=N@M;D=-ax*.75-up*.65+0*N;D=D-N*(D*N).sum(1,keepdims=True)
    th=np.clip((q[:,0]-.86)/.20+r.normal(0,.13,n),0,1)[:,None];fl=np.clip((np.abs(q[:,1])-.38)/.35+r.normal(0,.15,n),0,1)[:,None];w=np.array([.40,.385,.350]);g=np.array([.25,.245,.225]);y=np.array([.33,.285,.045]);col=(w*(1-fl)+g*fl)*(1-th)+y*th;return coat(S,N,D,.0072*puff,.0054*puff,col,seed,nb=22,lift=.10+.10*(puff-1)*4,dark=.70)
def feet(twig,fw,up,side,R,gap=.0215,lift=(0.,0.),heel=None,seed=5):
    """both feet on a twig through `twig`; returns one mesh block"""
    FW_[0]=U(fw);O=[]
    for i,(d,tw,sp,dx) in enumerate(((-1,.07,.80,.0014),(1,.30,1.18,.0006))):                  # nobody stands on two equal feet
        f,b=foot(np.asarray(twig)+U(side)*(d*gap/2+dx),U(fw)+U(side)*d*tw,up,U(side)-U(fw)*d*tw,R,lift[i],sp,seed+i);h=b+U(up)*.0118-U(fw)*.0082-U(side)*d*.0020;O+=web(f+[leg(b,h,seed+i)])
    return join(O)
def web(O,k=.0011):
    """skin between the limbs: where two of them come near each other the surface fills the corner (the smooth union of their distances), instead of tubes stuck into a ball"""
    from scipy.spatial import cKDTree
    KS=[48,16]*4+[28,48];C=[];A=[]
    for (v,f,c),kn in zip(O,KS):
        q=v.reshape(-1,kn,3);m=q.mean(1);ra=np.linalg.norm(q-m[:,None],axis=2).mean(1);C.append((m,ra));t=np.arange(len(m)-1);e=np.linspace(0,1,max(2,int(600/len(m))))[:-1];A.append((np.concatenate([m[:-1]+(m[1:]-m[:-1])*x for x in e]),np.concatenate([ra[:-1]+(ra[1:]-ra[:-1])*x for x in e])))
    R=[]
    for i,((v,f,c),kn) in enumerate(zip(O,KS)):
        if kn==16: R.append((v,f,c));continue
        add=np.zeros(len(v))
        for j,(m,ra) in enumerate(A):
            if j==i or KS[j]==16: continue
            d,n=cKDTree(m).query(v,distance_upper_bound=.0034);ok=np.isfinite(d);h=np.zeros(len(v));h[ok]=np.clip(1-np.abs(d[ok]-ra[n[ok]])/k,0,1);add=np.maximum(add,h*h*k*.25)
        m,ra=C[i];nn=v.reshape(-1,kn,3)-m[:,None];nn=(nn/np.linalg.norm(nn,axis=2,keepdims=True).clip(1e-9)).reshape(-1,3);c=c.copy();c[:,0]*=1-.75*np.clip(add/(k*.18),0,1);R.append((v+nn*add[:,None],f,c))
    return R

def bill(k_=1.,dy=0.):
    """our own beak in the space of the camera (x right, y up, -z ahead; the camera sits between the eyes): two horny blades, a nostril, slate above and bluish below, always there and never sharp"""
    n=70;k=72;s=np.linspace(0,1,n);a=np.arange(k)*2*np.pi/k;O=[]
    for j in(0,1):                                                                           # upper, lower
        L=(.0098,.0093)[j];z=-.0020-(L+.0011)*s;y=-.0011-.0013*s-.0007*s**2.6;h=(.00185,.00112)[j]*(1-s)**(.70,.62)[j]+.00005;w=.00185*(1-s)**(.86,.84)[j]+.00005
        cu=np.cos(a);up=(cu>0)!=bool(j);Y=np.where(up,np.sign(cu)*np.abs(cu)**1.15*h[:,None],-.02*h[:,None]*(1-2*j));X=np.sin(a)*np.abs(np.sin(a))**.10*w[:,None]*(1-.16*(up*np.abs(cu)))
        V=np.stack([X,y[:,None]+Y-j*.00013*(1-s[:,None])**.5+(1-j)*.00002,np.repeat(z[:,None],k,1)],-1);i=np.arange(n*k).reshape(n,k);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)
        no=np.exp(-(((s[:,None]-.17)/.055)**2+((np.abs(cu)-.52)/.22)**2)*1.2)*up*(1-j);V[...,0]*=1-.30*no;C=np.stack([np.maximum(no,.85*np.exp(-((np.abs(cu)*h[:,None])/.00016)**2)*np.clip(1.15-s[:,None],0,1)),np.repeat(s[:,None],k,1),np.full((n,k),float(j))],-1);O.append((V.reshape(-1,3),F,C.reshape(-1,3)))
    v,f,c=join(O);v=v*[k_,k_,1.]+[0,dy,0];g=NT('horn');q=g('SeparateColor',Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]);no,t,lo=q.outputs;p=g('TexCoord').outputs['Object'];nz=g.noise(p,900.,4,.6);b=g.mix(g.ramp(t,.10,.75),(.046,.055,.070),(.013,.014,.018));b=g.mix(lo,g.mix(1.,b,(.62,.60,.58),'MULTIPLY'),b);b=g.mix(1.,b,g.mix(nz,(.80,)*3,(1.18,)*3),'MULTIPLY');b=g.mix(no,b,(.004,.004,.005))
    d=g('BsdfPrincipled',Base_Color=b,Roughness=g.mix(nz,(.44,)*3,(.62,)*3),Normal=g.bump(nz,.00005));d.inputs['Specular IOR Level'].default_value=.30;return mesh('bill',v,f,g.done(d),col=c[f],smooth=True)
EYE=np.array([.00515,0.,.0008]);SK=np.array([0,.0012,.0050]);AX=np.array([.0067,.0074,.0092])
def head(n=2600,seed=21):
    """our own face, as only still water shows it: skull in short plumage swept back from the beak, dark lores, the broken white ring, two wet eyes. Space of the camera"""
    r=np.random.default_rng(seed);q=spread(int(n*1.1),r);tp=1-.16*np.clip(-q[:,2],0,1)**2;S=q*AX*np.stack([tp,tp,tp*0+1],1)+SK;bl=(np.hypot(S[:,0]/.0015,(S[:,1]+.0012)/.0016)<1)&(S[:,2]<-.0025);ed=np.minimum(*[np.linalg.norm(S-EYE*[k,1,1],axis=1) for k in(1,-1)]);k=(~bl)&(ed>.00262);S,q,ed=S[k],q[k],ed[k];N=q/AX;N/=np.linalg.norm(N,axis=1,keepdims=True)
    D=S-np.array([0,-.0012,-.0046]);D=D-N*(D*N).sum(1,keepdims=True);D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9;fr=np.clip((S[:,2]+.0040)/.0110,0,1);L=.0011+.0027*fr;hy=(S[:,1]+.0010)/.0062+r.normal(0,.05,len(S))+.10*fr
    cr,th,gn=np.array([.36,.315,.022]),np.array([.66,.50,.012]),np.array([.30,.285,.040]);w=np.clip(.5-hy*1.6,0,1)[:,None];col=(cr*(1-fr[:,None]*.5)+gn*fr[:,None]*.5)*(1-w)+th*w
    lo=np.exp(-((S[:,1]+.0004-(S[:,2]+.0040)*.10)/.00060)**2)*np.clip((-.0002-S[:,2])/.0012,0,1)*(np.abs(S[:,0])>.0012);lo=np.maximum(lo,.45*np.exp(-((ed-.00285)/.00016)**2))[:,None];col=col*(1-.90*lo)+np.array([.018,.016,.010])*.9*lo
    vr=np.exp(r.normal(0,.16,len(S)));v,f,c=coat(S,N,D,L*vr,(.0010+.0017*fr)*vr**.6,col,seed,nb=12,seg=4,lift=.13,dark=.72,fray=.09);O=[(v,f,c)];nv=len(v)
    V=[];A=[];LD=[]
    for k in(1,-1):
        e=EYE*[k,1,1];nn=(e-SK)/AX**2;nn=U(nn);x=U(np.cross([0,1.,0],nn));y=np.cross(nn,x);m=4200;a=r.random(m)*6.2832;ra=.00168+.00046*r.random(m)**.9*(1+.18*np.sin(a*2+.6)+r.normal(0,.07,m));dv=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y;front=(dv@np.array([0,0,-1.]));keep=~((front>.90)|((front>.80)&(r.random(m)<.7)));a,ra,dv=a[keep],ra[keep],dv[keep]
        Q=e+dv*ra[:,None]+nn*(.00026-.30*(ra-.0016)[:,None]);v,f,c=down('ring',Q,np.repeat(nn[None],len(Q),0),dv+nn*.10+np.cross(nn,dv)*r.normal(0,.16,len(Q))[:,None],.00058,.00020,np.array([.88,.875,.83])*(1-.22*r.random((len(Q),1))**2),seed+3,seg=3,curl=.22);O.append((v,f+nv,c.clip(.50,1)));nv+=len(v)
        th_=np.linspace(0,1.45,22);ph=np.arange(40)*2*np.pi/40;R_=.00190;c0=e-nn*.00095;P=c0+R_*(np.cos(th_)[:,None,None]*nn+np.sin(th_)[:,None,None]*(np.cos(ph)[None,:,None]*x+np.sin(ph)[None,:,None]*y));i=np.arange(22*40).reshape(22,40)+len(V)*22*40;A.append(np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4));V.append(np.c_[P.reshape(-1,3),np.repeat(th_,40)])
        u_=np.arange(12)*2*np.pi/12;rr=.00164+.03*.0016*np.sin(ph*2+.4);rim=e-nn*.00002+(np.cos(ph)*rr)[:,None]*x+(np.sin(ph)*rr*.96)[:,None]*y;ot=np.cos(ph)[:,None]*x+np.sin(ph)[:,None]*y;tb=.00013*(1+.25*np.sin(ph*9)+.2*np.sin(ph*23+1));LV=rim[:,None]+(np.cos(u_)[None,:,None]*ot[:,None]+np.sin(u_)[None,:,None]*nn)*tb[:,None,None];i=np.arange(480).reshape(40,12);LD.append((LV.reshape(-1,3),np.stack([i,np.roll(i,-1,1),np.roll(np.roll(i,-1,0),-1,1),np.roll(i,-1,0)],-1).reshape(-1,4)))
    v,f,c=[np.concatenate([o[k] for o in O]) for k in range(3)];fe=mesh('face',v,f,plume(),col=c[f],smooth=True)
    g=NT('lid');d=g('BsdfPrincipled',Base_Color=(.045,.043,.042),Roughness=.34);d.inputs['Coat Weight'].default_value=.6;d.inputs['Coat Roughness'].default_value=.12;ld=mesh('lids',np.concatenate([q[0] for q in LD]),np.concatenate([q[1]+480*i for i,q in enumerate(LD)]),g.done(d),smooth=True)
    V=np.concatenate(V);A=np.concatenate(A);t=V[:,3:4];ic=np.clip((t-.62)/.10,0,1)*np.clip((1.02-t)/.10,0,1);g=NT('eyeball');b=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];d=g('BsdfPrincipled',Base_Color=b,Roughness=.35);d.inputs['Coat Weight'].default_value=1.;d.inputs['Coat Roughness'].default_value=.01;d.inputs['Coat IOR'].default_value=1.376;ey=mesh('eyes',V[:,:3],A,g.done(d),col=(np.array([.004,.003,.003])*(1-ic)+np.array([.060,.026,.014])*ic)[A],smooth=True);hv,hf,hm=hide([(SK+[0,.0001,.0006],np.eye(3),AX*[.86,.90,.90])]);return [fe,ey,ld,mesh('skull',hv,hf,hm,smooth=True)]
def trousers(H,B,fw,n=520,seed=11):
    """the short plumage of the shank: small soft feathers in rows down the leg, each over the next, loose at the tips, the last of them closing round the bare leg. H: tops of the legs, B: where each foot stands"""
    O=[];nv=0
    for i,(h,b) in enumerate(zip(H,B)):
        d=U(b-h);x=U(np.cross(d,U(fw)));y=np.cross(d,x);r=np.random.default_rng(seed+i);u=(np.arange(n)+.5)/n;u=(u**.92+r.normal(0,.012,n)).clip(0,1);a=np.arange(n)*2.399963+r.normal(0,.30,n);R_=lambda q:.00066+.0031*np.clip(1-q,0,1)**.78;dr=(R_(u+.02)-R_(u-.02))/.04/.0118;ra=R_(u)*(1+.05*np.sin(2*a+1.3*i)+.04*np.sin(3*a+u*7))
        e=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y;S=h+d*(-.0092+.0118*u)[:,None]+e*ra[:,None];N=e-d*dr[:,None];N/=np.linalg.norm(N,axis=1,keepdims=True);D=d+e*dr[:,None]+np.cross(d,e)*r.normal(0,.10,(n,1))
        gu=1+.22*np.sin(2*a+1.9*i+u*5)+.14*np.sin(5*a-u*9+i);c=np.array([.43,.415,.365])*(1-.16*u[:,None])*(.90+.10*gu[:,None])*r.normal(1,.09,(n,1)).clip(.75,1.25)+np.array([.03,.022,-.03])*(u[:,None]>.55);v,f,k=coat(S,N,D,.0040*(1-.46*u)*gu,.0023*(1-.42*u)*gu**.5,c,seed+i,nb=24,seg=6,lift=.11+.10*np.clip(gu-1,0,1).mean(),dark=.42,fray=.30,wide=.80);O.append((v,f+nv,k));nv+=len(v)
        m=5200;u=r.random(m)**.7;a=r.random(m)*6.2832;e=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y;S=h+d*(-.0070+.0108*u)[:,None]+e*R_(u)[:,None];v,f,k=down('t',S,e*.25,d+e*r.normal(.10,.10,m)[:,None]+np.cross(d,e)*r.normal(0,.25,(m,1)),.0030*(1-.35*u),.00006,np.array([.46,.445,.40])*(.6+.5*r.random((m,1))),seed+i,curl=.5);O.append((v,f+nv,k));nv+=len(v)      # the down that stands between them
    return [np.concatenate([o[k] for o in O]) for k in range(3)]
def tops(twig,fw,up,side,R,gap=.0215,lift=(0.,0.),seed=5):
    """the two ends of each leg (as feet() sets them): foot end and heel"""
    B=[];H=[]
    for i,(d,dx) in enumerate(((-1,.0014),(1,.0006))): b=np.asarray(twig)+U(side)*(d*gap/2+dx)+U(up)*(R+.00075+lift[i]*.0016);B.append(b);H.append(b+U(up)*.0118-U(fw)*.0082-U(side)*d*.0020)
    return H,B

def torso(n=1500,seed=31):
    """neck, breast and shoulder as they hang below and behind the head (space of the head): yellow bib, white middle, grey flanks, olive back"""
    O=[];nv=0;HP=[]
    for j,(c,ax,a,b,h,m,L) in enumerate((((0,-.0245,.0205),(0,.62,-.50),.0290,.0190,.0180,n,.0062),((0,-.0076,.0112),(0,.66,-.52),.0148,.0095,.0100,n*4//5,.0050))):
        c=np.array(c);ax=U(np.array(ax,float));up=U(np.array([0,.0,1.])-ax*ax[2]);sd=np.cross(up,ax);r=np.random.default_rng(seed+j);q=spread(m,r);M=np.stack([ax,sd,up]);S=(q*[a,b,h]*.95)@M+c;N=q/[a,b,h];N/=np.linalg.norm(N,axis=1,keepdims=True);N=N@M;D=-ax-N*(N@-ax)[:,None];D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9
        back=np.clip((q[:,2]-.05)/.30+r.normal(0,.10,m),0,1)[:,None];bib=np.clip(((S[:,1]+.0128)/.0030)+r.normal(0,.16,m),0,1)[:,None]*(1-back);fl=np.clip((np.abs(q[:,1])-.35)/.35,0,1)[:,None];col=(np.array([.50,.485,.445])*(1-fl)+np.array([.29,.29,.275])*fl)*(1-bib)+np.array([.62,.47,.012])*bib;col=col*(1-back)+np.array([.25,.245,.040])*back
        ok=~((np.linalg.norm((S-SK)/AX,axis=1)<1.24)&(S[:,2]<.0026)&(S[:,1]>-.0026-.20*(S[:,2]+.002)));S,N,D,col=S[ok],N[ok],D[ok],col[ok]                    # nothing of the neck lies over the cheek
        vr=np.exp(r.normal(0,.20,len(S)));v,f,k=coat(S,N,D,L*vr,L*.72*vr**.5,col*(1+r.normal(0,.10,(len(S),1))),seed+j,nb=22,lift=.10,dark=.66,fray=.10);O.append((v,f+nv,k));nv+=len(v);HP.append((c,M,np.array([a,b,h])*(.98-.10*j)))
    v,f,k=[np.concatenate([o[i] for o in O]) for i in range(3)];return [mesh('torso',v,f,bpy.data.materials.get('plume') or plume(),col=k[f],smooth=True),mesh('hide',*hide(HP),smooth=True)]

def hide(parts,k=.90,col=(.10,.085,.030)):
    """bare skin under the plumage: parts = (centre, three axes as rows, half axes); it ends the light that would wander on between hundreds of barbs"""
    V=[];F=[];n=0;t=np.linspace(0,np.pi,25);p=np.arange(36)*2*np.pi/36;q=np.stack([np.cos(t)[:,None]*np.ones(36),np.sin(t)[:,None]*np.cos(p),np.sin(t)[:,None]*np.sin(p)],-1).reshape(-1,3);i=np.arange(25*36).reshape(25,36);f=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)
    for c,M,a in parts: V.append((q*np.asarray(a)*k)@np.asarray(M)+c);F.append(f+n);n+=len(q)
    m=bpy.data.materials.get('hide')
    if m is None: g=NT('hide');m=g.done(g('BsdfDiffuse',Color=col))
    return np.concatenate(V),np.concatenate(F),m

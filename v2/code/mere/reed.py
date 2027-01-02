"""reed.py - in off the open water of Erhai into the winter reeds: stems whip past, the bird takes hold of a stalk, the stalk gives under it, and right in front hangs a plume with the sun in it.
Behind it the glitter of the lake is only discs of light and the mountain only a soft wall. Every plume is built branch by branch, spikelet by spikelet, each with its silk."""
import film as f
from film import *
from close import ease
from weed import Grass,rot_to
from glint import Sparks
E_=lambda k,d:float(os.environ.get(k,d))
VH=math.radians(E_('VA',241));FW,RT=np.array([math.sin(VH),math.cos(VH),0.]),np.array([math.cos(VH),-math.sin(VH),0.]);UP=np.array([0,0,1.]);S0=np.array([5165.,3385.]);EZ=1.75;C0=np.r_[S0,LAKE+EZ];TP=1.30                                                        # TP: the moment the feet close on the stalk
A=lambda a,b,z=0.: C0+FW*a+RT*b+UP*z
LEE=math.atan2(RT[1]*.85+FW[1]*-.5,RT[0]*.85+FW[0]*-.5)                                      # the wind off the mountain lays blades and plumes over to one side
class Reeds(Grass):
    """rows: (target of the plume's middle or None, root or None, culm height, azimuth and lean, nod, plume length, density of silk)"""
    def __init__(s,rows,seed=5,name='reedbed',thick=1.,snap=.22):
        s.r=r=np.random.default_rng(seed);s.V,s.F,s.K,s.U,s.X,s.A,s.uv,s.col=[],[],[],[],[],[],[],[];s.n=0;s.ax=[];N=120;g=np.linspace(0,1,N)
        for j,(tg,root,h,az,lean,nod,hl,ds) in enumerate(rows):
            L=h+hl;u=g;us=min(h/L,.9995);ph=az+.18*np.sin(u*3+r.random()*6);th=lean*(.35+.9*u*u)+nod*np.clip((u-us*.985)/(1-us*.985),0,1)**1.25;d=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],1)
            kn=np.arange(.10+r.random()*.1,us*.97,.155/L);kn=kn+r.normal(0,.012,len(kn))/L
            for k in kn: d+=(u>k)[:,None]*r.normal(0,.013,3)
            d/=np.linalg.norm(d,axis=1,keepdims=True);P=np.r_[np.zeros((1,3)),np.cumsum(d[:-1]*L/(N-1),0)];i_=int((us+.5*(1-us))*(N-1));P=P+(tg-P[i_] if tg is not None else root);s.ax.append((P,d,L));tone=r.uniform(.78,1.12)*np.array([(.50,.40,.235),(.45,.36,.21),(.54,.45,.29),(.42,.35,.22)][r.integers(0,4)])
            s.at=lambda v,P=P: np.stack([np.interp(v,g,P[:,i]) for i in range(3)],-1);s.dr=lambda v,d=d: np.stack([np.interp(v,g,d[:,i]) for i in range(3)],-1)
            m=150;v=np.linspace(0,us+.96*(1-us),m);R_=np.where(v<us,(.0040-.0022*v/us)*thick,.0017*(1-(v-us)/(1-us))**1.1+.00025);kb=sum(np.exp(-((v-k)*L/.006)**2) for k in kn);R_=R_*(1+.22*np.minimum(kb,1));a=np.arange(9)*2*np.pi/9;o=np.stack([np.cos(a)*R_[:,None],np.sin(a)*R_[:,None],0*R_[:,None]*a],-1);o=rot_to(s.dr(v)[:,None],o);i=np.arange(m*9).reshape(m,9)
            s.add(j,np.repeat(v,9),o.reshape(-1,3),np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4),np.stack([np.tile(a*.6,m),np.repeat(v*L*2.2,9)],1),np.repeat(tone*(1-.45*np.minimum(kb,1))[:,None],9,0),.06)
            sd=r.random()*6.28
            for q,k in enumerate(kn):
                if k>us*.30 and r.random()<.80: s.blade(j,k,L,tone,sd+q*math.pi+r.normal(0,.3),r.random()<snap)
            if hl>.05: s.plume(j,us,hl,L,tone,ds,38 if ds>.45 else 26)
        s.V=np.concatenate(s.X);s.K=np.concatenate(s.K);s.U=np.concatenate(s.U);s.A=np.concatenate(s.A);n=len(rows);s.L=np.array([a[2] for a in s.ax]);s.w=r.uniform(4.2,7.4,n)*np.sqrt(2.1/s.L);s.ph=r.random((n,4))*6.28;s.am=r.uniform(.6,1.4,(n,2));s.C=np.empty_like(s.V);s.T=np.empty_like(s.V);s.near=np.array([np.linalg.norm((a[0][-20]-C0)[:2]) for a in s.ax])
        for j,(P,d,L) in enumerate(s.ax): k=s.K==j;x=s.U[k];s.C[k]=np.stack([np.interp(x,g,P[:,i]) for i in range(3)],1);s.T[k]=np.stack([np.interp(x,g,d[:,i]) for i in range(3)],1)
        F=np.concatenate(s.F);s.o=mesh(name,s.pts(0.),F,s.mat(),uv=np.concatenate(s.uv)[F],col=np.concatenate(s.col)[F],smooth=True);print('reeds',n,'vertices',len(s.V),flush=True)
    def blade(s,j,k,L,tone,az0,broken):
        """a winter leaf: sheath round the culm, collar, then the blade; the wind has turned most of them to the lee, tips are split and gone"""
        r=s.r;m=60;l=r.uniform(.20,.46);w=r.uniform(.0040,.0088);t=np.linspace(0,1,m);lee=LEE+r.normal(0,.55);daz=(lee-az0+math.pi)%(2*math.pi)-math.pi;az=az0+daz*np.clip(t*2.6,0,1)*r.uniform(.6,1.)+r.normal(0,.5)*t+.12*np.sin(t*8+r.random()*6)
        el=r.uniform(.70,1.15)-r.uniform(.5,1.9)*t**r.uniform(.9,1.7)+r.normal(0,.12)*np.sin(t*r.uniform(5,10)+r.random()*6)-((r.uniform(1.,2.1)*np.clip((t-r.uniform(.25,.7))/.02,0,1)) if broken else 0.)
        D=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],1);P=np.r_[np.zeros((1,3)),np.cumsum(D[:-1]*l/(m-1),0)];tw=r.normal(0,.5)+r.normal(0,2.1)*t**1.4;X=np.cross(D,UP);X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9;Y=np.cross(X,D);S=X*np.cos(tw)[:,None]+Y*np.sin(tw)[:,None];Q=np.cross(D,S);cut=r.uniform(.72,1.);wd=w*np.minimum(1,.55+3*t)*np.clip(1-(t/cut)**2.4,.0,1)**.75*(1+.06*np.sin(t*31+r.random()*6));fo=r.uniform(.12,.55)
        c=np.linspace(-1,1,9);rag=1+.0*c;o=(P[:,None]+S[:,None]*(c*wd[:,None])[...,None]*(1-.3*fo)+Q[:,None]*((np.abs(c)**1.3*fo-.10*(np.abs(c)<.1))*wd[:,None])[...,None]).reshape(-1,3);i=np.arange(m*9).reshape(m,9);co=tone*r.uniform(.55,1.05)*(np.array([.98,.97,.95]) if r.random()<.6 else np.array([.84,.88,.95]));e=np.clip((t-.45)/.55,0,1)[:,None]*r.random();cc=co*(1-e*.5);st=1+.10*np.cos(c*22)[None,:]
        s.add(j,k,o,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),np.stack([np.tile(c*.9,m),np.repeat(t*l*2.2,9)],1),(cc[:,None]*st[...,None]).reshape(-1,3),.42,np.repeat(t**1.6,9))
    def tube(s,P,R,sides=3):
        """many thin curves at once: P (m,k,3), R (m,k)"""
        m,k=P.shape[:2];T=np.gradient(P,axis=1);T/=np.linalg.norm(T,axis=2,keepdims=True)+1e-12;X=np.cross(T,np.array([.31,.22,.92]));X/=np.linalg.norm(X,axis=2,keepdims=True)+1e-12;Y=np.cross(T,X);a=np.arange(sides)*2*np.pi/sides;o=P[:,:,None]+R[:,:,None,None]*(X[:,:,None]*np.cos(a)[:,None]+Y[:,:,None]*np.sin(a)[:,None]);i=np.arange(k*sides).reshape(k,sides);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);return o.reshape(-1,3),(F[None]+np.arange(m)[:,None,None]*k*sides).reshape(-1,4)
    def plume(s,j,us,hl,L,tone,ds,nb=38):
        """panicle: thirty-odd branches in loose whorls, combed over to the lee; twigs along them; on every twig dark narrow spikelets, and out of each a brush of silk that holds the light"""
        r=s.r;lee=np.array([math.cos(LEE),math.sin(LEE),0]);x0=np.sort(r.random(nb)**1.15)*.94;SP,SD,SV,SA=[],[],[],[];TW,TWv,TWa=[],[],[]
        for x in x0:
            v=us+(1-us)*x;T=s.dr(v);a=r.random()*6.28;out=rot_to(T,np.array([math.cos(a),math.sin(a),0.]));l=hl*(.62-.44*x)*r.uniform(.55,1.15);n=12;t=np.linspace(0,1,n);d=T*r.uniform(.85,1.2)+out*r.uniform(.25,.6)+lee*.22;d/=np.linalg.norm(d);P=l*(d*t[:,None]+(lee*r.uniform(.20,.50)-UP*r.uniform(.10,.42))*(t**2)[:,None])+np.cumsum(r.normal(0,.0006,(n,3)),0)*t[:,None];o,F=s.tube(P[None],(.00042*(1-.75*t))[None],4);s.add(j,v,o,F,np.zeros((len(o),2)),tone*.8,.10,np.repeat(np.linalg.norm(P,axis=1)/hl,4))
            for q in np.arange(.10,1.,.052*(.27/hl)*.62/ max(.62-.44*x,.18)*.8):
                p=np.array([np.interp(q,t,P[:,i]) for i in range(3)]);D=np.array([np.interp(q,t,np.gradient(P[:,i])) for i in range(3)]);D/=np.linalg.norm(D);e=r.normal(0,1,3);e-=D*(e@D);e/=np.linalg.norm(e);dd=D*r.uniform(.6,1.1)+e*r.uniform(.3,.75)+lee*.15-UP*.12;dd/=np.linalg.norm(dd);tl=l*r.uniform(.07,.20)*(1.1-.6*q)+.006;TT=p+tl*np.linspace(0,1,4)[:,None]*dd-UP*(np.linspace(0,1,4)**2)[:,None]*tl*.2;TW.append(TT);TWv.append(v);TWa.append(np.linalg.norm(p)/hl);ns=1+int(tl/.0065)
                for z in np.linspace(.25,1.,ns): SP.append(p+dd*tl*z-UP*z*z*tl*.2);y=dd+r.normal(0,.30,3);SD.append(y/np.linalg.norm(y));SV.append(v);SA.append(np.linalg.norm(p)/hl)
        TW=np.array(TW);o,F=s.tube(TW,np.full(TW.shape[:2],.00013),3);s.add(j,np.repeat(TWv,12),o,F,np.zeros((len(o),2)),tone*.8,.2,np.repeat(TWa,12))
        SP,SD,SV,SA=map(np.array,(SP,SD,SV,SA));n=len(SP);l=r.normal(.0112,.0016,n);t=np.linspace(0,1,5);bow=r.normal(0,.08,(n,3));P=SP[:,None]+(l[:,None]*t)[...,None]*SD[:,None]+(l[:,None]*t**2)[...,None]*bow[:,None];R_=np.array([.00014,.00042,.00040,.00024,.00004])[None]*r.uniform(.7,1.2,(n,1));o,F=s.tube(P,R_,4);cs=np.array([.235,.150,.112])*r.uniform(.55,1.4,(n,1));s.add(j,np.repeat(SV,20),o,F,np.tile(np.c_[np.tile([0,.3,.6,.9],5),np.repeat(t,4)],(n,1)),np.repeat(cs,20,0),.30,np.repeat(SA,20))
        nh=max(1,int(E_('PH',12)*ds));b=np.repeat(np.arange(n),nh);b=b[r.random(len(b))<np.interp(SV[b],[us,1],[.95,.7])];m=len(b);z=r.uniform(.15,.75,m);p=SP[b]+SD[b]*(l[b]*z)[:,None];e=r.normal(0,1,(m,3));e-=SD[b]*(e*SD[b]).sum(1,keepdims=True);e/=np.linalg.norm(e,axis=1,keepdims=True);d=SD[b]*r.uniform(.6,1.1,(m,1))+e*r.uniform(.25,.95,(m,1))+lee*.18;d/=np.linalg.norm(d,axis=1,keepdims=True);hlg=r.uniform(.0070,.0135,m);t=np.linspace(0,1,3);P=p[:,None]+(hlg[:,None]*t)[...,None]*d[:,None]+(hlg[:,None]*t*t)[...,None]*(r.normal(0,.22,(m,3))-UP*.10)[:,None];R_=r.uniform(.000085,.000135,(m,1))/max(ds,.2)**.5*(1-.7*t);o,F=s.tube(P,R_,3);q_=np.clip(SA[b]*1.15,0,1)[:,None];ch=(np.array([.46,.37,.30])*(1-q_)+np.array([.95,.91,.85])*q_)*r.uniform(.66,1.08,(m,1))*r.uniform(.74,1.06);s.add(j,np.repeat(SV[b],9),o,F,np.zeros((len(o),2)),np.repeat(ch,9,0).clip(0,.95),.70,np.repeat(SA[b],9))
        s.sil=getattr(s,'sil',[]);s.sil.append((j,n,m))
    def warp(s,K,U,T,O,A_,t):
        q=max(t-TP,0.);g_=s.gust(t);kick=np.exp(-((s.near-.2)/1.3)**2)*.055*math.exp(-1.2*q)*(q>0);a=s.am;ph=s.ph;w=s.w
        bx=(s.L/2.)*(a[:,0]*g_*(.020*np.sin(w*.55*t+ph[:,0])+.010*np.sin(w*t+ph[:,1])+.040*g_)+kick*np.sin(w*1.05*q));by=(s.L/2.)*(a[:,1]*g_*(.010*np.sin(w*.6*t+ph[:,2])+.006*np.sin(w*1.1*t+ph[:,3]))+kick*.6*np.sin(w*.95*q))
        D=bx[K,None]*np.array([math.cos(LEE),math.sin(LEE),0])+by[K,None]*FW;W_=np.cross(T,D*(1.8*U**.8/s.L[K])[:,None]);z=A_.clip(0,1.3);fl=(.0070*np.sin(6.1*t+ph[K,0]+5*z)+.0034*np.sin(13.*t+ph[K,1]+9*z))*z*(.5+g_);return D*(U**1.8)[:,None]+O+np.cross(W_,O)+(RT*.8+UP*.6)*fl[:,None]
    gust=staticmethod(lambda t:.5);halo=E_('HA',6.2)
class Silk:
    """fluff shaken out of the plumes: a seed on its brush of hairs, each on its own way with the wind"""
    def __init__(s,src,n,seed=8):
        r=np.random.default_rng(seed);s.t0=np.where(r.random(n)<.6,TP+r.exponential(.22,n),r.uniform(-1.5,3.,n));k=r.integers(0,len(src),n);s.p=src[k]+r.normal(0,.05,(n,3));s.v=np.outer(r.uniform(.25,.75,n),np.array([math.cos(LEE),math.sin(LEE),0]))+r.normal(0,.13,(n,3))+UP*r.uniform(-.05,.18,n)[:,None];s.f=r.uniform(.6,2.2,(n,3));s.q=r.random((n,3))*6.28;s.spin=r.normal(0,2.2,n);V,F=[],[];m=0
        for i in range(n):
            nh=r.integers(14,26);d=r.normal(0,1,(nh,3));d[:,2]=np.abs(d[:,2])*.8+.2;d/=np.linalg.norm(d,axis=1,keepdims=True);l=r.uniform(.004,.009,nh);t=np.linspace(0,1,4);P=(l[:,None]*t)[...,None]*d[:,None]+(l[:,None]*t*t)[...,None]*r.normal(0,.3,(nh,3))[:,None];o,f_=Reeds.tube(s,P,np.full((nh,4),.00007)*(1-.6*t),3);V.append(o);F.append(f_+m);m+=len(o)
        s.k=np.concatenate([np.full(len(v),i) for i,v in enumerate(V)]);s.V=np.concatenate(V);g=NT('silk');mm=g('MixShader');mm.inputs[0].default_value=.6;g.put(mm.inputs[1],g('BsdfPrincipled',Base_Color=(.80,.74,.64),Roughness=.5));g.put(mm.inputs[2],g('BsdfTranslucent',Color=(.92,.84,.70)));s.o=mesh('silk',s.pts(0.),np.concatenate(F),g.done(mm),smooth=True)
    def pts(s,t):
        q=np.maximum(t-s.t0,0.);p=s.p+s.v*q[:,None]*(.35+.65*(1-np.exp(-q*3)))[:,None]+.05*np.sin(s.f*q[:,None]*3+s.q)*np.minimum(q,1)[:,None]-np.where(q<=0,50.,0.)[:,None]*UP;a=s.spin*t+s.q[:,0];c,d=np.cos(a)[s.k],np.sin(a)[s.k];v=s.V;return p[s.k]+np.stack([v[:,0]*c-v[:,2]*d,v[:,1],v[:,0]*d+v[:,2]*c],1)
    def update(s,t): morph(s.o,s.pts(t-.5/24),s.pts(t+.5/24),int(round(t*24)))
def path(t):
    """along the line of flight: metres still to go, then the stalk that swings under the bird"""
    q=max(TP-t,0.)/TP;u=max(t-TP,0.);go=5.6*q**1.55;sw=.095*math.exp(-1.0*u)*math.sin(5.4*u);return -go+sw,-.62*q**1.7*math.sin(1.2+2.6*q)+.034*math.exp(-.9*u)*math.sin(4.7*u+.3)-.010*(u>0),(-.34*q**1.2+.30*math.sin(math.pi*min(q*1.6,1.))**2*.45)-.055*(1-math.exp(-5*u))*(1 if u>0 else 0)+.020*math.exp(-1.3*u)*math.sin(10.8*u)
def reed_shot():
    Q=os.environ.get('QUICK');sky('syferfontein_18d_clear_puresky',234);GULLY[0]=True;WALLD[0]=E_('WD',1.);RAG[0]=1.;SPOTS[0]=1.;basin();r=np.random.default_rng(int(E_('RS',4)))
    if not Q: buildings(2300,1500,4300,skip=lambda x,y:bil(lakesd,x,y,10.)<60);shore(3900,2300,1700,var=E_('SV',.85));forest((-4200,-2500,-300,4500),1/170.)
    ha=math.atan2(FW[1],FW[0]);sd=FW*math.cos(.122)-RT*math.sin(.122);sea=Sea(heading=ha,half=34,con=(.62,.40,.08,1.6),calm=tuple((*(S0+sd[:2]*q),ha+math.pi/2+e,l,w,k) for q,e,l,w,k in((21.,.16,13,2.4,.34),(37.,-.10,22,3.8,.22),(70.,.07,48,8.,.16)))+tuple((*(S0+FW[:2]*a_+RT[:2]*b_),ha+math.pi/2+e,l,w,k) for a_,b_,e,l,w,k in((9.5,-3.4,.2,2.6,3.2,.24),(13.5,4.6,-.15,3.6,3.6,.26),(20.,-7.2,.1,4.4,4.6,.28),(23.,8.4,-.1,5.,5.,.30))));rows=[]
    def hero(a,b,z,lean,nod,hl,az=LEE,ds=1.): rows.append((A(a,b,z),None,1.62+z,az+r.normal(0,.15),lean,nod,hl,ds))
    hero(1.10,-.055,.045,.125,1.0,.27);hero(1.42,.33,.10,.17,.78,.24);hero(1.62,-.40,-.05,.15,1.08,.25);hero(2.0,.05,-.10,.13,.85,.22,ds=.5);hero(2.3,.62,.14,.16,.65,.26,ds=.5);hero(2.5,-.72,.12,.18,.95,.24,ds=.5)
    for a,b,z,h in((-.75,.30,.02,.24),(-1.6,-.34,.10,.22),(-2.3,.42,-.02,.25),(-3.1,-.30,.05,.2),(.42,.36,-.13,.22),(.55,-.42,.02,.24)): hero(a,b,z,.08,.9,h,ds=.35)          # only streaks and veils
    def clumps(n,a0,a1,per,rad,gap):
        """reeds stand in stools: a dozen stalks from one root, then open water"""
        P=[]
        while n>0:
            a=a0+(a1-a0)*r.random()**1.1;an=r.uniform(-27,27);b=a*math.tan(math.radians(an));an+=7.                    # an: 0 = under the sun
            if (abs(b)<.17*a and a<3) or r.random()<gap*math.exp(-(an/6.)**2): continue
            m=r.integers(*per);q=r.normal(0,rad,(m,2))*[1,1.5];P.append(np.c_[a+q[:,0],b+q[:,1]]);n-=1
        return np.concatenate(P)
    for a,b in clumps(int(E_('N1',8)),1.9,5.6,(2,6),.16,.8):
        if a<1.5 or abs(b)<.10*a: continue
        k=r.random();rows.append((None,np.r_[A(a,b)[:2],LAKE-.05],r.normal(1.60,.2)*(.55 if k<.12 else 1),LEE+r.normal(0,.6),r.uniform(.03,.16),r.uniform(.6,1.25),0. if k<.25 else r.uniform(.16,.27),.25))
    V8=[Reeds([(None,np.zeros(3),r.uniform(1.45,2.0),LEE+r.normal(0,.5),r.uniform(.04,.18),r.uniform(.6,1.25),0. if i in(2,6) else r.uniform(.16,.27),.22)],60+i,f'reed{i}',1.45,.07).o for i in range(8)];P=clumps(int(E_('N2',34)),5.6,30.,(5,19),.30,.85);w=r.integers(0,8,len(P));print('far reeds',len(P))
    for i,o in enumerate(V8): k=w==i;q=S0+P[k,:1]*FW[:2]+P[k,1:]*RT[:2];o.data.materials[0].name=f'straw{i}';instances(o,np.c_[q,np.full(k.sum(),LAKE-.05)],r.normal(0,.45,k.sum()),r.uniform(.72,1.08,k.sum())*np.where(np.abs(P[k,1]/P[k,0]+.12)<.10,.80,1.),f'farreed{i}',.05,r)
    n1=f.noise1;R=Reeds(rows);R.gust=lambda t:.55+.22*n1(t,9,.35)+.75*ease(t,2.0,2.5)*(1-.5*ease(t,2.9,3.5))+(1.15*ease(t,4.3,4.9)*(1-.6*ease(t,5.6,7.)) if t>4.3 else 0.);H1=R.ax[0][0][-14];src=np.concatenate([q[0][-26:-2] for q in R.ax[:6]]);sk=Silk(src,int(E_('NS',46)));import birds;G,v0=birds.flock(7,4,'gull') if not Q else ([],None);off=[(52+17*i+r.normal(0,5),r.normal(4,9),r.uniform(1.,9.),r.normal(1.5,1.5)) for i in range(7)]
    # the long version: a second gust, a glance at the gulls far out, then off the stalk and away over the reeds into the light. seconds, on, to the right, up
    from scipy.interpolate import PchipInterpolator
    XK=PchipInterpolator((3.75,4.3,4.75,5.35,5.52,5.70,6.0,6.6,7.4,8.4,9.6),np.array([(0,0,0),(0,0,0),(.05,.035,-.025),(.045,.03,-.02),(.03,.03,-.055),(.14,.05,.06),(1.0,.15,.36),(4.0,.10,.62),(9.6,-1.0,.72),(18.6,-2.9,.60),(30.5,-4.4,.62)]))
    YK=PchipInterpolator((3.75,3.88,4.35,4.48,5.1,5.24,5.6,6.1,7.0,7.9,8.1,9.6),np.array([(0,0),(-3.6,.8),(-3.4,.6),(-8.4,-.7),(-8.8,-.6),(-3.2,-.4),(-3.6,.4),(-5.,-2.2),(-8.5,-2.6),(-6.,-2.0),(-10.,-1.2),(-11.,-1.0)]));wg=lambda t:ease(t,5.7,6.3)
    def cam(t):
        a,b,z=path(t);x=XK(min(t,9.6)) if t>3.75 else (0.,0.,0.);w=wg(t);return cam0(t)+FW*x[0]+RT*(x[1]+w*.10*n1(t,21,.9))+UP*(x[2]+w*(.05*abs(math.sin(math.pi*t/.34))+.06*n1(t,22,.8)))
    def cam0(t): a,b,z=path(t);return A(a+.004*n1(t,1,.7),b+.004*n1(t,2,.6),z+.003*n1(t,3,.8))
    def look(t):
        yaw=math.radians(E_('YW',-1.2)+5.*(1-ease(t,.15,1.05))-1.6*ease(t,1.32,1.46)+5.2*ease(t,2.34,2.48)-1.4*ease(t,3.0,3.1)+.9*n1(t,5,.5)+(float(YK(min(t,9.6))[0])+wg(t)*.8*n1(t,23,.8) if t>3.75 else 0.));p=math.radians(E_('PT',4.2)-4.*(1-ease(t,.2,1.1))+3.*ease(t,.95,1.25)*(1-ease(t,1.3,1.55))-.9*ease(t,2.34,2.48)+.7*n1(t,6,.5)+(float(YK(min(t,9.6))[1])+wg(t)*.7*n1(t,24,.8) if t>3.75 else 0.));return cam(t)+(FW*math.cos(yaw)+RT*math.sin(yaw))*math.cos(p)*5+UP*math.sin(p)*5
    hd=lambda t:float((H1-cam(t))@(look(t)-cam(t))/5)
    FK=PchipInterpolator((4.36,4.75,5.15,5.45,5.8,6.4,7.2,8.2,9.6),(1/1.3,1/22.,1/26.,1/1.35,1/1.6,1/3.2,1/9.,1/20.,1/40.))
    foc=lambda t:1/float(FK(min(t,9.6))) if t>4.36 else max(.4,hd(t)*(1+.55*(1-ease(t,.5,1.25))+.10*ease(t,1.28,1.38)*(1-ease(t,1.45,1.7))-.05*ease(t,1.7,1.8)*(1-ease(t,1.86,2.05))+.03*n1(t,8,.5))+.30*ease(t,2.42,2.75))
    def gp(i,t): a,b,z,vb=off[i];q=S0+FW[:2]*(a+6.5*t)+RT[:2]*(b+vb*t);return (q[0],q[1],LAKE+z+.4*n1(t,40+i,.4))
    def upd(t): sea.update(cam(t),t);R.update(t);sk.update(t);(None if Q else birds.flap(G,v0,t,gp))
    R.dk=None
    apply(vis=E_('LV',24000),H=460,gain=.8,glow=.5,mist=(16,12000));sh=f.Shot(cam,look,E_('LN',50),lambda t:.05*(1-ease(t,.3,1.2))*math.sin(4*t)-.02+.035*math.exp(-1.*max(t-TP,0))*math.sin(4.7*max(t-TP,0))+.02*ease(t,2.34,2.48)+.008*n1(t,7,.5)+(0. if t<5.6 else -.13*math.sin(math.pi*ease(t,5.8,7.6))+.10*math.sin(math.pi*ease(t,7.4,9.6))),upd,dof=(foc,E_('FN',2.2)),dur=3.7,shut=.4,ring=(.024,.0140));sh.glint=Sparks(sea,(S0,FW[:2],RT[:2]));return sh

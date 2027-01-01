"""perch.py - the very first look: the eye opens on its own two feet round a ginkgo twig, the street soft and golden six metres below. A toe takes a new hold, the feathers are shaken into place,
then the head goes up into the light, where wake.py's first shot begins"""
from lib import *
from scipy.ndimage import gaussian_filter1d
from close import tube,Hero
import bird
_G={}
def fuzz(P,f,seed=0,oct=4,gain=.55):
    """smooth noise in space, about -1..1"""
    from scipy.ndimage import map_coordinates
    if seed not in _G: _G[seed]=np.random.default_rng(seed).normal(size=(48,48,48))
    o=np.zeros(len(P));a=1.;t=0.
    for i in range(oct): o+=a*map_coordinates(_G[seed],(P*f+i*17.3).T%48,order=1,mode='grid-wrap');t+=a*a;a*=gain;f=f*2.03
    return o/math.sqrt(t)/1.6
def bark():
    """a twig of three or four winters: thin grey skin over brown, split lengthwise, corky dots"""
    g=NT('perchbark');c=g('SeparateColor',Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]);cr,le=c.outputs[0],c.outputs[1];p=g('TexCoord').outputs['Object'];M=g.math;n=g.noise(p,420.,5,.62);n2=g.noise(p,2600.,4,.6);b=g.mix(g.ramp(n,.36,.64),(.098,.069,.053),(.215,.172,.146));b=g.mix(M('MULTIPLY',g.ramp(n2,.55,.72),.4),b,(.33,.285,.245));b=g.mix(M('MULTIPLY',cr,.9),b,(.055,.036,.024));b=g.mix(M('MULTIPLY',le,.55),b,(.30,.25,.19));im=lambda k,cs:(lambda i:(setattr(i.colorspace_settings,'name',cs),g('TexImage',_set={'image':i},Vector=g('TexCoord').outputs['UV']).outputs[0])[1])(bpy.data.images.load(f'/home/user/bird-world/v2/ph/tex/bark_willow_02/{k}.jpg',check_existing=True));ph=im('Diffuse','sRGB');bw=g('RGBToBW',Color=ph).outputs[0]                    # the skin itself: a photographed bark, brought to the size of a twig
    ln=g.noise(p,165.,6,.72);lic=M('MULTIPLY',g.ramp(ln,.56,.60),M('ADD',.45,M('MULTIPLY',.55,g.ramp(n2,.36,.60))));flk=g.ramp(g.noise(g.scale(p,(1.,1.,2.2)),120.,6,.75),.585,.600);b=g.mix(.62,b,g.mix(1.,ph,(1.55,1.42,1.30),'MULTIPLY'));b=g.mix(1.,b,g.mix(g.ramp(bw,.03,.22),(.42,.38,.34),(1.12,1.10,1.07)),'MULTIPLY');b=g.mix(1.,b,g.mix(g.noise(p,38.,4,.6),(.66,.64,.62),(1.30,1.26,1.20)),'MULTIPLY');b=g.mix(M('MULTIPLY',flk,.62),b,(.088,.058,.038));b=g.mix(M('MULTIPLY',lic,.86),b,g.mix(g.noise(p,900.,4,.7),(.20,.225,.165),(.47,.49,.40)));b=g.mix(M('MULTIPLY',g.ramp(g.noise(p,310.,4,.7),.655,.675),.8),b,(.42,.30,.055));d=g('BsdfPrincipled',Base_Color=b,Roughness=.86,Normal=g.bump(M('ADD',M('ADD',M('MULTIPLY',n2,.45),M('MULTIPLY',n,.4)),M('SUBTRACT',M('ADD',M('MULTIPLY',bw,3.2),M('MULTIPLY',M('MULTIPLY',lic,g.noise(p,1700.,3,.6)),1.6)),M('MULTIPLY',flk,.7))),.00034));d.inputs['Specular IOR Level'].default_value=.25;return g.done(d)
def twig(T,sd,R,L0=.16,L1=.15,seed=2,leaves=True):
    sd=bird.U(sd);r=np.random.default_rng(seed);n=1500;k=72;s=np.linspace(-L0,L1,n);u=np.array([0,0,1.]);w=np.cross(sd,u);off=lambda q:.007*np.log1p(np.exp((np.abs(q)-.022)/.007))/.05;P=np.asarray(T)+sd*s[:,None]+u*(-.012*np.tanh(s/.006)*off(s)-.020*off(s)**2+.0012*np.sin(s*61.)*np.clip(off(s)*4,0,1))[:,None]+w*(.010*off(s)*np.sin(s*23+1)+.022*off(s)**2)[:,None]
    a=np.arange(k)*2*np.pi/k;sm=lambda q,z:np.interp(s*q+7.,np.arange(64),np.random.default_rng(z).normal(0,1,64));from_=[-.064,-.083,.053,.071,.105,-.120,.0315,-.0355];rad=R*(1.+.16*(s<0)*np.abs(s)/L0-.22*(s>0)*s/L1)*(1+.05*gaussian_filter1d(sm(140,3),40)*2+.045*gaussian_filter1d(sm(420,8),9)+sum(.16*np.exp(-((s-q0)/.0042)**2) for q0 in from_));P=P+(u*gaussian_filter1d(sm(22,5),150)[:,None]*.0030+w*gaussian_filter1d(sm(22,6),150)[:,None]*.0046)*(1-np.exp(-(s/.045)**2))[:,None];Q=[];No=[]
    Tn=np.gradient(P,axis=0);Tn/=np.linalg.norm(Tn,axis=1,keepdims=True);X=np.cross(Tn,u);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(X,Tn);D=(X[:,None]*np.cos(a)[None,:,None]+Y[:,None]*np.sin(a)[None,:,None]);S=np.repeat(s[:,None],k,1);A=np.stack([S.ravel()*.16,np.cos(np.tile(a,n))*R*1.0,np.sin(np.tile(a,n))*R*1.0],1)
    f1=fuzz(A,640.,11,4);crk=np.clip(1-np.abs(f1)/.13,0,1)*np.clip(.6+fuzz(A*[6,1,1],140.,12,2),0,1);B=np.stack([S.ravel(),A[:,1],A[:,2]],1);lump=fuzz(B,95.,13,3);fine=fuzz(B,900.,14,3);rows=np.arange(-L0,L1,.0011);le=np.zeros(n*k)
    for _ in range(420): q0,a0=r.uniform(-L0,L1),r.random()*6.283;d=((S.ravel()-q0)/.00028)**2+(((np.tile(a,n)-a0+np.pi)%6.2832-np.pi)*R/.00050)**2;le=np.maximum(le,np.exp(-d*1.2))
    ang=np.tile(a,n);oval=.00042*np.cos(2*ang+S.ravel()*38.)+.00030*np.cos(3*ang-S.ravel()*71.+1.);pe=fuzz(B*[1,1.6,1.6],210.,23,5);flap=np.clip((pe-.34)/.05,0,1)*np.clip((.62-pe)/.22,0,1);deep=np.clip(1-np.abs(fuzz(A*[2.2,1,1],250.,27,4))/.055,0,1)*np.clip(.2+fuzz(A,90.,28,2)*1.6,0,1);sf=1-.85*np.clip(1.35-np.abs(np.abs(S.ravel()-.0009)-.0115)/.0062,0,1);h=(.00052*lump+oval+.00034*flap)*sf-.0001*(1-sf)+.00012*fine-.00034*crk+.00020*le-.00075*deep*(.4+.6*sf);crk=np.maximum(crk,deep);V=P[:,None]+D*(rad[:,None]+h.reshape(n,k))[...,None];i=np.arange(n*k).reshape(n,k);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);O=[(V.reshape(-1,3),F,np.stack([crk,le,0*le],1))];UV=[np.stack([np.tile(np.arange(k)/k,n),s.repeat(k)/.0135],1)]
    KN=[];CP=[]                                                                              # CP: blunt ends, where the bark is laid on flat instead of being drawn together to a point
    for q0,a0,l in((-.064,3.3,.007),(-.083,.6,.014),(.053,3.6,.006),(.071,.9,.012),(.105,2.0,.009),(-.120,2.4,.012),(.0315,1.15,.0034),(-.0355,2.25,.0042)):                  # short shoots, ringed by every spring they have seen
        j=int(np.interp(q0,s,np.arange(n)));d=X[j]*math.cos(a0)+Y[j]*math.sin(a0);d=bird.U(d+Tn[j]*.25);m=70;t=np.linspace(0,1,m);rr=.00150*(1+.14*np.abs(np.sin(t*l/.0010*np.pi))**.6)*(1.10-.24*t)*np.sqrt(np.clip(1-(np.clip((t-(1-.0016/l))/(.0016/l),0,1))**2.2,1e-6,1));v,f=tube(P[j]+d*(rad[j]*.6+l*t)[:,None],rr,28);v=np.asarray(v);ax_=(v-P[j])@d;c_=P[j]+d*ax_[:,None];v=c_+(v-c_)*(1+.16*fuzz(v,420.,31+j%7,3)+.10*fuzz(v,1500.,15,2))[:,None]+d*(.00030*fuzz(v,620.,16,2)*np.clip((1-ax_/(rad[j]*.6+l))/.06,0,1))[:,None];O.append((v,f,np.tile([.35,.1,0],(len(v),1))));uk=np.stack([np.arange(len(v))%28/28.,np.arange(len(v))//28*(l/m/.0135)+q0*77],1);e1=bird.U(np.cross(d,[.3,.2,1.]));e2=np.cross(d,e1);cap=np.arange(len(v))//28>m*.80;CP.append((sum(len(o_[0]) for o_ in O[:-1]),cap,np.stack([(v-P[j])@e1,(v-P[j])@e2],1)/.0135*.5+.5));UV.append(uk);KN.append((P[j]+d*(rad[j]*.6+l),d))
    v,f,c=bird.join(O);uv=np.concatenate(UV)[f].copy();e=uv[...,0]-uv[:,:1,0];uv[...,0]+=1.*(e<-.5)-1.*(e>.5);uv[...,0]*=2
    for n0,cap,pl in CP: k_=((f>=n0)&(f<n0+len(cap))).all(1);i_=f[k_]-n0;on=cap[i_].all(1);w_=uv[k_];w_[on]=pl[i_[on]]*2;uv[k_]=w_
    mesh('perch',v,f,bark(),uv=uv,col=c[f],smooth=True);return P,KN

def spray(T0,fw,sd,up,seed=8):
    """the leaves of the twig itself hang a hand's breadth below the feet, whole fans at the distance where an eye fixed on its toes no longer sees them sharp"""
    S=[(-.088,(-.55,.55,-.95),.105,.82),(-.145,(-.55,.20,-.95),.090,.80),(.082,(.60,.62,-.95),.115,.80),(.120,(.55,-.30,-1.),.100,.78),(-.060,(-.75,-.45,-.95),.120,.80)];L=[]
    for q,d,l,_ in S: d=bird.U(d);a=T0+sd*q-up*(.0035+.010*max(abs(q)-.03,0)/.05);L.append((a,a+(sd*d[0]+fw*d[1]+up*d[2])*l,.0010,.95))
    import close,litter;k_=(close.CURL,litter.LIFE,litter.EDGE,litter.VE);close.CURL,litter.LIFE,litter.EDGE,litter.VE=.34,1.7,.16,1.8;H=Hero(L,seed=seed,name='perchleaf');close.CURL,litter.LIFE,litter.EDGE,litter.VE=k_;H.L*=.80;H.o.data.vertices.foreach_set('co',H.pts(0.).ravel());H.o.data.update();return H
LS=(.64,.50,.27)                                                                             # what a white sheet lying in the sun of that afternoon sends up (read off the lit pavement in the same picture)
def dapple(g):
    """the low sun through a ginkgo crown: soft patches, drawn out along the way the light comes"""
    from lib import SUN
    a=math.radians(SUN['az']);p=g('Mapping',Vector=g('NewGeometry').outputs['Position'],Rotation=(0,0,a)).outputs[0];M=g.math;n=g.noise(g.scale(p,(1.,.50,0.)),1.45,3,.52);return M('MULTIPLY',g.ramp(n,.475,.57),g.ramp(g.noise(p,.55,2,.5),.34,.50,.25,1.))
def gold(T0,seed=17,n=15000):
    """under the tree where the bird sits lies what the tree has dropped, and the sun comes through the crown on to it in patches: past the feet it is a soft mottle of gold, not a black hole"""
    import street as st,assets;from street import W2,EX,EN,profile_z
    r=np.random.default_rng(seed);o=np.array(W2(0.,0.)).ravel()[:2];q=np.asarray(T0)[:2]-o;s0,m0=float(q@EX),float(q@EN);s=s0+r.normal(0,2.3,n);m=m0+r.normal(0,1.9,n);dn=np.sin(s*2.1+1.7*np.sin(m*1.9))+np.sin(m*3.3+s)+.8*np.sin(s*5.1+2*np.sin(m*4.3));k=(dn+r.normal(0,.7,n)>.10)&(np.abs(m)<4.4);s,m=s[k],m[k];n=len(s)
    P=np.c_[W2(s,m),profile_z(s,m)+r.gamma(1.4,.0045,n)+.008];th=r.random(n)*6.28;tl=r.normal(0,.30,(n,2));Z=np.c_[tl,np.ones(n)];Z/=np.linalg.norm(Z,axis=1,keepdims=True);Y=np.c_[np.cos(th),np.sin(th),np.zeros(n)];Y-=Z*(Y*Z).sum(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True)
    g=NT('goldlit');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];d=g('BsdfPrincipled',Base_Color=c,Roughness=.55);e=g('Emission',Color=g.mix(1.,c,LS,'MULTIPLY'),Strength=g.math('MULTIPLY',dapple(g),1.15));a=g('AddShader');g.put(a.inputs[0],d);g.put(a.inputs[1],e);mt=g.done(a);mt.cycles.emission_sampling='NONE'
    V,F,UV,C=assets.fan(P,np.cross(Y,Z),Y,Z,r.normal(.046,.010,n).clip(.02,.066),assets.palette(n,r,.03,.22)*r.uniform(.7,1.1,(n,1)),r,seg=2);mesh('gold',V,F,mt,uv=UV,col=C)
    a_,b_=np.meshgrid(np.linspace(-9,9,61),np.linspace(-6,6,41),indexing='ij');S_=(s0+a_).ravel();M_=(m0+b_).ravel();V=np.c_[W2(S_,M_),profile_z(S_,M_)+.004];i=np.arange(61*41).reshape(61,41);F=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);w=np.clip(1.15-np.hypot(a_/8.5,b_/5.6),0,1).ravel()*np.clip((4.5-np.abs(M_))/.12,0,1);C=np.repeat(w[:,None],3,1)
    g=NT('sunlit');c=g('SeparateColor',Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]).outputs[0];p=g('NewGeometry').outputs['Position'];e=g('Emission',Color=g.mix(1.,g.mix(g.noise(p,2.2,5,.65),(.085,.083,.080),(.17,.163,.150)),LS,'MULTIPLY'),Strength=g.math('MULTIPLY',dapple(g),c));a=g('AddShader');g.put(a.inputs[0],g('BsdfTransparent'));g.put(a.inputs[1],e);mt=g.done(a);mt.cycles.emission_sampling='NONE';mesh('sunlit',V,F,mt,col=C[F])
    print('gold under the tree',n,round(s0,1),round(m0,1))
DUR0=4.                                                                                      # seconds before the clock of wake.py starts
def perch_shot():
    """T runs from -4 to 0 and ends where wake.py's first frame stands: same scene, same place, the head already on its way up"""
    import lib,wake,film as f
    from close import ease
    E_=lambda k,d:float(os.environ.get(k,d));lib.FO[0]=int(DUR0*24);wake.LITE[0]=True;q=wake.wake_shot();n1=f.noise1;C=np.array(q.cam(0.));g0=np.array(q.look(0.))-C;g0/=np.linalg.norm(g0);up=np.array([0,0,1.]);fw=bird.U([g0[0],g0[1],0]);sd=np.cross(fw,up);R=.0060
    cr,ff=E_('EZ',.071),E_('EX',-.002);bow=np.array([0,0,-.013])+fw*.007;T0=C+bow-up*cr-fw*ff                                # the twig under the bowed head
    P,KN=twig(T0,sd,R);far=[k for k in KN if abs(np.dot(k[0]-T0,sd))>.035]
    __import__('litter').NERVE[0]=True
    H=spray(T0,fw,sd,up) if E_('PL',1) else None
    __import__('litter').NERVE[0]=False;gold(T0)
    if H is not None: m_=H.o.modifiers.new('soft','SUBSURF');m_.levels=m_.render_levels=2                       # seen from so near, a blade must not show the net it is drawn on
    lift=lambda T:(0.,ease(T,-2.42,-2.24)*(1-ease(T,-2.06,-1.90)));shake=lambda T:math.exp(-max(T+1.62,0)*5.5)*ease(T,-1.66,-1.60)*math.sin((T+1.62)*2*math.pi*10.5);puff=lambda T:1+.22*ease(T,-1.75,-1.62)*(1-ease(T,-1.2,-.7));br=lambda T:.00035*math.sin(T*2*math.pi*1.7)
    BC=np.array([E_('BX',-.031),0,E_('BZ',.034)]);ax,ub=bird.U(fw*.75+up*.66),bird.U(-fw*.66+up*.75)
    def belly(T): z=puff(T);c=T0+fw*BC[0]+up*(BC[2]+br(T))+sd*.0016*shake(T);return bird.body(c,ax,ub,sd,.0300*(1+.04*(z-1)*4),.0195*(1+.05*(z-1)*4),.0185*(1+.05*(z-1)*4)+br(T),puff=z)
    fe=lambda T:bird.feet(T0,fw,up,sd,R,lift=lift(T))
    v,F,c=fe(-4.);of=mesh('feet',v,F,bird.skin(),col=c[F],smooth=True);tr=lambda T:bird.trousers(*bird.tops(T0+up*br(T),fw,up,sd,R,lift=lift(T)),fw);t_,Ft,ct=tr(-4.);ot=mesh('shank',t_,Ft,bird.plume(),col=ct[Ft],smooth=True);b,FB,cb=belly(-4.);ob=mesh('downy',b,FB,bird.plume(),col=cb[FB],smooth=True);mesh('hide',*bird.hide([(T0+fw*BC[0]+up*BC[2],np.stack([ax,sd,ub]),(.0268,.0172,.0163))]),smooth=True);h=1/48.
    # the head: bowed over the feet, cocked once, thrown by the shake, then up into the light in a third of a second
    hd=lambda T:ease(T,E_('H0',-.50),-.10);el0=math.radians(-88.4);el1=math.asin(g0[2])
    def look(T):
        if T>=0: return q.look(T)
        k=hd(T);el=el0+(el1-el0)*k+math.radians(.35*n1(T,31,.7))*(1-k);y=math.radians(1.2*n1(T,32,.5)+3.5*(ease(T,-3.0,-2.88)-ease(T,-2.72,-2.6)))*(1-k);d=fw*math.cos(y)+sd*math.sin(y);return cam(T)+10*(d*math.cos(el)+up*math.sin(el))
    cam=lambda T:np.array(q.cam(max(T,0.)))+bow*(1-ease(T,-.46,-.08))*(T<0)+(sd*.0012*shake(T)+up*.0006*n1(T,33,.6)+fw*.0007*n1(T,34,.5))*(T<0)
    rol=lambda T:q.roll(max(T,0.))*(1 if T>=0 else hd(T))+(math.radians(3.2)*shake(T)+math.radians(9.)*(ease(T,-3.02,-2.90)-ease(T,-1.75,-1.63))*(1-hd(T)) if T<0 else 0)
    f0=q.dof[0];cl=float(np.linalg.norm(C+bow-T0))-.0052;foc=lambda T:f0(T) if T>=0 else (.024+(cl-.024)*ease(T,-3.86,-3.62))*(1-hd(T))+f0(0.)*hd(T);N1=q.dof[1];fst=lambda T:N1 if T>=0 else math.exp(math.log(E_('FA',16.))*(1-hd(T))+math.log(N1)*hd(T));zoom=lambda T:q.lens if T>=0 else E_('LZ',31.)*(1-hd(T))+q.lens*hd(T)
    was=[None]
    def upd(T):
        q.upd(T)
        if T<.1:
            if (lift(T-h),lift(T+h))!=was[0]: was[0]=(lift(T-h),lift(T+h));morph(of,fe(T-h)[0],fe(T+h)[0],int(round(T*24)))
            morph(ot,tr(T-h)[0],tr(T+h)[0],int(round(T*24)));morph(ob,belly(T-h)[0],belly(T+h)[0],int(round(T*24)))
    d=lambda g:(lambda t:g(t-DUR0));return f.Shot(d(cam),d(look),q.lens,d(rol),d(upd),dof=(d(foc),d(fst)),dur=DUR0,shut=q.shut,ring=q.ring,zoom=d(zoom),own=[bird.bill(E_('BK',.50),E_('BD',-.0009))])

"""feet.py - down on the pavement: the bird lands among the walkers, a hand's breadth above the stones. Fallen fans and the grit in the joints are sharp;
people are what they are to a bird: tall, soft, against the light, and suddenly very near"""
from street import *
import close,shade,people as pe
from close import Fall,Flutter,P3,ease,leaf_hi,m_leafhi
from litter import dry_fans,m_dry,Floor,strew,crumbs,twigs,bed,scan,stir
from people import Person,dress,line
from near import Near,m_denim
S0,N0=74.,6.75;LIFT=.014
PZ2=lambda x,y:(lambda q:float(profile_z(q[0],q[1]))+(LIFT if S0-9.<q[0]<S0+2.5 and 4.66<q[1]<8.33 else 0.))(np.linalg.solve(np.stack([EX,EN],1),np.array([x,y])))
def rest_leaves(n,seed,r0,r1,wid,name='fallen'):
    """dry fans where they came to rest: each one stands on its own lowest points, curled more the longer it has lain"""
    import assets;r=np.random.default_rng(seed);sz=r.normal(.041,.008,n).clip(.020,.060);L,F,uv=leaf_hi(n,r,sz);L[...,2]*=r.uniform(.7,2.6,(n,1));k=L.shape[1]
    s,m=[],[]
    while len(s)<n:                                                                          # thicker against the kerb and in the lee of the trunk, thin where people walk
        a=S0-r0-(r1-r0)*r.random()**1.35;b=N0+wid*r.uniform(-1,1)*(.35+.65*(S0-a)/r1);d=.34+.9*math.exp(-((b-4.85)/.25)**2)+.55*math.exp(-((b-8.1)/.22)**2)+.45*max(0,math.sin(a*2.1+1.3*math.sin(b*2.7))*math.sin(b*3.1+a*.7))
        if 4.7<b<8.3 and r.random()<d: s.append(a);m.append(b)
    s,m=np.array(s),np.array(m);th=r.random(n)*6.28;tl=r.normal(0,.24,(n,2));Z=np.c_[tl,np.where(r.random(n)<.45,-1.,1.)];Z/=np.linalg.norm(Z,axis=1,keepdims=True);Y=np.c_[np.cos(th),np.sin(th),np.zeros(n)];Y-=Z*(Y*Z).sum(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True);R_=np.stack([np.cross(Y,Z),Y,Z],-1);P=np.einsum('nij,nkj->nki',R_,L);low=np.partition(P[...,2],6,1)[:,6];xy=W2(s,m);P[...,:2]+=xy[:,None];P[...,2]+=(profile_z(s,m)+LIFT+.0012-low+r.gamma(1.,.0015,n))[:,None]
    C=np.repeat(assets.palette(n,r,.05,.30)*r.uniform(.62,1.05,(n,1)),len(F),0);mesh(name,P.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*k).reshape(-1,4),m_leafhi(),uv=np.broadcast_to(uv[F],(n,)+uv[F].shape).reshape(-1,4,2),col=C,smooth=True);print('rest leaves',n)
class Skitter:
    """a few dry ones that the draught of a passing shoe sends running over the stones"""
    def __init__(s,n=24,seed=5,t0=2.12):
        import assets;r=np.random.default_rng(seed);s.t0=t0;dr_=r.uniform(.45,.95,n);s.L,F,uv=dry_fans(n,r,r.normal(.042,.006,n).clip(.028,.055),dr_,41,12);k=s.L.shape[1];s.s=S0-r.uniform(.70,2.6,n);s.m=N0+r.uniform(-.75,.45,n);s.v=r.uniform(.10,.75,n);s.a=r.normal(0,.5,n);s.ph=r.random((n,3))*6.28;s.w=r.uniform(5,11,n);s.d=r.uniform(0,1.5,n)**1.3;s.L-=s.L[:,:-55].mean(1,keepdims=True)*np.array([0,1,0]);s.o=mesh('skit',s.pts(0.),(F[None]+np.arange(n)[:,None,None]*k).reshape(-1,4),bpy.data.materials.get('dryleaf') or m_dry(),uv=np.broadcast_to(uv[F],(n,)+uv[F].shape).reshape(-1,4,2),col=np.repeat(np.c_[assets.palette(n,r,.05,.15),dr_],len(F),0),smooth=True)
    def pts(s,t):
        u=np.maximum(t-s.t0-s.d,0.);g=s.v*(1-np.exp(-1.6*u))/1.6*1.5;q=np.minimum(1,u*4)*np.exp(-.9*u);a1=s.ph[:,0]+g*7*np.sign(s.a);tilt=.18+1.1*q*np.sin(s.w*u);ca,sa=np.cos(a1),np.sin(a1);ct,st=np.cos(tilt),np.sin(tilt);Z0=np.zeros(len(g));Rz=np.stack([np.stack([ca,-sa,Z0],-1),np.stack([sa,ca,Z0],-1),np.stack([Z0,Z0,Z0+1],-1)],1);Rx=np.stack([np.stack([Z0+1,Z0,Z0],-1),np.stack([Z0,ct,-st],-1),np.stack([Z0,st,ct],-1)],1);P=np.einsum('nij,nkj->nki',Rz@Rx,s.L);low=P[...,2].min(1);ss,mm=s.s-g,s.m+s.a*g;P[...,:2]+=W2(ss,mm)[:,None];P[...,2]+=(profile_z(ss,mm)+LIFT+.001-low+.045*q*np.abs(np.sin(.5*s.w*u)))[:,None];return P.reshape(-1,3)
    def update(s,t): morph(s.o,s.pts(t-.5/24),s.pts(t+.5/24),int(round(t*24)))
def grit(S,seed=3,fl=None):
    """sand and crumbs: most of it lies in the joints and along the wall"""
    r=np.random.default_rng(seed);import bmesh;n=42000;s=S0-.12-3.*r.random(n)**1.5;m=N0+r.uniform(-1.,1.,n)*(.35+.42*(S0-s));d=np.full(n,9.)
    for u,w,hu,hw in S[(S[:,0]>S0-4.5)&(S[:,0]<S0+.6)]: k=np.maximum(np.abs(s-u)-hu,np.abs(m-w)-hw);d=np.minimum(d,np.abs(k))
    k=(r.random(n)<np.exp(-d/.010)*.62+.18*np.exp(-d/.05)+.055)&(m<8.3)&(m>4.7);s,m,d=s[k],m[k],d[k];xy=W2(s,m);P=np.c_[xy,fl.at(xy)];q=r.integers(0,3,len(s))
    for j in range(3):
        b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=.5);me=bpy.data.meshes.new('grain');b.to_mesh(me);b.free();o=bpy.data.objects.new(f'grain{j}',me);bpy.context.scene.collection.objects.link(o);v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v*=1+.22*np.sin(v@r.normal(0,5,(3,3))+r.random(3)*6).sum(1,keepdims=True)*.5;v[:,2]*=.7;me.vertices.foreach_set('co',v.ravel());me.materials.append(m_plain_(f'grain{j}',[(.24,.20,.15),(.10,.085,.07),(.34,.31,.27)][j],.9));k=q==j;instances(o,P[k],r.random(k.sum())*6.28,r.lognormal(-6.75,.42,k.sum()).clip(.0005,.0042),f'grit{j}',.6,r)
    print('grit',len(s))
def feet_shot():
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK');sky('syferfontein_18d_clear_puresky',E_('LA',226));f.basin();o=bpy.data.objects['in'];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=corridor(v[:,0],v[:,1],-14,410,33.)|corridor(v[:,0],v[:,1],-165,-10,8.4);v[k,2]-=1.6;o.data.vertices.foreach_set('co',v.ravel());o.data.update();sc=bpy.context.scene.cycles;sc.diffuse_bounces=5;sc.max_bounces=10
    shade.RG,shade.SP,shade.DK=E_('RG',.22),E_('SP',.10),E_('DK',.38)                                # trodden, dusty, not wet: the low sun must not turn it into a mirror
    import litter;litter.RO=E_('RO',.12);litter.VE=E_('VE',1.3)
    P=[]
    if not Q:
        buildings(0,0,2600,skip=lambda x,y:corridor(x,y,-34,345,20.)|corridor(x,y,-170,-30,12.));trees(-300,0,1800,skip=lambda x,y:corridor(x,y,-40,345,19.)|corridor(x,y,-170,-30,8.))
        K,P=build(s1=96.,tree_to=92.,gk=5,tskip=lambda s,n:(n>0 and S0-10.5<s<S0+6) or (n<0 and S0-37<s<S0-26))
    keep=[]
    for q in P:                                                                              # nobody treads on the bird; no parasols in December
        c=np.array([q.path(q.speed*t_)[0] if q.path else q.at for t_ in np.linspace(0,4.8,9)]);s_,m_=c@EX,c@EN;near=((np.abs(s_-S0)<3.2)&(m_>3.9)).any() or (s_>S0+2).all() or (not q.path and ((s_>S0-14)&(m_>3.)).any())
        [bpy.data.objects.remove(x[1]) for x in q.acc if near or x[0]=='parasol'];q.acc=[x for x in q.acc if x[0]!='parasol']
        if near: bpy.data.objects.remove(q.o)
        else: keep.append(q)
    P=keep;r=np.random.default_rng(21);j=0
    def add(n,clip,s,m,d,v,at,acc=(),bai=None,h=None,**kw):
        """passes the bird's shoulder (distance s ahead of it, m to the side) at time `at`"""
        nonlocal j;j+=1;A=W2(S0-s,N0+m)-EX*d*v*at;sx='f' if 'Female' in n else 'm';p=Person(n,f'{sx}_{clip}',400+j,path=line(A,A+EX*d*10,.03,j),speed=v,phase=kw.pop('phase',r.random()*4),bai=bai,h=h,**kw);dress(p,950+j);[bpy.data.objects.remove(q[1]) for q in p.acc];p.acc=[]
        for k_,s_ in acc: o=bpy.data.objects.new(k_,pe.acc_mesh(k_,s_));bpy.context.scene.collection.objects.link(o);p.acc.append((k_,o,1 if j%2 else -1,r.normal(0,1,3)))
        P.append(p)
    add('Female_Adult_14','walk_slow_01',4.2,-.05,-1,.55,2.,[('scarf',1),('basket',2)],'old',1.50,stoop=.30,grey=.6)          # the woman with the greens, always just ahead
    add('Male_Adult_10','walk_neutral_02',.0,-.78,-1,1.35,1.55,[('pack',4)],h=1.76);P[-1]=Near(P[-1],shoe='0825f8',seed=5,denim=m_denim('chino',(.085,.082,.075),(.16,.155,.145)),wear=dict(sat=.7,val=.55))                                          # from behind, very close
    add('Female_Adult_05','walk_neutral_03',2.6,-.55,1,1.15,2.6,[('purse',2)],h=1.62)                                        # coming towards us
    add('Male_Child_01','walk_fast_01',.0,-1.35,-1,1.9,1.15,[('pack',2)],h=1.12);add('Female_Child_01','walk_fast_01',.0,-1.05,-1,1.75,1.55,[],h=1.18)
    add('Female_Adult_09','walk_stroll_01',7.5,-.55,1,.85,2.,[('baihat',1)],'young',1.60);add('Male_Adult_05','walk_stroll_02',7.8,-1.15,1,.86,2.,[],h=1.74)
    add('Female_Adult_11','walk_neutral_01',9.,.35,1,1.2,2.,[('hat',1),('purse',1)],h=1.65);
    def cross(n,clip,s,d,v,at,acc=(),h=None,m=0.,**kw):
        """cuts across the view, d=+1 towards the shops"""
        nonlocal j;j+=1;A=W2(S0-s,N0+m)-EN*d*v*at;p=Person(n,f"{'f' if 'Female' in n else 'm'}_{clip}",500+j,path=line(A,A+EN*d*10+EX*r.uniform(-2.,2.),.02,j),speed=v,phase=r.random()*4,h=h,**kw);dress(p,970+j);[bpy.data.objects.remove(q[1]) for q in p.acc];p.acc=[]
        for k_,s_ in acc: o=bpy.data.objects.new(k_,pe.acc_mesh(k_,s_));bpy.context.scene.collection.objects.link(o);p.acc.append((k_,o,1 if j%2 else -1,r.normal(0,1,3)))
        P.append(p)
    cross('Male_Adult_07','walk_neutral_01',E_('XS',1.75),-1,1.25,E_('XT',1.0),[],h=1.74);P[-1]=Near(P[-1],shoe='96baa4',seed=3,wear=dict(sat=.62,val=1.,gam=1.05,tint=(.92,.86,.76),lift=(.012,.011,.010),dust=(.34,.29,.22)),dust=(.026,.55,.04),sock=(.32,.31,.29));cross('Male_Child_02','walk_fast_01',4.2,1,1.95,1.55,[('pack',4)],h=1.20);cross('Female_Adult_15','walk_neutral_02',4.3,-1,1.35,2.15,[('purse',4)],h=1.60);cross('Male_Adult_14','walk_fast_01',5.6,1,1.55,.75,[],h=1.73);cross('Male_Adult_02','walk_neutral_01',3.6,-1,1.3,3.75,[('hat',3)],h=1.68)
    add('Female_Adult_04','walk_stroll_02',6.4,-1.6,-1,.95,2.,[('purse',3)],h=1.58);add('Male_Adult_12','walk_neutral_03',8.5,-2.1,1,1.25,2.,[('pack',1)],h=1.74);add('Gardener_Male_01','walk_slow_01',13.,-.2,-1,.6,2.,[('hat',5)],h=1.62,stoop=.08,grey=.5)
    nr=lambda S:(S[:,0]>S0-2.6)&(S[:,0]<S0+.75)&(np.abs(S[:,1]-N0)<1.75)
    xy_=lambda u,w:W2(np.asarray(u).ravel(),np.asarray(w).ravel()).reshape(np.shape(u)+(2,));S=shade.slabs(seed=11,part=(S0-9.,S0+2.5,4.66,8.33),xy_=xy_,base=lambda u,w:profile_z(u,w)+LIFT,joints=False,near=nr);gb=lambda u,w:profile_z(u,w)+LIFT;shade.near_slabs(S[nr(S)],xy_,gb);bed((S0-3.6,4.72),(S0+.5,8.3),gb)
    fl=Floor(['nearslabs','slabs','sandbed'],(S0-4.6,4.72),(S0+.5,8.3));r=np.random.default_rng(8);at=lambda a,b:W2(S0-a,N0+b)
    # the greengrocer's corner: photographed cabbages and baskets, stone-grown and untidy
    sa_,sb_=E_('HA',1.35),E_('HB',.36);scan('2cd591',.40,fl,at(1.72+sa_,.62+sb_),r,'seagrass',stand=True,yaw=.7);scan('df99c4',.33,fl,at(1.36+sa_,.92+sb_),r,'pears',stand=True,yaw=2.1)
    CB=[]
    SV,WC,NP,PK=('4cc04b','savoy',(.10,(1.1,1.15,.7),.95,1.25)),('a2ce58','cabbage',(.22,(1.15,1.2,.7),.62,.80)),('fcf079','napa',(.20,(1.05,1.15,.75),.80,2.0)),('7732bb','pumpkin',None)
    for a_,b_,l_,(u_,nm_,lt_) in((1.13,.31,.27,NP),(1.33,.46,.175,SV),(1.24,.70,.21,WC),(1.50,.36,.165,PK),(1.42,.62,.29,NP),(1.60,.52,.20,WC),(1.36,.52,.26,NP)):
        a_,b_=a_+sa_,b_+sb_;scan(u_,l_,fl,at(a_,b_),r,nm_,sink=.002,lit=lt_);CB.append((a_,b_,l_))
    HL=[]
    for a_,b_,l_ in((1.62,-.46,.083),(1.32,-.44,.085),(2.1,.05,.10),(1.75,-.02,.088),(.60,.24,.080)): o=scan('4082ac',l_,fl,at(a_,b_),r,'dryleaf_scan',lit=(.30,(1.75,2.0,1.15),.90,1.15));HL.append((o,at(a_,b_)))
    q=[];n_=int(E_('RL',330))                                                                # drifts: against the baskets, along two joints, in the wake of the last gust
    while len(q)<n_:
        a_=.30+4.1*r.random()**1.5;b_=r.uniform(-1,1)*(.30+.45*a_);w_=.22+.75*math.exp(-((b_-.13-.10*math.sin(a_*3.))/.10)**2)*(a_>.75)+.5*max(0,math.sin(a_*3.1+1.7*math.sin(b_*4.))*math.sin(b_*5.+a_))
        if -1.9<b_<1.45 and r.random()<w_ and min(math.hypot(a_-c_[0],b_-c_[1]) for c_ in CB)>.125: q.append((a_,b_))
    for k_,(o,xy) in enumerate(HL): bpy.context.view_layer.update();stir(o,np.r_[xy+EX*.03,fl.at((xy+EX*.03)[None])[0]-.001],-EX,2.16+.05*k_,amp=.16,slide=.028+.03*(k_%2),turn=(.22,-.35,.3,.2,-.2)[k_],seed=k_)
    r=np.random.default_rng(12);q+=[(r.uniform(.74,1.0),r.uniform(-.30,.20)) for _ in range(4)];q=np.array(q);strew(fl,at(q[:,0],q[:,1]) if False else W2(S0-q[:,0],N0+q[:,1]),31);r2=np.random.default_rng(77);nt=int(E_('NT',150));at_=.30+2.6*r2.random(nt)**1.3;strew(fl,W2(S0-at_,N0+r2.uniform(-1,1,nt)*(.28+.45*at_)),37,name='trodden',size=(.040,.007),dry=r2.uniform(.02,.20,nt),flat=.22,tint=r2.uniform(.28,.8,(nt,1))*np.array([1.,.93,.85]));u=r.random((int(E_('CR',2600)),2));a_=.25+2.2*u[:,0]**1.4;crumbs(fl,W2(S0-a_,N0+(u[:,1]*2-1)*(.25+.45*a_)),5);u=r.random((66,2));a_=.35+2.*u[:,0];twigs(fl,W2(S0-a_,N0+(u[:,1]*2-1)*(.25+.45*a_)),6);grit(S,fl=fl)
    close.FINE=True;close.ROUND=.22;close.VEIN=2.0;close.AGE=2.1;rest_leaves(int(E_('RF',260)),4,4.2,9.,2.1);sk=Skitter();G_=lambda a_,b_,h_:np.r_[at(a_,b_),fl.at(at(a_,b_)[None])[0]+h_];close.CURL,close.TINT=E_('CU',.85),(E_('TI',.27),.05)
    H=close.Hero([(G_(.80,-.40,.007),G_(1.03,.03,.030),.0058,.62),(G_(.885,-.245,.026),G_(1.17,-.17,.034),.0042,.62),(G_(.945,-.13,.032),G_(.86,.10,.012),.0038,.66)],seed=int(E_('HS',5)),name='fallentwig');H.gnd=fl.at;close.CURL=None   # a twig the wind broke off last night
    gust=lambda t:(.5*t+1.2*max(t-2.2,0)**2*.5,.5+1.2*max(t-2.2,0));C0=P3(S0,N0,0.);q=np.array([W2(a_,b_) for a_ in(S0-26,S0) for b_ in(-3.,8.2)]);z0=C0[2];fall=Fall((*q.min(0),z0-.1),(*q.max(0),z0+7.),int(E_('NF',260)),wind=EX,gust=gust,size=.036);flu=Flutter([f'gn{i}_lv' for i in range(5)]);apply(vis=E_('LV',9000),H=E_('LH',200),gain=E_('LG',.9),glow=E_('LW',1.1));n1=f.noise1
    gd=lambda t:C0+np.array([0,0,.14+LIFT]);hop=lambda t,a,d=.17,h=.05:h*max(0.,1-((t-a-d/2)/(d/2))**2)
    def cam(t):
        l=ease(t,-.25,.46);fw_=-.95*(1-l)**1.6+.13*ease(t,1.12,1.29)+.11*ease(t,1.43,1.60)-.10*ease(t,2.18,2.32);side=.10*(1-l)-.05*ease(t,1.43,1.6)-.09*ease(t,2.18,2.32);h=.088+.62*(1-l)**1.3-.020*math.exp(-((t-.52)/.07)**2)+hop(t,1.12)+hop(t,1.43,.17,.04)+hop(t,2.18,.14,.035)-.022*ease(t,2.30,2.42)*(1-ease(t,2.95,3.1))+.012*ease(t,2.95,3.1)+2.6*max(t-2.78,0)**1.7
        return C0+np.array([0,0,.155+LIFT])-np.r_[EX,0]*(fw_+2.*max(t-2.78,0)**2+.003*n1(t,1,.8))+np.r_[EN,0]*(side+.003*n1(t,2,.7))+np.array([0,0,h+.002*n1(t,3,.9)])
    def look(t):
        yaw=E_('YW',.035)+.06*ease(t,.70,.86)-.08*ease(t,1.68,1.85)+.10*ease(t,2.14,2.30)+.05*ease(t,2.95,3.10)+.012*n1(t,5,.6);pit=E_('PT',.010)-.10*(1-ease(t,.0,.42))+.035*ease(t,1.70,1.82)-.02*ease(t,2.14,2.26)+.055*ease(t,2.95,3.12)+.30*ease(t,2.74,3.12)+.008*n1(t,6,.6);d=-np.r_[EX,0]*math.cos(yaw)+np.r_[EN,0]*math.sin(yaw);return cam(t)+d*5+np.array([0,0,5*math.tan(pit)])
    T1,T2=(np.r_[at(a_,b_),fl.at(at(a_,b_)[None])[0]] for a_,b_ in((E_('FA',.95),-.10),(1.10,.31)))
    def foc(t): c=cam(t);d=look(t)-c;d/=np.linalg.norm(d);return max(.25,float((T1-c)@d)*(1-.30*(1-ease(t,.12,.62)))-.05*ease(t,3.02,3.14)*(1-ease(t,3.2,3.42)))
    def upd(t): H.update(t,.10+.55*ease(t,1.15,1.4)*(1-.7*ease(t,1.5,2.2))+.35*ease(t,2.1,2.4));[p.update(t,PZ2) for p in P];fall.update(t);sk.update(t);flu.update(t,.8+.3*gust(t)[1]/2.)
    return f.Shot(cam,look,E_('LN',45),lambda t:-.02+.06*ease(t,.70,.86)-.08*ease(t,1.68,1.85)+.05*ease(t,2.14,2.30)+.05*ease(t,2.95,3.1)+.008*n1(t,7,.6),upd,dof=(foc,E_('FN',2.0)),dur=3.2,shut=.42,ring=(.024,.0140))

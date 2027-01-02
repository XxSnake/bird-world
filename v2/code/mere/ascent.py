"""ascent.py - the last flight, in one breath: off the twig over Yu'er Road, low along the gold between the people, through the arch of the Cangshan gate, out into the wind that comes
down the mountain. It stops us, lifts us, carries us backwards over the gate roofs, higher and further, until gate, street and the whole range stand in one picture"""
from street import *
import close,roof,bai,fleet
from close import Fall,Flutter,P3,ease
from scipy.interpolate import PchipInterpolator,CubicSpline
from basin import sunheat as basin_heat
from wake import autumn_stages
OUT=lambda x,y:corridor(x,y,-34,345,19.)|corridor(x,y,-80,9.,47.)                                   # the street, and the open ground around the gate with the two lanes that go round it
# National road 214 as OpenStreetMap has it: two carriageways, a planted strip between them, a hundred paces outside the gate; (s,n) in street metres, each in its direction of travel
HWA=np.array([(-38,-376),(-42,-300),(-43,-259),(-50,-182),(-52,-157),(-68,-68),(-73,-43),(-83,0),(-91,32),(-93,46),(-114,148),(-122,258),(-121,286),(-118,361),(-98,449),(-79,508)],float)
HWB=np.array([(-104,506),(-113,477),(-123,440),(-140,364),(-143,298),(-144,255),(-135,151),(-122,83),(-112,33),(-105,-4),(-99,-26),(-95,-49),(-77,-149),(-71,-185),(-63,-301),(-59,-377)],float)
_ha=PchipInterpolator(HWA[:,1],HWA[:,0]);_hb=PchipInterpolator(HWB[::-1,1],HWB[::-1,0])
def HW(x,y,d=0.):
    """is this spot on the trunk road, or within d metres of it"""
    p=np.stack([np.asarray(x,float),np.asarray(y,float)],-1);s_,n_=p@EX,p@EN;q=np.clip(n_,-370,505);return (np.abs(n_)<515)&(s_<_ha(q)+9.+d)&(s_>_hb(q)-9.-d)
WAY=lambda x,y:HW(x,y,2.)|corridor(x,y,-285,-100,11.)
def m_hway():
    """a trunk road twenty years old: two lanes and a slow strip, wheel tracks, tar run into the cracks, squares cut and filled, oil where engines wait"""
    def ex(g,c,sz,P):
        M=g.math;u,v=sz.outputs[0],sz.outputs[1];av=M('ABSOLUTE',v);big=g.noise(P,.07,5,.6);mid=g.noise(P,.9,6,.66)
        lane=M('ABSOLUTE',M('SUBTRACT',av,1.8));tr=g.ramp(M('ABSOLUTE',M('SUBTRACT',lane,.80)),.46,.06,0,.72);c=g.mix(tr,c,g.mix(1.,c,(.62,.63,.66),'MULTIPLY'));mid_=g.ramp(lane,.42,.04);c=g.mix(M('MULTIPLY',mid_,M('MULTIPLY',g.ramp(g.noise(g.scale(P,(1.,1.,1.)),1.7,5,.7),.46,.64),.85)),c,(.020,.020,.020))
        skid=M('MULTIPLY',tr,g.ramp(g.noise(g('CombineXYZ',X=M('MULTIPLY',u,.045),Y=M('MULTIPLY',v,3.1),Z=0.),1.,4,.6),.60,.70));c=g.mix(M('MULTIPLY',skid,.9),c,(.016,.016,.017))
        bx=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g('CombineXYZ',X=M('MULTIPLY',u,.047),Y=M('MULTIPLY',v,.16),Z=0.),Scale=1.,Randomness=.75);pr=g('SeparateColor',i0=bx.outputs[1]).outputs[0];pd=M('MULTIPLY',g.ramp(bx.outputs[0],.26,.247),M('GREATER_THAN',pr,.58));c=g.mix(M('MULTIPLY',pd,.8),c,g.mix(1.,g.mix(pr,(.026,.026,.027),(.085,.083,.079)),g.mix(mid,(.75,.75,.75),(1.25,1.25,1.25)),'MULTIPLY'));rim=M('MULTIPLY',M('MULTIPLY',g.ramp(bx.outputs[0],.274,.262),g.ramp(bx.outputs[0],.238,.250)),M('GREATER_THAN',pr,.58));c=g.mix(rim,c,(.013,.013,.013))
        wv=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=g.scale(P,(.17,.17,0.)),i1=g('CombineXYZ',X=M('MULTIPLY',M('SUBTRACT',g.noise(P,.55,5,.7),.5),.55),Y=M('MULTIPLY',M('SUBTRACT',g.noise(P,.47,5,.7),.5),.55),Z=0.));cr=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=wv,Scale=1.).outputs[0];c=g.mix(M('MULTIPLY',M('MULTIPLY',g.ramp(cr,.014,.004),g.ramp(big,.46,.62)),g.ramp(mid,.35,.62,.15,.70)),c,(.018,.018,.018))
        w=g.ramp(g.noise(P,1.5,6,.74),.30,.55);d=M('MULTIPLY',M('LESS_THAN',av,.075),M('LESS_THAN',M('FRACT',M('MULTIPLY',u,1/10.)),.42));e=M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',av,3.72)),.075);c=g.mix(M('MULTIPLY',M('MAXIMUM',d,e),M('MULTIPLY',w,.80)),c,(.46,.455,.43))
        dirt=g.ramp(av,4.3,5.45,0,.75);dirt=M('MULTIPLY',dirt,M('LESS_THAN',av,6.));c=g.mix(M('MULTIPLY',dirt,g.ramp(mid,.25,.6)),c,(.125,.100,.072));return g.mix(1.,c,g.mix(big,(.62,.63,.66),(1.28,1.25,1.20)),'MULTIPLY')
    m=scan('k_hway','asphalt_02c',3.1,sat=.35,val=.50,notile=True,extra=ex);[n.inputs['Specular IOR Level'].__setattr__('default_value',.035) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'];return m
def grime(g,c,sz,P):
    """a pavement people have walked, spat, parked and cooked on"""
    M=g.math;big=g.noise(P,.19,6,.64);sp=g.noise(P,3.4,5,.74);c=g.mix(1.,c,g.mix(big,(.52,.53,.54),(1.30,1.27,1.20)),'MULTIPLY');c=g.mix(M('MULTIPLY',g.ramp(sp,.57,.66),.72),c,(.040,.038,.034));vo=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g.scale(P,(.21,.21,0.)),Scale=1.,Randomness=.6);pr=g('SeparateColor',i0=vo.outputs[1]).outputs[0];c=g.mix(M('MULTIPLY',M('MULTIPLY',g.ramp(vo.outputs[0],.25,.24),M('GREATER_THAN',pr,.72)),.6),c,g.mix(pr,(.20,.195,.18),(.07,.068,.064)));return g.mix(M('MULTIPLY',g.ramp(g.noise(P,.8,6,.7),.52,.68),.5),c,(.13,.105,.075))
_DR=[]
DR0=[168]
def drive(c,n,offs,seed,hz,T0=-160.,spd=(10.,12.5),gap=((12,20),(24,52)),p_near=.64,dr=1,name='hwcar'):
    """a column on one carriageway: c,n is its centre line in street metres; everyone about the same speed, nobody in the neighbour's flank, no twins in a row"""
    r=np.random.default_rng(seed);V_=fleet.variants();ln=np.r_[0,np.cumsum(np.hypot(np.diff(c),np.diff(n)))];T=ln[-1];q=r.uniform(0,25);v=r.uniform(*spd);last=[];nc=0
    q0=q;back=False
    while q<T+330 or q0>-240:
        if q>=T+330 and not back: back=True;q=q0-14.
        if back and q<-240: break
        o,_,L=fleet.draw(r,last);last=(last+[o.name.split('_')[1]])[-3:];o=o.copy();o.name=f'{name}{nc}';bpy.context.scene.collection.objects.link(o);o.rotation_mode='XYZ';w=v*r.uniform(.985,1.015);off=float(r.choice(offs,p=[.68,.32] if len(offs)==2 else None));jit=r.normal(0,.17);nc+=1;yaw0=None
        for fr_ in range(DR0[0],925,12):
            d=q+T0+w*(fr_/24.-9.);d=d if 0<=d<=T else None;x=(d if dr>0 else T-d) if d is not None else 0.;s_,n_=np.interp(x,ln,c),np.interp(x,ln,n);t0,t1=max(0,x-3),min(T,x+3);ds,dn=np.interp(t1,ln,c)-np.interp(t0,ln,c),np.interp(t1,ln,n)-np.interp(t0,ln,n);e=np.hypot(ds,dn);ds,dn=ds/e*dr,dn/e*dr;s_-=dn*-(off+jit);n_+=ds*-(off+jit);u=ds*EX+dn*EN;yaw=math.atan2(u[1],u[0])
            h=lambda a:float(hz(s_+ds*a,n_+dn*a));pit=-math.atan((h(1.4)-h(-1.4))/2.8);o.location=(*W2(s_,n_),h(0.)-.005-(400. if d is None else 0.));yaw0=yaw if yaw0 is None else yaw0+(yaw-yaw0+math.pi)%(2*math.pi)-math.pi;o.rotation_euler=(0,pit,yaw0);o.keyframe_insert('location',frame=fr_+FO[0]);o.keyframe_insert('rotation_euler',frame=fr_+FO[0])
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        st_=L-4.4+float(r.uniform(*gap[0]) if r.random()<p_near else r.uniform(*gap[1]));q+=-st_ if back else st_
    return nc
def furniture(hz,za,seed=3):
    """what stands at a crossing: signals on their long arms, blue boards, round signs, bollards, scooters left on the pavement"""
    V,F,C=[],[],[];nv=0
    def tube(a,b,r0,r1,col,k=8):
        nonlocal nv
        a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);x=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]);x/=np.linalg.norm(x);y=np.cross(d,x);t=np.arange(k)*2*np.pi/k;V.append(np.concatenate([a+r0*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y),b+r1*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*y)]));i=np.arange(k);F.append(nv+np.stack([i,(i+1)%k,(i+1)%k+k,i+k],1));C.append(np.tile(col,(k,1)));nv+=2*k
    def slab(c,ax,ay,az,h,col):
        nonlocal nv
        c=np.array(c,float);s_=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float)*np.array(h)/2;V.append(c+s_[:,:1]*ax+s_[:,1:2]*ay+s_[:,2:]*az);F.append(nv+np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]));C.append(np.tile(col,(6,1)));nv+=8
    Z=np.array([0,0,1.]);S3=lambda q:np.array([*q,0.]);ga=(.17,.175,.18);bl=(.014,.055,.20);wh=(.62,.62,.60);bk=(.02,.02,.022);at=lambda s,n,z:np.array([*W2(s,n),z])
    for s,n,ds,dn,face,sig in((-66.,15.5,-1,0,1,1),(-79.,-17.,0,1,-1,1),(-121.,16.5,0,-1,1,1),(-60.5,52.,-1,0,-1,0),(-131.,66.,1,0,1,0),(-61.5,-60.,-1,0,1,0)):
        b=at(s,n,float(hz(s,n)));tube(b,b+Z*7.,.13,.09,ga);arm=S3(ds*EX+dn*EN);L=6.2 if sig else 5.;e=b+Z*6.6;tube(e,e+arm*L+Z*.25,.075,.05,ga);f=np.cross(arm,Z)*face
        if sig: q=e+arm*(L-.7)+Z*.25;[slab(q+arm*(-.44+.44*i),arm,f,Z,(.40,.17,.42),bk) for i in range(3)];[slab(q+arm*(-.44+.44*i)+f*.17+Z*.14,arm,f,Z,(.32,.20,.02),bk) for i in range(3)];slab(q-f*.11+Z*.02,arm,f,Z,(1.30,.03,.05),ga);[slab(q-f*.10+arm*x_,arm,f,Z,(.05,.06,.52),ga) for x_ in(-.44,.44)];[slab(q+arm*(-.42+.42*i)+f*.13,arm,f,Z,(.26,.04,.26),((.35,.02,.015),(.10,.07,.01),(.01,.06,.03))[i]) for i in range(3)];slab(b+Z*3.1+f*.12,arm,f,Z,(.34,.18,.9),bk)
        else: q=e+arm*(L*.55)+Z*.1;slab(q,arm,f,Z,(4.2,.07,2.3),bl);[slab(q+f*.045+Z*z+arm*x,arm,f,Z,(w,.01,h),wh) for x,z,w,h in((0,1.08,4.1,.05),(0,-1.08,4.1,.05),(-2.03,0,.05,2.2),(2.03,0,.05,2.2),(-1.2,.45,1.1,.26),(.9,.45,1.4,.26),(-1.2,-.35,1.0,.24),(1.,-.35,1.2,.24),(0,-.05,.12,1.7))]
    for s,n,k in((-70.,11.4,0),(-70.5,-11.6,1),(-64.,33.,0),(-58.,-41.,1),(-124.,13.5,0),(-123.5,-15.,1)):
        b=at(s,n,float(hz(s,n)));tube(b,b+Z*2.9,.035,.035,ga);t=np.arange(12)*np.pi/6;x=S3(EN) if k else S3(EX);y=np.cross(Z,x);c=b+Z*2.65+y*.045;V.append(np.concatenate([c+.30*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*Z),c+y*.012+.23*(np.cos(t)[:,None]*x+np.sin(t)[:,None]*Z)]));i=np.arange(6);F.append(nv+np.concatenate([np.stack([0*i,1+0*i,2+0*i,3+0*i],1)[:0],np.array([(0,1,2,3),(0,3,4,5),(0,5,6,7),(0,7,8,9),(0,9,10,11)]),12+np.array([(0,1,2,3),(0,3,4,5),(0,5,6,7),(0,7,8,9),(0,9,10,11)])]));C.append(np.r_[np.tile((.35,.02,.02) if k else bl,(5,1)),np.tile(wh if k else (.10,.20,.42),(5,1))]);nv+=24
    rw=np.random.default_rng(31);tops=[]
    for i_,n_ in enumerate(np.arange(-268.,330.,36.)):
        s_=float(hz.side(n_))+rw.normal(0,.12);b=at(s_,n_+rw.normal(0,1.2),float(hz(s_,n_))-.2);h_=9.3+rw.normal(0,.25);le=S3(EX)*rw.normal(0,.12)+S3(EN)*rw.normal(0,.10);t_=b+Z*h_+le;tube(b,t_,.17,.105,(.23,.225,.21));tops.append((t_,h_));tube(t_-Z*.55-S3(EX)*.95,t_-Z*.55+S3(EX)*.95,.05,.05,(.12,.12,.12),4);tube(t_-Z*1.6-S3(EX)*.55,t_-Z*1.6+S3(EX)*.55,.04,.04,(.12,.12,.12),4)
        if i_%5==2: slab(t_-Z*2.6+S3(EX)*.42,S3(EX),S3(EN),Z,(.7,.62,1.05),(.16,.17,.17))
    for (t0,_),(t1,_) in zip(tops[:-1],tops[1:]):
        for dx,dz,sg_ in((-.9,-.42,.55),(0.,.06,.5),(.9,-.42,.6),(-.5,-1.55,.95),(.45,-1.55,1.1),(.1,-2.3,1.3)):
            u_=np.linspace(0,1,8);q_=t0+S3(EX)*dx+Z*dz+(t1-t0)*u_[:,None]-Z*(4*sg_*u_*(1-u_))[:,None]
            for k_ in range(7): tube(q_[k_],q_[k_+1],.011 if dz>-1 else .017,.011 if dz>-1 else .017,(.018,.018,.018),3)
    for sd in(-1,1):
        for j in range(6): b=at(-73.6+.1*sd,sd*(4.95+1.25*j),float(gs(-73.6))+.15);tube(b,b+Z*.72,.055,.05,(.10,.10,.10));tube(b+Z*.55,b+Z*.64,.058,.058,(.5,.42,.05))
    g=NT('street_iron');P=g('NewGeometry').outputs['Position'];mesh('signs_x',np.concatenate(V),np.concatenate(F),g.done(g('BsdfPrincipled',Base_Color=g.mix(1.,g('VertexColor',_set={'layer_name':'Col'}).outputs[0],g.mix(g.ramp(g.noise(P,1.9,6,.7),.36,.66),(1.08,1.07,1.05),(.60,.57,.52)),'MULTIPLY'),Roughness=.6)),col=np.concatenate(C))
    r=np.random.default_rng(seed);M_=[oglb(u,l=1.8,name='sco'+u) for u in('518a7d','2205f4')]
    for o in M_: fleet.lighten(o,16000)
    k=0
    for s0,sd,m in((-45.,1,7),(-61.,-1,9)):
        for i in range(m):
            if r.random()<.2: continue
            o=M_[int(r.random()<.45)].copy();bpy.context.scene.collection.objects.link(o);s_=s0-i*r.uniform(.72,.86);n_=sd*(10.6+r.normal(0,.12));o.location=(*W2(s_,n_),float(gs(s_))+.155);o.rotation_mode='XYZ';o.rotation_euler=(.07,0,AX+sd*math.pi/2+r.normal(0,.10));k+=1
    [bpy.data.objects.remove(o) for o in M_];print('signs and scooters',k)
HZ=[None]
def _ramp(n):
    """how the trunk road climbs to the crossing: over thirty metres, as roads do"""
    u=np.clip((40.-np.abs(n))/29.,0,1) if street_().GATE.get('real') else np.clip((14.5-np.abs(n))/5.,0,1);return u*u*(3-2*u) if street_().GATE.get('real') else u
def highway(seed=12):
    """asphalt, kerbs and planting of the trunk road, the crossing with Yu'er Road, and what drives there"""
    r=np.random.default_rng(seed);n=np.arange(-366.,500.1,4.);sm=lambda q:np.convolve(np.pad(q,6,'edge'),np.hanning(15)[1:-1]/np.hanning(15).sum(),'valid');a,b=sm(_ha(n)),sm(_hb(n));za,zb=sm(ground(*W2(a,n).T)),sm(ground(*W2(b,n).T));from westgate import zone;near=np.clip((104.-np.abs(n))/42.,0,1);near=near*near*(3-2*near);E9=np.where(np.abs(n)<62,np.maximum(a+9.5,-76.75),a+9.5);za=za*(1-near)+(sm(zone(E9,n))-.38)*near;zb=zb*(1-near)+(float(ground(*W2(np.array([float(_hb(0.))]),np.array([-3.])).T)[0])+.1)*near
    C=np.stack([E9,a+5.7,a+5.7,a+5.5,a+5.5,a-5.5,a-5.5,a-5.7,a-5.7,b+5.7,b+5.7,b+5.5,b+5.5,b-5.5,b-5.5,b-5.7,b-5.7,b-9.5],1);f=lambda s_:za[:,None]+(zb-za)[:,None]*np.clip((a[:,None]-s_)/(a-b)[:,None],-.4,1.4);Z=f(C)+.24+np.array([.14,.14,.14,.14,0,0,.14,.14,.14,.14,.14,.14,0,0,.14,.14,.14,.14]);j_=_ramp(n)[:,None]*np.clip((C-(a-5.5)[:,None])/11.,0,1);Z[:,0]=np.where(np.abs(n)<62,zone(E9,n)+.012,Z[:,0]);Z[:,1:3]=np.where((np.abs(n)<62)[:,None],np.maximum(Z[:,1:3],zone(C[:,1:3],n[:,None]*np.ones((1,2)))+.012),Z[:,1:3]);Z=Z*(1-j_)+(gs(C)+.095)*j_;V=np.stack([*np.moveaxis(W2(C.ravel(),np.repeat(n,18)),-1,0),Z.ravel()],1);m=len(n);I=np.arange(m*18).reshape(m,18);mid=np.abs((n[:-1]+n[1:])/2)<8.5
    band=lambda j,k:np.stack([I[:-1,j],I[1:,j],I[1:,j+1],I[:-1,j+1]],-1)[k];al=np.ones(m-1,bool);up=lambda F:F if np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])[2]>0 else F[:,::-1];hw=m_hway();X_=np.stack([np.repeat(n,18),C.ravel()+300.],1)
    for j,c0,nm in((4,a,'hwA'),(12,b,'hwB')):
        for k_,q in((~mid,0),(mid,1)): F=up(band(j,k_));o_=(C-c0[:,None]).ravel();mesh(nm+str(q),V,F,hw,uv=X_[F] if q else np.stack([np.repeat(n,18),o_],1)[F])
    F=np.concatenate([up(band(8,mid)),up(band(16,mid)),up(band(6,mid)),up(band(10,mid)),up(band(14,mid))]);V2=V.copy();V2[:,2]-=.13;mesh('hwX',V2,F,hw,uv=X_[F])
    F=np.concatenate([up(band(j,~mid)) for j in(2,6,10,14)]+[up(band(j,~mid)) for j in(3,5,11,13)]);mesh('hwK',V,F,scan('hwkerb','grey_plaster_02',2.1,sat=.4,val=.62,box=True,extra=grime));F=np.concatenate([up(band(0,(mid|True) if street_().GATE.get('real') else ~mid)),up(band(16,~mid))]);mesh('hwP',V,F,scan('hwpave','large_grey_tiles',3.,sat=.5,val=.50,notile=True,extra=grime),uv=V[F][...,:2]);F=up(band(8,~mid));mesh('hwG',V,F,scan('hwsoil','rocky_terrain_02',2.6,sat=.8,val=.23,tint=(.92,1.,.62),notile=True),uv=V[F][...,:2])
    real=bool(street_().GATE.get('real'));q=np.linspace(-10.,10.,28) if real else np.linspace(-13.5,13.5,28);e_=np.interp(q,n,a)+5.30;w0_=e_+.62 if real else 0*e_;h0=np.where(np.abs(q)<4.6,np.interp(np.abs(q),[0,2.2,4.45],[.074,.049,.006]),.088);H_=np.stack([h0,np.full(28,.088),np.full(28,.090)],1);S_=np.stack([np.full(28,-74.6),(e_-74.6)/2,e_],1);S_=np.stack([w0_,(e_+w0_)/2,e_],1) if real else S_;H_=np.full((28,3),.084) if real else H_;V3=np.stack([*np.moveaxis(W2(S_.ravel(),np.repeat(q,3)),-1,0),(gs(S_)+H_).ravel()],1);I3=np.arange(84).reshape(28,3);F=np.stack([I3[:-1,:-1],I3[1:,:-1],I3[1:,1:],I3[:-1,1:]],-1).reshape(-1,4);F=F if np.cross(V3[F[0,1]]-V3[F[0,0]],V3[F[0,2]]-V3[F[0,0]])[2]>0 else F[:,::-1];k_=(S_[:,0]>S_[:,2]);F=F[np.repeat(k_[1:]&k_[:-1],2)];mesh('hwQ',V3,F,hw,uv=np.stack([np.repeat(q,3),S_.ravel()+300.],1)[F])      # the mouth of the avenue
    E_c=[]                                                                                    # the strip and the kerbs end in a stone, not in the air
    for i_ in np.where(np.abs(np.abs(n)-10.)<.01)[0]:
        for j0,j1 in((6,8),(8,9),(9,11),(0,2),(2,4),(14,17)): p0,p1=V[I[i_,j0]].copy(),V[I[i_,j1]].copy();E_c.append([p0,p1,p1-[0,0,.55],p0-[0,0,.55]])
    mesh('hwE',np.array(E_c).reshape(-1,3),np.arange(4*len(E_c)).reshape(-1,4),bpy.data.materials['hwkerb'],uv=np.zeros((len(E_c),4,2)))
    # paint: zebras and the stop lines before them
    P=[];hz0=lambda s_,n_:(np.interp(n_,n,za)+(np.interp(n_,n,zb)-np.interp(n_,n,za))*np.clip((np.interp(n_,n,a)-s_)/(np.interp(n_,n,a)-np.interp(n_,n,b)),-.4,1.4))+.25
    def hz(s_,n_):
        s_,n_=np.asarray(s_,float),np.asarray(n_,float);A=np.interp(n_,n,a);j=_ramp(n_);t=np.clip((s_-(A-5.5))/11.,0,1);z=np.where(t>0,(hz0(A-5.5,n_)-.01)*(1-t)+t*((hz0(A+5.5,n_)-.01)*(1-j)+(gs(A+5.5)+.095)*j),hz0(s_,n_)-.01)+.012;return z if z.ndim else float(z)
    HZ[0]=hz
    def bar(q,z=None): P.append([(*W2(*t),(hz(*t) if z is None else float(gs(t[0]))+z)+.012) for t in q])
    for q in (() if real else np.arange(-4.1,4.,1.05)): bar([(-73.8,q),(-70.8,q),(-70.8,q+.5),(-73.8,q+.5)],.075-.0158*abs(q))
    if real:                                                                                  # one zebra, straight on from the bollards to the archway
        for c,m_ in((a,-1.0),(b,-3.0)):
            c_=np.interp([m_-2.,m_+2.],n,c)
            for q in np.arange(-4.9,4.6,1.02): bar([(c_[0]+q,m_-2.),(c_[0]+q+.5,m_-2.),(c_[1]+q+.5,m_+2.),(c_[1]+q,m_+2.)])
            for sd in(-1,1):
                if (c is a)==(sd<0): n0=m_+sd*3.4;c2=np.interp([n0,n0+sd*.35],n,c);bar([(c2[0]-3.6,n0),(c2[0]+3.6,n0),(c2[1]+3.6,n0+sd*.35),(c2[1]-3.6,n0+sd*.35)])
    for c,sd in(() if real else ((a,-1),(b,1),(a,1),(b,-1))):                                                    # across the trunk road, either side of the crossing
        n0=sd*13.5;c_=np.interp([n0,n0+sd*3.2],n,c)
        for q in np.arange(-4.9,4.6,1.02): bar([(c_[0]+q,n0),(c_[0]+q+.5,n0),(c_[1]+q+.5,n0+sd*3.2),(c_[1]+q,n0+sd*3.2)])
        if (c is a)==(sd<0): c2=np.interp([n0+sd*4.6,n0+sd*4.95],n,c);w0,w1=((-3.6,3.6));bar([(c2[0]+w0,n0+sd*4.6),(c2[0]+w1,n0+sd*4.6),(c2[1]+w1,n0+sd*4.95),(c2[1]+w0,n0+sd*4.95)])
    for c,sd in((a,-1),(b,1)):
        for o_,turn in((1.8,0),(-1.8,1)):
            n0=sd*24.;A_=lambda x,y:(float(np.interp(n0-sd*y,n,c))+o_+x*(1 if turn else -1),n0-sd*y);bar([A_(-.08,-2.6),A_(.08,-2.6),A_(.08,.6),A_(-.08,.6)]);bar([A_(-.36,.6),A_(.36,.6),A_(.02,1.9),A_(-.02,1.9)])
            if turn: bar([A_(.08,-.9),A_(.08,-.72),A_(.75,-.35),A_(.75,-.6)]);bar([A_(.75,-1.0),A_(.75,.05),A_(1.45,-.44),A_(1.45,-.50)])
    P=np.array(P);F=np.arange(len(P)*4).reshape(-1,4);c_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,2]<0;F[c_]=F[c_][:,::-1];g=NT('roadpaint');W_=g('NewGeometry').outputs['Position'];ho=g('MixShader',i0=g.ramp(g.noise(W_,2.9,7,.76),.42,.50),i1=g('BsdfTransparent'),i2=g('BsdfPrincipled',Base_Color=g.mix(g.noise(W_,.6,5,.7),(.17,.168,.16),(.52,.515,.49)),Roughness=.85));mesh('hwL',P.reshape(-1,3),F,g.done(ho))
    # rough grass on the strip between the carriageways and along its kerbs
    q=r.uniform(-230,230,9000);q=q[np.abs(q)>17.];A_,B_=np.interp(q,n,a),np.interp(q,n,b);lo,hi=B_+5.9,A_-5.9;w=r.random(len(q));w=np.where(r.random(len(q))<.4,np.where(w<.5,w*.08,1-w*.08),w);md=lo+(hi-lo)*w;k=(np.sin(q/7+2*np.sin(md/3.))+np.sin(q/2.9+md)+r.normal(0,.7,len(q))>-.35)&(hi>lo);p=W2(md[k],q[k]);g_=ph_model('grass_medium_01');instances(g_[0],np.c_[p,hz(md[k],q[k])+.09],r.random(k.sum())*6.28,r.uniform(.45,1.35,k.sum()),'hwgrass',.25,r);[bpy.data.objects.remove(o) for o in g_[1:]];print('grass on the strip',k.sum());rh=np.random.default_rng(71);qh=rh.uniform(-95,95,16000);qh=qh[np.abs(qh)>10.6];Ah,Bh=np.interp(qh,n,a),np.interp(qh,n,b);mh=Bh+5.9+(Ah-Bh-11.8)*rh.random(len(qh));kh=rh.random(len(qh))<.35+.65*(.5+.5*np.sin(qh/5.+2*np.sin(mh/2.)));p=W2(mh[kh],qh[kh]);g_=ph_model('grass_medium_01');instances(g_[0],np.c_[p,hz(mh[kh],qh[kh])+.09],rh.random(kh.sum())*6.28,rh.uniform(.5,1.5,kh.sum()),'hwgrass2',.25,rh);[bpy.data.objects.remove(o) for o in g_[1:]]
    # the clipped hedges every trunk road in China has on its middle strip: two rows, gaps where somebody walks through
    qh=np.concatenate([np.arange(sg*11.4,sg*88,sg*.52) for sg in(-1,1)]);qh=np.tile(qh,4)+rh.normal(0,.08,len(qh)*4);rw_=np.repeat(np.arange(4),len(qh)//4);Ah,Bh=np.interp(qh,n,a),np.interp(qh,n,b);mh=np.choose(rw_,[Bh+6.75,Bh+7.35,Ah-6.75,Ah-7.35])+rh.normal(0,.07,len(qh));kh=np.sin(qh*.33+rw_//2*2.)+.5*np.sin(qh*1.7)>-1.12;p=W2(mh[kh],qh[kh]);plant(p[:,0],p[:,1],rh.normal(1.28,.09,kh.sum()),dict(ever0=.5,ever3=.35,ever1=.15),seed+31,'hwh',z=hz(mh[kh],qh[kh])-.36,tilt=.05)
    # planting
    q=r.uniform(-360,495,900);k=np.abs(q)>18.5;q=q[k];w=r.random(len(q));A_,B_=np.interp(q,n,a),np.interp(q,n,b);md=A_-5.7-(A_-B_-11.4)*r.uniform(.15,.85,len(q));sd=np.where(r.random(len(q))<.5,A_+7.9+r.normal(0,.35,len(q)),B_-7.9+r.normal(0,.35,len(q)))
    i=np.where(w<.62)[0][:330];p=W2(md[i],q[i]);plant(p[:,0],p[:,1],r.lognormal(.75,.45,len(i)).clip(.8,5.5),dict(ever0=.28,ever1=.22,ever2=.2,ever3=.16,rust0=.08,cyp1=.06),seed+1,'hwm',tilt=.05);i=np.where(w>=.62)[0];o_=i[np.argsort(q[i])];d_=np.r_[9,np.diff(q[o_])];i=o_[d_>1.2];p=W2(sd[i],q[i]);k=~corridor(p[:,0],p[:,1],-120,-60,13.);p=p[k];plant(p[:,0],p[:,1],r.lognormal(1.95,.24,len(p)).clip(3.5,11),dict(ever0=.26,ever1=.18,euc0=.16,gold0=.10,rust0=.12,ever3=.12,cyp1=.06),seed+2,'hws',tilt=.05)
    q=np.r_[np.arange(-276.,-176,5.2),np.full(8,-176.)]+r.normal(0,1.4,28);w=np.r_[np.full(20,29.),np.linspace(33,74,8)]+r.normal(0,1.6,28);p=W2(q,w);plant(p[:,0],p[:,1],r.uniform(7.5,13.5,28),dict(euc0=.3,ever0=.25,ever1=.2,ever3=.15,gold0=.1),seed+6,'hwb',tilt=.05)      # the poplars and gums a school or barracks hides behind
    la=ph_model('street_lamp_01')[0];h=max(v[2] for v in la.bound_box);q=np.arange(-340.,480,34.);q=q[np.abs(q)>12];A_,B_=np.interp(q,n,a),np.interp(q,n,b);p=W2((A_+B_)/2,q);instances(la,np.c_[p,hz((A_+B_)/2,q)],np.where(np.arange(len(q))%2,AX,AX+np.pi),np.full(len(q),9.2/h),'hwlamp')
    # trenches cut and filled again, wheel tracks at the lights, oil
    P=[];rp=np.random.default_rng(seed+9)
    for _ in range(20):
        c=a if rp.random()<.5 else b;n0=rp.uniform(-120,120) if rp.random()<.6 else rp.uniform(-16,16);l,w=(rp.uniform(2.,9.),rp.uniform(.5,1.5));l,w=(w,l) if rp.random()<.4 else (l,w);o_=rp.uniform(-3.6,3.6);sk=rp.normal(0,.10,4);bar([(float(np.interp(n0+y*l/2,n,c))+o_+x*w/2+sk[i],n0+y*l/2+sk[3-i]) for i,(x,y) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1)))])
    P=np.array(P);P[...,2]-=.006;F=np.arange(len(P)*4).reshape(-1,4);c_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0])[:,2]<0;F[c_]=F[c_][:,::-1];g=NT('roadpatch');W_=g('NewGeometry').outputs['Position'];mesh('hwD',P.reshape(-1,3),F,g.done(g('MixShader',i0=g.ramp(g.noise(W_,1.9,6,.7),.34,.46),i1=g('BsdfTransparent'),i2=g('BsdfPrincipled',Base_Color=g.mix(g.noise(W_,.8,5,.7),(.034,.034,.034),(.066,.064,.061)),Roughness=.9,**{'Specular IOR Level':.04}))))
    # waiting at the zebra to come out of the avenue
    rq_=np.random.default_rng(seed+12);last=[]
    for s_,m_ in(() if real else ((-66.2,2.15),(-60.2,2.0),(-53.6,2.3),(-63.4,-2.5))):
        o,_,L=fleet.draw(rq_,last);last=(last+[o.name.split('_')[1]])[-3:];o=o.copy();o.name='waits';bpy.context.scene.collection.objects.link(o);o.animation_data_clear();o.rotation_mode='XYZ';o.location=(*W2(s_,m_),float(gs(s_))+.03);o.rotation_euler=(0,0,AX+(math.pi if m_>0 else 0)+rq_.normal(0,.02))
    real and railings(a,b,n,hz)
    nc=drive(a,n,(1.8,-1.8),seed+3,hz,dr=1)+drive(b,n,(1.8,-1.8),seed+4,hz,dr=-1);s_=np.linspace(-330,-121,54);gr=lambda s,n_:ground(*W2(np.asarray(s,float),np.asarray(n_,float)).T)+.15;nc+=drive(s_,0*s_-3.4,(2.4,),seed+5,gr,T0=-60.,spd=(6.5,8.),gap=((30,45),(60,140)),dr=-1,p_near=.3,name='yecar');print('cars on the move',nc);hz.side=lambda q_:np.interp(q_,n,b)-9.2;furniture(hz,za);return hz
def street_(): import street;return street
def railings(a,b,n,hz):
    """white railings along the middle strip and the near kerb, open where people cross"""
    V,F=[],[];nv=0
    def bx(p,d,l,w,z0,z1):
        nonlocal nv
        e=np.array([-d[1],d[0]]);q=np.array([p-d*l-e*w,p+d*l-e*w,p+d*l+e*w,p-d*l+e*w]);V.append(np.concatenate([np.c_[q,np.full(4,z0)],np.c_[q,np.full(4,z1)]]));F.append(nv+np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]));nv+=8
    for f,lo,hi,gap in((lambda q:np.interp(q,n,(a+b)/2),-66,84,(-5.6,3.)),(lambda q:np.interp(q,n,a)+6.1,-46,27,(-4.6,3.6)),(lambda q:np.interp(q,n,b)-6.1,-50,60,(-6.,1.))):
        q=lo
        while q<hi:
            m_=q+1.5
            if not(gap[0]-1.5<m_<gap[1]+1.5):
                p0,p1=np.array([f(q),q]),np.array([f(q+3.),q+3.]);w0,w1=W2(p0[0],p0[1]),W2(p1[0],p1[1]);d=(w1-w0)/np.linalg.norm(w1-w0);z=float(hz(*((p0+p1)/2)))+.02;c=(w0+w1)/2
                for z0,z1 in((.18,.24),(.86,.93)): bx(c,d,1.46,.02,z+z0,z+z1)
                for t in np.linspace(-1.4,1.4,15): bx(c+d*t,d,.011,.011,z+.22,z+.88)
                bx(w0,d,.045,.045,z-.1,z+1.02);bx(w0,d,.16,.12,z-.1,z+.06)
            q+=3.
    mesh('railings',np.concatenate(V),np.concatenate(F),bai.m_plain_('k_rail',(.50,.51,.50),.5))
def wards(box,seed=9,trees=560,tag=''):
    """the blocks behind the street fronts: measured footprints first, then courtyards wherever the map leaves the ward empty; box in street metres s0,s1,|n| max"""
    c0=W2(np.array([(box[0]+box[1])/2]),np.array([0.]))[0];R0=math.hypot((box[1]-box[0])/2,box[2]);r=np.random.default_rng(seed);o,U,L,W=roof.rects(*c0,R0);inb=lambda p:(p@EX>box[0])&(p@EX<box[1])&(np.abs(p@EN)<box[2])
    q=np.array([(a_,b_) for a_ in np.linspace(-.5,.5,7) for b_ in(-.5,0,.5)]);H_=[]
    OK_=lambda x,y:OUT(x,y)|WAY(x,y)|corridor(x,y,-37,-12,24.)|corridor(x,y,-33.5,-16,70.)
    def corners(c,u,l,w,g=0.): return c+q[:,:1]*(l+g)*u+q[:,1:]*(w+g)*np.array([-u[1],u[0]])
    for c,u,l,w in zip(o,U,L,W):
        p=corners(c,u,l,w)
        if w<2.4 or OK_(p[:,0],p[:,1]).any() or not inb(p).any(): continue
        m=max(1,int(round(l/11.5)));e=np.linspace(-l/2,l/2,m+1);H_+=[(c+u*(a+b)/2,u,b-a,w) for a,b in zip(e[:-1],e[1:])]
    n0=len(H_)
    for _ in range(7000):
        c=W2(np.array([r.uniform(box[0],box[1])]),np.array([r.uniform(-1,1)*box[2]]))[0];th=AX+r.normal(0,.035)+(1.5708 if r.random()<.42 else 0);u=np.array([math.cos(th),math.sin(th)]);l,w=r.uniform(7.5,13.5),r.uniform(4.4,6.6);p=corners(c,u,l,w,1.7)
        if OK_(p[:,0],p[:,1]).any() or not inb(p).all(): continue
        C=np.array([h[0] for h in H_]);ok=True
        for h in [H_[t] for t in np.where(np.hypot(*(C-c).T)<30)[0]]:
            d=p-h[0]
            if ((np.abs(d@h[1])<h[2]/2)&(np.abs(d@np.array([-h[1][1],h[1][0]]))<h[3]/2)).any(): ok=False;break
        if ok: H_.append((c,u,l,w))
    H_=[h for h in H_ if min(math.hypot(h[0][0]-a_,h[0][1]-b_) for a_,b_ in((-110.,-172.5),(-115.,-181.),(-120.,-190.)))>7.5]      # twin gables one behind the other: in the mist the second looked like the ghost of the first
    K=Kit();K.patch=True;K.lan=[];K.flats=[];K.rng=r;K.sagk_age=True;K.tinf=[];K.sags={};K.tops=[];HM=[];sol=[];roof.VARY[0]=True;roof.NOCROSS[0]=lambda p:bool(HW(p[:,0],p[:,1],4.).any());ag=dict(notile=True,extra=roof.aged)
    K.M.update(plaster=scan('k_plasterR','white_plaster_02',2.6,wet=.62,val=.95,sat=.45,**ag),plaster2=scan('k_plaster2R','worn_plaster_wall',2.4,wet=.45,sat=.55,val=.92,**ag),cem=scan('k_cem','grey_plaster_02',2.4,wet=.5,sat=.35,val=.78,**ag),cemf=scan('k_cemf','grey_plaster_02',3.1,wet=.85,sat=.4,val=.70,box=True,**ag),mud=scan('k_mud','grey_plaster_02',4.1,wet=.6,tint=(1.30,1.02,.70),sat=.5,val=.88,**ag),cream=scan('k_cream','plastered_wall_02',2.4,wet=.5,tint=(1.04,.98,.86),sat=.6,val=.92,**ag))
    for c_,u,l,w in H_:
        if max(l,w)<1.5*min(l,w) and r.random()<.45: u=np.array([-u[1],u[0]]);l,w=w,l                      # rows of plots were never built by one hand: some houses stand gable to the lane
        z=u*(1 if r.random()<.5 else -1);roof.frame(z);K.fr=z.copy();s,n=c_@bai.EX,c_@bai.EN;ll,ww=l-.2,min(w,11.)-.2;org=float(ground(*c_))+.3;fl=1 if ll*ww<30 else int(r.choice([1,1,2,2,2]));org+=float(np.clip(r.normal(0,.28),-.55,.7));K.sagk=float(np.clip(r.gamma(1.8,.085),0,.42)) if ll>6 else .03;t0=len(K.tiles);K.alias=[{},{},{'plaster':'plaster2'},{'plaster':'cem','stone':'cem'},{'plaster':'cream'},{'plaster':'mud'}][int(r.choice(6,p=[.25,.2,.2,.13,.14,.08]))]
        if r.random()<.07 and ll*ww>40 and np.hypot(c_@EX+24,c_@EN)>48: roof.flat_house(K,s-ll/2,s+ll/2,n-ww/2,n+ww/2,3.*fl+.2,org,sol);HM.append((*c_,3.*fl+1.2+org,max(ll,ww)/2));continue
        K.house(s-ll/2,s+ll/2,n-ww/2,ww,fl,1,skirt=False,org=org,ov=.55 if ww>4 else .32,low=.86,shop=False);age=(float(np.clip(r.beta(1.2,1.2),0,1)),float(r.beta(1.2,1.6)));K.age.update({k:age for k in range(t0,len(K.tiles))});K.tinf.append((K.tops[-1],K.fr.copy()));K.sags[round(K.tops[-1][0],3)]=K.sagk;HM.append((*c_,K.tops[-1][5]+org,max(ll,ww)/2))
    roof.backs(K,seed+5);roof.frame(roof.EX0);K.alias={};K.sagk=0.;K.lamps=[];K.ac.clear();K.signs.clear();K.flush();print('ward houses measured',n0,'added',len(H_)-n0)
    # paved yards and lanes under them, a tree in every second yard
    a=np.arange(box[0]-4,box[1]+4.1,3.);b=np.arange(17.2,box[2]+4.1,3.);F=[];V=[];nv=0
    for sd in(-1,1):
        S_,N_=np.meshgrid(a,b*sd);p=W2(S_.ravel(),N_.ravel());V.append(np.c_[p,ground(p[:,0],p[:,1])+.28]);w_,h_=len(a),len(b);i=nv+np.arange(w_*h_).reshape(h_,w_);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);F.append(f if sd>0 else f[:,::-1]);nv+=w_*h_
    V=np.concatenate(V);F=np.concatenate(F);q=V[F].mean(1);F=F[~WAY(q[:,0],q[:,1])];rl=street_().GATE.get('real');F=F[~corridor(V[F][...,0].ravel(),V[F][...,1].ravel(),-79.,14.4,64.).reshape(-1,F.shape[1]).any(1)] if rl else F;mesh('yards'+tag,V,F,scan('yards'+tag,'grey_stone_path',3.2,sat=.5,val=.55),uv=V[F][...,:2])
    n_=5000;p=W2(r.uniform(box[0],box[1],n_),r.uniform(-box[2],box[2],n_));k=~(OUT(p[:,0],p[:,1])|WAY(p[:,0],p[:,1]))
    for c,u,l,w in H_: d=p-c;k&=(np.abs(d@u)>l/2+.7)|(np.abs(d@np.array([-u[1],u[0]]))>w/2+.7)
    p=p[k][:trees];plant(p[:,0],p[:,1],r.lognormal(1.70,.44,len(p)).clip(1.6,12.),dict(ever0=.22,ever1=.14,ever2=.24,ever3=.16,cyp2=.05,gold0=.11,rust0=.05,pine1=.03),14,'yard'+tag)
    def free(px,py,m):
        q=~(OK_(px,py)|~inb(np.stack([px,py],1)))
        for c,u,l,w in H_: d=np.stack([px-c[0],py-c[1]],1);q&=(np.abs(d@u)>l/2+m)|(np.abs(d@np.array([-u[1],u[0]]))>w/2+m)
        return q
    o_,U_,L_,W_=[np.array([h[j] for h in H_]) for j in range(4)];roof.clutter(K,o_,U_,L_,W_,HM,free,c0,R0,r);roof.lived(K,r,W2(0.,0.),EX,HM,c0,R0,free);K.B and K.flush2()
    q=np.array([(s*fr[0]-n*fr[1],s*fr[1]+n*fr[0],z+org,math.atan2(fr[1],fr[0])) for s,n,z,_,org,fr in sol]).reshape(-1,4)
    if len(q): instances(roof.dull(oglb('e08086',h=1.35)),q[:,:3],r.normal(0,.1,len(q)),np.ones(len(q)),'sol'+tag)
    P=np.concatenate([t[0] for t in K.tiles]);k=r.choice(len(P),2600,replace=False);g_=ph_model('grass_medium_01');instances(g_[0],P[k]+[0,0,.02],r.random(len(k))*6.28,r.uniform(.25,.8,len(k)),'rweed'+tag,.3,r);[bpy.data.objects.remove(o) for o in g_[1:]]
def outside(seed=21):
    """beyond the gate: the earthen line of the old wall under its trees, limewashed yard walls along the climbing road, orchards and thickets between the houses"""
    r=np.random.default_rng(seed);g=shapely.from_wkb(np.load(G+'b_wkb.npy',allow_pickle=True));tr=shapely.STRtree(g)
    def clear(p,d): k=np.ones(len(p),bool);k[np.unique(tr.query(shapely.points(p[:,0],p[:,1]),predicate='dwithin',distance=d)[0])]=False;return k
    n=1500;s=-24.5+r.normal(0,4.2,n);m=r.choice([-1,1],n)*(22+r.random(n)**1.15*330);p=W2(s,m);k=clear(p,1.)&(np.sin(m/19+1.3)+r.normal(0,.6,n)>-.75)&((np.abs(m)>46.)|(not street_().GATE.get('real')));p=p[k][:560];plant(p[:,0],p[:,1],r.lognormal(2.05,.34,len(p)).clip(3,15),dict(ever0=.24,ever1=.16,ever2=.16,ever3=.14,euc0=.08,cyp1=.06,gold0=.10,rust0=.06),seed,'rampart')
    n=26000;s=r.uniform(-900,-33,n);m=r.uniform(-520,520,n);p=W2(s,m);far=np.hypot(s,m);pt=np.sin(m/31+2*np.sin(s/43))+np.sin(s/23+1.6*np.sin(m/37))+r.normal(0,.55,n);k=(pt>-.05-.5*(far<230))&~((np.abs(m)<13.5)&(s>-285))&~((np.abs(m)<47.)&(s>-80)&bool(street_().GATE.get('real')))&~HW(p[:,0],p[:,1],1.)&clear(p,1.6)&(r.random(n)<np.clip(260/far,.16,1.));p,far=p[k],far[k];print('outside trees',len(p));plant(p[:,0],p[:,1],(r.lognormal(1.78,.44,len(p))).clip(1.6,14),dict(ever0=.20,ever1=.14,ever2=.20,ever3=.17,ever4=.05,cyp1=.04,pine0=.04,euc0=.04,gold0=.05,rust0=.07),seed+1,'orch',tilt=.08)
    if street_().GATE.get('real'): return
    for sd in(-1,1):
        a=np.arange(-41,-7.9,1.5);b=np.r_[16.5,18,20,22.5,25,28,31,34,37,41];S_,N_=np.meshgrid(a,b*sd);q=W2(S_.ravel(),N_.ravel());z=ground(q[:,0],q[:,1])+.22+.25*np.sin(S_.ravel()/3.1)*np.sin(N_.ravel()/2.7)+r.normal(0,.05,S_.size);V=np.c_[q,z];i=np.arange(len(a)*len(b)).reshape(len(b),len(a));f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);f=f if sd>0 else f[:,::-1];mesh(f'foot{sd}',V,f,scan('footsoil','rocky_terrain_02',2.6,sat=.7,val=.46,tint=(1.,.92,.76),notile=True),uv=V[f][...,:2],smooth=True)
    n=150;s=r.uniform(-37,-10,n);m=r.choice([-1,1],n)*r.uniform(20.5,37,n);p=W2(s,m);k=clear(p,.8);p=p[k][:95];plant(p[:,0],p[:,1],r.lognormal(1.35,.42,len(p)).clip(1.2,8.5),dict(ever0=.24,ever1=.18,ever2=.22,ever3=.16,gold0=.08,rust0=.08,cyp1=.04),seed+5,'foot')
    # the road's own edges: pavement, a wall with a tiled coping, dry grass
    K=Kit();K.rng=r;K.sg=1;K.M.update(plaster=scan('k_plasterW','white_plaster_02',2.6,notile=True,wet=.8,val=.92,sat=.45,extra=roof.aged))
    for sd in(-1,1):
        s=-34.
        while s>-70:
            l=r.uniform(9,26);h=r.uniform(1.9,2.7);nn=12.+r.normal(0,.25);a=s-l
            if r.random()<.86:
                for q in np.arange(a,s,3.): e=min(q+3.,s);K.org=float(gs((q+e)/2));K.box('plaster',q,e,sd*nn,sd*(nn+.28),-.5,h);K.box('stone',q,e,sd*(nn-.03),sd*(nn+.31),-.5,.55);K.box('dark',q,e,sd*(nn-.12),sd*(nn+.40),h,h+.10);K.box('kerb',q,e,sd*(nn-.02),sd*(nn+.30),h+.10,h+.22)
            s=a-(r.uniform(2.5,4.) if r.random()<.6 else 0.)
    K.tiles=[]
    for m,(q,uv,_) in K.B.items(): v=np.concatenate(q);u=np.concatenate(uv);mesh('w_'+m,v,np.arange(len(v)).reshape(-1,4),K.M[m],uv=u.reshape(-1,4,2))
    for sd in(-1,1):
        a=np.arange(-76.9,-30.9,1.5);b=np.r_[8.5,9.3,10.2,11.2,12.4,14,16,18.5,22,26,31,37];S_,N_=np.meshgrid(a,b*sd);p=W2(S_.ravel(),N_.ravel());w=np.clip((np.abs(N_.ravel())-12.4)/14,0,1);z=(gs(S_.ravel())+.15)*(1-w)+(ground(p[:,0],p[:,1])+.05)*w+r.normal(0,.02,len(w))*(w>0);V=np.c_[p,z];i=np.arange(len(a)*len(b)).reshape(len(b),len(a));f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);f=f if sd>0 else f[:,::-1];j=np.abs(N_.ravel()[f]).max(1)<12.5
        mesh(f'sidewalk{sd}',V,f[j],scan('swalk','large_grey_tiles',3.,sat=.5,val=.50,notile=True,extra=grime),uv=V[f[j]][...,:2]);mesh(f'soil{sd}',V,f[~j],scan('soil','rocky_terrain_02',2.6,sat=.7,val=.50,tint=(1.,.92,.76),notile=True),uv=V[f[~j]][...,:2])
    gr=ph_model('grass_medium_01');n=8000;s=r.uniform(-73,-33,n);m=r.choice([-1,1],n)*np.where(r.random(n)<.10,r.uniform(11.1,11.95,n),r.uniform(12.6,34,n));pt_=np.sin(s/5.3+2*np.sin(m/4.1))+np.sin(m/3.7+1.5*np.sin(s/7.9))+r.normal(0,.6,n);p=W2(s,m);k=clear(p,.3)&((pt_>-.7)|(np.abs(m)<12.));p=p[k];s,m,pt_=s[k],m[k],pt_[k];z=np.where(np.abs(m)<12.4,gs(s)+.15,(gs(s)+.15)*(1-np.clip((np.abs(m)-12.4)/14,0,1))+(ground(p[:,0],p[:,1])+.05)*np.clip((np.abs(m)-12.4)/14,0,1));instances(gr[0],np.c_[p,z],r.random(len(p))*6.28,r.uniform(.35,.95,len(p))*np.clip(.8+.25*pt_,.5,1.3),'verge',.2,r);[bpy.data.objects.remove(o) for o in gr[1:]]
def vault(s0=-31.,s1=-18.,aw=2.7,ah=3.3):
    """the soffit in one curve instead of steps"""
    z=float(gs(-18))-.2+ah;a=np.linspace(0,np.pi,49);s=np.linspace(s0,s1-.001,14);V=[];UV=[]
    for q in s:
        for t in a: n=(aw-.035)*math.cos(t);V.append((*W2(q,n),z+(aw-.035)*math.sin(t)));UV.append((q,2.2+t*aw))
    i=np.arange(len(V)).reshape(len(s),len(a));F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);mesh('soffit',np.array(V),F,bpy.data.materials['citywall'],uv=np.array(UV)[F],smooth=True)
    for e in(s0-.006,s1+.006):                                                               # and the wall face around it, cut to the same curve
        r0,r1=aw-.035,aw+.42;V=[];UV=[]
        for t in a:
            for r in(r0,r1): V.append((*W2(e,r*math.cos(t)),z+r*math.sin(t)));UV.append((r*math.cos(t),3.3+r*math.sin(t)))
        i=np.arange(len(V)).reshape(-1,2);F=np.stack([i[:-1,0],i[:-1,1],i[1:,1],i[1:,0]],-1);mesh('soffit_rim',np.array(V),F,bpy.data.materials['citywall'],uv=np.array(UV)[F])
def rooftop(K,seed=31):
    """what people carry up to the roofs of the street: solar heaters, steel tanks, aerials, a dish or two, grass in the tiles"""
    r=np.random.default_rng(seed);H=[(*W2((a+b)/2+r.uniform(-.3,.3)*(b-a),sg*((n0+n1)/2+r.uniform(-.2,.35)*(n1-n0))),org+float(max(h,rz))-.55) for a,b,n0,n1,h,rz,sg,org in K.tops if a>14];H=np.array(H)[r.permutation(len(H))];n=len(H)//5
    n0=max(3,len(H)//9);kd=np.arange(n0)%3;a_=r.normal(0,.22,n0);z_=r.uniform(.85,1.05,n0);[instances(basin_heat(k),H[:n0][kd==k],a_[kd==k],z_[kd==k],f'heater{k}',.02,r) for k in range(3)]
    g=NT('aerial');m=g.done(g('BsdfPrincipled',Base_Color=(.16,.16,.165),Metallic=.8,Roughness=.5));V,F=[],[]
    for q in H[n0:n0+n]:
        h=r.uniform(1.6,3.2);a=r.random()*6.28;d=np.array([math.cos(a),math.sin(a),0]);L=[(q,q+[0,0,h],.018)]+[(q+[0,0,h-.12*j]-d*(.42-.05*j),q+[0,0,h-.12*j]+d*(.42-.05*j),.008) for j in range(4)]
        for p0,p1,w in L:
            t=np.array(p1)-p0;u=np.cross(t,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(t,u);v/=np.linalg.norm(v);k=len(V);V+=[np.array(e)+w*(math.cos(c)*u+math.sin(c)*v) for e in(p0,p1) for c in(0,2.09,4.19)];F+=[(k+i,k+(i+1)%3,k+3+(i+1)%3,k+3+i) for i in range(3)]
    mesh('aerials',np.array(V),np.array(F),m);T_=np.concatenate([t[0] for t in K.tiles]);T_=T_[(T_@np.r_[EX,0])>10];weeds(T_,5200,17)
def strays(last=False):
    """scan variants nobody planted still stand at the origin, in the middle of the road"""
    k=set(sum([[d.name for d in q] for q in __import__('lib')._C.values()],[]));n=0
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.parent is None and (o.data.name in k or 'bare0' in(o.data.name.split('.')[0],o.name.split('.')[0])) and o.location.length<.01: bpy.data.objects.remove(o);n+=1
    for o in list(bpy.data.objects):
        if o.name in bpy.data.objects and o.type=='MESH' and o.instance_type=='FACES' and not len(o.data.polygons): [bpy.data.objects.remove(c) for c in list(o.children)];bpy.data.objects.remove(o);n+=1
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.parent is None and o.name.split('.')[0] in('6d80a5','e08086') and o.location.length<.01: bpy.data.objects.remove(o);n+=1      # solar heaters: their masters lay before the gate
    for o in list(bpy.data.objects) if last else []:                                         # any other master copy left in the road before the gate
        if o.type!='MESH' or o.parent is not None or o.children or o.hide_render or o.instance_type!='NONE' or o.location.length>.5 or not len(o.data.vertices): continue
        b=np.array(o.bound_box)
        if np.abs(b[:,:2]).max()<2.5: k_=o.name.startswith('tank');print('stray removed' if k_ else 'at the origin',o.name,o.data.name,b.min(0).round(2),b.max(0).round(2));k_ and bpy.data.objects.remove(o);n+=k_
    print('strays removed',n)
def m_citywall(real=False):
    """the facing of the wall: large grey bricks in lime, a plinth of dressed stone, and what six hundred rainy seasons, saltpetre and masons' repairs have made of them"""
    g=NT('citywall_r' if real else 'citywall');M=g.math;uv=g('TexCoord').outputs['UV'];P=g('NewGeometry').outputs['Position'];sz=g('SeparateXYZ',Vector=uv);u,v=sz.outputs[0],sz.outputs[1]
    wob=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=uv,i1=g('CombineXYZ',X=M('MULTIPLY',M('SUBTRACT',g.noise(P,.55,3),.5),.05),Y=M('MULTIPLY',M('SUBTRACT',g.noise(P,.38,3),.5),.07),Z=0.))      # no course is dead level
    def bond(w,h,mort,c1,c2,cm):
        b=g('TexBrick',Vector=wob,Color1=c1,Color2=c2,Mortar=cm,Scale=1.);b.offset=.5;b.squash=1.
        for k,q in(('Mortar Size',mort),('Mortar Smooth',.25),('Bias',0.),('Brick Width',w),('Row Height',h)): b.inputs[k].default_value=q
        return b.outputs['Color'],b.outputs['Fac']
    cb,fb=bond(.41,.098,.0065,(.150,.155,.160,1),(.070,.075,.081,1),(.215,.208,.190,1));cs,fs=bond(1.05,.36,.006,(.205,.200,.188,1),(.120,.120,.116,1),(.060,.058,.052,1));low=M('LESS_THAN',v,1.18);c=g.mix(low,cb,cs);fm=g.mix(low,fb,fs)
    if real: c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];fm=0.                        # laid one by one: every brick brings its own colour
    fine=g.noise(P,21.,6,.7);mid=g.noise(P,4.2,6,.66);big=g.noise(P,.33,6,.62);c=g.mix(1.,c,g.mix(g.ramp(fine,.28,.72),(.72,.72,.72),(1.26,1.25,1.22)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(big,.3,.7),(.66,.68,.72),(1.22,1.17,1.08)),'MULTIPLY')
    vo=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g('CombineXYZ',X=M('MULTIPLY',u,.26),Y=M('MULTIPLY',v,.42),Z=0.),Scale=1.,Randomness=.5);pr=g('SeparateColor',i0=vo.outputs[1]).outputs[0];mend=M('MULTIPLY',g.ramp(M('ADD',vo.outputs[0],M('MULTIPLY',M('SUBTRACT',mid,.5),.10)),.235,.205),M('GREATER_THAN',pr,.62));c=g.mix(M('MULTIPLY',mend,.62),c,g.mix(1.,c,g.mix(pr,(1.35,1.34,1.30),(.62,.63,.66)),'MULTIPLY'))      # panels laid new, some in paler, some in darker brick
    st=g.noise(g.scale(uv,(2.3,.085,1)),1.,6,.68);run=M('MULTIPLY',g.ramp(st,.47,.66),g.ramp(v,1.6,8.4,.16,1.));c=g.mix(M('MULTIPLY',run,.84),c,(.026,.027,.026));lm=M('MULTIPLY',g.ramp(g.noise(g.scale(uv,(1.7,.055,3.)),1.,6,.70),.56,.72),M('MULTIPLY',g.ramp(v,1.2,3.4),g.ramp(mid,.34,.62,.25,1.)));c=g.mix(M('MULTIPLY',lm,.50),c,(.34,.335,.315));crown=M('MULTIPLY',g.ramp(M('ADD',v,M('MULTIPLY',M('SUBTRACT',g.noise(P,.9,5,.7),.5),2.6)),7.4,9.0),.55);c=g.mix(crown,c,(.036,.038,.030))                              # rain runs down from every joint of the parapet
    sa=M('MULTIPLY',g.ramp(M('ADD',M('MULTIPLY',big,.6),M('MULTIPLY',mid,.4)),.50,.62),g.ramp(M('ABSOLUTE',M('SUBTRACT',v,1.9)),2.1,.3));c=g.mix(M('MULTIPLY',sa,.42),c,(.33,.325,.305))      # saltpetre
    mo=M('MULTIPLY',g.ramp(g.noise(P,1.1,7,.7),.52,.66),g.ramp(v,1.5,.1));c=g.mix(M('MULTIPLY',mo,.75),c,(.045,.055,.024));foot=g.ramp(v,.75,.05,0,.7);c=g.mix(M('MULTIPLY',foot,g.ramp(mid,.3,.6)),c,(.105,.088,.066))
    top=g.ramp(g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs[2],.6,.8);c=g.mix(top,c,g.mix(1.,g.mix(g.ramp(big,.3,.7),(.070,.069,.064),(.150,.143,.128)),g.mix(g.ramp(mid,.3,.65),(1.12,1.1,1.06),(.62,.64,.60)),'MULTIPLY'))      # the walk on top: worn paving, dust, dry moss
    h=M('ADD',M('MULTIPLY',fm,-.011),M('ADD',M('MULTIPLY',fine,.007),M('MULTIPLY',mid,.010)));b=g('BsdfPrincipled',Base_Color=c,Roughness=.93,Normal=g.bump(h,1.));b.inputs['Specular IOR Level'].default_value=.2;return g.done(b)
def m_ashlar():
    """dressed limestone of the arch ring, each block its own"""
    g=NT('ashlar');P=g('NewGeometry').outputs['Position'];M=g.math;rd=g('NewGeometry').outputs['Random Per Island'];f=g.noise(P,17.,7,.7);m=g.noise(P,2.6,6,.66);c=g.mix(rd,(.13,.130,.124),(.27,.262,.244));c=g.mix(1.,c,g.mix(g.ramp(f,.28,.72),(.72,.72,.71),(1.22,1.21,1.18)),'MULTIPLY');c=g.mix(g.ramp(m,.50,.72,0,.6),c,(.055,.055,.050));b=g('BsdfPrincipled',Base_Color=c,Roughness=.9,Normal=g.bump(M('ADD',M('MULTIPLY',f,.008),M('MULTIPLY',m,.012)),1.));b.inputs['Specular IOR Level'].default_value=.25;return g.done(b)
def lawn(n=420,seed=77):
    """the green the satellite sees south of the avenue is an old garden, not a billiard table: fruit trees, a few big ones, shrubs along its paths"""
    import shapely,basin;r=np.random.default_rng(seed);s=r.uniform(-8,95,n);m=-r.uniform(82,175,n);p=W2(s,m);g=shapely.from_wkb(np.load(R+'geo/b_wkb.npy',allow_pickle=True));t=shapely.STRtree(g);bad=np.zeros(n,bool);bad[np.unique(t.query(shapely.points(p[:,0],p[:,1]),predicate='dwithin',distance=2.)[0])]=True
    row=np.abs(np.sin(s*math.pi/6.3))<.35;k=~bad&(basin.bil(basin.ndv,p[:,0],p[:,1],10.)>.30)&((r.random(n)<.45)|row);h=np.where(r.random(n)<.18,r.uniform(6.5,10.5,n),np.where(row,r.uniform(2.4,3.8,n),r.uniform(1.,2.6,n)));basin.plant(p[k,0],p[k,1],h[k],dict(ever0=.28,ever1=.24,ever3=.20,rust0=.10,gold0=.12,euc0=.06),seed,'lwn',tilt=.06);print('garden',int(k.sum()))
    s=r.uniform(-116,-102.5,420);m=r.choice([-1,1],420)*r.uniform(13.5,75,420);k=(np.sin(s*.9+m*.31)+np.sin(m*.23)+r.normal(0,.6,420)>-.7);p=W2(s,m)[k];k2=~HW(p[:,0],p[:,1],.6);p=p[k2];basin.plant(p[:,0],p[:,1],r.lognormal(-.15,.38,len(p)).clip(.4,2.2),dict(ever0=.34,ever3=.30,ever1=.26,rust0=.06,gold0=.02),seed+1,'lwo',tilt=.10)      # undergrowth between the trees across the road
def m_nearbark():
    """old trunks the bird passes within a few metres. The wood has no unwrapping, so no normal map: relief comes from the scanned height. Grey-brown, darker where rain runs down, pale lichen on the weather side, dust at the foot"""
    g=NT('nearbark');M=g.math;P=g('NewGeometry').outputs['Position'];N=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs
    def t(n,k,c):
        i=bpy.data.images.load(R+f'ph/tex/bark_willow_02/{n}.jpg',check_existing=True);i.colorspace_settings.name='sRGB' if c else 'Non-Color';return g('TexImage',_set={'image':i,'projection':'BOX','projection_blend':.35},Vector=g.scale(P,(1/k,1/k,1/(k*1.5)))).outputs[0]
    c=g.mix(.76,g('HueSaturation',Hue=.5,Saturation=.42,Value=.74,Fac=1.,Color=t('Diffuse',1.5,1)).outputs[0],(.092,.084,.073));big=g.noise(P,.75,5,.62);c=g.mix(1.,c,g.mix(g.ramp(big,.32,.68),(.66,.66,.67),(1.22,1.19,1.12)),'MULTIPLY')
    run=g.ramp(g.noise(g.scale(P,(3.2,3.2,.35)),1.,5,.62),.48,.70);c=g.mix(M('MULTIPLY',run,.62),c,g.mix(1.,c,(.42,.42,.42),'MULTIPLY'));li=M('MULTIPLY',g.ramp(g.noise(P,2.3,6,.70),.57,.64),g.ramp(M('ADD',N[2],M('MULTIPLY',N[1],.5)),-.2,.6));c=g.mix(M('MULTIPLY',li,.55),c,(.235,.240,.205))
    h=M('ADD',M('MULTIPLY',g('SeparateColor',i0=t('Displacement',1.5,0)).outputs[0],.010),M('MULTIPLY',g.noise(g.scale(P,(1.,1.,.4)),3.2,3,.5),.034));b=g('BsdfPrincipled',Base_Color=c,Roughness=.92,Normal=g.bump(h,1.,.8));b.inputs['Specular IOR Level'].default_value=.25;return g.done(b)
def leafy(prefix,seed=8,keep=.80):
    """crowns the bird brushes past: every card of the library tree becomes a twig end with three pointed leaves"""
    r=np.random.default_rng(seed);done={};bk=m_nearbark()
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.parent is None or not o.parent.name.startswith(prefix): continue
        d=o.data
        if d.name not in done:
            g=lambda c,a,n,t:(lambda q:(c.foreach_get(a,q),q)[1])(np.empty(n,t));v=g(d.vertices,'co',len(d.vertices)*3,'f4').reshape(-1,3);F=g(d.loops,'vertex_index',len(d.loops),'i4').reshape(-1,3);mi=g(d.polygons,'material_index',len(d.polygons),'i4');C=g(d.color_attributes[0].data,'color',len(d.loops)*4,'f4').reshape(-1,3,4)[:,0,:3];lf=mi==0;nc=int(lf.sum())//2;Q=v[:nc*4].reshape(-1,4,3);cc=C[lf][::2][:nc] if (F[1]//4==F[0]//4).all() else C[lf][:nc];k=r.random(nc)<keep;Q=Q[k];cc=cc[k];m=len(Q);a,l,b,q=Q[:,0],Q[:,1],Q[:,2],Q[:,3];ax=b-a;W=q-l;V,FF,CC=[],[],[];nv=0
            for at,ang,sz in((.62,0.,.52),(.42,.95,.44),(.30,-1.0,.40)):
                L=np.linalg.norm(ax,axis=1,keepdims=True);y=ax/L;x=W/(np.linalg.norm(W,axis=1,keepdims=True)+1e-9);nr=np.cross(x,y);an=(ang+r.normal(0,.25,m))[:,None];d_=y*np.cos(an)+x*np.sin(an)+nr*r.normal(0,.28,(m,1));d_/=np.linalg.norm(d_,axis=1,keepdims=True);w_=np.cross(d_,nr+.35*x*r.normal(0,1,(m,1)));w_/=np.linalg.norm(w_,axis=1,keepdims=True);p0=a+ax*(at-.12);sl=L*sz*r.uniform(.75,1.2,(m,1));wd=sl*r.uniform(.17,.24,(m,1));cu=nr*sl*r.uniform(-.10,.02,(m,1))
                P=np.stack([p0,p0+d_*sl*.36+w_*wd*.95,p0+d_*sl*1.02+cu*1.6,p0+d_*sl*.44-w_*wd*.95+cu*.4],1);i=nv+np.arange(m)[:,None]*4;V.append(P.reshape(-1,3));FF.append(np.concatenate([i+[0,1,2],i+[0,2,3]],1).reshape(-1,3));CC.append(np.repeat(cc*r.uniform(.78,1.25,(m,1)),2,0));nv+=4*m
            wd=~lf;V.append(v);FF.append(F[wd]+nv);CC.append(C[wd]);fm=np.r_[np.zeros(sum(len(q) for q in FF[:3])),np.ones(int(wd.sum()))];n=mesh('leafy',np.concatenate(V),np.concatenate(FF),[d.materials[0],bk],col=np.clip(np.concatenate(CC),0,1),fmat=fm);n.data.polygons.foreach_set('use_smooth',fm>0);n.data.update();done[d.name]=n.data;bpy.data.objects.remove(n);print('leafy',d.name,m)      # the scan's wood is coarse once it is grown to this height: lit facet by facet it shows as rings
        o.data=done[d.name]
def fan(V,r,k=13):
    """the library leaf is a crescent five times as wide as it is high; a ginkgo leaf is a fan about 1.7 times as wide as high on a stalk of its own length, and it hangs. Same area, right shape"""
    b=V[:,9];u=lambda q:q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-9);m=len(V);c=V[:,0];rim=V[:,5:9].mean(1);H=np.linalg.norm(rim-b,axis=1,keepdims=True);y0=u(c-b);y=u(rim-c+1e-6);x=V[:,8]-V[:,5];z=np.array([0,0,1.])
    y0=u(y0-z*r.uniform(0,.45,(m,1)));y=u(y*.6+y0*.6-z*r.uniform(.05,.85,(m,1)));x=u(x-y*(x*y).sum(1,keepdims=True));n=np.cross(x,y);ln=H*r.uniform(1.0,2.0,(m,1));c=b+y0*ln;R_=np.minimum(1.13*H,.050)
    al=np.radians(r.uniform(46,84,(m,1)));cup=r.normal(.10,.13,(m,1));tw=r.normal(0,.10,(m,1));nt=r.uniform(.90,1.04,(m,1));o=np.empty((m,k,3),'f4')
    for i,(f,q) in {1:(-1.10,.60),5:(-1.,1.),6:(-.33,None),7:(.33,None),8:(1.,1.),4:(1.10,.60)}.items():
        a=al*f*(1+r.normal(0,.05,(m,1)));q=nt*r.uniform(.97,1.05,(m,1)) if q is None else q*r.uniform(.90,1.06,(m,1));o[:,i]=c+R_*q*(x*np.sin(a)+y*np.cos(a)-n*(cup*f*f-tw*f+r.normal(0,.035,(m,1))))
    o[:,0]=o[:,12]=c;q=r.uniform(.58,1.0,(m,1));a=al*r.normal(0,.10,(m,1));o[:,2]=c+R_*nt*q*(x*np.sin(a)+y*np.cos(a)-n*r.normal(0,.05,(m,1)));o[:,3]=o[:,2];o[:,9]=b;o[:,10]=b+x*H*.045;o[:,11]=c+x*H*.022;return o
def tufts(v,live,k,r,part,reach=.13):
    """on an old tree the fans stand in rosettes, five to eight from one knob, and the twig between is bare: some of the sites give their fans to the nearest one that stays"""
    if part<=0 or not len(live): return v
    from scipy.spatial import cKDTree
    v=v.copy();b=v[live,k-4];S,i=np.unique(b.round(4),axis=0,return_inverse=True);i=i.ravel();stay=r.random(len(S))>part;d,j=cKDTree(S[stay]).query(S);to=np.where((d<reach)[:,None],S[stay][j],S);v[live]+=(to-S)[i][:,None].astype(v.dtype);print('tufts',len(S),'->',len(np.unique(to,axis=0)));return v
NOTCH=[0]                                                                                    # how many gaps a crown has where a limb is missing or the wind has been through
def spurs(names,k=13,size=.62,both=.9,seed=6,stalk=True,tuft=None):
    """fans at the size a botanist measures (6-7 cm across), two to a short shoot; the vertices thin() has collapsed are left behind"""
    for i,nm in enumerate(names):
        old=next((o.data for o in bpy.data.objects if o.name.split('.')[0]==nm and o.type=='MESH'),None)
        if old is None or old.get('spur'): continue
        r=np.random.default_rng(seed+i);g=lambda c,a,n,t:(lambda q:(c.foreach_get(a,q),q)[1])(np.empty(n,t));v=g(old.vertices,'co',len(old.vertices)*3,'f4').reshape(-1,k,3);n=len(v);ls=g(old.loops,'vertex_index',len(old.loops),'i4');nl=len(ls)//n;od=(np.argsort(ls[::3]//k,kind='stable')[:,None]*3+np.arange(3)).ravel();ls=ls[od];assert len(ls)%n==0 and (ls.reshape(n,nl)//k==np.arange(n)[:,None]).all()
        uv=g(old.uv_layers[0].data,'uv',len(ls)*2,'f4').reshape(-1,2)[od].reshape(n,nl,2);co=g(old.color_attributes[0].data,'color',len(ls)*4,'f4').reshape(-1,4)[od].reshape(n,nl,4) if old.color_attributes else None;ls=ls.reshape(n,nl)%k
        live=np.where(np.ptp(v,axis=1).max(1)>1e-4)[0]
        if NOTCH[0]: b0=v[live,k-4];H_=np.ptp(b0[:,2]);cn=b0[r.choice(len(b0),NOTCH[0])];rd=H_*r.uniform(.045,.12,NOTCH[0]);ins=(np.linalg.norm((b0[:,None]-cn[None])*[1,1,.8],axis=2)<rd[None]).any(1);live=live[~(ins&(r.random(len(live))>.10))]
        v=tufts(v,live,k,r,float(os.environ.get('TUFT',.5)) if tuft is None else tuft);b=v[:,k-4:k-3];d=v-b;two=live[r.random(len(live))<both];ax=r.normal(size=(len(two),3));ax/=np.linalg.norm(ax,axis=1,keepdims=True);a=r.uniform(.7,2.2,len(two))[:,None,None];x=d[two];kx=np.cross(ax[:,None],x);kk=(x*ax[:,None]).sum(2,keepdims=True)*ax[:,None];y=x*np.cos(a)+kx*np.sin(a)+kk*(1-np.cos(a))
        V=np.concatenate([b[live]+d[live]*size*np.exp(r.normal(-.10,.33,len(live))).clip(.36,1.7)[:,None,None],b[two]+y*size*np.exp(r.normal(-.24,.34,len(two))).clip(.32,1.5)[:,None,None]]);sel=np.r_[live,two];m=len(V);V=fan(V,r,k) if k==13 else V;L=(ls[sel]+np.arange(m)[:,None]*k).reshape(-1,3)
        T_=[tuple(q) for q in ls[0].reshape(-1,3)];F_=[(0,1,5),(0,5,6),(0,6,2),(0,2,7),(0,7,8),(0,8,4)]+([(9,10,11)] if stalk else [])            # a fan with the notch in its middle needs six facets, not nine
        cu={int(q):uv[:,int(np.where(ls[0]==q)[0][0])] for q in range(k) if (ls[0]==q).any()};cc={q:co[:,int(np.where(ls[0]==q)[0][0])] for q in cu} if co is not None else None
        W_=np.array(F_).ravel();ls=np.tile(W_,(n,1));uv=np.stack([cu[q] for q in W_],1);fc=np.array(F_[:6]);uu={1:-1.,5:-1.,6:-.33,2:0.,7:.33,8:1.,4:1.};vv={1:.6,5:1.,6:1.,2:.85,7:1.,8:1.,4:.6}
        for j,(o_,p_,q_) in enumerate(fc if k==13 else []): uv[:,3*j]=((uu[p_]+uu[q_])/2,0.);uv[:,3*j+1]=(uu[p_],vv[p_]);uv[:,3*j+2]=(uu[q_],vv[q_])      # ribs run out from the stalk
        co=np.stack([cc[q] for q in W_],1) if co is not None else None;L=(ls[sel]+np.arange(m)[:,None]*k).reshape(-1,3)
        if co is not None: q_=r.random(m);tt=r.normal(1,.17,(m,1)).clip(.55,1.5)*np.where((q_<.15)[:,None],(.66,.90,.62),np.where((q_>.93)[:,None],(.60,.42,.40),np.where((q_>.76)[:,None],(1.05,1.10,1.5),(1.,1.,1.))));CO_=co[sel].copy();CO_[...,:3]*=tt[:,None]
        o=mesh(nm+'_spur',V.reshape(-1,3),L,list(old.materials),uv=uv[sel].reshape(-1,3,2),col=CO_.reshape(-1,3,4) if co is not None else None,smooth=False);me=o.data;bpy.data.objects.remove(o);me['spur']=1;me['thin']=1
        for q in bpy.data.objects:
            if q.type=='MESH' and q.data==old: q.data=me
        old.name=nm+'_old';me.name=nm;bpy.data.meshes.remove(old);print('spurs',nm,n,'->',m)
def leaftone():
    """no two sides of a ginkgo turn on the same day: greener where the crown shades itself, paler at the tips, rust in patches; what lies on the ground is browner and lets less light through"""
    from lib import NT
    def tint(m,A,old):
        t=m.node_tree;N=t.nodes;L=t.links;P=N.new('ShaderNodeNewGeometry').outputs['Position']
        def noise(k,d,o=0.):
            n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=k;n.inputs['Detail'].default_value=d;v=N.new('ShaderNodeVectorMath');v.operation='ADD';v.inputs[1].default_value=(o,o*1.7,o*.6);L.new(P,v.inputs[0]);L.new(v.outputs[0],n.inputs['Vector']);return n.outputs[0]
        def ramp(f,stops):
            r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements
            while len(e)<len(stops): e.new(.5)
            for q,(x,c) in zip(e,stops): q.position=x;q.color=(*c,1)
            L.new(f,r.inputs[0]);return r.outputs[0]
        def mul(a,b):
            q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs[0].default_value=1.;L.new(a,q.inputs[6]);L.new(b,q.inputs[7]);return q.outputs[2]
        w=mul(ramp(noise(.95,3),A[0]),ramp(noise(21.,2,3.),A[1]))
        for q in list(N):
            i=q.inputs.get('Base Color') if q.type=='BSDF_PRINCIPLED' else q.inputs.get('Color') if q.type=='BSDF_TRANSLUCENT' else None
            if i is None: continue
            c=i.links[0].from_socket if i.links else None
            if c: L.new(mul(c,w),i)
            else: i.default_value=tuple(np.array(i.default_value[:3])*.9)+(1,)
        m['toned']=1
    crown=[[(.30,(.66,.80,.72)),(.42,(.88,.95,.86)),(.52,(1.02,1.,.95)),(.62,(1.10,1.06,1.10)),(.74,(1.02,.86,.70))],[(.30,(.58,.52,.42)),(.41,(.84,.82,.76)),(.52,(1.,1.,1.)),(.66,(1.14,1.15,1.40))]]
    earth=[[(.34,(.52,.44,.38)),(.50,(.80,.72,.62)),(.66,(1.,.92,.82))],[(.36,(.34,.24,.22)),(.46,(.62,.50,.42)),(.54,(.92,.84,.76)),(.68,(1.12,1.10,1.20))]]
    done={}
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        low=o.name.startswith('litter')
        for k,m in enumerate(o.data.materials):
            if m is None or not m.name.startswith('ginkgo_leaf') or m.get('toned'): continue
            if low:
                if m.name not in done: q=m.copy();q.name='fallen_leaf';tint(q,earth,m);done[m.name]=q
                o.data.materials[k]=done[m.name]
    for m in list(bpy.data.materials):
        if m.name.startswith('ginkgo_leaf') and m.users and not m.get('toned') and m.node_tree: tint(m,crown,m)
    print('leaf tones',[m.name for m in bpy.data.materials if m.get('toned')])
def share():
    """the same car bought twice is one mesh in memory"""
    import hashlib;D={};n=0
    for m in list(bpy.data.meshes):
        if len(m.polygons)<8000 or not m.users: continue
        v=np.empty(len(m.vertices)*3,'f4');m.vertices.foreach_get('co',v);h=(len(m.loops),hashlib.md5(v.tobytes()).hexdigest(),tuple((x.name.split('.')[0],round(sum(next((q.inputs[0].default_value[:3] for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),(0,))),3)) if x and x.node_tree else None for x in m.materials))
        if h in D:
            for o in [o for o in bpy.data.objects if o.data==m]: o.data=D[h];n+=len(m.polygons)
            m.users or bpy.data.meshes.remove(m)
        else: D[h]=m
    print('shared polygons',n)
def m_caihua(up=1.):
    """beam painting: blue and green fields in turn, gold and white outlines, a medallion in every field, faded by weather"""
    g=NT('caihua');M=g.math;q=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']).outputs;u,v=M('DIVIDE',q[0],1.5),M('FRACT',M('DIVIDE',q[1],.60));f=M('FRACT',u);par=M('LESS_THAN',M('FRACT',M('MULTIPLY',u,.5)),.5);d=M('ABSOLUTE',M('SUBTRACT',f,.5));e=M('ABSOLUTE',M('SUBTRACT',v,.5));c=g.mix(par,(.035,.105,.19),(.035,.125,.075));c=g.mix(M('GREATER_THAN',M('ADD',d,M('MULTIPLY',e,.35)),.40),c,(.22,.045,.03));ed=M('ABSOLUTE',M('SUBTRACT',M('ADD',d,M('MULTIPLY',e,.35)),.40));c=g.mix(M('LESS_THAN',ed,.022),c,(.46,.32,.10));c=g.mix(M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',ed,.040)),.009),c,(.55,.54,.48));rr=M('ADD',M('POWER',M('DIVIDE',d,.16),2.),M('POWER',M('DIVIDE',e,.36),2.));c=g.mix(M('LESS_THAN',rr,1.),c,(.46,.32,.10));c=g.mix(M('LESS_THAN',rr,.62),c,(.13,.03,.025));c=g.mix(M('GREATER_THAN',e,.44),c,(.42,.30,.10))
    p=g('NewGeometry').outputs['Position'];c=g.mix(M('MULTIPLY',g.ramp(g.noise(p,3.,7,.7),.45,.70),.6),c,(.10,.085,.07));c=g.mix(1.,c,(up,up,up*1.05),'MULTIPLY') if up!=1. else c;return g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.7))
def weeds(P,n,seed=3):
    """grass between the tiles of a roof nobody climbs"""
    r=np.random.default_rng(seed);k=r.choice(len(P),n,replace=False);k=k[np.sin(P[k,0]*.9+2*np.sin(P[k,1]*.8))+r.normal(0,.5,n)>.1];g=ph_model('grass_medium_01');instances(g[0],P[k]+[0,0,.02],r.random(len(k))*6.28,r.uniform(.22,.7,len(k)),'gweed',.3,r);[bpy.data.objects.remove(o) for o in g[1:]]
def prune(far=.75):
    """a limb that sticks out of the crown with no leaf near it was the scanned tree's dead top: sawn off"""
    from scipy.spatial import cKDTree;done=0
    for me in {o.data for o in bpy.data.objects if o.type=='MESH' and re.match(r'(ever|euc|rust|gold|cyp)\d',o.data.name)}:
        if me.get('pruned') or len(me.polygons)<3000: continue
        n=len(me.vertices);v=np.empty(n*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);mi=np.empty(len(me.polygons),'i4');me.polygons.foreach_get('material_index',mi);lt=np.empty(len(mi),'i4');me.polygons.foreach_get('loop_total',lt);ls=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',ls)
        if (lt!=3).any() or mi.max()<1: continue
        F=ls.reshape(-1,3);c=v[F].mean(1);L=c[mi==0];w=np.where(mi==1)[0];H=L[:,2].max();d=cKDTree(L[::3]).query(c[w],workers=2)[0]/H;bad=w[(d>far*.05)&(c[w,2]>.42*H)]
        me['pruned']=1
        if len(bad): k=np.unique(F[bad]);keep=np.ones(n,bool);keep[k]=False;t=cKDTree(v[np.unique(F[w[d<far*.05]])]) if (d<far*.05).any() else None;v[k]=t.data[t.query(v[k])[1]] if t else v[k];me.vertices.foreach_set('co',v.ravel());me.update();done+=len(bad);print('  sawn',me.name,len(bad))
    print('dead wood faces',done)
def sparse(rx,keep=.45,least=20000):
    """trees no nearer than the next street: fewer sprays, each as much larger, the same mass of green for half the memory"""
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    a0=a1=0
    for me in list({o.data for o in bpy.data.objects if o.type=='MESH' and re.match(rx,o.data.name)}):
        if me.get('sparse') or len(me.polygons)<least: continue
        nf=len(me.polygons);lt=np.empty(nf,'i4');me.polygons.foreach_get('loop_total',lt)
        if (lt!=lt[0]).any(): continue
        k=int(lt[0]);n=len(me.vertices);v=np.empty(n*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);mi=np.empty(nf,'i4');me.polygons.foreach_get('material_index',mi);F=np.empty(nf*k,'i4');me.loops.foreach_get('vertex_index',F);F=F.reshape(-1,k);lf=mi==0;L=F[lf];sm=np.empty(nf,bool);me.polygons.foreach_get('use_smooth',sm)
        e=np.concatenate([L[:,[i,i+1]] for i in range(k-1)]);nc,lab=connected_components(coo_matrix((np.ones(len(e),'i1'),(e[:,0],e[:,1])),shape=(n,n)),directed=False);cnt=np.bincount(lab[L[:,0]],minlength=nc)
        if cnt.max()>64: print('  not in sprays',me.name,cnt.max());continue
        r=np.random.default_rng(5);kp=r.random(nc)<keep;gone=lf&~kp[lab[F[:,0]]];sv=np.zeros(n,bool);sv[L.ravel()]=True;c=np.stack([np.bincount(lab[sv],v[sv][:,j],nc) for j in range(3)],1)/np.bincount(lab[sv],minlength=nc).clip(1)[:,None];v[sv]=c[lab[sv]]+(v[sv]-c[lab[sv]])*keep**-.44
        G=~gone;u=np.unique(F[G]);mp=np.full(n,-1);mp[u]=np.arange(len(u));uv=co=None
        if me.uv_layers: uv=np.empty(nf*k*2,'f4');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(nf,k,2)[G]
        if me.color_attributes and me.color_attributes[0].domain=='CORNER': co=np.empty(nf*k*4,'f4');me.color_attributes[0].data.foreach_get('color',co);co=co.reshape(nf,k,4)[G]
        elif me.color_attributes: continue
        o=mesh('sp_'+me.name,v[u],mp[F[G]],list(me.materials),uv=uv,col=co,fmat=mi[G]);m2=o.data;m2.polygons.foreach_set('use_smooth',sm[G]);bpy.data.objects.remove(o);m2['sparse']=1;m2['pruned']=1
        for q in bpy.data.objects:
            if q.type=='MESH' and q.data==me: q.data=m2
        a0+=nf;a1+=int(G.sum());nm=me.name;bpy.data.meshes.remove(me);m2.name=nm
    print('sparse',rx,a0,'->',a1)
def halve():
    """the cast is small in this half of the flight: their 1024-pixel skins are read at half size (0.6 GB less)"""
    import people,cv2,hashlib
    D=os.path.join(os.environ.get('TMPDIR','/tmp'),'half_skins');os.makedirs(D,exist_ok=True);n=0
    for im in bpy.data.images:
        p=bpy.path.abspath(im.filepath)
        if not p.startswith(people.PD) or im.size[0]<1024: continue
        q=os.path.join(D,hashlib.md5(p.encode()).hexdigest()[:12]+'.png')
        if not os.path.exists(q): a=cv2.imread(p,cv2.IMREAD_UNCHANGED);cv2.imwrite(q,cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        cs=im.colorspace_settings.name;im.filepath=q;im.reload();im.colorspace_settings.name=cs;n+=1
    print('skins halved',n)
# the mist: a sea of it over the plain outside the gate, a breath of it in the street within, which fills while the bird is not looking
SEA=dict(sigma=.036,thick=16.,inn=.45,soft=7.,billow=7.,plumes=0,sea=.065,rise=[225,330],near=1500.,sunk=.28,skyk=.6,even=.65,belt=[540.,62.,.0065,760.],wind=[3.4,1.3],foot=.8,base=.00008,lane=(6.6,.10),rag=.35,shade='shade_fly.npy',bank=(30.,74.,7.5),tide=3.8,clk=0,gate=float(gs(-18))-.2)
def yard():
    """the stone yard and building ground west of the town, bare on the satellite picture: sheds, scrub and young trees stand about on it"""
    from basin import plant,bil,ndv;r=np.random.default_rng(64);x,y=r.uniform(-1330,-820,5200),r.uniform(-1400,-890,5200);k=(bil(ndv,x,y,10.)<.34)&(np.sin(x/31+1.7*np.sin(y/47))+np.sin(y/27+x/83)+r.normal(0,.5,len(x))>.35);x,y=x[k],y[k];plant(x,y,np.clip(r.lognormal(1.45,.4,len(x)),1.6,10),dict(ever0=.3,ever1=.25,ever3=.25,rust0=.2),65,'yrd',z=ground(x,y));print('yard',len(x))
def true_gate(o):
    """for the shots that see the gate from far down the street: the bastion, tower and paving after photographs in place of the first draft. o: the ground sheet, already lowered along the street"""
    import street,westgate,roof;street.GATE.update(m='citywall',old=True,real=True,ring=False);bai.Kit.more=dict(citywall=m_citywall,ashlar=m_ashlar,caihua=m_caihua,deck=lambda:scan('k_deck','large_grey_tiles',2.3,sat=.35,val=.44,wet=.5,notile=True,extra=roof.aged),paper=lambda:bai.m_plain_('k_paper',(.30,.245,.165),.9),gilt=lambda:bai.m_plain_('k_gilt',(.20,.125,.042),.6),dgb=lambda:bai.m_plain_('k_dgb',(.055,.115,.17),.7),dgg=lambda:bai.m_plain_('k_dgg',(.05,.13,.085),.7))
    v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=corridor(v[:,0],v[:,1],-86.,20.,72.);q_=v[k,:2];v[k,2]=np.minimum(v[k,2],westgate.zone(q_@EX,q_@EN)-.7);o.data.vertices.foreach_set('co',v.ravel());o.data.update()
    def after(K): TN=len(K.tiles);westgate.ground_real(K,grime);westgate.beside(K,1);westgate.lanterns();westgate.flush_more(K,TN)
    return after
def same_street():
    """the street of the last flight, house for house and tree for tree, for the shots that look down it earlier in the film. Returns which trees are missing from the row"""
    import street;street.SQUARE[0]=True;street.FRONT[0]=True;street.HEDGE[0]=False;street.WORN[0]=.34;street.CARPET[0]=True;street.GATE.update(ring=False);street.WEST[0]=-76.;bai.HUE=.8;bai.Kit.endvar=True;street.GK[:]=[.74,1.32,.88,4.0,6.9];street.LITTER[0]=300000;q=np.random.default_rng(23);return lambda s_,m_:s_>34 and q.random()<.13
def street_life():
    """cars at the kerb, scooters, stalls, covers and cracks as in the last flight; and heads that turn"""
    import westgate;from wake import autumn_stages;strays();westgate.forecourt();autumn_stages(True);strays(True);leaftone();share();prune()
def gate_shot(part=0):
    """part 1: down the street into the arch; part 2: out of it and up. The seam lies in the dark of the vault, where neither half can see what the other leaves out"""
    import film as f
    street_().GATE['real']=True                                                              # before anything asks for it: road, yards and trees outside depend on it
    E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK');bai.Kit.endvar=True;DR0[0]=-312 if part==1 else 168;HEDGE[0]=False;__import__('people').WINTER[0]=True;__import__('people').COATS[0]=1.;__import__('people').ROOM[0]=True;LAID[0]=1e9
    os.environ.setdefault('SKYB','1.45');sky(os.environ.get('SK','autumn_field_puresky'),E_('LA',228),E_('SS',1.25),tilt=E_('TL',5.6),sun=[.002]*3);sun_E=[4.45*E_('SB',2.3),3.86*E_('SB',2.3),2.80*E_('SB',2.3)];__import__('lib').sunlamp(max(sun_E),[q/max(sun_E) for q in sun_E]);E_('CS',1) and cloudshade((*W2(40.,0.),E_('CR',420.)),cover=E_('CC',.50),seed=(E_('CX',0.),E_('CY',0.)));__import__('basin').GULLY[0]=True;__import__('basin').WALLD[0]=E_('WD',1.4);__import__('trees2').VARY[0]=True;__import__('trees2').GLOW[0]=E_('GL',.42);__import__('basin').CV[:]=[(.66,.72,.64),(1.32,1.26,1.18),2.4];f.basin();o=bpy.data.objects['in'];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=corridor(v[:,0],v[:,1],-14,410,33.)|corridor(v[:,0],v[:,1],-82,-10,27.);v[k,2]-=1.6;k=HW(v[:,0],v[:,1],3.);v[k,2]-=1.2;k=corridor(v[:,0],v[:,1],-77.,13.,63.);v[k,2]-=2.6;k=corridor(v[:,0],v[:,1],-168.,-104.,30.);v[k,2]-=1.4;k=corridor(v[:,0],v[:,1],-86.,20.,72.);q_=v[k,:2];v[k,2]=np.minimum(v[k,2],__import__('westgate').zone(q_@EX,q_@EN)-.7);o.data.vertices.foreach_set('co',v.ravel());o.data.update();bpy.context.scene.cycles.diffuse_bounces=4;bpy.context.scene.cycles.max_bounces=9;bpy.context.scene.cycles.use_light_tree=False;bpy.context.scene.cycles.transparent_max_bounces=8
    bs_=__import__('basin');bs_.FLEET[0]=fleet.variants;BX=(-13.,E_('W1',206. if part==1 else 150.),E_('WN',92.));BO=(-172.,-35.,E_('WO',104.));sk=lambda x,y:OUT(x,y)|HW(x,y,5.)|corridor(x,y,BX[0]-4,BX[1]+4,BX[2]+2)|corridor(x,y,BO[0]-4,BO[1]+4,BO[2]+2)|near_(x,y);near_=lambda x,y:np.any([np.hypot(x-a_,y-b_)<c_ for a_,b_,c_ in((-108.,-171.,9.),(-190.,-20.,30.),(-216.,14.,14.))],0) if E_('CLR',1) else x*0>1;import basin as bs;bs.WALL=E_('BW',.90);bs.MIXED[0]=True
    buildings(-500,0,2600,skip=sk);part!=1 and (bs.solar(2300,-600,0,7),bs.heaters(2100,-500,0));trees(-600,0,2300,skip=lambda x,y:corridor(x,y,-40,345,19.)|corridor(x,y,-285,-30,13.)|corridor(x,y,-80,12,47)|sk(x,y));part!=1 and (yard(),__import__('townlife').life(-420.,0.,1150.,skip=lambda x,y:sk(x,y)));forest((-6400,-4200,-180,2600),1/75.,skip=lambda x,y:np.abs((np.arctan2(y-W2(128,0)[1],x-W2(128,0)[0])-(AX+np.pi)+np.pi)%(2*np.pi)-np.pi)>.80)
    if not Q: part==1 or wards(BX);part==1 and wards((-13.,48.,70.),trees=260);part!=1 and (lawn(),__import__('yards').yards(lambda x,y:~(OUT(x,y)|WAY(x,y)|HW(x,y,12.)|corridor(x,y,-330,360,16.)|corridor(x,y,-80,12,52.)),W2=W2,EX=EX,EN=EN,cars=fleet.variants));wards(BO,33,380,'o');outside();highway();roads(-420,-60,620,skip=lambda x,y:HW(x,y,1.)|corridor(x,y,-80,16.,75.)|corridor(x,y,-14,345,14.)|(HW(x,y,30.)&~corridor(x,y,-300,-60,7.)),cskip=lambda x,y:corridor(x,y,-330,-60,8.)|HW(x,y,3.))
    import street,gatewall;street.SQUARE[0]=True;street.FRONT[0]=True;street.WEST[0]=-76.;bai.HUE=E_('HU',.8);street.GATE.update(m='citywall',old=True,real=True);bai.Kit.more=dict(citywall=m_citywall,ashlar=m_ashlar,caihua=m_caihua,deck=lambda:scan('k_deck','large_grey_tiles',2.3,sat=.35,val=.44,wet=.5,notile=True,extra=roof.aged),paper=lambda:bai.m_plain_('k_paper',(.30,.245,.165),.9),gilt=lambda:bai.m_plain_('k_gilt',(.20,.125,.042),.6),dgb=lambda:bai.m_plain_('k_dgb',(.055,.115,.17),.7),dgg=lambda:bai.m_plain_('k_dgg',(.05,.13,.085),.7));street.LITTER[0]=int(E_('NL',300000)) if part==1 else 120000;street.WORN[0]=.34;part==1 and (street.CARPET.__setitem__(0,True),street.GATE.update(ring=False));street.GK[:]=[.74,1.32,.88,4.0,6.9] if part==1 else [.62,1.30,.84,4.4,9.2]
    OTH=[];qt=np.random.default_rng(44)
    qg=np.random.default_rng(23)
    def TS(s_,m_):                                                                           # outside the gate the city planted whatever it had: every second tree is not a ginkgo
        if part==1 and s_>34: return qg.random()<.13                                         # gaps: trees that died and were never replaced
        if -150<s_<-100: return True
        if s_>-30 or qt.random()>(.55 if s_>-100 else .62): return False
        OTH.append((s_,m_,qt.uniform(4.2,8.2)));return True
    K,P=build(s1=215.,tree_to=190.,gk=5,people=not Q,tskip=None if part==1 else TS)
    if OTH: O_=np.array(OTH);q=W2(O_[:,0],O_[:,1]);plant(q[:,0],q[:,1],O_[:,2],dict(ever0=.12,ever1=.28,euc0=.20,ever3=.32,gold0=.08),61,'avn',z=gs(O_[:,0])+.15,tilt=.05)
    import westgate;TN=len(K.tiles);Q or westgate.square(K);Q or westgate.paifang(K);westgate.ground_real(K,grime);westgate.beside(K,1);westgate.ivy();westgate.lanterns();westgate.flush_more(K,TN)
    T_=[t[0] for t in K.tiles];weeds(np.concatenate(T_[K.gate_tiles[0]:K.gate_tiles[1]]),420);weeds(np.concatenate(T_[K.gate_tiles[1]:]),2600,4);litter(-72.,-34.,15000,9,dry=True);strays();westgate.forecourt();Q or westgate.hedges();Q or westgate.fill();part==1 and [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('sol')];autumn_stages(part==1);[close.thin([f'gn{i}_lv'],E_('KP',.62) if part==1 else k_,4+i) for i,k_ in enumerate((.92,.60,.82,.38,.88))];spurs([f'gn{i}_lv' for i in range(5)],size=E_('LFS',.43) if part==1 else .62,stalk=part!=2);n1=f.noise1
    if os.environ.get('DUMP'):                                                               # for laying out the flight: the trees and what their crowns look like
        C_={}
        np.savez(os.environ['DUMP'],T=ROW[0])
        for i in range(5):
            o_=next(o for o in bpy.data.objects if o.type=='MESH' and o.data.name.split('.')[0]==f'gn{i}_lv');v_=np.empty(len(o_.data.vertices)*3,'f4');o_.data.vertices.foreach_get('co',v_);C_[f'c{i}']=v_.reshape(-1,3)[::9]
        np.savez(os.environ['DUMP'],T=ROW[0],**C_);print('dumped');sys.exit()
    # time, metres from the gate along the road, metres to the north side, height over the road
    KEY=np.array([(-14.2,187.3,3.55,9.08),(-12.2,186.9,3.4,9.02),(-10.6,186.3,3.25,8.94),(-9.7,186,3.2,8.9),(-9.1,185.2,3.05,8.8),(-8.4,181.6,2.4,7.4),(-7.7,175.8,1.4,4.8),(-7.0,168.2,.4,3.2),(-6.2,158.2,-.4,2.75),(-5.4,147.6,-.7,2.9),(-4.5,136.4,-.4,3.4),(-3.6,125.8,.3,4.1),(-2.8,117.4,.8,4.3),(-2.0,109.4,.9,3.9),(-1.2,100.8,.4,3.2),(-.4,91.2,-.4,2.75),(.4,80.6,-.9,2.6),(1.2,69.4,-.9,2.65),(2.0,58.4,-.3,3.0),(2.8,48.,.4,3.5),(3.5,40.2,.7,4.1),(4.2,33.8,.7,4.75),(5.0,27.1,.2,4.6),(5.8,19.6,-.3,3.9),(6.5,12.,-.5,3.3),(7.2,3.,-.5,2.95),(7.9,-7.5,-.5,2.8),(8.45,-16.5,-.4,2.8),(9.0,-25.4,-.15,2.95),(9.6,-34.6,.0,3.1),(10.3,-44.8,-.1,3.35),(11.,-54.,-.3,3.8),(11.7,-61.6,-.6,4.9),(12.4,-67.,-.9,7.4),(13.1,-69.4,-1.1,11.4),(13.9,-69.2,-1.1,16.2),(14.8,-66.2,-.8,20.4),(15.9,-59.,-.2,24.0),(17.3,-46.,.6,26.8),(19.,-27.,1.6,29.2),(21.,1.,2.6,32.5),(23.,31.,3.4,36.4),(25.,63.,3.9,41.),(27.,97.,4.2,46.4),(29.,130.,4.3,52.4),(31.,161.,4.2,58.6),(33.,187.,4.1,64.4),(35.,205.,3.9,69.),(37.,214.,3.8,71.6)],float)
    pp=CubicSpline(KEY[:,0],KEY[:,1:],axis=0,bc_type=((1,(-.1,0,0)),(1,(0,0,.1))))
    lift=lambda t:ease(t,11.8,13.4);buf=lambda t:lift(t)*(1-.72*ease(t,16.,21.5))*(1-.55*ease(t,20.,27.));bound=lambda t:.13*abs(math.sin(math.pi*t/.86))*(1-ease(t,5.4,6.2))*ease(t,-7.6,-6.6)      # the bounding flight of small birds: a burst of wings, a breath with them closed
    TW=.93
    def cam(t):
        t=t/TW;s,m,h=pp(min(max(t,-14.2),37.));b=buf(t);return P3(s+b*.45*n1(t,2,1.1),m+.10*n1(t,3,.7)+b*.8*n1(t,4,.9),h+bound(t)+b*.55*n1(t,5,1.2)+.03*n1(t,6,1.))
    # where the head points: degrees to the right of the road's own line, degrees up
    HD=np.array([(-14.4,13,-1.),(-13.5,13.5,-1.6),(-13.25,-5,-3.6),(-12.1,-6,-3.2),(-11.85,4,.8),(-10.6,5,.4),(-10.3,9.5,-2.6),(-9.7,9,-3.),(-9.1,5.,-5.),(-8.4,1.,-11.),(-7.7,-1.5,-11.),(-7.,-2.5,-5.),(-6.2,-1.5,-1.5),(-5.4,1.5,-.4),(-4.5,5.5,1.2),(-3.8,9.,3.4),(-3.3,3.,3.8),(-2.7,-4.,2.6),(-2.,-7.,-.5),(-1.2,-6.,-3.2),(-.4,-3.,-2.6),(.4,.5,-1.),(1.2,3.,.2),(2.,2.5,1.),(2.8,.5,2.2),(3.5,-1.5,4.6),(4.2,-1.,6.6),(4.9,.5,6.2),(5.9,1.,3.6),(6.6,.4,2.2),(7.1,.3,1.4),(7.7,.4,1.),(8.3,.4,1.2),(8.9,0,1.8),(9.6,.4,3.),(10.4,1.2,4.6),(11.2,1.6,7.2),(12.,1.4,8.6),(12.9,.6,5.6),(13.9,-.4,.4),(14.9,-1.2,-3.6),(16.,-1.4,-5.6),(17.4,-.6,-6.4),(19.5,.8,-5.6),(22.,1.2,-4.3),(25.,1.,-3.0),(29.,.6,-1.7),(34.,.2,-.7),(37.,-.2,-.4)],float);hp=PchipInterpolator(HD[:,0],HD[:,1:],axis=0)
    def look(t):
        t0_=t;t=t/TW;y,p=hp(min(max(t,-14.2),37.));b=buf(t);hi_=1-.5*ease(t,20.,27.);y+=.55*n1(t,11,.6)*hi_+b*1.5*n1(t,12,.8);p+=.45*n1(t,13,.6)*hi_+b*1.2*n1(t,14,.9)+1.5*(bound(t)-.08)
        a=AX+math.pi-math.radians(y);e=math.radians(p)+.0;return np.array(cam(t0_))+30*np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)])
    rol=lambda t:roll_(t/TW)
    acc=pp.derivative(2);lat=lambda t:float(np.mean([acc(min(max(t+q,-14.2),37.))[1] for q in(-.2,-.1,0.,.1,.2)]))
    roll_=lambda t:.05*n1(t,7,.5)*(1-.62*ease(t,9.5,12.))+buf(t)*.055*n1(t,8,.8)+E_('RL',.45)*math.atan(lat(t)/9.8)*(1-ease(t,8.6,9.4))
    keep=[];rq=np.random.default_rng(5);fest=0;sent=0;zd=float(gs(-18))-.2+8.83
    def send(q):
        """moved out of the road: the first ones walk on the wall, the next on the pavement outside"""
        nonlocal sent
        if part==1 or sent>=24: return False
        i=sent;sent+=1;d=1 if rq.random()<.5 else -1;v=q.speed if q.path else .9
        for x in q.acc:
            if x[0]=='parasol': bpy.data.objects.remove(x[1])
        q.acc=[x for x in q.acc if x[0]!='parasol']
        if i<14: return False                                                                # the wall is empty: a gate alone above the mist
        if i<0:
            q.zf=zd
            if q.path: mid=W2(-19.15+rq.uniform(-.25,.25),rq.uniform(-13,13)) if i%3 else W2(rq.uniform(-28,-20),rq.choice([-1,1])*rq.uniform(11.5,16.5));u=EN*d if i%3 else EX*d*.4;q.path=line(mid-u/np.linalg.norm(u)*v*17.,mid,.05,i)
            else: q.at=W2(rq.uniform(-29,-19),rq.choice([-1,1])*rq.uniform(10.8,17.))
        elif i in(15,17,20,22):                                                               # over the zebra, from kerb to kerb
            zs=rq.uniform(-95.,-77.);mid=W2(zs,np.interp(zs,(-95.,-79.),(-3.,-1.))+rq.uniform(-1.5,1.5));q.path=line(mid-EX*d*v*13.5,mid,.05,i)
            if not q.walk: return False
        else:
            mid=W2(rq.uniform(-68,-40),rq.choice([-1,1])*rq.uniform(1.5,3.9))
            if q.path: q.path=line(mid-EX*d*v*12.,mid,.06,i)
            else: return False                                                            # nobody stands about where the bird comes out of the gate
        keep.append(q);return True
    for q in P:
        z_=q.path(q.speed*3.)[0] if q.path else q.at;s9=float(np.dot((q.path(q.speed*11.)[0] if q.path else q.at)[:2],EX));s_,m_=float(np.dot(z_[:2],EX)),float(np.dot(z_[:2],EN));yb=getattr(q,'bai',None)=='young';fest+=yb
        if (s_<-14 or s9<-16 or (abs(m_)<4.6 and s_<92 and rq.random()<.55)) and send(q): continue
        if s_<-78 or (s_<-13 and abs(m_)>(2.2 if s_>-35 else 4.2)) or (yb and fest%2==0): [bpy.data.objects.remove(x[1]) for x in getattr(q,'acc',None) or []];bpy.data.objects.remove(q.o);continue                                                                              # nobody stands where the bird flies
        T=np.arange(-9. if part==1 else 0.,10.2,.125);C_=np.array([cam(t) for t in T]);Z=np.array([(*q.path(q.speed*t)[0],0.)[:2] if q.path else q.at for t in T]);d=np.hypot(*(C_[:,:2]-Z).T);h=C_[:,2]-np.array([PZ(*z) for z in Z])
        if (d<np.where(h<2.35,1.0,.0)).any(): [bpy.data.objects.remove(x[1]) for x in getattr(q,'acc',None) or []];bpy.data.objects.remove(q.o);continue
        for x in q.acc:
            if x[0]=='parasol': bpy.data.objects.remove(x[1])
        q.acc=[x for x in q.acc if x[0]!='parasol'];keep.append(q)
    if part in(1,2):                                                                         # at the far mouth of the gate: two backs against the light, somebody has a picture taken, two talk at the foot of the wall
        import people;t6=6.46;far_=[]
        for q in keep:
            z_=q.path(q.speed*t6)[0] if q.path else q.at;s_,m_=float(np.dot(z_[:2],EX)),float(np.dot(z_[:2],EN));(far_ if part==1 and (-14<s_<13 and abs(m_)<3.4) else []).append(q)      # seen from among the crowns the roadway stays empty; whoever is about keeps to the pavement, under the trees
        for q in far_: keep.remove(q);[bpy.data.objects.remove(x[1]) for x in q.acc];bpy.data.objects.remove(q.o)
        def new(n,c,sd,s,m,v=0.,d=-1,yaw=0.,**k):
            if v: B=W2(s,m);A=B-EX*d*v*t6;q=people.Person(n,c,sd,path=line(A,A+EX*d*10,.06,sd),speed=v,phase=sd*.37,**k)
            else: q=people.Person(n,c,sd,at=W2(s,m),yaw=yaw,**k)
            people.dress(q,sd+40)
            for x in q.acc:
                if x[0]=='parasol': bpy.data.objects.remove(x[1])
            q.acc=[x for x in q.acc if x[0]!='parasol'];keep.append(q)
        print('at the gate',len(far_),'gone')
    def near(q,lim=9.):
        """does the lens ever pass so close that one could count the buttons"""
        for t in np.arange(-11.5 if part==1 else 8.6,8.6 if part==1 else 13.6,.125):
            c=np.array(cam(t));f_=np.array(look(t))-c;f_/=np.linalg.norm(f_);r_=np.cross(f_,[0,0,1.]);r_/=np.linalg.norm(r_);u_=np.cross(r_,f_);p_=q.path(q.speed*t)[0] if q.path else q.at;d_=np.array([p_[0],p_[1],PZ(p_[0],p_[1])+.95])-c;z_=d_@f_
            if 0<z_<(8.6 if part==1 and 2.4<t<4.4 else lim if part!=1 else 14. if t>=4.4 else 9.) and abs(d_@r_)<.73*z_+.45 and abs(d_@u_)<.41*z_+.75: return True
        return False
    nk=[]
    for q in keep:
        if near(q): [bpy.data.objects.remove(x[1]) for x in q.acc];bpy.data.objects.remove(q.o)
        else: nk.append(q)
    print('too close',len(keep)-len(nk));keep=nk
    if part==1:                                                                              # a winter afternoon, not a feast day: a third of those along the avenue have gone home
        rk=np.random.default_rng(58);nk=[]
        for q in keep:
            z_=q.path(q.speed*3.)[0] if q.path else q.at
            if float(np.dot(z_[:2],EX))>26. and rk.random()<.14: [bpy.data.objects.remove(x[1]) for x in q.acc];bpy.data.objects.remove(q.o)
            else: nk.append(q)
        keep=nk
    import functools;eye_=functools.lru_cache(4096)(lambda t:tuple(cam(t)));rg=np.random.default_rng(90);ng=0
    for q in keep:                                                                           # some of them have noticed
        u=rg.random();lim=rg.uniform(11.,24.);wide=rg.uniform(85,125);amt=rg.uniform(.75,1.)
        if u<.42 and not re.search('phone|picture|bag',q.clip) and not q.stoop: q.gz=(amt,lim,wide);q.gaze=lambda t:np.array(eye_(round(float(t),4)));ng+=1
    if part==1:                                                                              # beyond the arch both halves of the flight must show the same people (tools/outside.py), or they would vanish as the bird comes out
        import people,json;at_=lambda q,t=8.54:np.asarray(q.path(q.speed*t)[0] if q.path else q.at,float)[:2];out_=[q for q in keep if at_(q)@EX<-30. and abs(at_(q)@EN)<9.]
        for q in out_: keep.remove(q);[bpy.data.objects.remove(x[1]) for x in q.acc];bpy.data.objects.remove(q.o)
        for d_ in json.load(open('outside.json')):
            q=people.Person(d_['n'],d_['clip'],d_['seed'],path=line(*d_['line']) if d_['line'] else None,**d_['k'])
            if at_(q)@EX>-30.: bpy.data.objects.remove(q.o);continue
            people.dress(q,d_['dress'])
            for x in q.acc:
                if x[0]=='parasol': bpy.data.objects.remove(x[1])
            q.acc=[x for x in q.acc if x[0]!='parasol'];keep.append(q)
        print('beyond the arch',len(out_),'gone, as the other scene has them:',[round(float(at_(q)@EX),1) for q in keep if at_(q)@EX<-30.])
    print('heads that turn',ng);print('people kept',len(keep),'of',len(P));P=keep
    gust=lambda t:(1.1*t+9.*(max(t-11.4,0)**2/(2.2+max(t-11.4,0))),1.1+7.*ease(t,11.4,13.))
    def shed(p):
        s_=p[:,0]*EX[0]+p[:,1]*EX[1];n_=p[:,0]*EN[0]+p[:,1]*EN[1];h_=p[:,2]-gs(s_);puff=np.clip(.5+.9*np.sin(s_*.31+1.7*np.sin(s_*.11))*np.sin(s_*.17+n_*.5+h_*.35),.05,1);return np.clip(.10+np.exp(-((np.abs(n_)-4.8)/1.7)**2),0,1)*puff*np.where(h_>8.,np.exp(-(h_-8.)/1.6),1.)*(h_>-.2)
    q=np.array([W2(a_,b_) for a_ in(-62.,196. if part==1 else 92.) for b_ in(-8.,8.)]);z0=float(gs(np.array([-62.,92.])).min());fall=Fall((*q.min(0),z0-.2),(*q.max(0),z0+16.),int(E_('NF',1500)*(1.7 if part==1 else 1)),wind=EX,gust=gust,dens=shed,size=.031);flu=Flutter([f'gn{i}_lv' for i in range(5)])
    for nm,cap in[('ground',(.082,.078,.056,1))]+[(m.name,(.15,.146,.14,1)) for m in bpy.data.materials if m.name.startswith('slab')]:                 # bare soil and flat roofs that the satellite saw glaring white are kept to the brightness of soil and old cement; not the snow
        t_=bpy.data.materials[nm].node_tree;g_=NT.__new__(NT);g_.t=t_;c_=next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'];x_=g_('MixRGB',_set={'blend_type':'DARKEN'});x_.inputs[2].default_value=cap;src=c_.links[0].from_socket;t_.links.new(src,x_.inputs[1]);t_.links.new(g_.ramp(g_('SeparateXYZ',Vector=g_('NewGeometry').outputs['Position']).outputs[2],650.,1050.,1.,0.),x_.inputs[0]);t_.links.new(x_.outputs[0],c_)
        next(n for n in t_.nodes if n.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.02        # against the sun at a grazing angle a microfacet sheen turns flat earth into a white sheet; earth has none
    apply(vis=E_('LV',52000.),H=E_('LH',1500),gain=E_('LG',.60),glow=E_('LW',.2),patch=E_('LP',.45),belt=(E_('BH',0),E_('BT',95),E_('BD',1.5),E_('BB',.7),2.5) if E_('BH',0) else None)
    if part!=1 and E_('SMK',0):                                                              # supper fires: thin blue smoke over a few courtyards
        eye=W2(120.,0.);sp=[(*W2(a_,b_),float(ground(*[np.array([q_]) for q_ in W2(a_,b_)])[0])+6.2,c_,eye) for a_,b_,c_ in((72,-38,.55),(38,44,.7),(6,-61,.8),(-95,58,.9))]
        roof.smoke(sp,wind=(-.30,.42))
    sc=gatewall.Scurry() if part==1 else None
    fly_=None
    if part==1 and not os.environ.get('NOBIRDS'):                                            # pigeons go up out of the crowns ahead, wheel across the sun and round the tower
        import birds;NP=int(E_('NP',9));PG,pv=birds.flock(NP,31,'pigeon');rp=np.random.default_rng(12);PS=rp.uniform(.58,.70,NP);PF=np.c_[rp.normal(0,6.2,NP),rp.normal(0,4.6,NP),rp.normal(0,2.3,NP),rp.gamma(1.4,.42,NP),rp.random(NP)*6.28]
        FK=np.array([(-8.0,136,-6.5,5.),(-7.5,135.5,-6.3,8.5),(-6.8,134.5,-5.2,13.),(-5.8,122,-.5,17.2),(-4.6,101,5.5,22.),(-3.3,76,11.,27.),(-2.,56,8.,31.),(-.7,41,-5.,31.5),(.6,33,-12.,31.),(1.9,24,-9.,29.),(3.2,12,1.,28.),(4.6,1,8.,27.),(6.2,-24,14.,27.)],float);FP=PchipInterpolator(FK[:,0]*TW,FK[:,1:])
        def pig(i,t):
            a_,b_,c_,dl,ph=PF[i];u=min(max(t-dl,FK[0,0]*TW),FK[-1,0]*TW);s_,m_,h_=FP(u);k_=f.smooth(u,-7.9*TW,-6.4*TW);sw=1.+.35*math.sin(.8*t+ph);q=P3(s_+a_*(.5+.8*k_)*sw+k_*.8*n1(t,60+i,.6),m_+b_*(.7+k_)*sw+k_*.8*n1(t,90+i,.6),h_+c_*k_*sw-(40. if t<-8.*TW else 0.));return tuple(q)
        def fly_(t):
            birds.flap(PG,pv,t,pig,PS)
    def upd(t): [p.update(t,(lambda x,y,z_=p.zf:z_) if hasattr(p,'zf') else PZ) for p in P];fall.update(t);fly_ and fly_(t);sc and sc.update(t);t<16.3 and flu.update(t,(.9+2.2*ease(t,9.8,11.2))*(1-ease(t,13.,16.2)))      # from forty metres up a leaf's own shiver is smaller than a pixel
    if part!=1 and 'k_road' in bpy.data.materials: [n.inputs['Specular IOR Level'].__setattr__('default_value',.04) for n in bpy.data.materials['k_road'].node_tree.nodes if n.type=='BSDF_PRINCIPLED']      # from the air wet-looking patches of sun on asphalt read as holes
    strays(True);leaftone();share();prune();sparse(r'(ever|euc|rust|gold|cyp|pine|fo_|fh_)',.45 if part==1 else .62)
    if part!=1:                                                                              # low sun skims every ridge: old unglazed clay is dull, not polished
        for m in bpy.data.materials:
            if m.use_nodes and m.name.startswith(('k_dark','claytile','k_mort')): [setattr(n.inputs['Specular IOR Level'],'default_value',.12) for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED' and not n.inputs['Specular IOR Level'].is_linked]
    if part==2: halve()
    __import__('lib').slim()
    foc=lambda t:14.-6.*ease(t,-9.,-7.8)*(1-ease(t,5.4,6.6))+60*ease(t,10.,12.)
    if os.environ.get('VIEW'):                                                               # trials: stand still where a photographer stood: s,n,height,yaw to the right,pitch
        vs,vn,vh,vy,vp=map(float,os.environ['VIEW'].split(','));cam=lambda t:P3(vs,vn,vh);a_=AX+math.pi-math.radians(vy);e_=math.radians(vp);look=lambda t:np.array(cam(t))+30*np.array([math.cos(a_)*math.cos(e_),math.sin(a_)*math.cos(e_),math.sin(e_)]);rol=lambda t:0.;foc=lambda t:40.
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.split('.')[0]=='plate' and o.parent is None]
    return f.Shot(cam,look,E_('LN',24),rol,upd,dof=(foc,E_('FN',1.7 if part==1 else 2.8)),dur=37.,shut=E_('SH',.05 if part==1 else .10),fog=dict(town=dict(SEA),vis=30000.) if os.environ.get('FOG') else False)

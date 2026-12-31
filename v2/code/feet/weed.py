"""weed.py - landed: on the coping of the old wall behind Chongsheng Temple, among dead foxtail grass with the low sun in it; the three pagodas are only soft shapes beyond.
Every seed head is built seed by seed and bristle by bristle; the stalks still swing from the landing."""
import film as f
from film import *
from bai import tile_instances,m_tile,m_plain_
from close import ease
HD=math.radians(97.);TW=np.array([-954.,1247.]);EYE=TW-230.*np.array([math.sin(HD),math.cos(HD)])                # 230 m west of the great tower, up the slope
VH=math.radians(106.);FW,RT=np.array([math.sin(VH),math.cos(VH)]),np.array([math.cos(VH),-math.sin(VH)])
R0_='/home/user/bird-world/v2/';WA=math.radians(25.);WF,WR=math.cos(WA),math.sin(WA)                                                                # the wall leaves the picture to the right
def rot_to(a,o):
    """rotate offsets o (written for z up) so that z becomes direction a"""
    a=a/np.linalg.norm(a,axis=-1,keepdims=True);x=np.cross(np.broadcast_to([.31,.95,.05],a.shape),a);x/=np.linalg.norm(x,axis=-1,keepdims=True);y=np.cross(a,x);return o[...,0:1]*x+o[...,1:2]*y+o[...,2:3]*a
class Grass:
    """stalks as (root, height, azimuth and lean, nod, head length, kind); a vertex knows its stalk, its place along it and its offset from the axis, so the whole plant can bend without stretching"""
    def __init__(s,rows,seed=7,dew=0):
        s.r=r=np.random.default_rng(seed);s.V,s.F,s.K,s.U,s.X,s.A,s.uv,s.col=[],[],[],[],[],[],[],[];s.n=0;s.ax=[];s.drops=[];N=90
        for j,q in enumerate(rows):
            root,h,az,lean,nod,hl,kind=q;L=h+hl;u=np.linspace(0,1,N);us=h/L;th=lean*(.35+.65*u)+nod*np.clip((u-.62*us)/(1-.62*us),0,1)**2.1;ph=az+.25*np.sin(u*3+r.random()*6)
            d=np.stack([np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph),np.cos(th)],1)
            kn=np.sort(r.uniform(.12,.80,r.integers(2,4)))*us
            for k in kn: d+=(u>k)[:,None]*r.normal(0,.055,3)                                 # a stalk changes its mind at every knot
            d/=np.linalg.norm(d,axis=1,keepdims=True);P=root+np.r_[np.zeros((1,3)),np.cumsum(d[:-1]*L/(N-1),0)];s.ax.append((P,d,L));tone=r.uniform(.72,1.12)*np.array([(.52,.385,.17),(.47,.33,.135),(.43,.36,.14),(.56,.43,.22)][r.integers(0,4)]);s.at=lambda v,P=P,u=u:np.stack([np.interp(v,u,P[:,i]) for i in range(3)],-1);s.dr=lambda v,d=d,u=u:np.stack([np.interp(v,u,d[:,i]) for i in range(3)],-1)
            m=64;v=np.linspace(0,us+.25*(1-us),m);R_=(.00078-.00042*v/us)*(1+.0*v);kb=sum(np.exp(-((v-k)/.008)**2) for k in kn);R_=R_*(1+.55*kb);a=np.arange(7)*2*np.pi/7;o=np.stack([np.cos(a)*R_[:,None],np.sin(a)*R_[:,None],0*a+0*R_[:,None]],-1);o=rot_to(s.dr(v)[:,None],o)
            i=np.arange(m*7).reshape(m,7);s.add(j,np.repeat(v,7),o.reshape(-1,3),np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4),np.stack([np.tile(a/6.28,m),np.repeat(v*L*8,7)],1),np.repeat(tone*.92*(1-.55*np.minimum(kb,1))[:,None],7,0),.12)
            for k in kn[:r.choice([0,1,2],p=[.3,.45,.25])]: s.leaf(j,k,L,tone)
            (s.fox if kind=='fox' else s.airy)(j,us,hl,L,tone,dew)
        s.V=np.concatenate(s.X);s.K=np.concatenate(s.K);s.U=np.concatenate(s.U);s.A=np.concatenate(s.A);n=len(rows);s.w=r.uniform(8.,17.,(n,2));s.ph=r.random((n,4))*6.28;s.am=r.uniform(.6,1.4,(n,2));s.L=np.array([a[2] for a in s.ax]);s.damp=r.uniform(1.3,2.6,n);s.kick=r.uniform(.5,1.3,(n,2))
        s.C=np.empty_like(s.V);s.T=np.empty_like(s.V)
        for j,(P,d,L) in enumerate(s.ax): k=s.K==j;x=s.U[k];g=np.linspace(0,1,N);s.C[k]=np.stack([np.interp(x,g,P[:,i]) for i in range(3)],1);s.T[k]=np.stack([np.interp(x,g,d[:,i]) for i in range(3)],1)
        F=np.concatenate(s.F);s.o=mesh('foxtail',s.pts(0.),F,s.mat(),uv=np.concatenate(s.uv)[F],col=np.concatenate(s.col)[F],smooth=True);print('grass',n,'stalks',len(s.V),'vertices',flush=True)
        if dew and s.drops:
            D=np.concatenate(s.drops);s.dk=D[:,0].astype(int);s.du=D[:,1];s.dx=D[:,2:5];s.dR=D[:,5];import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=1.);v=np.array([q.co[:] for q in b.verts]);fc=np.array([[q.index for q in g.verts]+[g.verts[2].index] for g in b.faces]);b.free();s.dv=v;s.dc=np.stack([np.stack([np.interp(x,np.linspace(0,1,N),s.ax[k][0][:,i]) for i in range(3)]) for k,x in zip(s.dk,s.du)]);s.dt=np.stack([np.stack([np.interp(x,np.linspace(0,1,N),s.ax[k][1][:,i]) for i in range(3)]) for k,x in zip(s.dk,s.du)]);g=NT('dew');s.od=mesh('dew',s.dpts(0.),(fc[None]+np.arange(len(D))[:,None,None]*len(v)).reshape(-1,4),g.done(g('BsdfGlass',IOR=1.333,Roughness=.02)),smooth=True);print('drops',len(D))
    def add(s,j,u,o,F,uv,col,tr,fl=0.):
        m=len(o);s.X.append(o);s.F.append(F+s.n);s.K.append(np.full(m,j));s.U.append(np.broadcast_to(u,(m,)).astype(float));s.A.append(np.broadcast_to(fl,(m,)).astype(float));s.uv.append(uv+s.r.random(2)*7);s.col.append(np.c_[np.broadcast_to(col,(m,3)),np.broadcast_to(tr,(m,))]);s.n+=m
    def leaf(s,j,k,L,tone):
        """a dead blade: leaves the stalk upright, tires, hangs, twists as it dries"""
        r=s.r;m=44;l=r.uniform(.06,.15);w=r.uniform(.0022,.0040);t=np.linspace(0,1,m);az=r.random()*6.28;kd=r.random();b=r.uniform(.25,.9) if kd<.3 else r.uniform(1.0,2.9);kn_=r.uniform(.2,.75);el=r.uniform(.95,1.42)-b*t**r.uniform(.8,1.6)-(r.uniform(.8,2.2)*np.clip((t-kn_)/.035,0,1) if kd>.62 else 0.)+r.normal(0,.35)*np.sin(t*r.uniform(5,11)+r.random()*6)*t;az=az+r.normal(0,.9)*t+.3*np.sin(t*9+r.random()*6)*t;D=np.stack([np.cos(el)*np.cos(az),np.cos(el)*np.sin(az),np.sin(el)],1);P=np.r_[np.zeros((1,3)),np.cumsum(D[:-1]*l/(m-1),0)];tw=r.random()*6+r.normal(0,4.5)*t;X=np.cross(D,[.1,.2,1.]);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(D,X);S=X*np.cos(tw)[:,None]+Y*np.sin(tw)[:,None];Q=np.cross(D,S);wd=w*np.minimum(1,.35+3*t)*(1-t**2.2)**.8*(1+.10*np.sin(t*23+r.random()*6));fo=r.uniform(.25,1.)
        c=np.linspace(-1,1,7);o=(P[:,None]+S[:,None]*(c*wd[:,None])[...,None]*(1-.35*fo)+Q[:,None]*(np.abs(c)**1.4*fo*wd[:,None])[...,None]).reshape(-1,3);i=np.arange(m*7).reshape(m,7);co=tone*r.uniform(.62,1.05)*np.array([1,.97,.92]);e=np.clip((t-.55)/.45,0,1)[:,None]*r.random();cc=co*(1-e*.55);s.add(j,k,o,np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4),np.stack([np.tile(c*.5,m),np.repeat(t*l*8,7)],1),np.repeat(cc,7,0),.46,np.repeat(t**1.6,7))
    def fox(s,j,us,hl,L,tone,dew):
        """the seed head: short stalked grains in a tight spiral, one to three bristles beside each, thinned where birds and wind have been"""
        r=s.r;n=int(hl*9500);x=(np.arange(n)+.5)/n;gone=np.interp(x,np.linspace(0,1,9),r.uniform(-.5,.22,9))+.35*np.exp(-x/.06);v=us+(1-us)*x;a=np.arange(n)*2.39996+r.normal(0,.35,n);e=np.stack([np.cos(a),np.sin(a),0*a],1);sh=np.sin(np.pi*np.clip(x*.93+.07,0,1))**.45
        T=s.dr(v);k=r.random(n)>gone;V8=np.array([(math.sin(p_)*math.cos(q_)*(1-.25*math.cos(p_)),math.sin(p_)*math.sin(q_)*(1-.25*math.cos(p_)),-math.cos(p_)) for p_ in np.linspace(.12,math.pi-.06,6) for q_ in np.arange(6)*math.pi/3]);i=np.arange(36).reshape(6,6);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)
        ro=(.0009+.0019*r.random(n))*sh+.0003;dirn=e*(.55+.25*r.random((n,1)))+np.array([0,0,.95])+r.normal(0,.14,(n,3));lg=r.normal(.00112,.00013,(n,1,1));g=rot_to(dirn[:,None],V8[None]*np.array([.52,.44,1.])*lg)+(e*ro[:,None])[:,None]+dirn[:,None]*.0008;g=g[k];Tk=T[k];g=rot_to(Tk[:,None],g);nk=len(g);cg=tone*np.array([.80,.70,.62])*r.uniform(.55,1.25,(nk,1));cg[r.random(nk)<.15]*=np.array([.45,.38,.36])
        s.add(j,np.repeat(v[k],36),g.reshape(-1,3),(F[None]+np.arange(nk)[:,None,None]*36).reshape(-1,4),np.tile(V8[:,:2],(nk,1)),np.repeat(cg,36,0),.20)
        b=np.repeat(np.arange(n),r.choice([1,2,3],n,p=[.3,.45,.25]));b=b[r.random(len(b))>.55*gone[b].clip(0,1)];m=len(b);l=r.lognormal(math.log(.0092),.22,m)*(.62+.38*sh[b]);d0=e[b]*r.uniform(.55,1.05,(m,1))+np.array([0,0,1.])*r.uniform(.45,.95,(m,1))+r.normal(0,.16,(m,3));d0/=np.linalg.norm(d0,axis=1,keepdims=True);cv=e[b]*r.normal(.10,.22,(m,1))+r.normal(0,.12,(m,3));t=np.linspace(0,1,5);p=(e[b]*(ro[b]*.7)[:,None])[:,None]+l[:,None,None]*(d0[:,None]*t[:,None]+cv[:,None]*(t*t)[:,None]);rad=r.uniform(.000050,.000075,(m,1))*(1-.72*t);X=np.cross(d0,r.normal(size=(m,3)));X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(d0,X)
        q=np.stack([p+rad[...,None]*(X[:,None]*math.cos(a_)+Y[:,None]*math.sin(a_)) for a_ in(0,2.094,4.189)],2).reshape(m,15,3);q=rot_to(T[b][:,None],q);i=np.arange(15).reshape(5,3);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);cb=tone*np.array([1.18,1.05,.86])*r.uniform(.7,1.25,(m,1));s.add(j,np.repeat(v[b],15),q.reshape(-1,3),(F[None]+np.arange(m)[:,None,None]*15).reshape(-1,4),np.tile(np.c_[np.zeros(15),np.repeat(t,3)],(m,1)),np.repeat(cb,15,0),.62)
        if dew: k=r.choice(m,min(m,int(dew*hl/.06)),replace=False);R_=r.lognormal(math.log(.00020),.45,len(k)).clip(.00008,.0006);w=r.integers(2,5,len(k));s.drops.append(np.c_[np.full(len(k),j),v[b][k],q.reshape(m,5,3,3).mean(2)[k,w],R_])
    def airy(s,j,us,hl,L,tone,dew):
        """a loose panicle: hair-thin branches, a grain at the end of each twig, most of them shed"""
        r=s.r
        for x in np.linspace(.02,.96,r.integers(16,24)):
            v=us+(1-us)*x;T=s.dr(v);a=r.random()*6.28;d=np.array([math.cos(a)*.8,math.sin(a)*.8,r.uniform(.3,1.)]);d/=np.linalg.norm(d);l=hl*(.50-.36*x)*r.uniform(.6,1.2);t=np.linspace(0,1,14);P=l*(d*t[:,None]+np.array([0,0,-.35])*(t**2)[:,None]*r.random())+np.cumsum(r.normal(0,.0004,(14,3)),0);B=[(P,.000085)]
            for q in range(3,13):
                if r.random()<.75: e=d+r.normal(0,.55,3);e/=np.linalg.norm(e);B.append((P[q]+e*np.linspace(0,1,5)[:,None]*r.uniform(.003,.010),.00005))
            for P_,R_ in B: n=len(P_);o=(P_[:,None]+R_*np.stack([np.array([math.cos(c),math.sin(c),0]) for c in(0,2.09,4.19)])[None]).reshape(-1,3);i=np.arange(n*3).reshape(n,3);s.add(j,v,rot_to(T[None],o),np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4),np.zeros((n*3,2)),tone,.4,np.repeat(np.linalg.norm(P_,axis=1)/hl,3))
            V6=np.array([(math.sin(p_)*math.cos(q_),math.sin(p_)*math.sin(q_),-math.cos(p_)) for p_ in np.linspace(.1,3.04,5) for q_ in np.arange(5)*1.2566]);i=np.arange(25).reshape(5,5);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)
            for P_,_ in B[1:]:
                if r.random()<.7: e=P_[-1]-P_[0];s.add(j,v,rot_to(T[None],P_[-1]+rot_to(e[None],V6*np.array([.00042,.00036,.0012])*r.uniform(.8,1.2))),F,V6[:,:2],tone*r.uniform(.7,1.3),.35,np.linalg.norm(P_[-1])/hl)
    def mat(s):
        g=NT('straw');M=g.math;vc=g('VertexColor',_set={'layer_name':'Col'});c,tr=vc.outputs[0],vc.outputs[1];uv=g('TexCoord').outputs['UV'];n=g.noise(g.scale(uv,(9.,2.2,1)),1.,5,.65);n2=g.noise(uv,6.,4,.6);c=g.mix(1.,c,g.mix(g.ramp(n,.3,.7),(.72,.68,.62),(1.18,1.16,1.12)),'MULTIPLY');c=g.mix(g.ramp(n2,.60,.72,0,.55),c,(.085,.055,.030))
        b=g('BsdfPrincipled',Base_Color=c,Roughness=.52,Normal=g.bump(n,.0002));b.inputs['Specular IOR Level'].default_value=.45;tc=g.mix(1.,c,(1.35,1.18,.86),'MULTIPLY')
        if s.halo:                                                                           # silk against the light: hairs thinner than a tenth of a millimetre throw nearly all of it on, forwards - a rim of fire round a dark heart
            az,el=math.radians(SUN['az']),math.radians(SUN['el']);sd=(-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),-math.sin(el));fw=g('VectorMath',_o='Value',_set={'operation':'DOT_PRODUCT'},i0=g('NewGeometry').outputs['Incoming'],i1=sd);tc=g.mix(M('MULTIPLY',g.ramp(fw,.74,.985),g.ramp(tr,.50,.68)),tc,g.mix(1.,c,tuple(s.halo*q for q in(1.06,1.0,.88)),'MULTIPLY'))
        t=g('BsdfTranslucent',Color=tc);m=g('MixShader');g.put(m.inputs[0],tr);g.put(m.inputs[1],b);g.put(m.inputs[2],t);return g.done(m)
    gust=staticmethod(lambda t:.6);t0=.10;halo=0.
    def bend(s,t):
        """sideways displacement of each tip: breath of wind plus the swing left by the landing"""
        g=s.gust(t);q=max(t-s.t0,0.);D=[]
        for i in(0,1): D.append(s.am[:,i]*g*(.0045*np.sin(s.w[:,i]*.42*t+s.ph[:,i])+.0018*np.sin(s.w[:,i]*t+s.ph[:,i+2])+(.0045 if i==0 else 0.))+(q>0)*s.kick[:,i]*.021*np.exp(-s.damp*q)*np.sin(s.w[:,i]*1.05*q)*(1 if i==0 else .5))
        return np.stack(D,1)*(s.L/.28)[:,None]
    def warp(s,K,U,T,O,A,t):
        B=s.bend(t)[K];D=np.c_[B[:,0:1]*FW*.35+B[:,1:2]*RT+B[:,0:1]*RT*.8,np.zeros(len(B))];W_=np.cross(T,D*(1.8*U**.8/s.L[K])[:,None]);sh=np.sin(9.*t+s.ph[K,0]+4*A)*.0035*A*s.gust(t);return D*(U**1.8)[:,None]+O+np.cross(W_,O)+np.stack([0*sh,.4*sh,sh],1)
    def pts(s,t): return s.C+s.warp(s.K,s.U,s.T,s.V,s.A,t)
    def dpts(s,t): return ((s.dc+s.warp(s.dk,s.du,s.dt,s.dx,0*s.du,t))[:,None]+s.dv[None]*s.dR[:,None,None]).reshape(-1,3)
    def update(s,t):
        morph(s.o,s.pts(t-.5/24),s.pts(t+.5/24),int(round(t*24)))
        if hasattr(s,'od'): morph(s.od,s.dpts(t-.5/24),s.dpts(t+.5/24),int(round(t*24)))
def coping(O,r):
    """the tiled back of the wall: two short slopes of grey tiles, a mortar ridge under half-round caps, moss and earth in every gap; O is the point of the ridge abreast of the hero"""
    a3,b3,k3=np.r_[FW*WF+RT*WR,0],np.r_[RT*WF-FW*WR,0],np.array([0,0,1.]);A=lambda a,b,z:O+a3*a+b3*b+k3*z;P,X,Y=[],[],[];sl=math.radians(24)
    for sd in(-1,1):
        for a in np.arange(-1.6,9.,.205):
            for c in(0,1,2): b=.075+.155*c;P.append(A(a+r.normal(0,.004),sd*b*math.cos(sl),-.055-b*math.sin(sl)+r.normal(0,.004)));X.append(-a3*sd+r.normal(0,.03,3));Y.append(-b3*sd*math.cos(sl)+k3*math.sin(sl)+r.normal(0,.03,3))
    tile_instances(np.array(P),np.array(X),np.array(Y),'wtiles');V,F,n=[],[],0;t=np.linspace(-.15,np.pi+.15,17)
    for i,a in enumerate(np.arange(-1.6,9.,.19)):                                            # caps: each a little askew, the lap of the next one over it
        R0,R1=.066+r.normal(0,.0015),.059+r.normal(0,.0015);dy,dz,tw=r.normal(0,.005),r.normal(0,.004),r.normal(0,.03)
        for q in(0,1): V+=[A(a+(.2 if q else 0.),math.cos(x)*(R1 if q else R0)+dy+tw*(q-.5)*.2,math.sin(x)*(R1 if q else R0)-.062+dz) for x in t]
        V+=[A(a,math.cos(x)*(R0-.013)+dy-tw*.1,math.sin(x)*(R0-.013)-.062+dz) for x in t];i_=np.arange(17);F+=[(n+k,n+k+1,n+18+k,n+17+k) for k in i_[:-1]]+[(n+k+1,n+k,n+34+k,n+35+k) for k in i_[:-1]];n+=51
    mesh('caps',np.array(V),F,bpy.data.materials.get('claytile') or m_tile(),smooth=True)
    aa=np.arange(-1.6,9.,.02);bb=np.linspace(-.5,.5,40);A_,B_=np.meshgrid(aa,bb,indexing='ij');from shade import lattice;zz=-.082-np.abs(B_)*math.tan(sl)+.006*lattice(A_,B_,9.,3)+.004*lattice(A_,B_,31.,4)-.4*np.clip(np.abs(B_)-.42,0,1)*5;i=np.arange(A_.size).reshape(A_.shape);g=NT('wearth');p=g('NewGeometry').outputs['Position'];nn=g.noise(p,60.,5,.65);mesh('wearth',(O+a3*A_[...,None]+b3*B_[...,None]+k3*zz[...,None]).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(nn,.35,.65),(.045,.036,.022),(.10,.095,.035)),Roughness=.95,Normal=g.bump(nn,.004))),smooth=True)
    mo=[o for o in ph_model('moss_01')];print('moss',[tuple(round(x,3) for x in o.dimensions) for o in mo][:4]);R=np.random.default_rng(3)
    g=NT('mossleaf');im=bpy.data.images.load(R0_+'ph/model/moss_01/textures/moss_01_diff_2k.jpg',check_existing=True);c=g('TexImage',_set={'image':im}).outputs[0];q=g('SeparateColor',i0=c);al=g.ramp(g.math('MAXIMUM',q.outputs[0],q.outputs[1]),.0025,.012);c=g.mix(1.,c,(2.0,1.65,1.1),'MULTIPLY');m_=g('MixShader');m_.inputs[0].default_value=.45;g.put(m_.inputs[1],g('BsdfPrincipled',Base_Color=c,Roughness=.7));g.put(m_.inputs[2],g('BsdfTranslucent',Color=c));z_=g('MixShader');g.put(z_.inputs[0],al);g.put(z_.inputs[1],g('BsdfTransparent'));g.put(z_.inputs[2],m_);mm=g.done(z_)      # the scan came without its mask; black is air
    for o in mo: o.data.materials.clear();o.data.materials.append(mm)
    for k,o in enumerate(mo[:4]):
        m=5200;a=R.uniform(-.6,1.,m)+R.random(m)**2*4.*(R.random(m)<.4);b=R.normal(0,.09,m);w=np.sin(a*13+2*np.sin(b*21))+np.sin(b*31+a*7)+.8*np.sin(a*37)+R.normal(0,.35,m);j=(w>.95)|((np.abs(np.abs(b)-.068)<.010)&(w>-.6));a,b=a[j],b[j];h_=np.where(np.abs(b)<.066,-.064+np.sqrt(np.maximum(.066**2-b*b,0)),-.052-np.abs(b)*.45);instances(o,A(a[:,None],b[:,None],h_[:,None]-.003),R.random(len(a))*6.28,R.uniform(.45,1.15,len(a)),f'wmoss{k}',.35,R)
    return A
def clear(x,y):
    """no crowns between the wall and the towers that would hide them"""
    d=np.stack([x,y],1)-EYE;a=d@FW;b=d@RT;return ~((a>-12)&(a<215)&(np.abs(b)<22+.52*a)&((a<62)|(np.random.default_rng(9).random(len(x))<.55)))
def weed_shot():
    E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK')
    if Q: sky('table_mountain_2_puresky',121.5);basin();three()
    else: f.CLR=clear;S0=f.pagoda_shot()
    if not Q:                                                                                # the pines of the temple garden come close on the way up
        import npine,trees2;pm=next(o.data for o in bpy.data.objects if o.type=='MESH' and o.data.name.split('.')[0]=='pine0');mt_=list(pm.materials);np_=__import__('scanpine').get(mt_,15.);npine.swap('pine0',np_.data);bpy.data.objects.remove(np_);np_=__import__('scanpine').get(mt_,12.5,name='spine2',other=True);npine.swap('pine1',np_.data);bpy.data.objects.remove(np_)
        for me in {o.data for o in bpy.data.objects if o.type=='MESH' and o.data.name[:3]=='cyp'}:       # old cypresses: split tops, gaps where the snow broke them, boughs that lean out
            q_=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',q_);q_=q_.reshape(-1,3);H_=q_[:,2].max();a_=np.arctan2(q_[:,1],q_[:,0]);z_=q_[:,2]/H_;k_=1+.30*np.sin(a_*2+z_*9)*np.sin(z_*23+a_)+.26*np.sin(a_*5-z_*31)+.22*np.sin(z_*47+a_*3);k_=np.where(z_<.12,1,np.clip(k_,.45,1.75));q_[:,:2]*=k_[:,None];q_[:,0]+=.035*H_*np.sin(z_*3.1)*z_;me.vertices.foreach_set('co',q_.ravel());me.update()
    z=gz(*EYE)+3.2;r=np.random.default_rng(5);C0=np.r_[EYE,z];O=C0+np.r_[FW*.55+RT*E_('WX',-.03),-E_('WY',.052)];A=coping(O,r);D=lambda deg:math.radians(90)-VH+math.radians(deg)     # azimuth in the plane: 0 = away from the bird, -90 = to its right
    rows=[]
    def st(a,b,h,az,lean,nod,hl,kind='fox'): rows.append((A(a,b,-.012-.03*abs(b)/.05*.5),h,D(az),lean,nod,hl,kind))
    st(.00,.000,.092,-95,.10,1.05,.066);st(.055,.015,.120,-70,-.05,.75,.058);st(-.045,.012,.066,-110,.22,.80,.050);st(.12,-.02,.104,100,.06,.9,.060);st(-.085,-.01,.115,80,.10,1.15,.055)      # the ones we came for
    st(.17,.03,.135,-60,.12,.8,.070);st(.24,-.01,.090,-120,.15,1.1,.052);st(.02,.03,.150,60,.22,.5,.10,'airy');st(.31,.02,.16,-90,.05,.5,.11,'airy')
    st(-.27,.10,.10,-60,.2,.9,.055);st(-.33,.16,.09,40,.3,.7,.05)                          # close to the eye: only streaks
    for _ in range(int(E_('NG',46))): a=.34+5.2*r.random()**1.5;st(a,r.normal(0,.05),r.uniform(.07,.19),r.uniform(-180,180),r.uniform(0,.35),r.uniform(.3,1.4),r.uniform(.035,.075),'fox' if r.random()<.72 else 'airy')
    for _ in range(int(E_('NL',22))): a=r.uniform(-.2,2.5);st(a,r.normal(0,.04),r.uniform(.03,.07),r.uniform(-180,180),r.uniform(.1,.6),r.uniform(.2,.9),.012)
    n1=f.noise1;G=Grass(rows,int(E_('GS',7)),dew=int(E_('DW',0)));G.gust=lambda t:.55+.25*n1(t,9,.4)+.8*ease(t,1.5,1.9)*(1-.6*ease(t,2.2,2.7))
    fd=lambda t:np.r_[FW,0]
    # the long version: at 7.1 s it lets go of the wall and flies up towards the towers. seconds, metres on, to the right, up
    from scipy.interpolate import PchipInterpolator,CubicSpline
    FL=np.array([(7.05,0,0,0),(7.22,.03,0,-.012),(7.40,.20,-.03,.20),(7.8,1.45,-.25,1.15),(8.5,6.2,-.6,3.1),(9.6,15.5,-.2,5.9),(11.,28.5,1.5,8.9),(13.,48.,3.4,12.6),(15.,67.5,3.8,15.4),(17.5,91.,3.,17.6)],float);F_=PchipInterpolator(FL[:,0],FL[:,1:])
    GZ_=np.array([(5.7,0,0),(6.0,0,0),(6.14,-3.4,.5),(6.7,-3.2,.5),(6.84,-1.2,1.9),(7.1,-1.2,1.6),(7.4,-1.6,-1.5),(8.1,-2.4,1.0),(9.4,-3.4,2.4),(10.2,-1.0,2.9),(11.6,1.2,3.4),(13.,-1.6,4.0),(15.2,-2.4,4.9),(17.5,-1.8,5.6)],float);G_=PchipInterpolator(GZ_[:,0],GZ_[:,1:])
    fly=lambda t:F_(min(max(t,7.05),17.5));gaze=lambda t:G_(min(max(t,5.7),17.5));wing=lambda t:ease(t,7.3,7.9)*(1-.45*ease(t,9.,11.))
    def cam0(t): l=ease(t,-.3,.34);return C0-fd(t)*(.16*(1-l)**1.5+.003*n1(t,1,.7))+np.r_[RT,0]*(.05*(1-l)+.004*n1(t,2,.6)-.022*ease(t,1.22,1.36))+np.array([0,0,.085*(1-l)**1.4-.010*math.exp(-((t-.36)/.06)**2)+.0025*n1(t,3,.8)+.006*ease(t,1.22,1.36)])+(np.r_[RT,0]*-E_('LX',.034)+np.array([0,0,E_('LZ',.020)]))*ease(t,4.0,4.24)
    def cam(t):
        if t<=7.05: return cam0(t)
        a,b,c=fly(t);w=wing(t);return cam0(t)+np.r_[FW*a+RT*(b+w*.22*n1(t,21,.8)),c+w*(.10*abs(math.sin(math.pi*t/.62))+.16*n1(t,22,.7))]
    def look(t):
        yaw=math.radians(E_('YW',0.)-3.2*ease(t,1.22,1.36)+2.2*ease(t,2.02,2.16)-2.6*ease(t,3.04,3.20)+.8*n1(t,5,.5)-E_('LY',2.2)*ease(t,4.02,4.22)+.5*ease(t,4.62,4.76)+gaze(t)[0]+.6*wing(t)*n1(t,23,.8));p=math.radians(E_('PT',4.6)-6.*(1-ease(t,-.1,.34))+1.4*ease(t,1.22,1.36)-.8*ease(t,2.02,2.14)+1.5*ease(t,3.04,3.22)+.6*n1(t,6,.5)+E_('LP',1.3)*ease(t,4.02,4.22)+gaze(t)[1]+.5*wing(t)*n1(t,24,.8));d=FW*math.cos(yaw)+RT*math.sin(yaw);return cam(t)+np.r_[d*math.cos(p),math.sin(p)]*5
    FD=E_('FD',.585);foc0=lambda t:FD*(1+.9*(1-ease(t,-.1,.30))-.10*ease(t,.26,.36)*(1-ease(t,.42,.60))+.05*ease(t,1.24,1.40)*(1-ease(t,1.5,1.72))+E_('FR',1.5)*ease(t,3.18,3.62))
    foc=lambda t:1/((1-ease(t,6.75,7.0))/E_('FE',7.)+ease(t,6.75,7.0)/90.) if t>6. else foc0(t) if t<=3.98 else 1/(1/foc0(t)*(1-ease(t,4.02,4.36))+ease(t,4.02,4.36)/E_('FE',7.)+.10*ease(t,4.34,4.44)*(1-ease(t,4.50,4.70)))      # and on to the towers, once the head has moved out of the way of the grass
    # the town's pigeons wheel round the great tower in two loose bands: out from behind it, across the light, and round again. All of them turn together, none in step
    import birds;NB_=int(E_('NB',26));B,bv=birds.flock(NB_,11,'pigeon');rb=np.random.default_rng(21);SC=rb.uniform(.62,.74,NB_);C_=np.array([-954.,1247.]);z_=gz(*C_);CN=np.asarray(cam(8.),float)[:2];CN=CN+(C_-CN)/np.linalg.norm(C_-CN)*78.;na=int(NB_*.7);bd=np.arange(NB_)>=na;OA=np.where(bd,rb.normal(0,.10,NB_),rb.normal(0,.17,NB_));OR=rb.normal(0,3.2,NB_);OZ=rb.normal(0,2.2,NB_)-np.abs(OA)*6
    def way(i,t):
        b_=bd[i];w=(-.31,.37)[int(b_)];R0,a0,z0=((35.,math.pi/2,49.),(17.,.3,23.))[int(b_)];a=a0+w*(t-10.2)+OA[i]*(1+.35*math.sin(.6*t+i));r_=R0+OR[i]*(1+.4*math.sin(.45*t+2*i))+3.*math.sin(.5*t+(2. if b_ else 0.));q=(CN if b_ else C_)+(RT*math.cos(a)+FW*math.sin(a))*r_
        return (q[0],q[1],z_+z0+OZ[i]*(1+.3*math.sin(.7*t+i))+2.6*math.sin(.42*t+(1. if b_ else 0.))+.5*n1(t,60+i,.6))
    def upd(t):
        G.update(t);birds.flap(B,bv,t,way,SC)
        Q or S0.upd(t)
    return f.Shot(cam,look,E_('LN',50),lambda t:-.03+.05*ease(t,1.22,1.36)-.04*ease(t,2.02,2.16)+.03*ease(t,3.04,3.2)+.008*n1(t,7,.5)+wing(t)*(.045*n1(t,25,.7)-.05*math.sin(math.pi*ease(t,9.4,11.4))+.06*math.sin(math.pi*ease(t,11.2,13.6))),upd,dof=(foc,E_('FN',4.)),dur=4.2,shut=.4,ring=(.024,.0140))

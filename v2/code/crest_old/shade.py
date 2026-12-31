"""shade.py - from the eaves inside the Cangshan gate: the street straight below, late sun ahead, everybody drawn twice, once small and once very long
Local metres: x right, y ahead (towards the sun), z up; the street crosses the picture at a slant. Bluestone slabs are single stones, each with its own piece of one scanned rock."""
from lib import *
import people as pe
from people import Person,dress,line,ALL
from close import Fall,ease
SD=math.radians(21);UU=np.array([math.cos(SD),math.sin(SD)]);WW=np.array([-math.sin(SD),math.cos(SD)]);O0=np.array([0.,8.6])
XY=lambda u,w:O0+np.asarray(u)[...,None]*UU+np.asarray(w)[...,None]*WW
def sag(x,y): u=(x-O0[0])*UU[0]+(y-O0[1])*UU[1];w=(x-O0[0])*WW[0]+(y-O0[1])*WW[1];return .030*np.sin(u*.41+.7*np.sin(w*.5))*np.cos(w*.33+.6)+.018*np.sin(u*1.13+w*.8)-.0022*np.minimum(np.abs(w),6.)**2*.5
RG,SP,DK=0.,.42,1.                                                                          # paving: extra roughness, specular level, darkening (defaults: clean worn granite)
def m_slab(near=False):
    g=NT('slabnear' if near else 'slab');M=g.math;T=R+'ph/tex/granite_tile/';uv=g('TexCoord').outputs['UV'];P=g('NewGeometry').outputs['Position'];c4=g('VertexColor',_set={'layer_name':'Col'});tn=c4.outputs[0];ed=c4.outputs[1]
    im=lambda n,c:(lambda i:(setattr(i.colorspace_settings,'name','sRGB' if c else 'Non-Color'),g('TexImage',_set={'image':i,'interpolation':'Cubic'},Vector=uv).outputs[0])[1])(bpy.data.images.load(T+n+'.jpg',check_existing=True))
    c=im('Diffuse',1);c=g.mix(1.,c,(2.15,2.03,1.86),'MULTIPLY');c=g.mix(1.,c,tn,'MULTIPLY');n1,n2,n3=g.noise(P,.55,6,.62),g.noise(P,3.3,6,.68),g.noise(P,21.,5,.7)
    c=g.mix(g.ramp(n1,.36,.70,.05,.50),c,(.235,.205,.168));c=g.mix(g.ramp(n2,.50,.72,0,.62),c,(.045,.041,.037));c=g.mix(g.ramp(n3,.62,.74,0,.35),c,(.33,.30,.26))        # dust, old wet marks, scuffs
    c=g.mix(1.,c,g.mix(g.ramp(g.noise(P,.23,4,.55),.34,.66),(.58,.57,.56),(1.16,1.15,1.13)),'MULTIPLY')                                                                  # decades of feet, rain and spilt soup, larger than any stone
    w_=g('SeparateXYZ',Vector=g('VectorRotate',_set={'rotation_type':'Z_AXIS'},Vector=P,Angle=-SD).outputs[0]);run_=g.noise(g('CombineXYZ',X=M('MULTIPLY',w_.outputs[0],.35),Y=M('MULTIPLY',w_.outputs[1],3.2)).outputs[0],1.,5,.6);c=g.mix(g.ramp(run_,.56,.74,0,.55),c,(.052,.047,.041))
    ck=M('MULTIPLY',g.ramp(M('ABSOLUTE',M('SUBTRACT',g.noise(P,1.35,3,.45),.5)),.0032,.0),g.ramp(g.noise(P,.62,3,.5),.56,.62));c=g.mix(M('MULTIPLY',ck,.85),c,(.022,.019,.016))
    sp=g('TexVoronoi',Vector=P,Scale=5.5,Randomness=1.);gum=M('MULTIPLY',g.ramp(M('ADD',sp.outputs[0],M('MULTIPLY',n3,.05)),.115,.085),M('GREATER_THAN',g('SeparateColor',i0=sp.outputs[1]).outputs[0],.90));c=g.mix(M('MULTIPLY',gum,.6),c,(.035,.034,.033))
    dirt=M('MULTIPLY',g.ramp(ed,.55,.0),g.ramp(n2,.25,.6,.45,1.));c=g.mix(M('MULTIPLY',dirt,.75),c,(.060,.047,.033))
    if near:                                                                                 # a hand's breadth away: crystals, pits, rubbed-in dust
        a_,b_=g.noise(P,520.,3,.6),g.noise(P,1500.,2,.6);vo=g('TexVoronoi',Vector=P,Scale=240.,Randomness=1.);pit=M('MULTIPLY',g.ramp(vo.outputs[0],.30,.12),M('GREATER_THAN',g('SeparateColor',i0=vo.outputs[1]).outputs[0],.80));c=g.mix(1.,c,g.mix(g.ramp(M('ADD',M('MULTIPLY',a_,.6),M('MULTIPLY',b_,.4)),.32,.68),(.66,.66,.67),(1.30,1.29,1.26)),'MULTIPLY');cr=g('SeparateColor',i0=g('TexVoronoi',Vector=P,Scale=560.).outputs[1]);c=g.mix(1.,c,g.mix(cr.outputs[0],(.62,.61,.60),(1.36,1.35,1.32)),'MULTIPLY');c=g.mix(M('MULTIPLY',M('GREATER_THAN',cr.outputs[1],.88),.72),c,(.022,.021,.022));c=g.mix(M('MULTIPLY',M('LESS_THAN',cr.outputs[1],.07),.55),c,(.62,.60,.56));c=g.mix(M('MULTIPLY',pit,.75),c,(.030,.026,.021));du=g.ramp(M('ADD',g.noise(P,46.,5,.7),M('MULTIPLY',M('SUBTRACT',.5,ed),.35)),.50,.74,0,.62);c=g.mix(du,c,g.mix(b_,(.17,.135,.095),(.34,.29,.22)))
    r=M('ADD',M('MULTIPLY',im('Rough',0),.40),M('ADD',M('MULTIPLY',g.ramp(n1,.3,.7),.16),M('MULTIPLY',n2,.16+RG*2)),clamp=True)
    h=M('ADD',M('MULTIPLY',g.noise(P,2.1,5,.6),.010),M('ADD',M('MULTIPLY',n3,.0011),M('MULTIPLY',g.noise(P,85.,3,.6),.00035)))
    if near: h=M('ADD',h,M('ADD',M('MULTIPLY',M('ADD',a_,M('MULTIPLY',b_,.45)),.00055),M('MULTIPLY',pit,-.0007)))
    nm=g('NormalMap',Strength=1.25,Color=im('nor_gl',0)).outputs[0];c=g.mix(1.,c,(DK,DK,DK),'MULTIPLY') if DK!=1. else c;b=g('BsdfPrincipled',Base_Color=c,Roughness=r,Normal=g.bump(h,1.,1.,nm));b.inputs['Specular IOR Level'].default_value=SP;return g.done(b)
def lattice(x,y,f,seed):
    """smooth value noise, one number per point"""
    from scipy.ndimage import map_coordinates
    r=np.random.default_rng(seed);return map_coordinates(r.normal(size=(256,256)),[np.asarray(x)*f+seed*7.3,np.asarray(y)*f+seed*3.1],order=2,mode='wrap')
def near_slabs(S,xy_,base,seed=9,k=65):
    """the stones right under the beak, modelled down to the chipped arris"""
    r=np.random.default_rng(seed);n=len(S);e=np.array([0,.0015,.0035,.006,.0095,.014,.020,.028]);V=[];UVg=[];CO=[]
    for i,(uc,wc,hu,hw) in enumerate(S):
        j=r.uniform(.002,.0055,2);hu,hw=hu-j[0],hw-j[1];ax=lambda h:np.r_[-h+e,np.linspace(-h+.028,h-.028,k-14)[1:-1],h-e[::-1]];A,B_=np.meshgrid(ax(hu),ax(hw),indexing='ij');du,dw=hu-np.abs(A),hw-np.abs(B_);d=np.minimum(du,dw);U_,W_=uc+A,wc+B_
        pull=.0032*lattice(U_,W_,9.,1)+.0016*lattice(U_,W_,33.,2)+.0009*lattice(U_,W_,95.,3);chip=np.clip(lattice(U_,W_,17.,4)-1.15,0,1.2)*.015+np.clip(lattice(U_,W_,60.,5)-1.1,0,1.)*.006;fall=np.exp(-(d/.016)**1.2)
        z=-.0068*np.exp(-(d/.0052)**1.15)-chip*np.exp(-(d/.020)**2)+.0011*lattice(U_,W_,11.,6)+.00055*lattice(U_,W_,34.,7)+.00028*lattice(U_,W_,95.,8)+r.normal(0,.0028)+r.normal(0,.006)*A+r.normal(0,.005)*B_;z=np.where(d<1e-6,-.045,z)
        q=(pull+.6*chip)*fall;A2=A-np.sign(A)*q*(du<=dw+.01);B2=B_-np.sign(B_)*q*(dw<=du+.01);xy=xy_(uc+A2,wc+B2);V.append(np.concatenate([xy,(z+base(U_,W_))[...,None]],-1).reshape(-1,3))
        sc=.176/max(2*max(hu,hw),.62);ti,tj=r.integers(0,5,2);t=r.random()<.5;a,b=(A,B_) if t else (B_,A);UVg.append(np.stack([(ti+.5)/5+a*sc,(tj+.5)/5+b*sc],-1).reshape(-1,2));val=math.exp(r.normal(0,.13));CO.append(np.concatenate([np.full((k*k,3),val)*np.array([1.02,1.,.97]),np.clip(d/.018,0,1).reshape(-1,1)],1))
    i=np.arange(k*k).reshape(k,k);f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);F=(f[None]+(np.arange(n)*k*k)[:,None,None]).reshape(-1,4);mesh('nearslabs',np.concatenate(V),F,m_slab(True),uv=np.concatenate(UVg)[F],col=np.concatenate(CO)[F],smooth=True);print('near stones',n)
def slabs(seed=4,U=24.,W=12.,part=None,xy_=None,base=None,joints=True,rough=1.,near=None):
    """courses laid across the street, every stone cut by hand, two border bands along it; heaved a little by a century of carts"""
    r=np.random.default_rng(seed);S=[]
    def band(w0,w1,u0,u1,along):
        """stones as (u centre, w centre, half u, half w)"""
        if along:
            u=u0
            while u<u1: L=r.uniform(.75,1.35);S.append((u+L/2,(w0+w1)/2,L/2,(w1-w0)/2));u+=L
        else:
            u=u0
            while u<u1:
                d=r.choice([.36,.42,.48,.55],p=[.2,.35,.3,.15])*r.uniform(.96,1.04);w=w0-r.uniform(0,.8)
                while w<w1:
                    L=r.uniform(.55,1.15);a,b=max(w,w0),min(w+L,w1)
                    if b-a>.16: S.append((u+d/2,(a+b)/2,d/2,(b-a)/2))
                    elif b>a and S: q=S[-1];S[-1]=(q[0],q[1]+(b-a)/2,q[2],q[3]+(b-a)/2)
                    w+=L
                u+=d
    if part: band(part[2],part[3],part[0],part[1],False)
    else: band(-4.62,4.62,-U,U,False)
    for s in(() if part else (-1,1)): a,b=sorted((s*4.62,s*5.06));band(a,b,-U,U,True);a,b=sorted((s*5.06,s*W));band(a,b,-U,U,False)
    S=np.array(S);S0_=S;S=S if near is None else S[~near(S)];n=len(S);k=9;tt=np.array([0,.0,.0,.25,.5,.75,1.,1.,1.]);q=np.arange(k);V=[];UVg=[];ED=[]
    j=r.uniform(.0035,.0075,(n,1));hu,hw=S[:,2:3]-j,S[:,3:4]-j
    # a stone: skirt down in the joint, a rounded arris, then the walked top
    off=np.array([0.,.004,.016]);z_=np.array([-.045,-.0045,0.])
    def axis(h):
        a=np.empty((n,k));a[:,0]=-h[:,0];a[:,1]=-h[:,0]+off[1];a[:,2]=-h[:,0]+off[2];a[:,6]=h[:,0]-off[2];a[:,7]=h[:,0]-off[1];a[:,8]=h[:,0]
        for i in(3,4,5): a[:,i]=a[:,2]+(a[:,6]-a[:,2])*(i-2)/4
        return a
    A,B=axis(hu),axis(hw);u=np.repeat(A[:,:,None],k,2);w=np.repeat(B[:,None,:],k,1);ring=np.minimum(np.minimum(q,k-1-q)[:,None],np.minimum(q,k-1-q)[None]);z=np.where(ring==0,z_[0],np.where(ring==1,z_[1],0.))[None]+np.zeros((n,k,k))
    wob=lambda m,s_:r.normal(0,s_,(n,m,2));e=np.clip(ring,0,2)
    for ax_,arr in((0,u),(1,w)):                                                             # arrises are dressed by eye: never straight, now and then a corner is gone
        nz=np.cumsum(r.normal(0,.0022,(n,k,2)),1);nz-=nz.mean(1,keepdims=True)
        if ax_==0: arr[:,:2,:]+=nz[:,:,0][:,None,:];arr[:,-2:,:]+=nz[:,:,1][:,None,:]
        else: arr[:,:,:2]+=nz[:,:,0][:,:,None];arr[:,:,-2:]+=nz[:,:,1][:,:,None]
    chip=r.random((n,4))<.16
    for c_,(i,l) in enumerate(((0,0),(0,-1),(-1,0),(-1,-1))):
        g_=chip[:,c_]*r.uniform(.010,.038,n);si,sl=(1 if i==0 else -1),(1 if l==0 else -1)
        for a_ in range(2):
            for b_ in range(2): u[:,(a_ if i==0 else -1-a_),(b_ if l==0 else -1-b_)]+=si*g_*.7;w[:,(a_ if i==0 else -1-a_),(b_ if l==0 else -1-b_)]+=sl*g_*.7
    z=z+(r.normal(0,.0040,n)[:,None,None]+r.normal(0,.0075,n)[:,None,None]*u+r.normal(0,.0060,n)[:,None,None]*w)-np.where(ring>=2,.0022*np.exp(-((ring-2)/.8)**2),0)[None]*r.uniform(.3,1.8,n)[:,None,None]
    ang=r.normal(0,.0045,n)[:,None,None];u,w=u*np.cos(ang)-w*np.sin(ang),u*np.sin(ang)+w*np.cos(ang);us,ws=S[:,0,None,None]+u,S[:,1,None,None]+w;xy=(xy_ or XY)(us,ws);V=np.concatenate([xy,(z*rough+(base(us,ws) if base else sag(xy[...,0],xy[...,1])))[...,None]],-1).reshape(-1,3)
    i=np.arange(k*k).reshape(k,k);f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);F=(f[None]+(np.arange(n)*k*k)[:,None,None]).reshape(-1,4)
    # its own piece of rock: one of 25 cut faces, turned, never the joints of the photograph
    ti,tj=r.integers(0,5,n),r.integers(0,5,n);sc=.176/np.maximum(np.maximum(S[:,2],S[:,3])*2,.62)*r.uniform(.80,1.,n);rot=r.integers(0,4,n);a_=u*sc[:,None,None];b_=w*sc[:,None,None];ro=rot[:,None,None];p,q_=np.where(ro%2==0,a_,b_),np.where(ro%2==0,b_,a_);p=np.where(ro>=2,-p,p);uvv=np.stack([(ti[:,None,None]+.5)/5+p,(tj[:,None,None]+.5)/5+q_],-1).reshape(-1,2)
    val=np.exp(r.normal(0,.19,n));hue=r.normal(0,.030,n);tn=np.stack([val*(1+hue),val,val*(1-1.2*hue)],1);tn[r.random(n)<.05]*=[1.35,1.25,1.1];ew=np.clip(ring/2.,0,1);col=np.concatenate([np.repeat(tn[:,None],k*k,1),np.repeat(ew.reshape(1,-1,1),n,0)],-1).reshape(-1,4)
    o=mesh('slabs',V,F,m_slab(),uv=uvv[F],col=col[F],smooth=True);print('slabs',n)
    if not joints: return S0_
    g=NT('joint');P=g('NewGeometry').outputs['Position'];d=g.mix(g.ramp(g.noise(P,2.3,5,.65),.42,.62),g.mix(g.noise(P,40.,4,.7),(.030,.024,.017),(.095,.075,.052)),(.036,.045,.017));t=np.linspace(-U,U,240);s=np.linspace(-W,W,120);u_,w_=np.meshgrid(t,s,indexing='ij');xy=XY(u_,w_);z=sag(xy[...,0],xy[...,1])-.027+.0025*r.normal(size=u_.shape);i=np.arange(u_.size).reshape(u_.shape);mesh('joints',np.concatenate([xy,z[...,None]],-1).reshape(-1,3),np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=d,Roughness=.95,Normal=g.bump(g.noise(P,70.,5,.7),.006))),smooth=True)
def litter(n=1500,seed=8):
    """fallen fans: they drift against the border stones and lie where nobody treads"""
    import assets;r=np.random.default_rng(seed);u,w=r.uniform(-12,12,n*7),r.uniform(-8,8,n*7);d=.055+.9*np.exp(-((np.abs(w)-5.0)/.22)**2)+.26*np.clip((np.abs(w)-4.2)/2.,0,1);g=.55+.75*np.sin(u*.9+2*np.sin(w*.7))*np.sin(w*1.3+u*.31);k=r.random(len(u))<d*np.clip(g,.06,1.4);u,w=u[k][:n],w[k][:n];n=len(u)
    xy=XY(u,w);P=np.c_[xy,sag(xy[:,0],xy[:,1])+.003+r.gamma(1.3,.004,n)];th=r.random(n)*6.28;tl=r.normal(0,.20,(n,2));Z=np.c_[tl,np.ones(n)];Z/=np.linalg.norm(Z,axis=1,keepdims=True);Y=np.c_[np.cos(th),np.sin(th),np.zeros(n)];Y-=Z*(Y*Z).sum(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=np.cross(Y,Z);V,F,UV,C=assets.fan(P,X,Y,Z,r.normal(.043,.009,n).clip(.02,.065),assets.palette(n,r,.02,.26)*r.uniform(.55,1.05,(n,1)),r,seg=5);mesh('litter',V,F,bpy.data.materials.get('ginkgo_leaf') or assets.m_leaf(),uv=UV,col=C);print('litter',n)
def tray(x,y,rad,fill,seed):
    """a split-bamboo winnowing tray on the ground, heaped with something from the hills"""
    r=np.random.default_rng(seed);n=44;a=np.arange(n)*2*np.pi/n;z0=float(sag(x,y))+.012;pr=[(.0,.0),(.5,.0),(.86,.004),(.96,.028),(1.,.062),(1.02,.066),(1.03,.058),(1.0,.020),(.92,-.004)];V=np.concatenate([np.stack([x+R_*rad*np.cos(a)*(1+.01*np.sin(3*a+seed)),y+R_*rad*np.sin(a),z0+h+0*a],1) for R_,h in pr]);i=np.arange(len(V)).reshape(-1,n);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4)
    g=NT('tray');P=g('NewGeometry').outputs['Position'];s=g('SeparateXYZ',Vector=P);M=g.math;wv=M('MULTIPLY',M('SINE',M('MULTIPLY',s.outputs[0],420.)),M('SINE',M('MULTIPLY',s.outputs[1],420.)));mesh('tray',V,F,g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(wv,-.5,.6),(.13,.082,.036),(.40,.285,.135)),Roughness=.7,Normal=g.bump(wv,.002))),smooth=True)
    import bmesh
    def ball(name,col,sz,squash=1.,rough=.45):
        b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=3,radius=sz/2);me=bpy.data.meshes.new(name);b.to_mesh(me);b.free();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);v=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]*=squash;v[:,2]-=.10*sz*np.exp(-(np.hypot(v[:,0],v[:,1])/(.16*sz))**2)*np.sign(v[:,2]);me.vertices.foreach_set('co',v.ravel());me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
        h=NT(name);R_=h('ObjectInfo').outputs['Random'];p=h('TexCoord').outputs['Object'];c=h.mix(R_,tuple(q*.72 for q in col),tuple(min(q*1.2,.9) for q in col));c=h.mix(h.ramp(h.noise(p,30.,4),.6,.75,0,.35),c,tuple(q*.4 for q in col));me.materials.append(h.done(h('BsdfPrincipled',Base_Color=c,Roughness=rough,Normal=h.bump(h.noise(p,300.,2),.0006))));return o
    K=dict(orange=((.72,.235,.022),.060,.86,.42),walnut=((.33,.205,.105),.034,1.05,.8),persimmon=((.70,.135,.018),.066,.78,.30),apple=((.42,.045,.030),.070,.92,.35),potato=((.40,.29,.16),.060,.75,.85),lime=((.24,.33,.05),.048,.95,.45))[fill];sz=K[1]
    o=ball(f'{fill}{seed}',K[0],sz,K[2],K[3]);Q=[];lay=0
    while lay<4:
        m=int(.74*((.90-.20*lay)*rad)**2/(sz/2)**2);tr=0;L=[]
        while len(L)<m*.86 and tr<m*40:
            tr+=1;a_=r.random()*6.28;q=(.90-.20*lay)*(rad-sz*.4)*math.sqrt(r.random());c=np.array([q*math.cos(a_),q*math.sin(a_)])
            if all((c[0]-e[0])**2+(c[1]-e[1])**2>(sz*.93)**2 for e in L): L.append(c)
        Q+=[(x+c[0],y+c[1],z0+sz*.45+lay*sz*.72+r.normal(0,.05*sz)) for c in L];lay+=1
    Q=np.array(Q);instances(o,Q,r.random(len(Q))*6.28,r.uniform(.84,1.14,len(Q)),f'{fill}s{seed}',.45,r)
def eave():
    """the edge the bird sits on: two lines of round tiles, far too near to be sharp"""
    from bai import m_tile
    m=m_tile();n=9
    for i in range(6):
        x=-1.35+.235*i;a=np.linspace(0,np.pi,n);y=np.array([-.45,.262+.012*math.sin(i*2.1)]);V=np.array([(x+.075*math.cos(q),yy,.075*math.sin(q)-.62+.42*(-yy)) for yy in y for q in a]);V[:,2]+=11.;k=np.arange(2*n).reshape(2,n);F=np.stack([k[0,:-1],k[0,1:],k[1,1:],k[1,:-1]],-1);mesh(f'et{i}',V,F,m,smooth=True);c=np.concatenate([V[n:],[[x,y[1],V[n:,2].min()]]]);F=np.array([(j,j+1,n,n) for j in range(n-1)]);mesh(f'ed{i}',c,F[:,:3],m)
def folk():
    P=[];j=0;BH=dict(w=(1.53,1.68),m=(1.64,1.80),k=(1.02,1.30));W=['Female_Adult_01','Female_Adult_05','Female_Adult_08','Female_Adult_11','Female_Adult_15','Female_Adult_04','Business_Female_02'];MN=['Male_Adult_05','Male_Adult_10','Male_Adult_02','Male_Adult_17','Male_Adult_06','Male_Adult_14','Male_Adult_04'];KD=['Female_Child_01','Male_Child_01','Female_Child_02'];cnt=dict(w=0,m=0,k=0);r=np.random.default_rng(5)
    def add(who,clip,u,w,d=None,v=None,yaw=None,ph=None,acc=None,slant=0.):
        """u,w: where they are two seconds in; d: +1/-1 along the street"""
        nonlocal j;j+=1;x={}
        if who=='bai': n=('Female_Adult_09','Female_Adult_14')[j%2];x=dict(bai='young',h=r.uniform(1.56,1.63))
        elif who=='gran': n=('Female_Adult_14','Female_Adult_09')[j%2];x=dict(bai='old',grey=r.uniform(.4,.8),stoop=r.uniform(.12,.24),h=r.uniform(1.46,1.53))
        elif who=='gramp': n=('Gardener_Male_01','Male_Adult_08')[j%2];x=dict(grey=r.uniform(.4,.8),stoop=r.uniform(.05,.15),h=r.uniform(1.58,1.66))
        else: L=dict(w=W,m=MN,k=KD)[who];n=L[cnt[who]%len(L)];cnt[who]+=1;x=dict(h=r.uniform(*BH[who]))
        sx='f' if 'Female' in n else 'm'
        if d: dr=UU*d+WW*slant;dr/=np.linalg.norm(dr);A=XY(u,w)-dr*v*2.;x.update(path=line(A,A+dr*10,.07,j),speed=v)
        else: x.update(at=XY(u,w),yaw=SD+yaw)
        p=Person(n,f'{sx}_{clip}',200+j,phase=r.random()*4 if ph is None else ph,**x);dress(p,900+j)
        if acc is not None:                                                                  # what this one carries is chosen, not drawn by lot
            [bpy.data.objects.remove(q[1]) for q in p.acc];p.acc=[]
            for k_,s_ in acc: o=bpy.data.objects.new(k_,pe.acc_mesh(k_,s_));bpy.context.scene.collection.objects.link(o);p.acc.append((k_,o,1 if j%2 else -1,r.normal(0,1,3)))
        P.append(p);return p
    S1,S2,N1,N2,N3,F1='walk_stroll_01','walk_stroll_02','walk_neutral_01','walk_neutral_02','walk_neutral_03','walk_fast_01'
    add('gran','walk_slow_01',-1.3,-.7,1,.62,acc=[('scarf',1),('basket',2)]);add('gran','walk_slow_02',-2.15,.05,1,.60,acc=[('scarf',2),('basket',5)])
    add('w',S1,2.6,1.9,-1,.95,acc=[('tote',1)]);add('k',N2,2.2,1.25,-1,1.02,acc=[('pack',1)]);add('m',S2,2.9,2.6,-1,.94,acc=[])
    add('m',F1,-4.9,2.3,1,1.55,acc=[('pack',4)],slant=-.10);add('w',N3,4.8,-2.3,-1,1.22,acc=[('hat',0)]);add('bai',S1,5.6,.4,-1,.88);add('w',S2,6.35,.95,-1,.90,acc=[('tote',3)])
    add('gramp','walk_slow_01',.9,-3.3,-1,.58,acc=[('hat',1)]);add('w',N1,-6.4,-2.3,1,1.12,acc=[('hat',4),('tote',0)]);add('m',N2,-6.9,-1.6,1,1.10,acc=[('hat',3)])
    add('k',F1,-.2,3.4,1,1.75,acc=[],slant=.12);add('k',F1,-1.3,3.75,1,1.62,acc=[('pack',2)],slant=.05);add('m',N3,.9,5.9,1,1.15,acc=[('pack',5)]);add('w',S1,-3.6,5.6,-1,.92,acc=[('hat',2)])
    add('m',N1,7.6,-4.0,-1,1.2,acc=[]);add('w',N2,-8.6,1.0,1,1.2,acc=[('tote',5)]);add('gran','walk_slow_02',3.9,4.6,-1,.6,acc=[('scarf',0)]);add('w','cell_phone_textmessage',-3.2,-4.0,yaw=1.9,acc=[('tote',2)]);add('m','take_picture',5.2,3.4,yaw=2.7,acc=[('pack',0)])
    add('gran','idle_neutral_03',2.35,-5.75,yaw=1.5,acc=[('scarf',1)]);add('w','gestic_listen_neutral_01',1.9,-4.35,yaw=-1.45,acc=[('tote',4)]);add('gramp','idle_look_around_01',3.3,-5.7,yaw=1.8,acc=[('hat',5)]);return P
def shade_shot():
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d));sky('qwantani_late_afternoon_puresky',E_('LA',14));bpy.context.scene.cycles.diffuse_bounces=5;n1=f.noise1
    slabs();litter();eave();C=np.array([0,0,11.])
    for i,(u,w,R_,k) in enumerate(((1.35,-5.05,.36,'orange'),(2.15,-5.0,.33,'walnut'),(2.95,-5.02,.35,'persimmon'),(3.72,-4.98,.30,'lime'),(1.0,-5.75,.30,'potato'))): tray(*XY(u,w),R_,k,i+3)
    from street import plants,ph_model
    for nm,(u,w),h,yw in(('wicker_basket_01',(.45,-5.75),.20,.4),('chinese_stool',(4.35,-5.75),.42,1.1)):
        L_=ph_model(nm);z0=min(v[2] for o in L_ for v in o.bound_box);z1=max(v[2] for o in L_ for v in o.bound_box);c=XY(u,w)
        for o in L_: k=h/(z1-z0);o.scale=(k,)*3;o.location=(*c,float(sag(*c))-z0*k);o.rotation_euler=(0,0,yw)
    p=plants([f'gn{i}{e}' for i in(0,2,4) for e in('','_lv')]);q=[(-15.5,20.5,.4,.82,0),(4.2,23.6,2.1,.86,2),(16.5,17.,4.,.8,4),(-6.6,25.5,1.2,.78,2)]
    for i in(0,2,4):
        k=[a for a in q if a[4]==i]
        if k: k=np.array(k);[instances(p[f'gn{i}{e}'],np.c_[k[:,:2],-.05+0*k[:,0]],k[:,2],k[:,3],f'st{i}{e}') for e in('','_lv')]
    # the houses across the way keep the far corner in shade
    mesh('house',[(-60,31,-1),(-9.5,31,-1),(-9.5,31,7.4),(-60,31,7.4),(12.5,26,-1),(60,26,-1),(60,26,7.2),(12.5,26,6.4)],[(0,1,2,3),(4,5,6,7)])
    P=folk();T0=np.array([0.,8.5,0.]);gust=lambda t:(.35*t+.5*max(t-2.2,0)**2*.6,.35+.6*max(t-2.2,0));fall=Fall((-9,1,0),(9,17,8.),int(E_('NF',120)),wind=np.array([.8,-.6]),gust=gust,size=.036)
    def cam(t): h=.045*(max(0.,1-((t-1.62)/.09)**2)+max(0.,1-((t-1.86)/.08)**2));return C+np.array([.16*ease(t,1.53,1.95)+.012*n1(t,1,.7),.05*ease(t,1.53,1.95)+.010*n1(t,2,.6),h+.008*n1(t,3,.8)-.05*ease(t,3.95,4.2)])
    def look(t): return T0+np.array([-1.5+1.7*ease(t,.75,.90)+1.0*ease(t,1.6,1.95)-1.5*ease(t,2.75,2.92)+.16*n1(t,5,.5),-.4+.7*ease(t,.75,.90)-.8*ease(t,2.75,2.92)+.5*ease(t,3.4,3.55)+.13*n1(t,6,.55),0])
    roll=lambda t:-.05+.10*ease(t,.75,.92)-.13*ease(t,2.75,2.95)+.06*ease(t,3.4,3.55)+.012*n1(t,7,.5);gd=lambda x,y:float(sag(x,y))
    def upd(t): [q.update(t,gd) for q in P];fall.update(t)
    return f.Shot(cam,look,E_('LN',33),roll,upd,dof=(lambda t:13.2,E_('FN',2.0)),dur=4.4,shut=.40)

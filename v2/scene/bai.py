"""bai.py - close-range Dali: houses built board by board and tile by tile in the street frame of Yu'er Road (s metres from Cangshan Gate, n to the north side)"""
from basin import *
from air import plants,apply
AX=math.radians(22.);EX=np.array([math.cos(AX),math.sin(AX)]);EN=np.array([-math.sin(AX),math.cos(AX)])
W2=lambda s,n:(np.asarray(s)[...,None]*EX+np.asarray(n)[...,None]*EN)
GS=np.linspace(-300,620,93);_gz=ground(*W2(GS,0*GS).T);_gz=np.convolve(np.pad(_gz,6,'edge'),np.ones(13)/13,'valid');gs=lambda s:np.interp(s,GS,_gz)
def scan(name,tex,size=2.,tint=(1,1,1),rough=1.,bump=1.,wet=0.,extra=None,sat=1.,box=False,val=1.,notile=False):
    """scanned surface; UVs are in metres"""
    g=NT(name);im=lambda n:bpy.data.images.load(next(p for p in [R+f'ph/tex/{tex}/{n}.jpg',R+f'ph/tex/{tex}/{n}.png'] if os.path.exists(p)),check_existing=True);P=g('NewGeometry').outputs['Position'];uv=g.scale(P if box else g('TexCoord').outputs['UV'],1/size);t=lambda n,c:(lambda i:(setattr(i.colorspace_settings,'name','sRGB' if c else 'Non-Color'),g('TexImage',_set={'image':i,**({'projection':'BOX','projection_blend':.3} if box else {})},Vector=uv).outputs[0])[1])(im(n))
    if notile:                                                                              # the same photograph at another scale and place wherever a slow noise says so: the eye finds no grid
        uv0=uv;C1,N1,R1=t('Diffuse',1),t('nor_gl',0),t('Rough',0);uv=g('Mapping',Vector=uv0,Scale=(.77,.77,1),Location=(.37,.61,0)).outputs[0];km=g.ramp(g.noise(P,.42,7,.66),.485,.525);T_={'Diffuse':g.mix(km,C1,t('Diffuse',1)),'nor_gl':g.mix(km,N1,t('nor_gl',0)),'Rough':g.mix(km,R1,t('Rough',0))};t=lambda n,c:T_[n]
    c=t('Diffuse',1);c=g('HueSaturation',Hue=.5,Saturation=sat,Value=val,Fac=1.,Color=c).outputs[0];c=g.mix(1.,c,tint,'MULTIPLY');n=g.noise(P,.35,6,.6);c=g.mix(1.,c,g.mix(g.ramp(n,.3,.7),(.72,.71,.69),(1.12,1.11,1.09)),'MULTIPLY');sz=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);st=g.noise(g.scale(g('TexCoord').outputs['UV'],(3.1,.22,1)),1.,5,.65)
    if wet: c=g.mix(g.ramp(st,.50,.78,0,wet),c,(.11,.10,.088))
    if extra: c=extra(g,c,sz,P)
    r=g.math('MULTIPLY',t('Rough',0),rough,clamp=True);b=g('BsdfPrincipled',Base_Color=c,Roughness=r,Normal=g('NormalMap',Strength=bump,Color=t('nor_gl',0)).outputs[0]);b.inputs['Specular IOR Level'].default_value=.35;return g.done(b)
HUE=0.
MENDED=[0.]                                                                                    # how many spots of a roof were laid again with tiles from another year
def m_tile(island=False):
    g=NT('claytile');p=g('NewGeometry').outputs['Position'];r=g('ObjectInfo').outputs['Random'];r=g.math('FRACT',g.math('ADD',r,g('NewGeometry').outputs['Random Per Island'])) if island else r;n=g.noise(p,.55,6,.62);f=g.noise(p,16.,4,.6);m=g.noise(p,3.2,5,.62);c=g.mix(r,(.034,.036,.040),(.105,.105,.104));c=g.mix(g.ramp(n,.35,.7,0,.45),c,(.135,.132,.122));c=g.mix(g.ramp(f,.5,.7,0,.5),c,(.045,.045,.043));c=g.mix(g.math('MULTIPLY',g.ramp(m,.56,.68),g.ramp(n,.3,.55)),c,(.095,.090,.040));tc=g('TexCoord');tc.from_instancer=True;iu=g('SeparateXYZ',Vector=tc.outputs['UV']);ag,ms=iu.outputs[0],iu.outputs[1]
    if MENDED[0]:
        M=g.math;v=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g.scale(p,(.34,.34,.10)),Scale=1.,Randomness=1.);w=g('SeparateColor',i0=v.outputs[1]).outputs;k=M('MULTIPLY',g.ramp(M('ADD',v.outputs[0],M('MULTIPLY',M('SUBTRACT',g.noise(p,2.6,4,.7),.5),.16)),.33,.30),M('GREATER_THAN',w[0],1-MENDED[0]));ag=g.ramp(M('ADD',ag,M('MULTIPLY',k,M('SUBTRACT',M('MULTIPLY',w[1],1.9),.95))),0.,1.);r2=M('FRACT',M('MULTIPLY',r,37.3));r3=M('FRACT',M('MULTIPLY',r,91.7));one=g.ramp(r2,0.,1.,.66,1.34);one=M('MULTIPLY',one,M('ADD',1.,M('MULTIPLY',M('GREATER_THAN',r3,.978),.8)));pk=g.ramp(g.noise(p,.055,2,.4),.42,.60,.18,1.);one=M('ADD',1.,M('MULTIPLY',M('SUBTRACT',one,1.),pk));c=g.mix(1.,c,g('CombineXYZ',X=one,Y=one,Z=M('MULTIPLY',one,.97)),'MULTIPLY')      # no tile has the grey of its neighbour, one in twenty is pale with lichen or new
    c=g.mix(1.,c,g.mix(ag,(.52,.55,.60),(1.72,1.60,1.42)),'MULTIPLY');c=g.mix(g.math('MULTIPLY',g.ramp(g.math('ADD',g.noise(p,1.1,7,.66),g.math('MULTIPLY',ms,.30)),.66,.86),.60),c,g.mix(r,(.055,.053,.026),(.115,.103,.060)));
    if HUE: M=g.math;hu=M('FRACT',M('MULTIPLY',ag,53.7));c=g.mix(1.,c,g.mix(hu,tuple(1+HUE*q for q in(.34,.05,-.26)),tuple(1+HUE*q for q in(-.12,0.,.12))),'MULTIPLY');li=M('MULTIPLY',g.ramp(g.noise(p,5.5,6,.72),.57,.66),g.ramp(ag,.35,.9));c=g.mix(M('MULTIPLY',li,.55*min(1.,HUE)),c,g.mix(r,(.20,.195,.165),(.30,.28,.20)))       # clay from another kiln; lichen on the old ones
    b=g('BsdfPrincipled',Base_Color=c,Roughness=.88,Normal=g.bump(f,.012));return g.done(b)
def m_glass():
    g=NT('pane');b=g('BsdfPrincipled',Base_Color=(.02,.022,.024),Roughness=.06);return g.done(b)
def m_wood(name,col,tex='weathered_brown_planks',v=1.6): return scan(name,tex,1.4,tint=col,sat=.55,val=v,wet=.35)
r_=lambda q,a,b:float(q.uniform(a,b))
class Kit:
    smooth_ridge=False
    bay=3.3;pitr=(23,27);hsm=99.                                                           # width of a bay, pitch of the roof, how high the stone may reach
    laid=False
    ragged=False                                                                            # stonework that ends in single stones, not along a ruler
    ends=(.42,.60)                                                                          # how many ridges have lost their upturned ends, how many keep a stump
    def __init__(s):
        s.B={};s.tiles=[];s.age={};s.sagk=0.;s.rng=np.random.default_rng(21);s.sg=1.;s.org=0.
        line=lambda g,c,sz,P:c
        s.M=dict(plaster=scan('k_plaster','white_plaster_02',2.6,notile=True,wet=.62,val=1.12,sat=.45),plaster2=scan('k_plaster2','worn_plaster_wall',2.4,notile=True,wet=.45,sat=.55,val=1.08),stone=scan('k_stone','stone_wall_04',2.2,notile=True,sat=.5,val=.9),brick=scan('k_brick','castle_wall_slates',2.4,sat=.45,val=.85),gband=scan('k_gband','grey_plaster_02',2.,sat=.3,val=.42),lime=scan('k_lime','white_plaster_rough_02',2.,sat=.4,val=1.05,wet=.3),red=m_wood('k_red',(.62,.17,.10)),brown=m_wood('k_brown',(.42,.25,.16)),dark=m_wood('k_dark',(.18,.14,.115)),pave=scan('k_pave','large_grey_tiles',3.,sat=.5,val=.72),kerb=scan('k_kerb','grey_plaster_02',2.,sat=.3,val=.75),pane=m_glass(),black=m_plain_('k_black',(.012,.011,.010)),cloth=None)
        for k,f_ in s.more.items(): s.M[k]=f_()
        if s.endvar: s.M['mort']=scan('k_mort','grey_plaster_02',.9,sat=.5,val=.36,bump=1.5);s.M['brick']=scan('k_brickN','castle_wall_slates',2.1,sat=.45,val=.80,notile=True,wet=.7)
    more={}                                                                                  # further materials a shot wants: name -> function that builds it
    alias={};smooth_eaves=False
    def add(s,m,q,uv):
        m=s.alias.get(m,m);s.B.setdefault(m,([],[],[]));b=s.B[m];b[0].append(q);b[1].append(uv);b[2].append(len(q)//4)
    def box(s,m,s0,s1,n0,n1,z0,z1):
        """street-frame box; n counts away from the street axis on side sg, z above local ground of the house"""
        a,b=sorted((s0,s1));c,d=sorted((n0,n1));e,f=sorted((z0,z1));V=np.array([[a,c,e],[b,c,e],[b,d,e],[a,d,e],[a,c,f],[b,c,f],[b,d,f],[a,d,f]],float);F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)];U=[(0,2),(1,2),(0,2),(1,2),(0,1),(0,1)];q=V[np.array(F)].reshape(-1,3);u=np.stack([V[list(fc)][:,list(ax)] for fc,ax in zip(F,U)]).reshape(-1,2);w=q.copy();w[:,:2]=W2(q[:,0],q[:,1]*s.sg);w[:,2]+=s.org
        if s.sg<0: i=np.arange(24).reshape(6,4)[:,::-1].ravel();w=w[i];u=u[i]
        s.add(m,w,u)
    def beam(s,m,s0,s1,n0,n1,za,zb):
        """a box whose two ends stand at different heights: za,zb = (bottom, top) at s0 and at s1"""
        b0=len(s.B[m][0]) if m in s.B else 0;s.box(m,s0,s1,n0,n1,0.,1.);w=s.B[m][0][-1];e,f=(za,zb) if s0<=s1 else (zb,za);k=np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0)]);at=np.array([0,1,1,0,0,1,1,0]);tp=np.array([0,0,0,0,1,1,1,1]);z=np.where(at==0,np.where(tp==0,e[0],e[1]),np.where(tp==0,f[0],f[1]))[k].ravel()
        if s.sg<0: z=z[np.arange(24).reshape(6,4)[:,::-1].ravel()]
        w[:,2]=z+s.org
    def tri(s,m,p):
        p=np.array(p,float);w=p.copy();w[:,:2]=W2(p[:,0],p[:,1]*s.sg);w[:,2]+=s.org;s.add(m,w,p[:,1:])
    def slope(s,s0,s1,nl,zl,nh,zh,lift=0.,vis=1.):
        """tiled plane from the eave line (nl,zl) up to (nh,zh)"""
        if s.patch: return s.slab(s0,s1,nl,zl,nh,zh,lift)
        r=s.rng;L=s1-s0;H=math.hypot(nh-nl,zh-zl);nu=max(1,int(L/.235/s.tk));nv=max(1,int(H/.165/s.tk));u,v=np.meshgrid((np.arange(nu)+.5)/nu,(np.arange(nv)+.3)/nv);u,v=u.ravel(),v.ravel();c=(2*u-1);z=zl+(zh-zl)*v+lift*np.abs(c)**5*(1-v)-.05*4*u*(1-u)*(L/12)+.03-s.sagk*4*u*(1-u)*(.25+.75*v)+s.sagk*.40*np.sin(s0*3.1+L*u*1.15+v*1.7)*v*(1-v)*4;n=nl+(nh-nl)*v;S=s0+L*u;k=r.random(len(u))>.003
        P=np.stack([S,n,z],1)+r.normal(0,1,(len(u),3))*[.010,.012,.008];d=np.array([0,nh-nl,zh-zl])/H;X=np.tile([1.,0,0],(len(u),1))+r.normal(0,.035,(len(u),3));Y=np.tile(d,(len(u),1))+r.normal(0,.03,(len(u),3));X=X if nh>nl else -X;s.tiles.append(s.world(P,X,Y,k));s.fascia(s0,s1,nl,nh,zl,lift)
        m_=11 if s.sagk>0 or lift else 1;gz=lambda a,b:zl+(zh-zl)*b-.05-s.sagk*4*a*(1-a)*(.25+.75*b)-(.03 if s.sagk>0 else 0)+lift*abs(2*a-1)**5*(1-b)
        for i in range(m_):
            for j in range(3 if s.sagk>0 else 1):
                J=3 if s.sagk>0 else 1;Q=np.array([[s0+L*a,nl+(nh-nl)*b,gz(a,b)] for a,b in((i/m_,j/J),((i+1)/m_,j/J),((i+1)/m_,(j+1)/J),(i/m_,(j+1)/J))]);s.tri('dark',Q if (nh>nl) else Q[::-1])
    def fascia(s,s0,s1,nl,nh,zl,lift):
        """the board behind the drip tiles rises with them towards the corners (it used to run on level, and the sky showed between)"""
        e=.1 if nh>nl else -.1;g=np.array([0,1]) if not lift else np.array([0,.03,.07,.12,.2,.8,.88,.93,.97,1.]);f=lambda t:lift*abs(2*t-1)**5
        if lift and s.smooth_eaves:                                                              # one board bent to the curve: in short level pieces its lower edge was a flight of steps
            g=np.linspace(0,1,25);g=np.unique(np.r_[0,.5-.5*np.cos(np.pi*g),1]);S=(s0+(s1-s0)*g).clip(s0+.05,s1-.05);n0,n1=sorted((nl+.02*np.sign(e),nl+e*.8));F=f(g)
            for i in range(len(g)-1):
                a,b=S[i],S[i+1];za,zb=zl+F[i],zl+F[i+1];lo,hi=-.115,-.03
                for Q in ([(a,n0,za+lo),(b,n0,zb+lo),(b,n0,zb+hi),(a,n0,za+hi)],[(b,n1,zb+lo),(a,n1,za+lo),(a,n1,za+hi),(b,n1,zb+hi)],[(a,n1,za+lo),(b,n1,zb+lo),(b,n0,zb+lo),(a,n0,za+lo)]): s.tri('dark',Q if s.sg>0 else Q[::-1])
            return
        for a,b in zip(g[:-1],g[1:]): s.box('dark',max(s0+.05,s0+(s1-s0)*a),min(s1-.05,s0+(s1-s0)*b),nl,nl+e,zl-.14+min(f(a),f(b)),zl-.03+max(f(a),f(b)))
    def slab(s,s0,s1,nl,zl,nh,zh,lift):
        r=s.rng;L=s1-s0;H=math.hypot(nh-nl,zh-zl);nu=max(1,math.ceil(L/1.175-.12));nv=max(1,math.ceil(H/.99-.12));u,v=np.meshgrid((np.arange(nu)+.5)/nu,(np.arange(nv)+.5)/nv);u,v=u.ravel(),v.ravel();mu,mv=min(.5,.5875/L),min(.5,.495/H);u=u.clip(mu,1-mu) if L>1.2 else u;v=v.clip(mv,1-mv*.8) if H>1. else v
        hz=lambda u,v:zl+(zh-zl)*v+lift*np.abs(2*u-1)**5*(1-v)-.05*4*u*(1-u)*(L/12)+.03-s.sagk*4*u*(1-u)*(.25+.75*v)+s.sagk*.40*np.sin(s0*3.1+L*u*1.15+v*1.7)*v*(1-v)*4
        e=.02;P=np.stack([s0+L*u,nl+(nh-nl)*v,hz(u,v)+r.normal(0,.006,len(u))],1);X=np.stack([np.full(len(u),2*e*L),0*u,hz(u+e,v)-hz(u-e,v)],1)/(2*e*L)+r.normal(0,.010,(len(u),3));Y=np.stack([0*u,np.full(len(u),nh-nl)*2*e,hz(u,v+e)-hz(u,v-e)],1)/(2*e*H)+r.normal(0,.010,(len(u),3));X=X if nh>nl else -X;s.pset=getattr(s,'pset',set())|{len(s.tiles)};s.tiles.append(s.world(P,X,Y));s.fascia(s0,s1,nl,nh,zl,lift)
        m_=9 if s.sagk>0 else 1;J=3 if s.sagk>0 else 1;gz=lambda a,b:zl+(zh-zl)*b-.06-s.sagk*4*a*(1-a)*(.25+.75*b)-(.03 if s.sagk>0 else 0)+(lift*abs(2*a-1)**5*(1-b) if m_>1 else 0)
        for i in range(m_):
            for j in range(J): Q=np.array([[s0+L*a,nl+(nh-nl)*b,gz(a,b)] for a,b in((i/m_,j/J),((i+1)/m_,j/J),((i+1)/m_,(j+1)/J),(i/m_,(j+1)/J))]);s.tri('dark',Q if (nh>nl) else Q[::-1])
    def world(s,P,X,Y,k=None):
        def w(a,pos):
            b=a.copy();b[:,:2]=a[:,:1]*EX+a[:,1:2]*s.sg*EN
            if pos: b[:,2]+=s.org
            return b
        P,X,Y=w(P,1),w(X,0),w(Y,0);X=X*s.sg if False else X
        if s.sg<0: X=-X
        return [q if k is None else q[k] for q in (P,X,Y)]
    def ridge(s,s0,s1,n,z):
        r=s.rng;m=int((s1-s0)/.2/s.tk);k_=8 if s.sagk>0 else 1;zr=lambda i:z-s.sagk*4*(i/k_)*(1-i/k_)
        if s.smooth_ridge: k_=14;[s.beam('dark',s0+(s1-s0)*i/k_,s0+(s1-s0)*(i+1)/k_,n-.09,n+.09,(zr(i)-.09,zr(i)+.20),(zr(i+1)-.09,zr(i+1)+.20)) for i in range(k_)]
        else: [s.box('dark',s0+(s1-s0)*i/k_,s0+(s1-s0)*(i+1)/k_,n-.09,n+.09,z-.09-s.sagk*4*(i+.5)/k_*(1-(i+.5)/k_),z+.20-s.sagk*4*(i+.5)/k_*(1-(i+.5)/k_)) for i in range(k_)]
        x=s0+(np.arange(m)+.5)*.2*s.tk;uu=(x-s0)/(s1-s0);P=np.stack([x,0*x+n,0*x+z+.17-s.sagk*4*uu*(1-uu)],1);s.tiles.append(s.world(P,np.tile([0,1.,0],(m,1))+r.normal(0,.03,(m,3)),np.tile([1.,0,0],(m,1))+r.normal(0,.03,(m,3))))
        q=np.random.default_rng(int(abs(s0*1000+n*377+z*91))%2**31) if s.endvar else None
        if q is not None and q.random()<(.13 if s.patch else .38):                                                # this family pointed its ridge with mortar: no row of tiles to catch the light
            s.tiles[-1][0][:,2]-=.12;k_=24;hz=np.convolve(q.normal(0,.020,k_+4),np.ones(5)/5,'valid');wd=np.convolve(q.normal(0,.03,k_+4),np.ones(5)/5,'valid');fz=lambda i:z-s.sagk*4*(i+.5)/k_*(1-(i+.5)/k_)
            if s.smooth_ridge:
                hh=np.r_[hz[:k_],hz[k_-1]];ze=lambda i:z-s.sagk*4*(i/k_)*(1-i/k_)
                if s.laid:                                                                   # the ridge is laid of single tiles on a bed of mortar: no two sit alike, a few have gone
                    L_=s1-s0;zz=lambda x:np.interp((x-s0)/L_*k_,np.arange(k_+1),[ze(i)+.215+hh[i] for i in range(k_+1)]);zb=lambda x:z-s.sagk*4*((x-s0)/L_)*(1-(x-s0)/L_);x=s0
                    while x<s1-.05:
                        w=min(float(q.uniform(.15,.27)),s1-x);e=float(q.normal(0,.011))-(.055 if q.random()<.05 else 0.);t=float(q.normal(0,.010));c=float(q.normal(0,.012));v=float(q.uniform(-.018,.022));g_=float(q.uniform(.002,.012));s.beam('mort',x+g_,x+w-g_*.3,n-.10-v+c,n+.10+v+c,(zb(x)+.07,zz(x)+e-t),(zb(x+w)+.07,zz(x+w)+e+t));x+=w
                else:
                    for i in range(k_): s.beam('mort',s0+(s1-s0)*i/k_,s0+(s1-s0)*(i+1)/k_,n-.105-wd[i],n+.105+wd[i],(ze(i)+.08,ze(i)+.215+hh[i]),(ze(i+1)+.08,ze(i+1)+.215+hh[i+1]))
            else:
              for i in range(k_): s.box('mort',s0+(s1-s0)*i/k_-.01,s0+(s1-s0)*(i+1)/k_+.01,n-.105-wd[i],n+.105+wd[i],fz(i)+.08,fz(i)+.215+hz[i])
        for e,d in((s0,-1),(s1,1)):                                                         # upturned ridge ends; on some roofs broken off, or never there
            if q is not None:
                u=q.random();f=q.uniform(.45,1.2)
                if u<s.ends[0]: s.box('dark',e,e+d*.09,n-.08,n+.08,z-.04,z+.21);continue
                for i in range(int(q.integers(3,7)) if u<s.ends[1] else 9): s.box('dark',e+d*i*.05,e+d*(i+1.05)*.05,n-.055,n+.055,z+.02+f*.0042*i*i,z+.20+f*.0050*i*i)
                continue
            for i in range(9): s.box('dark',e+d*i*.05,e+d*(i+1.05)*.05,n-.055,n+.055,z+.02+.0042*i*i,z+.20+.0050*i*i)
    def lattice(s,m,s0,s1,n,z0,z1,cas=2,fr=.055):
        """timber casements with a Chinese grid, 4 cm proud of dark glass"""
        s.box('pane',s0,s1,n+.05,n+.07,z0,z1);w=(s1-s0)/cas
        for i in range(cas):
            a,b=s0+i*w,s0+(i+1)*w
            for x in(a,b-fr): s.box(m,x,x+fr,n-.02,n+.05,z0,z1)
            for z in(z0,z1-fr,z0+(z1-z0)*.24): s.box(m,a,b,n-.02,n+.05,z,z+fr)
            k=max(2,int(w/.17));zz=z0+(z1-z0)*.24
            for j in range(1,k): x=a+(b-a)*j/k;s.box(m,x-.011,x+.011,n+.01,n+.04,zz,z1)
            for j in range(1,int((z1-zz)/.2)): z=zz+j*.2;s.box(m,a,b,n+.012,n+.038,z-.011,z+.011)
            s.box(m,a+fr,b-fr,n+.0,n+.03,z0+fr,zz)
    def lattice_side(s,e,d,n,z):
        """small shuttered window in a gable wall"""
        s.box('black',e,e+d*.012,n-.36,n+.36,z-.42,z+.42);[s.box('brown',e,e+d*.05,n+q-.03,n+q+.03,z-.45,z+.45) for q in(-.36,0,.36)];[s.box('brown',e,e+d*.05,n-.39,n+.39,z+q-.03,z+q+.03) for q in(-.42,0,.42)];s.box('kerb',e,e+d*.12,n-.48,n+.48,z-.55,z-.46)
    def shop(s,a,b,n,z,h,kind):
        r=s.rng
        if kind==0:                                                                         # folded red doors
            k=max(3,int((b-a)/.62));w=(b-a)/k
            for i in range(k):
                x=a+i*w;s.box('red',x+.01,x+w-.01,n+.10,n+.15,z,z+h);[s.box('red',x+.02,x+w-.02,n+.06,n+.11,z+h*q,z+h*q+.09) for q in(.02,.33,.62,.93)];[s.box('red',x+c,x+c+.07,n+.06,n+.11,z,z+h) for c in(.02,w-.09)]
        elif kind==1: s.lattice('brown',a,b,n+.08,z+.0,z+h,max(3,int((b-a)/.8)))
        else:                                                                               # open shop with depth, shelves and goods
            s.box('plaster2',a,b,n+3.6,n+3.7,z,z+h);s.box('plaster2',a,a+.05,n,n+3.6,z,z+h);s.box('plaster2',b-.05,b,n,n+3.6,z,z+h);s.box('brown',a,b,n,n+3.6,z+h-.05,z+h);s.box('pave',a,b,n,n+3.6,z-.05,z+.02)
            s.wares is not None and s.backs.append((a,b,n+3.55,z,s.sg,s.org))
            for q in range(4):
                zz=z+.35+.5*q;s.wares is None and s.box('brown',a+.1,b-.1,n+3.1,n+3.5,zz,zz+.03);x=a+.15
                while x<b-.3: w=r.uniform(.08,.3);g_=r.integers(0,8);h_=r.uniform(.1,.36);s.wares is None and s.box(f'goods{g_}',x,x+w,n+3.12,n+3.4,zz+.03,zz+.03+h_);x+=w+r.uniform(.01,.12)
            for q in range(2):
                x=a+r.uniform(.1,.5)+q*(b-a)*.5;w=(b-a)*.36;s.box('brown',x,x+w,n+.1-.5*q,n+.8-.5*q,z,z+.72);s.wares is not None and s.wares.append((x,w,n+.1-.5*q,z+.72,s.sg,s.org))
                for _ in range(16): u,v=r.uniform(x,x+w-.16),r.uniform(n+.12-.5*q,n+.62-.5*q);c=r.uniform(.07,.17);g_=r.integers(0,8);h_=r.uniform(.05,.22);s.wares is None and s.box(f'goods{g_}',u,u+c,v,v+c,z+.72,z+.72+h_)
            s.lamps.append((W2((a+b)/2,(n+1.4)*s.sg),s.org+z+h-.25))
    lamps=[];signs=[];endvar=False;wares=None;backs=None
    def house(s,s0,s1,n0,depth,fl,sg,kinds=None,skirt=True,org=None,ov=1.0,low=1.,shop=True):
        r=s.rng;s.sg=sg;s.org=float(gs((s0+s1)/2))+.15 if org is None else org;L=s1-s0;nb=max(1 if L<4.5 else 2,round(L/s.bay));bw=L/nb;h0=r.uniform(3.2,3.6)*low;h=r.uniform(2.65,2.95)*low;H=h0+h*(fl-1);n1=n0+depth;tim='red' if r.random()<.45 else 'brown';pl='plaster' if r.random()<.75 else 'plaster2'
        s.box('plaster',s0,s0+.24,n0+.05,n1,0,H);s.box('plaster',s1-.24,s1,n0+.05,n1,0,H);s.box('plaster',s0,s1,n1-.24,n1,0,H);hs=min(r.choice([.7,1.1,h0-.2,H*.62]),s.hsm);s.box('stone',s0-.03,s0+.27,n0,n1,-.6,hs);s.box('stone',s1-.27,s1+.03,n0,n1,-.6,hs);s.box('stone',s0-.03,s1+.03,n1-.27,n1+.03,-.6,hs)
        if s.ragged:
            q=np.random.default_rng(int(abs(s0*997+n0*131))+7)
            def crest_(a,b,put):
                x=a
                while x<b-.12:
                    w=min(q.uniform(.16,.62),b-x);e=.17*q.random()**1.6+.05*math.sin(x*1.3+a)
                    if e>.02: put(x+.01,x+w-.01,hs+e)
                    x+=w
            crest_(n0,n1,lambda a,b,t:s.box('stone',s0-.028,s0+.1,a,b,hs-.05,t));crest_(n0,n1,lambda a,b,t:s.box('stone',s1-.1,s1+.028,a,b,hs-.05,t));crest_(s0,s1,lambda a,b,t:s.box('stone',a,b,n1-.1,n1+.028,hs-.05,t))
        s.box('dark',s0,s1,n0+.3,n1-.3,h0-.1,h0);s.box('kerb',s0,s1,n0-.35,n0+.2,-.6,.02)
        for i in range(nb+1): x=s0+i*bw;w=.24 if 0<i<nb else .36;x=min(max(x,s0+w/2),s1-w/2);s.box('stone' if r.random()<.5 else 'brick',x-w/2,x+w/2,n0-.05,n0+.4,-.5,h0-.45)
        s.box('dark',s0,s1,n0-.02,n0+.3,h0-.5,h0-.05)
        for i in range(nb):
            a,b=s0+i*bw+.18,s0+(i+1)*bw-.18;k=r.choice([0,1,2],p=[.34,.2,.46] if shop else [.45,.55,0]);s.shop(a,b,n0+.12,.03,h0-.55,k)
            if not shop: continue
            if r.random()<.55: s.signs.append((s0+(i+.5)*bw,n0-.09,h0-.27,min(bw*.62,2.1),.46,sg,s.org,0))
            elif r.random()<.4: s.signs.append((a-.1,n0-.42,h0-1.35,.42,1.25,sg,s.org,1))
        if skirt:
            s.slope(s0-.1,s1+.1,n0-1.25,h0+.02,n0+.05,h0+.62);[s.box('brown',x-.04,x+.04,n0-1.2,n0,h0-.08,h0+.02) for x in np.arange(s0+.2,s1,.42)];[s.box('brown',s0+i*bw-.07,s0+i*bw+.07,n0-1.1,n0,h0-.32,h0-.1) for i in range(nb+1)]
        for f in range(1,fl):
            z=h0+h*(f-1);nn=n0+.05;s.box('brown',s0,s1,nn-.06,nn+.2,z,z+.2);s.box('brown',s0,s1,nn-.05,nn+.2,z+h-.24,z+h)
            for i in range(nb+1): x=min(max(s0+i*bw,s0+.1),s1-.1);s.box('brown',x-.09,x+.09,nn-.07,nn+.2,z,z+h)
            for i in range(nb):
                a,b=s0+i*bw+.09,s0+(i+1)*bw-.09;m=(b-a)*r.uniform(.12,.24);sill=z+r.uniform(.85,1.0);top=z+h-r.uniform(.38,.5);s.box(pl,a,a+m,nn+.02,nn+.2,z+.2,z+h-.24);s.box(pl,b-m,b,nn+.02,nn+.2,z+.2,z+h-.24);s.box(pl,a+m,b-m,nn+.02,nn+.2,z+.2,sill);s.box(pl,a+m,b-m,nn+.02,nn+.2,top,z+h-.24);s.lattice(tim,a+m,b-m,nn+.06,sill,top,r.choice([2,2,3,4]));s.box('black',a+m,b-m,nn+.5,nn+.52,sill,top)
        pit=math.tan(math.radians(r.uniform(*s.pitr)));mid=(n0+n1)/2;rz=H+(mid-n0)*pit;ez=H-ov*pit+.1
        s.slope(s0-.45,s1+.45,n0-ov,ez,mid,rz+.1,.10);s.slope(s0-.45,s1+.45,n1+ov,ez,mid,rz+.1,.10);s.ridge(s0-.45,s1+.45,mid,rz+.12);[s.box('brown',x-.035,x+.035,n0-ov+.05,n0+.1,ez-.12+.0,ez-.03) for x in np.arange(s0,s1,.36)]
        for e in(s0,s1-.02): s.tri('plaster',[[e,n0,H],[e,n1,H],[e,mid,rz],[e,mid,rz]]);s.tri('plaster',[[e+.02,mid,rz],[e+.02,mid,rz],[e+.02,n1,H],[e+.02,n0,H]])
        for e,d in((s0,-1),(s1,1)):                                                         # painted gable: grey band under the verge, white line, black-ink rosette panel
            for a,c in((n0,mid),(n1,mid)):
                for w0,w1,m,q in((0,.62,'gband',.012),(.62,.70,'lime',.016),(.70,.76,'gband',.014),(.76,.80,'lime',.013)):
                    P=[[e+d*q,a,H-w0],[e+d*q,c,rz-w0],[e+d*q,c,rz-w1],[e+d*q,a,H-w1]];s.tri(m,P if (d>0)==(c<a) else P[::-1])
            zc=H+(rz-H)*.30;[s.box('gband' if j%2 else 'lime',e,e+d*(.010+.003*j),mid-(.55-.1*j),mid+(.55-.1*j),zc-(.42-.09*j),zc+(.42-.09*j)) for j in range(4)] if depth>4.5 and r.random()<.7 else None
            if r.random()<.35: s.lattice_side(e,d,mid+r.uniform(-1,1)*depth*.2,H-1.5)
            if s0>14. and s.endvar:                                                              # from the air one looks at the end walls: they were lived in too
                q=np.random.default_rng(int(abs(s0)*97+(d>0)*7+n0*3+(sg>0)));z=H-r_(q,1.1,1.7)
                for u in ([-.24,.22] if q.random()<.45 else [q.uniform(-.25,.25)]):
                    if q.random()<.85: s.lattice_side(e,d,mid+u*depth,z)
                if fl>1 and q.random()<.5: s.lattice_side(e,d,mid+q.uniform(-.3,.3)*depth,1.75)
                if q.random()<.6: x=mid+q.uniform(-.42,.42)*depth;s.box('dark',e,e+d*.09,x-.045,x+.045,.2,H-.3)
        if r.random()<.6: s.ac.append((s0+r.uniform(.2,.8)*L,n0-.15,h0+.75+h*.0,sg,s.org))
        x=s0+.12 if r.random()<.5 else s1-.12;s.box('kerb',x-.05,x+.05,n0-.14,n0-.04,0.,H)
        s.tops.append((s0,s1,n0,n1,H,rz,sg,s.org));return H
    ac=[];tops=[]
    def weather(s,i,q,r):
        """no roof is one age: runs re-laid after a leak, a stripe under the valley, single replaced tiles, some courses slipped a hand's breadth"""
        P,X,Y=q;n=len(P);T=np.tile(np.array(s.age.get(i,(.45,.25)),'f4'),(n,1))
        if n<250 or not s.sagk_age: return T
        Xu=X/np.linalg.norm(X,axis=1,keepdims=True);Yu=Y/np.linalg.norm(Y,axis=1,keepdims=True);x0,y0=Xu.mean(0),Yu.mean(0);u,v=(P-P.mean(0))@x0,(P-P.mean(0))@y0;lu,lv=np.ptp(u),np.ptp(v)
        for _ in range(int(r.poisson(1.7))):
            a,b=r.uniform(u.min(),u.max()),r.uniform(v.min(),v.max());w,h=lu*r.uniform(.05,.30),lv*r.uniform(.15,1.1);e=.10*np.sin(v*5+a*7);k=(np.abs(u-a+e)<w/2)&(np.abs(v-b+.12*np.sin(u*3+b))<h/2);T[k,0]=np.clip(T[k,0]+r.choice([-1,1])*r.uniform(.22,.60),0,1);T[k,1]*=r.uniform(.1,.9);P[k]+=np.array([0,0,1.])*r.uniform(-.012,.022)
        k=r.random(n)<r.uniform(.004,.05);T[k,0]=np.clip(T[k,0]+r.uniform(-.5,.7,k.sum()),0,1)
        for _ in range(int(r.poisson(1.3))):                                                  # slipped run: tiles slid down one after another, crooked
            a=r.uniform(u.min(),u.max());b=r.uniform(v.min(),v.max());k=(np.abs(u-a)<r.uniform(.12,.5))&(v<b)&(v>b-r.uniform(.5,2.2));P[k]-=Yu[k]*r.uniform(.02,.12,(k.sum(),1));X[k]+=r.normal(0,.10,(k.sum(),3));P[k]+=r.normal(0,.012,(k.sum(),3))
        T[:,1]=np.clip(T[:,1]+.45*np.clip((-(v-v.min())/max(lv,.1)+.5),0,.5)+.25*np.sin(u*1.3+i)*np.sin(v*1.1+2*i),0,1.3);return T
    sagk_age=False
    patch=False                                                                              # roofs nobody comes near: laid in patches of thirty tiles instead of one by one
    tk=1.
    def flush2(s):
        for m,(q,uv,_) in s.B.items(): v=np.concatenate(q);u=np.concatenate(uv);mesh('k2_'+m,v,np.arange(len(v)).reshape(-1,4),s.M[m],uv=u.reshape(-1,4,2))
    def flush(s):
        for m,(q,uv,_) in s.B.items():
            v=np.concatenate(q);u=np.concatenate(uv);mt=s.M.get(m)
            if mt is None: k=int(m[5:]);c=[(.45,.10,.07),(.55,.42,.15),(.12,.22,.32),(.60,.57,.50),(.18,.10,.06),(.22,.30,.14),(.05,.05,.06),(.50,.28,.12)][k];mt=m_plain_(m,c)
            mesh('k_'+m,v,np.arange(len(v)).reshape(-1,4),mt,uv=u.reshape(-1,4,2))
        s.B={};P,X,Y=[np.concatenate(q) for q in zip(*s.tiles)];print('tiles',len(P));r=np.random.default_rng(77);T=np.concatenate([s.weather(i,q,r) for i,q in enumerate(s.tiles)]);pp=getattr(s,'pset',set());w=np.repeat([i in pp for i in range(len(s.tiles))],[len(q[0]) for q in s.tiles])
        if not pp: tile_instances(P,X,Y,uv=T,k=s.tk);return
        tile_instances(P[~w],X[~w],Y[~w],uv=T[~w]);c=r.integers(0,4,len(P))
        for j,o in enumerate(patches()): k=w&(c==j);tile_instances(P[k],X[k],Y[k],name=f'tilep{j}',proto=o,uv=T[k])
def m_plain_(name,col,rough=.75): g=NT(name);return g.done(g('BsdfPrincipled',Base_Color=col,Roughness=rough))
def patches():
    """four pieces of tiled roof, five courses wide and six long, no tile quite where its neighbour is"""
    O=[];r=np.random.default_rng(9);m=m_tile(True);a=np.linspace(0,np.pi,5);b=np.linspace(-1,1,4)
    for j in range(4):
        V,F=[],[];n=0
        for x in range(5):
            for y in range(6):
                if r.random()<.012: continue
                c=np.array([(x-2)*.235+r.normal(0,.008),(y-2.5)*.165+r.normal(0,.010),r.normal(0,.004)+.012]);t=r.normal(0,.035);sl=r.normal(0,.03)
                if r.random()<.02: c[1]-=r.uniform(.03,.10);t+=r.normal(0,.10)
                def sheet(X,Z,y0,y1,k0,k1):
                    nonlocal n
                    p=np.concatenate([np.stack([X*k,np.full(len(X),q),Z+q*sl],1) for q,k in((y0,k0),(y1,k1))]);p[:,:2]=p[:,:2]@np.array([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]]);V.append(p+c);l=len(X);i=np.arange(l-1);F.append(n+np.stack([i,i+1,l+i+1,l+i],1));n+=2*l
                sheet(-np.cos(a)*.066,np.sin(a)*.066,-.105,.105,1.06,.92);sheet(.118+b*.085,-.008+.026*b*b,-.10,.10,1.,1.)
                p=np.concatenate([np.stack([-np.cos(a)*q,np.full(5,-.105),np.sin(a)*q],1) for q in(.070,.050)]);p[:,:2]=p[:,:2]@np.array([[math.cos(t),math.sin(t)],[-math.sin(t),math.cos(t)]]);V.append(p+c);i=np.arange(4);F.append(n+np.stack([i,i+1,6+i,5+i],1));n+=10
        O.append(mesh(f'tpatch{j}',np.concatenate(V),np.concatenate(F),m,smooth=True))
    return O
def tile_proto():
    V,F=[],[];a=np.linspace(0,np.pi,7)
    def sheet(x,z,y0,y1,k0,k1):
        n=len(V);m=len(x)
        for y,k in((y0,k0),(y1,k1)): V.extend([(xx*k,y,zz) for xx,zz in zip(x,z)])
        F.extend([(n+i,n+i+1,n+m+i+1,n+m+i) for i in range(m-1)])
    sheet(-np.cos(a)*.066+.0,np.sin(a)*.066+.012,-.105,.105,1.06,.92);sheet(-np.cos(a)*.052,np.sin(a)*.052+.012,-.104,.10,1.,.9)
    n=len(V);V.extend([(-np.cos(t)*.066*1.06,-.105,np.sin(t)*.066+.012) for t in a]+[(-np.cos(t)*.05,-.105,np.sin(t)*.05+.012) for t in a]);F.extend([(n+i,n+i+1,n+8+i,n+7+i) for i in range(6)])
    b=np.linspace(-1,1,6);sheet(.118+b*.085,.004+.026*b*b,-.10,.10,1.,1.);return mesh('tile1',V,F,m_tile(),smooth=True)
def tile_instances(P,X,Y,name='tiles',proto=None,uv=None,k=1.):
    X=X/np.linalg.norm(X,axis=1,keepdims=True);Y=Y/np.linalg.norm(Y,axis=1,keepdims=True);h=.5*k;v=np.stack([P-X*h-Y*h,P+X*h-Y*h,P+X*h+Y*h,P-X*h+Y*h],1).reshape(-1,3);o=mesh(name,v,np.arange(len(v)).reshape(-1,4),uv=np.repeat((np.full((len(P),2),(.45,.25)) if uv is None else uv)[:,None],4,1));o.instance_type='FACES';o.use_instance_faces_scale=True;o.instance_faces_scale=1.;o.show_instancer_for_render=False;p=proto or tile_proto();p.parent=o;p.location=(0,0,0);p.matrix_parent_inverse.identity();return o

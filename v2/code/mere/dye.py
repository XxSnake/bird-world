"""dye.py - Zhoucheng, late afternoon: the bird has settled close to the wet cloths. One length is in focus with the sun behind it; others drift past the lens as soft blue shade; somebody walks by behind and leaves a shadow"""
from yard import *
from yard import m_dyed as _old
def m_cotton():
    """as m_dyed, plus what hands leave in it: turned hems with a running stitch, tight selvedges, the grid of creases from lying folded"""
    g=NT('cotton');M=g.math;uv=g('TexCoord').outputs['UV'];ai=bpy.data.images.load(atlas2());p0=g.scale(uv,(NP*1.25,4.2,1));s0=g('SeparateXYZ',Vector=uv).outputs
    wick=lambda k:g('TexImage',_set={'image':ai,'interpolation':'Cubic'},Vector=g('CombineXYZ',X=M('ADD',s0[0],M('MULTIPLY',M('SUBTRACT',g.noise(p0,190.+k*37,2,.65),.5),.0125/(NP*1.25))),Y=M('ADD',s0[1],M('MULTIPLY',M('SUBTRACT',g.noise(p0,170.+k*29,2,.65),.5),.0150/4.2)))).outputs[0];im=g.mix(.5,wick(0),wick(1));wt=g('SeparateColor',i0=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]).outputs[0]
    ed=g('SeparateColor',i0=g('VertexColor',_set={'layer_name':'edge'}).outputs[0]).outputs;dE,dS,rn=ed[0],ed[1],ed[2];p=g.scale(uv,(NP*1.25,4.2,1));big=g.noise(p,2.3,4,.55);s=g('SeparateXYZ',Vector=uv);u,v=M('MULTIPLY',s.outputs[0],NP*1.25),M('MULTIPLY',s.outputs[1],4.2)
    lt=lambda x,y:M('LESS_THAN',x,y);rib=lambda x,c,w:g.ramp(M('ABSOLUTE',M('SUBTRACT',x,c)),w,0.)
    yu=g.noise(g.scale(uv,(NP*1.25*1100,4.2*26,1)),1.,2,.5);yv=g.noise(g.scale(uv,(NP*1.25*22,4.2*1000,1)),1.,2,.5);sl=M('MULTIPLY',M('ADD',yu,yv),.5)                       # uneven hand-spun yarn, both ways
    th=M('MULTIPLY',M('SINE',M('MULTIPLY',u,2*math.pi/.00125)),M('SINE',M('MULTIPLY',v,2*math.pi/.00140)))
    st1=g.noise(g.scale(uv,(NP*1.25*330,4.2*11,1)),1.,2,.6);st2=g.noise(g.scale(uv,(NP*1.25*9,4.2*300,1)),1.,2,.6);im=g.mix(1.,im,g.mix(g.ramp(st1,.32,.68),(.86,.875,.89),(1.09,1.08,1.07)),'MULTIPLY');im=g.mix(1.,im,g.mix(g.ramp(st2,.32,.68),(.84,.855,.87),(1.10,1.09,1.08)),'MULTIPLY')       # thick and thin yarns, visible also where the cloth lies double or in shade
    mot=g.noise(p,17.,3,.62);im=g.mix(1.,im,g.mix(g.ramp(mot,.30,.70),(.82,.845,.875),(1.13,1.11,1.08)),'MULTIPLY');im=g.mix(1.,im,g.mix(g.ramp(sl,.30,.70),(.90,.91,.92),(1.08,1.075,1.07)),'MULTIPLY');im=g.mix(1.,im,g.mix(g.ramp(th,-1.,1.),(.98,.98,.98),(1.02,1.02,1.02)),'MULTIPLY');im=g.mix(1.,im,g.mix(g.ramp(big,.28,.72),(.74,.78,.84),(1.24,1.18,1.12)),'MULTIPLY');im=g.mix(M('MULTIPLY',wt,.62),im,g.mix(1.,im,(.40,.44,.50),'MULTIPLY'))
    wa=M('MULTIPLY',M('SUBTRACT',g.noise(p,3.1,4),.5),.02);fv=M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('ADD',M('DIVIDE',M('ADD',v,wa),.36),rn)),.5));fv=M('MULTIPLY',fv,.36);fu=M('ABSOLUTE',M('SUBTRACT',M('ADD',M('FRACT',s.outputs[0]) if 0 else M('FRACT',M('MULTIPLY',s.outputs[0],NP)),M('MULTIPLY',wa,.6)),.5));fu=M('MULTIPLY',fu,1.25);cre=M('MULTIPLY',M('MAXIMUM',g.ramp(fv,.017,0.),g.ramp(fu,.017,0.)),g.ramp(g.noise(p,5.,4,.6),.30,.62))
    hem=lt(dE,.013);sel=g.ramp(dS,.007,.004);run=M('MULTIPLY',rib(M('ADD',dE,M('MULTIPLY',M('SUBTRACT',g.noise(p,38.,3),.5),.006)),.0125,.0010),M('GREATER_THAN',M('SINE',M('ADD',M('MULTIPLY',u,2*math.pi/.0078),M('MULTIPLY',g.noise(p,60.,3),9.))),.15));im=g.mix(M('MULTIPLY',run,.38),im,(.48,.53,.56));im=g.mix(M('MULTIPLY',sel,.35),im,(.22,.30,.42))
    ci=bpy.data.images.load(crumple(),check_existing=True);ci.colorspace_settings.name='Non-Color';ck=g('SeparateColor',i0=g('TexImage',_set={'image':ci,'interpolation':'Cubic','extension':'MIRROR'},Vector=g.scale(uv,(NP*1.25/1.4,4.2/1.4,1))).outputs[0]).outputs[0]
    puck=M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',u,2*math.pi/.021),M('MULTIPLY',g.noise(p,40.,2),5.))),M('ADD',g.ramp(dE,.05,.012),M('MULTIPLY',0. if 0 else g.ramp(dS,.03,.004),.0)));psel=M('MULTIPLY',M('SINE',M('ADD',M('MULTIPLY',v,2*math.pi/.034),M('MULTIPLY',g.noise(p,30.,2),5.))),g.ramp(dS,.04,.004))
    h=M('ADD',M('ADD',M('MULTIPLY',th,.00035),M('MULTIPLY',g.noise(p,14.,6,.66),.011)),M('ADD',M('MULTIPLY',ck,.060),M('ADD',M('MULTIPLY',cre,.0011),M('MULTIPLY',M('ADD',puck,psel)  ,.0030))));bn=g.bump(h,1.,1.)
    b=g('BsdfPrincipled',Base_Color=im,Roughness=M('SUBTRACT',.92,M('MULTIPLY',wt,.34)),Normal=bn);b.inputs['Sheen Weight'].default_value=.12;b.inputs['Specular IOR Level'].default_value=.30
    tc=g('HueSaturation',Hue=.488,Saturation=.94,Value=1.45,Fac=1.,Color=im).outputs[0];tc=g.mix(hem,tc,g.mix(1.,tc,(.46,.50,.56),'MULTIPLY'));tc=g.mix(M('MULTIPLY',sel,.6),tc,g.mix(1.,tc,(.60,.64,.68),'MULTIPLY'));t=g('BsdfTranslucent',Color=tc,Normal=bn);m=g('MixShader');m.inputs[0].default_value=.50;g.put(m.inputs[1],b);g.put(m.inputs[2],t);z=g('MixShader');g.put(z.inputs[0],M('MULTIPLY',g('LightPath').outputs['Is Shadow Ray'],M('ADD',.07,M('MULTIPLY',M('MULTIPLY',g.ramp(st1,.35,.65),g.ramp(st2,.35,.65)),.26))));g.put(z.inputs[1],m);g.put(z.inputs[2],g('BsdfTransparent',Color=(.62,.80,1.)));return g.done(z)      # sunlight that slips between the threads: a second layer behind the first is not black
def oldwall(g,c,sz,P):
    """a yard wall the family has looked after for forty years: lime over cement over mud, hair cracks that run and stop, a trowelled repair here and there, rain under the coping, splashes of dye at the foot"""
    M=g.math;mul=lambda c,k,t:g.mix(k,c,g.mix(1.,c,t,'MULTIPLY'));uv=g('TexCoord').outputs['UV'];s=g('SeparateXYZ',Vector=P).outputs;big=g.noise(P,.55,5,.62)
    c=mul(c,g.ramp(big,.34,.66),(1.32,1.25,1.14));peel=g.ramp(g.noise(P,.95,8,.74),.545,.560);c=g.mix(peel,c,g.mix(g.noise(P,6.,5,.6),(.185,.165,.145),(.335,.315,.285)));rim=M('MULTIPLY',g.ramp(g.noise(P,.95,8,.74),.530,.545),M('SUBTRACT',1.,peel));c=mul(c,rim,(.62,.60,.57))
    ad=g.ramp(g.noise(P,.42,7,.75),.640,.650);c=g.mix(ad,c,g.mix(g.noise(P,11.,4),(.16,.110,.070),(.27,.195,.125)))
    wv=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=P,i1=g.scale(g('TexNoise',Vector=P,Scale=1.9,Detail=5.,Roughness=.65).outputs[1],(.42,.42,.42)));cr=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=g.scale(wv,(.85,.85,.62)),Scale=1.).outputs[0];ck=M('MULTIPLY',g.ramp(cr,.0078,.0022),g.ramp(g.noise(P,.8,4,.6),.455,.545));cr2=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=wv,Scale=4.6).outputs[0];ck2=M('MULTIPLY',g.ramp(cr2,.012,.003),g.ramp(g.noise(P,1.3,4,.6),.56,.64));c=mul(c,M('MAXIMUM',ck,M('MULTIPLY',ck2,.7)),(.20,.19,.18))
    run=g.ramp(g.noise(g.scale(uv,(3.4,.16,1)),1.,7,.70),.46,.66);c=mul(c,M('MULTIPLY',run,g.ramp(sz.outputs[1],.6,2.9)),(.46,.46,.44));fine=g.ramp(g.noise(g.scale(uv,(26.,.4,1)),1.,3,.6),.52,.70);c=mul(c,M('MULTIPLY',M('MULTIPLY',fine,.55),g.ramp(sz.outputs[1],.2,2.6)),(.55,.55,.54))
    c=mul(c,g.ramp(M('ADD',sz.outputs[1],M('MULTIPLY',g.noise(P,1.9,5,.66),-2.2)),.75,-.45),(.50,.51,.45));bl=M('MULTIPLY',g.ramp(g.noise(P,3.1,6,.70),.60,.63),g.ramp(sz.outputs[1],1.5,.5));return mul(c,M('MULTIPLY',bl,.7),(.34,.44,.66))
def edges(C):
    """distance to the cut ends and to the selvedges, for the shader"""
    E=[]
    for q in C.q:
        nu,nv,W,L,*_=np.load(q['key'][:-4]+'_i.npy');nu,nv=int(nu),int(nv);J,I=np.meshgrid(np.arange(nv),np.arange(nu),indexing='ij');dv,du=L/(nv-1),W/(nu-1);E.append(np.stack([np.minimum(J,nv-1-J)*dv,np.minimum(I,nu-1-I)*du,np.full(J.shape,(q['seed']*.37)%1),np.ones(J.shape)],-1).reshape(-1,4))
    a=C.o.data.attributes.new('edge','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate(E).astype('f4').ravel())
    m=m_cotton();C.o.data.materials.clear();C.o.data.materials.append(m)
def m_cane():
    """bamboo that has hung outdoors for years: every joint a dark line with a pale waxy band under it, every length its own tone, mildew on top, silver where the cloth has rubbed it"""
    g=NT('cane');M=g.math;p=g('NewGeometry').outputs['Position'];s=g('SeparateColor',i0=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]).outputs;n=g.noise(p,3.,5,.6);k=g.noise(p,24.,5,.66);al=g.noise(g.scale(p,(60.,9.,60.)),1.,4,.6);N=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs
    c=g.mix(n,(.20,.165,.098),(.345,.285,.172));c=g.mix(1.,c,g.mix(s[1],(.66,.66,.68),(1.22,1.17,1.06)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(al,.34,.66),(.78,.77,.75),(1.12,1.11,1.09)),'MULTIPLY');c=g.mix(M('MULTIPLY',g.ramp(k,.56,.64),.72),c,(.070,.062,.048));c=g.mix(M('MULTIPLY',g.ramp(M('ADD',N[2],M('MULTIPLY',k,.5)),.55,1.1),.5),c,(.10,.095,.078));c=g.mix(M('MULTIPLY',s[2],.55),c,(.42,.395,.33));c=g.mix(M('MULTIPLY',s[0],.88),c,(.045,.034,.022))
    b=g('BsdfPrincipled',Base_Color=c,Roughness=g.mix(k,.42,.68) if 0 else .52,Normal=g.bump(M('ADD',M('MULTIPLY',k,.0012),M('MULTIPLY',al,.0012)),1.,.8));b.inputs['Specular IOR Level'].default_value=.4;return g.done(b)
def traces(K,S0,N0,gz_,rail):
    """what people leave behind where they work every day: a wire hanger, pegs, a strip of cloth knotted round the pole; on the wall a rain pipe, a cable somebody has clipped up, a switch box"""
    r=np.random.default_rng(12);s,z,ya,sg=rail[-1];ez=np.array([0,0,1.]);EX3=np.r_[EX,0.];EN3=np.r_[EN,0.];at=lambda y:np.r_[W2(s,N0+y)+EX*y*math.tan(ya),gz_+z-sg*math.sin(math.pi*(y+7.4)/14.8)]
    def wire(name,L,m):
        V,F=[],[];n=0
        for P,q in L: v,f=tube(np.asarray(P),np.full(len(P),q) if np.isscalar(q) else q,8);V.append(v);F.append(f+n);n+=len(v)
        return mesh(name,np.concatenate(V),np.concatenate(F),m,smooth=True)
    def plain(n,c,ro=.6,me=0.,bump=.0):
        g=NT(n);P=g('NewGeometry').outputs['Position'];k=g.noise(P,45.,5,.66);b=g('BsdfPrincipled',Base_Color=g.mix(k,tuple(.72*x for x in c),tuple(1.22*x for x in c)),Roughness=ro,Metallic=me,Normal=g.bump(k,bump));return g.done(b)
    def bez(P,n=40): from scipy.interpolate import CubicSpline as Q;P=np.asarray(P,float);t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];return Q(t,P)(np.linspace(0,t[-1],n))
    c=at(-1.34);d=EN3*.94+EX3*.34;h=[c-ez*.055-d*.03,c-d*.041+ez*.01,c+ez*.043,c+d*.040+ez*.012,c+d*.028-ez*.035,c-ez*.075,c-ez*.115]
    wire('hanger',[(bez(h),.0016),(bez([c-ez*.113,c-ez*.145+d*.07,c-ez*.215+d*.20,c-ez*.228+d*.215,c-ez*.240+d*.19,c-ez*.243,c-ez*.240-d*.19,c-ez*.228-d*.215,c-ez*.215-d*.20,c-ez*.145-d*.07,c-ez*.113],120),.0016)],plain('hwire',(.30,.33,.36),.38,.85))
    P=[]
    for y,a in((-2.08,.2),(-1.98,-.3),(-.42,.15),(.18,-.1)):
        c=at(y);e=EX3*math.cos(a)+EN3*math.sin(a);f_=np.cross(ez,e)
        for q in(-1,1): P.append((c+e*(.0085*q)+ez*.018,e*q,f_))
    V,F=[],[];bx=np.array([(x,y_,z_) for x in(0,1) for y_ in(-.5,.5) for z_ in(0,1)],float);fx=np.array([(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    for c,e,f_ in P: w=c+e*(bx[:,:1]*.0075)+f_*(bx[:,1:2]*.0105)+ez*(bx[:,2:]*.062-.040)+e*((bx[:,2:]-.45)*.016);F.append(fx+8*len(V));V.append(w)
    mesh('pegs',np.concatenate(V),np.concatenate(F),plain('pegwood',(.36,.27,.16),.7))
    V,F,n=[],[],0                                                                            # strips torn from a spoilt length, knotted round the pole
    for y,w_,L in((-.86,.030,(.23,.16)),(-2.66,.024,(.12,.20))):
        c=at(y);a=np.linspace(0,2*math.pi*1.9,60);R_=.038+.0035*np.sin(a*2.3)+.0022*a/6.28;O=[(c+EX3*np.cos(a)[:,None]*R_[:,None]+ez*np.sin(a)[:,None]*R_[:,None]+EN3*((a-6)*.0035)[:,None],np.tile(EN3,(60,1)),w_)]
        for j,l in enumerate(L): t=np.linspace(0,1,36);q=c-ez*.036+EX3*.030+EN3*(.02*j-.01)+np.stack([np.zeros(36)]*3,1)+EN3[None]*((j-.5)*.11*t**1.4+.012*np.sin(7*t+j))[:,None]+EX3[None]*(.02*np.sin(4*t+j)+.01)[:,None]-ez[None]*(l*t)[:,None];tw=.7*np.sin(5*t+2*j)+j;O.append((q,EN3[None]*np.cos(tw)[:,None]+EX3[None]*np.sin(tw)[:,None],w_*(1-.35*t)))
        for q,si,ww in O:
            ww=np.broadcast_to(ww,len(q))[:,None];m=6;u=np.linspace(-.5,.5,m);nr=np.cross(np.gradient(q,axis=0),si);nr/=np.linalg.norm(nr,axis=1,keepdims=True).clip(1e-9);v=(q[:,None]+si[:,None]*ww[:,None]*u[None,:,None]+nr[:,None]*(.18*ww[:,None]*np.cos(u*7+np.arange(len(q))[:,None]*.16)[...,None])).reshape(-1,3);i=n+np.arange(len(v)).reshape(-1,m);V.append(v);F.append(np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4));n+=len(v)
    g=NT('strip');P_=g('NewGeometry').outputs['Position'];k=g.noise(P_,26.,5,.62);co=g.mix(g.ramp(k,.50,.60),(.022,.048,.155),(.34,.42,.55));b=g('BsdfPrincipled',Base_Color=co,Roughness=.93,Normal=g.bump(g.noise(P_,900.,2),.0006));tl=g('BsdfTranslucent',Color=co);mx=g('MixShader');mx.inputs[0].default_value=.3;g.put(mx.inputs[1],b);g.put(mx.inputs[2],tl);mesh('strips',np.concatenate(V),np.concatenate(F),g.done(mx),smooth=True)
    sw=S0-15.2;Q=lambda y,zz,o=0.:np.r_[W2(sw+o,N0+y),gz_+zz]                                  # the wall faces the yard
    y=np.linspace(.35,2.98,60);px=.95;pp=[np.array([Q(px+.004*math.sin(3*q),q,.052) for q in y])];wire('pipe',[(pp[0],np.interp(y%1.31,[0,.02,.10,.12,1.31],[.0385,.043,.043,.0385,.0385]))]+[(np.array([Q(px+.050*math.cos(a),zz,.052+.050*math.sin(a)) for a in np.linspace(-.2,math.pi+.2,14)]),.0055) for zz in(.9,2.05,2.78)],plain('pvc',(.40,.41,.39),.45))
    K.M['swbox']=plain('swbox',(.33,.34,.33),.5);K.box('swbox',sw,sw+.085,N0-1.43,N0-1.17,2.02,2.36)
    L=[];y=np.linspace(-7.5,7.5,240);cl=np.linspace(-7.5,7.5,16)+r.normal(0,.10,16);cl[0]=-7.5;cl.sort();zc=np.interp(y,cl,2.79+r.normal(0,.018,16));u=np.abs(y[:,None]-cl[None]).min(1);L.append((np.array([Q(a,b_-.055*(1-np.exp(-(c_/.16)**2))*(1+.5*math.sin(a*2)),.012+.006*math.sin(a*9)) for a,b_,c_ in zip(y,zc,u)]),.0052))
    L.append((bez([Q(-1.22,2.77,.012),Q(-1.25,2.66,.02),Q(-1.285,2.52,.014),Q(-1.29,2.40,.03),Q(-1.30,2.35,.04)],40),.0050));L.append((bez([Q(-1.33,2.03,.04),Q(-1.35,1.9,.016),Q(-1.37,1.3,.012),Q(-1.36,.5,.012)],50),.0045));wire('cables',L,plain('cab',(.030,.030,.032),.45))
    L=[(np.array([Q(a+.016*math.cos(q),2.79+.016*math.sin(q)-.004,.006+.010*max(0,math.sin(q))) for q in np.linspace(0,math.pi,8)]),.0028) for a in cl];wire('clips',L,plain('clip',(.50,.50,.48),.5))
def dye_shot():
    import film as f
    from people import line,dress
    E_=lambda k,d:float(os.environ.get(k,d));sky('qwantani_late_afternoon_puresky',E_('LA',229));print('sun',SUN);BN=int(E_('BENCH',0));BN or f.basin();S0,N0=560.,95.;c0=W2(S0,N0);BN or buildings(*c0,2600,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<27);BN or trees(*c0,1500,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<24);K=Kit();K.lan=[];gz_=float(gs(S0))
    BN or K.house(S0-13,S0+13,N0+8.5,7.5,2,1,skirt=True);K.sg=1;K.org=gz_
    K.M['yardw']=scan('k_yardw','plastered_wall_02',2.7,notile=True,wet=.55,tint=(1.02,1.0,.96),sat=.5,val=.80,bump=1.5,extra=oldwall);K.box('yardw',S0-15.6,S0-15.2,N0-12,N0+8,-.5,3.1);K.box('stone',S0-15.7,S0-15.1,N0-12.1,N0+8.1,-.6,.8);K.box('kerb',S0-15.75,S0-15.05,N0-12.2,N0+8.2,3.1,3.3)
    for q in(-1,1): patch(K,(S0-15.4+q*.8,N0-12.4,3.3),(S0-15.4+q*.8,N0+8.4,3.3),(S0-15.4,N0+8.4,3.72),(S0-15.4,N0-12.4,3.72),.06,.03)
    K.ridge(S0-15.5,S0-15.3,N0,3.7);K.M['yard']=scan('k_yard','grey_stone_path',2.3,notile=True,wet=.5,sat=.6,val=.72,bump=1.6);K.box('yard',S0-17,S0+17,N0-13,N0+9,-.3,.12);r=np.random.default_rng(5);rows=[];rail=[]
    def hang(s,z,L,ya=0.):
        rail.append((s,z,ya,.06+.05*r.random()))
        for x0,x1,hf,hb,pat,wet,gu,sd in L: w=x1-x0;x=(x0+x1)/2;rows.append(dict(xy=W2(s,N0+x)+EX*x*math.tan(ya),a=AX+np.pi/2-ya,z=gz_+z+.036-rail[-1][3]*math.sin(np.pi*(x+7)/14),w=round(w,3),hf=hf,hb=hb,seed=sd,pat=pat,wet=wet,gust=gu,curl=1. if sd>=600 else 0.,**({} if sd<600 else dict(full=1.05+.013*(sd%10) if sd<700 else 1.16+.022*(sd%10) if sd<800 else 1.22+.03*(sd%10)))))
    hang(S0+1.05,2.75,[(-1.75,-.62,2.05,.5,5,.3,.55,641),(1.05,2.2,1.75,.6,6,0.,.6,642)],.03)
    hang(S0-1.9,2.95,[(-3.15,-1.95,2.1,.5,3,.35,.8,754),(-.10,1.12,1.86,.34,13,0.,1.25,807),(1.30,2.35,2.2,.45,7,.35,.85,757)],-.02)
    hang(S0-3.5,2.95,[(-2.05,-.78,1.74,.42,1,0.,1.1,804)],.05)
    hang(S0-5.6,3.05,[(-4.9,-3.7,2.2,.6,8,0.,.7,621),(2.6,3.8,2.3,.6,12,.3,.8,622),(3.9,5.,1.7,.6,10,0.,.7,623)],.04)
    hang(S0-9.2,3.0,[(.75,1.95,2.1,1.7,14,0.,1.8,531),(2.35,3.5,2.3,1.2,1,0.,1.9,532),(-4.6,-3.6,1.7,1.3,0,0.,1.6,533)],-.03)
    if not BN: bake(rows,int(E_('CF',262)));C=Hung(rows);edges(C);DR=Drips(C,gz_+.125,n=160);FR=Fray(C,step=.0032)
    V,F,CC=[],[],[];nv=0
    EX3=np.r_[EX,0.]
    def rod(P,r_,c=None):
        nonlocal nv;v,q=tube(P,r_,20 if c is not None else 12);V.append(v);F.append(q+nv);nv+=len(v);CC.append(np.repeat(c,20,0) if c is not None else np.tile([0.,.5,0.],(len(v),1)))
    for s,z,ya,sg_ in rail:
        ny=560;y=np.linspace(-7.4,7.4,ny);nd=np.cumsum(r.uniform(.21,.37,60))-7.5;dn_=np.abs(y[:,None]-nd[None]).min(1);wv=np.convolve(np.cumsum(r.normal(0,1,ny+40)),np.ones(41)/41,'valid');wv-=np.interp(y,[y[0],y[-1]],[wv[0],wv[-1]]);wv*=.030/np.abs(wv).max();rr_=np.linspace(.037,.025,ny)*(1+.26*np.exp(-(dn_/.011)**2)-.05*np.exp(-((dn_-.04)/.03)**2)+.05*np.sin(y*2.1+s));ix=np.searchsorted(nd,y);cc_=np.stack([np.exp(-(dn_/.0075)**2),np.random.default_rng(int(s*10)).random(99)[ix],np.exp(-(np.abs(y-nd[np.clip(ix-1,0,59)]-.022)/.016)**2)],1)
        P=np.array([np.r_[W2(s,N0+q)+EX*q*math.tan(ya),gz_+z-sg_*math.sin(np.pi*(q+7.4)/14.8)] for q in y]);P[:,2]+=wv;rod(P,rr_,cc_)                                      # bamboo as it grows: swollen joints, not quite straight
        for q in nd[(nd>-3.5)&(nd<4.)]:
            if r.random()<.45: c=P[np.argmin(abs(y-q))];e_=np.r_[(EN*r.choice([-1,1])*.6+EX*r.normal(0,.5)),r.uniform(-.9,.9)];rod(c+e_/np.linalg.norm(e_)*np.linspace(.02,r.uniform(.045,.11),5)[:,None],np.linspace(.008,.004,5))      # stubs of lopped twigs
        for q in r.uniform(-2.6,3.2,5):                                                       # ends of the cords that tie the lengths up
            c=P[np.argmin(abs(y-q))];L_=r.uniform(.07,.30);t_=np.linspace(0,1,14);a_=t_*r.uniform(5,9);R_=.045*(1-t_)**.5;rod(c+EX3*(R_*np.cos(a_))[:,None]+np.stack([0*t_+r.normal(0,.03)*t_,0*t_,R_*np.sin(a_)-L_*t_**1.5],1)+np.r_[EN,0]*(.02*np.sin(t_*7+q))[:,None],.0026*(1+.9*np.exp(-((t_-.86)/.05)**2)))
        for q in(-5.2,4.6): c=np.r_[W2(s,N0+q)+EX*q*math.tan(ya),0];b=np.r_[c[:2]+r.normal(0,.12,2),gz_];rod(np.linspace(b,np.r_[c[:2],gz_+z+.22],16)+r.normal(0,.004,(16,3)),np.linspace(.052,.036,16)*(1+.10*(np.arange(16)%3==0)))
    G_=np.concatenate(F);mesh('poles',np.concatenate(V),G_,m_cane(),col=np.concatenate(CC)[G_],smooth=True);traces(K,S0,N0,gz_,rail)
    st=np.array([(S0-16,N0-12.5),(S0+16,N0-12.5),(S0+16,N0+8.5),(S0-16,N0+8.5)]);mesh('stains',np.c_[W2(st[:,0],st[:,1]),np.full(4,gz_+.1245)],[(0,1,2,3)],m_stain(),uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
    # ginkgos in the yard: one thin crown stands in the sun's way and breaks the light, the others glow behind
    p=plants([f'gn{i}{e}' for i in range(5) for e in('','_lv')]);u_=np.array([math.sin(math.radians(SUN['az'])),math.cos(math.radians(SUN['az']))]);h0=W2(S0-1.9,N0+.2);T=[(3,h0+u_*E_('TD',10.5)+EN*1.75,.95,1.1),(0,W2(S0-19.,N0+3.4),.95,.4),(1,W2(S0-18.2,N0-1.4),.9,4.),(1,W2(S0-17.4,N0-7.4),.86,5.)]
    import wood;p['gn3'].data=wood.rough(p['gn3'].data);TR=[]
    for i,(k,q,s_,a_) in enumerate(T):
        for e in('','_lv'): c_=bpy.data.objects.new(f'yc{i}{e}',p[f'gn{k}{e}'].data);bpy.context.scene.collection.objects.link(c_);x_=instances(c_,np.array([[*q,gz_+.05]]),np.array([a_]),np.array([s_]),f'yt{i}{e}',.02,np.random.default_rng(i));TR.append((x_,np.array([*q,gz_+.05]),i))
    for o in p.values(): o.hide_render=True
    q=np.array([W2(S0-21.,N0+1.6),W2(S0-23.,N0-.8),W2(S0-19.5,N0-5.2),W2(S0-24.,N0+5.)]);BN or plant(q[:,0],q[:,1],np.array([6.8,7.5,5.6,8.5]),dict(ever0=.4,rust0=.3,ever2=.3),4,'yardback')
    if E_('SPUR',1): import ascent;ascent.spurs([f'gn{i}_lv' for i in range(5)],size=.66)       # the crowns are seen from inside later on: fans two to a shoot, at their real size
    flu=Flutter([f'gn{i}_lv' for i in range(5)])
    for nm,pp in(('wicker_basket_01',[(S0-4.4,N0-1.2),(S0-9.,N0+1.2)]),('chinese_stool',[(S0-7.4,N0-1.8)]),('potted_plant_04',[(S0-14.2,N0-1.),(S0-14.3,N0+1.6),(S0-13.9,N0-4.4)]),('potted_plant_02',[(S0-14.4,N0+.4)])): o=ph_model(nm)[0];q=np.array(pp);instances(o,np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.12)],np.arange(len(q))*2.1,np.ones(len(q)),'pr_'+nm)
    A=W2(S0-5.0,N0-3.1);P=[] if BN else [dress(Person('Female_Adult_09','f_walk_stroll_02',13,path=line(A,W2(S0-5.1,N0+3.6),.04,8),h=1.62,bai='young',speed=.85),26),dress(Person('Female_Adult_14','f_gestic_talk_relaxed_01',5,at=W2(S0-12.9,N0-1.2),yaw=AX+.9,h=1.5,bai='old',grey=.6,stoop=.22),21)]
    for q in P: q.acc=[x for x in q.acc if x[0]!='basket'] if getattr(q,'acc',None) else []
    b_=oglb('17ab00',l=1.74,name='bike');b_.location=(*W2(S0-14.35,N0-1.75),gz_+.12);b_.rotation_euler=(.10,0,AX+math.pi/2+.06)
    K.lamps=[];K.flush();apply(vis=30000,H=420.,gain=.8,glow=.3);bpy.context.scene.cycles.diffuse_bounces=6;bpy.context.scene.cycles.max_bounces=12;n1=f.noise1
    # a held breath, a sidestep along the perch, another look
    ps=lambda t:2.30-.55*ease(t,-.6,4.);pn=lambda t:-.30+.28*ease(t,-.4,.8)+.44*ease(t,1.5,3.3)+.05*n1(t,4,.35)
    # the long version: a glance at the gap between the cloths, through it, past the next rows and over the wall into the ginkgos.
    # seconds, metres on (away from the yard gate is negative), to the north, up
    from scipy.interpolate import PchipInterpolator
    DK=np.array([(5.05,0,0,0),(5.45,.02,-.02,-.02),(5.62,.04,-.04,-.05),(5.80,-.05,-.12,.03),(6.3,-1.25,-.80,.14),(6.85,-3.1,-1.27,.10),(7.35,-4.9,-.92,.04),(7.9,-6.95,-.66,.08),(8.6,-9.7,-.56,.16),(9.2,-12.2,-.55,.62),(9.8,-14.8,-.35,2.05),(10.4,-17.4,.25,3.7),(11.2,-20.6,1.1,5.2)],float);DP=PchipInterpolator(DK[:,0],DK[:,1:])
    HK=np.array([(5.05,0,0),(5.18,-17.,1.),(5.62,-18.5,.5),(6.1,-13,-1.),(6.7,-3.,1.),(7.1,8.,1.5),(7.45,7.,1.),(7.62,-5.,2.),(8.3,-6.5,2.5),(8.46,1.5,9.),(9.0,1.,17.),(9.7,4.,17.),(10.3,7.,11.),(11.2,5.,8.)],float);HP=PchipInterpolator(HK[:,0],HK[:,1:])
    KF=PchipInterpolator((5.05,5.22,5.42,6.2,6.6,7.2,7.5,8.3,8.7,9.6,10.4),(3.65,3.65,5.6,4.3,3.6,4.6,6.4,4.4,7.5,6.0,5.0))
    ex=lambda t:DP(min(max(t,5.05),11.2));wg=lambda t:ease(t,5.8,6.2)
    def cam(t): a,b,c=ex(t);w=wg(t);return P3(S0+ps(t)+a,N0+pn(t)+.018*n1(t,2,.8)+b+w*.05*n1(t,21,1.1),1.62+.10*ease(t,1.1,3.6)+.016*n1(t,3,.9)+c+w*(.045*abs(math.sin(math.pi*t/.31))+.05*n1(t,22,1.)))
    def look(t):
        if t<=5.05: return P3(S0-1.9,N0+.62*pn(t)-.07+.05*n1(t,5,.45),1.70+.10*ease(t,1.2,3.4)+.028*n1(t,6,.5))
        c=np.array(P3(S0+ps(t),N0+pn(t)+.018*n1(t,2,.8),1.62+.10*ease(t,1.1,3.6)+.016*n1(t,3,.9)));q=np.array(P3(S0-1.9,N0+.62*pn(t)-.07+.05*n1(t,5,.45),1.70+.10*ease(t,1.2,3.4)+.028*n1(t,6,.5)))-c;y,p_=HP(min(t,11.2));w=wg(t);y=math.radians(y+w*1.0*n1(t,23,.9));p_=math.radians(p_+w*.8*n1(t,24,.9));q=np.array([q[0]*math.cos(y)+q[1]*math.sin(y),-q[0]*math.sin(y)+q[1]*math.cos(y),q[2]]);h=math.hypot(q[0],q[1]);e=math.atan2(q[2],h)+p_;L_=np.linalg.norm(q);return np.array(cam(t))+L_*np.array([q[0]/h*math.cos(e),q[1]/h*math.cos(e),math.sin(e)])
    foc=lambda t:ps(t)+1.9+.02*n1(t,8,.6) if t<=5.05 else float(KF(min(t,10.4)))
    from mathutils import Matrix
    def sway(t):
        # the crown leans with the breeze, so its shadow wanders over the cloth
        for o,b,i in TR: g_=.55+.45*n1(t,40+i,.45);ax,ay=.0085*g_*math.sin(2.1*t+i)+.006*n1(t,50+i,.9),.0075*g_*math.sin(1.63*t+2*i)+.005*n1(t,60+i,1.1);o.matrix_world=Matrix.Translation(b)@Matrix.Rotation(ax,4,'X')@Matrix.Rotation(ay,4,'Y')@Matrix.Translation(-b)
    def upd(t): sway(t);[q.update(t) for q in(() if BN else(C,DR,FR))];flu.update(t,1.);[q.update(t,lambda x,y:gz_+.12) for q in P]
    return f.Shot(cam,look,E_('LN',62),lambda t:.018*n1(t,7,.5)+(0. if t<5.05 else .03*ease(t,5.06,5.18)*(1-ease(t,5.9,6.3))-.20*math.sin(math.pi*ease(t,6.0,7.3))+.17*math.sin(math.pi*ease(t,7.2,8.4))-.08*math.sin(math.pi*ease(t,9.2,10.8))),upd,dof=(foc,E_('FN',1.6)),dur=5.4,shut=.32)

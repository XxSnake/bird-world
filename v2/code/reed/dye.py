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
    wv=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=P,i1=g.scale(g('TexNoise',Vector=P,Scale=1.9,Detail=5.,Roughness=.65).outputs[1],(.42,.42,.42)));cr=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=g.scale(wv,(.85,.85,.62)),Scale=1.).outputs[0];ck=M('MULTIPLY',g.ramp(cr,.0055,.0015),g.ramp(g.noise(P,.8,4,.6),.47,.56));cr2=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=wv,Scale=4.6).outputs[0];ck2=M('MULTIPLY',g.ramp(cr2,.012,.003),g.ramp(g.noise(P,1.3,4,.6),.56,.64));c=mul(c,M('MAXIMUM',ck,M('MULTIPLY',ck2,.7)),(.20,.19,.18))
    run=g.ramp(g.noise(g.scale(uv,(3.4,.16,1)),1.,7,.70),.46,.66);c=mul(c,M('MULTIPLY',run,g.ramp(sz.outputs[1],.6,2.9)),(.46,.46,.44));fine=g.ramp(g.noise(g.scale(uv,(26.,.4,1)),1.,3,.6),.52,.70);c=mul(c,M('MULTIPLY',M('MULTIPLY',fine,.55),g.ramp(sz.outputs[1],.2,2.6)),(.55,.55,.54))
    c=mul(c,g.ramp(M('ADD',sz.outputs[1],M('MULTIPLY',g.noise(P,1.9,5,.66),-2.2)),.75,-.45),(.50,.51,.45));bl=M('MULTIPLY',g.ramp(g.noise(P,3.1,6,.70),.60,.63),g.ramp(sz.outputs[1],1.5,.5));return mul(c,M('MULTIPLY',bl,.7),(.34,.44,.66))
def edges(C):
    """distance to the cut ends and to the selvedges, for the shader"""
    E=[]
    for q in C.q:
        nu,nv,W,L,*_=np.load(q['key'][:-4]+'_i.npy');nu,nv=int(nu),int(nv);J,I=np.meshgrid(np.arange(nv),np.arange(nu),indexing='ij');dv,du=L/(nv-1),W/(nu-1);E.append(np.stack([np.minimum(J,nv-1-J)*dv,np.minimum(I,nu-1-I)*du,np.full(J.shape,(q['seed']*.37)%1),np.ones(J.shape)],-1).reshape(-1,4))
    a=C.o.data.attributes.new('edge','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.concatenate(E).astype('f4').ravel())
    m=m_cotton();C.o.data.materials.clear();C.o.data.materials.append(m)
def dye_shot():
    import film as f
    from people import line,dress
    E_=lambda k,d:float(os.environ.get(k,d));sky('qwantani_late_afternoon_puresky',E_('LA',229));print('sun',SUN);f.basin();S0,N0=560.,95.;c0=W2(S0,N0);buildings(*c0,2600,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<27);trees(*c0,1500,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<24);K=Kit();K.lan=[];gz_=float(gs(S0))
    K.house(S0-13,S0+13,N0+8.5,7.5,2,1,skirt=True);K.sg=1;K.org=gz_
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
    bake(rows,int(E_('CF',262)));C=Hung(rows);edges(C);DR=Drips(C,gz_+.125,n=160);FR=Fray(C,step=.0032);V,F=[],[];nv=0
    EX3=np.r_[EX,0.]
    def rod(P,r_):
        nonlocal nv;v,q=tube(P,r_,12);V.append(v);F.append(q+nv);nv+=len(v)
    for s,z,ya,sg_ in rail:
        ny=560;y=np.linspace(-7.4,7.4,ny);nd=np.cumsum(r.uniform(.21,.37,60))-7.5;dn_=np.abs(y[:,None]-nd[None]).min(1);wv=np.convolve(np.cumsum(r.normal(0,1,ny+40)),np.ones(41)/41,'valid');wv-=np.interp(y,[y[0],y[-1]],[wv[0],wv[-1]]);wv*=.030/np.abs(wv).max();rr_=np.linspace(.037,.025,ny)*(1+.26*np.exp(-(dn_/.011)**2)-.05*np.exp(-((dn_-.04)/.03)**2)+.05*np.sin(y*2.1+s))
        P=np.array([np.r_[W2(s,N0+q)+EX*q*math.tan(ya),gz_+z-sg_*math.sin(np.pi*(q+7.4)/14.8)] for q in y]);P[:,2]+=wv;rod(P,rr_)                                      # bamboo as it grows: swollen joints, not quite straight
        for q in nd[(nd>-3.5)&(nd<4.)]:
            if r.random()<.45: c=P[np.argmin(abs(y-q))];e_=np.r_[(EN*r.choice([-1,1])*.6+EX*r.normal(0,.5)),r.uniform(-.9,.9)];rod(c+e_/np.linalg.norm(e_)*np.linspace(.02,r.uniform(.045,.11),5)[:,None],np.linspace(.008,.004,5))      # stubs of lopped twigs
        for q in r.uniform(-2.6,3.2,5):                                                       # ends of the cords that tie the lengths up
            c=P[np.argmin(abs(y-q))];L_=r.uniform(.07,.30);t_=np.linspace(0,1,14);a_=t_*r.uniform(5,9);R_=.045*(1-t_)**.5;rod(c+EX3*(R_*np.cos(a_))[:,None]+np.stack([0*t_+r.normal(0,.03)*t_,0*t_,R_*np.sin(a_)-L_*t_**1.5],1)+np.r_[EN,0]*(.02*np.sin(t_*7+q))[:,None],.0026*(1+.9*np.exp(-((t_-.86)/.05)**2)))
        for q in(-5.2,4.6): c=np.r_[W2(s,N0+q)+EX*q*math.tan(ya),0];b=np.r_[c[:2]+r.normal(0,.12,2),gz_];rod(np.linspace(b,np.r_[c[:2],gz_+z+.22],16)+r.normal(0,.004,(16,3)),np.linspace(.052,.036,16)*(1+.10*(np.arange(16)%3==0)))
    mesh('poles',np.concatenate(V),np.concatenate(F),m_bamboo(),smooth=True)
    st=np.array([(S0-16,N0-12.5),(S0+16,N0-12.5),(S0+16,N0+8.5),(S0-16,N0+8.5)]);mesh('stains',np.c_[W2(st[:,0],st[:,1]),np.full(4,gz_+.1245)],[(0,1,2,3)],m_stain(),uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
    # ginkgos in the yard: one thin crown stands in the sun's way and breaks the light, the others glow behind
    p=plants([f'gn{i}{e}' for i in range(5) for e in('','_lv')]);u_=np.array([math.sin(math.radians(SUN['az'])),math.cos(math.radians(SUN['az']))]);h0=W2(S0-1.9,N0+.2);T=[(3,h0+u_*E_('TD',10.5)+EN*1.75,.95,1.1),(0,W2(S0-19.,N0+3.4),.95,.4),(1,W2(S0-18.2,N0-1.4),.9,4.),(1,W2(S0-17.4,N0-7.4),.86,5.)]
    TR=[]
    for i,(k,q,s_,a_) in enumerate(T):
        for e in('','_lv'): c_=bpy.data.objects.new(f'yc{i}{e}',p[f'gn{k}{e}'].data);bpy.context.scene.collection.objects.link(c_);x_=instances(c_,np.array([[*q,gz_+.05]]),np.array([a_]),np.array([s_]),f'yt{i}{e}',.02,np.random.default_rng(i));TR.append((x_,np.array([*q,gz_+.05]),i))
    for o in p.values(): o.hide_render=True
    q=np.array([W2(S0-21.,N0+1.6),W2(S0-23.,N0-.8),W2(S0-19.5,N0-5.2),W2(S0-24.,N0+5.)]);plant(q[:,0],q[:,1],np.array([6.8,7.5,5.6,8.5]),dict(ever0=.4,rust0=.3,ever2=.3),4,'yardback')
    if E_('SPUR',1): import ascent;ascent.spurs([f'gn{i}_lv' for i in range(5)],size=.66)       # the crowns are seen from inside later on: fans two to a shoot, at their real size
    flu=Flutter([f'gn{i}_lv' for i in range(5)])
    for nm,pp in(('wicker_basket_01',[(S0-4.4,N0-1.2),(S0-9.,N0+1.2)]),('chinese_stool',[(S0-7.4,N0-1.8)]),('potted_plant_04',[(S0-14.2,N0-1.),(S0-14.3,N0+1.6),(S0-13.9,N0-4.4)]),('potted_plant_02',[(S0-14.4,N0+.4)])): o=ph_model(nm)[0];q=np.array(pp);instances(o,np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.12)],np.arange(len(q))*2.1,np.ones(len(q)),'pr_'+nm)
    A=W2(S0-5.0,N0-3.1);P=[dress(Person('Female_Adult_09','f_walk_stroll_02',13,path=line(A,W2(S0-5.1,N0+3.6),.04,8),h=1.62,bai='young',speed=.85),26),dress(Person('Female_Adult_14','f_gestic_talk_relaxed_01',5,at=W2(S0-12.9,N0-1.2),yaw=AX+.9,h=1.5,bai='old',grey=.6,stoop=.22),21)]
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
    def upd(t): sway(t);C.update(t);DR.update(t);FR.update(t);flu.update(t,1.);[q.update(t,lambda x,y:gz_+.12) for q in P]
    return f.Shot(cam,look,E_('LN',62),lambda t:.018*n1(t,7,.5)+(0. if t<5.05 else .03*ease(t,5.06,5.18)*(1-ease(t,5.9,6.3))-.20*math.sin(math.pi*ease(t,6.0,7.3))+.17*math.sin(math.pi*ease(t,7.2,8.4))-.08*math.sin(math.pi*ease(t,9.2,10.8))),upd,dof=(foc,E_('FN',1.6)),dur=5.4,shut=.32)

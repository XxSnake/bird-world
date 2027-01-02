"""wake.py - the first shot and the last: a bird under one ginkgo twig, the afternoon sun beside it. A turn of the head goes through the sun to the street;
the Cangshan gate and the snow line stay what they are to an eye that is still focused on a leaf: large soft shapes. home=True runs the same turn backwards on another breath of wind"""
from street import *
import close
from close import Hero,Fall,Flutter,P3,ease
def autumn_stages(one=False):
    """every tree of the row at its own point of autumn"""
    for i in range(5):
        for m in {m for o in bpy.data.objects if o.name.startswith(f'gn{i}_lv') and o.type=='MESH' for m in o.data.materials if m}:
            if m.get('own'): continue
            m['own']=1;g=NT.__new__(NT);g.t=m.node_tree;M_=g.math;R_=g('ObjectInfo').outputs['Random'];f_=lambda k:M_('FRACT',M_('MULTIPLY',R_,k))
            for n in list(g.t.nodes):
                if n.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
                    c=n.inputs['Base Color' if n.type=='BSDF_PRINCIPLED' else 'Color']
                    if c.is_linked and one:                                                       # planted in one winter from one nursery: the whole avenue turns in the same week; the shaded side of a crown lags, one tree in nine is late
                        src=g.mix(.42,c.links[0].from_socket,(.60,.385,.05));Pw=g('NewGeometry').outputs['Position'];late=g.ramp(f_(7.3),.90,.96);no=g.noise(Pw,.30,4,.6);c1=g.mix(1.,src,g.mix(g.ramp(no,.36,.66),(1.14,1.02,.70),(.90,1.0,.74)),'MULTIPLY');c1=g.mix(M_('MULTIPLY',late,.7),c1,g.mix(1.,src,(.72,.96,.60),'MULTIPLY'));g.put(c,g.mix(1.,c1,g.mix(f_(3.1),(.88,.87,.86),(1.08,1.07,1.05)),'MULTIPLY'))
                    elif c.is_linked: src=c.links[0].from_socket;g.put(c,g.mix(g.ramp(f_(7.3),.55,1.,0.,.55),g.mix(1.,src,g.mix(f_(3.1),(.72,.62,.60),(1.08,1.06,1.)),'MULTIPLY'),g.mix(1.,src,(.52,.92,.55),'MULTIPLY')))
LITE=[False]                                                                                 # the opening looks down at a twig and up into the sun: the slopes of Cangshan are never in it
def wake_shot(home=False):
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK');sky('syferfontein_18d_clear_puresky',E_('LA',226));f.basin();o=bpy.data.objects['in'];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=corridor(v[:,0],v[:,1],-14,410,33.)|corridor(v[:,0],v[:,1],-165,-10,8.4);v[k,2]-=1.6;o.data.vertices.foreach_set('co',v.ravel());o.data.update();bpy.context.scene.cycles.diffuse_bounces=5;bpy.context.scene.cycles.max_bounces=10
    import people;people.WINTER[0]=True;people.COATS[0]=1.;people.ROOM[0]=True
    import ascent,westgate,street as st_,polish;westgate.NOCORNER[0]=True;st_.LOOSE[0]=1.;st_.FULL[:]=[(2.399,.97,.62),(4.31,.90,.20)];st_.LEAN[0]=.10;ascent.NOTCH[0]=16;__import__('bai').Kit.smooth_eaves=True;st_.SPAN[0]=(48.,122.) if LITE[0] else None;after=ascent.true_gate(o);SK_=ascent.same_street() if E_('SAME',1) else (lambda s,n:False)
    S0,M0,H0=82.,2.2,6.1;P=[]
    if not Q:
        buildings(0,0,1800 if LITE[0] else 3000,skip=lambda x,y:corridor(x,y,-34,345,20.)|corridor(x,y,-86,20,60.)|corridor(x,y,-170,-30,12.));trees(-300,0,1100 if LITE[0] else 2000,skip=lambda x,y:corridor(x,y,-40,345,19.)|corridor(x,y,-86,20,47.)|corridor(x,y,-170,-30,8.));LITE[0] or forest((-5600,-3300,-180,3300),1/75.,skip=lambda x,y:np.abs((np.arctan2(y-W2(82,0)[1],x-W2(82,0)[0])-(AX+np.pi)+np.pi)%(2*np.pi)-np.pi)>.5)      # only the slopes the bird will look at
        K,P=build(s1=215.,tree_to=190.,gk=5,tskip=lambda s,n:SK_(s,n) or (n>0 and 62<s<92) or (n<0 and 66<s<80));after(K);ascent.street_life() if E_('SAME',1) else autumn_stages()
    far=[]
    for q in P:
        if max(float(np.dot(q.path(q.speed*t_)[0] if q.path else q.at,EX)) for t_ in(0.,3.,6.))<S0-24: far.append(q);continue
        [bpy.data.objects.remove(x[1]) for x in getattr(q,'acc',None) or []];bpy.data.objects.remove(q.o)
    P=far;r_=np.random.default_rng(61);polish.wires();polish.boles();polish.paint();polish.onetree();polish.sober();polish.parties(P,EX,EN);polish.company(P,EX,EN)
    if LITE[0]:                                                                              # eyes down: nobody of them is ever in the picture
        for q in P: [bpy.data.objects.remove(x[1]) for x in getattr(q,'acc',None) or []];bpy.data.objects.remove(q.o)
        P=[];people._D.clear();__import__('gc').collect();[bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if not m.users];[bpy.data.images.remove(m) for m in list(bpy.data.images) if not m.users]
    for q in P:                                                                              # nobody stands about in the carriageway in front of the bird: they have their picture taken from the kerb
        if not q.path and float(np.dot(q.at,EX))>20 and abs(float(np.dot(q.at,EN)))<4.6: m_=float(np.dot(q.at,EN));q.at=q.at+EN*((5.9 if m_>-1 else -6.0)+r_.uniform(-.5,.5)-m_)
    for q in P:
        for x in q.acc:
            if x[0]=='parasol': bpy.data.objects.remove(x[1])
        q.acc=[x for x in q.acc if x[0]!='parasol']
    C=P3(S0,M0,H0);sa=math.radians(90-E_('VA',206));sd=np.array([math.cos(sa),math.sin(sa),E_('VP',.27)]);sd/=np.linalg.norm(sd);rt=np.cross(sd,[0,0,1.]);rt/=np.linalg.norm(rt);up=np.cross(rt,sd);A=lambda d,x,y:C+sd*d+rt*x+up*y;gd=P3(-18,0,11.)-C;gd/=np.linalg.norm(gd);gr=np.cross(gd,[0,0,1.]);gr/=np.linalg.norm(gr);G=lambda d,x,y:C+gd*d+gr*x+np.array([0,0,1.])*y;n1=f.noise1
    if not Q:                                                                                # no cable through the perch: the ones that pass it are strung further down the street
        o=bpy.data.objects['wires'];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,76,3);k=np.linalg.norm(v-C,axis=2).min(1)<4.5;v[k]+=np.r_[EX*-15.,float(gs(S0-15.))-float(gs(S0))];print('cables moved',int(k.sum()));o.data.vertices.foreach_set('co',v.ravel());o.data.update()
    close.FINE=True;close.CURL=E_('CU',.62);close.SWAY=1.5;import litter;litter.VE,litter.RO,litter.LIFE,litter.EDGE=E_('VE',1.85),E_('RO',.18),E_('LF',1.5),E_('ED',.16)
    H=Hero([(A(.95,.52,.40),A(.66,-.34,-.09),.0065,.95),(A(1.15,-.62,.46),A(.84,.12,.03),.006,.9),(A(1.5,.9,-.15),A(1.05,-.1,-.32),.007,.85),(A(2.1,-1.1,.2),A(1.7,.6,.45),.009,.8),
            (G(.95,-.72,.40),G(.76,-.13,.16),.006,.92),(G(.92,.66,-.34),G(.74,.17,-.15),.0055,.85),(G(1.3,.95,.55),G(1.05,.27,.30),.007,.85),(G(3.3,-1.5,.35),G(2.8,-.42,-.02),.009,.85),(G(3.6,1.5,.9),G(3.1,.55,.50),.009,.8)]);H.L[[610,612,613]]=0.      # these three hung in the glare without a visible stalk
    gust=lambda t:(.7*t+1.1*max(t-6.35,0)**2,.7+.3*math.sin(1.3*t)+2.2*max(t-6.35,0));q=np.array([W2(a_,b_) for a_ in(S0-42,S0+2) for b_ in(-7.,8.)]);z0=C[2]-6.1;fall=Fall((*q.min(0),z0-.2),(*q.max(0),z0+10.),int(E_('NF',95)),wind=EX,gust=gust,size=.034);__import__('ascent').spurs([f'gn{i}_lv' for i in range(5)],size=.70);flu=Flutter([f'gn{i}_lv' for i in range(5)]);apply(vis=E_('LV',18000),H=E_('LH',900),gain=E_('LG',.8),glow=E_('LW',.6))
    foc=lambda t:.70+.055*ease(t,3.12,3.4)+2.15*ease(t,4.62,5.05)+9.*ease(t,6.62,6.95)
    # past 6.3 s: a gust comes down the street, the head drops to the people under the trees, cocks, then goes up to the snow line where it is about to fly
    glance=lambda t:(-.55*ease(t,6.52,6.70)+.95*ease(t,7.36,7.50)+.35*ease(t,8.02,8.20),-1.75*ease(t,6.52,6.70)+.35*ease(t,7.36,7.50)+2.35*ease(t,8.02,8.20))
    def look(t):
        k=ease(t,3.10,3.36);h=.03*n1(t,5,.5);j=.05*(ease(t,1.2,1.32)-ease(t,2.1,2.2));d=sd*(1-k)+gd*k+.10*k*(1-k)*np.array([0,0,1.]);x=rt*(1-k)+gr*k;d=d/np.linalg.norm(d);a_,b_=glance(t);return C+d*10+x*(j*10+h*6+a_)+np.array([0,0,1.])*(.25*n1(t,6,.6)+j*3+b_)
    cam=lambda t:C+rt*.012*n1(t,1,.7)+np.array([0,0,1.])*(.008*math.sin(t*2*math.pi*1.6)*.5+.010*n1(t,2,.6))+(rt*.02+np.array([0,0,.012]))*(ease(t,4.05,4.2)-0.)
    rol=lambda t:.10*(ease(t,1.2,1.32)-ease(t,3.1,3.3))+.05*ease(t,4.05,4.2)-.11*ease(t,7.36,7.50)+.07*ease(t,8.02,8.20)+.01*n1(t,7,.5)
    def upd(t): H.update(t,1.+.6*n1(t,9,.3)+1.3*ease(t,6.3,6.8)*(1-.6*ease(t,7.6,8.6)));[p.update(t,PZ) for p in P];fall.update(t);flu.update(t,.9)
    if home: T=lambda t:max(4.55-t,.9);c0,l0,o0,r0=cam,look,foc,rol;cam,look,foc,rol=(lambda t:c0(T(t))),(lambda t:l0(T(t))),(lambda t:o0(T(t))),(lambda t:r0(T(t)));H.rev=lambda q:q-23.;u0=upd;upd=lambda t:u0(t+23.) if False else (H.update(t+23.,1.+.6*n1(t,9,.3)),[p.update(t+3.,PZ) for p in P],fall.update(t),flu.update(t,.9))
    return f.Shot(cam,look,52,rol,upd,dof=(foc,E_('FN',2.2)),dur=9.4,shut=.36,ring=(.024,.0150))

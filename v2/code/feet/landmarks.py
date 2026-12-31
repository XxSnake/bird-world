"""landmarks.py - the Three Pagodas of Chongsheng Temple at their surveyed positions and published sizes"""
from basin import *
def m_plaster():
    g=NT('plaster');p=g('NewGeometry').outputs['Position'];s=g('SeparateXYZ',Vector=p);nz=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs[2];c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]
    n=g.noise(p,.55,7,.65);f=g.noise(p,3.4,6,.65);st=g.noise(g.scale(p,(1.7,1.7,.12)),1.,6,.66);br=g('TexBrick',Vector=g('CombineXYZ',X=g.math('ADD',s.outputs[0],s.outputs[1]),Y=s.outputs[2]),Scale=1.,Mortar_Size=.012,Brick_Width=.36,Row_Height=.075).outputs['Factor' if False else 1]
    base=g.mix(g.ramp(n,.3,.7),(.33,.285,.215),(.66,.615,.53));base=g.mix(g.ramp(f,.50,.68,0,.62),base,(.34,.235,.155));base=g.mix(g.ramp(st,.40,.62,0,g.ramp(g.noise(p,.10,4,.6),.30,.60,.42,.97)),base,(.135,.118,.098));top=g.mix(g.ramp(f,.40,.62),(.55,.53,.48),(.10,.095,.085));base=g.mix(g.ramp(nz,.25,.6),base,top);base=g.mix(1.,base,c,'MULTIPLY')
    h=g.math('ADD',g.math('MULTIPLY',f,.10),g.math('ADD',g.math('MULTIPLY',g.noise(p,14.,4,.6),.03),g.math('MULTIPLY',br,-.012)));return g.done(g('BsdfPrincipled',Base_Color=base,Roughness=.93,Normal=g.bump(h,1.)))
def precinct():
    """the open court of the three towers: stone terrace, paved axis, lawns, low tiled walls, visitors"""
    from bai import scan;from people import Person,ALL,line,dress
    C=np.array([-972.,1238.]);a=math.radians(20.5);u=np.array([math.cos(a),math.sin(a)]);v=np.array([-u[1],u[0]]);W=lambda e,n:C+np.outer(np.atleast_1d(e),u)+np.outer(np.atleast_1d(n),v);T=np.array([(-954,1247,24.),(-1017,1274,11.),(-984,1186,11.)])
    e=np.arange(-74,96.1,2.);n=np.arange(-74,74.1,2.);E_,N_=np.meshgrid(e,n);P=W(E_.ravel(),N_.ravel());z=ground(P[:,0],P[:,1])+.16;w=len(e);i=np.arange(len(e)*len(n)).reshape(len(n),w);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);c=P[F].mean(1);ce,cn=(c-C)@u,(c-C)@v
    pv=(np.abs(cn-8)<7)|(np.abs(ce+44)<4)|np.any([np.maximum(np.abs((c-t[:2])@u),np.abs((c-t[:2])@v))<t[2] for t in T],0)|(np.abs(np.abs(cn)-66)<3);g=NT('lawn');p=g('NewGeometry').outputs['Position'];lawn=g.done(g('BsdfPrincipled',Base_Color=g.mix(g.noise(p,.35,7,.65),(.055,.075,.022),(.155,.145,.060)),Roughness=.95));mesh('precinct',np.c_[P,z],F,[scan('k_courtpave','large_grey_tiles',2.4,sat=.4,val=1.25),lawn],uv=np.stack([E_.ravel(),N_.ravel()],1)[F],fmat=np.where(pv,0,1))
    V,Q,M,nv=[],[],[],0
    def wall(p,q,h=2.4,t=.45):
        nonlocal nv
        for k in range(int(np.linalg.norm(np.subtract(q,p))//6)+1):
            m=max(1,int(np.linalg.norm(np.subtract(q,p))//6)+1);a_=np.add(p,np.subtract(q,p)*k/m);b_=np.add(p,np.subtract(q,p)*(k+1)/m);d=(b_-a_)/np.linalg.norm(b_-a_);o=np.array([-d[1],d[0]]);z0=float(ground(*((a_+b_)/2)))
            for t_,za,zb,ma in((t/2,-1.,h,0),(t/2+.28,h,h+.10,1)): V.extend([np.r_[a_+o*t_,z0+za],np.r_[b_+o*t_,z0+za],np.r_[b_-o*t_,z0+za],np.r_[a_-o*t_,z0+za],np.r_[a_+o*t_*(1 if ma==0 else .9),z0+zb],np.r_[b_+o*t_,z0+zb],np.r_[b_-o*t_,z0+zb],np.r_[a_-o*t_,z0+zb]]);Q.extend([(nv+i_,nv+(i_+1)%4,nv+4+(i_+1)%4,nv+4+i_) for i_ in range(4)]+[(nv+4,nv+5,nv+6,nv+7)]);M.extend([ma]*5);nv+=8
    c=[W(*q)[0] for q in((-72,-72),(94,-72),(94,72),(-72,72))]
    for a_,b_ in((0,1),(1,2),(2,3)): wall(c[a_],c[b_])
    wall(c[3],W(-72,14)[0]);wall(W(-72,2)[0],c[0]);mesh('precwall',np.array(V),Q,[bpy.data.materials.get('limewash') or m_plain('limewash',(.62,.60,.55)),m_plain('tilecap',(.085,.085,.085))],fmat=M)
    r=np.random.default_rng(4);PP=[];K=[]
    for k in range(34):
        q=W(r.uniform(-60,85),r.normal(8,4.))[0] if k%3 else np.array(T[k%2*0][:2])+r.uniform(-1,1,2)*21
        if np.hypot(*(T[:,:2]-q).T).min()<11: continue
        nm=ALL[(k*5)%len(ALL)];w_=k%3>0;yw=r.random()*6.28;p_=dress(Person(nm,f"{'f' if 'Female' in nm else 'm'}_{'walk_stroll_01' if w_ else 'gestic_talk_neutral_02'}",400+k,path=line(q,q+np.array([math.cos(yw),math.sin(yw)])*6,.05,k) if w_ else None,at=q,yaw=yw,h=1.25 if 'Child' in nm else None),950+k);PP.append(p_)
    print('visitors',len(PP));keep=lambda x,y,rn:(lambda q,h:(np.abs(h[0]-10)>84)|(np.abs(h[1])>73)|((rn<.10)&(np.abs(h[1]-8)>9)&np.all([np.hypot(x-t[0],y-t[1])>t[2]+4 for t in T],0)))(None,((np.stack([x,y],1)-C)@u,(np.stack([x,y],1)-C)@v))
    return PP,keep
def m_plain(name,col,rough=.8,metal=0.): g=NT(name);return g.done(g('BsdfPrincipled',Base_Color=col,Roughness=rough,Metallic=metal))
def rings(prof,sides,seg,lift=None,rot=0.):
    """closed polygonal shell: prof = [(half width, z, corner lift)]"""
    V=[];m=sides*seg
    for hw,z,l in prof:
        for k in range(sides):
            a0,a1=rot+2*np.pi*(k-.5)/sides,rot+2*np.pi*(k+.5)/sides;R_=hw/np.cos(np.pi/sides);A,B=np.array([np.cos(a0),np.sin(a0)])*R_,np.array([np.cos(a1),np.sin(a1)])*R_
            for j in range(seg): t=j/seg;q=A*(1-t)+B*t;V.append((q[0],q[1],z+l*abs(2*t-1)**5))
    n=len(prof);i=np.arange(n*m).reshape(n,m);f=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);return np.array(V),f
def weather(v,m,rng,H):
    """chipped, sagging eaves: every stretch of cornice has lost a little, in its own way"""
    v=v.copy();n=len(v)//m;a=np.arange(m)
    for i in range(n):
        k=slice(i*m,(i+1)*m);rr=np.hypot(v[k,0],v[k,1]);e=np.convolve(np.r_[rng.normal(0,1,m)]*1.,[.25,.5,.25],'same');v[k,2]+=.045*e;bite=(rng.random(m)<.05)*rng.uniform(.03,.10,m);v[k,0]*=1-bite;v[k,1]*=1-bite
    ph=rng.random(4)*6.28;zz=v[:,2]/H;v[:,0]+=.10*np.sin(5*zz+ph[0])*zz;v[:,1]+=.10*np.sin(4*zz+ph[1])*zz;return v
def pagoda(x,y,z,H,tiers,sides,w0,rot,name,rng,lean=(0.,0.)):
    tilt=lambda v:np.stack([v[:,0]+(v[:,2])*lean[0],v[:,1]+(v[:,2])*lean[1],v[:,2]],1)
    # shrubs and grass seeded on the ledges by birds
    LEDGE=[]
    mat,dark,br=bpy.data.materials.get('plaster') or m_plaster(),bpy.data.materials.get('niche') or m_plain('niche',(.03,.025,.02)),bpy.data.materials.get('bronze') or m_plain('bronze',(.05,.055,.05),.6,.5)
    body=H*(.875 if sides==4 else .84);first=body*(.175 if sides==4 else .13);EW,HS=((.945,.955,.965,.975,.99,1.,.998,.994,.986,.957,.926,.876,.826,.770,.663,.546),(60,59,58,60,58,56,55,54.5,53,49.5,45.5,43.5,41,36.5,35)) if sides==4 else ((.985,.995,1.,.99,.96,.936,.867,.80,.686,.585),(88,86,84,82,80,77,71,66,62));hs=np.array(HS)/sum(HS)*(body-first);emax=w0*1.04+.115*2*w0/2+.42;EV=lambda i:(.115*2*w0/2+.42)*(.62+.38*EW[min(i,tiers-1)]);ws=lambda i:EW[min(i,tiers-1)]*emax-EV(i);pr=[(w0*1.9,-3,0),(w0*1.9,.9,0),(w0*1.45,.92,0),(w0*1.45,2.2,0)];zz=2.2;nic=[]
    for i in range(tiers):
        ev=EV(i)
        h=first if i==0 else hs[i-1];w=ws(i)/1.;wn=ws(i+1);ch=min(.85,h*.33);pr.append((w,zz,0));pr.append((w,zz+h-ch-.38,0));k=7
        for q in range(k): e=ev*((q+1)/k)**1.35;zq=zz+h-ch-.38+ch*(q)/k;pr+=[(w+e,zq,.02*q),(w+e,zq+ch/k,.03*q)]
        ze=zz+h-.38;pr+=[(w+ev+.07,ze,.24),(w+ev+.05,ze+.13,.26),(w+ev*.45,ze+.27,.10),(wn+.10,ze+.38,0)];nic.append((zz,h-ch-.38,w));zz+=h
    pr+=[(ws(tiers)*.9,zz,0),(ws(tiers)*.55,zz+H*.018,0),(.5,zz+H*.03,0)];v,f=rings(pr,sides,8,rot=rot);v=weather(v,sides*8,rng,H);v=tilt(v);v+=np.array([x,y,z]);sh=np.ones((len(f),3))*rng.uniform(.93,1.05,(len(f),1));mesh(name,v,f,mat,col=sh)
    # niches and small relief shrines on each face
    P,F,M=[],[],[];nv=0
    def bx(c,ux,un,a,b,z0,z1,m):
        nonlocal nv;q=[c+ux*s*a+un*t for s,t in((-1,0),(1,0),(1,b),(-1,b))];lo=[np.r_[p,z0] for p in q];hi=[np.r_[p,z1] for p in q];P.extend(lo+hi);F.extend([(nv+i,nv+(i+1)%4,nv+4+(i+1)%4,nv+4+i) for i in range(4)]+[(nv+4,nv+5,nv+6,nv+7),(nv+3,nv+2,nv+1,nv)]);M.extend([m]*6);nv+=8
    for i,(z0,h,w) in enumerate(nic):
        for k in range(sides):
            a=rot+2*np.pi*k/sides;un=np.array([np.cos(a),np.sin(a)]);ux=np.array([-un[1],un[0]]);c=np.array([x,y])+un*w;hh=min(h*.62,1.5) if i else 3.2;b=z+z0+(h-hh)*.42 if i else z+z0
            if sides==4:
                aw=.30 if i else .85
                if i==0 and k%2: continue
                bx(c,ux,un,aw+.16,.10,b-.1,b+hh+.12,0);bx(c,ux,un,aw,.115,b,b+hh,1)
                for s in(-1,1):
                    if i: bx(c+ux*s*w*.46,ux,un,.26,.13,b-.05,b+hh*.95,0);bx(c+ux*s*w*.46,ux,un,.36,.17,b+hh*.7,b+hh*.8,0);bx(c+ux*s*w*.46,ux,un,.11,.14,b+.1,b+hh*.6,1)
            else:
                if (i+k)%2: bx(c,ux,un,.34,.16,b,b+hh,0);bx(c,ux,un,.5,.24,b+hh*.68,b+hh*.8,0);bx(c,ux,un,.16,.17,b+.12,b+hh*.6,1);bx(c,ux,un,.55,.2,b-.12,b+.02,0)
                else: bx(c,ux,un,.22,.12,b,b+hh*.85,0);bx(c,ux,un,.13,.13,b+.15,b+hh*.7,1)
    P=np.array(P)-[x,y,z];P=tilt(P)+[x,y,z];q_=[i_ for i_ in range(1,len(nic))];LE=np.array([(lambda i_,k_,s_:(lambda a_:np.array([math.cos(a_),math.sin(a_),0])*(nic[i_][2]+.30)+np.array([-math.sin(a_),math.cos(a_),0])*nic[i_][2]*s_+np.array([0,0,nic[i_][0]+.02]))(rot+2*np.pi*k_/sides))(int(rng.choice(q_)),int(rng.integers(0,sides)),rng.uniform(-.9,.9)) for _ in range(26 if sides==4 else 22)]);LE=tilt(LE)+[x,y,z];gs_=ph_model('grass_medium_01');instances(gs_[0],LE,rng.random(len(LE))*6.28,rng.uniform(.5,1.15,len(LE)),name+'_weed',.3,rng)
    mesh(name+'_n',P,F,[mat,dark],col=np.ones((len(F),3)),fmat=M)
    s=H-zz;q=[(.42,0),(.55,.05),(.5,.12),(.22,.16),(.30,.2),(.62,.26),(.62,.29),(.25,.33),(.24,.38),(.52,.43),(.52,.46),(.2,.5),(.2,.56),(.42,.61),(.42,.64),(.15,.68),(.14,.75),(.28,.79),(.26,.84),(.07,.88),(.05,1.),(.01,1.02)];g_=float(rng.uniform(.88,1.14));q=q if sides==4 else [(.40,0),(.55,.04),(.50,.10),(.20,.14),(.34*g_,.19),(.66*g_,.27),(.60*g_,.35),(.26,.42),(.18,.45),(.36,.49),(.50*g_,.555),(.42,.62),(.18,.67),(.15,.70),(.26,.735),(.34,.785),(.26,.83),(.09,.875),(.05,1.),(.01,1.01)];v,f=rings([(a*H/60,zz+H*.02+b*(s-H*.02),0) for a,b in q],14,1);mesh(name+'_t',tilt(v)+np.array([x,y,z]),f,br,smooth=True)
    from close import tube;V_,F_=[],[];n_=0;m_=4 if sides==4 else 8;zt=zz-.05;zh=zz+H*.02+.64*(s-H*.02);rc=(ws(tiers-1)+EV(tiers-1))*(1.38 if sides==4 else 1.04)      # chains from the canopy of the spire to the corners of the last roof, a bell on each
    for k in range(m_) if sides==4 else (0,3,5):
        a=rot+2*np.pi*(k+.5)/m_;u=np.linspace(0,1,12);c_=np.stack([np.cos(a)*(.42*H/60+(rc-.42*H/60)*u),np.sin(a)*(.42*H/60+(rc-.42*H/60)*u),zh+(zt-zh)*(u+.10*np.sin(np.pi*u))],1);v,f=tube(c_,np.full(12,.035),4);V_.append(v);F_.append(np.asarray(f)+n_);n_+=len(v)
    mesh(name+'_chain',tilt(np.concatenate(V_))+np.array([x,y,z]),np.concatenate(F_),br)
def three():
    rng=np.random.default_rng(8);g=lambda x,y:float(ground(np.array([float(x)]),np.array([float(y)]))[0]);z=g(-954,1247);r=math.radians(20.5);pagoda(-954,1247,z,69.1,16,4,4.95,r,'qianxun',rng,lean=(-.005,.004));pagoda(-1017,1274,g(-1017,1274),42.2,10,8,2.75,r+.2,'northside',rng,lean=(.022,-.058));pagoda(-984,1186,g(-984,1186),42.2,10,8,2.75,r+.1,'southside',rng,lean=(-.012,.046));return z

class Lamps:
    """early traffic on the measured trunk roads: head lamps one way, tail lamps the other; each a pair of small bright cards turned to the eye"""
    def __init__(s,box,n=30,seed=8,wmin=9.):
        import pickle;r=np.random.default_rng(seed);s.p=[];s.q=[]
        for kd,w,p in pickle.load(open(G+'roads.pkl','rb')):
            d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];k=(p[:,0]>box[0])&(p[:,0]<box[2])&(p[:,1]>box[1])&(p[:,1]<box[3])
            if w>=wmin and d[-1]>120 and k.mean()>.4: s.p.append((d,p,w))
        L=np.array([q[0][-1] for q in s.p]);print('lamp roads',len(s.p),round(L.sum()))
        for j in r.choice(len(L),n,p=L/L.sum()): s.q.append((j,r.random()*L[j],r.choice([-1,1])*r.uniform(8,15)))
        V=np.zeros((8*n,3));F=np.arange(8*n).reshape(-1,4);s.n=n;h,t=NT('headlamp'),NT('taillamp');e=h('Emission',Color=(1.,.90,.72),Strength=90.);f=t('Emission',Color=(1.,.06,.03),Strength=9.);s.o=mesh('lamps_moving',V,F,[h.done(e),t.done(f)],fmat=np.zeros(2*n,int));s.fm=None
    def update(s,t,eye):
        V=[];M=[];eye=np.array(eye,float)
        for j,s0,sp in s.q:
            d,p,w=s.p[j];a=(s0+sp*t)%d[-1];f=lambda b:np.array([np.interp(b,d,p[:,0]),np.interp(b,d,p[:,1])]);c=f(a);h=f(min(a+3,d[-1]))-f(max(a-3,0));h=h/np.linalg.norm(h)*np.sign(sp);l=np.array([h[1],-h[0]]);c=c+l*w*.2;z=float(ground(np.array([c[0]]),np.array([c[1]]))[0])+.85;v=eye[:2]-c;v/=np.linalg.norm(v);front=h@v;sd=np.array([-v[1],v[0]]);R_=.17 if front>0 else .12
            for q in(-.65,.65): o=c+l*q+h*(2.1 if front>0 else -2.1);V+=[np.r_[o-sd*R_,z-R_],np.r_[o+sd*R_,z-R_],np.r_[o+sd*R_,z+R_],np.r_[o-sd*R_,z+R_]];M.append(0 if front>0 else 1)
        s.o.data.vertices.foreach_set('co',np.array(V,'f4').ravel());s.o.data.polygons.foreach_set('material_index',np.array(M,'i4'));s.o.data.update()

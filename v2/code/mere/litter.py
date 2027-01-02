"""litter.py - what lies on an old pavement in December, close enough to count: ginkgo blades that dried and curled along their own veins, crumbs, twigs, sand in the joints.
A blade is a developable cone: stiff veins leave one point, the tissue between them can only fold. Every leaf is dropped on its own convex hull and comes to rest where gravity would leave it."""
from street import *
from close import tube
from shade import lattice
def dry_fans(n,rng,size,dry,na=65,nr=20):
    """returns points (n,k,3), faces, uv; k = blade + stalk. dry 0..1 per leaf: how far it has curled"""
    a=np.linspace(-1,1,na);v=np.linspace(0,1,nr)**.8;ha=rng.uniform(.78,1.18,(n,1));dr=np.asarray(dry)[:,None];h=2./(na-1)*ha[:,0]
    K=rng.normal(0,1.,(n,1))+sum(rng.normal(0,1.15/k**.45,(n,1))*np.sin(k*2.1*a+rng.random((n,1))*6.28) for k in(1,2,3,5,8))
    for _ in range(4): K=K+rng.normal(0,1,(n,1))*(rng.random((n,1))<.65)*13.*np.exp(-((a-rng.uniform(-1,1,(n,1)))/rng.uniform(.025,.07,(n,1)))**2)      # sharp folds between two veins
    K=K*(.12+1.1*dr);m=na//2;D=np.empty((n,na,3));N=np.empty((n,na,3));T0=np.zeros((n,3));T0[:,0]=1;D0=np.zeros((n,3));D0[:,1]=1
    for sg,rg in((1,range(m,na)),(-1,range(m,-1,-1))):
        d,t=D0.copy(),T0.copy();nn=np.cross(d,t)
        for i in rg:
            D[:,i]=d;N[:,i]=nn;s_=(sg*h)[:,None];d2=d*np.cos(s_)+t*np.sin(s_);t2=-d*np.sin(s_)+t*np.cos(s_);k=K[:,i:i+1]*s_;d=d2;t=t2*np.cos(k)+nn*np.sin(k);nn=nn*np.cos(k)-t2*np.sin(k)
    f=1+.05*np.sin(a*6.3+rng.random((n,1))*6.28)+.03*np.sin(a*15+rng.random((n,1))*6.28)+.016*np.sin(a*33+rng.random((n,1))*6.28)+rng.normal(0,.007,(n,na))-.13*np.abs(a)**2.6-.10*np.abs(a)**9-EDGE*np.abs(a)**4.5
    f=f-np.exp(-(np.abs(a-rng.normal(0,.05,(n,1)))/rng.uniform(.03,.10,(n,1))))*rng.uniform(0,.55,(n,1))
    for _ in range(2): c=rng.uniform(-1,1,(n,1));w=rng.uniform(.04,.22,(n,1));f=f-(rng.random((n,1))<.16*(.3+dr))*np.clip((w-np.abs(a-c))/.05,0,1)*rng.uniform(.10,.45,(n,1))            # torn away along the veins
    b1=rng.normal(0,.55,(n,1))*(.25+dr);b2=(rng.normal(0,.9,(n,1))+sum(rng.normal(0,.8,(n,1))*np.sin(k*1.9*a+rng.random((n,1))*6.28) for k in(1,2,4)))*(.15+1.25*dr)
    vv=v[None,:,None];be=b1[:,None]*vv+b2[:,None]*np.clip(vv-.55,0,1)**1.4*3.2;be=be+(.10+.35*dr)[:,None]*np.sin(vv*5+rng.random((n,1,1))*6.28)*np.sin(a*4.+rng.random((n,1,1))*6.28);dv=np.diff(v,prepend=0.)[None,:,None]*f.clip(.15)[:,None]
    st=np.cos(be)[...,None]*D[:,None]+np.sin(be)[...,None]*N[:,None];P=np.cumsum(st*dv[...,None],1);wr=sum(q*np.sin(w*a+rng.random((n,1,1))*6.28+2.*np.sin(3*vv+rng.random((n,1,1))*6.28)) for w,q in((17,.010),(29,.007),(47,.004)))*vv*(.35+1.3*dr)[:,None];P=P+wr[...,None]*N[:,None]
    L=np.asarray(size)[:,None,None];P=P.reshape(n,-1,3)*L;i=np.arange(na*nr).reshape(nr,na);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);uv=np.stack([np.tile(a,nr),np.repeat(v,na)],1)
    q=11;t=np.linspace(0,1,q);ln=rng.uniform(.65,1.15,(n,1));c1,c2=rng.normal(0,.55,(n,1)),rng.normal(0,.55,(n,1));g1=c1*t+c2*t*t;g2=rng.normal(0,.45,(n,1))*t+rng.normal(0,.6,(n,1))*t*t*dr;dirs=np.stack([np.sin(g1)*np.cos(g2),-np.cos(g1)*np.cos(g2),np.sin(g2)],-1);ax=np.cumsum(dirs*(ln/(q-1))[...,None],1);ax-=ax[:,:1]
    w=(.017-.006*np.sin(t*3.1)+.008*np.clip(t-.88,0,1)*8);e=np.arange(5)*2*np.pi/5;up=np.array([0,0,1.]);sx=np.cross(dirs,up);sx/=np.linalg.norm(sx,axis=-1,keepdims=True).clip(1e-6);sy=np.cross(sx,dirs);S=(ax[:,:,None]+(sx[:,:,None]*np.cos(e)[:,None]+sy[:,:,None]*np.sin(e)[:,None])*w[None,:,None,None]).reshape(n,-1,3)*L;j=np.arange(5*q).reshape(q,5)+na*nr;F2=np.stack([j[:-1],np.roll(j[:-1],-1,1),np.roll(j[1:],-1,1),j[1:]],-1).reshape(-1,4)
    return np.concatenate([P,S],1),np.concatenate([F,F2]),np.concatenate([uv,np.tile([[0,-.2]],(5*q,1))])
VE,RO=1.,0.
NERVE=[False]                                                                                 # leaves a hand's breadth from the eye: every vein a hair of the same width, twice as many at the rim, hardly raised
LIFE,EDGE=0.,0.                                                                             # LIFE: streaks between the veins, a thicker green-tinged base, a scorched margin on some leaves; EDGE: how far the shoulders of the fan are rounded off
#                                                                               # how strongly the veins show against the light; extra roughness of the skin
def m_dry():
    """thin dead tissue: forking veins, a paler underside, browning that creeps in from the rim"""
    g=NT('dryleaf');M=g.math;vc=g('VertexColor',_set={'layer_name':'Col'});c,dr=vc.outputs[0],vc.outputs[1];s=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);u,v=s.outputs[0],s.outputs[1];ge=g('NewGeometry');P=ge.outputs['Position'];ir=ge.outputs['Random Per Island'];fr=lambda k:M('FRACT',M('MULTIPLY',ir,k))
    uu=M('ADD',M('MULTIPLY',u,1.),M('MULTIPLY',ir,7.));w=g.noise(g('CombineXYZ',X=M('MULTIPLY',uu,6.),Y=M('MULTIPLY',v,2.2)),1.,3);w2=g.noise(g('CombineXYZ',X=M('MULTIPLY',uu,24.),Y=M('MULTIPLY',v,1.5)),1.,2);ph=M('ADD',u,M('MULTIPLY',M('SUBTRACT',w,.5),.05));ln=lambda N:g.ramp(M('ABSOLUTE',M('SINE',M('MULTIPLY',ph,math.pi*N))),.34,.04);lv=M('ADD',v,M('MULTIPLY',M('SUBTRACT',w2,.5),.45))
    if NERVE[0]: ln=lambda N:g.ramp(M('ABSOLUTE',M('SINE',M('MULTIPLY',ph,math.pi*N))),min(.0078*N,.97),min(.0040*N,.60))
    ve=M('MAXIMUM',ln(14.),M('MAXIMUM',M('MULTIPLY',ln(28.),g.ramp(lv,.24,.32)),M('MULTIPLY',ln(56.),g.ramp(lv,.52,.62))));n1,n2=g.noise(P,48.,5,.65),g.noise(P,210.,4,.65)
    if NERVE[0]: ve=M('MAXIMUM',ve,M('MULTIPLY',ln(112.),g.ramp(lv,.70,.80)))
    c=g.mix(1.,c,g.mix(g.ramp(n1,.3,.7),(.74,.70,.62),(1.14,1.12,1.12)),'MULTIPLY');thr=M('SUBTRACT',M('SUBTRACT',1.14,M('MULTIPLY',dr,.62)),M('MULTIPLY',fr(7.7),.16));rim=g.ramp(M('ADD',v,M('ADD',M('MULTIPLY',M('SUBTRACT',n1,.5),.55),M('MULTIPLY',M('SUBTRACT',n2,.5),.22))),thr,M('ADD',thr,.16));spot=M('MULTIPLY',g.ramp(n2,.64,.70),g.ramp(M('ADD',dr,fr(3.3)),.7,1.5));br=g.mix(n1,(.085,.040,.018),(.30,.170,.070));c=g.mix(M('MULTIPLY',M('MAXIMUM',rim,spot),.86),c,br)
    if LIFE:
        L_=LIFE;q1=g.noise(g('CombineXYZ',X=M('MULTIPLY',uu,12.),Y=M('MULTIPLY',v,.8)),1.,3,.6);q2=g.noise(g('CombineXYZ',X=M('MULTIPLY',uu,38.),Y=M('MULTIPLY',v,1.1)),1.,2,.5);lo=lambda k:tuple(1-L_*k*q for q in(.9,1.,1.15));hi_=lambda k:tuple(1+L_*k*q for q in(1.,1.,.6))
        c=g.mix(1.,c,g.mix(g.ramp(q1,.32,.68),lo(.30),hi_(.12)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(q2,.32,.68),lo(.26),hi_(.10)),'MULTIPLY');c=g.mix(g.ramp(v,.0,.50),g.mix(1.,c,lo(.34),'MULTIPLY'),c)
        gr_=M('MULTIPLY',g.ramp(fr(9.7),.50,1.),M('MULTIPLY',g.ramp(M('ADD',v,M('MULTIPLY',M('SUBTRACT',q1,.5),.5)),1.0,.15),min(1.,.85*L_)));c=g.mix(gr_,c,g.mix(1.,c,(.60,.98,.80),'MULTIPLY'))
        rr_=fr(4.1);e0=M('SUBTRACT',1.03,M('MULTIPLY',rr_,.17));mg=M('MULTIPLY',g.ramp(M('ADD',v,M('ADD',M('MULTIPLY',M('SUBTRACT',n1,.5),.34),M('MULTIPLY',M('SUBTRACT',q2,.5),.16))),M('SUBTRACT',e0,.05),M('ADD',e0,.04)),g.ramp(rr_,.30,.62));c=g.mix(M('MULTIPLY',mg,.80),c,g.mix(n2,(.13,.060,.024),(.36,.20,.075)))
    c=g.mix(M('MULTIPLY',ve,.55),c,g.mix(1.,c,(.70,.62,.52),'MULTIPLY'));top=c;c=g.mix(M('MULTIPLY',ge.outputs['Backfacing'],.45),c,g.mix(.5,c,(.46,.38,.20)));stk=M('LESS_THAN',v,-.05);c=g.mix(stk,c,(.34,.235,.085))
    b=g('BsdfPrincipled',Base_Color=c,Roughness=M('ADD',.44+RO,M('MULTIPLY',dr,.25)),Normal=g.bump(M('ADD',M('MULTIPLY',ve,.6),M('ADD',M('MULTIPLY',n2,1.6),M('MULTIPLY',g.noise(P,700.,2),.4))),.00030 if not NERVE[0] else .00007));b.inputs['Specular IOR Level'].default_value=.38-.8*RO
    t=g('BsdfTranslucent',Color=g.mix(1.,g.mix(M('MULTIPLY',ve,min(1.,.7*VE)),top,g.mix(1.,top,tuple(max(.05,1-(1-q)*VE) for q in(.42,.36,.30)),'MULTIPLY')),(1.30,1.08,.55),'MULTIPLY'));m=g('MixShader');g.put(m.inputs[0],M('MULTIPLY',M('SUBTRACT',1.,stk),M('SUBTRACT',.56,M('MULTIPLY',dr,.24))));g.put(m.inputs[1],b);g.put(m.inputs[2],t)
    vo=g('TexVoronoi',Vector=P,Scale=95.);hole=M('MULTIPLY',M('LESS_THAN',M('ADD',vo.outputs['Distance'],M('MULTIPLY',M('SUBTRACT',n2,.5),.35)),.17),M('MULTIPLY',M('LESS_THAN',g('SeparateColor',i0=vo.outputs['Color']).outputs[0],M('MULTIPLY',dr,.20)),M('GREATER_THAN',v,.2)));z=g('MixShader');g.put(z.inputs[0],hole);g.put(z.inputs[1],m);g.put(z.inputs[2],g('BsdfTransparent'));return g.done(z)
def settle(P,r):
    """a rigid thing let go above a floor: which three points does it end up standing on? returns rotated points (floor at z=0) and the rotation"""
    from scipy.spatial import ConvexHull
    c=P.mean(0);H=ConvexHull(P);A=[];tri=P[H.simplices];nv=H.equations[:,:3];ar=.5*np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    p=c-nv*((c-tri[:,0])*nv).sum(1,keepdims=True);e0,e1,e2=tri[:,1]-tri[:,0],tri[:,2]-tri[:,0],p-tri[:,0];d00,d01,d11,d20,d21=(e0*e0).sum(1),(e0*e1).sum(1),(e1*e1).sum(1),(e2*e0).sum(1),(e2*e1).sum(1);q=d00*d11-d01*d01;q=np.where(np.abs(q)<1e-18,1e-18,q);y,z=(d11*d20-d01*d21)/q,(d00*d21-d01*d20)/q;ok=(y>-.02)&(z>-.02)&(y+z<1.02);w=np.where(ok,ar/np.abs(((c-tri[:,0])*nv).sum(1)).clip(1e-4),0);w=w if w.sum()>0 else ar;i=r.choice(len(w),p=w/w.sum())
    n=-nv[i];a=r.random()*6.28;x=np.cross([math.cos(a),math.sin(a),.31],n);x/=np.linalg.norm(x);R_=np.stack([x,np.cross(n,x),n]);return R_
class Floor:
    """height map of the finished stones; what has landed becomes floor for what lands later"""
    def __init__(s,names,lo,hi,step=.004):
        from mathutils.bvhtree import BVHTree
        dg=bpy.context.evaluated_depsgraph_get();B=[BVHTree.FromObject(bpy.data.objects[n],dg) for n in names if n in bpy.data.objects];s.lo=np.array(lo);s.h=step;s.n=np.ceil((np.array(hi)-s.lo)/step).astype(int)+1;s.Z=np.empty(s.n)
        for i in range(s.n[0]):
            for j in range(s.n[1]):
                x,y=s.lo+np.array([i,j])*step;xy=W2(x,y);z0=float(profile_z(x,y));z=[q[0].z for q in(b.ray_cast((xy[0],xy[1],z0+.2),(0,0,-1),.4) for b in B) if q[0]];s.Z[i,j]=max(z) if z else z0
        print('floor',s.n,flush=True)
    def ij(s,xy): q=np.stack([xy@EX,xy@EN],-1);k=np.rint((q-s.lo)/s.h).astype(int);return np.clip(k[...,0],0,s.n[0]-1),np.clip(k[...,1],0,s.n[1]-1)
    def at(s,xy): i,j=s.ij(xy);return s.Z[i,j]
    def drop(s,P,xy,add=True,q=96):
        """points around their own origin, already turned; lean them with the ground under them and lower until they touch"""
        P=P+np.r_[xy,0];z=s.at(P[:,:2]);k=np.argsort(P[:,2])[:max(6,len(P)//25)];A=np.c_[P[k,:2]-xy,np.ones(len(k))];g=np.linalg.lstsq(A,z[k],rcond=None)[0];g[:2]=np.clip(g[:2],-.35,.35);P[:,2]+=(P[:,:2]-xy)@g[:2];d=np.percentile(z-P[:,2],q);P[:,2]+=d+.0002
        if add: i,j=s.ij(P[:,:2]);np.maximum.at(s.Z,(i,j),np.minimum(P[:,2]+.0004,s.Z[i,j]+.018))
        return P
def strew(fl,xy,seed,name='near_leaves',size=(.044,.008),dry=None,flat=1.,tint=1.):
    import assets;r=np.random.default_rng(seed);n=len(xy);dry=r.beta(1.5,1.9,n) if dry is None else dry;L,F,uv=dry_fans(n,r,r.normal(*size,n).clip(.024,.060),dry);L=L*np.array([1,1,flat]);k=L.shape[1];V=np.empty_like(L)
    for i in np.argsort(-dry)[::-1]: Q=L[i]-L[i,:-55].mean(0);R_=settle(Q[::3],r);V[i]=fl.drop(Q@R_.T,xy[i])
    C=assets.palette(n,r,.05,0.);w=np.clip((dry-.45)/.5,0,1)[:,None]*r.uniform(.35,1.,(n,1));C=C*(1-w)+w*np.array([.40,.255,.105])*r.uniform(.6,1.25,(n,1));C=np.c_[C*r.uniform(.8,1.08,(n,1))*np.asarray(tint),dry];mesh(name,V.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*k).reshape(-1,4),m_dry(),uv=np.broadcast_to(uv[F],(n,)+uv[F].shape).reshape(-1,4,2),col=np.repeat(C,len(F),0),smooth=True);print('strewn',n,flush=True)
def crumbs(fl,xy,seed,name='crumbs'):
    r=np.random.default_rng(seed);n=len(xy);g=np.stack(np.meshgrid([-1,0,1],[-1,0,1],indexing='ij'),-1).reshape(-1,2).astype(float);s=r.lognormal(-5.75,.45,n).clip(.0012,.0085);p=g[None]*(1+0*s[:,None,None])+r.normal(0,.28,(n,9,2));z=r.normal(0,.35,(n,1))*p[...,0]**2+r.normal(0,.35,(n,1))*p[...,1]*p[...,0]+r.normal(0,.10,(n,9));P=np.stack([p[...,0],p[...,1]*r.uniform(.4,1,(n,1)),z],-1)*s[:,None,None]*.5;a=r.random(n)*6.28;c,q=np.cos(a),np.sin(a);t=r.normal(0,.35,n);P=np.stack([P[...,0]*c[:,None]-P[...,1]*q[:,None],P[...,0]*q[:,None]+P[...,1]*c[:,None],P[...,2]+P[...,0]*t[:,None]],-1);P[...,:2]+=xy[:,None];P[...,2]+=(fl.at(xy)-P[...,2].min(1)+.0001)[:,None]
    i=np.arange(9).reshape(3,3);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);C=np.array([(.42,.27,.08),(.22,.12,.05),(.10,.055,.03),(.50,.37,.16)])[r.integers(0,4,n)]*r.uniform(.6,1.2,(n,1));uv=np.tile(g[F]*.05+np.array([0,.5]),(n,1,1));mesh(name,P.reshape(-1,3),(F[None]+np.arange(n)[:,None,None]*9).reshape(-1,4),bpy.data.materials.get('dryleaf') or m_dry(),uv=uv,col=np.repeat(np.c_[C,np.full(n,.6)],len(F),0),smooth=True)
def twigs(fl,xy,seed):
    r=np.random.default_rng(seed);V,F=[],[];m=0
    for q in xy:
        L=r.uniform(.018,.085);a=r.random()*6.28;t=np.linspace(0,1,12);w=np.cumsum(r.normal(0,.0011,12));P=np.stack([t*L,w-w[0]-t*(w[-1]-w[0])+r.normal(0,.12)*L*4*t*(1-t),0*t],1);P=np.stack([P[:,0]*math.cos(a)-P[:,1]*math.sin(a),P[:,0]*math.sin(a)+P[:,1]*math.cos(a),0*t],1)+np.r_[q,0];R_=r.uniform(.0006,.0017);z=fl.at(P[:,:2]);A=np.c_[t,np.ones(12)];c=np.linalg.lstsq(A,z,rcond=None)[0];P[:,2]=A@c+np.max(z-A@c)*.8+R_;v,f=tube(P,R_*(1-.4*t)*(1+r.normal(0,.09,12)),7);V.append(v);F.append(f+m);m+=len(v)
    g=NT('twiglet');p=g('NewGeometry').outputs['Position'];mesh('twiglets',np.concatenate(V),np.concatenate(F),g.done(g('BsdfPrincipled',Base_Color=g.mix(g.noise(p,420.,4,.6),(.050,.036,.026),(.24,.185,.13)),Roughness=.9,Normal=g.bump(g.noise(p,600.,3),.0006))),smooth=True)
def bed(lo,hi,base,z=-.0085,step=.0035):
    """sand trodden into the joints"""
    s,m=np.arange(lo[0],hi[0],step),np.arange(lo[1],hi[1],step);A,B=np.meshgrid(s,m,indexing='ij');xy=W2(A.ravel(),B.ravel());h=base(A,B)+z+.0034*lattice(A,B,17.,11)+.0016*lattice(A,B,70.,12);i=np.arange(A.size).reshape(A.shape);g=NT('sandbed');M=g.math;P=g('NewGeometry').outputs['Position'];vo=g('TexVoronoi',Vector=P,Scale=820.);k=g('SeparateColor',i0=vo.outputs['Color']);c=g.mix(k.outputs[0],(.060,.047,.034),(.30,.255,.19));c=g.mix(M('GREATER_THAN',k.outputs[1],.93),c,(.52,.49,.43));c=g.mix(g.ramp(g.noise(P,38.,5,.65),.42,.62,0,.8),c,(.050,.040,.028))
    mesh('sandbed',np.c_[xy,h.ravel()],np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.95,Normal=g.bump(M('ADD',M('MULTIPLY',vo.outputs['Distance'],-1.),M('MULTIPLY',g.noise(P,1400.,2),.4)),.0011))),smooth=True)
def glow(o,f,tint=(1.25,1.05,.8),sat=1.,val=1.):
    """leaf tissue lets the low sun through: mix a translucent layer under the photographed colour"""
    for m in o.data.materials:
        t=m.node_tree;b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None);ou=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not b or not ou: continue
        q=b.inputs['Base Color'];h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val
        if q.is_linked: t.links.new(q.links[0].from_socket,h.inputs['Color'])
        else: h.inputs['Color'].default_value=q.default_value
        t.links.new(h.outputs[0],q);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1.;t.links.new(h.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*tint,1);l=t.nodes.new('ShaderNodeBsdfTranslucent');t.links.new(x.outputs[2],l.inputs['Color']);k=t.nodes.new('ShaderNodeMixShader');no=t.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=38.;no.inputs['Detail'].default_value=4.;ge=t.nodes.new('ShaderNodeNewGeometry');t.links.new(ge.outputs['Position'],no.inputs['Vector']);mr=t.nodes.new('ShaderNodeMapRange');mr.interpolation_type='SMOOTHSTEP';t.links.new(no.outputs[0],mr.inputs[0]);[setattr(mr.inputs[i_],'default_value',q_) for i_,q_ in((1,.36),(2,.66),(3,f*.6),(4,min(1.,f*1.6)))];t.links.new(mr.outputs[0],k.inputs[0]);t.links.new(b.outputs[0],k.inputs[1]);t.links.new(l.outputs[0],k.inputs[2]);t.links.new(k.outputs[0],ou.inputs[0])
def scan(uid,l,fl,xy,r,name,stand=False,yaw=None,sink=0.,lit=None):
    """a photographed thing set down: standing on its own foot, or dropped and left as it fell"""
    from basin import oglb
    o=oglb(uid,l=l,name=name) if name not in _S else bpy.data.objects.new(name,_S[name][0]);v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)
    if name not in _S:
        _S[name]=(o.data,l)
        if lit: glow(o,*lit)
    else: bpy.context.scene.collection.objects.link(o)
    from mathutils import Matrix
    k=l/_S[name][1];v=v*k;c=v.mean(0) if not stand else np.zeros(3);R_=np.eye(3)
    if stand: a=yaw if yaw is not None else r.random()*6.28;R_=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]])
    else: R_=settle((v-c)[r.choice(len(v),min(len(v),2500),replace=False)],r)
    Q=(v-c)@R_.T;sub=Q[::max(1,len(Q)//6000)];z=fl.at(sub[:,:2]+xy)-sub[:,2];d=np.percentile(z,99.3)-sink;M_=np.eye(4);M_[:3,:3]=R_*k;M_[:3,3]=np.r_[xy,d]-R_@c;o.matrix_world=Matrix(M_.tolist());i,j=fl.ij(sub[:,:2]+xy);np.maximum.at(fl.Z,(i,j),np.minimum(sub[:,2]+d,fl.Z[i,j]+(.05 if not stand else 9.)));return o
def stir(o,pivot,wind,t0,n=125,amp=.10,slide=.03,turn=.25,seed=1):
    """a stiff dry leaf in the draught: it rocks on its rim, lifts, shuffles a little and stays"""
    from mathutils import Matrix,Vector,Quaternion
    r=np.random.default_rng(seed);ph=r.random(3)*6.28;W=Vector((float(wind[0]),float(wind[1]),0.)).normalized();ax=Vector((0,0,1)).cross(W);M0=o.matrix_world.copy();o.rotation_mode='QUATERNION';pv=Vector([float(q) for q in pivot]);prev=None
    for f in range(-2,n):
        t=f/24;u=t-t0;g=(1-math.exp(-max(u,0)*7))*math.exp(-max(u-.35,0)*2.1) if u>0 else 0.;e=.10+g;th=amp*e*(.55+.45*math.sin(2*math.pi*2.9*t+ph[0]))*(.7+.3*math.sin(2*math.pi*5.1*t+ph[1]))+.012*math.sin(2*math.pi*7.3*t+ph[2])*g;k=max(0.,min(1.,u/.55));k=k*k*(3-2*k)
        D=Matrix.Translation(pv+W*slide*k+Vector((0,0,.0006*g)))@Matrix.Rotation(turn*k+.02*math.sin(11*t)*g,4,'Z')@Matrix.Rotation(max(th,0.),4,ax)@Matrix.Translation(-pv);a,q,s=(D@M0).decompose()
        if prev and prev.dot(q)<0: q.negate()
        prev=q.copy();o.location=a;o.rotation_quaternion=q;o.scale=s;o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_quaternion',frame=f)
_S={}

"""sip.py - at the edge of the reflecting pool below the three pagodas. A bird looks at a thing with one eye: it cocks its head, and out of the dark water its own face looks back -
a green cheek, a small dark beak, one eye in a white ring. It pecks, the face breaks into rings; then the head goes up and there are the towers, twice, the lower ones trembling."""
import film as f
from film import *
from close import ease,m_leafhi
import bird
from scipy.special import j0
TW=np.array([-954.,1247.]);VH=math.radians(280.);FW=np.array([math.sin(VH),math.cos(VH)]);SA=226.
NEAR=bool(int(os.environ.get('NEAR','0')))                                                   # the first 66 frames look down into the water at the bird's own feet: set up at the origin, where a number still tells a hundredth of a millimetre from the next
E1=TW-FW*215.;E0=np.zeros(2) if NEAR else E1;POOL=(E0[0]-69.7,E0[1]-51.7,E0[0]+.030,E0[1]+44.3)                                            # west, south, east, north edge of the water; the eye hangs three centimetres out over it
HOLE=(-832.,1138.,-722.,1274.)
def inpool(x,y,m=0.): return (x>POOL[0]-m)&(x<POOL[2]+m)&(y>POOL[1]-m)&(y<POOL[3]+m)
def m_pool():
    """black-lined and still: what it shows is what stands over it. A breath of wind far out, none under the bank"""
    g=NT('pool');M=g.math;p=g('NewGeometry').outputs['Position'];L=g('LightPath').outputs['Ray Length'];n=g('TexNoise',_set={'noise_dimensions':'4D'},Vector=g.scale(p,(5.,5.,1.)),Scale=1.,Detail=4.,Roughness=.55);n.name='W4';far=g.ramp(L,.03,.25);h=M('MULTIPLY',n.outputs[0],M('MULTIPLY',far,.0011 if NEAR else g.ramp(g.noise(g.scale(p,(.30,.11,1.)),1.,3,.55,.6),.42,.66,.00013,.00125)))              # the breeze touches the water in lanes; between them it is a mirror
    d=g('BsdfPrincipled',Base_Color=(.0012,.0016,.0013),Roughness=0.,Normal=g.bump(h,1.,1.));d.inputs['IOR'].default_value=1.72;return g.done(d)
class Pool:
    """the skin of the water round the place where the beak will touch: rings from the exact solution for a small blow on deep water, gravity and surface tension together"""
    def __init__(s,at,lv,blows):
        rg=np.random.default_rng(3);s.bk=[(k,th,rg.random()*6.28,q) for k,th,q in zip(np.exp(rg.uniform(np.log(18),np.log(160),26)),rg.uniform(0,6.28,26),rg.uniform(.4,1.2,26))]
        s.at=np.asarray(at,float);s.lv=lv;ed=2*(POOL[2]-s.at[0]);s.blows=[*blows,*[(a,ed-b,c,d*.8,e*1.15) for a,b,c,d,e in blows]]                    # every ring comes back once from the stone edge
        def axis(lo,hi):
            """fine round the beak, wider and wider outwards"""
            q=[0.];h=.0013
            while q[-1]<120: d=q[-1];h=.0013 if d<.15 else min(.0013+.012*(d-.15),9e9) if d<.7 else h*1.10;q.append(d+h)
            q=np.array(q);q=np.r_[-q[:0:-1],q];return np.r_[lo,q[(q>lo+.0006)&(q<hi-.0006)],hi]
        x=axis(POOL[0]-s.at[0],POOL[2]-s.at[0]);y=axis(POOL[1]-s.at[1],POOL[3]-s.at[1]);X,Y=np.meshgrid(x,y);s.X,s.Y=X+s.at[0],Y+s.at[1];s.R=np.hypot(X,Y);i=np.arange(X.size).reshape(X.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);print('pool',X.shape)
        s.k=np.linspace(8.,1500.,420);s.w=np.sqrt(9.81*s.k+7.3e-5*s.k**3);s.o=mesh('pool',s.pts(-9.),F,m_pool(),smooth=True)
    def height(s,X,Y,t):
        R_=np.hypot(X-s.at[0],Y-s.at[1]);z=np.zeros_like(X);fade=np.clip((.62-R_)/.25,0,1)
        for t0,dx,dy,am,ra in s.blows:
            if t<=t0: continue
            S=s.k**2*np.exp(-(s.k*ra)**2/4);S=S/(S.sum());q=S*np.cos(s.w*(t-t0))*np.exp(-2*1.6e-6*s.k**2*(t-t0));r=np.linspace(0,1.0,2600);prof=(j0(np.outer(r,s.k))*q).sum(1)*am;d=np.hypot(X-s.at[0]-dx,Y-s.at[1]-dy);z+=np.interp(d,r,prof)
        for k,th,ph,q in s.bk: z+=q*.0022/k*np.cos(k*(X*math.cos(th)+Y*math.sin(th))-math.sqrt(9.81*k+7.3e-5*k**3)*t+ph)
        return z*fade
    def pts(s,t): return np.stack([s.X,s.Y,s.lv+s.height(s.X,s.Y,t)],-1).reshape(-1,3)
    def carry(s,o,k,t,off):
        """a leaf lies on the skin of the water: it tilts with the wave under it, bends a little, and is never cut by it. Far from the origin numbers are coarse, so there it lies a millimetre and a half higher"""
        if not hasattr(s,'rest'): v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);s.rest=v.reshape(-1,k,3).astype('f8')
        v=s.rest.copy();X,Y=v[...,0]+off[0],v[...,1]+off[1];h=s.height(X,Y,t);x=X-X.mean(1,keepdims=True);y=Y-Y.mean(1,keepdims=True);m=h.mean(1,keepdims=True);q=h-m;xx,yy,xy,xq,yq=[(i*j).sum(1,keepdims=True) for i,j in((x,x),(y,y),(x,y),(x,q),(y,q))];D=xx*yy-xy*xy+1e-18;f_=m+(xq*yy-yq*xy)/D*x+(yq*xx-xq*xy)/D*y;res=h-f_;w=f_+.45*res;w+=np.maximum((h-w).max(1,keepdims=True),0)
        v[...,2]+=w+(.0002 if NEAR else .0015);o.data.vertices.foreach_set('co',v.astype('f4').ravel());o.data.update()
    def update(s,t):
        s.o.data.vertices.foreach_set('co',s.pts(t).astype('f4').ravel());s.o.data.update()
        for n in bpy.data.materials['pool'].node_tree.nodes:
            if n.name.startswith('W4'): n.inputs['W'].default_value=t*.35
def worn(g,p,n,n2,b):
    """what people and seasons did to the lawn: a path trodden along the water, bare earth round it, straw-coloured and dark green quarters"""
    s=g('SeparateXYZ',Vector=p);X,Y=s.outputs[0],s.outputs[1];M=lambda o,a,c=None:g.math(o,a,c) if c is not None else g.math(o,a)
    b=g.mix(g.ramp(g.noise(p,.09,4,.6),.42,.62),b,g.mix(n2,(.035,.050,.016),(.075,.082,.026)));b=g.mix(g.ramp(g.noise(g.scale(p,(1.,1.,1.)),.055,3,.6),.50,.66),b,g.mix(n2,(.16,.125,.060),(.25,.20,.100)))
    w=M('ADD',M('MULTIPLY',M('SINE',M('MULTIPLY',Y,.11)),1.3),M('MULTIPLY',n,1.6));d=M('ABSOLUTE',M('ADD',M('SUBTRACT',X,POOL[0]-7.2),w));return g.mix(g.ramp(M('ADD',d,M('MULTIPLY',n2,.9)),.75,1.45),g.mix(n2,(.20,.165,.110),(.31,.265,.185)),b)
def bank(lv):
    """lawn, a flagged path and the granite edge; it meets the ground of the slope outside the excavation"""
    x=np.unique(np.r_[np.arange(HOLE[0]-22,HOLE[2]+22.1,2.),POOL[0]-.45,POOL[2]+.45,POOL[0],POOL[2]]);y=np.unique(np.r_[np.arange(HOLE[1]-22,HOLE[3]+22.1,2.),POOL[1]-.45,POOL[3]+.45,POOL[1],POOL[3]]);X,Y=np.meshgrid(x,y);d=np.maximum(np.maximum(POOL[0]-X,X-POOL[2]),np.maximum(POOL[1]-Y,Y-POOL[3])).ravel();z=np.full(X.size,lv) if NEAR else ground(X.ravel(),Y.ravel());k=ease_(d,5.,20.);Z=(lv+.02)*(1-k)+(z+.10)*k;w=len(x);i=np.arange(X.size).reshape(X.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);c=np.stack([X.ravel(),Y.ravel()],1)[F].mean(1);F=F[~inpool(c[:,0],c[:,1])]
    g=NT('bank');p=g('NewGeometry').outputs['Position'];n=g.noise(p,.35,5,.65);n2=g.noise(p,9.,4,.7);b=g.mix(n,(.050,.062,.018),(.120,.105,.040));b=g.mix(g.ramp(n2,.5,.72),b,(.15,.12,.055));b=b if NEAR else worn(g,p,n,n2,b);mesh('bank',np.c_[c0(X),c0(Y),Z],F,g.done(g('BsdfPrincipled',Base_Color=b,Roughness=.95,Normal=g.bump(n2,.05))))
    V=[];Q=[];r=np.random.default_rng(6);x0,y0,x1,y1=POOL
    def slab(a,b,c_,d_): h=lv+.026+r.uniform(-.002,.002);n_=len(V)*8;V.append([(a,b,lv-.5),(c_,b,lv-.5),(c_,d_,lv-.5),(a,d_,lv-.5),(a,b,h),(c_,b,h),(c_,d_,h),(a,d_,h)]);Q.extend([[n_+j for j in q] for q in((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
    for a in np.arange(x0-.45,x1+.45,1.2) if NEAR else (): slab(a+.003,y0-.45,min(a+1.197,x1+.45),y0);slab(a+.003,y1,min(a+1.197,x1+.45),y1+.45)
    for b in np.arange(y0,y1,1.2):
        if NEAR: slab(x0-.45,b+.003,x0,min(b+1.197,y1))
        slab(x1,b+.003,x1+.45,min(b+1.197,y1))
    from bai import scan;g=NT('granite');p=g('NewGeometry').outputs['Position'];n=g.noise(p,90.,5,.7);n2=g.noise(p,3.,4,.6);mesh('coping',np.array(V).reshape(-1,3),Q,g.done(g('BsdfPrincipled',Base_Color=g.mix(1.,g.mix(n,(.23,.22,.20),(.44,.42,.39)),g.mix(n2,(.6,.6,.56),(1.1,1.08,1.03)),'MULTIPLY'),Roughness=.8,Normal=g.bump(n,.004))))
ease_=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));c0=lambda q:np.asarray(q).ravel()
def glow(objs,e,az):
    """the low sun comes back up from the water and lights the bird from below; the picture tracer does not follow that path by itself. Fresnel gives a fifth of the beam"""
    from mathutils import Vector
    l=bpy.data.lights.new('upsun','SUN');l.energy=1.;l.color=(1.,.87,.54);l.angle=math.radians(3.);o=bpy.data.objects.new('upsun',l);bpy.context.scene.collection.objects.link(o);a=math.radians(az);el=math.radians(float(os.environ.get('GL','-50')));o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((math.sin(a)*math.cos(el),math.cos(a)*math.cos(el),math.sin(el))).to_track_quat('Z','Y')
    c=bpy.data.collections.new('own');[c.objects.link(q) for q in objs];o.light_linking.receiver_collection=c;o.light_linking.blocker_collection=c;l.energy=e;return l
def self_():
    """head, beak and shoulder in the space of a camera that sits in the left eye and looks out of it: forward is to the right of the frame, up stays up"""
    from mathutils import Matrix
    O=[bird.bill()]+bird.head();B=bird.torso();e=bird.EYE*[-1,1,1];nn=(e-bird.SK)/bird.AX**2;nn=bird.U(nn);z=-nn;x=bird.U(np.cross([0,1.,0],z));y=np.cross(z,x);M=np.stack([x,y,z]);T=Matrix([[*M[i],float(-(M@e)[i])] for i in range(3)]+[[0,0,0,1]])
    DN=Matrix.Translation((0,float(os.environ.get('DN','-.0008')),0))
    for q in B: q.data.transform(DN)
    for q in O+B: q.data.transform(T);q.visible_camera=False
    return O+B
def wet_leaf():
    """a ginkgo leaf from ten centimetres: a fan of hair-fine veins under a smooth skin, not a fluted shell"""
    m=m_leafhi()
    for n in m.node_tree.nodes:
        if n.type=='BUMP': n.inputs['Distance'].default_value*=.045
        if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-62.)<1e-3: n.inputs[1].default_value=196.
        if n.type=='BSDF_PRINCIPLED': n.inputs['Roughness'].default_value=.38
        if n.type=='MATH' and n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-2.2)<1e-3: n.inputs[1].default_value=16.                  # veins wander, meet and fork; nothing in a leaf is ruled
    return m
def strollers():
    """a few visitors on the far side: two walking together, someone taking a picture of the reflection, a couple further along"""
    from people import Person,ALL,line,dress
    A=[n for n in ALL if 'Child' not in n];L=[]
    for i,(az,d,to,st) in enumerate(((279.2,86.,(1.,.12),0),(278.7,86.8,(1.,.12),0),(283.4,77.5,None,100.),(271.6,82.,(-1.,.05),0),(272.3,82.6,(-1.,.05),0),(287.5,92.,(1.,-.2),0),(266.8,80.,None,96.))):
        a=math.radians(az);q=E0+d*np.array([math.sin(a),math.cos(a)]);nm=A[(i*7+3)%len(A)];sx='f' if 'Female' in nm else 'm';side=np.array([math.cos(a),-math.sin(a)])
        if to is None: yw=math.radians(st);kw=dict(at=q,yaw=math.pi/2-yw);cl='gestic_talk_neutral_02'
        else: D_=side*to[0]+np.array([math.sin(a),math.cos(a)])*to[1];kw=dict(path=line(q-D_*3,q+D_*9,.05,i),at=q,yaw=0.);cl='walk_stroll_01'
        L.append(dress(Person(nm,f'{sx}_{cl}',700+i,**kw),730+i))
    return L
def meadow(lv,n=52000):
    """the lawn on the far bank in early winter: tufts of green and straw, worn thin in places, longer where the mower does not reach; shrubs in front of the trees; leaves blown into it"""
    from lib import instances,NT,mesh;r=np.random.default_rng(14);g=NT('sward');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];c=g.mix(1.,c,g.mix(g.noise(g('ObjectInfo').outputs['Location'],.16,4,.6),(.62,.70,.55),(1.35,1.22,1.05)),'MULTIPLY');d=g('BsdfPrincipled',Base_Color=c,Roughness=.6);d.inputs['Specular IOR Level'].default_value=.25;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.2,1.15,.7),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=.4;g.put(m.inputs[1],d);g.put(m.inputs[2],t);mt=g.done(m);PR=[]
    for j in range(5):
        nb=(46,60,38,52,26)[j];h=r.uniform(.05,.13,nb)*(1,1.1,.9,1.6,2.6)[j];a=r.random(nb)*6.283;ro=.055*np.sqrt(r.random(nb));u=np.linspace(0,1,5)[None];le=r.uniform(.1,.9,(nb,1));b=a+r.normal(0,.7,nb);o=(ro[:,None]+0*u);x=o*np.cos(a)[:,None]+h[:,None]*le*u**1.8*np.cos(b)[:,None];y=o*np.sin(a)[:,None]+h[:,None]*le*u**1.8*np.sin(b)[:,None];z=h[:,None]*u*(1-.35*le*u)
        w=r.uniform(.0016,.0032,(nb,1))*(1-u**2.2*.92);tx,ty=-np.sin(b)[:,None]*w,np.cos(b)[:,None]*w;P=np.stack([x,y,z],-1);W=np.stack([tx,ty,0*tx],-1);V=np.stack([P-W,P+W],2).reshape(-1,3);q=np.arange(nb)[:,None]*10+np.arange(4)[None]*2;F=np.stack([q,q+1,q+3,q+2],-1).reshape(-1,4)
        dry=(r.random((nb,1,1))<.42)*1.;col=(np.array([.060,.088,.022])*(1-dry)+np.array([.25,.19,.085])*dry)*(.55+.60*u[...,None])*r.uniform(.75,1.25,(nb,1,1));col=np.repeat(col[:,:,None],2,2).reshape(-1,3).clip(0,1);PR.append(mesh(f'sward{j}',V,F,mt,col=col[F]))
    x=POOL[0]-.55-48*r.random(n)**1.25;y=r.uniform(POOL[1]-14,POOL[3]+20,n);dn=np.sin(x*.21+1.7*np.sin(y*.11))+np.sin(y*.17+x*.07)+r.normal(0,.5,n);k=dn>-1.3;x,y,dn=x[k],y[k],dn[k];dd=np.maximum(np.maximum(POOL[0]-x,x-POOL[2]),np.maximum(POOL[1]-y,y-POOL[3]));e=ease_(dd,5.,20.);z=(lv+.02)*(1-e)+(ground(x,y)+.10)*e-.012;w=np.where(dd<1.4,r.choice(5,len(x),p=[.15,.2,.1,.25,.3]),r.choice(5,len(x),p=[.34,.33,.25,.06,.02]))
    for j in range(5): k=w==j;instances(PR[j],np.stack([x[k],y[k],z[k]],1),r.random(k.sum())*6.283,r.lognormal(0,.22,k.sum())*1.15,f'sw{j}',tilt=.10,rng=r)
    n=9000;y=r.uniform(POOL[1]-2,POOL[3]+2,n);k=np.sin(y*.9+2*np.sin(y*.31))+np.sin(y*.23+1)+r.normal(0,.7,n)>-.95;y=y[k];n=len(y);x=POOL[0]+np.maximum(__import__('shore').wob(y-POOL[1],0.),.1)*r.uniform(-.2,1.1,n)-np.abs(r.normal(0,1.0,n));P_=np.stack([x,y,np.full(n,lv-.01)],1);w=r.random(n)<.6
    for j,q in((4,w),(3,~w)): instances(PR[j],P_[q],r.random(q.sum())*6.283,(r.lognormal(.72,.50,q.sum())*(1+.45*np.sin(y[q]*.61+1.3*np.sin(y[q]*.17)))).clip(.5,6.),f'sedge{j}',tilt=.22,rng=r)
    m=64;x=POOL[0]-r.uniform(9,40,m);y=r.uniform(POOL[1]-8,POOL[3]+14,m);k=np.sin(y*.21)+r.normal(0,.6,m)>-.1;x,y=x[k],y[k];plant(x,y,r.lognormal(-.10,.42,len(x)).clip(.45,2.1),dict(ever0=.34,ever1=.26,ever3=.28,rust0=.08,gold0=.04),33,'hedge',tilt=.08)
    m=230;x=POOL[0]-r.uniform(19.,27.,m)-3.*(r.random(m)<.3);y=r.uniform(POOL[1]-34,POOL[3]+34,m);k=np.sin(y*.17+1.)+np.sin(y*.071)+r.normal(0,.5,m)>-1.05;x,y=x[k],y[k];plant(x,y,r.lognormal(.66,.30,len(x)).clip(1.0,3.6),dict(ever0=.30,ever1=.24,ever2=.12,ever3=.24,rust0=.06,gold0=.04),34,'shrubs',tilt=.08);__import__('shore').lips(POOL,lv);print('lawn')
def floaters(lv,n=46):
    """a few ginkgo leaves the wind has carried over: thin boats, dry above, held flat by the water"""
    from litter import dry_fans
    if not NEAR: return drift(lv)
    r=np.random.default_rng(12);sz=r.uniform(.030,.042,n);v,F,uv=dry_fans(n,r,sz,np.clip(r.normal(.16,.10,n),.03,.5));k=v.shape[1];d=r.uniform(.6,1.,n);R=.22*(60./.22)**(r.random(n)**1.2);a=math.radians(90)-VH+r.normal(0,.55,n);x=E0[0]+R*np.cos(a);y=E0[1]+R*np.sin(a);t=r.random(n)*6.28;s=np.ones(n);az=math.radians(227);f_,g_=np.array([math.sin(az),math.cos(az)]),np.array([math.cos(az),-math.sin(az)])                    # two of them right under us: the eye rests on the leaf before it finds the face beneath
    for j,(u_,w_,t_) in enumerate(((.050,-.036,.7),(.082,.052,2.9),(-.004,.088,4.4))): x[j],y[j]=E0+f_*u_+g_*w_;t[j]=t_
    q=v-v.mean(1,keepdims=True);X=(q[...,0]*np.cos(t)[:,None]-q[...,1]*np.sin(t)[:,None])*s[:,None];Y=(q[...,0]*np.sin(t)[:,None]+q[...,1]*np.cos(t)[:,None])*s[:,None];Z=q[...,2]*s[:,None]*.05;Z=np.clip(Z-np.percentile(Z,55,axis=1)[:,None],0,.0005)+.00005
    ok=inpool(x,y,-.03);V=np.stack([x[:,None]+X,y[:,None]+Y,lv+Z],-1)[ok];m=len(V);F=np.asarray(F);G=(F[None]+np.arange(m)[:,None,None]*k).reshape(-1,F.shape[-1]);U_=np.asarray(uv);U_=np.broadcast_to(U_,(m,)+U_.shape[-2:]).reshape(-1,2) if U_.ndim==2 else U_[ok].reshape(-1,2);o_=mesh('floaters',V.reshape(-1,3),G,wet_leaf(),uv=U_[G],col=np.repeat((np.array([.66,.40,.035])*r.uniform(.72,1.1,(m,1))*np.stack([np.ones(m),r.uniform(.72,1.12,m),r.uniform(.5,2.,m)],1)).clip(0,1),k,0)[G],smooth=True);o_['k']=k;return o_
def drift(lv,n=88):
    """the same leaves seen along the surface, where their profile counts: some lie flat and wet, most have dried into shallow boats with raised rims, a few have one shoulder under water. The wind has raked them into loose rows"""
    from litter import dry_fans
    r=np.random.default_rng(41);sz=r.lognormal(math.log(.026),.24,n).clip(.014,.038);dry=np.where(r.random(n)<.72,r.uniform(.02,.10,n),r.uniform(.18,.55,n));v,F,uv=dry_fans(n,r,sz,dry);k=v.shape[1];R=1.35*(52./1.35)**(r.random(n)**.80);a=math.radians(90)-VH+r.normal(0,.50,n);x=E0[0]+R*np.cos(a);y=E0[1]+R*np.sin(a)
    row=np.array([.94,.34]);w=x*row[1]-y*row[0];q=np.minimum(.18*R,1.4);d=(np.round(w/(2.6*q))*2.6*q-w)*r.uniform(.2,.95,n)*(r.random(n)<.6);x+=d*row[1];y-=d*row[0]
    t=r.random(n)*6.283;q=v-v.mean(1,keepdims=True);Z=q[...,2];flat=dry<.12;hi=np.percentile(np.abs(Z),98,axis=1);Z=Z*np.minimum(1.,np.where(flat,.0011,r.uniform(.003,.0085,n))/hi)[:,None];Z=np.where((np.percentile(Z,95,axis=1)+np.percentile(Z,5,axis=1)<0)[:,None],-Z,Z)                                       # hollow side up: that is how they float
    Z=Z-np.percentile(Z,np.where(flat,50,34).mean(),axis=1)[:,None];Z=np.where(Z<0,Z*.12,Z);tl=np.where(r.random(n)<.22,np.radians(r.uniform(3,9,n)),0.);az=r.random(n)*6.283;Z=Z+(q[...,0]*np.cos(az)[:,None]+q[...,1]*np.sin(az)[:,None])*np.tan(tl)[:,None]
    X=q[...,0]*np.cos(t)[:,None]-q[...,1]*np.sin(t)[:,None];Y=q[...,0]*np.sin(t)[:,None]+q[...,1]*np.cos(t)[:,None];ok=inpool(x,y,-.03)&(np.hypot(x-E0[0],y-E0[1])>1.3);V=np.stack([x[:,None]+X,y[:,None]+Y,lv+Z],-1)[ok];m=len(V);F=np.asarray(F);G=(F[None]+np.arange(m)[:,None,None]*k).reshape(-1,F.shape[-1]);U_=np.asarray(uv);U_=np.broadcast_to(U_,(m,)+U_.shape[-2:]).reshape(-1,2) if U_.ndim==2 else U_[ok].reshape(-1,2)
    P_=np.array([[.56,.42,.100],[.50,.34,.080],[.40,.37,.105],[.33,.205,.070],[.17,.105,.055]]);C=P_[r.choice(5,m,p=[.18,.20,.14,.26,.22])]*r.uniform(.62,1.02,(m,1));rim=np.clip(np.hypot(q[...,0],q[...,1])[ok]/(sz[ok][:,None]*.95)-.45,0,1)[...,None]*r.uniform(0,.75,(m,1,1));C=C[:,None]*(1-rim)+np.array([.30,.15,.05])*rim;o_=mesh('floaters',V.reshape(-1,3),G,wet_leaf(),uv=U_[G],col=C.reshape(-1,3).clip(0,1)[G],smooth=True);o_['k']=k;print('drift',m);return o_
def specks(lv,n=300):
    """what lies on any pond: dust, pollen, a seed or two; it tells the eye where the surface is"""
    r=np.random.default_rng(77);R=.62*r.random(n)**1.1;a=r.random(n)*6.283;c=E0+np.stack([R*np.cos(a),R*np.sin(a)],1)+.018*np.sin(np.stack([a*7,a*5],1));k=c[:,0]<POOL[2]-.001;c=c[k];n=len(c);sz=np.clip(r.lognormal(-9.05,.55,n),.00006,.0006);m=7;t=np.arange(m)*2*np.pi/m;ph=r.random((n,1))*6.28;q=sz[:,None]*(1+.35*np.sin(2*t+ph)+.2*np.sin(3*t+ph*2));e=r.uniform(.35,1.,(n,1));u=q*np.cos(t);w=q*np.sin(t)*e;x=c[:,:1]+u*np.cos(ph)-w*np.sin(ph);y=c[:,1:]+u*np.sin(ph)+w*np.cos(ph)
    V=np.concatenate([np.stack([x,y,np.full_like(x,lv+.00016)],-1),np.stack([c[:,0],c[:,1],lv+.00016+sz*.5],-1)[:,None]],1).reshape(-1,3);b=np.arange(n)[:,None]*(m+1);i=np.arange(m)[None];F=np.stack([b+i,b+(i+1)%m,np.broadcast_to(b+m,(n,m))],-1).reshape(-1,3);col=np.array([[.20,.165,.085],[.10,.075,.045],[.25,.235,.20],[.05,.04,.025]])[r.choice(4,n,p=[.35,.3,.2,.15])];g=NT('speck');return mesh('specks',V,F,g.done(g('BsdfDiffuse',Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0])),col=np.repeat(col,m,0)[:,None].repeat(3,1))
def film_(lv,n=2600):
    """the skin of a pond: seeds, bits of grass and dust that lie on it as far as one can see, raked together by the wind"""
    r=np.random.default_rng(78);R=.35*(26./.35)**r.random(n);a=math.radians(90)-VH+r.normal(0,.52,n);x=E0[0]+R*np.cos(a);y=E0[1]+R*np.sin(a);k=inpool(x,y,-.05)&(np.sin(x*1.3+2*np.sin(y*.8))+np.sin(y*2.1-x*.6)+r.normal(0,.6,n)>-.1);x,y,R=x[k],y[k],R[k];n=len(x);l=r.lognormal(-6.75,.55,n).clip(.0005,.0048);w=l*np.where(r.random(n)<.35,r.uniform(.08,.2,n),r.uniform(.4,.9,n));t=r.random(n)*6.283;d=np.stack([np.cos(t),np.sin(t)],1);e=np.stack([-d[:,1],d[:,0]],1);c=np.stack([x,y],1);P=np.stack([c-d*l[:,None],c+e*w[:,None],c+d*l[:,None],c-e*w[:,None]],1);V=np.concatenate([P.reshape(-1,2),np.full((4*n,1),lv+.0006)],1);F=np.arange(4*n).reshape(n,4);col=np.array([[.13,.105,.055],[.075,.058,.036],[.18,.16,.115],[.045,.037,.025]])[r.choice(4,n,p=[.33,.32,.10,.25])]
    g=NT('pondskin');return mesh('pondskin',V,F,g.done(g('BsdfDiffuse',Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0])),col=np.repeat(col[:,None],4,1))
def sip_shot():
    E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK');sky('syferfontein_18d_clear_puresky',SA);GULLY[0]=True;WALLD[0]=E_('WD',1.);SPOTS[0]=1.;lv=0. if NEAR else gz(*(E0+FW*30))+.05;NEAR or (basin(hole=HOLE),three());bank(lv);NEAR or Q or meadow(lv);clear=lambda x,y:~inpool(x,y,7.)&~((np.abs((x-E0[0])*FW[1]-(y-E0[1])*FW[0])<9+.05*((x-E0[0])*FW[0]+(y-E0[1])*FW[1]))&((x-E0[0])*FW[0]+(y-E0[1])*FW[1]>-6)&((x-E0[0])*FW[0]+(y-E0[1])*FW[1]<150))
    if not Q and not NEAR:
        import trees2;PP,keep=precinct();PP=PP+strollers();rng=np.random.default_rng(3);n=30000;x,y=rng.uniform(-1560,-560,n),rng.uniform(900,1800,n);k=keep(x,y,rng.random(n))&(np.hypot(x+954,y-1247)>17)&(np.hypot(x+1017,y-1274)>9)&(np.hypot(x+984,y-1186)>9)&(bil(ndv,x,y,10.)>.24)&(np.sin(x/17+2*np.sin(y/31))+np.sin(y/13)+rng.normal(0,.6,n)>-.5)&clear(x,y);GA=np.radians([263.5,265.8,268.6,270.9,290.6,293.2,296.4]);GD=np.array([88.,93.,86.5,96.,90.,97.,92.]);GP=E0+GD[:,None]*np.stack([np.sin(GA),np.cos(GA)],1);BA=np.radians([267.3,272.6,288.2,299.]);BP=E0+np.array([84.,91.,86.,88.])[:,None]*np.stack([np.sin(BA),np.cos(BA)],1);k&=(np.hypot(x[:,None]-GP[None,:,0],y[:,None]-GP[None,:,1])>5.5).all(1)&(np.hypot(x[:,None]-BP[None,:,0],y[:,None]-BP[None,:,1])>4.).all(1);x,y=x[k],y[k];kk=[];cells=set()
        for i,(a,b) in enumerate(zip(x,y)):
            q=(int(a//4.4),int(b//4.4))
            if q not in cells: cells.add(q);kk.append(i)
        x,y=x[kk],y[kk];print('temple trees',len(x));plant(x,y,np.clip(rng.lognormal(2.0,.40,len(x)),2.5,19),dict(ever0=.11,ever1=.13,ever2=.08,ever3=.10,ever4=.09,ever5=.08,cyp0=.07,cyp1=.08,cyp2=.05,pine0=.03,pine1=.03,euc0=.03,euc1=.03,gold0=.03,gold1=.03,rust0=.03),5,'temple',tilt=.09);__import__('cypress').renew();forest((-4200,-300,-1500,3600),1/150.)
        plant(GP[:,0],GP[:,1],np.array([11.5,9.,12.5,8.2,12.,9.4,10.8]),dict(gold0=.5,gold1=.5),22,'bankgold',tilt=.05);__import__('shore').fallen(GP-FW*3.,lambda u_,w_:(lambda e_:(lv+.02)*(1-e_)+(ground(u_,w_)+.10)*e_)(ease_(np.maximum(np.maximum(POOL[0]-u_,u_-POOL[2]),np.maximum(POOL[1]-w_,w_-POOL[3])),5.,20.)))                              # a few ginkgos and bare trees along the far bank: early winter has reached them at different times
        from air import plants
        for j,nm in enumerate(('bare0','skel1')): o=plants([nm])[nm];H=max(v_[2] for v_ in o.bound_box);q=BP[j::2];instances(o,np.c_[q,ground(q[:,0],q[:,1])-.1],rng.random(len(q))*6.28,np.array([8.5,10.5])/H,'bankbare'+nm,.05,rng)
    else: PP=[]
    r=np.random.default_rng(9);B=E0+np.array([[2.6,-3.4],[1.9,-7.2],[5.6,1.6],[8.,-9.],[7.,7.]]);plant(B[:,0],B[:,1],np.array([10.5,12.,11.,12.,9.]),dict(gold0=.5,gold1=.5),21,'overhead',z=np.full(5,lv)) if E_('TR',1) else 0;LF=floaters(lv) if E_('FL',1) else None;SP=(specks if NEAR else film_)(lv) if E_('SP',1) else None      # the ginkgos behind the bird, whose crowns stand in the water round its face
    n1=f.noise1;TP=E_('TP',2.45);OW=self_();UP=glow(OW,E_('GE',5.),SA)
    # height over the water, metres on and to the side; where the eye points: azimuth, degrees up; roll
    from scipy.interpolate import PchipInterpolator as PI
    T_=(-.4,0,.28,1.08,1.42,1.62,1.80,2.30,TP-.02,TP+.06,TP+.24,3.31,3.57,3.95,4.62,4.76,6.2)
    H_=PI((-.4,0,.28,1.08,1.42,1.62,1.80,2.30,TP,TP+.10,TP+.22,3.32,3.59,4.2,4.8,6.2),(.160,.122,.104,.101,.056,.052,.044,.043,.017,.020,.045,.048,.066,.068,.067,.067))
    A_=PI(T_,(268,244,228,227,226,226,223,223,262,262,228,228,282,279.,278.4,276.6,276.2))
    P_=PI(T_,(-20,-54,-80,-81,-87.5,-87.5,-85.5,-85.5,-58,-58,-86.5,-86.5,1.6,3.1,3.2,3.9,4.0))
    R_=PI((-.4,0,.28,1.62,1.80,2.30,TP,TP+.24,3.31,3.57,6.2),(0,0,.03,.03,.36,.36,.10,.12,.10,-.03,-.02))
    cam=lambda t:np.array([E0[0]-.004*n1(t,1,.6)-.012*ease(t,TP-.12,TP)*(1-ease(t,TP+.06,TP+.24)),E0[1]+.004*n1(t,2,.6),lv+float(H_(t))+.0012*n1(t,3,.7)])
    def look(t): a=math.radians(float(A_(t))+.7*n1(t,5,.5));p=math.radians(float(P_(t))+.6*n1(t,6,.5));return cam(t)+np.array([math.sin(a)*math.cos(p),math.cos(a)*math.cos(p),math.sin(p)])*3.
    tip=np.array([E0[0]-.017,E0[1]+.010]);pool=Pool(tip,lv,((TP,0,0,.0045,.0034),(TP+.05,.002,0,.0060,.0085),(TP+.09,.001,0,-.0035,.0032),(TP+.24,.004,-.004,.0030,.0022),(TP+.40,.006,-.008,.0034,.0024),(TP+.60,.002,-.006,.0028,.0022),(TP+.86,.003,-.012,.0022,.0020)))
    up=lambda t:ease(t,3.33,3.57);rk=lambda t:ease(t,.66,.98);foc=lambda t:1/((1-up(t))/(float(H_(t))/math.sin(math.radians(min(max(-float(P_(t)),30.),90.)))*(1+rk(t))+.0015*rk(t))+up(t)/E_('FF',90.));fn=lambda t:math.exp(math.log(E_('FA',10.))*(1-up(t))+math.log(5.6 if NEAR else E_('FB',14.))*up(t));lz=lambda t:E_('LZ',38.)*(1-up(t))+E_('LB',28.)*up(t)
    def foot(x,y):
        z=float(ground(np.atleast_1d(float(x)),np.atleast_1d(float(y)))[0]);d=max(POOL[0]-x,x-POOL[2],POOL[1]-y,y-POOL[3]);k=float(ease_(d,5.,20.));return z+.17 if d>40 else (lv+.02)*(1-k)+(z+.10)*k
    def upd(t):
        pool.update(t);w_=(.0065*t+.0010*math.sin(t*1.9),-.0040*t+.0008*math.sin(t*1.3+1),0.)
        for o in(LF,SP):
            if o is not None: o.location=w_
        if LF is not None: pool.carry(LF,LF['k'],t,w_)
        UP.energy=E_('GE',5.)*(1+(.30*math.sin(t*47)+.22*math.sin(t*71+1))*ease(t,TP,TP+.05)*math.exp(-max(t-TP,0)*1.3));[p.update(t,foot) for p in PP]
    NEAR or apply(vis=E_('LV',12500),H=420,gain=.72,glow=E_('GW',.36));return f.Shot(cam,look,38.,lambda t:float(R_(t))+.010*n1(t,7,.6),upd,dof=(foc,fn),dur=5.8,shut=.45,zoom=lz,own=OW)

"""near.py - the one walker who steps right past the bird: photographed shoes that bend at the ball of the foot, and trouser legs with hems, folds and denim weave.
The body stays the skinned Rocketbox figure; only what is below the knee is rebuilt, and it follows the same mocap frame by frame"""
from people import *
import sys,scipy.sparse as sp
def _isl(F,U):
    """texture islands of a triangle list"""
    from scipy.sparse.csgraph import connected_components as cc
    k=np.round(U.reshape(-1,2)*4096).astype(int);_,i=np.unique(np.c_[F.ravel(),k],axis=0,return_inverse=True);i=i.reshape(-1,3);n=i.max()+1;a=np.concatenate([i[:,[0,1]],i[:,[1,2]]]);_,l=cc(sp.coo_matrix((np.ones(len(a)),(a[:,0],a[:,1])),(n,n)));return l[i[:,0]]
def _fit(A,B):
    """rigid motion that takes points A to B"""
    a,b=A.mean(0),B.mean(0);U_,_,V=np.linalg.svd((A-a).T@(B-b));D=np.diag([1,1,np.sign(np.linalg.det(V.T@U_.T))]);R_=V.T@D@U_.T;return R_,b-R_@a
def m_denim(name,base=(.075,.105,.165),worn=(.23,.28,.36)):
    g=NT(name);c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];q=g('SeparateColor',i0=c).outputs;uv=g('TexCoord').outputs['UV'];s=g('SeparateXYZ',Vector=uv).outputs;M=g.math      # UV in metres: around the leg, up the leg; Col r = ridge of a fold, g = hem
    tw=M('SINE',M('MULTIPLY',M('ADD',s[0],M('MULTIPLY',s[1],.62)),2*math.pi/.0011));sl=g.noise(g.scale(uv,(2100.,150.,1.)),1.,3,.6);w=g.noise(g.scale(uv,(9.,4.,1.)),1.,4,.6);f=M('ADD',M('MULTIPLY',g.ramp(q[0],.45,1.),.55),M('MULTIPLY',g.ramp(w,.42,.72),.42))
    b=g.mix(f,base,worn);b=g.mix(M('MULTIPLY',g.ramp(sl,.3,.75),.16),b,tuple(min(1.,x*1.7) for x in worn));b=g.mix(M('MULTIPLY',q[1],.45),b,tuple(x*1.25 for x in worn));st=M('MULTIPLY',g.ramp(M('ABSOLUTE',M('SUBTRACT',s[1],.0205)),.0011,.0005),M('LESS_THAN',M('FRACT',M('MULTIPLY',s[0],1/.0042)),.68));b=g.mix(st,b,(.36,.25,.12));du=g.ramp(M('ADD',s[1],M('MULTIPLY',w,.05)),.10,.015);b=g.mix(M('MULTIPLY',du,.30),b,(.30,.25,.19))
    h=M('ADD',M('MULTIPLY',tw,.00006),M('MULTIPLY',st,.0004));return g.done(g('BsdfPrincipled',Base_Color=b,Roughness=.93,Normal=g.bump(h,1.),Sheen_Weight=.12))
def _wear(o,sat=.62,val=.80,dust=(.40,.34,.26),gam=1.,tint=(1,1,1),lift=(0,0,0)):
    """months of paving stones: duller dye, grey-brown dust that thins out upwards"""
    for m in o.data.materials:
        t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED');q=b.inputs['Base Color'];h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;h.inputs['Value'].default_value=val
        if q.is_linked: t.links.new(q.links[0].from_socket,h.inputs['Color'])
        else: h.inputs['Color'].default_value=q.default_value
        gm=t.nodes.new('ShaderNodeGamma');gm.inputs[1].default_value=gam;t.links.new(h.outputs[0],gm.inputs[0]);tn=t.nodes.new('ShaderNodeVectorMath');tn.operation='MULTIPLY_ADD';tn.inputs[1].default_value=tint;tn.inputs[2].default_value=lift;t.links.new(gm.outputs[0],tn.inputs[0])      # darker, warmer dye; the white rubber turns off-white
        a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='dust';x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';t.links.new(a.outputs[0],x.inputs[0]);t.links.new(tn.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*dust,1);t.links.new(x.outputs[2],q);[t.links.remove(l) for l in list(b.inputs['Roughness'].links)];b.inputs['Roughness'].default_value=.82
        for n_ in('Metallic','Specular IOR Level'):
            [t.links.remove(l) for l in list(b.inputs[n_].links)];b.inputs[n_].default_value=0. if n_=='Metallic' else .3
class Near:
    """wraps a Person: call update instead of the person's own"""
    def __init__(s,p,shoe='96baa4',seed=3,n=6,denim=None,top=9.,sock=(.20,.20,.21),wear={},dust=(.055,.55,.10)):
        from basin import oglb
        s.p=p;d=data(p.n);F,U,M=d['F'],d['U'],d['M'];v=(p.v*p.q[1]+p.q[0])*p.k;zm=v[:,:,2].min(0);H=np.ptp(v[0][:,2]);r=np.random.default_rng(seed);isl=_isl(F,U);low=np.where((M==0)&(zm[F].max(1)<.5*H))[0];sole,pants=[],[]
        for i in np.unique(isl[low]):
            f=np.where((isl==i)&(M==0))[0];z=zm[F[f]].max()
            if z<.12*H: sole.append(f)
            elif zm[F[f]].min()<.06*H: pants.append(f)
        sf=np.concatenate(sole);sv=np.unique(F[sf]);lat=np.array([-p.dir[1],p.dir[0]]);me=v[0][:,:2].mean(0);side=[(v[:,sv,:2].mean(0)-me)@lat>0];S=[sv[side[0]],sv[~side[0]]];s.feet=[];s.legs=[]
        cut=[];pf=np.concatenate(pants);pf=pf[zm[F[pf]].max(1)<top*H*.55];cut=np.concatenate([sf,pf]);bm=__import__('bmesh').new();bm.from_mesh(p.o.data);bm.faces.ensure_lookup_table();__import__('bmesh').ops.delete(bm,geom=[bm.faces[int(i)] for i in cut],context='FACES_ONLY');bm.to_mesh(p.o.data);bm.free()
        proto=oglb(shoe,l=.30,name='shoe_scan');X=np.empty(len(proto.data.vertices)*3,'f4');proto.data.vertices.foreach_get('co',X);X=X.reshape(-1,3).astype('f8');hi=lambda q:np.percentile(X[q][:,2],99)
        if hi(X[:,0]>.05)>hi(X[:,0]<-.05): X[:,:2]*=-1                                          # toes forward
        X[:,0]-=X[:,0].min();du=np.clip(1-(X[:,2]-.004)/dust[0],0,1)**1.6*(.55+.45*np.sin(X[:,0]*61+2*np.sin(X[:,1]*70)))*dust[1]+dust[2];a=proto.data.color_attributes.new('dust','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.repeat(np.clip(du,0,1)[:,None],4,1).astype('f4').ravel());_wear(proto,**wear)
        for j,q in enumerate(S):
            a=v[:,q];flat=np.ptp(np.sort(a[:,:,2],1)[:,:len(q)//3],axis=1);i0=int(np.argmin(flat+a[:,:,2].mean(1)*.5));A=a[i0].copy();lo=A[A[:,2]<np.sort(A[:,2])[len(q)//3]+.004];c=lo[:,:2].mean(0);_,_,V=np.linalg.svd(lo[:,:2]-c);x=V[0]*np.sign(V[0]@p.dir);y=np.array([-x[1],x[0]]);B=np.c_[(A[:,:2]-c)@x,(A[:,:2]-c)@y,A[:,2]];x0=B[:,0].min();L=np.ptp(B[:,0]);B[:,0]-=x0;b_=B[B[:,2]<.03];mid=lambda P,u:np.median(P[(P[:,0]>u*L-.03)&(P[:,0]<u*L+.03)][:,1]);k=L*1.03/np.ptp(X[:,0]);best=None
            for fl in(1,-1):
                Y=X*k*np.array([1,fl,1]);Y[:,0]-=.012*L;m=Y[:,2]<.03;e=abs((mid(Y[m],.9)-mid(Y[m],.45))-(mid(b_,.9)-mid(b_,.45)))
                if best is None or e<best[0]: best=(e,fl,Y)
            _,fl,Y=best;Y[:,1]+=np.median(b_[:,1])-np.median(Y[Y[:,2]<.03][:,1])+0.;o=proto if j==0 else bpy.data.objects.new('shoe2',proto.data.copy())
            if j: bpy.context.scene.collection.objects.link(o)
            if fl<0: o.data.flip_normals()
            u=np.clip((Y[:,0]/L-.60)/.16,0,1);u=u*u*(3-2*u);heel=B[:,0]<.55*L;toe=B[:,0]>.66*L;e=np.arange(20)*2*np.pi/20;hx=.20*L;sk=np.concatenate([np.stack([hx+.036*np.cos(e)*(1.2-.1*t),.028*np.sin(e)*(1.1+.1*t),np.full(20,.045+.065*t)],1) for t in np.linspace(0,1,6)]);sk[:,1]+=np.median(b_[:,1]);i=np.arange(120).reshape(6,20);SF=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);g=NT(f'sock{seed}{j}');so=mesh(f'sock{j}',sk,SF,g.done(g('BsdfPrincipled',Base_Color=sock,Roughness=.95)),smooth=True);s.feet.append((o,Y,u[:,None],q,B,heel,toe,so,sk))
        den=denim or m_denim(f'denim{seed}')
        lf=F[pf];pi=isl[pf];ks,kc=np.unique(pi,return_counts=True);ks=ks[np.argsort(-kc)[:2]];sg=pi==ks[0]
        for j,T in enumerate((np.where(sg)[0],np.where(pi==ks[1])[0])): s.legs.append(s.leg(lf[T],U[pf][T],v,r,n,den,j))
    def leg(s,T,UV,v,r,n,mat,j):
        """refine the coarse tube, relax it, and give every fine point a place in metres (around, up) for folds and weave"""
        b=np.array([(a/n,c/n,1-(a+c)/n) for a in range(n+1) for c in range(n+1-a)]);ix={(a,c):i for i,(a,c) in enumerate((a,c) for a in range(n+1) for c in range(n+1-a))};t=[(ix[a,c],ix[a+1,c],ix[a,c+1]) for a in range(n) for c in range(n-a)]+[(ix[a+1,c],ix[a+1,c+1],ix[a,c+1]) for a in range(n) for c in range(n-a-1)];t=np.array(t);m,k=len(T),len(b)
        P=np.concatenate([np.einsum('bk,mkd->mbd',b,v[i][T]).reshape(-1,3) for i in(0,)],1);uvf=np.einsum('bk,mkd->mbd',b,UV).reshape(-1,2);_,f0,inv=np.unique(np.round(P*2e4).astype(int),axis=0,return_index=True,return_inverse=True);inv=inv.ravel();G=(t[None]+np.arange(m)[:,None,None]*k).reshape(-1,3);FF=inv[G];ok=(FF[:,0]!=FF[:,1])&(FF[:,1]!=FF[:,2])&(FF[:,0]!=FF[:,2]);FF,G=FF[ok],G[ok];nf=len(f0)
        row=np.repeat(np.arange(m*k),3).reshape(-1,3);W=sp.csr_matrix((np.tile(b,(m,1)).ravel(),(row.ravel(),np.repeat(T,k,0).ravel())),(m*k,v.shape[1]))[f0]
        e=np.concatenate([FF[:,[0,1]],FF[:,[1,2]],FF[:,[2,0]]]);es=np.sort(e,1);q,c=np.unique(es,axis=0,return_counts=True);bd=q[c==1];isb=np.zeros(nf,bool);isb[bd.ravel()]=True;A=sp.coo_matrix((np.ones(2*len(q)),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,0]])),(nf,nf)).tocsr();Ab=sp.coo_matrix((np.ones(2*len(bd)),(np.r_[bd[:,0],bd[:,1]],np.r_[bd[:,1],bd[:,0]])),(nf,nf)).tocsr()
        A=sp.diags((~isb).astype(float))@A+sp.diags(isb.astype(float))@Ab;A=sp.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A;Z=P[f0][:,2];u0,u1=UV[...,0].min(),UV[...,0].max();v0,v1=UV[...,1].min(),UV[...,1].max();topb=isb&(uvf[f0][:,1]>v0+.5*(v1-v0));st=sp.diags(np.where(topb,0.,.6));S_=sp.identity(nf)-st+st@A;K=W.toarray()
        for _ in range(14): K=S_@K
        used=np.unique(T);K=K[:,used];th=(uvf[:,0]-u0)/(u1-u0)*2*np.pi;x=v[0][T];l2=np.linalg.norm(x[:,1]-x[:,0],axis=1);d2=UV[:,1]-UV[:,0];kv=np.median((l2/np.maximum(np.linalg.norm(d2,axis=1),1e-6)));up=(uvf[:,1]-v0)*kv;ar=th/(2*np.pi)*(u1-u0)*kv;s0=.030                                               # the texture stretches about s0 m of turned-in cloth at the very bottom
        T_=th[f0];Up=up[f0];hx=np.c_[np.cos(T_),np.sin(T_),Up]
        def field(fr,fz,m_,al=0.):
            q=0.
            for _ in range(m_): w=np.r_[r.normal(0,fr,2),r.choice([-1,1])*r.uniform(.5,1.6)*fz];q=q+np.cos(hx@w+r.random()*6.28+1.1*np.sin(hx@np.r_[r.normal(0,1.1,2),9.]+r.random()*6))
            return q/math.sqrt(m_/2)
        soft=lambda q,e_=.12:np.sqrt(q*q+e_*e_)-e_;L_=Up.max();near=np.exp(-((Up-.055)/.055)**2);h1=soft(field(1.1,88.,6));h2=soft(field(2.3,27.,5));h3=field(1.1,11.,4);H_=near*.0080*(h1-.55)+(.55+.45*near)*.0056*(h2-.55)+.0050*h3*np.clip(Up/.10,0,1)*np.clip((L_-Up)/.10,0,1)+.0011*soft(field(3.,190.,5));H_*=np.clip((L_-Up)/.06,0,1);hem=np.clip((.0225-Up)/.002,0,1);H_=H_*np.clip(Up/.03,.35,1)+.0014*hem
        ridge=np.clip(.5+ .5*(near*.6*(h1-.55)+.55*(h2-.55)),0,1);col=np.stack([ridge[FF],hem[FF],np.zeros(FF.shape)],-1);o=mesh(f'trouser{j}',P[f0],FF,mat,uv=np.stack([ar[G],up[G]],-1),col=col,smooth=True);so=o.modifiers.new('th','SOLIDIFY');so.thickness=.0012;so.offset=-1;print('trouser leg',nf,len(FF),'len',round(float(L_),3),'girth',round(float((u1-u0)*kv),3));return o,used,K,FF,H_,Up
    def posed(s,t,ground):
        w,_,_=s.p.pts(max(t,0.),ground);w=w.astype('f8');out=[]
        for o,Y,u,q,B,heel,toe,so,sk in s.feet: R1,t1=_fit(B[heel],w[q][heel]);R2,t2=_fit(B[toe],w[q][toe]);a=Y@R1.T+t1;b=Y@R2.T+t2;out.append((o,a*(1-u)+b*u));out.append((so,sk@R1.T+t1))
        for o,used,K,FF,H_,Up in s.legs:
            x=K@w[used];n=np.cross(x[FF[:,1]]-x[FF[:,0]],x[FF[:,2]]-x[FF[:,0]]);N=np.stack([np.bincount(FF.ravel(),np.repeat(n[:,c],3),len(x)) for c in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;out.append((o,x+N*H_[:,None]))
        z=min(float(q[2]-ground(q[0],q[1])) for o,a in out if o.name.startswith('shoe') for q in a[np.argsort(a[:,2])[:200:25]]);out=[(o,a-np.array([0,0,z]) if o.name.startswith('shoe') else a) for o,a in out];return out
    def update(s,t,ground):
        s.p.update(t,ground);f=int(round(t*24))
        for(o,a),(_,b) in zip(s.posed(t-.5/24,ground),s.posed(t+.5/24,ground)): morph(o,a,b,f)
    def __getattr__(s,k): return getattr(s.__dict__['p'],k)
if __name__=='__main__':                                                                     # studio check: python3 near.py out.jpg Male_Adult_07 clip
    bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=1600,900;S.render.use_motion_blur=False
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.75,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8;l=bpy.data.lights.new('s','SUN');l.energy=4;l.angle=.01;o=bpy.data.objects.new('s',l);o.rotation_euler=(math.radians(float(os.environ.get('SX',-55))),0,math.radians(20));S.collection.objects.link(o)
    g=NT('floor');mesh('floor',[(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.35,.33,.30),Roughness=.9)))
    ts=[float(x) for x in os.environ.get('TS','0,.25,.5,.75').split(',')];gr=lambda x,y:0.*x
    c=bpy.data.cameras.new('c');c.lens=50;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o;o.location=(0,-1.9,.22);o.rotation_euler=(math.radians(90),0,0);p=Person(sys.argv[2],sys.argv[3],7,path=line((0,0),(-6,0),0.,1),h=1.74,speed=1.25,phase=0.);p.acc=[];N=Near(p,**eval(os.environ.get('KW','{}')))
    import cv2;I=[]
    for i,t in enumerate(ts):
        N.update(t,gr);S.frame_set(int(round(t*24)));o.location[0]=-p.speed*t;S.render.image_settings.file_format='PNG';S.render.filepath=f'/tmp/claude-0/s/765087100334/scratchpad/near{i}.png';bpy.ops.render.render(write_still=True);I.append(cv2.imread(S.render.filepath))
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[k:k+2]) for k in range(0,len(I),2)]))

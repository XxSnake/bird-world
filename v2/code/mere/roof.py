"""roof.py - over the old town: every measured footprint near the flight line becomes a tiled house of its own size and heading"""
from street import *
import bai
from scipy.spatial import cKDTree
from landmarks import three
from basin import trees
from close import tube
def frame(ex): bai.EX[:]=ex;bai.EN[:]=[-ex[1],ex[0]]
EX0,EN0=EX.copy(),EN.copy()
def rects(cx,cy,rad):
    g=shapely.from_wkb(np.load(G+'b_wkb.npy',allow_pickle=True));c=shapely.centroid(g);k=np.hypot(shapely.get_x(c)-cx,shapely.get_y(c)-cy)<rad+60;g=g[k];r=shapely.minimum_rotated_rectangle(g);area=shapely.area(g);k=(area>9)&(shapely.get_type_id(r)==3);q=shapely.get_coordinates(r[k]).reshape(-1,5,2)[:,:4]
    I=np.load(G+'infill.npy');I=I[np.hypot(I[:,0]-cx,I[:,1]-cy)<rad+60];ca,sa=np.cos(I[:,4]),np.sin(I[:,4]);u=np.stack([ca,sa],1)*I[:,2:3]/2;v=np.stack([-sa,ca],1)*I[:,3:4]/2;q=np.concatenate([q,np.stack([I[:,:2]-u-v,I[:,:2]+u-v,I[:,:2]+u+v,I[:,:2]-u+v],1)])
    t=np.linspace(0,1,9)[:-1];ed=np.concatenate([q*(1-w)+np.roll(q,-1,1)*w for w in t],1);q=q[(np.hypot(ed[...,0]-cx,ed[...,1]-cy)<rad).any(1)];a=q[:,1]-q[:,0];b=q[:,2]-q[:,1];la,lb=np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1);U=np.where((la<lb)[:,None],b,a);L=np.linalg.norm(U,axis=1);return q.mean(1),U/L[:,None],L,np.minimum(la,lb)
def storey4(K,a0,a1,b0,b1,z,h,nb,rail=True):
    """timber storey open to all four sides: red posts, lattice leaves, painted beams and brackets"""
    B=lambda m,p0,p1,q0,q1,z0,z1,sw:K.box(m,p0,p1,q0,q1,z0,z1) if not sw else K.box(m,q0,q1,p0,p1,z0,z1)
    K.box('brown',a0+.7,a1-.7,b0+.7,b1-.7,z,z+h)
    for sw,(p0,p1),(q0,q1) in((0,(a0,a1),(b0,b1)),(1,(b0,b1),(a0,a1))):
        for d,e in((-1,p0),(1,p1)):
            for i in range(nb+1): n=q0+(q1-q0)*i/nb;B('red',e-.16,e+.16,n-.16,n+.16,z,z+h,sw)
            f=e-d*.58
            for i in range(nb):
                n,m=q0+(q1-q0)*i/nb+.24,q0+(q1-q0)*(i+1)/nb-.24;w=(m-n)/4
                for j in range(4):
                    q=n+j*w;B('red',f-.05,f+.05,q+.02,q+w-.02,z+.1,z+h-.6,sw);B('black',f+d*.04,f+d*.06,q+.1,q+w-.1,z+h*.36,z+h-.75,sw);[B('red',f+d*.05,f+d*.09,t-.012,t+.012,z+h*.36,z+h-.75,sw) for t in np.linspace(q+.1,q+w-.1,5)];[B('red',f+d*.05,f+d*.09,q+.1,q+w-.1,t-.012,t+.012,sw) for t in np.arange(z+h*.36,z+h-.75,.2)]
            B('goods2',e-.13,e+.13,q0-.1,q1+.1,z+h-.5,z+h-.12,sw);B('goods5',e-.1,e+.1,q0-.1,q1+.1,z+h-.12,z+h+.12,sw)
            for n in np.arange(q0,q1+.1,.62): B('goods2',e,e+d*.75,n-.06,n+.06,z+h-.02,z+h+.12,sw);B('brown',e,e+d*.45,n-.09,n+.09,z+h-.16,z+h,sw)
            if rail:
                B('red',e+d*.84,e+d*.92,q0-.8,q1+.8,z+.80,z+.90,sw)
                for n in np.linspace(q0-.8,q1+.8,nb*7): B('red',e+d*.86,e+d*.90,n-.02,n+.02,z,z+.8,sw)
def wuhua(K):
    """Wuhua Tower: arched masonry base across the street, three timber storeys, each with its own swept roof"""
    frame(EX0);K.sg=1;c=np.array([554.,-363.]);s,n=c@EX0,c@EN0;K.org=float(ground(*c));H=6.4;K.box('brick',s-9.5,s+9.5,n-11,n+11,-1,H);K.box('kerb',s-9.65,s+9.65,n-11.15,n+11.15,H-.3,H)
    for d in(-1,1):
        K.box('black',s+d*9.49,s+d*9.52,n-2.1,n+2.1,-1,2.6);x=np.linspace(-2.1,2.1,19);[K.box('black',s+d*9.49,s+d*9.52,n+a,n+b,2.6,2.6+math.sqrt(max(0,2.1**2-((a+b)/2)**2))) for a,b in zip(x[:-1],x[1:])];K.box('black',s-2.1,s+2.1,n+d*10.99,n+d*11.02,-1,3.6)
    for d in(-1,1):
        K.box('brick',s+d*9.5,s+d*9.2,n-11,n+11,H,H+.9);K.box('brick',s-9.5,s+9.5,n+d*11,n+d*10.7,H,H+.9)
    z=H
    for i,(a,b,h) in enumerate([(6.6,8.2,3.7),(5.2,6.8,3.2),(3.8,5.4,2.8)]):
        storey4(K,s-a,s+a,n-b,n+b,z,h,5 if i<2 else 3,rail=True);hip(K,s-a,s+a,n-b,n+b,z+h+.05,1.7,1.15 if i<2 else 2.6,1.0 if i<2 else 2.7,1.1);z+=h+(1.1 if i<2 else 0)
    zt=z+.05+2.6;K.box('kerb',s-.16,s+.16,n-2.9,n+2.9,zt-.1,zt+.5);[K.box('kerb',s-.12,s+.12,n+d*(2.9+i*.16),n+d*(2.9+(i+1)*.16),zt+.4+.05*i*i*.5,zt+.65+.07*i*i*.5) for d in(-1,1) for i in range(7)]
VARY=[False]
def ontop(K,q,a,b,c,d,z):
    """nobody ever cleared the roof of the stair hut: bricks from the last repair, a plank, a basin, a sheet of plastic under stones, two rods left for the next storey"""
    for _ in range(int(q.integers(3,9))): x,y=q.uniform(a+.1,b-.3),q.uniform(c+.1,d-.2);k=q.random()<.5;K.box('brick',x,x+(.24 if k else .115),y,y+(.115 if k else .24),z,z+.06*int(q.integers(1,4)))
    x=q.uniform(a,b-1.3);y=q.uniform(c+.2,d-.3);K.box('oldw',x,x+q.uniform(1.,2.),y,y+.16,z+.03,z+.07);K.box('goods1',*np.sort(q.uniform(a+.2,b-.2,2)),*np.sort(q.uniform(c+.2,d-.2,2)),z,z+.05);[K.box('black',x_-.008,x_+.008,y_-.008,y_+.008,z,z+q.uniform(.3,.8)) for x_ in(a+.25,b-.25) for y_ in(c+.25,d-.25) if q.random()<.7]
def flat_house(K,s0,s1,n0,n1,H,org,sol):
    """plastered concrete house: parapet, stair head, tank, solar heater, washing line"""
    r=K.rng;K.sg=1;K.org=org;m='plaster';K.box(m,s0,s1,n0,n1,-.6,H);[K.box(m,*b,H,H+.85) for b in((s0,s1,n0,n0+.16),(s0,s1,n1-.16,n1),(s0,s0+.16,n0,n1),(s1-.16,s1,n0,n1))];K.box('cemf',s0+.16,s1-.16,n0+.16,n1-.16,H,H+.03);K.flats.append((s0,s1,n0,n1,H,org,K.fr.copy()))
    for x in np.arange(s0+1.,s1-1.6,2.6):
        for z in np.arange(1.,H-1.2,2.8): [K.lattice('brown',x,x+1.4,n0-.06,z,z+1.3,2),K.box('kerb',x-.1,x+1.5,n0-.12,n0+.02,z-.12,z)]
    if n1-n0>4 and s1-s0>5:
        if VARY[0]:                                                                          # no two stair heads alike: some have a tin lean-to, some only a hatch
            q=np.random.default_rng(int(abs(s0*131+n0*57+org*11))%99991);w,d,h=q.uniform(1.9,3.3),q.uniform(2.,3.4),q.uniform(1.95,2.6);k=q.random()
            if k<.55: K.__dict__.setdefault('huts',[]).append((s0+.2,s0+.2+w,n1-.2-d,n1-.2,H,org,K.fr.copy()));K.box(m,s0+.2,s0+.2+w,n1-.2-d,n1-.2,H,H+h);K.box('cemf',s0-.05,s0+.45+w,n1-.45-d,n1,H+h,H+h+q.uniform(.08,.16));EVEN[0]<1 and ontop(K,q,s0-.05,s0+.45+w,n1-.45-d,n1,H+h+.10);K.box('brown',s0+.2+w-1.1,s0+.2+w-.3,n1-.24-d,n1-.2-d,H,H+1.85)
            elif k<.8: K.box('black',s0+.6,s0+1.7,n1-1.8,n1-.7,H,H+.35)
            if q.random()<.6: a_=s0+(s1-s0)*q.uniform(.3,.5);b_=q.uniform(2.2,4.2);[K.box('brown',x_,x_+.07,y_,y_+.07,H,H+2.2) for x_ in(a_,min(a_+b_,s1-.4)) for y_ in(n0+.4,n0+2.6)];K.box(('goods2','brown','cemf')[int(q.integers(0,3))],a_-.2,min(a_+b_,s1-.4)+.25,n0+.2,n0+2.85,H+2.2,H+2.25)
        else: K.box(m,s0+.2,s0+2.6,n1-2.8,n1-.2,H,H+2.3);K.box('kerb',s0+.0,s0+2.8,n1-3.,n1,H+2.3,H+2.45)
        sol.append((s0+(s1-s0)*.62,(n0+n1)/2,H,1,org,K.fr.copy()))
def washing(spots,seed=5):
    """lines of drying clothes and quilts: each piece pegged at the top, bellied and creased"""
    r=np.random.default_rng(seed);V,F,C=[],[],[];nv=0;Lw=[]
    pal=np.array([(.62,.60,.57),(.55,.54,.52),(.08,.12,.26),(.35,.06,.07),(.05,.05,.06),(.50,.36,.10),(.42,.20,.26),(.14,.26,.22),(.30,.36,.46),(.58,.42,.34)]);pal=pal.mean(1,keepdims=True)*.42+pal*np.array([.60,.58,.55])                       # washed a hundred times
    for x,y,z,a,L in spots:
        d=np.array([math.cos(a),math.sin(a),0]);n=np.array([-d[1],d[0],0]);A=np.array([x,y,z])-d*L/2;Lw.append((A,A+d*L));u=.15
        while u<L-.5:
            w=r.uniform(.35,.75) if r.random()<.78 else r.uniform(1.3,1.9);h=r.uniform(.5,.95) if w<1 else r.uniform(1.2,1.7)
            if u+w>L-.1: break
            a_,b_=np.meshgrid(np.linspace(0,1,9),np.linspace(0,1,8));a_,b_=a_.ravel(),b_.ravel();sg=-.05-.12*np.sin(np.pi*(u+a_*w)/L);tp=1-.18*b_*np.abs(2*a_-1)*(w<1);q=A+d*(u+w*(.5+(a_-.5)*tp))[:,None]+np.array([0,0,1.])*(sg-h*b_)[:,None]+n*(.05*np.sin(a_*9+r.random()*6)*b_+.06*np.sin(b_*3+u)*b_)[:,None];i=nv+np.arange(72).reshape(8,9);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);V.append(q);F.append(f);C.append(np.tile(pal[r.integers(0,10)]*r.uniform(.7,1.1),(len(f),1)));nv+=72;u+=w+r.uniform(.03,.3)
    g=NT('washing');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];b=g('BsdfPrincipled',Base_Color=c,Roughness=.9);t=g('BsdfTranslucent',Color=c);m=g('MixShader');m.inputs[0].default_value=.3 if EVEN[0]==1 else .46;g.put(m.inputs[1],b);g.put(m.inputs[2],t);mesh('washing',np.concatenate(V),np.concatenate(F),g.done(m),col=np.concatenate(C),smooth=True);wires(Lw,0,sag=.10,rad=.004)
NOCROSS=[False]
def lived(K,r,A,d,HM,c0,R0,free):
    """traces of the people below: poles and slack cable bundles, dishes, water pipes, tin patches, roof grass, laundry, wood smoke"""
    from bai import m_plain_
    W=lambda fr,s,n:np.array([s*fr[0]-n*fr[1],s*fr[1]+n*fr[0]]);nn=np.array([-d[1],d[0]]);off=lambda p:abs((np.asarray(p)[:2]-A)@nn);PV,PF,PM=[],[],[];nv=0;F0,own,cur=[],[],[-1]
    def tubeadd(p,rad,m):
        nonlocal nv
        v,q=tube(np.asarray(p,float),np.full(len(p),rad) if np.isscalar(rad) else rad);PV.append(v);PF.append(q+nv);F0.append(q);own.append(cur[0]);PM.append(np.full(len(q),m));nv+=len(v)
    # concrete poles in the lanes, five or six sagging lines between neighbours
    n=4000;a=r.random(n)*6.283;q=(R0-8)*np.sqrt(r.random(n));x,y=c0[0]+q*np.cos(a),c0[1]+q*np.sin(a);k=free(x,y,.45);x,y=x[k],y[k];S=[]
    for p in zip(x,y):
        if off(p)>9 and all(np.hypot(p[0]-b[0],p[1]-b[1])>24 for b in S): S.append(p)
        if len(S)>=26: break
    S=np.array(S);z=ground(S[:,0],S[:,1])+.3;top=z+r.uniform(8.2,9.6,len(S));L=[]
    for i,(p,z0,z1) in enumerate(zip(S,z,top)):
        cur[0]=i;l_=r.normal(0,.012,2);tubeadd([[p[0]+l_[0]*t*9,p[1]+l_[1]*t*9,z0-.5+(z1-z0+.5)*t] for t in(0,.5,1)],np.array([.15,.125,.10]),0);u=np.array([math.cos(AX+1.571*(i%2)),math.sin(AX+1.571*(i%2))]);[tubeadd([[p[0]-u[0]*w,p[1]-u[1]*w,z1-h],[p[0]+u[0]*w,p[1]+u[1]*w,z1-h]],.03,1) for w,h in((.75,.25),(.5,.8))]
        D=np.hypot(*(S-p).T);o=np.argsort(D)[1:4]
        for j in o:
            if D[j]<62 and (i<j or i not in np.argsort(np.hypot(*(S-S[j]).T))[1:4]):
                for c,h in((-.7,.22),(-.25,.22),(.3,.22),(.7,.22),(-.4,.78),(.35,.80)):
                    if r.random()<.86: L.append((np.r_[p+u*c,z1-h],np.r_[S[j]+u*c*r.uniform(.6,1.1),top[j]-h-r.uniform(0,.25)]))
    h=np.array(HM);
    for i in range(len(S)):                                                                   # service drops to the houses around
        D=np.hypot(h[:,0]-S[i,0],h[:,1]-S[i,1]);
        for j in np.argsort(D)[:3]: L.append((np.r_[S[i],top[i]-.7],np.array([h[j,0]+r.normal(0,1.5),h[j,1]+r.normal(0,1.5),h[j,2]-1.5])))
    L=[(a_,b_) for a_,b_ in L if min(off(a_),off(b_))>2.4 or min(a_[2],b_[2])<0]
    if NOCROSS[0]: L=[(a_,b_) for a_,b_ in L if ((np.asarray(a_)[:2]-A)@nn)*((np.asarray(b_)[:2]-A)@nn)>0 and not (callable(NOCROSS[0]) and NOCROSS[0](np.linspace(np.asarray(a_)[:2],np.asarray(b_)[:2],9)))]      # no line over the avenue the bird climbs through
    use=[sum(np.hypot(*(np.asarray(e)[:2]-p))<1.2 for q in L for e in q) for p in S];bare={i for i,u_ in enumerate(use) if u_<3};k_=[j for j,o_ in enumerate(own) if o_ not in bare];PV[:]=[PV[j] for j in k_];PF_=[F0[j] for j in k_];PM[:]=[PM[j] for j in k_];nv=0;PF.clear()
    for v_,f_ in zip(PV,PF_): PF.append(f_+nv);nv+=len(v_)
    print('poles',len(S),'bare ones left out',len(bare))
    wires(L,0,sag=.55,rad=.0075 if NOCROSS[0] else .0062);w_=bpy.data.materials.get('wire');b_=next(n for n in w_.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b_.inputs['Specular IOR Level'].default_value=.02;b_.inputs['Roughness'].default_value=1.
    cur[0]=-1
    # flat roofs: tank on a brick stand, pipes, clothes line, pots, somebody's chair
    PT=[];Wl=[];Ds=[];TK=[]
    for s0,s1,n0,n1,H,org,fr in K.flats:
        l,w=s1-s0,n1-n0;P=lambda s,n,z:np.r_[W(fr,s,n),z+org+H]
        if l*w<18: continue
        for _ in range(int(r.integers(6,16))): e=r.random()<.5;PT.append(np.r_[P(s0+.35+r.random()*(l-.7),(n0+.42 if e else n1-.42),.03),r.uniform(.7,1.4)])
        a_=P(s0+l*r.uniform(.30,.45),n0+w*.18,1.9);b_=P(s1-l*.10,n0+w*r.uniform(.18,.4),1.9);m=(a_+b_)/2;Lg=float(np.linalg.norm(b_[:2]-a_[:2]));Wl.append((m[0],m[1],m[2],math.atan2(b_[1]-a_[1],b_[0]-a_[0]),Lg));[tubeadd([q_-[0,0,1.9],q_+[0,0,.05]],.022,1) for q_ in(a_,b_)]
        K.sg=1;K.org=org;K.fr=fr.copy();frame(fr);ts=s0+l*r.uniform(.72,.9);tn=n1-r.uniform(.9,1.3);K.box('brick',ts-.55,ts+.55,tn-.55,tn+.55,H,H+.8);TK.append(P(ts,tn,.8))
        for q_ in range(3): c=[(ts-.3-.12*q_,tn-.5,.75),(ts-.3-.12*q_,tn-.75,.06),(ts-l*.3-.2*q_,tn-.8-.1*q_,.06),(ts-l*.3-.2*q_,n0+.1,.10),(ts-l*.3-.2*q_,n0-.04,.86),(ts-l*.3-.2*q_,n0-.08,-H+.4)];tubeadd([P(*t) for t in c],.024,2)
        Ds.append((*P(s0+r.uniform(.5,l-.5),n0+.3,.9),r.random()))
    frame(EX0)
    for i in r.choice(len(h),24): Ds.append((h[i,0]+r.normal(0,1.),h[i,1]+r.normal(0,1.),h[i,2]-.25,0))
    if TK and bpy.data.meshes.get('tank'): tanks(np.array(TK),r,'tk2',1.08)
    if Wl: washing(Wl,11)
    if PT:
        PT=np.array(PT);pots=[ph_model(p)[0] for p in('potted_plant_01','potted_plant_02','potted_plant_04')];w=r.integers(0,3,len(PT))
        for j,p in enumerate(pots): i=w==j;instances(p,PT[i,:3],r.random(i.sum())*6.28,PT[i,3],f'rpot{j}',.0,r)
    a=np.linspace(0,2*np.pi,21)[:-1];V=np.concatenate([np.stack([.38*q_*np.cos(a),.10*q_*q_+0*a,.38*q_*np.sin(a)],1) for q_ in(.05,.4,.7,1.)]);F=[(j*20+i,j*20+(i+1)%20,(j+1)*20+(i+1)%20,(j+1)*20+i) for j in range(3) for i in range(20)];cs,sn=math.cos(.62),math.sin(.62);V=V@np.array([[1,0,0],[0,cs,sn],[0,-sn,cs]])              # it looks up at a satellite over the equator, sits on a bent pipe and carries its receiver on an arm
    def rod(p0,p1,rad,V,F):
        p0,p1=np.array(p0,float),np.array(p1,float);d_=(p1-p0)/np.linalg.norm(p1-p0);u_=np.cross(d_,[.31,.9,.2]);u_/=np.linalg.norm(u_);w_=np.cross(d_,u_);b0=len(V);V=np.concatenate([V]+[[q+rad*(u_*math.cos(k*math.pi/3)+w_*math.sin(k*math.pi/3)) for k in range(6)] for q in(p0,p1)]);return V,F+[(b0+k,b0+(k+1)%6,b0+6+(k+1)%6,b0+6+k) for k in range(6)]
    fc=np.array([0,.46*cs-.02,.46*sn+.02]);V,F=rod((0,-.06,-.02),(0,-.10,-.30),.019,V,F);V,F=rod((0,-.10,-.30),(0,-.02,-.72),.019,V,F);V,F=rod((0,.06,-.33),fc,.009,V,F);V,F=rod(fc+[0,.03,.02],fc-[0,.05,.035],.030,V,F)
    dish=mesh('dish',V,F,scan('dishw','grey_plaster_02',.8,sat=.3,val=.80,wet=.5),smooth=True);Ds=np.array(Ds);dn_=np.array([-d[1],d[0]]);q_=(Ds[:,:2]-A);Ds=Ds[(np.abs(q_@dn_)>32)|(q_@d<-10)];instances(dish,Ds[:,:3]+[0,0,.52],np.full(len(Ds),math.pi*.86)+r.normal(0,.08,len(Ds)),r.uniform(.8,1.25,len(Ds)),'dishes',.12,r)
    mesh('poles',np.concatenate(PV),np.concatenate(PF),[m_plain_('pconc',(.27,.26,.245),.9),m_plain_('psteel',(.10,.095,.09),.6),m_plain_('ppvc',(.34,.33,.31),.6)],fmat=np.concatenate(PM),smooth=True)
    # tin and tarpaulin laid over leaks
    V,F,C=[],[],[];nv=0
    for (s0,s1,n0,n1,H,rz,sg,org),fr in K.tinf if EVEN[0]==1 else ():
        if r.random()>.11: continue
        mid=(n0+n1)/2;L_=s1-s0;w=min(L_*.9,r.uniform(1.4,4.2));a0=s0+r.uniform(0,L_-w);side=r.random()<.5;ne=n0-.45 if side else n1+.45;ze=H-.45*(rz-H)/max(mid-n0,.1)+.24;zr=rz+.30;t0,t1=r.uniform(0,.35),r.uniform(.7,1.);g_=np.linspace(0,1,int(w/.038));al=np.linspace(t0,t1,7);X_,Y_=np.meshgrid(a0+w*g_,al);Zc=.016*np.sin(X_*2*np.pi/.076*.5)+.02*np.sin(X_*1.9+Y_*7+a0);nq=ne+(mid-ne)*Y_;zq=ze+(zr-ze)*Y_+Zc-K.sags.get(round(s0,3),0)*4*((X_-s0)/L_)*(1-(X_-s0)/L_)*.8;xy=np.stack([X_*fr[0]-nq*fr[1],X_*fr[1]+nq*fr[0]],-1).reshape(-1,2);V.append(np.c_[xy,zq.ravel()+org]);m=len(g_);i=nv+np.arange(7*m).reshape(7,m);f_=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);F.append(f_);C.append(np.tile(np.array([(.16,.20,.24),(.20,.115,.07),(.27,.27,.26),(.075,.14,.23),(.20,.175,.15)][int(r.integers(0,5))])*r.uniform(.42,.85),(len(f_),1)));nv+=7*m
    if V:
        g=NT('tin');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];p=g('NewGeometry').outputs['Position'];ru=g.ramp(g.noise(p,1.6,8,.68),.50,.66);c=g.mix(ru,c,g.mix(g.noise(p,9.,4),(.10,.045,.02),(.20,.10,.05)));mesh('tin',np.concatenate(V),np.concatenate(F),g.done(g('BsdfPrincipled',Base_Color=c,Metallic=g.mix(ru,(.35,.35,.35),(0,0,0)),Roughness=.55)),col=np.concatenate(C),smooth=True);print('tin patches',len(V))
def smoke(spots,wind=(.55,.18)):
    """blue wood smoke of the morning stove: sheets turned to the camera, sheared by the same wind, torn, never opaque; it moves (material.update)"""
    g=NT('smoke');uv=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);u,v=uv.outputs[0],uv.outputs[1];M=g.math;p=g('NewGeometry').outputs['Position'];mv=g('Mapping',Vector=p);s_.append(mv);nz=g.noise(g.scale(mv.outputs[0],(.52,.52,.24)),1.,7,.62,2.6);big=g.noise(g.scale(mv.outputs[0],(.12,.12,.13)),1.,3,.55,.9);w=M('ADD',.060,M('MULTIPLY',v,.25));mid=M('ADD',.5,M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',big,.5),g.ramp(v,.0,.45)),1.05));e=M('DIVIDE',M('SUBTRACT',u,mid),w);b=M('EXPONENT',M('MULTIPLY',M('MULTIPLY',e,e),-2.6));al=M('MULTIPLY',M('MULTIPLY',b,M('ADD',M('MULTIPLY',M('SUBTRACT',1.,g.ramp(v,.0,.22)),.30),M('MULTIPLY',M('ADD',.06,M('MULTIPLY',.94,g.ramp(nz,.36,.70))),M('ADD',.62,M('MULTIPLY',g.ramp(v,.0,.55),.30))))),M('MULTIPLY',g.ramp(v,-.10,.08),M('SUBTRACT',1.,g.ramp(v,.25,1.))));k_=g('SeparateColor',i0=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]).outputs[0];al=M('MULTIPLY',al,M('MULTIPLY',k_,.25));t=g('BsdfTransparent',Color=(1,1,1));d=g('BsdfTranslucent',Color=(.74,.80,.92));d2=g('BsdfDiffuse',Color=(.55,.62,.74));a_=g('AddShader');g.put(a_.inputs[0],d);g.put(a_.inputs[1],d2);m=g('MixShader');g.put(m.inputs[0],al);g.put(m.inputs[1],t);g.put(m.inputs[2],a_)
    V,F,U,C=[],[],[],[];nv=0
    for q,(x,y,z,sc,cam) in enumerate(spots):
        dd=np.array([x-cam[0],y-cam[1]]);dd/=np.linalg.norm(dd);sd=np.array([-dd[1],dd[0]]);k=np.linspace(0,1,18);sh=(1.1,.55,1.7,.8,1.35)[q%5];den=(1.,.55,.75,.4,.6)[q%5];hh=(15,21,11,24,17)[q%5]
        for j,t_ in enumerate(k): h=hh*sc*t_**.9;c=np.array([x,y])+np.array(wind)*h*(.25+sh*2.6*t_)+sd*(.5+.4*(q%3))*math.sin((2.3+q%2*1.4)*t_+x);hw=(.7+(7. if EVEN[0]==1 else 13.)*t_**(1.2 if EVEN[0]==1 else 1.45))*sc*2.2;V+= [np.r_[c-sd*hw,z+h],np.r_[c+sd*hw,z+h]]
        for j in range(17): F.append((nv+2*j,nv+2*j+1,nv+2*j+3,nv+2*j+2));U.append([(0,k[j]),(1,k[j]),(1,k[j+1]),(0,k[j+1])]);C.append((den,den,den))
        nv+=36
    o=mesh('smoke',V,F,g.done(m),uv=np.array(U),col=np.array(C),smooth=True);o.visible_shadow=False;W3=np.array([*wind,1.15]);W3=W3/np.linalg.norm(W3[:2])*.9
    for f_ in(-48,480):                                                                      # the pattern rides on the wind
        mv.inputs['Location'].default_value=tuple(-W3*np.array([1,1,1.3])*f_/24.);mv.inputs['Location'].keyframe_insert('default_value',frame=f_)
    try:
        for fc in g.t.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    except Exception as e: print('smoke keys',e)
    return o
s_=[]
def dull(o,sat=.35,val=.55):
    """take showroom colour out of a downloaded model"""
    for m in o.data.materials:
        if m is None or not m.use_nodes: continue
        g=NT.__new__(NT);g.t=m.node_tree;b=next((n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b is None: continue
        i=b.inputs['Base Color'];src=i.links[0].from_socket if i.links else tuple(i.default_value)[:3];g.put(i,g('HueSaturation',Hue=.5,Saturation=sat,Value=val,Fac=1.,Color=src).outputs[0])
    return o
def heaters(P,r,name):
    """the lying drum and the rack of dark glass tubes that every family has; all of them look south"""
    from basin import sunheat
    P=np.asarray(P,float);k=r.integers(0,3,len(P))
    for j in range(3):
        i=k==j
        if i.any(): instances(bpy.data.objects.get(f'sunheat{j}') or sunheat(j),P[i],r.normal(0,.22,i.sum()),r.uniform(.85,1.05,i.sum()),f'{name}h{j}',.02,r)
def tanks(P,r,name,sc=1.):
    """water on the roofs, no two families from the same shop: the ribbed steel drum, a taller blue or white plastic one with a domed shoulder, a low black one, a box somebody had welded"""
    if 'tankb' not in bpy.data.objects:
        a=np.linspace(0,2*np.pi,29)[:-1];n=28
        def turn(nm,pr,m): V=np.concatenate([np.stack([q*np.cos(a),q*np.sin(a),0*a+z],1) for q,z in pr]);F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)];mesh(nm,V,F,m,smooth=True)
        rib=[(.40+.014*(k%2),.05+.075*k) for k in range(15)]
        turn('tankb',[(.38,0)]+rib+[(.38,1.20),(.30,1.32),(.17,1.38),(.17,1.45),(.01,1.46)],bai.m_plain_('tkblue',(.10,.17,.27),.62));turn('tankw',[(.46,0),(.47,.1),(.465,.45),(.47,.8),(.42,.92),(.24,1.0),(.20,1.0),(.20,1.06),(.01,1.07)],bai.m_plain_('tkwhite',(.38,.375,.35),.7));turn('tankk',[(.52,0),(.55,.08),(.55,.55),(.47,.70),(.22,.78),(.22,.85),(.01,.86)],bai.m_plain_('tkblack',(.03,.03,.032),.55))
        x,y,z=.62,.45,.80;mesh('tankq',np.array([(p*x,q*y,e) for e in(0,z) for p,q in((-1,-1),(1,-1),(1,1),(-1,1))]),[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],bpy.data.objects['tank'].data.materials[0]);st_=bpy.data.objects['tank'].data.materials[0];turn('tankt',[(.33,0),(.335,.04),(.33,.08),(.33,1.42),(.335,1.46),(.33,1.50),(.10,1.60),(.10,1.66),(.01,1.67)],st_)
        L_=.72;V=np.concatenate([np.stack([0*a+q,.36*k_*np.cos(a),.62+.36*k_*np.sin(a)],1) for q,k_ in((-L_-.09,.02),(-L_-.07,.55),(-L_,.98),(-L_+.04,1.),(L_-.04,1.),(L_,.98),(L_+.07,.55),(L_+.09,.02))]);F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(7) for i in range(n)];b0=len(V)
        for q in(-.45,.45): V=np.r_[V,[(q+.04*p_,.30*q_,z_) for z_ in(0.,.42) for p_,q_ in((-1,-1),(1,-1),(1,1),(-1,1))]];F+=[tuple(b0+t for t in f_) for f_ in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))];b0+=8
        mesh('tankl',V,F,st_,smooth=True);[setattr(bpy.data.objects[q],'hide_render',True) for q in('tankb','tankw','tankk','tankq','tankt','tankl')]
    w=r.choice(7,len(P),p=[.17,.20,.15,.12,.12,.12,.12])
    for j,nm in enumerate(('tank','tankb','tankw','tankk','tankq','tankt','tankl')):
        i=w==j
        if i.any(): instances(bpy.data.objects[nm],P[i],r.random(i.sum())*6.28 if j not in(4,6) else AX+r.choice([0,1.571],i.sum())+r.normal(0,.12,i.sum()),r.uniform(.82,1.22,i.sum())*sc,name+nm,.012,r)
def clutter(K,o,U,L,W,HM,free,c0,R0,r):
    """what people put on and between houses: solar heaters, steel tanks, pots, stools, washing"""
    h=np.array(HM);k=r.choice(len(h),26,replace=False);sl=np.array([[*h[i,:2],h[i,2]-.45] for i in k]);heaters(sl[:14]-[0,0,.10],r,'sol2');a=np.linspace(0,2*np.pi,25)[:-1];V=np.concatenate([np.stack([.42*np.cos(a),.42*np.sin(a),0*a+z],1) for z in(0,.35,.37,.7,.72,1.05,1.15)]+[[[0,0,1.25]]]);n=24;F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(6) for i in range(n)]+[(6*n+i,6*n+(i+1)%n,7*n,7*n) for i in range(n)];g=NT('steel');tank=mesh('tank',V,F,g.done(g('BsdfPrincipled',Base_Color=g.mix(g.noise(g('NewGeometry').outputs['Position'],5.,4,.6),(.24,.235,.22),(.46,.46,.45)),Metallic=1.,Roughness=.46)),smooth=True)      # water stands on the flat roofs and on their brick stands, never on tiles
    m=5000;a=r.random(m)*6.283;q=(R0-6)*np.sqrt(r.random(m));x,y=c0[0]+q*np.cos(a),c0[1]+q*np.sin(a);k=free(x,y,.35)&~free(x,y,1.1);x,y=x[k][:420],y[k][:420];z=ground(x,y)+.34;pots=[ph_model(p)[0] for p in('potted_plant_01','potted_plant_02','potted_plant_04','planter_box_02')];w=r.integers(0,4,len(x))
    for j,p in enumerate(pots): i=w==j;instances(p,np.stack([x[i],y[i],z[i]],1),r.random(i.sum())*6.28,r.uniform(.8,1.5,i.sum()),f'pot{j}',.0,r)
    m=1500;a=r.random(m)*6.283;q=(R0-6)*np.sqrt(r.random(m));x,y=c0[0]+q*np.cos(a),c0[1]+q*np.sin(a);k=free(x,y,1.4);x,y=x[k][:34],y[k][:34];washing([(a_,b_,float(ground(a_,b_))+r.uniform(2.1,2.6),AX+r.choice([0,1.571])+r.normal(0,.1),r.uniform(2.6,4.6)) for a_,b_ in zip(x,y)])
EVEN=[1.]                                                                                      # streaks everywhere alike (1) or only where water really runs (ward.py)
def aged(g,c,sz,P):
    """what sixty rainy seasons do to a limewashed wall: runs under the eaves, damp climbing from the ground, grey cement repairs, places where the coat has fallen and the mud brick looks out"""
    M=g.math;uv=g('TexCoord').outputs['UV'];mul=lambda c,k,t:g.mix(k,c,g.mix(1.,c,t,'MULTIPLY'));big=g.noise(P,.23,4,.6)
    # repairs are laid on with a trowel: squarish fields with torn edges, where a hand could reach, not clouds
    pv=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g.scale(uv,(.31,.40,1.)),Scale=1.,Randomness=.9);p3=g('SeparateColor',i0=pv.outputs[1]).outputs;jag=M('ADD',pv.outputs[0],M('MULTIPLY',M('SUBTRACT',g.noise(P,4.2,5,.7),.5),.045));rp=M('MULTIPLY',g.ramp(M('SUBTRACT',jag,M('ADD',.12,M('MULTIPLY',p3[1],.20))),.006,-.006),M('GREATER_THAN',p3[0],.80));c=mul(c,M('MULTIPLY',rp,.8),g.mix(p3[2],(.58,.59,.60),(1.18,1.16,1.12)));
    top=g.ramp(g.noise(g.scale(uv,(5.5,.09,1)),1.,5,.74),.50,.64);c=mul(c,M('MULTIPLY',top,.55*EVEN[0]),(.56,.56,.54));c=mul(c,g.ramp(g.noise(g.scale(P,(1.,1.,1.6)),.47,6,.70),.60,.615),(1.30,1.27,1.20))
    run=g.ramp(g.noise(g.scale(uv,(2.9,.13,1)),1.,7,.70),.47,.70);c=mul(c,M('MULTIPLY',M('MULTIPLY',run,EVEN[0]),g.ramp(big,.42,.66)),(.52,.52,.50));fine=g.ramp(g.noise(g.scale(uv,(23.,.35,1)),1.,3,.6),.52,.72);c=mul(c,M('MULTIPLY',M('MULTIPLY',fine,.5),g.ramp(g.noise(P,.31,4,.6),.40,.66)),(.60,.60,.59))
    damp=g.ramp(M('ADD',sz.outputs[1],M('MULTIPLY',g.noise(P,1.7,5,.66),-2.6)),1.3,-.5);c=mul(c,damp,(.52,.54,.47))
    return g.mix(M('MULTIPLY',g.ramp(g.noise(g.scale(P,(1.,1.,.8)),1.15,7,.74),.645,.655),g.ramp(M('ADD',sz.outputs[1],M('MULTIPLY',g.noise(P,.4,3),3.)),4.2,2.4)),c,g.mix(g.noise(P,9.,3),(.17,.125,.085),(.30,.225,.15)))
def slump(K,A,dp,dn,seed=51):
    """timber frames creep: every roof follows its own rafters and purlins up and down, here and there the battens have gone and the tiles lie in a hollow; rows of tiles wander; single tiles have slid and lie across the others"""
    from scipy.ndimage import map_coordinates
    r=np.random.default_rng(seed);N=r.normal(size=(3,96,96));nz=lambda j,x,y,f:map_coordinates(N[j],np.stack([x*f+7.3*j,y*f+3.1*j])%96,order=3,mode='grid-wrap');P=np.concatenate([q[0] for q in K.tiles if len(q[0])>12]);hx=P[r.choice(len(P),620,replace=False)];hr=r.uniform(.5,1.5,620);hd=r.gamma(2.0,.040,620).clip(.03,.24);T=cKDTree(hx)
    def D(p,low=0.):
        x,y=p[:,0],p[:,1];g=np.asarray(ground(x,y)).ravel();k=np.clip((p[:,2]-g-2.3)/1.5,0,1);o=np.zeros_like(p);ag=np.clip(nz(2,x+11.,y,1/17.)*.62+.42,.10,1.25) if EVEN[0]<1 else 1.;o[:,2]=.024*nz(0,x,y,1/2.3)+(.008 if EVEN[0]<1 else .016)*nz(1,x,y,1/.62);o[:,0]=.022*nz(2,x,y,1/1.6);o[:,1]=.022*nz(1,x+31.,y,1/1.6);d_,i_=T.query(p,k=3,distance_upper_bound=4.)
        for a in range(3): ok=np.isfinite(d_[:,a]);j=i_[ok,a];o[ok,2]-=hd[j]*np.exp(-(d_[ok,a]/hr[j])**2*1.6)
        o[:,2]-=low/np.maximum(ag,.1);return o*(k*ag)[:,None]
    # purlins and rafters follow the roof they carry: no timber may stand out through the tiles
    S=[q for q in K.tiles if len(q[0])>12];P_,X,Y=[np.concatenate([np.asarray(q[j]) for q in S]) for j in range(3)];Nn=np.cross(X,Y);Nn/=np.linalg.norm(Nn,axis=1,keepdims=True);Nn*=np.sign(Nn[:,2:]);fl_=Nn[:,2]<.985;T2=cKDTree(P_[fl_]);Pf,Nf=P_[fl_],Nn[fl_];ct=0
    for m in('brown','red','redp','raft','wood','green','dkw'):
        if m not in K.B: continue
        q=K.B[m][0];v=np.concatenate(q);d_,j=T2.query(v,distance_upper_bound=.85);ok=np.isfinite(d_);i=np.where(ok)[0];j=j[ok];zp=Pf[j,2]-((v[i,:2]-Pf[j,:2])*Nf[j,:2]).sum(1)/Nf[j,2];hi=(v[i,2]>zp-.07)&(v[i,2]<zp+.45);v[i[hi],2]=zp[hi]-.09;ct+=int(hi.sum());q[:]=[v]
    print('timber put back under the tiles',ct);e=.25
    for q in K.tiles:
        P_,X,Y=q
        if len(P_)<3: continue
        Xu=X/np.linalg.norm(X,axis=1,keepdims=True);Yu=Y/np.linalg.norm(Y,axis=1,keepdims=True);jt=r.gamma(1.3,.020,(len(P_),1)).clip(.006,.10);q[1]=Xu+(D(P_+Xu*e)-D(P_-Xu*e))/(2*e)+r.normal(0,1,X.shape)*jt;q[2]=Yu+(D(P_+Yu*e)-D(P_-Yu*e))/(2*e)+r.normal(0,1,X.shape)*jt;q[0]=P_+D(P_)+Xu*r.normal(0,.008,(len(P_),1))+Yu*r.normal(0,.016,(len(P_),1))+[0,0,1]*np.abs(r.normal(0,.007,(len(P_),1)))    # laid by hand, moved by cats and frost
    for m,(q,uv,_) in K.B.items(): v=np.concatenate(q);q[:]=[v+D(v,.035 if m=='dark' else 0.).astype(v.dtype)]
    # tiles that came loose
    S=[q for q in K.tiles if len(q[0])>12];P_,X,Y=[np.concatenate([np.asarray(q[j]) for q in S]) for j in range(3)];near=np.where((np.abs((P_[:,:2]-A)@dn)<36)&((P_[:,:2]-A)@dp>-6))[0];c=r.choice(near,720);i=np.repeat(c,r.integers(1,6,720));n=len(i);Z=np.cross(X[i],Y[i]);Z/=np.linalg.norm(Z,axis=1,keepdims=True);Z*=np.sign(Z[:,2:]);a=r.normal(0,.55,n);u=r.normal(0,.30,(n,2));p=P_[i]+X[i]*u[:,:1]+Y[i]*(u[:,1:]-.15)+Z*r.uniform(.055,.085,n)[:,None];x=X[i]*np.cos(a)[:,None]+Y[i]*np.sin(a)[:,None];y=Y[i]*np.cos(a)[:,None]-X[i]*np.sin(a)[:,None];K.tiles.append([p,x+Z*r.normal(0,.05,(n,1)),y+Z*r.normal(.03,.06,(n,1))]);K.age[len(K.tiles)-1]=(.7,.2);
    ho=cKDTree(P_[r.choice(near,420)]);gone=0                                                    # where a tile is missing the boards lie open
    for k,q in enumerate(K.tiles[:-1]):
        if len(q[0])<13: continue
        d_=ho.query(q[0])[0];kp=~((d_<.24)&(r.random(len(d_))<.8));gone+=int((~kp).sum())
        for j in range(3): q[j]=q[j][kp]
    print('roofs slumped',len(hx),'loose tiles',n,'missing',gone)
def m_pane():
    """old window glass: dark room behind, the sky in front, never quite flat; here and there a curtain, newspaper, a pane that is missing"""
    g=NT('k_pane');M=g.math;P=g('NewGeometry').outputs['Position'];c=g('TexWhiteNoise',Vector=g('VectorMath',_set={'operation':'FLOOR'},i0=g.scale(P,(.45,.45,.45))).outputs[0]);q=g('SeparateColor',i0=c.outputs[1]).outputs;cur=M('MULTIPLY',M('GREATER_THAN',q[0],.52),g.ramp(M('SINE',M('MULTIPLY',g('SeparateXYZ',Vector=P).outputs[0],44.)),-1.,1.,.72,1.));col=g.mix(cur,(.012,.013,.014),g.mix(q[1],(.20,.17,.125),(.33,.33,.31)));col=g.mix(g.ramp(g.noise(P,6.,4,.7),.52,.72),col,(.085,.078,.066))
    b=g('BsdfPrincipled',Base_Color=col,Roughness=g.mix(g.ramp(g.noise(P,3.,4,.7),.40,.66),(.05,)*3,(.34,)*3),Normal=g.bump(g.noise(P,1.9,2,.5),.035));b.inputs['Specular IOR Level'].default_value=.62;on=M('GREATER_THAN',q[2],.935);b.inputs['Emission Strength'].default_value=1.;bri=M('ADD',.28,M('MULTIPLY',M('POWER',q[1],2.),1.05));kind=M('GREATER_THAN',M('FRACT',M('MULTIPLY',q[0],7.3)),.72);warm=g.mix(q[0],(.60,.27,.080),(.52,.38,.20));lit=g.mix(1.,g.mix(1.,g.mix(kind,warm,(.34,.42,.44)),g('CombineXYZ',X=bri,Y=bri,Z=bri),'MULTIPLY'),g.mix(g.ramp(g.noise(P,2.3,3,.6),.30,.70),(.25,.22,.18),(1.25,1.2,1.1)),'MULTIPLY');g.put(b.inputs['Emission Color'],g.mix(M('MULTIPLY',on,M('ADD',.45,M('MULTIPLY',cur,.55))),(0.,0.,0.),lit));return g.done(b)
def maize(K,m,xs,n1,ez):
    """cobs plaited by their husks, every string its own length and some gaps between: a ragged curtain on a pole, not a yellow board"""
    q=np.random.default_rng(int(abs(xs[0][0]*977+ez*131))%99991);K.box('brown',xs[0][0]-.25,xs[-1][0]+.25,n1+.14,n1+.17,ez-.19,ez-.16)
    for x in np.arange(xs[0][0],xs[-1][0],.19):
        if q.random()<.16: continue
        x=x+q.normal(0,.025);L=q.choice([.35,.6,.85,1.05])*q.uniform(.85,1.1);K.box('brown',x-.008,x+.008,n1+.15,n1+.165,ez-.2-L,ez-.17)
        for z in np.arange(.06,L,.075):
            w=.060*(1-.45*(z/L)**3)
            for sd in(-1,1):
                if q.random()<.08: continue
                c=x+sd*w*q.uniform(.5,1.);l=q.uniform(.10,.16);t=q.uniform(.019,.026);y=n1+.155+q.uniform(-.03,.045);zt=ez-.2-z+q.uniform(-.02,.02);K.box(m if q.random()<.86 else 'brown',c-t,c+t,y-t,y+t,zt-l,zt)
def backs(K,seed=31):
    """the sides a house does not show the street: rafter ends, a mean little window with bars, the meter and its cable, a downpipe, maize drying under the eaves"""
    r=np.random.default_rng(seed);K.sg=1;K.alias={}
    for (s0,s1,n0,n1,H,rz,sg,org),fr in K.tinf:
        frame(fr);K.fr=fr.copy();K.org=org;L,D=s1-s0,n1-n0;ov=.55 if D>4 else .32;pit=(rz-H)/max(D/2,.1);ez=H-ov*pit+.1;[K.box('brown',x-.035,x+.035,n1-.1,n1+ov-.05,ez-.12,ez-.03) for x in np.arange(s0,s1,.36)]
        def window(at,w,h,z,put):
            put('pane',at,at+w,0,.036,z,z+h);k='brown' if r.random()<.7 else 'kerb';[put(k,at-.05,at+w+.05,0,.066,q-.03,q+.03) for q in(z,z+h)];[put(k,q-.03,q+.03,0,.066,z,z+h) for q in(at,at+w)];put('kerb',at-.12,at+w+.12,0,.11,z-.11,z-.04);'drip' in K.M and put('drip',at-.14,at+w+.14,.002,.007,z-.11-r.uniform(.4,1.1),z-.11);u=r.random()
            if u<.45: [put('black',q-.008,q+.008,.066,.084,z,z+h) for q in np.arange(at+.1,at+w,.115)]
            elif u<.65: put('brown',at+.02,at+w*r.uniform(.45,.98),.02,.052,z+.02,z+h-.02)
            else: put(k,at+w/2-.025,at+w/2+.025,0,.052,z,z+h)
        back=lambda m,a,b,e,f,z0,z1:K.box(m,a,b,n1+e,n1+f,z0,z1)
        if L>3.6 and r.random()<(.62 if H<4.2 else .95):
            for x in(np.sort(r.uniform(s0+.6,s1-1.6,int(r.integers(1,4))))): window(x,r.uniform(.42,.85),r.uniform(.5,1.0),H-r.uniform(1.35,1.9),back)
        def cable(put,a,b,z):
            x=np.linspace(a,b,13);y=z-.05*np.abs(np.sin(np.linspace(0,math.pi*r.integers(2,5),13)))+np.cumsum(r.normal(0,.012,13));[put('black',x[i],x[i+1],.0,.028,y[i]-.012,y[i]+.012) for i in range(12)]
            if r.random()<.6: q=a+(b-a)*r.uniform(.05,.3);put('kerb',q,q+.30,0,.14,z-.75,z-.32);put('black',q+.13,q+.155,0,.03,z-.34,z)
        if r.random()<.55: cable(back,s0+.1,s1-.1,H-r.uniform(.30,.75))
        if r.random()<.45: x=s0+.35 if r.random()<.5 else s1-.4;back('kerb',x,x+.075,.02,.10,.1,H-.05)
        if r.random()<.13: m='goods1' if r.random()<.7 else 'goods0';a=r.uniform(s0+.3,s1-1.5);xs_=[(x,r.uniform(.16,.42)) for x in np.arange(a,min(a+r.uniform(1.,2.6),s1-.2),.105)];maize(K,m,xs_,n1,ez) if EVEN[0]<1 else [K.box(m,x-.04,x+.04,n1+.12,n1+.20,ez-.22-h_,ez-.16) for x,h_ in xs_]
        for e,d in((s0,-1),(s1,1)):
            side=lambda m,a,b,p,q,z0,z1:K.box(m,e+d*p,e+d*q,a,b,z0,z1)
            if D>3.2 and r.random()<.34: window(r.uniform(n0+.5,n1-1.3),r.uniform(.4,.75),r.uniform(.45,.85),H-r.uniform(1.2,2.0),side)
            elif D>3.2 and H>4.2:                                                             # a house of two storeys that stands above its neighbours is never blind on the side they see
                for z_ in (H-1.75,H-4.35)[:2 if r.random()<.5 else 1]: window(r.uniform(n0+.5,n1-1.5),r.uniform(.6,1.0),r.uniform(.8,1.15),max(z_,.9),side)
            if r.random()<.36: cable(side,n0+.1,n1-.1,H-r.uniform(.2,.9))
    frame(EX0)
def flue(K,A,dp,dn,spots,seed=8):
    """a brick chimney on the house nearest to each wanted spot; returns where its smoke starts"""
    r=np.random.default_rng(seed);O=[];C=np.array([[((q[0]+q[1])/2)*fr[0]-((q[2]+q[3])/2)*fr[1],((q[0]+q[1])/2)*fr[1]+((q[2]+q[3])/2)*fr[0]] for q,fr in K.tinf]);big=np.array([(q[1]-q[0])*(q[3]-q[2]) for q,_ in K.tinf])>24
    for a,b,sc in spots:
        w=A+dp*a+dn*b;i=int(np.argmin(np.hypot(*(C-w).T)+1e3*~big));(s0,s1,n0,n1,H,rz,sg,org),fr=K.tinf[i];frame(fr);K.fr=fr.copy();K.sg=1;K.org=org;K.alias={};s=s0+(s1-s0)*r.uniform(.25,.4);n=(n0+n1)/2+.85;t=rz+r.uniform(.55,.8);K.box('brick',s-.26,s+.26,n-.26,n+.26,H,t);K.box('kerb',s-.31,s+.31,n-.31,n+.31,t,t+.07);K.box('black',s-.14,s+.14,n-.14,n+.14,t+.07,t+.09);O.append((s*fr[0]-n*fr[1],s*fr[1]+n*fr[0],t+org+.05,sc,A+dp*30))
    frame(EX0);return O
def skyline(A,dp,dn,seed=19):
    """the edge of the old town is not a row of bare blocks: big trees between them, and on every flat roof a stair hut, a tank, a heater"""
    r=np.random.default_rng(seed);n=900;a=r.uniform(170,470,n);b=a*np.tan(np.radians(r.uniform(-19,19,n)));p=A+a[:,None]*dp+b[:,None]*dn;k=(np.sin(b/17+2*np.sin(a/41))+np.sin(b/7+a/29)+r.normal(0,.35,n))>.30;p=p[k];g=shapely.from_wkb(np.load(G+'b_wkb.npy',allow_pickle=True));tr=shapely.STRtree(g);hit=np.unique(tr.query(shapely.points(p[:,0],p[:,1]),predicate='dwithin',distance=1.2)[0]);k=np.ones(len(p),bool);k[hit]=False;p=p[k][:170];plant(p[:,0],p[:,1],r.lognormal(2.0,.34,len(p)).clip(4,14.5),dict(ever0=.30,ever1=.16,ever2=.24,ever3=.18,euc0=.04,gold0=.06,rust0=.02),seed,'edge',full=True);plant(p[:,0]+1.1,p[:,1]-.9,r.lognormal(1.9,.30,len(p)).clip(4,12.),dict(ever0=.40,ever1=.20,ever2=.24,ever3=.16),seed+5,'edgeb',full=True);print('edge trees',len(p))
    q=np.load(G+'tex/slabs.npy');u=q[:,:2]-A;k=(u@dp>120)&(u@dp<620)&(np.abs(u@dn)<.42*(u@dp))&(q[:,4]>2.4)&(q[:,5]>2.);q=q[k];V,F=[],[];T=[];Hx=[];nv=0
    for x,y,z,th,l,w in q[:,:6]:
        c,s=math.cos(th),math.sin(th);W=lambda i,j:(x+i*c-j*s,y+i*s+j*c)
        for _ in range(1 if l*w<60 else 2):
            i,j=r.uniform(-.7,.7)*l,r.uniform(-.6,.6)*w;a_,b_,h=r.uniform(1.1,1.7),r.uniform(1.1,1.9),r.uniform(1.9,2.6);V+=[(*W(i+p_*a_,j+q_*b_),z+e) for e in(-.2,h) for p_,q_ in((-1,-1),(1,-1),(1,1),(-1,1))];F+=[tuple(nv+t for t in f) for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7))];nv+=8
        for _ in range(int(r.integers(0,3))): T.append((*W(r.uniform(-.8,.8)*l,r.uniform(-.8,.8)*w),z+r.uniform(0,.9)))
        if r.random()<.5: Hx.append((*W(r.uniform(-.6,.6)*l,r.uniform(-.5,.5)*w),z))
    if V: mesh('huts',np.array(V),F,bai.m_plain_('hutc',(.27,.265,.25),.95));print('huts',len(V)//8,'tanks',len(T))
    if T and 'tank' in bpy.data.objects: tanks(np.array(T),r,'tk3',1.05)
    if Hx: heaters(np.array(Hx)+[0,0,1.05],r,'sol3')
def dull():
    """dawn light, and late in the season: the yard ginkgos are straw and ochre, not lamp yellow"""
    for m in bpy.data.materials:
        if m.name.startswith('ginkgo_leaf') and m.node_tree and not m.get('dull'):
            t=m.node_tree;m['dull']=1
            for l in [l for l in t.links if l.to_node.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT','BSDF_DIFFUSE') and l.to_socket.name in('Base Color','Color')]:
                a,b=l.from_socket,l.to_socket;h=t.nodes.new('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=.74;h.inputs['Value'].default_value=.74;h.inputs['Hue'].default_value=.508;t.links.new(a,h.inputs['Color']);t.links.new(h.outputs[0],b)
def roof_shot():
    import film as f
    bai.HUE=float(os.environ.get('HU','.55'))
    c0=np.array([698.,-434.]);R0=135.;E_=lambda k,d:float(os.environ.get(k,d));sky('hilly_terrain_01_puresky',128);f.basin();import basin as bs;bs.WALL=E_('BW',.50);MX=dict(ever0=.22,ever1=.17,ever2=.22,ever3=.18,euc0=.04,pine1=.03,gold0=.055,rust0=.035);sk=lambda x,y:np.hypot(x-c0[0],y-c0[1])<R0;buildings(1900,-900,3300,skip=sk);trees(1500,-700,2700,mix=MX);forest((9000,-6500,15500,3500),1/900.);o,U,L,W=rects(*c0,R0)
    # long measured blocks are really rows of adjoining houses; open ground inside the wards is really more courtyards
    r_=np.random.default_rng(12);O2,U2,L2,W2_=[],[],[],[]
    for c_,u_,l_,w_ in zip(o,U,L,W):
        m_=max(1,int(round(l_/11.5)));e_=np.sort(np.r_[-l_/2,(np.linspace(-l_/2,l_/2,m_+1)[1:-1]+r_.uniform(-1.6,1.6,m_-1)),l_/2])
        for a_,b_ in zip(e_[:-1],e_[1:]): O2.append(c_+u_*(a_+b_)/2+np.array([-u_[1],u_[0]])*(r_.normal(0,.22) if m_>1 else 0));U2.append(u_);L2.append(b_-a_);W2_.append(w_)
    o,U,L,W=[list(q) for q in(O2,U2,L2,W2_)];n0_=len(o);t_=np.linspace(-1,1,7);g_=np.array([(p,q) for p in t_ for q in(-1,-.33,.33,1)])
    for _ in range(9000):
        a_=r_.random()*6.283;q_=(R0-3)*math.sqrt(r_.random());c_=c0+q_*np.array([math.cos(a_),math.sin(a_)])
        if np.hypot(c_[0]-554,c_[1]+363)<24: continue
        th=AX+r_.normal(0,.035)+(1.5708 if r_.random()<.45 else 0);u_=np.array([math.cos(th),math.sin(th)]);v_=np.array([-u_[1],u_[0]]);l_,w_=r_.uniform(7.5,13.5),r_.uniform(4.2,6.4);p=c_+g_[:,:1]*(l_/2+.9)*u_+g_[:,1:]*(w_/2+.9)*v_;ok=True;C_,Uu,Ll,Ww=np.array(o),np.array(U),np.array(L),np.array(W);near=np.hypot(*(C_-c_).T)<30
        for a,b,c,d in zip(C_[near],Uu[near],Ll[near],Ww[near]):
            e=p-a
            if ((np.abs(e@b)<c/2)&(np.abs(e@np.array([-b[1],b[0]]))<d/2)).any(): ok=False;break
        if ok: o.append(c_);U.append(u_);L.append(l_);W.append(w_)
    print('measured',n0_,'added',len(o)-n0_);o,U,L,W=[np.array(q) for q in(o,U,L,W)];import ward;bai.Kit.more={**bai.Kit.more,'pane':m_pane,**ward.MORE};bai.MENDED[0]=.34;EVEN[0]=.30;VARY[0]=True;K=ward.Ward();K.lan=[];K.flats=[];K.tinf=[];K.sags={};K.acw=[];r=np.random.default_rng(4);K.rng=r;K.sagk_age=True;K.endvar=True;K.ends=(.66,.90);K.smooth_ridge=True;K.ragged=True;K.laid=True
    # each family built, limewashed and repaired in its own decade
    K.M.update(plaster=scan('k_plasterR','white_plaster_02',2.6,notile=True,wet=.62,val=1.08,sat=.45,extra=aged),plaster2=scan('k_plaster2R','grey_plaster_02',3.7,notile=True,wet=.50,sat=.38,val=1.02,extra=aged),mort=scan('k_mort','grey_plaster_02',.9,sat=.5,val=.36,bump=1.5),cemf=scan('k_cemf','grey_plaster_02',3.1,notile=True,wet=.85,sat=.4,val=.74,box=True,extra=aged),mud=scan('k_mud','grey_plaster_02',4.1,notile=True,wet=.6,tint=(1.30,1.02,.70),sat=.5,val=.92,extra=aged),cem=scan('k_cem','grey_plaster_02',2.4,notile=True,wet=.5,sat=.35,val=.82,extra=aged),cream=scan('k_cream','plastered_wall_02',2.4,notile=True,wet=.5,tint=(1.04,.98,.86),sat=.6,val=1.0,extra=aged),ash=scan('k_ash','plastered_wall_02',3.3,notile=True,wet=.85,tint=(.93,.95,.96),sat=.35,val=.78,extra=aged),rub=scan('k_rub','castle_wall_slates',3.1,notile=True,sat=.50,val=.74,extra=aged),stone=scan('k_stoneR','castle_wall_slates',2.5,notile=True,sat=.30,val=.60,extra=aged),cobble=scan('k_cob','grey_stone_path',2.3,notile=True,sat=.5,val=1.5,extra=aged));A_=[({},.30),({'plaster':'cream'},.17),({'plaster':'ash','plaster2':'ash','stone':'cobble'},.17),({'plaster':'mud','plaster2':'mud','stone':'rub'},.12),({'plaster':'cem','stone':'cem'},.10),({'plaster':'plaster2','stone':'rub'},.14)];A_p=np.array([q[1] for q in A_]);A_p/=A_p.sum();far=np.hypot(o[:,0]-554,o[:,1]+363)>15;A,B_=np.array([586.,-379.]),np.array([752.,-462.]);sol=[];HM=[];nf=0
    dp=(B_-A)/np.linalg.norm(B_-A);dn=np.array([-dp[1],dp[0]]);TR=[]
    for a_,b_ in((47.,-9.5),(70.,12.),(104.,-12.),(139.,9.)):                                    # four drying terraces within sight, no more
        q_=np.where(far&(W>3.4)&(L*W>26)&(L*W<85))[0];q_=[j_ for j_ in q_ if j_ not in TR];TR.append(q_[int(np.argmin(np.hypot(*(o[q_]-(A+dp*a_+dn*b_)).T)))])
    for i in np.where(far&(W>2.4))[0]:
        u=U[i]*(1 if r.random()<.5 else -1);frame(u);K.fr=u.copy();s,n=o[i]@bai.EX,o[i]@bai.EN;l,w=L[i]-.25,min(W[i],11.)-.2;org=float(ground(*o[i]))+.34;ab=B_-A;t=np.clip(((o[i]-A)@ab)/(ab@ab),-.2,1.3);dist=np.linalg.norm(o[i]-A-ab*t);fl=1 if l*w<30 else int(r.choice([1,2,2]))
        K.alias=A_[int(r.choice(len(A_),p=A_p))][0];K.sagk=float([r.uniform(.012,.05),r.uniform(.07,.22),r.uniform(.24,.54)][int(r.choice(3,p=[.36,.42,.22]))]) if l>6 else .04;t0_=len(K.tiles);age_=(float(np.clip([r.normal(.04,.05),r.normal(.90,.09),r.beta(1.6,1.9)][int(r.choice(3,p=[.24,.24,.52]))],0,1)),float(r.beta(1.2,1.6)))
        al_=float((o[i]-A)@ab/np.linalg.norm(ab));bare_=dist<17 and al_<62                  # no bare concrete box right under the first wingbeats
        if i in TR: K.alias=({'plaster':'plaster2'},{'plaster':'mud'},{'plaster':'plaster2'},{'plaster':'cem'})[TR.index(i)];flat_house(K,s-l/2,s+l/2,n-w/2,n+w/2,(3.5,3.9,3.4,4.3)[TR.index(i)],org,sol);top=5.;nf+=1
        elif r.random()<.07 and l*w>40 and dist>42: flat_house(K,s-l/2,s+l/2,n-w/2,n+w/2,3.*fl+.2,org,sol);top=3.*fl+1.2;nf+=1
        else: low_=K.family();K.alias=dict(K.alias,**({'mort':'mortd'} if K.sr.random()<.55 else {}));K.house(s-l/2,s+l/2,n-w/2,w,fl,1,skirt=False,org=org,ov=.55 if w>4 else .32,low=low_,shop=False);K.plain=False;top=K.tops[-1][5];K.tinf.append((K.tops[-1],K.fr.copy()));K.sags[round(K.tops[-1][0],3)]=K.sagk;K.acw+=[(*W2(np.array([q[0]]),np.array([q[1]]))[0],q[2]+q[4],math.atan2(K.fr[1],K.fr[0])) for q in K.ac if fl>1];K.ac.clear()
        K.age.update({q:age_ for q in range(t0_,len(K.tiles))});HM.append((*o[i],top+org,max(l,w)/2))
    dp=(B_-A)/np.linalg.norm(B_-A);dn=np.array([-dp[1],dp[0]]);FL=flue(K,A,dp,dn,((92,-14,.75),(176,31,1.05),(232,22,1.5),(128,-33,.8),(262,-46,1.7)));backs(K);ward.stains(K);SH_=ward.sheds(K,(o,U,L,W),A,dp,dn,frame);frame(EX0)
    K.alias={};K.sagk=0.;print('houses',len(HM),'flat',nf);wuhua(K);frame(EX0);K.lamps=[]
    xs=np.arange(-R0,R0+.1,3.);X,Y=np.meshgrid(xs+c0[0],xs+c0[1]);Z=ground(X.ravel(),Y.ravel())+.34;m=len(xs);i=np.arange(m*m).reshape(m,m);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);V=np.stack([X.ravel(),Y.ravel(),Z],1);F=F[np.hypot(V[F].mean(1)[:,0]-c0[0],V[F].mean(1)[:,1]-c0[1])<R0-2];slump(K,A,dp,dn);mesh('lanes',V,F,scan('lanes','grey_stone_path',3.2,sat=.5,val=.62),uv=V[F][...,:2]);K.flush()
    q=np.array([(s*fr[0]-n*fr[1],s*fr[1]+n*fr[0],z+org,math.atan2(fr[1],fr[0])) for s,n,z,_,org,fr in sol]).reshape(-1,4)
    if len(q): heaters(q[:,:3]+[0,0,1.05],r,'sol')
    # weeds and moss tufts rooted between the tiles
    P,Xd,Yd=[np.concatenate(a) for a in zip(*K.tiles)];k=r.choice(len(P),2600,replace=False);g=[o for o in ph_model('grass_medium_01')];instances(g[0],P[k]+[0,0,.02],r.random(len(k))*6.28,r.uniform(.25,.75,len(k)),'weed',.3,r)
    if len(g)>1: instances(g[1],P[k[:1200]]+[.05,0,.02],r.random(1200)*6.28,r.uniform(.25,.7,1200),'weed1',.3,r)
    # courtyards: garden trees, boundary walls with tiled copings, washing, tanks
    ce,Ux,Lx,Wx=o[W>2.4],U[W>2.4],L[W>2.4],W[W>2.4]
    def free(px,py,m): 
        q=np.ones(len(px),bool)
        for c_,u_,l_,w_ in zip(ce,Ux,Lx,Wx): d_=np.stack([px-c_[0],py-c_[1]],1);q&=(np.abs(d_@u_)>l_/2+m)|(np.abs(d_@np.array([-u_[1],u_[0]]))>w_/2+m)
        return q
    n_=2600;a_=r.random(n_)*6.283;q_=(R0+4)*np.sqrt(r.random(n_));px,py=c0[0]+q_*np.cos(a_),c0[1]+q_*np.sin(a_);k_=free(px,py,.9)&(np.hypot(px-554,py+363)>17);px,py=px[k_][:330],py[k_][:330];ht=r.lognormal(1.55,.42,len(px)).clip(1.4,9.5);ab_=(B_-A)/np.linalg.norm(B_-A);al=(np.stack([px,py],1)-A)@ab_;of=(np.stack([px,py],1)-A)@np.array([-ab_[1],ab_[0]]);cl=(np.abs(of)<42)&(al>-8)&(al<235)
    # what the bird passes close by: scanned trees with every twig, and ginkgos from the street, not foliage cards
    from air import plants as lib_;rn=np.random.default_rng(140);cn=np.where(cl)[0];big=cn[np.argsort(-ht[cn])];gk=np.array([i for i in big if ht[i]>3.6][1::7][:4]+[i for i in cn if 96<al[i]<150 and abs(of[i])<13 and ht[i]>3.][:2],int);gk=np.unique(gk);sc=np.setdiff1d(cn,gk)
    plant(px[~cl],py[~cl],ht[~cl],dict(ever0=.26,ever1=.13,ever2=.28,ever3=.16,gold0=.030,rust0=.045,pine1=.095),14,'yard',full=True);[plant(px[k_]+j_*.5,py[k_]-j_*.4,ht[k_]*(1.05-.10*j_),dict(near0=.52,near1=.48),15+40*j_,'yardn'+'ab'[j_],tilt=.06) for j_ in(0,1) for k_ in [sc if j_==0 else sc[((np.c_[px,py][sc]-A)@((B_-A)/np.linalg.norm(B_-A)))>50]]]
    if len(gk):
        kd=rn.choice([1,2,3],len(gk));G_=lib_([f'gn{i}{e}' for i in(1,2,3) for e in('','_lv')]);yw=rn.random(len(gk))*6.283;gz=ground(px[gk],py[gk])+.25
        for i in(1,2,3):
            k=kd==i
            if not k.any(): [bpy.data.objects.remove(G_[f'gn{i}{e}']) for e in('','_lv')];continue
            for e in('','_lv'): instances(G_[f'gn{i}{e}'],np.stack([px[gk][k],py[gk][k],gz[k]],1),yw[k],ht[gk][k].clip(5.2,9.5)/12.4,f'yardg{i}{e}',.02,np.random.default_rng(i))
    dull()
    print('yard trees',len(px),'near scans',len(sc),'ginkgos',len(gk));clutter(K,o,U,L,W,HM,free,c0,R0,r)
    dp=(B_-A)/np.linalg.norm(B_-A);lived(K,r,A,dp,HM,c0,R0,free);K.B and K.flush2();ward.sheets(K,SH_,A,dp,dn,);Q_=ward.eaveslines(K,A,dp,dn);Q_ and washing(Q_,37)
    if K.acw:
        q=np.array(K.acw);h_=np.array(HM);kk=np.ones(len(q),bool)
        for c_,u_,l_,w_,t_ in zip(o[W>2.4],U[W>2.4],L[W>2.4],W[W>2.4],[h_[np.argmin(np.hypot(*(h_[:,:2]-c).T)),2] for c in o[W>2.4]]): e_=q[:,:2]-c_;kk&=~((np.abs(e_@u_)<l_/2+.2)&(np.abs(e_@np.array([-u_[1],u_[0]]))<w_/2-.3)&(q[:,2]<t_))
        K.acw=q[kk];print('aircon',len(kk),kk.sum())
    if len(K.acw): qa=np.random.default_rng(7);q=np.array(K.acw);q=q[qa.random(len(q))<.42];q[:,2]+=qa.uniform(-.5,.45,len(q));q[:,3]+=0.;instances(ph_model('exterior_aircon_unit')[0],q[:,:3],q[:,3],np.ones(len(q)),'acs')
    dn=np.array([-dp[1],dp[0]]);pass
    ti=np.where(np.abs((P[:,:2]-A)@dn)<34)[0];ti=ti[(np.sin(P[ti,0]*.55+2*np.sin(P[ti,1]*.4))+r.normal(0,.5,len(ti)))>.9];ti=r.choice(ti,min(3400,len(ti)),replace=False);instances(g[0],P[ti]+[0,0,.02],r.random(len(ti))*6.28,r.lognormal(-.25,.45,len(ti)).clip(.3,1.9),'weed2',.3,r)
    m_=900;a_=r.random(m_)*6.283;q_=(R0-20)*np.sqrt(r.random(m_));px,py=c0[0]+q_*np.cos(a_),c0[1]+q_*np.sin(a_);k_=free(px,py,1.2);px,py=px[k_][:44],py[k_][:44];import people;people.WINTER[0]=True;people.COATS[0]=.8;people.ROOM[0]=True;from people import Person,ALL,line,dress;PP=[]
    for i_,(a_,b_) in enumerate(zip(px,py)): nm=ALL[(i_*7)%len(ALL)];sx='f' if 'Female' in nm else 'm';w_=i_%3>0;yw=AX+r.choice([0,1.571,3.142,4.712]);PP.append(dress(Person(nm,f"{sx}_{'walk_stroll_01' if w_ else 'gestic_talk_neutral_02'}",300+i_,path=line((a_,b_),(a_+math.cos(yw)*4,b_+math.sin(yw)*4),.05,i_) if w_ else None,at=(a_,b_),yaw=yw,h=1.25 if 'Child' in nm else None),900+i_))
    top_=[];ok_=0
    for s0,s1,n0,n1,H_,org_,fr_ in sorted(K.flats,key=lambda q:abs((np.array([(q[0]+q[1])/2*q[6][0]-(q[2]+q[3])/2*q[6][1],(q[0]+q[1])/2*q[6][1]+(q[2]+q[3])/2*q[6][0]])-A)@dn)):
        if (s1-s0)*(n1-n0)<18 or ok_>=3: continue
        c_=lambda u_,v_:np.array([u_*fr_[0]-v_*fr_[1],u_*fr_[1]+v_*fr_[0]])
        if not 12<(c_((s0+s1)/2,(n0+n1)/2)-A)@dp<150: continue
        ok_+=1
        for k_ in range(1+(ok_%3==0)):
            a_,b_=c_(s0+(s1-s0)*r.uniform(.3,.6),n0+(n1-n0)*r.uniform(.25,.6));nm=['Female_Adult_14','Male_Adult_07','Female_Adult_09','Female_Adult_05','Male_Adult_12'][(ok_+2*k_)%5];sx='f' if 'Female' in nm else 'm';q_=dress(Person(nm,f"{sx}_{'gestic_talk_neutral_02' if k_ else 'idle_look_around_01'}",640+ok_+20*k_,at=(a_,b_),yaw=r.random()*6.28,h=1.58 if sx=='f' else 1.7),860+ok_+20*k_);q_.zf=org_+H_+.03;[bpy.data.objects.remove(x[1]) for x in getattr(q_,'acc',None) or [] if x[0]=='parasol'];q_.acc=[x for x in getattr(q_,'acc',None) or [] if x[0]!='parasol'];PP.append(q_)      # nobody sits under a parasol up there
    print('on the flat roofs',ok_);Wl=[]
    for s0,s1,n0,n1,H_,org_,fr_ in K.flats:                                                   # washing on the terraces, hung out before the sun is over the hill
        c_=lambda u_,v_:np.array([u_*fr_[0]-v_*fr_[1],u_*fr_[1]+v_*fr_[0]]);m_=c_((s0+s1)/2,(n0+n1)/2)-A
        if abs(m_@dn)>40 or not 20<m_@dp<170: continue
        for v_ in(.35,.62): p_=c_(s0+(s1-s0)*.55,n0+(n1-n0)*v_);Wl.append((*p_,org_+H_+1.95,math.atan2(fr_[1],fr_[0])+r.normal(0,.04),min(s1-s0-1.2,5.2)))
    if Wl: washing(Wl,23);print('washing lines up there',len(Wl))
    Lw=[];h=np.array(HM)
    for _ in range(46): i,j=r.integers(0,len(h),2);d=np.hypot(*(h[i,:2]-h[j,:2])); d<48 and d>9 and Lw.append((h[i,:3]-[0,0,1.2],h[j,:3]-[0,0,1.2]))
    if Lw: wires(Lw,0,sag=.6)
    skyline(A,dp,dn)
    tx=np.random.default_rng(3).uniform(-150,150,(900,2))+c0;LAY=(*[float(q) for q in np.linalg.lstsq(np.c_[tx,np.ones(900)],np.asarray(ground(tx[:,0],tx[:,1])).ravel(),rcond=None)[0]],E_('MH',3.4),E_('MV',560.),.75) if E_('MV',560.) else None;print('ground plane',LAY)
    apply(lay=LAY,vis=E_('LV',2300),H=E_('LH',56),gain=E_('LG',.85),patch=.62,glow=E_('LW',.85),skip={m.name for m in bpy.data.materials if m.name.startswith('k_drip')});ward.hazed();smoke(FL+[(*(A+dp*330+dn*40),float(ground(*(A+dp*330+dn*40)))+6.5,2.1,A+dp*30)]);n1=f.noise1;tree_=cKDTree(P[:,:2]);S=np.linspace(-20,190,211);d=(B_-A)/np.linalg.norm(B_-A);nn=np.array([-d[1],d[0]]);prof=[]
    for s in S: k=tree_.query_ball_point(A+d*s,4.2);prof.append(max([P[k,2].max()] if k else [float(ground(*(A+d*s)))+3.]))
    prof=np.array(prof);env=np.maximum.reduce([np.roll(prof,-j) for j in range(-2,6)]);w=np.hanning(23)[1:-1];env=np.convolve(np.pad(env,10,'edge'),w/w.sum(),'valid')
    # the long version goes on where the first four seconds ended: slower, a flock of pigeons goes up from a ridge ahead and wheels through the light, the head follows it round
    from scipy.interpolate import PchipInterpolator;VK=PchipInterpolator((4.3,6.,8.,10.,13.4),(17.8,14.2,10.6,12.4,14.6));IK=VK.antiderivative();run=lambda t:13.5*t+.5*t*t if t<=4.3 else 13.5*4.3+.5*4.3**2+float(IK(min(t,13.4))-IK(4.3))+max(t-13.4,0)*14.6
    HK=PchipInterpolator((4.6,5.35,5.55,6.2,7.0,8.6,8.85,9.5,11.0,11.25,12.6,13.6),np.array([(0,0),(0,0),(-5.5,1.2),(-3.,2.2),(4.5,3.2),(11.,3.6),(10.5,2.8),(1.5,.6),(-1.,.2),(-6.5,-.8),(-5.,-1.),(-3.,-3.)]));turn=lambda t:HK(min(max(t,4.6),13.6))
    import birds;NP=24;PG,pv=birds.flock(NP,31,'pigeon');rp=np.random.default_rng(8);PS=rp.uniform(.62,.72,NP);PF=np.c_[rp.normal(0,2.6,NP),rp.normal(0,2.2,NP),rp.normal(0,1.1,NP),rp.uniform(0,.55,NP),rp.random(NP)*6.28]
    # seconds, metres along the course, to the left, over the roofs: up from the ridge, across the sun, round behind the left shoulder
    FK=np.array([(4.9,120,-8.,-3.),(5.4,119.5,-8.4,-.6),(6.0,119.,-9.2,2.6),(6.8,122.,-5.,5.4),(7.8,131.,3.5,8.0),(8.8,143.,13.,10.4),(9.8,150.,16.,11.6),(10.8,151.,6.,11.),(11.8,158.,-9.,10.2),(13.6,172.,-26.,11.)],float);FK[:,3]+=np.interp(FK[:,0],[5.0,6.2,9.,11.8],[0.,3.2,2.6,1.5]);FP=PchipInterpolator(FK[:,0],FK[:,1:])
    def pig(i,t):
        a,b,c,dl,ph=PF[i];u=min(max(t-dl,4.9),13.6);s_,m_,h_=FP(u);k_=f.smooth(u,5.,6.6);sw=1.+.35*math.sin(.8*t+ph);q=A+d*(s_+a*(.55+.75*k_)*sw+k_*.8*n1(t,60+i,.6))+nn*(m_+b*(.8+.9*k_)*sw+k_*.8*n1(t,90+i,.6));q=np.array([q[0],q[1],float(np.interp(min(s_,188.),S,env))+h_+c*k_*sw]);o_=np.array(cam(t));v=q-o_;dd=max(float(np.linalg.norm(v)),.5);q=o_+v*((dd**4+8.5**4)**.25/dd);return (q[0],q[1],q[2]-(40. if t<4.7 else 0.))    # none comes nearer than a few wing beats
    cam=lambda t:(*(A+d*run(t)+nn*(1.6*n1(t,2,.45)+1.2*math.sin(.9*t))),float(np.interp(run(t),S,env))+E_('H1',1.9)+E_('H0',7.5)*(1-f.smooth(t,-.6,5.2))+.4*n1(t,3,.6))
    def look(t):
        c=cam(t);k=np.clip(t/6,0,1);y_,p_=turn(t);e=d*math.cos(math.radians(y_))+nn*math.sin(math.radians(y_));e_=np.array([-e[1],e[0]]);return (*(np.array(c[:2])+e*60+e_*(5*n1(t,5,.45)-2)),c[2]-E_('P0',9.)+E_('P1',8.)*k**.8+.9*n1(t,6,.5)+60*math.tan(math.radians(p_)))
    # somebody is always about: where the bird can look down into a lane or a yard there are people in it, two and three together
    O_=o[W>2.4];Uo=U[W>2.4];Lo=L[W>2.4];Wo=W[W>2.4];hm=np.array(HM);To=np.array([hm[np.argmin(np.hypot(*(hm[:,:2]-c_).T)),2] for c_ in O_]);rq=np.random.default_rng(77);seen=[]
    def open_(c,p):                                                                          # nothing between the eye and that head
        u=np.linspace(.03,.985,70)[:,None];q=np.array(c)*(1-u)+np.array(p)*u
        for c_,u_,l_,w_,z_ in zip(O_,Uo,Lo,Wo,To):
            e_=q[:,:2]-c_;v_=np.abs(e_@np.array([-u_[1],u_[0]]))
            if ((np.abs(e_@u_)<l_/2+.4)&(v_<w_/2+.5)&(q[:,2]<z_-.3-1.3*v_/(w_/2))).any(): return False
        return True
    for t_ in(.6,2.,3.4,4.8,6.4,8.2,9.6,10.6,11.4,12.2,12.9):
        c=np.array(cam(t_));e=np.array(look(t_))[:2]-c[:2];e/=np.linalg.norm(e);g_=0
        for _ in range(260):
            dd=rq.uniform(16,75);m_=dd*rq.uniform(-.30,.30);p=c[:2]+e*dd+np.array([-e[1],e[0]])*m_
            if not free(p[:1],p[1:],.8)[0] or any(np.hypot(*(p-q))<5 for q in seen) or np.hypot(*(p-c0))>R0-6: continue
            z_=float(ground(*p))+.34
            if not open_(c,(*p,z_+1.3)): continue
            seen.append(p);g_+=1;a_=AX+rq.choice([0,1.571,3.142,4.712])+rq.normal(0,.2);w_=rq.random()<.7
            for j in range(int(rq.choice([1,2,2,3]))):
                i_=len(PP);nm=ALL[(i_*5+j)%len(ALL)]
                if 'Child' in nm: nm='Female_Adult_09'
                sx='f' if 'Female' in nm else 'm';s_=p+np.array([-math.sin(a_),math.cos(a_)])*(.72*j)+rq.normal(0,.12,2)-np.array([math.cos(a_),math.sin(a_)])*(1.1*t_ if w_ else 0);PP.append(dress(Person(nm,f"{sx}_{'walk_stroll_01' if w_ else 'gestic_talk_neutral_02'}",1300+i_,path=line(s_,s_+np.array([math.cos(a_),math.sin(a_)])*16,.05,i_) if w_ else None,at=s_,yaw=a_+(0 if w_ else rq.uniform(-1,1)+2.1*j)),1900+i_))
                for q_ in [q_ for q_ in PP[-1].acc if q_[0]=='hat'] if rq.random()<.8 else []: PP[-1].acc.remove(q_);bpy.data.objects.remove(q_[1])
            if g_>=3: break
    print('about in the lanes',len(seen),'groups',len(PP))
    # and up on the terraces, where the sun already is: standing where the bird has a clear view of them, hanging out the washing, looking over the roofs
    def terraces():                                                                          # its own names: n1, d, c mean other things outside
        Hu=K.__dict__.get('huts',[]);rt=np.random.default_rng(5);up_=[];F_=sorted(K.flats,key=lambda q:-(q[1]-q[0])*(q[3]-q[2]))
        def clear(c,p):
            u=np.linspace(.03,.97,90)[:,None];q=np.array(c)*(1-u)+np.array(p)*u
            for a0,a1,b0,b1,H_,g_,r_ in Hu:
                x_=q[:,0]*r_[0]+q[:,1]*r_[1];y_=-q[:,0]*r_[1]+q[:,1]*r_[0]
                if ((x_>a0-.1)&(x_<a1+.1)&(y_>b0-.1)&(y_<b1+.1)&(q[:,2]<g_+H_+2.6)).any(): return False
            return True
        for t_ in(.4,1.6,2.8,3.6,4.6,6.3,7.4,9.,9.8,10.7,11.6,12.3):
            c=np.array(cam(t_));v=np.array(look(t_))-c;v/=np.linalg.norm(v);a0_=math.atan2(v[1],v[0]);e0_=math.asin(v[2]);got=0
            for fi,(s0,s1,n0,n1,H_,org_,fr_) in enumerate(F_):
                if (s1-s0)<3.5 or (n1-n0)<3.5 or got>=2 or sum(q[0]==fi for q in up_)>=3: continue
                for _ in range(40):
                    hang=rt.random()<.6;line_=rt.choice([.35,.62]);a_=s0+(s1-s0)*(.55+rt.uniform(-.16,.16)) if hang else rt.uniform(s0+.6,s1-.6);sd_=rt.choice([-1,1]);b_=n0+(n1-n0)*line_+sd_*.42 if hang else rt.uniform(n0+.5,n1-.5)
                    p=np.array([a_*fr_[0]-b_*fr_[1],a_*fr_[1]+b_*fr_[0],org_+H_+1.35]);w=p-c;dd=np.linalg.norm(w);da=(math.atan2(w[1],w[0])-a0_+math.pi)%(2*math.pi)-math.pi;de=math.asin(w[2]/dd)-e0_
                    if not 11<dd<62 or abs(da)>.27 or abs(de)>.15 or any(np.hypot(*(p[:2]-q[1][:2]))<.9 for q in up_) or any(q[0]-.3<a_<q[1]+.3 and q[2]-.3<b_<q[3]+.3 and abs(q[4]+q[5]-H_-org_)<.1 and abs(q[6]-fr_).max()<1e-6 for q in Hu): continue
                    if hang and sd_*((c[1]*fr_[0]-c[0]*fr_[1])-b_)<0: continue                     # on the near side of the sheets, or they hide her
                    if not clear(c,p) or not open_(c,p): continue
                    i_=len(up_);nm=['Female_Adult_14','Male_Adult_12','Female_Adult_09','Female_Adult_05','Male_Adult_07','Female_Adult_11','Female_Adult_08'][i_%7];x_='f' if 'Female' in nm else 'm';base=math.atan2(fr_[1],fr_[0]);q_=dress(Person(nm,f"{x_}_{'take_picture' if hang else ('idle_waiting_01','idle_look_around_01')[i_%2]}",2300+i_,at=tuple(p[:2]),yaw=base-sd_*1.571+rt.normal(0,.25) if hang else base+rt.uniform(0,6.28),h=rt.uniform(1.52,1.62) if x_=='f' else rt.uniform(1.63,1.74)),2600+i_);q_.zf=org_+H_+.03
                    [bpy.data.objects.remove(x[1]) for x in getattr(q_,'acc',None) or [] if x[0]=='parasol'];q_.acc=[x for x in getattr(q_,'acc',None) or [] if x[0]!='parasol'];PP.append(q_);up_.append((fi,p));got+=1;print('terrace',t_,'dist %.0f'%dd,nm,'hanging' if hang else 'standing','frame x %.2f y %.2f'%(.5-da/.667,.5-de/.38));break
        print('up on the terraces',len(up_))
    terraces()
    had={m.name for m in bpy.data.materials if m.use_nodes and m.name.startswith(('smoke','k_drip'))};apply(lay=LAY,vis=E_('LV',2300),H=E_('LH',56),gain=E_('LG',.85),patch=.62,glow=E_('LW',.85),skip=had)               # pigeons and people stand in the same air as the houses
    def upd(t):
        folk(t);birds.flap(PG,pv,t,pig,PS)
    folk=lambda t:[p.update(t,(lambda x,y,z_=p.zf:z_) if hasattr(p,'zf') else (lambda x,y:float(ground(x,y))+.34)) for p in PP]
    return f.Shot(cam,look,E_('LN',52),lambda t:.05*n1(t,7,.5)-.04*math.cos(.9*t)+(0. if t<4.6 else -.07*math.sin(math.pi*f.smooth(t,6.4,9.4))+.06*math.sin(math.pi*f.smooth(t,9.6,12.4))),upd,dof=(lambda t:E_('FD',34.),E_('FN',2.0)),dur=7,shut=E_('SH',.21))

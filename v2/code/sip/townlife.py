"""townlife.py - what people put on and around their houses: balconies, steel tanks, sheds of blue sheet, washing, air conditioners, shop fronts with their boards, pots of green on the roofs"""
from lib import *;import basin;from basin import ground
G_=basin.G
def plain(name,rough=.8,metal=0.):
    g=NT(name);P=g('NewGeometry').outputs['Position'];c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];c=g.mix(1.,c,g.mix(g.ramp(g.noise(P,1.1,6,.68),.30,.68),(.66,.64,.61),(1.14,1.12,1.10)),'MULTIPLY');return g.done(g('BsdfPrincipled',Base_Color=c,Roughness=rough,Metallic=metal))
class Box:
    def __init__(s): s.V=[];s.C=[]
    def add(s,o,U,u,v,z,a,b,h,col,top=None):
        """boxes at house coordinates u,v (metres from its middle), z the foot; half sizes a,b; height h"""
        n=len(o);N=np.stack([-U[:,1],U[:,0]],1);f=lambda q:np.broadcast_to(np.asarray(q,float),(n,));u,v,z,a,b,h=map(f,(u,v,z,a,b,h));q4=[(-1,-1),(1,-1),(1,1),(-1,1)];P=lambda su,sv,zz:np.c_[o+U*(u+a*su)[:,None]+N*(v+b*sv)[:,None],zz];lo=[P(*q,z) for q in q4];hi=[P(*q,z+h) for q in q4];col=np.broadcast_to(col,(n,3));top=col if top is None else np.broadcast_to(top,(n,3))
        for j in range(4): s.V.append(np.stack([lo[j],lo[(j+1)%4],hi[(j+1)%4],hi[j]],1));s.C.append(col)
        s.V.append(np.stack(hi,1));s.C.append(top)
    def done(s,name,mat):
        V=np.concatenate(s.V);mesh(name,V.reshape(-1,3),np.arange(len(V)*4).reshape(-1,4),mat,col=np.concatenate(s.C));print(name,'faces',len(V))
def life(cx,cy,rad,seed=77,skip=None):
    r=np.random.default_rng(seed);S,P=np.load(G_+'tex/slabs.npy'),np.load(G_+'tex/pitched.npy');S[:,2]+=.75;H=np.concatenate([np.c_[S,np.ones(len(S))],np.c_[P,np.zeros(len(P))]]);k=np.hypot(H[:,0]-cx,H[:,1]-cy)<rad
    if skip is not None: k&=~skip(H[:,0],H[:,1])
    H=H[k];o,top,hl,hw,flat=H[:,:2],H[:,2],H[:,4],H[:,5],H[:,6]>0;U=np.stack([np.cos(H[:,3]),np.sin(H[:,3])],1);z0=ground(o[:,0],o[:,1]);T=top-z0;n=len(H);B=Box();M_=Box();W=Box();pick=lambda pal,m,lo=.7,hi=1.15:np.array(pal)[r.integers(0,len(pal),m)]*r.uniform(lo,hi,(m,1))
    rail=[(.52,.50,.46),(.30,.30,.30),(.40,.26,.18),(.60,.59,.56),(.20,.24,.28)];cloth=[(.55,.54,.52),(.42,.05,.05),(.06,.12,.33),(.05,.05,.06),(.50,.36,.10),(.36,.16,.26),(.18,.32,.40),(.12,.22,.12)];sheet=[(.045,.13,.30),(.06,.17,.36),(.28,.055,.035),(.42,.43,.43),(.09,.20,.13)];board=[(.45,.03,.025),(.05,.12,.38),(.55,.33,.03),(.03,.22,.10),(.55,.53,.48),(.10,.09,.09),(.36,.05,.20)]
    # balconies: a slab, a rail, and the dark of the room behind
    for sg in(-1,1):
        for fl in(1,2,3):
            i=np.where((T>fl*2.72+2.1)&(hl>2.6)&(np.random.default_rng(seed+sg).random(n)<.46))[0];m=len(i)
            if not m: continue
            r_=np.random.default_rng(seed+5+sg);w=hl[i]*r_.uniform(.45,.92,n)[i];u=(hl[i]-w)*r_.uniform(-1,1,n)[i];d=.55;zf=z0[i]+fl*2.72-.05;c=np.array(rail)[r_.integers(0,5,n)[i]]*r_.uniform(.7,1.1,n)[i][:,None];B.add(o[i],U[i],u,sg*(hw[i]+.02),zf+.10,w*.97,.03,2.05,(.035,.034,.034));B.add(o[i],U[i],u,sg*(hw[i]+d),zf-.12,w,d,.14,c*.8);B.add(o[i],U[i],u,sg*(hw[i]+2*d-.05),zf,w,.05,.92,c);[B.add(o[i],U[i],u+e*w,sg*(hw[i]+d),zf,.05,d,.92,c) for e in(-1,1)]
            j=np.where(r.random(m)<.42)[0]                                                    # washing over the rail
            for _ in range(5): jj=j[r.random(len(j))<.7];W.add(o[i][jj],U[i][jj],u[jj]+w[jj]*r.uniform(-.85,.85,len(jj)),sg*(hw[i][jj]+2*d+.02),zf[jj]+r.uniform(.25,1.0,len(jj)),r.uniform(.16,.40,len(jj)),.02,r.uniform(.5,1.0,len(jj)),pick(cloth,len(jj)))
    # shops and workshops at the foot of the house
    for sg in(-1,1):
        i=np.where((T>2.9)&(hl>3.)&(r.random(n)<.34))[0];nb=(hl[i]*2/3.1).astype(int).clip(1,8)
        for b in range(8):
            j=i[(nb>b)&(r.random(len(i))<.9)];m=len(j);nn=(hl[j]*2/3.1).astype(int).clip(1,8);u=(b+.5)/nn*2*hl[j]-hl[j];cc=np.where(r.random((m,1))<.45,np.array([[.030,.030,.032]]),pick([(.36,.37,.38),(.20,.27,.36),(.25,.10,.07),(.42,.41,.38)],m));B.add(o[j],U[j],u,sg*(hw[j]+.03),z0[j]-.3,hl[j]/nn*.88,.04,2.75,cc)
            s=j[r.random(m)<.55];ns=(hl[s]*2/3.1).astype(int).clip(1,8);W.add(o[s],U[s],(b+.5)/ns*2*hl[s]-hl[s],sg*(hw[s]+.12),z0[s]+2.5,hl[s]/ns*.94,.10,r.uniform(.45,.85,len(s)),pick(board,len(s)))
    # air conditioners and meters
    for _ in range(5):
        i=np.where((T>2.8)&(r.random(n)<.36))[0];m=len(i);sg=r.choice([-1,1],m);B.add(o[i],U[i],hl[i]*r.uniform(-.92,.92,m),sg*(hw[i]+.18),z0[i]+r.uniform(2.1,np.maximum(T[i]-.8,2.2)),.42,.17,.56,(.50,.50,.48))
    # the flat roofs
    f=np.where(flat&(hl>2.2)&(hw>1.8))[0];rt=top-.75
    for _ in range(2):
        i=f[r.random(len(f))<.44];m=len(i);u,v=(hl[i]-1.2)*r.uniform(-1,1,m),(hw[i]-1.2)*r.uniform(-1,1,m);R_=r.uniform(.42,.62,m);h=r.uniform(1.1,1.7,m)
        for a in(0.,math.pi/4):                                                              # two crossed square prisms read as a round tank
            Ua=np.stack([U[i][:,0]*math.cos(a)-U[i][:,1]*math.sin(a),U[i][:,0]*math.sin(a)+U[i][:,1]*math.cos(a)],1);oo=o[i]+U[i]*u[:,None]+np.stack([-U[i][:,1],U[i][:,0]],1)*v[:,None];M_.add(oo,Ua,0,0,rt[i]+.55,R_*.86,R_*.86,h,(.62,.63,.64))
        B.add(o[i],U[i],u,v,rt[i],R_*.7,R_*.7,.56,(.16,.16,.16))
    i=f[r.random(len(f))<.34];m=len(i);a=np.minimum(r.uniform(1.4,3.2,m),hl[i]*.7);b=np.minimum(r.uniform(1.1,2.2,m),hw[i]*.7);u,v=(hl[i]-a-.3)*r.choice([-1,1],m),(hw[i]-b-.3)*r.choice([-1,1],m);h=r.uniform(2.1,2.6,m);B.add(o[i],U[i],u,v,rt[i],a,b,h,pick([(.40,.39,.36),(.30,.24,.18),(.12,.12,.13)],m));B.add(o[i],U[i],u,v,rt[i]+h,a+.35,b+.35,.07,pick(sheet,m))
    for q in range(7):                                                                        # lines of washing
        rq=np.random.default_rng(seed+9);i=f[rq.random(len(f))<.36];m=len(i);v=hw[i]*rq.uniform(-.7,.7,m);j=r.random(m)<.8;i,v=i[j],v[j];m=len(i);W.add(o[i],U[i],(q-3)*.72+r.uniform(-.1,.1,m),v,rt[i]+1.75-r.uniform(.5,1.2,m),r.uniform(.18,.34,m),.015,r.uniform(.5,1.2,m)*0+.95,pick(cloth,m))
    for _ in range(4):
        i=f[r.random(len(f))<.5];m=len(i);B.add(o[i],U[i],hl[i]*r.uniform(-.85,.85,m),hw[i]*r.uniform(-.85,.85,m),rt[i],r.uniform(.2,1.3,m),r.uniform(.2,.6,m),r.uniform(.2,1.0,m),pick([(.30,.12,.06),(.35,.34,.32),(.08,.08,.08),(.05,.14,.28),(.25,.19,.12)],m))
    B.done('life_b',plain('life_b'));M_.done('life_m',plain('life_m',.32,.85));W.done('life_w',plain('life_w',.9))
    i=np.repeat(f,3);i=i[r.random(len(i))<.33];m=len(i);p=o[i]+U[i]*(hl[i]*r.uniform(-.85,.85,m))[:,None]+np.stack([-U[i][:,1],U[i][:,0]],1)*(hw[i]*r.choice([-.82,.82],m))[:,None];basin.plant(p[:,0],p[:,1],r.lognormal(-.1,.4,m).clip(.4,2.),dict(ever0=.3,ever1=.3,ever3=.3,rust0=.1),seed,'potg',z=rt[i],tilt=.1)

"""The east face of 苍山门 laid brick by brick, and everything that six centuries and one electricity company have hung on it."""
import math,os,numpy as np,bpy
from bai import *
from PIL import Image,ImageDraw,ImageFont
S1=-18.;AW=2.7;AH=3.3;H=8.8;W=19.
def org(): return float(gs(-18))-.2
def world(s,n,z): return np.stack([*np.moveaxis(W2(np.asarray(s,float),np.asarray(n,float)),-1,0),np.asarray(z,float)+org()],-1)
def laid(q,d,back,col,r,name,mat,mort=None,cell=None):
    """q (N,4,2): outlines (n,z) counter-clockwise seen from the street; d: how far each front stands out from the wall; each a separate block with a worn edge, some with a corner gone"""
    N=len(q);c=q.mean(1,keepdims=True);e=np.array([(1,1),(-1,1),(-1,-1),(1,-1)],float)[None]*np.clip(r.normal(.0055,.002,(N,1,1)),.002,.012);inn=q+e;rec=r.gamma(1.5,.0016,(N,4))+.002
    gone=r.random((N,4))<.045;inn=np.where(gone[...,None],q+(c-q)*r.uniform(.08,.30,(N,4,1)),inn);rec=np.where(gone,r.uniform(.010,.030,(N,4)),rec);tilt=r.normal(0,.0016,(N,4))
    f=lambda p,s: world(np.broadcast_to(s,p.shape[:2]),p[...,0],p[...,1])
    V=np.concatenate([f(q,S1+back),f(q,S1+d[:,None]-rec),f(inn,S1+d[:,None]+tilt)],1);I=[(8,9,10,11)]
    for i in range(4): j=(i+1)%4;I+=[(i,j,4+j,4+i),(4+i,4+j,8+j,8+i)]
    I=np.array(I);F=(I[None]+np.arange(N)[:,None,None]*12).reshape(-1,4);uv=np.concatenate([q,q,inn],1)[:,I].reshape(-1,4,2);C=np.repeat(col,len(I),0);mesh(name,V.reshape(-1,3),F,mat,uv=uv,col=C)
def grey(N,r,lo=.075,hi=.165,warm=.35):
    """fired in reduction: blue-grey, some paler, one in fifteen nearly black, a few that stayed brown"""
    v=(lo+(hi-lo)*r.beta(2.2,2.6,N))[:,None];c=v*np.array([.97,1.,1.035]);k=r.random(N);c=np.where((k<.07)[:,None],c*.48,c);c=np.where((k>.94)[:,None],v*np.array([1.22,1.02,.86]),c);return c*(1+r.normal(0,.03,(N,3)))
def bricks(r,par):
    Q,cell,D=[],[],[];z=1.19;row=0;out=AW+.54
    def course(z,h,a,b,row,skip=None):
        x=a-r.uniform(0,.4);k=row%4==3
        while x<b:
            l=(.195 if k else .40)*(1+r.normal(0,.012));l=l if r.random()>.03 else l*.5;x0,x1=max(x,a),min(x+l,b);x+=l+.010
            if x1-x0<.045: continue
            if skip is not None:
                g=skip(z+h/2);
                if x0>-g and x1<g: continue
                if x0<-g<x1: x1=-g
                if x0<g<x1: x0=g
                if x1-x0<.03: continue
            y=z+.010*math.sin(x0*.37+z*.5)+.006*math.sin(x0*1.3+row);t=r.normal(0,.0016);Q.append([(x0,y-t),(x1,y+t),(x1,y+h+t),(x0,y+h-t)]);g=.007;cell.append([(x0-g,y-g),(x1+g,y-g),(x1+g,y+h+g),(x0-g,y+h+g)])
    while z<H-.36: h=.098+r.normal(0,.0012);course(z,h,-W,W,row,lambda y:AW-.02 if y<AH else math.sqrt(max(out*out-(y-AH)**2,0.)));z+=h+.0095;row+=1
    z=H-.14
    while z<H+.53: h=.098;course(z,h,-W,W,row);z+=h+.0095;row+=1
    for a,b,t in par:
        z=H+.56
        while z<t-.05: h=min(.098,t-z);course(z,h,a,b,row);z+=h+.0095;row+=1
    return np.array(Q,float),np.array(cell,float)
def arch(r):
    """two rings: bricks on end, a flat course, a thin drip course; and dressed stone at the foot of the wall and of the jambs"""
    Q,D=[],[]
    for R0,h,w,dd in((AW-.03,.40,.086,.085),(AW+.38,.090,.38,.095),(AW+.475,.062,.29,.135)):
        n=int(round(math.pi*(R0+h/2)/(w+.009)));a=np.linspace(0,math.pi,n+1);a[1:-1]+=r.normal(0,.0016*(3 if w>.2 else 1),n-1)
        for a0,a1 in zip(a[:-1],a[1:]):
            g=.0045/R0;e=r.normal(0,.005,2);c=lambda t,R:(R*math.cos(t),AH+R*math.sin(t));Q.append([c(a1-g,R0),c(a0+g,R0),c(a0+g,R0+h+e[0]),c(a1-g,R0+h+e[1])][::1]);D.append(dd+r.normal(0,.006))
    return np.array(Q,float),np.array(D)
def plinth(r):
    Q=[];z=-.45
    for k,h in enumerate((.44,.42,.40,.36)):
        for a,b in((-W,-AW+.02),(AW-.02,W)):
            x=a
            while x<b-.02:
                l=r.uniform(.62,1.25);x1=min(x+l,b);x1=b if b-x1<.35 else x1;t=r.normal(0,.004,2);Q.append([(x+.004,z+.004),(x1-.004,z+.004),(x1-.004,z+h-.004+t[0]),(x+.004,z+h-.004+t[1])]);x=x1
        z+=h
    return np.array(Q,float)
def tube_(V,F,p,r0,k=5):
    p=np.asarray(p,float);T=np.gradient(p,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True).clip(1e-9);A=np.where(np.abs(T[:,2:])<.8,np.array([[0,0,1.]]),np.array([[1.,0,0]]));X=np.cross(T,A);X/=np.linalg.norm(X,axis=1,keepdims=True);Y=np.cross(T,X);t=np.arange(k)*2*np.pi/k;q=p[:,None]+np.broadcast_to(np.asarray(r0,float),(len(p),))[:,None,None]*(np.cos(t)[None,:,None]*X[:,None]+np.sin(t)[None,:,None]*Y[:,None]);nv=sum(map(len,V));i=nv+np.arange(len(p)*k).reshape(len(p),k);V.append(q.reshape(-1,3));F.append(np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4))
def creeper(r):
    """Boston ivy in December: a net of bare stems over the brick, the last leaves wine red, rust and a sour green"""
    V,F,L=[],[],[];D=S1+.075
    def grow(n,z,a,l,rad,depth,kind):
        p=[(D+rad,n,z)];st=.11;k=int(l/st)
        for i in range(k):
            a+=r.normal(0,.20)+(.05*((math.pi/2 if kind else -math.pi/2)-a));n+=st*math.cos(a);z+=st*math.sin(a)
            if not(.05<z<H+.5) or abs(n)>W-.1 or (abs(n)<AW+.9 and z<AH+AW+1.) or (abs(n)<2.6 and z<8.2): break
            p.append((D+rad+.012*r.random(),n,z))
            if r.random()<.72: L.append((n,z,a,kind))
            if depth and r.random()<.17: grow(n,z,a+r.choice([-1,1])*r.uniform(.4,1.2),l*(1-i/k)*r.uniform(.3,.75),rad*.62,depth-1,kind)
        if len(p)>2: q=np.array(p);tube_(V,F,world(q[:,0],q[:,1],q[:,2]),np.linspace(rad,rad*.4,len(q)),3)
    for c,w,m,l in((10.2,2.6,26,4.6),(16.2,1.5,12,3.3),(-13.6,1.7,11,2.6)):                                    # hanging from the parapet
        for _ in range(m): grow(c+r.normal(0,w*.6),H+.45,-math.pi/2+r.normal(0,.35),l*r.uniform(.35,1.1),.0055,2,0)
    for c,w,m,l in((-15.2,.9,9,6.2),(7.4,.5,4,3.6)):                                                             # climbing from the foot
        for _ in range(m): grow(c+r.normal(0,w),.1,math.pi/2+r.normal(0,.5),l*r.uniform(.4,1.1),.010,2,1)
    g=NT('ivy_stem');mesh('ivy_stem',np.concatenate(V),np.concatenate(F),g.done(g('BsdfPrincipled',Base_Color=(.052,.036,.027,1),Roughness=.9)))
    L=np.array(L);dens=np.sin(L[:,0]*1.9+2*np.sin(L[:,1]*1.1))+.7*np.sin(L[:,1]*2.7+L[:,0]);L=L[(dens+r.normal(0,.6,len(L)))>-.35];k=r.integers(1,3,len(L));L=np.repeat(L,k,0);N=len(L);s_=r.gamma(9,.0088,N).clip(.035,.14)
    c=world(D+.02+r.gamma(1.5,.016,N),L[:,0]+r.normal(0,.045,N),L[:,1]+r.normal(0,.045,N));ex,en,ez=np.r_[EX,0],np.r_[EN,0],np.array([0,0,1.]);nr=ex+en*r.normal(0,.36,(N,1))+ez*r.normal(.38,.26,(N,1));nr/=np.linalg.norm(nr,axis=1,keepdims=True);a=r.normal(0,.5,N)[:,None];dn=-ez*np.cos(a)+en*np.sin(a);dn=dn-nr*(dn*nr).sum(1,keepdims=True);dn/=np.linalg.norm(dn,axis=1,keepdims=True);sd=np.cross(dn,nr)
    P=np.array([(0,-.42,0),(-.40,-.36,.04),(-.58,.08,.09),(-.20,.12,.02),(0,.66,-.06),(.20,.12,.02),(.58,.08,.09),(.40,-.36,.04)]);P=P[None]*s_[:,None,None]*(1+r.normal(0,.10,(N,8,1)));V=c[:,None]+P[...,:1]*sd[:,None]+P[...,1:2]*dn[:,None]+P[...,2:]*nr[:,None]*r.uniform(-.6,2.4,(N,1,1));T=np.array([(0,2,1),(0,3,2),(0,4,3),(0,5,4),(0,6,5),(0,7,6)]);F=(T[None]+np.arange(N)[:,None,None]*8).reshape(-1,3)
    pal=np.array([(.20,.030,.020),(.27,.055,.020),(.30,.11,.030),(.115,.030,.022),(.17,.16,.040),(.33,.20,.05)]);col=pal[r.choice(6,N,p=[.30,.24,.16,.14,.09,.07])]*r.uniform(.6,1.25,(N,1));g=NT('ivy');c_=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];d=g('BsdfPrincipled',Base_Color=c_,Roughness=.45);d.inputs['Specular IOR Level'].default_value=.3;t=g('BsdfTranslucent',Color=c_);m=g('MixShader');m.inputs[0].default_value=.35;g.put(m.inputs[1],d);g.put(m.inputs[2],t);mesh('ivy',V.reshape(-1,3),F,g.done(m),col=np.repeat(col,6,0));print('ivy',N)
def sign(name,im,c,w,h,mat_rough=.5,lean=0.):
    p=os.path.join(R,'geo/tex/'+name+'.png');im.save(p);g=NT(name);P=g('NewGeometry').outputs['Position'];x=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']);col=g.mix(1.,x.outputs[0],g.mix(g.ramp(g.noise(P,3.1,6,.7),.34,.66),(1,1,1),(.52,.49,.44)),'MULTIPLY');b=g('BsdfPrincipled',Base_Color=col,Roughness=mat_rough);tr=g('BsdfTransparent');m=g('MixShader');g.put(m.inputs[0],x.outputs[1]);g.put(m.inputs[1],tr);g.put(m.inputs[2],b);s,n,z=c;q=world(np.full(4,s),[n-w/2,n+w/2,n+w/2,n-w/2],[z-h/2,z-h/2,z+h/2,z+h/2])
    mesh(name,q,[(0,1,2,3)],g.done(m),uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
def clutter(r,K):
    V,F=[],[];D=S1+.085
    for z0,rad,seed in((8.30,.013,0),(8.245,.010,1),(8.27,.008,2),(8.20,.017,3)):                                 # cables slung under the cornice from clip to clip
        n=np.arange(-W+.3,W-.2,.12);p=((n+seed*.37)%1.45)/1.45;tube_(V,F,world(np.full(len(n),D+.03+.012*seed),n,z0-.13*(4*p*(1-p))*(.5+.4*seed%1.)-.02*np.sin(n*.7+seed)),rad)
    for n0,z1,z2,rad in((5.35,8.2,1.9,.016),(5.42,8.2,1.9,.010),(-4.55,8.2,4.7,.010),(-9.4,8.2,.4,.022)): z=np.linspace(z1,z2,40);tube_(V,F,world(np.full(40,D+rad),n0+.012*np.sin(z*2.1+n0)+.02*np.sin(z*.7),z),rad)
    n=np.linspace(-4.55,-3.6,14);tube_(V,F,world(D+.02+.10*np.sin((n+4.55)*3.3)**2,n,4.7+.0*n-.10*np.sin((n+4.55)*3.3)),.009)
    mesh('cables',np.concatenate(V),np.concatenate(F),bai_plain('k_cable',(.016,.016,.017),.6))
    M_=K.M;K=Kit.__new__(Kit);K.B={};K.tiles=[];K.age={};K.sagk=0.;K.rng=r;K.sg=1.;K.org=org();K.M={**M_,**{k_:f_() for k_,f_ in MATS.items()}};B=lambda m,s0,s1,a,b,z0,z1:K.box(m,s0,s1,a,b,z0,z1);G,Bk,Wh,St='gw_grey','gw_black','gw_white','gw_stone'
    B(G,D,D+.24,5.12,5.66,1.25,1.92);B(Bk,D+.24,D+.245,5.15,5.63,1.57,1.58);B(G,D,D+.16,5.80,6.14,1.42,1.80)                                       # a meter box and its little brother
    for n0 in(-4.35,4.30): B(Bk,-16.95,-16.80,n0-.17,n0+.17,.42,.66);B(Bk,-16.90,-16.86,n0-.02,n0+.02,.15,.42);B(Bk,-16.98,-16.78,n0-.10,n0+.10,.13,.17)   # floodlights that wait for the night
    B(Wh,D,D+.34,-3.62,-3.55,5.02,5.07);B(Wh,D+.30,D+.46,-3.68,-3.49,4.83,5.02);B(Bk,D+.46,D+.465,-3.64,-3.53,4.87,4.98)                          # an eye of the police
    for s in(D+.05,): B(G,s,s+.05,-7.9,-7.84,6.5,8.1)
    s=-16.35;B(St,s-.16,s+.16,-8.95,-6.65,.10,.42);B(St,s-.07,s+.07,-8.75,-6.85,.42,1.62);K.flush2()                      # the tablet that says what this is
    im=Image.new('RGBA',(760,480),(58,57,54,255));d=ImageDraw.Draw(im);f=lambda k:ImageFont.truetype(R+'fonts/MaShanZheng-Regular.ttf',k);t='大理古城墙';d.text((380,205),t,font=f(120),fill=(176,150,92,255),anchor='mm');[d.line([(130,y),(630,y)],fill=(120,112,90,255),width=6) for y in(80,330,372,410)];sign('stele',im,(s+.075,-7.8,1.02),1.86,1.16)
    im=Image.new('RGBA',(256,256),(0,0,0,0));d=ImageDraw.Draw(im);d.ellipse([4,4,251,251],fill=(196,28,24,255));d.ellipse([34,34,221,221],fill=(226,224,214,255));d.text((128,128),'3.2',font=ImageFont.truetype(next(p for p in('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf') if os.path.exists(p)),88),fill=(20,20,20,255),anchor='mm');sign('limit',im,(D+.06,3.86,3.55),.62,.62)
    # what grows where nobody sweeps
    g=ph_model('grass_medium_01');N=420;n=r.uniform(-W,W,N);n=n[(np.abs(n)>AW+.3)&(np.sin(n*1.7+2*np.sin(n*.6))+r.normal(0,.5,N)>.25)];s=S1+.12+r.gamma(1.4,.05,len(n));instances(g[0],np.c_[W2(s,n),gs(s)+.15],r.random(len(n))*6.28,r.uniform(.25,.95,len(n)),'footweed',.25,r);N=230;n=r.uniform(-W,W,N);n=n[np.sin(n*2.3+1.)+r.normal(0,.6,N)>.35];instances(g[0],world(np.full(len(n),S1-.16)+r.uniform(-.2,.2,len(n)),n,np.full(len(n),H+.55)),r.random(len(n))*6.28,r.uniform(.25,.8,len(n)),'capweed',.35,r);[bpy.data.objects.remove(o) for o in g[1:]]
def bai_plain(n,c,q): import bai;return bai.m_plain_(n,c,q)
MATS=dict(gw_grey=lambda:bai_plain('gw_grey',(.21,.215,.21),.55),gw_black=lambda:bai_plain('gw_black',(.022,.022,.024),.5),gw_white=lambda:bai_plain('gw_white',(.52,.52,.50),.5),gw_stone=lambda:bai_plain('gw_stone',(.115,.112,.104),.85))
def face(K,par,mat,stone):
    r=np.random.default_rng(1390);q,cell=bricks(r,par);N=len(q);d=.062+r.normal(0,.0035,N)+np.where(r.random(N)<.05,-r.uniform(.006,.022,N),0);out=r.random(N)<.012*(1+1.5*(q[:,0,1]<3.));keep=~out;c=grey(N,r)
    # masons came back: whole panels in newer or older brick
    for _ in range(9): a,b=r.uniform(-W,W),r.uniform(1.4,8);w,h=r.uniform(.6,2.8),r.uniform(.4,1.7);m=(np.abs(q[:,0,0]-a)<w)&(np.abs(q[:,0,1]-b)<h);c[m]*=r.choice([.68,.78,1.28,1.42]);d[m]+=r.normal(0,.004)
    laid(q[keep],d[keep],-.02,c[keep],r,'gw_bricks',mat)
    m=cell[keep];V=world(np.full(m.shape[:2],S1+.050),m[...,0],m[...,1]);n=len(m);cm=np.array([.20,.193,.176])*r.uniform(.55,1.1,(n,1));mesh('gw_mortar',V.reshape(-1,3),np.arange(4*n).reshape(-1,4),mat,uv=m,col=cm)
    J=[world([S1-.01,S1+.05,S1+.05,S1-.01],[e]*4,[1.1,1.1,AH+.05,AH+.05]) for e in(-(AW-.006),AW-.006)];mesh('gw_return',np.concatenate(J),np.arange(8).reshape(-1,4),mat,uv=np.array([[(0,1.1),(.06,1.1),(.06,3.3),(0,3.3)]]*2),col=np.tile([.13,.126,.116],(2,1)))      # lime in the joints, round the corner too
    qa,da=arch(r);qa=qa[:,::-1];laid(qa,da,-.35,grey(len(qa),r,.085,.175),r,'gw_arch',mat);qp=plinth(r);np_=len(qp);laid(qp,.115+r.normal(0,.008,np_),-.05,(r.uniform(.12,.235,(np_,1))*np.array([1.02,1.,.95])),r,'gw_plinth',mat);creeper(r);clutter(r,K);print('bricks',N,'arch',len(qa),'stones',np_)
class Scurry:
    """dry fans that the evening wind rolls along the asphalt, towards us, in fits and starts"""
    def __init__(s,n=1500,s0=-17.,s1=46.,seed=5):
        import assets;from close import leaf_hi;r=np.random.default_rng(seed);s.a,s.b=s0,s1;s.p=np.c_[r.uniform(s0,s1,n),np.sign(r.random(n)-.5)*4.3*r.beta(2.2,1.3,n)];s.v=r.gamma(2.2,.55,n);s.f=r.uniform(.12,.4,n);s.ph=r.random((n,2))*6.28;s.h=r.gamma(1.2,.035,n);s.sp=r.uniform(5,14,n);s.yw=AX+r.normal(0,.7,n)
        s.L,F,uv=leaf_hi(n,r,r.normal(.034,.006,n).clip(.02,.05),na=9,nr=4);s.L=s.L-s.L.mean(1,keepdims=True);q=s.L.shape[1];s.o=mesh('scurry',s.pts(0.),(F[None]+np.arange(n)[:,None,None]*q).reshape(-1,4),bpy.data.materials.get('leafhi') or __import__('close').m_leafhi(),uv=np.broadcast_to(uv[F],(n,)+uv[F].shape).reshape(-1,4,2),col=np.repeat(assets.palette(n,r,.05,.25),len(F),0),smooth=True)
    def pts(s,t):
        import street;q=2*np.pi*s.f*t+s.ph[:,0];d=s.v*(t+.8*np.sin(q)/(2*np.pi*s.f));x=s.a+(s.p[:,0]+d-s.a)%(s.b-s.a);m=s.p[:,1]+.25*np.sin(q*.7+s.ph[:,1]);a=s.sp*d/2.2+s.ph[:,1];z=street.profile_z(x,m)+.022+s.h*np.abs(np.sin(a*.5));k=np.stack([-np.sin(s.yw),np.cos(s.yw),0*a],1);c_,s_=np.cos(a)[:,None,None],np.sin(a)[:,None,None];K=np.zeros((len(a),3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-k[:,2],k[:,1],k[:,2],-k[:,0],-k[:,1],k[:,0];M=np.eye(3)*c_+(1-c_)*k[:,:,None]*k[:,None,:]+s_*K;return (np.einsum('nij,nkj->nki',M,s.L)+np.c_[W2(x,m),z][:,None]).reshape(-1,3)
    def update(s,t):
        from close import morph;s.pts(t);a,b=s.pts(t-.5/24),s.pts(t+.5/24);morph(s.o,a,b,int(round(t*24)))

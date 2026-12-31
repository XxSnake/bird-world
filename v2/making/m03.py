"""m03.py a|b frames WxHxSPP outdir - one tile, a roof, a courtyard; then the gate. Studio renders for part 03"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/making')
from stage import *
import bai,street
def fine_tile(m=36):
    """the same two tiles as in the film, close enough to touch: hand-made, thick, with worn rims, a little out of true"""
    from lib import mesh
    V,F=[],[]
    def shell(top,bot,ys,uvn=None):
        """top, bot: functions (u 0..1, v along the length) -> x,z; closed all round, edges rounded by a narrow band"""
        u=np.r_[0,.012,np.linspace(.03,.97,m),.988,1];nu,nv=len(u),len(ys);n=len(V)
        A=[[(*top(a,b),) for a in u] for b in ys];B=[[(*bot(a,b),) for a in u] for b in ys]
        for L,b0 in((A,0),(B,1)):
            for j,row in enumerate(L):
                e=min(j,nv-1-j);sh=(1.,.35)[min(e,1)] if e<2 else 0.
                for i,(x,z) in enumerate(row):
                    xo,zo=(B if b0==0 else A)[j][i];ei=min(i,nu-1-i);s2=max(sh,(1.,.35)[ei] if ei<2 else 0.)*.5;V.append((x+(xo-x)*s2,ys[j],z+(zo-z)*s2))
        g=lambda k,j,i:n+k*nu*nv+j*nu+i
        F.extend([(g(0,j,i),g(0,j,i+1),g(0,j+1,i+1),g(0,j+1,i)) for j in range(nv-1) for i in range(nu-1)]);F.extend([(g(1,j,i),g(1,j+1,i),g(1,j+1,i+1),g(1,j,i+1)) for j in range(nv-1) for i in range(nu-1)])
    ys=np.r_[-.105,-.1035,np.linspace(-.10,.10,15),.1035,.105];wv=lambda a,v:.0008*np.sin(a*7+v*31)+.0004*np.sin(a*17-v*47+1.)
    def r(u,v,R): a=math.pi*u;k=1.-.65*(v+.105)*(1/1.5);q=R*k+wv(a,v)*(1. if R>.06 else .8);return -math.cos(a)*q,math.sin(a)*q+.012
    shell(lambda u,v:r(u,v,.070),lambda u,v:r(u,v,.0555),ys)
    def t(u,v,o): b=2*u-1;return .118+b*(.088-.02*v),.004+.028*b*b+o+.8*wv(b*2,v)
    shell(lambda u,v:t(u,v,0.),lambda u,v:t(u,v,-.0125),ys);return mesh('tile1',V,F,bai.m_tile(),smooth=True)
scan=bai.scan
which,F,spec,O=sys.argv[1:5];F=[int(q) for q in F.split(',') if q] if ',' in F or '-' not in F else list(range(int(F.split('-')[0]),int(F.split('-')[1])+1));W_,H_,N_=[int(q) for q in spec.split('x')];FPS=24
EX,EN=bai.EX.copy(),bai.EN.copy()
w3=lambda s,n,z:np.array([*(s*EX+n*EN),z])
s=studio(floor=(.016,.0165,.018),size=420. if which=='b' else 220.,z=-.02,spp=N_,wh=(W_,H_))
if which=='a':
    bai.Kit.endvar=True;K=bai.Kit();K.lan=[];K.flats=[];K.sagk=.05
    A=[]                                                                                     # which tiles belong to which house
    def one(ex,s0,s1,n0,dep,fl):
        bai.EX[:]=ex;bai.EN[:]=[-ex[1],ex[0]];a=len(K.tiles);b={m:len(q[0]) for m,q in K.B.items()};K.house(s0,s1,n0,dep,fl,1,skirt=True,org=0.,ov=.9,low=.92,shop=False);A.append((a,len(K.tiles),b))
    one(EX,-6.2,6.2,6.5,5.4,2);nA={m:len(q[0]) for m,q in K.B.items()}
    one(EN,-5.6,5.6,7.6,4.6,2);one(-EN,-5.6,5.6,7.6,4.6,2)
    bai.EX[:]=EX;bai.EN[:]=EN;K.sg=1;K.org=0.
    for a,b,h in((-2.6,2.6,4.5),(-6.,-2.72,3.5),(2.72,6.,3.5)):                              # the screen wall that hands the evening sun back into the court
        K.box('stone',a,b,-7.9,-7.4,0,.7);K.box('lime',a+.05,b-.05,-7.86,-7.44,.7,h-.5);K.box('gband',a,b,-7.92,-7.38,h-.5,h-.2);K.slope(a-.12,b+.12,-8.25,h-.22,-7.65,h+.18);K.slope(a-.12,b+.12,-7.05,h-.22,-7.65,h+.18);K.ridge(a-.12,b+.12,-7.65,h+.18)
    K.box('pave',-7.2,7.2,-7.4,6.5,-.02,.03);ntile=[len(q[0]) for q in K.tiles];P,X,Y=[np.concatenate(q) for q in zip(*K.tiles)];grp=np.repeat([next((i for i,(a,b,_) in enumerate(A) if a<=j<b),3) for j in range(len(ntile))],ntile)
    r=np.random.default_rng(5);cam_n=P@np.r_[EN,0];hero=int(np.argmin(np.where(grp==0,np.linalg.norm(P-(w3(.6,5.55,0)+[0,0,P[grp==0][:,2].min()+.12]),axis=1),1e9)));hp=P[hero].copy();d=np.linalg.norm(P-hp,axis=1)
    T0=np.where(grp==0,1.35+.52*np.log1p(d*1.5)+r.uniform(0,.35,len(P)),np.where(grp==1,4.2,np.where(grp==2,4.45,4.9))+.10*(P[:,2]-3.)+r.uniform(0,.5,len(P)));T0[hero]=.95
    T=np.concatenate([K.weather(i,q,np.random.default_rng(77)) for i,q in enumerate(K.tiles)]);S=Swarm('tiles',P,X,Y,T0,fine_tile(),uv=T,drop=2.4,dur=.75)
    lim=nA
    class G2(Grow): pass
    G=Grow(K,lambda c,lo,hi:np.where((c[:,:2]@EN>6.1)&(np.abs(c[:,:2]@EX)<6.6),2.35+.16*lo.clip(0,9)+.02*np.abs(c[:,:2]@EX),3.7+.13*lo.clip(0,9)+.02*np.abs(c[:,:2]@EX)),dur=.7)
    clayed(d=(*(EX*.94-EN*.34),0.),width=.9);sun=lamp('SUN',w3(-30,-34,30),w3(0,0,0),5.2,(1.,.84,.64),1.6);lamp('SUN',w3(30,20,16),w3(0,0,0),.7,(.55,.70,1.),12)
    from scipy.interpolate import PchipInterpolator as PI
    k=np.array([0,.95,1.7,2.9,4.3,5.8,7.5]);lo=PI(k,[hp+w3(-.55,-1.0,.42),hp+w3(-.42,-.85,.36),hp+w3(-1.2,-2.2,1.0),w3(-6.5,-8.5,8.2),w3(-13,-19,13.5),w3(-12,-24,17.),w3(-8.5,-25.5,17.5)]);to=PI(k,[hp+[0,0,.10],hp+[0,0,.02],hp+w3(.3,.4,.1),w3(0,7.5,4.2),w3(0,2.5,2.4),w3(0,.6,1.6),w3(0,.4,1.7)]);ln=PI(k,[50,50,42,32,32,34,36])
    def pose(t): S.at(t);G.at(t);front(np.interp(t,[5.55,6.9],[-17,19]));return lo(t),to(t),float(ln(t))
else:
    street.GATE.update(m='citywall',old=True,real=True);import ascent,westgate as wg;bai.Kit.endvar=True;before=set(bpy.data.objects);K=bai.Kit();K.lan=[];K.flats=[];K.rng=np.random.default_rng(77);wg.gate(K);z0=K.org;c0=w3(-23.,0,z0);own=[o for o in bpy.data.objects if o not in before and o.type=='MESH']
    P,X,Y=[np.concatenate(q) for q in zip(*K.tiles)];T=np.concatenate([K.weather(i,q,np.random.default_rng(77)) for i,q in enumerate(K.tiles)]);P=P-c0
    for m,(q,uv,_) in K.B.items(): q[:]=[a-c0 for a in q]
    r=np.random.default_rng(5);S=Swarm('tiles',P,X,Y,1.95+.115*(P[:,2]-12.5)+.02*np.abs(P[:,:2]@EN)+r.uniform(0,.35,len(P)),bai.tile_proto(),uv=T,drop=3.4,dur=.8)
    class Lay:
        """the wall goes up course by course: every brick drops the last hand's breadth into its bed"""
        def __init__(s,o):
            n=len(o.data.vertices);v=np.empty(n*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)-c0.astype('f4');s.o,s.v=o,v;b=o.name.startswith('gw_bricks');k=12 if b else 1;s.k=k;g=v.reshape(-1,k,3);c=g.mean(1);s.b=b;rr=np.random.default_rng(8);s.t=(.10+.165*c[:,2]+.012*np.abs(c[:,:2]@EN)+rr.uniform(0,.16,len(c))) if b else None;s.top=None if b else (.10+.165*v[:,2]+.012*np.abs(v[:,:2]@EN))
        def at(s,t):
            if s.b: a=1-out(t,s.t-.0,s.t+.30);w=s.v.reshape(-1,s.k,3).copy();w[:,:,2]+=(a**1.5*.9)[:,None];d=EX[None]*(a*.35)[:,None];w[:,:,:2]+=d[:,None];hid=t<s.t;w[hid]=w[hid][:,:1]*0-[0,0,60.];w=w.reshape(-1,3)
            else: h=max((t-.22)/.165,0);w=s.v.copy();w[:,2]=np.minimum(w[:,2],h) if h>w[:,2].min()+.02 else -60.
            s.o.data.vertices.foreach_set('co',w.astype('f4').ravel());s.o.data.update()
    LY=[Lay(o) for o in own]
    G=Grow(K,lambda c,lo,hi:.30+.150*lo.clip(0,24)*np.where(lo>9,.92,1.)+.012*np.abs(c[:,:2]@EN),dur=.6);clayed(d=(*(EN*.96-EX*.2),.18),width=1.8);lamp('SUN',w3(46,-40,34),w3(0,0,0),5.4,(1.,.82,.60),1.4);lamp('SUN',w3(-30,34,20),w3(0,0,0),.8,(.55,.70,1.),12)
    L_=[];bpy.context.view_layer.update()
    q_=np.array(wg.LANT);lt=street.lantern();lt.location=(0,0,-900);LN_=[]
    for a_,b_,z_ in q_: o_=lt.copy();bpy.context.scene.collection.objects.link(o_);LN_.append((o_,w3(a_,b_,z_-.8)-w3(-23.,0,0),2.75+1.3*(float((w3(a_,b_,z_-.8)-w3(-23.,0,0))@np.array([*(EN*.96-EX*.2),.18]))+36)/76+.06+r.uniform(0,.12)))
    from scipy.interpolate import PchipInterpolator as PI
    k=np.array([0,1.4,2.9,4.6]);lo=PI(k,[w3(33,-17,2.0),w3(41,-18,4.4),w3(51,-11,8.),w3(56,-3.5,9.6)]);to=PI(k,[w3(8,0,4.),w3(4,0,7.),w3(0,0,9.8),w3(0,0,10.2)]);ln=PI(k,[25,26,28,30])
    def pose(t):
        S.at(t);G.at(t);[q.at(t) for q in LY];front(np.interp(t,[2.75,4.05],[-36,40]))
        for o_,p_,t0_ in LN_: e_=out(t,t0_,t0_+.45);o_.scale=(1.7*e_+1e-4,)*3;o_.location=tuple(p_)
        return lo(t),to(t),float(ln(t))
c=camera((0,0,5),(0,1,5),35);os.makedirs(O,exist_ok=True)
import json
def note(f,l,q,ln_,**k):
    """what the captions and dimension lines need to find their place"""
    p=O+'/cam.json';J=json.load(open(p)) if os.path.exists(p) else {};J[str(f)]=dict(loc=[float(x) for x in l],to=[float(x) for x in q],lens=float(ln_),**k);json.dump(J,open(p,'w'))
DIM=dict(top=float(P[:,2].max()),n=len(P),eave=float(np.percentile(P[:,2],1)),e0=float((P[:,:2]@EX).min()),e1=float((P[:,:2]@EX).max()),n0=float((P[:,:2]@EN).min()),n1=float((P[:,:2]@EN).max()));print('dims',DIM)
TL=S.t0
import time
for f in F:
    p=f'{O}/{f:04d}.exr'
    if os.path.exists(p): continue
    a=time.time();l,q,n=pose(f/FPS);note(f,l,q,n,tiles=int((TL<=f/FPS).sum()) if TL is not None else 0,**DIM);aim(c,l,q);c.data.lens=n;shot(p);print('frame',f,round(time.time()-a,1),flush=True)

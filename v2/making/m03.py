"""m03.py a|b frames WxHxSPP outdir - one tile, a roof, a courtyard; then the gate. Studio renders for part 03"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/making')
from stage import *
import bai,street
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
    T=np.concatenate([K.weather(i,q,np.random.default_rng(77)) for i,q in enumerate(K.tiles)]);S=Swarm('tiles',P,X,Y,T0,bai.tile_proto(),uv=T,drop=2.4,dur=.75)
    lim=nA
    class G2(Grow): pass
    G=Grow(K,lambda c,lo,hi:np.where((c[:,:2]@EN>6.1)&(np.abs(c[:,:2]@EX)<6.6),2.35+.16*lo.clip(0,9)+.02*np.abs(c[:,:2]@EX),3.7+.13*lo.clip(0,9)+.02*np.abs(c[:,:2]@EX)),dur=.7)
    clayed(d=(*(EX*.94-EN*.34),0.),width=.9);sun=lamp('SUN',w3(-30,-34,30),w3(0,0,0),5.2,(1.,.84,.64),1.6);lamp('SUN',w3(30,20,16),w3(0,0,0),.7,(.55,.70,1.),12)
    from scipy.interpolate import PchipInterpolator as PI
    k=np.array([0,.95,1.7,2.9,4.3,5.8,7.5]);lo=PI(k,[hp+w3(-.55,-1.0,.42),hp+w3(-.42,-.85,.36),hp+w3(-1.2,-2.2,1.0),w3(-6.5,-8.5,8.2),w3(-13,-19,13.5),w3(-12,-24,17.),w3(-8.5,-25.5,17.5)]);to=PI(k,[hp+[0,0,.10],hp+[0,0,.02],hp+w3(.3,.4,.1),w3(0,7.5,4.2),w3(0,2.5,2.4),w3(0,.6,1.6),w3(0,.4,1.7)]);ln=PI(k,[50,50,42,32,32,34,36])
    def pose(t): S.at(t);G.at(t);front(np.interp(t,[5.55,6.9],[-17,19]));return lo(t),to(t),float(ln(t))
else:
    street.GATE.update(m='citywall',old=True);import ascent;bai.Kit.endvar=True;bai.Kit.more=dict(citywall=ascent.m_citywall,ashlar=ascent.m_ashlar,caihua=ascent.m_caihua,deck=lambda:scan('k_deck','large_grey_tiles',2.3,sat=.35,val=.44,wet=.5,notile=True),paper=lambda:bai.m_plain_('k_paper',(.30,.245,.165),.9),gilt=lambda:bai.m_plain_('k_gilt',(.20,.125,.042),.6),dgb=lambda:bai.m_plain_('k_dgb',(.055,.115,.17),.7),dgg=lambda:bai.m_plain_('k_dgg',(.05,.13,.085),.7))
    K=bai.Kit();K.lan=[];K.flats=[];street.gate(K,-31.,-18.);z0=K.org;P,X,Y=[np.concatenate(q) for q in zip(*K.tiles)];T=np.concatenate([K.weather(i,q,np.random.default_rng(77)) for i,q in enumerate(K.tiles)]);c0=w3(-24.5,0,z0)
    P=P-c0
    for m,(q,uv,_) in K.B.items(): q[:]=[a-c0 for a in q]
    r=np.random.default_rng(5);S=Swarm('tiles',P,X,Y,1.35+.115*(P[:,2]-9)+.02*np.abs(P[:,:2]@EN)+r.uniform(0,.35,len(P)),bai.tile_proto(),uv=T,drop=3.4,dur=.8)
    G=Grow(K,lambda c,lo,hi:.12+.075*lo.clip(0,24)+.012*np.abs(c[:,:2]@EN),dur=.6);clayed(d=(*(EN*.96-EX*.2),.18),width=1.6);lamp('SUN',w3(46,-40,34),w3(0,0,0),5.4,(1.,.82,.60),1.4);lamp('SUN',w3(-30,34,20),w3(0,0,0),.8,(.55,.70,1.),12)
    from scipy.interpolate import PchipInterpolator as PI
    k=np.array([0,1.4,2.8,4.6]);lo=PI(k,[w3(24,-13,2.2),w3(31,-14,4.2),w3(39,-9,7.5),w3(43,-3.,9.)]);to=PI(k,[w3(0,0,5.),w3(0,0,8.),w3(0,0,9.6),w3(0,0,9.8)]);ln=PI(k,[26,27,29,31])
    def pose(t): S.at(t);G.at(t);front(np.interp(t,[2.55,3.95],[-24,27]));return lo(t),to(t),float(ln(t))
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

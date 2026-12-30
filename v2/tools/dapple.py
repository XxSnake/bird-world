"""dapple.py shot f0 f1 [out shot] - the sun on the street, leaf by leaf. A frame drawn with a few samples only guesses how the light falls through a crown: soft blots.
Trees, houses and the sun stand still, so film.py (SCAN=...) looks straight down once and measures where the sun reaches the ground, with 1.5 cm to a pixel.
Here every frame looks that map up where its own pixels lie (through its own open shutter), learns from the frame itself how bright sun and shade are just there, and puts the true pattern in place of the blots.
Needs film/floor/*.exr, film/<shot>/pos, raw/space.json. Where the frame disagrees (somebody walks by) it stays as it was."""
import sys,os,glob,json,math,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from numba import njit,prange
from devel import load,pick
F_='/home/user/bird-world/v2/film/';CM=1.5;AX=math.radians(22.);EX=np.array([math.cos(AX),math.sin(AX)],'f4');EN=np.array([-math.sin(AX),math.cos(AX)],'f4')
def ground(): return np.load(F_+'floor/gs.npy')
def floor():
    """the tiles as one long map: rows along the street, columns across it; [sun*colour, colour, colour rgb], and where it holds"""
    q=F_+'floor/map.npz';T=sorted(glob.glob(F_+'floor/floor_*.exr'));g=ground()
    if os.path.exists(q) and os.path.getmtime(q)>max(os.path.getmtime(p) for p in T): d=np.load(q);return d['V'],d['A'],d['ok'],float(d['s0']),float(d['hw'])
    S={}
    for p in T:
        s=int(os.path.basename(p).split('_')[1])/10;d=load(p);C,A,P=(np.nan_to_num(pick(d,n,c)[...,:3]).astype('f4') for n,c in(('Combined','RGB'),('Denoising Albedo','RGB'),('Position','XYZ')));h=P[...,2]-np.interp(P[...,0]*EX[0]+P[...,1]*EX[1],*g);a=A.mean(2);v=C.mean(2)/(a+.004);ok=(np.abs(h-.06)<.22)&(a>.004)
        S.setdefault(s,[]).append((v,A,ok))
    out=[]
    for s in sorted(S):
        v=np.stack([np.where(k,x,-1) for x,_,k in S[s]]);i=v.argmax(0);A=np.take_along_axis(np.stack([a for _,a,_ in S[s]]),i[None,...,None],0)[0];out.append((v.max(0),A))      # two moments of the day's traffic: whoever walked there has gone on in one of them
    V=np.concatenate([o[0] for o in out],1);A=np.concatenate([o[1] for o in out],1);ok=V>=0;V=np.maximum(V,0);V/=np.percentile(V[ok],97);V=np.clip(V,0,1.15);V=V[::-1].T;A=A[::-1].transpose(1,0,2);ok=ok[::-1].T        # [along, across from south to north]
    k=ok.astype('f4');b=lambda q,s:cv2.GaussianBlur(q*k,(0,0),s)/(cv2.GaussianBlur(k,(0,0),s)+1e-4);V=np.where(ok,cv2.bilateralFilter(b(V.astype('f4'),.8).astype('f4'),7,.22,2.2),0)                            # the grain of the measurement itself
    hw=V.shape[1]*CM/200;V,A,ok=(np.ascontiguousarray(x) for x in(V,A,ok));np.savez(q,V=V.astype('f2'),A=A.astype('f2'),ok=ok,s0=min(S),hw=hw);return V,A,ok,min(S),hw
def pyramid(X):
    P=[X]
    while min(P[-1].shape[:2])>24: P.append(cv2.resize(P[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return P
@njit(parallel=True,fastmath=True,cache=True)
def look_up(s,n,m,es,en,mv,L0,off,shp,C,cm,s0,hw,k):
    """mean of the map over the pixel's own patch of ground, drawn out along the street by the open shutter"""
    H,W=s.shape;K=C.shape[1];O=np.zeros((H,W,K),np.float32)
    for y in prange(H):
        for x in range(W):
            if m[y,x]<=0: continue
            ext=math.sqrt(es[y,x]**2+mv*mv)*1.;fine=max(en[y,x],ext/k);l=min(max(math.log(max(fine/cm,1.))/math.log(2.),0.),len(shp)-1.001);li=int(l);lf=l-li
            for j in range(k):
                q=s[y,x]+((j+.5)/k-.5)*ext
                for z in range(2):
                    w=(1-lf) if z==0 else lf
                    if w<=0: continue
                    c=cm*2.**(li+z);h_,w_=shp[li+z];fy=(q-s0)/c-.5;fx=(n[y,x]+hw)/c-.5;iy=int(math.floor(fy));ix=int(math.floor(fx));a,b=fx-ix,fy-iy;o=off[li+z]
                    for jj in range(2):
                        for ii in range(2):
                            yy=min(max(iy+jj,0),h_-1);xx=min(max(ix+ii,0),w_-1);u=w*(a if ii else 1-a)*(b if jj else 1-b)/k
                            for e in range(K): O[y,x,e]+=u*C[o+yy*w_+xx,e]
    return O
class Floor:
    def __init__(s):
        V,A,ok,s.s0,s.hw=floor();V,A=V.astype('f4'),A.astype('f4');a=A.mean(2);k=ok.astype('f4');P=pyramid(np.dstack([V*a*k,a*k,k]));s.shp=np.array([p.shape[:2] for p in P]);s.off=np.r_[0,np.cumsum(s.shp.prod(1))][:-1];s.C=np.concatenate([p.reshape(-1,3) for p in P]).astype('f4');s.len=V.shape[0]*CM/100
    def at(s,S,N,m,es,en,mv): o=look_up(S,N,m,es,en,mv,0,s.off,s.shp,s.C,CM/100,s.s0,s.hw,16);k=np.maximum(o[...,2],1e-3);return o[...,0]/k,o[...,1]/k,o[...,2]
def fit(L,g1,g2,w,r,sg):
    """how strong sun and shade are in this part of the frame: road = colour x (sky + sun x pattern). Measured on both after the same blur, so that the blots do not pass for weak sun"""
    B=lambda q,z:cv2.GaussianBlur(q,(0,0),z);k0=B(w,sg)+1e-4;a=B(g1*w,sg)/k0;b=B(g2*w,sg)/k0;h=cv2.resize;H,W_=w.shape;D=lambda q:h(q,(W_//4,H//4),interpolation=cv2.INTER_AREA);U=lambda q:h(q,(W_,H),interpolation=cv2.INTER_CUBIC);wd=D(w);M=lambda q:B(D(q)*wd,r/4)+0.
    aa,bb,ab=M(a*a),M(b*b),M(a*b);e=.004*bb+1e-9;O=[];k1=M(np.ones_like(w))+1e-5
    for i in range(3):
        l=B(L[...,i]*w,sg)/k0;la,lb=M(l*a),M(l*b);d=(aa+e)*(bb+1e-9)-ab*ab;c1=np.maximum((la*bb-lb*ab)/d,0);c2=np.maximum((lb*(aa+e)-la*ab)/d,0);O.append((c1,c2))
    ok=np.clip(k1/.02,0,1)
    return np.dstack([U(B(c1*ok,6)/(B(ok,6)+1e-4))*g1+U(B(c2*ok,6)/(B(ok,6)+1e-4))*g2 for c1,c2 in O]).astype('f4')
def one(x,V,cam,camb,cama,Rt,FL,lens=24.,r=70,sg=4.,far=75.):
    H,L=x.shape[:2];f=L*lens/36.;P=V+np.array(cam,'f4');S=P[...,0]*EX[0]+P[...,1]*EX[1];N=P[...,0]*EN[0]+P[...,1]*EN[1];h=P[...,2]-np.interp(S,*ground());d=np.linalg.norm(V,axis=2);sky=(V==0).all(2);up=np.maximum(-V[...,2],.05)
    m=((np.abs(h-.06)<.20)&(np.abs(N)<FL.hw-.15)&(S>FL.s0+.3)&(S<FL.s0+FL.len-.3)&~sky&(d<far)).astype('f4');m=cv2.erode(m,np.ones((3,3)))
    if m.mean()<.01: return x,m*0
    mv=.5*float(np.linalg.norm(np.array(cama)-np.array(camb)))/2*.5;g1,g2,k=FL.at(S.astype('f4'),N.astype('f4'),m,(d*d/(up*f)).astype('f4'),(d/f).astype('f4'),mv);m=m*(k>.6)
    G=lambda q,s:cv2.GaussianBlur(q,(0,0),s);s_=G(x,.7);leaf=np.clip((1-s_[...,2]/np.maximum(s_[...,0],1e-5)-.44)/.12,0,1);rb=np.log((s_[...,0]+1e-4)/(s_[...,2]+1e-4));bs=G(rb*m,14.)/(G(m,14.)+1e-3);leaf=np.maximum(leaf,np.clip((rb-bs-.16)/.16,0,1))*m;leaf=G(cv2.dilate(leaf.astype('f4'),np.ones((3,3))),.7)      # what has fallen keeps its own drawing and only takes the light
    w=m*(1-np.clip(leaf*1.5,0,1));q=fit(x,g1,g2,w,r,sg);road=lambda z,s:G(z*w[...,None] if z.ndim==3 else z*w,s)/((G(w,s)[...,None] if z.ndim==3 else G(w,s))+1e-3);own=road(x,2.2);new=road(q,1.6);lit=np.clip((new.mean(2)+.002)/(own.mean(2)+.002),.25,4.)[...,None];lit=np.where((G(w,2.2)>.03)[...,None],lit,1.)
    fine=x-G(x,1.1);o=(q+fine*.8)*(1-leaf[...,None])+x*lit*leaf[...,None];t=lambda z:np.log(np.maximum(z.mean(2),0)+.01)
    e=np.abs(road(t(x),7.)-road(t(q),7.));e=np.where(G(w,7.)>.05,e,1.);a=m*np.clip((.42-e)/.16,0,1)*np.clip((far-d)/20.,0,1);a=G(cv2.erode(a.astype('f4'),np.ones((3,3))),1.2)[...,None];return np.maximum(x*(1-a)+o*a,0),a[...,0]
if __name__=='__main__':
    from steady import save
    sh,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4] if len(sys.argv)>4 else sh;J=json.load(open(F_+sh+'/raw/space.json'));FL=Floor();import shutil;os.makedirs(F_+sh+'/plain',exist_ok=True)
    for t in range(a,b+1):
        p=f'{F_}{sh}/{t:04d}.exr';q=f'{F_}{sh}/pos/{t:04d}.npz';u=f'{F_}{sh}/plain/{t:04d}.exr'
        if not os.path.exists(q): print('no positions',t);continue
        if out==sh and not os.path.exists(u): shutil.copy2(p,u)
        x=np.ascontiguousarray(pick(load(u if os.path.exists(u) else p),'Combined','RGB')[...,:3]).astype('f4');V=np.load(q)['q'].astype('f4');g=lambda k:J[str(min(max(k,min(int(i) for i in J if i.lstrip('-').isdigit())),max(int(i) for i in J if i.lstrip('-').isdigit())))]['loc'];o,w=one(x,V,g(t),g(t-1),g(t+1),None,FL,J['lens']);os.makedirs(F_+out,exist_ok=True);save(f'{F_}{out}/{t:04d}.exr',o);print('dapple',t,'share',round(float((w>.5).mean()),2),flush=True)

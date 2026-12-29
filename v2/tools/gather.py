"""gather.py dir f0 f1 [r] - neighbouring frames see the same houses and trees: their raw samples are laid over one another where they belong in space, so a pixel of a frame drawn with 8 samples ends up with sixty or more,
and foliage, tiles and far windows need not be guessed by the denoiser. What moves (people, cars, falling leaves) or was hidden keeps its own samples.
Needs positions, albedo, normals and space.json (render with SPACE=1). From the command line it writes dir/gathered/NNNN.npy (half floats, scene light); tools/finish.py uses it on whole shots."""
import sys,os,json,math,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from numba import njit,prange
from devel import load,pick
@njit(parallel=True,fastmath=True,cache=True)
def add(X,Dt,Nk,Dk,Pk,Ak,Rt,Rk,ck,f,S,SA,W,W2,wt,sharp,ctol,tk):
    H,L=Dt.shape[:2];na=Ak.shape[2]
    for y in prange(H):
        for x in range(L):
            a=X[y,x,0];b=X[y,x,1];c=X[y,x,2];sky=a==0. and b==0. and c==0.
            if sky:
                u=(x+.5-L/2)/f;v=(H/2-y-.5)/f;p0=Rt[0,0]*u+Rt[0,1]*v-Rt[0,2];p1=Rt[1,0]*u+Rt[1,1]*v-Rt[1,2];p2=Rt[2,0]*u+Rt[2,1]*v-Rt[2,2]
            else: p0,p1,p2=a-ck[0],b-ck[1],c-ck[2]
            q0=Rk[0,0]*p0+Rk[1,0]*p1+Rk[2,0]*p2;q1=Rk[0,1]*p0+Rk[1,1]*p1+Rk[2,1]*p2;q2=Rk[0,2]*p0+Rk[1,2]*p1+Rk[2,2]*p2
            if q2>-.05: continue
            fx=L/2-f*q0/q2;fy=H/2+f*q1/q2;ix=int(math.floor(fx));iy=int(math.floor(fy))
            if ix<1 or iy<1 or ix>=L-1 or iy>=H-1: continue
            dx=fx-ix-.5;dy=fy-iy-.5;w=wt*math.exp(-(dx*dx+dy*dy)*sharp)
            if not sky:                                                                       # does anything in the 3 x 3 pixels there lie where this pixel lies?
                d=math.sqrt(q0*q0+q1*q1+q2*q2);tol=(.10+.025*d)*tk+.0015*d;ok=False
                for j in range(-1,2):
                    for i in range(-1,2):
                        e0=Pk[iy+j,ix+i,0]-a;e1=Pk[iy+j,ix+i,1]-b;e2=Pk[iy+j,ix+i,2]-c
                        if e0*e0+e1*e1+e2*e2<tol*tol: ok=True
                if not ok: continue
            s=0.
            for k in range(3): r=math.log((Dk[iy,ix,k]+.012)/(Dt[y,x,k]+.012));s+=r*r
            w*=math.exp(-s/(3*ctol*ctol))
            if w<.02*wt: continue
            for k in range(3): S[y,x,k]+=w*Nk[iy,ix,k]
            for k in range(na): SA[y,x,k]+=w*Ak[iy,ix,k]
            W[y,x]+=w;W2[y,x]+=w*w
def read(p):
    """denoised light, bare samples (stray ones held down), positions, albedo + normal"""
    d=load(p);g=lambda n,c='RGB':np.nan_to_num(np.ascontiguousarray(pick(d,n,c)[...,:3]).astype('f4'),nan=0.,posinf=0. if c=='XYZ' else 6e4,neginf=0.);D=np.clip(g('Combined'),0,6e4);N=np.clip(g('Noisy Image'),0,6e4);bad=~np.isfinite(pick(d,'Combined','RGB')[...,:3]).all(2)|~np.isfinite(pick(d,'Noisy Image','RGB')[...,:3]).all(2)
    if bad.any(): m=cv2.dilate(bad.astype('u1'),np.ones((3,3)))>0;q_=np.stack([cv2.blur(np.where(m,0,x_),(9,9))/np.maximum(cv2.blur((~m).astype('f4'),(9,9)),1e-3) for x_ in np.moveaxis(D,-1,0)],-1);D=np.where(m[...,None],q_,D);N=np.where(m[...,None],q_,N);print('mended',int(bad.sum()),'pixels',os.path.basename(p),flush=True)      # one ray that ran off to infinity must not black out half a picture;N=np.minimum(N,cv2.dilate(D,np.ones((7,7)))*14+.4)
    try: A=np.concatenate([g('Denoising Albedo'),g('Denoising Normal','XYZ')],2)
    except Exception: A=np.zeros(D.shape[:2]+(0,),'f4')
    return D,N,g('Position','XYZ'),A
def gather(t,F,J,r=4,sharp=1.6,ctol=.30):
    D,N,X,A=F[t];H,L=D.shape[:2];f=L*J['lens']/36.;S=np.zeros_like(D);SA=np.zeros_like(A);W=np.zeros((H,L),'f4');W2=np.zeros((H,L),'f4');Rt=np.array(J[str(t)]['rot'],'f4')
    for k in range(t-r,t+r+1):
        if k not in F: continue
        Dk,Nk,Pk,Ak=F[k];Rk,ck=(np.array(J[str(k)][q],'f4') for q in('rot','loc'));add(X,D,Nk,Dk,Pk,Ak,Rt,Rk,ck,f,S,SA,W,W2,math.exp(-.5*((k-t)/(max(r,1)*.8))**2),sharp,ctol,float(J.get('tolk',1.)))
    w=np.maximum(W,1e-9)[...,None];return S/w,SA/w,W*W/np.maximum(W2,1e-9)
def stray(x,A=None,D=None,k=2.2,e=.006):
    """a glint one pixel wide that none of its neighbours share, on a surface no lighter than theirs, is a stray sample, not a leaf. Bare samples are measured
    against the denoised picture D (against each other they would leave a crawling pattern on sunlit ground)"""
    l=x.mean(2);m=cv2.medianBlur((l if D is None else D.mean(2)).astype('f4'),5);bad=l>m*k+e
    if A is not None and A.shape[2]: q=A[...,:3].mean(2);bad&=q<cv2.medianBlur(q.astype('f4'),5)*1.35+.02
    return np.where(bad[...,None],x*(m*(1.15 if D is None else k*.8)/np.maximum(l,1e-6))[...,None],x)
def air(y,X,c):
    """kilometres of moving air stand between the lens and a far slope: single sunlit crowns melt into the tone of the wood around them, the outline of the ridge stays"""
    H,L=y.shape[:2];d=np.linalg.norm(X-np.array(c,'f4'),axis=2);sky=(X==0).all(2);d[sky]=0;w=np.clip((d-650.)/1150.,0,1);w=(w*w*(3-2*w))[...,None].astype('f4');m=(d>650.).astype('f4')
    if not m.any(): return y
    med=np.stack([cv2.medianBlur(np.where(m>0,y[...,i],y[...,i]).astype('f4'),5) for i in range(3)],-1);z=np.where(sky[...,None],y,np.minimum(y,med*1.14+.004)*w+y*(1-w));s=1.2*L/1600;n=cv2.GaussianBlur(z*m[...,None],(0,0),s);q=cv2.GaussianBlur(m,(0,0),s)[...,None];b=n/np.maximum(q,1e-4)
    return np.where(m[...,None]>0,z*(1-.85*w)+b*.85*w,y)
def flat(X,k=6):
    """how plain the ground is under a pixel: 1 on roads and walls, 0 among leaves, tiles and railings"""
    P=cv2.GaussianBlur(np.stack([cv2.medianBlur(X[...,i].astype('f4'),5) for i in range(3)],-1),(0,0),1.5);v=np.zeros(X.shape[:2],'f4')
    H,L=v.shape
    for ax in(0,1):
        a,b=np.roll(P,k,ax),np.roll(P,-k,ax);u=np.linalg.norm(a+b-2*P,axis=2)/(np.linalg.norm(a-b,axis=2)+1e-4)
        if ax==0: u[:k]=u[k];u[H-k:]=u[H-k-1]                                                # nothing lies beyond the edge of the picture: go by the nearest that has neighbours
        else: u[:,:k]=u[:,k:k+1];u[:,L-k:]=u[:,L-k-1:L-k]
        v=np.maximum(v,u)
    v=cv2.blur(np.minimum(v,1.),(9,9));v[(X==0).all(2)]=1.;f=np.clip((.22-v)/.10,0,1).astype('f4');e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27));f=cv2.morphologyEx(cv2.copyMakeBorder(f,30,30,30,30,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,e)[30:-30,30:-30]      # single leaves on the road belong to the road
    return cv2.GaussianBlur(f,(0,0),1.5)
def final(t,F,J,r=4,grain=.12,**k):
    """the samples of nine frames laid together, a light hand of the denoiser over that, and a little of the bare samples back for grain.
    Where plain ground lies in broken sun the samples are too wild for that (the denoiser would find worms in them): there the nine frames are denoised first and laid together afterwards"""
    from oidn import den
    D,N,X,A=F[t];na=A.shape[2];G={q:(a[0],a[1],a[2],np.concatenate([a[3],a[0]],2)) for q,a in F.items() if abs(q-t)<=r};M,Q,n=gather(t,G,J,r,**k);w=np.clip((n-1.)/2.,0,1)[...,None];E=D*(1-w)+Q[...,na:]*w;x=stray(N*(1-w)+M*w,A,D,4.,.012);aux=A*(1-w)+Q[...,:na]*w if na else None
    y=den(x,aux[...,:3],aux[...,3:]) if na else den(x);sky=(X==0).all(2)[...,None]
    l,m=(np.minimum(np.nan_to_num(k_),20.).mean(2) for k_ in(x,y));wild=np.sqrt(np.maximum(cv2.blur((l-m)**2,(9,9)),0))/(cv2.blur(m,(9,9))+.004);q=(flat(X)*cv2.blur(cv2.dilate(np.clip((wild-.10)/.18,0,1).astype('f4'),np.ones((15,15))),(15,15)))[...,None];lone=cv2.blur(cv2.dilate(np.clip(1.6-(n-1.),0,1).astype('f4')*(~sky[...,0]),np.ones((5,5))),(7,7))[...,None];q=np.maximum(q,lone);y=y*(1-q)+E*q      # behind somebody who walked on there is only this one frame to go by
    y=stray(y,A,None,1.7,.003);y=air(y,X,J[str(t)]['loc']);x=np.where(sky,x,np.minimum(x,y*1.6+.02));b=np.clip((n-1.2)/2.,0,1)[...,None];g=grain*(.4+.6*b)*(1-.75*q);z=np.minimum(x,cv2.dilate(y,np.ones((3,3)))*2+.006);return y*(1-g)+z*g,n
if __name__=='__main__':
    import time;d,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);r=int(sys.argv[4]) if len(sys.argv)>4 else 4;J=json.load(open(d+'/space.json'));os.makedirs(d+'/gathered',exist_ok=True);F={}
    for t in range(a,b+1):
        for k in list(F):
            if k<t-r: del F[k]
        for k in range(t-r,t+r+1):
            if k not in F and os.path.exists(f'{d}/{k:04d}.exr'): F[k]=read(f'{d}/{k:04d}.exr')
        t0=time.time();o,n=final(t,F,J,r);np.save(f'{d}/gathered/{t:04d}.npy',o.clip(0,6e4).astype('f2'));print(t,'mean frames per pixel',n.mean().round(2),'share over 4:',(n>4).mean().round(2),round(time.time()-t0,1),'s',flush=True)

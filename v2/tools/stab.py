"""stab.py <shot|clip.mp4> a b - is it steady from frame to frame? Neighbours are warped onto each frame by optical flow; what is left over is flicker, boiling and popping.
Prints: mean luma step (exposure flicker), residual in smooth parts at blotch scale (denoiser boiling), residual p99 (pops). Real clips give the yardstick."""
import sys,os,json,numpy as np,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from camera import shoot,look,sun_of,lin
def frames(src,a,b):
    if src.endswith('.mp4'):
        c=cv2.VideoCapture(src);c.set(1,a);O=[]
        for _ in range(b-a+1):
            ok,f=c.read()
            if not ok: break
            O.append(cv2.resize(f,(960,540),interpolation=cv2.INTER_AREA))
        return O
    O=[]
    for f in range(a,b+1):
        p=f'/home/user/bird-world/v2/film/{src}/{f:04d}.exr'
        if not os.path.exists(p): break
        K=look('leaf' if src=='coda' else src);x=lin(p,K.pop('raw',.22),K.pop('speck',False));O.append(cv2.resize(shoot(x,seed=f,sun=sun_of(p),fr=f,**K),(960,540),interpolation=cv2.INTER_AREA))
    return O
def measure(F):
    G=[cv2.cvtColor(f,6).astype('f4') for f in F];h,w=G[0].shape;yy,xx=np.mgrid[0:h,0:w].astype('f4');D=cv2.DISOpticalFlow_create(1);E,B,P,W=[],[],[],None
    for i in range(1,len(G)-1):
        R=[]
        for j in(i-1,i+1): fl=D.calc(G[i].astype('u1'),G[j].astype('u1'),None);R.append(cv2.remap(G[j],xx+fl[...,0],yy+fl[...,1],1,borderMode=2))
        d=G[i]-(R[0]+R[1])/2;d=d[30:-30,40:-40];flat=cv2.GaussianBlur(np.abs(cv2.Laplacian(G[i],5)),(0,0),6)[30:-30,40:-40];m=flat<np.percentile(flat,40);b=cv2.GaussianBlur(d,(0,0),5)
        E.append(d.mean());B.append(b[m].std());P.append(np.percentile(np.abs(cv2.GaussianBlur(d,(0,0),1.5)),99.5))
    return np.array(E),np.array(B),np.array(P)
if __name__=='__main__':
    s,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);F=frames(s,a,b);E,B,P=measure(F);print(f'{os.path.basename(s):12s} n={len(F)} step {np.abs(E).mean():.3f} (max {np.abs(E).max():.2f}) boil {B.mean():.3f} (max {B.max():.2f}) pop {P.mean():.2f} (max {P.max():.2f})')
    if '-v' in sys.argv: cv2.imwrite(f'/home/user/bird-world/v2/test/stab_{os.path.basename(s)[:8]}.jpg',np.vstack([np.hstack(F[i:i+2]) for i in(0,len(F)-3)]))

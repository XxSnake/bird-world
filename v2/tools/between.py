"""between.py shot f0 f1 [test] - pixel positions of a frame from those of the nearest frames before and after it, for tools/flight.py: the world stands still, so its points are carried over
and the nearest one wins; each result lies exactly on its own pixel's ray, so nothing is off by a fraction of a pixel. `test` compares with positions that were computed."""
import sys,os,time,numpy as np
sys.path.insert(0,'/home/user/bird-world/v2/tools');from numba import njit,prange;import flight as F
@njit(cache=True)
def carry(V,R0,dc,R,f,Z,sky):
    """points V (relative to the other camera, zero = sky) into depth map Z of this camera; dc = other place minus this one"""
    H,L=Z.shape
    for y in range(H):
        for x in range(L):
            a,b,c=V[y,x,0],V[y,x,1],V[y,x,2]
            if a==0 and b==0 and c==0:
                rx=(x+.5-L/2)/f;ry=(H/2-y-.5)/f;a=rx*R0[0,0]+ry*R0[0,1]-R0[0,2];b=rx*R0[1,0]+ry*R0[1,1]-R0[1,2];c=rx*R0[2,0]+ry*R0[2,1]-R0[2,2];s=True
            else: a+=dc[0];b+=dc[1];c+=dc[2];s=False
            d=-(R[0,2]*a+R[1,2]*b+R[2,2]*c)
            if d<.05: continue
            px=int(np.floor(L/2+f*(R[0,0]*a+R[1,0]*b+R[2,0]*c)/d));py=int(np.floor(H/2-f*(R[0,1]*a+R[1,1]*b+R[2,1]*c)/d))
            if 0<=px<L and 0<=py<H:
                if s: sky[py,px]=1
                elif d<Z[py,px]: Z[py,px]=d
@njit(parallel=True,cache=True)
def close(Z,sky):
    """a pixel nobody reached lies between its neighbours: it takes the farther side; and one through which the background shows between near points on all sides is closed"""
    H,L=Z.shape;O=Z.copy();n=0
    for y in prange(H):
        for x in range(L):
            if Z[y,x]<1e8: continue
            k=0;m=0.
            for j in range(max(y-1,0),min(y+2,H)):
                for i in range(max(x-1,0),min(x+2,L)):
                    if Z[j,i]<1e8: k+=1;m=max(m,Z[j,i])
            if k>=(6 if sky[y,x] else 1): O[y,x]=m
    return O
def make(shot,t,near):
    P=F.path();o=F.OFF[shot]-P['T'][0];R=np.ascontiguousarray(P['R'][t+o]).astype('f8');c=P['C'][t+o];Z=None
    for k in near:
        V=np.load(f'{F.F_}{shot}/pos/{k:04d}.npz')['q'].astype('f8')
        if Z is None: H,L=V.shape[:2];f=L*24/36.;Z=np.full((H,L),1e9);sky=np.zeros((H,L),'u1')
        carry(V,np.ascontiguousarray(P['R'][k+o]).astype('f8'),(P['C'][k+o]-c).astype('f8'),R,f,Z,sky)
    for _ in range(3): Z=close(Z,sky)
    x=(np.arange(L)+.5-L/2)/f;y=(H/2-np.arange(H)-.5)/f;q=(x[None,:,None]*R[:,0]+y[:,None,None]*R[:,1]-R[:,2])*np.where(Z<1e8,Z,0)[...,None];return q.astype('f2')
if __name__=='__main__':
    sh,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);D=f'{F.F_}{sh}/pos/';have=sorted(int(p[:4]) for p in os.listdir(D) if p.endswith('.npz'));test='test' in sys.argv
    for t in range(a,b+1):
        if t in have and not test: continue
        lo=[k for k in have if k<t and (not test or (t-k)%3)][-1:] if not test else [t-1];hi=[k for k in have if k>t][:1] if not test else [t+2]
        t0=time.time();q=make(sh,t,lo+hi)
        if test:
            T=np.load(D+f'{t:04d}.npz')['q'].astype('f4');q=q.astype('f4');zt=np.linalg.norm(T,axis=2);zq=np.linalg.norm(q,axis=2);both=(zt>0)&(zq>0);e=np.abs(zq-zt)[both]/zt[both];print(t,'sky wrong %.3f'%((zt>0)!=(zq>0)).mean(),'depth off >2%% %.3f'%(e>.02).mean(),'>10%% %.3f'%(e>.1).mean(),'median %.5f'%np.median(e),round(time.time()-t0,1),'s')
        else: np.savez_compressed(D+f'{t:04d}.npz',q=q);print('between',t,lo,hi,round(time.time()-t0,1),flush=True)

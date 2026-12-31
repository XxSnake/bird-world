"""throw.py - the shutter for frames in which leaves brush past the eye (flight.py, FW=1). There the way back from the finished picture to the drawn one is not unique: a twig half a metre away jumps sixty pixels while the sky stands still.
So every drawn point is thrown forward to where it stands at each instant of the shutter, near ones over far ones; what a leaf uncovers is filled from the far things around it, never from the leaf"""
import numpy as np,cv2,math
from numba import njit,prange
NR=1.3                                                                                      # what is nearer than this is smeared no further than a thing at this distance would be: a leaf at the tip of the beak would tear across half the picture
@njit(parallel=True,fastmath=True,cache=True)
def throw(X,Z,A,R,f,Rs,dC,fz,O,W):
    """one instant: X linear colour, Z depth, A 1 where the colour belongs to the far layer beyond doubt; O,W gather colour and weight"""
    H,L=Z.shape;K=8;B=np.full((K,H,L),np.float32(1e9));T=(H+K-1)//K
    M=R.T@Rs;d=dC@Rs                                                                        # from the drawn eye to the one of this instant
    for k in prange(K):
        for y in range(k*T,min(H,(k+1)*T)):
            for x in range(L):
                z=Z[y,x];a=(x+.5-L/2)/f*z;b=-(y+.5-H/2)/f*z;g=min(1.,z/NR);q0=M[0,0]*a+M[1,0]*b-M[2,0]*z-d[0]*g;q1=M[0,1]*a+M[1,1]*b-M[2,1]*z-d[1]*g;q2=-(M[0,2]*a+M[1,2]*b-M[2,2]*z-d[2]*g)
                if q2<.04: continue
                u=L/2+fz*q0/q2-.5;v=H/2-fz*q1/q2-.5;r=.5*z/q2*fz/f+.35;x0=max(int(math.ceil(u-r)),0);x1=min(int(math.floor(u+r)),L-1);y0=max(int(math.ceil(v-r)),0);y1=min(int(math.floor(v+r)),H-1)
                if x1-x0>24 or y1-y0>24: continue
                for j in range(y0,y1+1):
                    for i in range(x0,x1+1):
                        if q2<B[k,j,i]: B[k,j,i]=q2
    G=np.empty((H,L),np.float32)
    for y in prange(H):
        for x in range(L):
            m=B[0,y,x]
            for k in range(1,K): m=min(m,B[k,y,x])
            G[y,x]=m
    P=np.zeros((K,H,L,4),np.float32)
    for k in prange(K):
        for y in range(k*T,min(H,(k+1)*T)):
            for x in range(L):
                z=Z[y,x];a=(x+.5-L/2)/f*z;b=-(y+.5-H/2)/f*z;g=min(1.,z/NR);q0=M[0,0]*a+M[1,0]*b-M[2,0]*z-d[0]*g;q1=M[0,1]*a+M[1,1]*b-M[2,1]*z-d[1]*g;q2=-(M[0,2]*a+M[1,2]*b-M[2,2]*z-d[2]*g)
                if q2<.04: continue
                u=L/2+fz*q0/q2-.5;v=H/2-fz*q1/q2-.5;s=max(z/q2*fz/f,1.);r=s;x0=max(int(math.ceil(u-r)),0);x1=min(int(math.floor(u+r)),L-1);y0=max(int(math.ceil(v-r)),0);y1=min(int(math.floor(v+r)),H-1)
                if x1-x0>48 or y1-y0>48: continue
                for j in range(y0,y1+1):
                    wy=1-abs(j-v)/s
                    for i in range(x0,x1+1):
                        w=(1-abs(i-u)/s)*wy
                        if w>0 and q2<G[j,i]*1.06+.02:
                            for c in range(3): P[k,j,i,c]+=w*X[y,x,c]
                            P[k,j,i,3]+=w
    for y in prange(H):
        for x in range(L):
            w=0.;c0=c1=c2=0.
            for k in range(K): c0+=P[k,y,x,0];c1+=P[k,y,x,1];c2+=P[k,y,x,2];w+=P[k,y,x,3]
            if w>.05: O[y,x,0]=c0/w;O[y,x,1]=c1/w;O[y,x,2]=c2/w;W[y,x]=1.
            else: W[y,x]=0.
def far(X,Z,near):
    """the picture without the things close by: holes closed from their rims, coarse to fine, without steps"""
    a=(~near).astype('f4');o=np.zeros_like(X);w=np.zeros_like(a);g=1.
    for r in(1.5,3,6,12,24,48,96,192):
        k=min(1.,4./r);n=lambda q:cv2.resize(cv2.GaussianBlur(cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA),(0,0),r*k),(X.shape[1],X.shape[0]),interpolation=cv2.INTER_LINEAR);b=n(a);c=n(X*a[...,None]);u=g*np.clip(b*4,0,1)*1.;u=u*(1-w);o+=c/np.maximum(b,1e-4)[...,None]*u[...,None];w+=u
    o/=np.maximum(w,1e-4)[...,None];return np.where(near[...,None],o,X)
def shutter(X,Z,R,f,dC,Rs,fz):
    """X linear; the edge of a leaf is part leaf, part sky, and has the depth of only one of them: it goes with the leaf"""
    H,L=Z.shape;Zd=Z.copy()
    for r,lim in((1,60.),(2,8.),(4,1.6),(6,.8)):
        e=cv2.erode(Z,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)));Zd=np.where((e<lim)&(e<.75*Zd),e,Zd)
    near=Zd<np.minimum(12.,1e9);bg=far(X,Z,cv2.dilate(near.astype('u1'),np.ones((5,5),'u1'))>0).astype('f4');Zb=np.where(near,np.float32(3e4),Zd).astype('f4');N=len(dC);S=np.zeros_like(X);Rc=np.ascontiguousarray(R);X=np.ascontiguousarray(X.astype('f4'))
    for n in range(N):
        o=np.zeros_like(X);w=np.zeros((H,L),'f4');throw(X,Zd.astype('f4'),near,Rc,f,np.ascontiguousarray(Rs[n]),np.ascontiguousarray(dC[n]),fz,o,w)
        c=cv2.blur(w,(5,5));q=(w==0)&(c>.55)                                                  # a crack inside a leaf, not a view past it
        if q.any(): b=cv2.blur(o*w[...,None],(5,5));o[q]=(b/np.maximum(c,1e-4)[...,None])[q];w=w.copy();w[q]=1.
        if (w==0).any():                                                                      # uncovered: the far picture turned the same way
            K=lambda q:np.array([[q,0,-(L/2-.5)],[0,-q,-(H/2-.5)],[0,0,-1.]]);A=K(f)@Rc.T@Rs[n]@np.linalg.inv(K(fz));b=cv2.warpPerspective(bg,A,(L,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);v=cv2.GaussianBlur((w==0).astype('f4'),(0,0),.6)[...,None];v=np.where((w==0)[...,None],1.,0*v);o=o*(1-v)+b*v
        S+=o/N
    return S

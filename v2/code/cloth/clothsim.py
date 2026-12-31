"""clothsim.py - dyed lengths thrown over bamboo rails, solved as cloth (position-based, small steps): bunched where the hand left them, hanging front and back, moved by a gusty wind through pressure on every facet
sim(row, seed) -> rest grid info and positions [frame, vertex, 3] in the cloth's own frame (x along the rail, y across, z up from the rail)"""
import numpy as np,math,os,sys
from numba import njit,prange
@njit(fastmath=True)
def wind(x,y,z,t,p,g):
    """wind across the rail, m/s: slow gusts carrying smaller eddies down the yard"""
    a=g*(.55+.45*math.sin(.55*t+p[0])+.30*math.sin(1.37*t+p[1]+.5*x)+.22*math.sin(2.9*t+p[2]+1.3*x+1.1*z)+.14*math.sin(5.3*t+p[3]-2.1*x+2.6*z));b=g*(.25*math.sin(.8*t+p[4]+.9*z)+.18*math.sin(2.2*t+p[5]+1.7*x));return b,a,g*.10*math.sin(1.9*t+p[6]+1.5*x+z)
@njit(fastmath=True)
def solve(X,V,w,nu,nv,du,dv,p,g,frames,pre,sub,keep,rad,nf,rngk):
    n=nu*nv;h=1./(24*sub);P=np.empty_like(X);out=np.zeros((frames,n,3),np.float32);F=np.zeros((n,3));fr=0
    dd=math.sqrt(du*du+dv*dv)
    for f in range(pre+frames):
        for s in range(sub):
            t=(f+s/sub)/24.;F[:]=0
            # air pressure on facets
            for j in range(nv-1):
                for i in range(nu-1):
                    a=j*nu+i;b=a+1;c=a+nu;d=c+1
                    e1x=X[d,0]-X[a,0];e1y=X[d,1]-X[a,1];e1z=X[d,2]-X[a,2];e2x=X[b,0]-X[c,0];e2y=X[b,1]-X[c,1];e2z=X[b,2]-X[c,2]
                    nx=e1y*e2z-e1z*e2y;ny=e1z*e2x-e1x*e2z;nz=e1x*e2y-e1y*e2x
                    if (i+j)%7==0 or s==0: pass
                    wx,wy,wz=wind(X[a,0],X[a,1],X[a,2],t,p,g);rx=wx-V[a,0];ry=wy-V[a,1];rz=wz-V[a,2];l=math.sqrt(nx*nx+ny*ny+nz*nz)+1e-12;q=(rx*nx+ry*ny+rz*nz)/l;k=.5*1.0*1.15*abs(q)*q*.5*l/4/l
                    for m in(a,b,c,d): F[m,0]+=k*nx;F[m,1]+=k*ny;F[m,2]+=k*nz
            for i in range(n):
                if w[i]==0: P[i]=X[i];continue
                for k in range(3):
                    V[i,k]=(V[i,k]+h*F[i,k]*w[i])*(1-.35*h)
                V[i,2]-=9.81*h
                for k in range(3): P[i,k]=X[i,k]+h*V[i,k]
            for it in range(3):
                for kind in range(6):
                    if kind==0: di,dj,L,al=1,0,du,0.
                    elif kind==1: di,dj,L,al=0,1,dv,0.
                    elif kind==2: di,dj,L,al=1,1,dd,3e-7
                    elif kind==3: di,dj,L,al=-1,1,dd,3e-7
                    elif kind==4: di,dj,L,al=2,0,2*du,2.5e-4
                    else: di,dj,L,al=0,2,2*dv,2.5e-4
                    for j in range(nv-dj):
                        for i in range(max(0,-di),nu-max(0,di)):
                            a=j*nu+i;b=a+dj*nu+di;ws=w[a]+w[b]
                            if ws==0: continue
                            x=P[b,0]-P[a,0];y=P[b,1]-P[a,1];z=P[b,2]-P[a,2];l=math.sqrt(x*x+y*y+z*z)+1e-9;c=l-L
                            if kind>=4 and c>0: continue
                            q=c/(ws+al/(h*h))/l
                            P[a,0]+=w[a]*q*x;P[a,1]+=w[a]*q*y;P[a,2]+=w[a]*q*z;P[b,0]-=w[b]*q*x;P[b,1]-=w[b]*q*y;P[b,2]-=w[b]*q*z
            # keep front in front and back behind the rail; no passing through the bamboo
            for j in range(nv):
                sg=1. if j>nf else -1.
                for i in range(nu):
                    a=j*nu+i
                    if w[a]==0: continue
                    if P[a,2]>-.12:
                        r=math.sqrt(P[a,1]**2+(P[a,2]+rad)**2)
                        if r<rad and r>1e-6: P[a,1]*=rad/r;P[a,2]=(P[a,2]+rad)*rad/r-rad
                    if P[a,2]>-.35 and P[a,1]*sg<.004: P[a,1]=sg*.004
            for i in range(n):
                if w[i]==0: continue
                for k in range(3): V[i,k]=(P[i,k]-X[i,k])/h;X[i,k]=P[i,k]
            # inner friction of damp cotton: neighbours share speed
            for j in range(1,nv-1):
                for i in range(1,nu-1):
                    a=j*nu+i
                    if w[a]==0: continue
                    for k in range(3): V[a,k]+=.045*((V[a-1,k]+V[a+1,k]+V[a-nu,k]+V[a+nu,k])*.25-V[a,k])
        if f>=pre: out[f-pre]=X
    return out
def sim(w,hf,hb,seed,frames=130,pre=110,gust=1.5,cell=.026,full=None):
    """w: hung width, hf/hb: drop in front and behind"""
    r=np.random.default_rng(seed);W=w*(full or r.uniform(1.28,1.85));nu=int(W/cell)+1;L=hf+hb;nv=int(L/cell)+1;du,dv=W/(nu-1),L/(nv-1);nf=int(round(hb/dv));rad=.034
    # along the rail: cloth pushed together here, pulled flat there
    b=np.interp(np.linspace(0,1,nu),np.linspace(0,1,9),r.lognormal(0,.75,9));x=np.r_[0,np.cumsum(np.minimum(b[1:],b.max()))];x=x/x[-1]*w-w/2;gap=np.gradient(x)/du;lift=np.sqrt(np.clip(1-np.minimum(gap,1)**2,0,1))
    X=np.zeros((nu*nv,3));j,i=np.meshgrid(np.arange(nv),np.arange(nu),indexing='ij');s=(j-nf)*dv;zz=-np.maximum(np.abs(s)-.05,0);yy=np.sign(s)*np.minimum(np.abs(s),.045);ph=np.cumsum(np.abs(r.normal(2*np.pi/ (.19/du),.16,nu)));X[:,0]=x[i].ravel();fold=(np.sin(ph)*lift*.055)[i]*np.clip(np.abs(s)/.18,0,1);X[:,1]=(yy+fold+r.normal(0,.001,yy.shape)).ravel();X[:,2]=(zz+.0).ravel()
    m=np.full(nu*nv,.16*du*dv);m[(j==0).ravel()|(j==nv-1).ravel()]*=2.2;iw=1/m;iw[(j==nf).ravel()]=0;tap=(i==0)|(i==nu-1)
    o=solve(X,np.zeros_like(X),iw,nu,nv,du,dv,r.random(7)*6.28,gust,frames,pre,20,1,rad,nf,0);return dict(nu=nu,nv=nv,W=W,L=L,nf=nf,hb=hb),o
if __name__=='__main__':
    import time;t=time.time();i,o=sim(1.2,3.6,1.1,3,frames=8,pre=40);print(i,o.shape,round(time.time()-t,1),np.isfinite(o).all(),o[-1].min(0).round(2),o[-1].max(0).round(2));t=time.time();i,o=sim(1.2,3.6,1.1,3,frames=8,pre=40);print('again',round(time.time()-t,1))

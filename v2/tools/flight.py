"""flight.py shot f0 f1 [out shot] [VAR=value ..] - the last hand on the finished frames of the closing flight, all in one resampling:
 calm   every leaf takes the mean light of itself in the frames before and after, found again through its place in space: a crown drawn with few samples no longer glitters
 head   the bird's body is thrown about, its head is not: yaw, pitch and roll go back to where the bird meant to look (HD in ascent.py); of the buffeting a share KEEP stays
 open   the shutter stands open for SH of a frame, as on film: every point is smeared along its own way through the picture
Reads film/<shot>/plain (or the frame itself), pos, raw/space.json. The untouched frame is kept in film/<shot>/plain."""
import sys,os,json,math,shutil,re,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from numba import njit,prange
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d as gf
from devel import load,pick
import dapple,camera
from steady import save
F_=dapple.F_;V_=dict(a.split('=') for a in sys.argv if '=' in a);E_=lambda k,d:float(V_.get(k,d))
OFF=dict(flya=-312,fly=0,rise=0);RNG=dict(flya=(0,311),fly=(0,204),rise=(205,887))
def path():
    """one flight in one time: place of the eye, the way it was drawn, and the way the head is meant to be held"""
    T,C,R=[],[],[]
    for s in('flya','fly','rise'):
        J=json.load(open(F_+s+'/raw/space.json'))
        for f in range(RNG[s][0],RNG[s][1]+1): T.append(f+OFF[s]);C.append(J[str(f)]['loc']);R.append(J[str(f)]['rot'])
    T=np.array(T);C=np.array(C);R=np.array(R);f=-R[:,:,2];yaw=np.unwrap(np.arctan2(f[:,1],f[:,0]));pit=np.arcsin(f[:,2]);rgt=np.cross(f,[0,0,1.]);rgt/=np.linalg.norm(rgt,axis=1)[:,None];up=np.cross(rgt,f);rol=np.arctan2((R[:,:,0]*up).sum(1),(R[:,:,0]*rgt).sum(1))
    s=open('/home/user/bird-world/v2/code/fin/ascent.py').read();a=s.index('HD=np.array(')+len('HD=np.array(');HD=np.array(eval(s[a:s.index(',float)',a)]),float);hp=PchipInterpolator(HD[:,0],HD[:,1:],axis=0);h=hp(np.clip(T/24./.93,-14.2,37.));y0=dapple.AX+math.pi-np.radians(h[:,0]);y0+=2*np.pi*np.round((yaw-y0).mean()/(2*np.pi));p0=np.radians(h[:,1])
    k=E_('KEEP',.15);ry,rp=yaw-y0,pit-p0;slow=lambda q:gf(q,E_('SG',9.));y=y0+slow(ry)+k*(ry-slow(ry));p=p0+slow(rp)+k*(rp-slow(rp));sr=gf(rol,E_('SR',12.));r=sr+k*(rol-sr);am=np.interp(T,*zip(*[[-400,.26],[204,.28],[300,.26],[888,.16]]));w=np.array([camera.sway(t/24.,a_) for t,a_ in zip(T,am)]);fpx=24/36.
    y-=np.arctan(w[:,0]/fpx);p+=np.arctan(w[:,1]*9/16/fpx);r+=np.radians(w[:,2])
    lim=E_('ROOM',.021);dy=np.clip(y-yaw,-lim/fpx,lim/fpx);dp=np.clip(p-pit,-lim*.95*9/16/fpx,lim*.95*9/16/fpx);return dict(T=T,C=C,R=R,y=yaw+gf(dy,1.),p=pit+gf(dp,1.),r=r,raw=(yaw,pit,rol))
def turn(y,p,r):
    f=np.array([math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]);a=np.cross(f,[0,0,1.]);a/=np.linalg.norm(a);u=np.cross(a,f);x=a*math.cos(r)+u*math.sin(r);z=-f;return np.stack([x,np.cross(z,x),z],1)
@njit(parallel=True,fastmath=True,cache=True)
def again(Z,R,f,dc,Rk,Ck,Zk,m,S,W,wk):
    """add picture k where it shows the same leaf as this one"""
    H,L=Z.shape
    for y in prange(H):
        for x in range(L):
            if m[y,x]<=0: continue
            z=Z[y,x];a=(x+.5-L/2)/f*z;b=-(y+.5-H/2)/f*z;p0=R[0,0]*a+R[0,1]*b-R[0,2]*z+dc[0];p1=R[1,0]*a+R[1,1]*b-R[1,2]*z+dc[1];p2=R[2,0]*a+R[2,1]*b-R[2,2]*z+dc[2]
            q2=-(Rk[0,2]*p0+Rk[1,2]*p1+Rk[2,2]*p2)
            if q2<.2: continue
            fx=L/2+f*(Rk[0,0]*p0+Rk[1,0]*p1+Rk[2,0]*p2)/q2-.5;fy=H/2-f*(Rk[0,1]*p0+Rk[1,1]*p1+Rk[2,1]*p2)/q2-.5;ix=int(math.floor(fx));iy=int(math.floor(fy))
            if ix<1 or iy<1 or ix>=L-2 or iy>=H-2: continue
            u,v=fx-ix,fy-iy;tol=.10+.012*q2;n=0.;c0=c1=c2=0.
            for j in range(2):
                for i in range(2):
                    if abs(Zk[iy+j,ix+i]-q2)>tol: continue
                    w=(u if i else 1-u)*(v if j else 1-v);n+=w;c0+=w*Ck[iy+j,ix+i,0];c1+=w*Ck[iy+j,ix+i,1];c2+=w*Ck[iy+j,ix+i,2]
            if n<.4: continue
            w=wk*n;S[y,x,0]+=w*c0/n;S[y,x,1]+=w*c1/n;S[y,x,2]+=w*c2/n;W[y,x]+=w
@njit(fastmath=True)
def cub(t): return -.5*t+t*t-.5*t**3,1-2.5*t*t+1.5*t**3,.5*t+2*t*t-1.5*t**3,-.5*t*t+.5*t**3
@njit(parallel=True,fastmath=True,cache=True)
def open_(X,Z,Zn,R,f,N,dC,Rs,fo):
    """N moments of the open shutter: for every pixel of the new picture, which point of the drawn frame stands there just then (fixed point, from the nearest surface around, then from the far one)"""
    H,L=Z.shape;O=np.zeros((H,L,3),np.float32)
    for y in prange(H):
        for x in range(L):
            for s in range(N):
                a=(x+.5-L/2)/fo;b=-(y+.5-H/2)/fo;A=Rs[s];d0=A[0,0]*a+A[0,1]*b-A[0,2];d1=A[1,0]*a+A[1,1]*b-A[1,2];d2=A[2,0]*a+A[2,1]*b-A[2,2];c=dC[s];bx=x*1.;by=y*1.;be=1e9
                w=-(R[0,2]*d0+R[1,2]*d1+R[2,2]*d2);gx=min(max(L/2+f*(R[0,0]*d0+R[1,0]*d1+R[2,0]*d2)/w-.5,0),L-1.01);gy=min(max(H/2-f*(R[0,1]*d0+R[1,1]*d1+R[2,1]*d2)/w-.5,0),H-1.01)
                for start in range(2):
                    r=Zn[int(gy+.5),int(gx+.5)] if start==0 else Z[int(gy+.5),int(gx+.5)];ux=gx;uy=gy;e=1e9
                    for it in range(4):
                        p0,p1,p2=d0*r+c[0],d1*r+c[1],d2*r+c[2];q2=-(R[0,2]*p0+R[1,2]*p1+R[2,2]*p2)
                        if q2<.05: e=1e9;break
                        ux=min(max(L/2+f*(R[0,0]*p0+R[1,0]*p1+R[2,0]*p2)/q2-.5,0),L-1.01);uy=min(max(H/2-f*(R[0,1]*p0+R[1,1]*p1+R[2,1]*p2)/q2-.5,0),H-1.01);zz=Z[int(uy+.5),int(ux+.5)];e=abs(zz-q2)/(q2+zz);r=r+(zz-q2)
                        if r<.05: r=.05
                    if e<be-.02: be=e;bx=ux;by=uy
                    if be<.01: break
                ix=int(bx);iy=int(by);ix=min(max(ix,1),L-3);iy=min(max(iy,1),H-3);wx=cub(min(max(bx-ix,0.),1.));wy=cub(min(max(by-iy,0.),1.))
                for k in range(3):
                    q=0.;lo=1e9;hi=-1e9
                    for j in range(4):
                        h=0.
                        for i in range(4):
                            v=X[iy+j-1,ix+i-1,k];h+=wx[i]*v
                            if 0<i<3 and 0<j<3: lo=min(lo,v);hi=max(hi,v)
                        q+=wy[j]*h
                    O[y,x,k]+=min(max(q,lo*.85),hi*1.15)/N
    return O
class Film:
    def __init__(s,shot): s.sh=shot;s.d=F_+shot;s.P=path();s.C={};s.FL=dapple.Floor()
    def get(s,t):
        if t not in s.C:
            p=f'{s.d}/plain/{t:04d}.exr';p=p if os.path.exists(p) else f'{s.d}/{t:04d}.exr';q=f'{s.d}/pos/{t:04d}.npz'
            if not(os.path.exists(p) and os.path.exists(q)): s.C[t]=None;return None
            x=np.nan_to_num(np.ascontiguousarray(pick(load(p),'Combined','RGB')[...,:3])).astype('f4');V=np.load(q)['q'].astype('f4');i=t+OFF[s.sh]-s.P['T'][0];R=s.P['R'][i];c=s.P['C'][i]
            if E_('DAP',1): x,_=dapple.one(x,V,c,c,c,None,s.FL)                               # its own shutter closed: the one shutter for everything comes last
            Z=-(V@R[:,2].astype('f4'));sky=(V==0).all(2);S=(V+c.astype('f4'))@np.r_[dapple.EX,0].astype('f4');h=V[...,2]+float(c[2])-np.interp(S,*dapple.ground());Z=np.where(sky,3e4,np.maximum(Z,.06)).astype('f4');m=(~sky&((h>2.3)|(Z>70))&(Z<E_('FAR',260.))).astype('f4');s.C[t]=(np.sqrt(np.clip(x,0,200)).astype('f4'),Z,m,np.ascontiguousarray(R).astype('f8'),c)
        return s.C[t]
    def calm(s,t,r=4):
        X,Z,m,R,c=s.get(t);H,L=Z.shape;f=L*24/36.;S=X*1.;W=np.ones_like(Z)
        for k in range(t-r,t+r+1):
            g=s.get(k) if k!=t else None
            if g is not None: again(Z,R,f,c-g[4],g[3],g[0],g[1],m,S,W,math.exp(-.5*((k-t)/(.62*r))**2))
        M=S/W[...,None];w=(cv2.GaussianBlur(m,(0,0),1.)*(np.clip((cv2.erode(Z,np.ones((5,5)))-1.5)/3,0,1) if E_('FW',0) else 1.))[...,None]*np.clip((W-1)/1.2,0,1)[...,None];return X*(1-w)+M*w
    def one(s,t):
        g=s.get(t)
        if g is None: return None
        X,Z,m,R,c=g;P=s.P;H,L=Z.shape;f=L*24/36.;i=t+OFF[s.sh]-P['T'][0];N=int(E_('N',9));sh=E_('SH',.32);X=s.calm(t) if E_('CALM',1) else X;X=X*X;u=(np.arange(N)+.5)/N-.5;tt=np.clip(i+u*sh,0,len(P['T'])-1);j=np.arange(max(i-3,0),min(i+4,len(P['T'])));L_=lambda q:np.interp(tt,j,q[j])
        dC=np.stack([L_(P['C'][:,a]) for a in range(3)],1)-c;Rs=np.stack([turn(*q) for q in zip(L_(P['y']),L_(P['p']),L_(P['r']))]);Zn=cv2.erode(Z,np.ones((9,9)))
        if E_('FW',0): from throw import shutter;return shutter(X.astype('f4'),Z,R,f,dC,Rs,f*E_('ZOOM',1.046))
        return open_(X.astype('f4'),Z,Zn,R,f,N,np.ascontiguousarray(dC),np.ascontiguousarray(Rs),f*E_('ZOOM',1.046))
if __name__=='__main__':
    q=[a for a in sys.argv[1:] if '=' not in a];sh,a,b=q[0],int(q[1]),int(q[2]);out=q[3] if len(q)>3 else sh;F=Film(sh);os.makedirs(F_+out,exist_ok=True);os.makedirs(F.d+'/plain',exist_ok=True);import time
    for t in range(a,b+1):
        for k in [k for k in F.C if k<t-4]: del F.C[k]
        t0=time.time();o=F.one(t)
        if o is None: print('no positions',t,flush=True);continue
        if out==sh and not os.path.exists(f'{F.d}/plain/{t:04d}.exr'): shutil.copy2(f'{F.d}/{t:04d}.exr',f'{F.d}/plain/{t:04d}.exr')
        save(f'{F_}{out}/{t:04d}.exr',o);print('flight',t,round(time.time()-t0,1),flush=True)

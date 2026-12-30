"""steady.py shot f0 f1 [r] - small sun flecks in the shade of trees come out a little different in every frame: played back they blink.
On plain ground and walls (they stand still, and so does the sun) the finished frames within r of this one are laid over it where they belong in space, and the light takes their mean;
the grain, the leaves on the road and everything that is not plain stays as drawn. Needs film/<shot>/pos (tools/finish.py) and raw/space.json. Originals go to film/<shot>/unsteady."""
import sys,os,json,math,shutil,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from numba import njit,prange
import OpenEXR
from devel import load,pick
from gather import flat
F_='/home/user/bird-world/v2/film/'
@njit(parallel=True,fastmath=True,cache=True)
def lay(V,m,dc,Rk,f,Ck,Vk,mk,O,ok):
    """picture k as frame t would see it, on plain ground only"""
    H,L=V.shape[:2]
    for y in prange(H):
        for x in range(L):
            ok[y,x]=0.
            if m[y,x]<=0: continue
            p0,p1,p2=V[y,x,0]+dc[0],V[y,x,1]+dc[1],V[y,x,2]+dc[2];q0=Rk[0,0]*p0+Rk[1,0]*p1+Rk[2,0]*p2;q1=Rk[0,1]*p0+Rk[1,1]*p1+Rk[2,1]*p2;q2=Rk[0,2]*p0+Rk[1,2]*p1+Rk[2,2]*p2
            if q2>-.05: continue
            fx=L/2-f*q0/q2-.5;fy=H/2+f*q1/q2-.5;ix=int(math.floor(fx));iy=int(math.floor(fy))
            if ix<1 or iy<1 or ix>=L-2 or iy>=H-2: continue
            a,b=fx-ix,fy-iy;d2=q0*q0+q1*q1+q2*q2;tol=.12+.03*math.sqrt(d2);n=0.;c0=c1=c2=0.
            for j in range(2):
                for i in range(2):
                    e0,e1,e2=Vk[iy+j,ix+i,0]-p0,Vk[iy+j,ix+i,1]-p1,Vk[iy+j,ix+i,2]-p2
                    if e0*e0+e1*e1+e2*e2>tol*tol or mk[iy+j,ix+i]<=.5: continue
                    w=(a if i else 1-a)*(b if j else 1-b);n+=w;c0+=w*Ck[iy+j,ix+i,0];c1+=w*Ck[iy+j,ix+i,1];c2+=w*Ck[iy+j,ix+i,2]
            if n<.45: continue
            O[y,x,0]=c0/n;O[y,x,1]=c1/n;O[y,x,2]=c2/n;d=math.sqrt(p0*p0+p1*p1+p2*p2);de=math.sqrt((p0-dc[0])**2+(p1-dc[1])**2+(p2-dc[2])**2);ok[y,x]=min(2.,(de/d)**1.5)             # who stands nearer sees it better
class Reel:
    def __init__(s,shot): s.d=F_+shot;s.J=json.load(open(s.d+'/raw/space.json'));s.C={}
    def get(s,t):
        if t not in s.C:
            p=f'{s.d}/unsteady/{t:04d}.exr';p=p if os.path.exists(p) else f'{s.d}/{t:04d}.exr';q=f'{s.d}/pos/{t:04d}.npz'
            if not(os.path.exists(p) and os.path.exists(q) and str(t) in s.J): s.C[t]=None
            else:
                x=np.ascontiguousarray(pick(load(p),'Combined','RGB')[...,:3]).astype('f4');V=np.load(q)['q'].astype('f4');X=V+np.where((V==0).all(2)[...,None],0,1000.).astype('f4');m=flat(X);U=cv2.GaussianBlur(np.stack([cv2.medianBlur(V[...,i],5) for i in range(3)],-1),(0,0),1.5);e=np.linalg.norm(U-V,axis=2)<.25+.03*np.linalg.norm(V,axis=2);V=np.where(((m>0)&e)[...,None],U,V);s.C[t]=(x,V,m)      # eight moments of the open shutter lie in one position: take their middle
        return s.C[t]
    def one(s,t,r=8,sig=2.2,lim=.55):
        x,V,m=s.get(t);H,L=m.shape;f=L*s.J['lens']/36.;ct=np.array(s.J[str(t)]['loc'],'f8');tone=lambda c:np.log(np.maximum(c@np.array([.25,.65,.1],'f4'),0)+.01);bx=lambda q:cv2.blur(q,(41,41));l0=tone(x);S=np.zeros_like(x);W=np.zeros((H,L),'f4')
        for k in range(t-r,t+r+1):
            g=s.get(k)
            if g is None: continue
            Ck,Vk,mk=g;O=np.zeros_like(x);ok=np.zeros((H,L),'f4');ck=np.array(s.J[str(k)]['loc'],'f8');lay(V,m,(ct-ck).astype('f4'),np.array(s.J[str(k)]['rot'],'f4'),f,Ck,Vk,mk,O,ok)
            o=(ok>0).astype('f4');n=bx(o)+1e-4;df=np.abs(bx((tone(O)-l0)*o)/n);w=ok*np.exp(-.5*((k-t)/(.55*r))**2)*np.exp(-(df/.16)**2);S+=O*w[...,None];W+=w                       # a shadow that walks by is large and is left alone; a fleck is small
        M=np.where(W[...,None]>1e-6,S/np.maximum(W,1e-6)[...,None],x);w=(m*np.clip(W/1.5,0,1))[...,None];g=lambda q:cv2.GaussianBlur(q,(0,0),sig);k=np.clip(m,0,1)[...,None];n=g(np.repeat(k,3,2))+1e-4
        a,b=g(M*k)/n,g(x*k)/n;o=x*np.clip((a+.003)/(b+.003),.2,4.);h=np.abs(np.log((a.mean(2)+.004)/(b.mean(2)+.004)));h=np.clip((cv2.GaussianBlur(cv2.dilate(h.astype('f4'),np.ones((9,9))),(0,0),2.5)-.10)/.18,0,1)[...,None];o=o*(1-h)+M*h;return x*(1-w)+o*w,w[...,0]      # where a fleck came or went its rim goes too
def save(p,o): OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{'ViewLayer.Combined':np.ascontiguousarray(np.clip(np.nan_to_num(o),0,6e4).astype('f2'))}).write(p+'.tmp');os.replace(p+'.tmp',p)
if __name__=='__main__':
    sh,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);r=int(sys.argv[4]) if len(sys.argv)>4 else 8;R=Reel(sh);u=R.d+'/unsteady';os.makedirs(u,exist_ok=True)
    for t in range(a,b+1):
        for k in list(R.C):
            if k<t-r: del R.C[k]
        if R.get(t) is None: print('nothing for',t,flush=True);continue
        o,w=R.one(t,r);p=f'{R.d}/{t:04d}.exr'
        if not os.path.exists(f'{u}/{t:04d}.exr'): shutil.copy2(p,f'{u}/{t:04d}.exr')
        save(p,o);print('steady',t,'share of the picture',round(float((w>.5).mean()),2),flush=True)

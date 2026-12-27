"""kit.py - what every part of the making-of shares: easing, type, captions, glow, the DEM and a small heightfield ray caster"""
import numpy as np,cv2,math,os
from numba import njit,prange
open('/proc/self/oom_score_adj','w').write('1000')                                            # if memory runs short this gives way, not the render
from PIL import Image,ImageDraw,ImageFont
M=os.path.dirname(os.path.abspath(__file__))+'/';R=M+'../';W,H,FPS=1920,1080,24
GX,GY,GZ=615949.53,2842661.75,2029.7;X0,Y1=600000-GX,2872000-GY;AX=math.radians(22);EX=np.array([math.cos(AX),math.sin(AX)]);EN=np.array([-math.sin(AX),math.cos(AX)])
INK=np.array([.0045,.0055,.0075],'f4');GOLD=np.array([1.,.70,.30],'f4');BONE=(238,232,220)
def cl(x,a=0.,b=1.): return np.minimum(np.maximum(x,a),b)
def ease(t,a,b): x=cl((t-a)/(b-a));return x*x*(3-2*x)
def out(t,a,b): return 1-(1-cl((t-a)/(b-a)))**3
_F={}
def font(kind,size):
    k=(kind,size)
    if k not in _F: _F[k]=ImageFont.truetype(M+'font/'+dict(serif='NotoSerifCJKsc-SemiBold.otf',text='NotoSerifCJKsc-Regular.otf',sans='NotoSansCJKsc-Light.otf')[kind],size)
    return _F[k]
_T={}
def text(s,kind,size,track=0.):
    """coverage of a line of type, letter-spaced"""
    k=(s,kind,size,track)
    if k in _T: return _T[k]
    f=font(kind,size);w=int(sum(f.getlength(c)+track*size for c in s))+size;im=Image.new('L',(max(w,8),int(size*1.6)),0);d=ImageDraw.Draw(im);x=2.
    for c in s: d.text((x,size*.12),c,font=f,fill=255);x+=f.getlength(c)+track*size
    a=np.asarray(im,'f4')/255;_T[k]=a
    if len(_T)>400: _T.pop(next(iter(_T)))
    return a
def put(img,a,x,y,col=BONE,al=1.):
    """type over a picture (display values 0-1)"""
    x,y=int(round(x)),int(round(y));h,w=a.shape;x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,img.shape[1]),min(y+h,img.shape[0])
    if x1<=x0 or y1<=y0 or al<=0: return img
    m=a[y0-y:y1-y,x0-x:x1-x,None]*al;img[y0:y1,x0:x1]=img[y0:y1,x0:x1]*(1-m)+np.array(col,'f4')/255*m;return img
def rise(img,s,kind,size,x,y,t,t0,t1=1e9,track=.04,col=BONE,al=1.,step=.035):
    """letters come up one after the other, and go together"""
    f=font(kind,size);xx=x;o=1-ease(t,t1-.35,t1)
    for i,c in enumerate(s):
        k=out(t,t0+i*step,t0+i*step+.55)
        if k>0: put(img,text(c,kind,size),xx,y+(1-k)*size*.55,col,al*k*o)
        xx+=f.getlength(c)+track*size
    return xx
def caption(img,no,title,lines,t,dur,credit=None):
    """number, title and explanation at the lower left; the source of the data at the lower right"""
    t1=dur-.15;x,y=96,H-236;k=out(t,.15,.9)*(1-ease(t,t1-.35,t1));g=cv2.resize(np.linspace(0,1,64,dtype='f4')[:,None]**1.3,(1,420))[:,:,None]*.80*k;img[H-420:]*=1-g
    put(img,text(no,'sans',30,.12),x,y,(236,184,104),k);w=int(150*out(t,.2,1.2));img[y+26:y+27,x+62:x+62+w]=img[y+26:y+27,x+62:x+62+w]*(1-.8*k)+np.array((236,184,104),'f4')/255*.8*k
    rise(img,title,'serif',58,x-3,y+44,t,.25,t1,.06)
    for i,(s,a,b) in enumerate(lines): rise(img,s,'sans',29,x,y+138,t,a,min(b,t1),.03,(222,218,208),.95,.012)
    if credit: put(img,text(credit,'sans',19,.02),W-96-text(credit,'sans',19,.02).shape[1],H-70,(200,196,188),.62*ease(t,.6,1.4)*(1-ease(t,t1-.35,t1)))
    return img
def glow(L,k=(.55,.35,.22),s=(2.2,9.,34.)):
    """light that spills from bright lines"""
    o=L.copy();q=cv2.resize(L,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    for a,b in zip(k,s): o+=a*cv2.resize(cv2.GaussianBlur(q,(0,0),b/2),(L.shape[1],L.shape[0]))
    return o
def tone(x): return 1-np.exp(-np.maximum(x,0))
def grain(img,f,k=.010): r=np.random.default_rng(f);return img+k*cv2.resize(r.normal(0,1,(H//2,W//2)).astype('f4'),(W,H))[...,None]*(.35+img.mean(-1,keepdims=True))
def save(d,f,img): os.makedirs(M+'out/'+d,exist_ok=True);cv2.imwrite(M+f'out/{d}/{f:04d}.jpg',(np.clip(grain(img,f),0,1)*255+.5).astype('u1')[...,::-1],[1,96])
class Cam:
    def __init__(s,loc,to,lens,roll=0.):
        s.o=np.array(loc,float);f=np.array(to,float)-s.o;f/=np.linalg.norm(f);r=np.cross(f,[0,0,1.]);r/=np.linalg.norm(r)+1e-9;u=np.cross(r,f);c,q=math.cos(roll),math.sin(roll);s.f,s.r,s.u=f,r*c+u*q,u*c-r*q;s.k=lens/36.*W
    def __call__(s,P):
        d=np.asarray(P,float)-s.o;z=d@s.f;zz=np.maximum(z,1e-3);return W/2+d@s.r/zz*s.k,H/2-d@s.u/zz*s.k,z
@njit(parallel=True)
def near(a,u,v,bad):
    """the pixel of a map under each point"""
    o=np.empty(len(u),np.float32);h,w=a.shape
    for q in prange(len(u)): i=int(u[q]);j=int(v[q]);o[q]=a[j,i] if 0<=i<w and 0<=j<h and u[q]>=0 and v[q]>=0 else bad
    return o
def dem(): return np.load(R+'geo/dem20.npy').astype('f4')-GZ
@njit(parallel=True,fastmath=True)
def _bil(a,x,y,res):
    o=np.empty(len(x),np.float32);h,w=a.shape
    for q in prange(len(x)):
        u=min(max((x[q]-X0)/res-.5,0.),w-1.001);v=min(max((Y1-y[q])/res-.5,0.),h-1.001);i=int(u);j=int(v);f=u-i;g=v-j;o[q]=(a[j,i]*(1-f)+a[j,i+1]*f)*(1-g)+(a[j+1,i]*(1-f)+a[j+1,i+1]*f)*g
    return o
def bil(a,x,y,res=20.):
    """one layer of the survey read at any places"""
    return _bil(np.asarray(a),np.asarray(x,'f8').ravel(),np.asarray(y,'f8').ravel(),res)
@njit(inline='always',fastmath=True)
def hgt(Z,x,y,k):
    u=(x-X0)/20.-.5;v=(Y1-y)/20.-.5;h,w=Z.shape
    if u<1 or v<1 or u>w-3 or v>h-3: return -1e9
    i=int(u);j=int(v);a=u-i;b=v-j;return k*((Z[j,i]*(1-a)+Z[j,i+1]*a)*(1-b)+(Z[j+1,i]*(1-a)+Z[j+1,i+1]*a)*b)
@njit(parallel=True,fastmath=True)
def cast(Z,k,o,f,r,u,foc,w,h,sun,zmax,far):
    """position and sunlight for every pixel of the relief Z*k; w,h may be a fraction of the picture"""
    O=np.zeros((h,w,5),np.float32)
    for j in prange(h):
        t0=0.
        for i in range(w):
            a=(i+.5-w/2)/foc;b=-(j+.5-h/2)/foc;dx=f[0]+a*r[0]+b*u[0];dy=f[1]+a*r[1]+b*u[1];dz=f[2]+a*r[2]+b*u[2];n=math.sqrt(dx*dx+dy*dy+dz*dz);dx/=n;dy/=n;dz/=n;t=5.;hit=False
            if o[2]>zmax*k and dz<0: t=max(t,(zmax*k-o[2])/dz)
            p=t
            for _ in range(420):
                z=o[2]+dz*t;g=hgt(Z,o[0]+dx*t,o[1]+dy*t,k)
                if g>-1e8 and z<g: hit=True;break
                p=t;t+=max(1.5+t*.0011,(z-g)*.42 if g>-1e8 else 60.+t*.02)
                if t>far or (dz>0 and z>zmax*k+5): break
            if not hit: O[j,i,3]=-1.;continue
            for _ in range(9):
                m=.5*(p+t)
                if o[2]+dz*m<hgt(Z,o[0]+dx*m,o[1]+dy*m,k): t=m
                else: p=m
            x=o[0]+dx*t;y=o[1]+dy*t;z=o[2]+dz*t;O[j,i,0]=x;O[j,i,1]=y;O[j,i,2]=z;O[j,i,3]=t;s=1.;q=12.
            for _ in range(60):
                zz=z+sun[2]*q;g=hgt(Z,x+sun[0]*q,y+sun[1]*q,k)
                if g<-1e8 or zz>zmax*k: break
                s=min(s,max(0.,.5+(zz-g)/(q*.030)))
                if s<=0: break
                q*=1.12;q+=6.
            O[j,i,4]=s
    return O

"""fog.py - morning fog over the Dali basin, marched as a volume on the CPU: a drifting density field with a billowed top, thinned over the old town,
lit by the low sun through its own mass (deep shadow grid, several orders of scattering), composited with the render through its position pass.
apply(lin, P, meta, frame, **look) -> scene-linear picture"""
import numpy as np,cv2,json,os,math
from numba import njit,prange
R='/home/user/bird-world/v2/'
def field3(n=128,seed=3,slope=3.4):
    """tileable gaussian field with a turbulence-like spectrum"""
    r=np.random.default_rng(seed);k=np.fft.fftfreq(n)*n;kx,ky,kz=np.meshgrid(k,k,k,indexing='ij');q=np.sqrt(kx**2+ky**2+kz**2);q[0,0,0]=1;a=q**(-slope/2-.0);a[0,0,0]=0;a*=(q<n*.42);f=np.fft.ifftn(np.fft.fftn(r.standard_normal((n,n,n)))*a).real;return (f/f.std()).astype('f4')
def field2(n,seed,slope,lo=1):
    r=np.random.default_rng(seed);k=np.fft.fftfreq(n)*n;kx,ky=np.meshgrid(k,k,indexing='ij');q=np.hypot(kx,ky);q[0,0]=1;a=q**(-slope/2);a[q<lo]=0;f=np.fft.ifft2(np.fft.fft2(r.standard_normal((n,n)))*a).real;return (f/f.std()).astype('f4')
@njit(fastmath=True,inline='always')
def s3(T,x,y,z):
    n=T.shape[0];m=n-1;x*=n;y*=n;z*=n;i=math.floor(x);j=math.floor(y);k=math.floor(z);u=x-i;v=y-j;w=z-k;i=int(i)&m;j=int(j)&m;k=int(k)&m;a=(i+1)&m;b=(j+1)&m;c=(k+1)&m
    return ((T[i,j,k]*(1-u)+T[a,j,k]*u)*(1-v)+(T[i,b,k]*(1-u)+T[a,b,k]*u)*v)*(1-w)+((T[i,j,c]*(1-u)+T[a,j,c]*u)*(1-v)+(T[i,b,c]*(1-u)+T[a,b,c]*u)*v)*w
@njit(fastmath=True,inline='always')
def s2(T,x,y):
    n=T.shape[0];x=min(max(x*n,0.),n-1.001);y=min(max(y*n,0.),n-1.001);i=int(x);j=int(y);u=x-i;v=y-j;return (T[i,j]*(1-u)+T[i+1,j]*u)*(1-v)+(T[i,j+1]*(1-u)+T[i+1,j+1]*u)*v
@njit(fastmath=True,inline='always')
def dens(T,H,x,y,z,t,near,p):
    """extinction per metre. p: x0,y0,size of the top map; sigma, billow, soft, wind x,y"""
    top=s2(H,(x-p[0])/p[2],(y-p[1])/p[2]);
    if z>top+2.6*p[4]: return 0.
    wx=x-p[6]*t;wy=y-p[7]*t
    e=.62*s3(T,wx/2900.,wy/2900.,z/1150.+.0004*t);
    if z>top+(e+1.3)*p[4]: return 0.
    e+=.34*s3(T,(wx*.8+wy*.6)/910.+.31,(wy*.8-wx*.6)/910.+.17,z/430.+.0012*t)
    if near: e+=.17*s3(T,(wx*.6-wy*.8)/260.+.7,(wy*.6+wx*.8)/260.+.2,z/130.+.004*t)
    h=(top+p[4]*e-z)/p[5]
    if h<=0: return 0.
    h=min(h,1.);return p[3]*h*h*(3-2*h)*(1.+.35*max(-1.,min(1.5,e)))
@njit(parallel=True,fastmath=True)
def shadow(T,H,t,p,g,n,sx,sy,sz,steps=26):
    """optical depth toward the sun, on a coarse grid g: x0,y0,z0,dx,dz"""
    S=np.zeros(n,np.float32)
    for i in prange(n[0]):
        for j in range(n[1]):
            for k in range(n[2]):
                x=g[0]+i*g[3];y=g[1]+j*g[3];z=g[2]+k*g[4];a=0.;L=25.;l=0.
                for q in range(steps):
                    m=l+L*.5;zz=z+sz*m
                    if zz>g[5]: break
                    a+=dens(T,H,x+sx*m,y+sy*m,zz,t,False,p)*L;l+=L;L*=1.16
                    if a>14.: break
                S[i,j,k]=a
    return S
@njit(fastmath=True,inline='always')
def sg(S,g,x,y,z):
    a=min(max((x-g[0])/g[3],0.),S.shape[0]-1.001);b=min(max((y-g[1])/g[3],0.),S.shape[1]-1.001);c=min(max((z-g[2])/g[4],0.),S.shape[2]-1.001);i=int(a);j=int(b);k=int(c);u=a-i;v=b-j;w=c-k
    return ((S[i,j,k]*(1-u)+S[i+1,j,k]*u)*(1-v)+(S[i,j+1,k]*(1-u)+S[i+1,j+1,k]*u)*v)*(1-w)+((S[i,j,k+1]*(1-u)+S[i+1,j,k+1]*u)*(1-v)+(S[i,j+1,k+1]*(1-u)+S[i+1,j+1,k+1]*u)*v)*w
@njit(fastmath=True,inline='always')
def hg(m,g): return .0795775*(1-g*g)/(1+g*g-2*g*m)**1.5
@njit(fastmath=True,inline='always')
def sun_in(tau,mu):
    a=0.;b=1.;c=1.
    for i in range(5): a+=b*math.exp(-tau*c)*hg(mu,.80*c**.55);b*=.72;c*=.42
    return a
@njit(parallel=True,fastmath=True)
def march(D,far,cam,T,H,S,g,t,p,sun,E,A0,A1,air,vis,blob,jit,ztop,N):
    """returns fog light and transmittance; D unit view rays, far distance to the surface"""
    h,w=far.shape;O=np.zeros((h,w,4),np.float32)
    for y in prange(h):
        for x in range(w):
            dx,dy,dz=D[y,x,0],D[y,x,1],D[y,x,2];f=far[y,x];mu=dx*sun[0]+dy*sun[1]+dz*sun[2];tr=1.;c0=c1=c2=0.;j=jit[y&63,x&63]
            # the cloud the bird starts in, and rags of it that go by
            m=min(f,170.);n=96;a0=.35;r=(m/a0)**(1./n);l=a0
            for q in range(n):
                l2=l*r;s=l+(l2-l)*j;px=cam[0]+dx*s;py=cam[1]+dy*s;pz=cam[2]+dz*s;d=0.
                for b in range(blob.shape[0]):
                    ux=px-blob[b,0]-p[6]*0-blob[b,5]*t;uy=py-blob[b,1]-blob[b,6]*t;uz=pz-blob[b,2]-blob[b,7]*t;v=1-math.sqrt(ux*ux+uy*uy+uz*uz*1.5)/blob[b,3]
                    if v>-.7:
                        e=.60*s3(T,ux/95.+b*.37,uy/95.+.1,uz/70.)+.30*s3(T,ux/31.+.3,uy/31.+b*.21,uz/24.+.02*t)+.12*s3(T,ux/11.,uy/11.+.6,uz/9.+.05*t);v=(v+.42*e)*1.7
                        if v>0:
                            v=min(v,1.);k=blob[b,4]
                            if k<0: k=-k*math.exp(-(s/52.)**2)                                  # a cloud that is only just forming: not to be seen from far
                            d+=k*v*v*(3-2*v)
                if d>0:
                    a=1-math.exp(-d*(l2-l));k=tr*a;so=sun_in(1.1,mu);c0+=k*(E[0]*so+A1[0]*.95);c1+=k*(E[1]*so+A1[1]*.95);c2+=k*(E[2]*so+A1[2]*.95);tr*=1-a
                l=l2
                if tr<.004: break
            # the basin
            t0=0.
            if cam[2]>ztop: t0=(cam[2]-ztop)/(-dz) if dz<-1e-5 else 1e9
            t1=min(f,34000.)
            if t0<t1 and tr>.004:
                t0=max(t0,20.);r=(t1/t0)**(1./N);l=t0;lin=(t1-t0)/N
                for q in range(N):
                    l2=l+.65*lin+.35*l*(r-1.);l2=min(l2,t1) if q<N-1 else t1;ds=l2-l
                    if ds<=0: break
                    s=l+ds*j;px=cam[0]+dx*s;py=cam[1]+dy*s;pz=cam[2]+dz*s;d=dens(T,H,px,py,pz,t,s<9000.,p)
                    if d>0:
                        a=1-math.exp(-d*ds);k=tr*a;so=sun_in(sg(S,g,px,py,pz),mu);top=s2(H,(px-p[0])/p[2],(py-p[1])/p[2]);am=.30+.70*math.exp(-max(0.,top-pz)/75.);ta=math.exp(-3.*s/vis);ab=math.exp(-3.8*s/vis)
                        c0+=k*((E[0]*so+(A0[0]*(1-am)+A1[0]*am)*(.35+.65*am))*ta+air[y,x,0]*(1-ta));c1+=k*((E[1]*so+(A0[1]*(1-am)+A1[1]*am)*(.35+.65*am))*ta+air[y,x,1]*(1-ta));c2+=k*((E[2]*so+(A0[2]*(1-am)+A1[2]*am)*(.35+.65*am))*ab+air[y,x,2]*(1-ab));tr*=1-a
                        if tr<.004: break
                    l=l2
            O[y,x,0]=c0;O[y,x,1]=c1;O[y,x,2]=c2;O[y,x,3]=tr
    return O
_C={}
LOOK=dict(sigma=.0055,soft=165.,billow=72.,hole=(600.,-20.,2050.,238.),hole2=(5900.,-3300.,1500.,215.),top=222.,sunk=1.5,skyk=.62,steps=120)
def sunlight(name,k,el):
    """energy of the sun's surroundings in the sky picture"""
    p=next(q for q in(R+f'ph/hdri/{name}_8k.hdr',R+f'ph/hdri/{name}.hdr') if os.path.exists(q));i=cv2.imread(p,cv2.IMREAD_UNCHANGED)[...,::-1];h,w=i.shape[:2];L=i.sum(-1);row=int(h*(.5-el/180));b=L[max(0,row-h//40):row+h//40];u=int(np.argmax(b.max(0)));yy,xx=np.mgrid[0:h,0:w];th=(.5-(yy+.5)/h)*np.pi;ph=((xx-u+w/2)%w-w/2)/w*2*np.pi;c=np.sin(th)*math.sin(math.radians(el))+np.cos(th)*math.cos(math.radians(el))*np.cos(ph);m=c>math.cos(math.radians(6.));dw=np.cos(th)*(np.pi/h)*(2*np.pi/w);E=(i[m]*dw[m][:,None]).sum(0)*k;up=th>math.radians(25);A=(i[up]*dw[up][:,None]).sum(0)/dw[up].sum()*k;return E,A
def setup(meta,**q):
    k=json.dumps([meta['sky'],meta['sun'],q],sort_keys=True)
    if k in _C: return _C[k]
    n=1024;size=52000.;x0,y0=-14000.,-22000.;T=field3();x=x0+np.arange(n)/n*size;y=y0+np.arange(n)/n*size;X,Y=np.meshgrid(x,y,indexing='ij');H=q.get('top',215.)+q.get('swell',55.)*field2(n,21,3.2,4)+16*field2(n,22,2.4,30)
    w=field2(n,23,2.8,8)
    for hx,hy,hr,hd in (q.get('hole',(650.,-50.,1500.,250.)),q.get('hole2',(5600.,-2600.,1700.,0.))): d=np.sqrt(((X-hx)/hr)**2+((Y-hy)/(hr*1.7))**2)+.22*w;H=H-hd*(1/(1+np.exp((d-1.)*6.)));w=-w
    H=H+q.get('north',45.)*np.clip((Y-2500)/7000,0,1)+q.get('lee',35.)*np.exp(-((X+2300)/1300)**2)
    a,e=math.radians(meta['sun']['az']),math.radians(meta['sun']['el']);s=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]);E,A=sunlight(meta['sky'],meta['k'],meta['sun']['el']);print('sun energy',E.round(2),'sky',A.round(2),'el',meta['sun']['el'])
    r=np.random.default_rng(5);o=(T,H.astype('f4'),np.array([x0,y0,size]),s,E,A);_C[k]=o;return o
def airlight(D,meta,gain=.85,glow=.35):
    """the same clear-air colour the materials use"""
    hz=np.array(meta['hz']);a,e=math.radians(meta['sun']['az']),math.radians(meta['sun']['el']);v=D.copy();v[...,2]=0;v/=np.linalg.norm(v,axis=-1,keepdims=True)+1e-9;mu=v[...,0]*math.sin(a)+v[...,1]*math.cos(a);ps=np.array([.5+.5*math.cos(math.radians(q)) for q in(0,25,60,110,180)])[::-1];u=.5+.5*mu;c=np.stack([np.interp(u,ps,hz[::-1,i]) for i in range(3)],-1);d3=D[...,0]*math.sin(a)*math.cos(e)+D[...,1]*math.cos(a)*math.cos(e)+D[...,2]*math.sin(e);return c*(gain*meta['k']*(1+glow*np.maximum(d3,0)**14))[...,None]
def over(lin,d,path):
    """used by the development step for any shot that carries a fog.json beside its frames"""
    import hashlib;dr=os.path.dirname(os.path.abspath(path));meta=json.load(open(dr+'/fog.json'));fr=int(os.path.basename(path)[:4])
    if 'Position.X' not in d: return lin                                                     # already in the picture
    if 'town' in meta: from mist import town;key=hashlib.md5(json.dumps([meta['town'],meta['cam'][str(fr)],lin.shape,meta.get('vis')],sort_keys=True).encode()).hexdigest()[:8];return town(lin,np.stack([d['Position.'+a] for a in 'XYZ'],-1),meta,fr,cache=f'{dr}/fog_{fr:04d}_{key}.npy',mz=next((d[k].reshape(lin.shape[:2]).astype('f4') for k in d if 'Mist' in k),None),**meta['town'])
    kw={**LOOK,'vis':meta.get('vis',42000.),'blobs':meta.get('blobs',[])};key=hashlib.md5(json.dumps([kw,meta['cam'][str(fr)],lin.shape],sort_keys=True).encode()).hexdigest()[:8];c=f'{dr}/fog_{fr:04d}_{key}.npy'
    if os.path.exists(c): O=np.load(c).astype('f4')                                          # marched once, kept beside the frame
    else: P=np.stack([d['Position.'+a] for a in 'XYZ'],-1);O=smooth(apply(lin,P,meta,fr,raw=True,**kw));np.save(c+'.tmp.npy',O.astype('f2'));os.replace(c+'.tmp.npy',c)
    return lin*O[...,3:4]+O[...,:3]
def smooth(O): return np.stack([cv2.bilateralFilter(O[...,i].astype('f4'),5,.12*max(1e-3,float(O[...,i].max())),1.6) for i in range(4)],-1)
def apply(lin,P,meta,fr,sigma=.011,billow=62.,soft=95.,wind=(-1.6,2.2),speed=6.,steps=84,vis=42000.,sunk=1.,skyk=1.,blobs=(),fps=24.,raw=False,**q):
    h,w=lin.shape[:2];c=meta['cam'][str(fr)];cam=np.array(c['loc'],float);Rm=np.array(c['rot'],float);T,H,hp,s,E,A=setup(meta,**q);t=fr/fps;yy,xx=np.mgrid[0:h,0:w].astype('f8');k=meta['lens']/36.;D=np.stack([(xx+.5-w/2)/w/k,-(yy+.5-h/2)/w/k,-np.ones_like(xx)],-1);D/=np.linalg.norm(D,axis=-1,keepdims=True);D=D@Rm.T
    sky=(np.abs(P).sum(-1)<1e-6);far=np.where(sky,1e6,np.linalg.norm(P-cam,axis=-1));p=np.array([hp[0],hp[1],hp[2],sigma,billow,soft,wind[0]*speed,wind[1]*speed]);ztop=float(H.max()+2.6*billow);g=np.array([-7000.,-14000.,-70.,110.,34.,ztop]);n=(220,290,int((ztop+70)/34)+2);S=shadow(T,H,t,p,g,n,*s)
    r=np.random.default_rng(1);b=r.random((64,64));                                          # even dither
    for _ in range(24): b=b-cv2.GaussianBlur(np.tile(b,(3,3)),(0,0),1.5)[64:128,64:128];b=np.argsort(np.argsort(b.ravel())).reshape(64,64)/4096.
    j=(b+fr*.6180339)%1.;hz=np.array(meta['hz'])*meta['k'];A0=(.45*A+.30*hz.mean(0))*skyk;A1=(.80*A+.25*hz.mean(0))*skyk;B=np.array(blobs,float).reshape(-1,8) if len(blobs) else np.zeros((0,8))
    O=march(D,far,cam,T,H,S,g,t,p,s,E*sunk,A0,A1,airlight(D,meta),vis,B,j,ztop,steps)
    if raw: return O
    O=smooth(O);return lin*O[...,3:4]+O[...,:3]
if __name__=='__main__':
    import sys,time;sys.path.insert(0,R+'tools');import camera as c;from devel import load
    src,fr,out=sys.argv[1],int(sys.argv[2]),sys.argv[3];kw=eval(sys.argv[4]) if len(sys.argv)>4 else {};kw={**LOOK,**kw};d=load(src);P=np.stack([d['Position.'+a] for a in 'XYZ'],-1);meta=json.load(open(os.path.dirname(src)+'/fog.json'));l=c.lin(src,.0 if 'nolook' in kw else .12,True);kw.pop('nolook',0);L=c.look('crest');L={k:v for k,v in L.items() if k not in('raw','speck','fog')};L.update(kw.pop('look',{}));t=time.time();x=apply(l,P,meta,fr,**kw);print('fog',round(time.time()-t,1),'s lin',np.percentile(x,[1,25,50,75,99]).round(3));cv2.imwrite(out,c.codec([c.shoot(x.astype('f4'),sun=c.sun_of(src),**L)])[0],[1,95])

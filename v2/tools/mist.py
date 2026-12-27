"""mist.py - the thin evening mist of a town: supper smoke that has settled between the roofs, thicker over the fields and at the foot of the mountain, a few plumes still rising.
Marched on the CPU like fog.py, whose fields and phase function it borrows; it follows the ground of the survey. town(lin,P,meta,frame,raw=...)"""
import numpy as np,math,cv2,os
from numba import njit,prange
from fog import field3,field2,s3,s2,sg,sun_in,sunlight,airlight
R='/home/user/bird-world/v2/';GX,GY,GZ=615949.53,2842661.75,2029.7;X0,Y1=600000-GX,2872000-GY
AX=math.radians(22);EX=np.array([math.cos(AX),math.sin(AX)]);EN=np.array([-math.sin(AX),math.cos(AX)])
@njit(fastmath=True,inline='always')
def dens(T,H,B,x,y,z,t,p,fine):
    """p: x0,y0,size, sigma, billow, soft, wind x,y, base haze, its height"""
    b=s2(B,(x-p[0])/p[2],(y-p[1])/p[2]);h=z-b;w=s2(H,(x-p[0])/p[2],(y-p[1])/p[2]);d=p[8]*math.exp(-max(h,0.)/p[9])
    if h>w*2.2+p[4]*2.: return d
    wx=x-p[6]*t;wy=y-p[7]*t;e=.62*s3(T,wx/760.,wy/760.,z/300.+.0012*t)+.36*s3(T,(wx*.8+wy*.6)/240.+.31,(wy*.8-wx*.6)/240.+.17,z/105.+.004*t)
    if fine: e+=.22*s3(T,(wx*.6-wy*.8)/74.+.7,(wy*.6+wx*.8)/74.+.2,z/36.+.012*t)
    k=(w+p[4]*e-h)/p[5]
    if k<=0: return d
    k=min(k,1.);return d+p[3]*k*k*(3-2*k)*max(0.,1.+.55*e)
@njit(parallel=True,fastmath=True)
def shadow(T,H,B,t,p,g,n,sx,sy,sz,steps=22):
    S=np.zeros(n,np.float32)
    for i in prange(n[0]):
        for j in range(n[1]):
            b=s2(B,(g[0]+i*g[3]-p[0])/p[2],(g[1]+j*g[3]-p[1])/p[2])
            for k in range(n[2]):
                x=g[0]+i*g[3];y=g[1]+j*g[3];z=b+k*g[4];a=0.;L=12.;l=0.
                for q in range(steps):
                    m=l+L*.5;zz=z+sz*m;d=dens(T,H,B,x+sx*m,y+sy*m,zz,t,p,False)
                    if k*g[4]+sz*m>g[5]: break
                    a+=d*L;l+=L;L*=1.18
                S[i,j,k]=a
    return S
@njit(parallel=True,fastmath=True)
def march(D,far,cam,T,H,B,S,g,t,p,sun,E,A0,A1,air,vis,plu,jit,N,t9):
    h,w=far.shape;O=np.zeros((h,w,4),np.float32)
    for y in prange(h):
        for x in range(w):
            dx,dy,dz=D[y,x,0],D[y,x,1],D[y,x,2];mu=dx*sun[0]+dy*sun[1]+dz*sun[2];tr=1.;c0=c1=c2=0.;j=jit[y&63,x&63];t1=min(far[y,x],t9);l=min(3.,t1*.5);K=plu.shape[0];pl=np.zeros(K);pt=np.zeros(K);d2=dx*dx+dy*dy
            for i in range(K):                                                               # a plume is thinner than the steps: it gets samples of its own and enters the march at its own depth
                zz=20.;lc=0.
                for q in range(4): lean=plu[i,3]*max(zz,0.)**1.25;lc=((plu[i,0]+lean*plu[i,6]-cam[0])*dx+(plu[i,1]+lean*plu[i,7]-cam[1])*dy)/d2;zz=min(max(cam[2]+dz*lc-plu[i,2],0.),plu[i,5])
                if lc<=3.: continue
                rr=.35+.105*zz;ha=(rr*2.4+1.)/math.sqrt(d2);la=lc-ha;lb=min(lc+ha,far[y,x]);pl[i]=min(lc,t1*.999)
                if lb<=la: continue
                tt=0.
                for q in range(18):
                    e=la+(lb-la)*(q+j)/18.;px=cam[0]+dx*e;py=cam[1]+dy*e;zz=cam[2]+dz*e-plu[i,2]
                    if zz<0. or zz>plu[i,5]: continue
                    lean=plu[i,3]*zz**1.25;ux=px-plu[i,0]-lean*plu[i,6];uy=py-plu[i,1]-lean*plu[i,7];ux+=1.1*(zz/12.)**.8*s3(T,plu[i,0]*.01+.3,zz/46.-.045*t,.2);uy+=1.1*(zz/12.)**.8*s3(T,plu[i,1]*.01+.7,zz/46.-.045*t,.6);rr=.35+.105*zz;v=1.-(ux*ux+uy*uy)/(rr*rr)
                    v+=.55*s3(T,ux/26.+plu[i,0]*.01,uy/26.,zz/34.-.075*t)
                    if v>0.: tt+=min(v,1.4)/(rr*rr+.25)*min(1.,zz/1.2)*max(0.,1.-zz/plu[i,5])**1.3
                pt[i]=tt*plu[i,4]*(lb-la)/18.
            q=0;hh=cam[2]+dz*l-s2(B,(cam[0]+dx*l-p[0])/p[2],(cam[1]+dy*l-p[1])/p[2])
            while l<t1 and q<N*4:                                                            # long strides in clear air, short ones among the roofs
                q+=1;st=max(.8+l/N,.45*(hh-p[4]*2.-22.));l2=min(l+st,t1);ds=l2-l
                if ds<=0: break
                s=l+ds*j;px=cam[0]+dx*s;py=cam[1]+dy*s;pz=cam[2]+dz*s;b=s2(B,(px-p[0])/p[2],(py-p[1])/p[2]);hh=pz-b
                if hh>420. and dz>0: break
                d=dens(T,H,B,px,py,pz,t,p,s<900.)
                for i in range(K):
                    if l<=pl[i]<l2: d+=pt[i]/ds
                if d>0:
                    a=1-math.exp(-d*ds);k=tr*a;k2=min(max(hh/g[4],0.),S.shape[2]-1.001);tau=sg(S,g,px,py,g[2]+k2*g[4]);so=sun_in(tau,mu);am=.35+.65*math.exp(-max(0.,45.-hh)/60.);ta=math.exp(-3.*s/vis);ab=math.exp(-3.8*s/vis)
                    c0+=k*((E[0]*so+A0[0]*(1-am)+A1[0]*am)*ta+air[y,x,0]*(1-ta));c1+=k*((E[1]*so+A0[1]*(1-am)+A1[1]*am)*ta+air[y,x,1]*(1-ta));c2+=k*((E[2]*so+A0[2]*(1-am)+A1[2]*am)*ab+air[y,x,2]*(1-ab));tr*=1-a
                    if tr<.004: break
                l=l2
            O[y,x,0]=c0;O[y,x,1]=c1;O[y,x,2]=c2;O[y,x,3]=tr
    return O
_C={}
def light(meta):
    """sun and sky energy, measured once per sky picture: the 8k file is half a gigabyte when open"""
    import json;f=R+'tools/skylight.json';J=json.load(open(f)) if os.path.exists(f) else {};k=f"{meta['sky']}|{meta['k']}|{meta['sun']['el']:.2f}"
    if k not in J: E,A=sunlight(meta['sky'],meta['k'],meta['sun']['el']);J[k]=[[float(x) for x in E],[float(x) for x in A]];json.dump(J,open(f,'w'),indent=1)
    return np.array(J[k][0]),np.array(J[k][1])
LOOK=dict(sigma=.0036,billow=13.,soft=17.,thick=11.,base=.00022,baseh=130.,sunk=.8,skyk=.9,steps=84,far=9000.,plumes=9,foot=1.,climb=95.)
def setup(meta,thick,foot,plumes,climb=95.):
    k=(thick,foot,plumes,climb,meta['sky'])
    if k in _C: return _C[k]
    n=1024;size=9000.;x0,y0=-7600.,-6200.;x=x0+(np.arange(n))/n*size;y=y0+np.arange(n)/n*size;X,Y=np.meshgrid(x,y,indexing='ij');dem=np.load(R+'geo/dem20.npy').astype('f4')-GZ;B=cv2.remap(dem,((X-X0)/20-.5).astype('f4'),((Y1-Y)/20-.5).astype('f4'),cv2.INTER_LINEAR);B=cv2.GaussianBlur(B,(0,0),4)
    s=X*EX[0]+Y*EX[1];m=X*EN[0]+Y*EN[1];w=field2(n,31,2.6,10);H=thick*(1+.75*w+.45*field2(n,32,2.2,60));H+=thick*(1.6*np.exp(-((s+2700)/900.)**2)*foot+.9*np.clip((-s-500)/1500,0,1));H*=1-.55*np.exp(-((s-30)/170.)**2-(m/150.)**2);H-=np.clip((B-climb)/2.4,0,90);H=np.clip(H,-60,150).astype('f4')
    a,e=math.radians(meta['sun']['az']),math.radians(meta['sun']['el']);sv=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]);E,A=light(meta);r=np.random.default_rng(8);P=[]
    while len(P)<plumes:                                                                     # who is cooking already
        s_,m_=-60-r.gamma(1.7,190),r.uniform(-1,1)*(60+r.gamma(1.5,150))
        if len(P)<3: s_,m_=((38,44),(-108,58),(4,-62))[len(P)]
        q=s_*EX+m_*EN;P.append([*q,float(cv2.remap(B,np.array([[(q[1]-y0)/size*n]],'f4'),np.array([[(q[0]-x0)/size*n]],'f4'),1)[0,0])+6.5,r.uniform(.16,.34),r.uniform(.10,.22),r.uniform(26,58),.93,.36])
    print('mist: sun',E.round(2),'sky',A.round(2));_C[k]=(field3(),H,B.astype('f4'),np.array([x0,y0,size]),sv,E,A,np.array(P,float).reshape(-1,8));return _C[k]
def follow(O,far,lin,r=3,eps=.004):
    """positions hold one sample per pixel while the picture is the mean of many: along twigs and roof lines the mist would come in dots. There it is fitted to the picture itself (guided filter), so half-covered pixels get half the mist"""
    z=np.log(np.clip(far,1.,3e4)).astype('f4');k=np.ones((3,3),'u1');e=(cv2.dilate(z,k)-cv2.erode(z,k)>.35).astype('f4');m=np.clip(cv2.GaussianBlur(cv2.dilate(e,k),(0,0),1.2)*1.4,0,1)[...,None];b=lambda x:cv2.boxFilter(x,-1,(2*r+1,)*2)
    g=np.log(np.maximum(lin@np.array([.2126,.7152,.0722]),1e-4)).astype('f4');g=(g-g.min())/max(1e-6,float(np.ptp(g)));mg=b(g);vg=b(g*g)-mg*mg;R_=[]
    for i in range(4): o=O[...,i].astype('f4');mo=b(o);a=(b(g*o)-mg*mo)/(vg+eps);R_.append(np.clip(b(a)*g+b(mo-a*mg),cv2.erode(o,np.ones((2*r+1,)*2,'u1')),cv2.dilate(o,np.ones((2*r+1,)*2,'u1'))))
    from fog import smooth
    return smooth(O)*(1-m)+np.stack(R_,-1)*m
def town(lin,P,meta,fr,raw=False,fps=24.,**kw):
    q={**LOOK,**kw};h,w=lin.shape[:2];c=meta['cam'][str(fr)];cam=np.array(c['loc'],float);Rm=np.array(c['rot'],float);T,H,B,hp,s,E,A,plu=setup(meta,q['thick'],q['foot'],q['plumes'],q['climb']);t=fr/fps;yy,xx=np.mgrid[0:h,0:w].astype('f8');k=meta['lens']/36.;D=np.stack([(xx+.5-w/2)/w/k,-(yy+.5-h/2)/w/k,-np.ones_like(xx)],-1);D/=np.linalg.norm(D,axis=-1,keepdims=True);D=D@Rm.T
    sky=(np.abs(P).sum(-1)<1e-6);far=np.where(sky,1e6,np.linalg.norm(P-cam,axis=-1));p=np.array([*hp,q['sigma'],q['billow'],q['soft'],1.5,.6,q['base'],q['baseh']]);g=np.array([-7600.,-6200.,0.,42.,9.,300.]);S=shadow(T,H,B,t,p,g,(214,214,16),*s)
    r=np.random.default_rng(1);b=r.random((64,64))
    for _ in range(24): b=b-cv2.GaussianBlur(np.tile(b,(3,3)),(0,0),1.5)[64:128,64:128];b=np.argsort(np.argsort(b.ravel())).reshape(64,64)/4096.
    j=(b+fr*.6180339)%1.;hz=np.array(meta['hz'])*meta['k'];A0=(.45*A+.30*hz.mean(0))*q['skyk'];A1=(.80*A+.25*hz.mean(0))*q['skyk'];O=march(D,far,cam,T,H,B,S,g,t,p,s,E*q['sunk'],A0,A1,airlight(D,meta),meta.get('vis',30000.),plu,j,q['steps'],q['far'])
    if raw: return O
    O=follow(O,far,lin);return lin*O[...,3:4]+O[...,:3]

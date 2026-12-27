"""devel.py in.exr out.jpg [exposure] - turn a scene-linear render into a photograph: air between lens and subject, film response, lens and sensor faults"""
import sys,numpy as np,cv2,OpenEXR
def load(p):
    f=OpenEXR.File(p);q=f.parts[0].channels;d={}
    for part in f.parts:
        for k,c in part.channels.items(): d[k]=c.pixels
    g=lambda s,o='RGB':next((d[k] for k in d if k.endswith(s)),None)
    out={}
    for k,v in d.items():
        n=k.split('.');key='.'.join(n[-2:]) if len(n)>1 else k;out[key]=v
    return out
def pick(d,name,chs):
    if name in d: return np.asarray(d[name],'f4')[...,:3]
    for k in d:
        if name.lower() in k.lower() and np.ndim(d[k])==3: return np.asarray(d[k],'f4')[...,:3]
    return np.stack([np.asarray(next(d[k] for k in d if name.lower() in k.lower() and k.endswith('.'+c)),'f4') for c in chs],-1)
def scalar(d,name):
    for k in d:
        if name.lower() in k.lower(): v=np.asarray(d[k],'f4');return v if v.ndim==2 else v[...,0]
def haze(rgb,P,cam,sun=(140,29),vis=26000.,H=900.,z0=-65.,air=(.30,.40,.56),glow=(.95,.82,.62),far=None):
    """exponential-height aerosol, wavelength dependent; air light brightens toward the sun"""
    v=P-cam;d=np.linalg.norm(v,axis=-1)+1e-3;dz=v[...,2];u=v/d[...,None];a=np.exp(-(cam[2]-z0)/H);k=dz/H;f=np.where(np.abs(k)<1e-3,1.,(1-np.exp(-np.clip(k,-30,30)))/np.where(np.abs(k)<1e-3,1,k));tau=(3.0/vis)*d*a*f
    t=np.exp(-tau[...,None]*np.array([.80,1.,1.28],'f4'));az,el=np.radians(sun[0]),np.radians(sun[1]);s=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)]);mu=np.clip(u@s,-1,1);g=.72;ph=(1-g*g)/(1+g*g-2*g*mu)**1.5
    A=np.array(air,'f4')*(.82+.18*(1+mu[...,None]**2))+np.array(glow,'f4')*(ph[...,None]*.045);return rgb*t+A*(1-t),t
def film(x):
    """filmic curve: gentle toe, long shoulder, highlights that fade to white"""
    x=np.maximum(x,0);M=np.array([[.84,.12,.04],[.05,.88,.07],[.03,.12,.85]],'f4');x=x@M.T;a,b,c,d,e=2.51,.03,2.43,.59,.14;y=np.clip((x*(a*x+b))/(x*(c*x+d)+e),0,1);I=np.linalg.inv(M);w=np.clip(y@I.T,0,1);return .86*w+.14*y
def finish(lin,seed=0,exp=1.,wb=(1,1,1),grain=.007,ca=.0007,vig=.30,soft=.55,bloom=.05,sat=.92,out=None,black=.012):
    h,w=lin.shape[:2];x=np.nan_to_num(lin.astype('f4'))*exp*np.array(wb,'f4');x=np.minimum(x,60);b=np.minimum(x,12);g=sum(cv2.GaussianBlur(b,(0,0),w*s)*k for s,k in((.004,.5),(.016,.3),(.06,.2)));x=x*(1-bloom)+g*bloom
    yy,xx=np.mgrid[0:h,0:w].astype('f4');cx,cy=(w-1)/2,(h-1)/2;r2=((xx-cx)**2+(yy-cy)**2)/(cx*cx+cy*cy);x*=(1/(1+vig*r2)**2)[...,None]
    if ca:
        for i,k in((0,1+ca),(2,1-ca)): x[...,i]=cv2.remap(x[...,i],cx+(xx-cx)*k,cy+(yy-cy)*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    x=cv2.GaussianBlur(x,(0,0),soft) if soft else x;y=film(x);l=(y@np.array([.2126,.7152,.0722],'f4'))[...,None];y=l+(y-l)*sat;s=np.where(y<.0031308,y*12.92,1.055*np.maximum(y,1e-6)**(1/2.4)-.055);s=black+(1-black)*s
    if grain:
        r=np.random.default_rng(seed);n=r.standard_normal((h,w,3)).astype('f4');n=cv2.GaussianBlur(n,(0,0),.7)*1.9;m=n.mean(-1,keepdims=True);n=.75*m+.4*n;amp=grain*(.45+1.1*np.sqrt(np.clip(1-l,0,1))*np.clip(l*8,.25,1));s=s+n*amp
    s=(np.clip(s,0,1)*255+np.random.default_rng(seed+7).random((h,w,1))-.5).round().clip(0,255).astype('u1')[...,::-1]
    if out: cv2.imwrite(out,s,[1,95])
    return s
if __name__=='__main__':
    d=load(sys.argv[1]);c=pick(d,'Combined','RGB');print('lin pct',np.percentile(c,[1,25,50,75,99]).round(3));finish(c,exp=float(sys.argv[3]) if len(sys.argv)>3 else 1.,out=sys.argv[2])

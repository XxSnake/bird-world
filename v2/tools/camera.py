"""camera.py in.exr out.png [exposure] - a small digital camera instead of a film scan: the response is set from measurements of real clips (black .02-.1, white .97, crisp edges, little noise, codec)"""
import sys,os,math,subprocess,tempfile,numpy as np,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from devel import load,pick
def gauss(a,s):
    """a wide blur, worked out small: shrink until the radius is four pixels or so, blur, enlarge. The widening that shrinking and enlarging bring is taken off beforehand"""
    k=1
    while s/(2*k)>=5: k*=2
    if k==1: return cv2.GaussianBlur(a,(0,0),s)
    H,W=a.shape[:2];w,h=max(W//k,8),max(H//k,8);q=cv2.GaussianBlur(cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA),(0,0),math.sqrt(s*s-k*k*.25)/k);return cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR)
def tone(x,con=1.22,toe=.018):
    """scene-linear to display: 709-like log middle, S-shaped contrast around grey, soft shoulder that still reaches white"""
    M=np.array([[.90,.075,.025],[.035,.925,.04],[.02,.08,.90]],'f4');x=np.maximum(x,0)@M.T;x=np.maximum(x-toe*.25,0);y=x/(x+.155)*1.155;y=np.where(x<4,y*(1+.022*x),y*1.088);y=np.clip(y,0,1.06);s=np.power(np.maximum(y,0),1/1.18)
    g=.46;t=np.clip(s,0,1.06);k=con;s=np.where(t<g,g*(t/g)**k,1-(1-g)*(np.clip(1-t,0,1)/(1-g))**(k*.98));I=np.linalg.inv(M);l=s@np.array([.2126,.7152,.0722],'f4');d=(np.maximum(s,0)@I.T);return np.clip(.62*d+.38*s,0,1),l
def openshade(x,k,r=.06,halo=0.):
    """local exposure, as phone and drone pipelines or a colourist's shadow wheel apply it: shade opens, bright air comes down.
    halo: what is bright itself is not shade, however dark the things around it: a patch of sky between two eaves keeps the tone of the open sky (without it it is lifted with them and goes white)"""
    l=x@np.array([.2126,.7152,.0722],'f4');w=l.shape[1];q=np.log(l+1e-4);b=np.exp(gauss(q,w*r));g=np.clip(.16/(b+.02),.45,4.)**k
    if halo:
        s=np.exp(gauss(q,w*.0011));m=np.clip((np.log(s+.004)-np.log(b+.004)-.25)/.75,0,1);m=(m*m*(3-2*m)*halo).astype('f4');g=g*(1-m)+m*np.minimum(g,np.clip(.16/(s+.02),.62,1.)**k*1.04)
    return x*g[...,None]
def sunflare(x,amt=1.,sun=None,gh=1.):
    """internal reflections of a coated zoom: position follows the sun mirrored through the frame centre. The veil does not wait
    for the sun to enter: a hoodless lens already catches it from outside, so contrast falls gradually as the sun comes near"""
    h,w=x.shape[:2];L=x@np.array([.2126,.7152,.0722],'f4');k=L>300;cx,cy=(w-1)/2,(h-1)/2;yy,xx=np.mgrid[0:h,0:w].astype('f4')
    if sun is not None: ux,uy=cx+sun[0]*w,cy+sun[1]*w;k&=np.hypot(xx-ux,yy-uy)<.10*w                    # its glitter on water is not the sun
    n=int(k.sum());occ=min(1.,n/(w*.0085)**2/2.4)
    if sun is None:
        if n<12: return x
    if n>=12: W=np.minimum(L[k],4e4);sx,sy=(xx[k]*W).sum()/W.sum(),(yy[k]*W).sum()/W.sum()
    if sun is not None: q=min(1.,max(0.,(n-12)/60));sx,sy=(ux+(sx-ux)*q,uy+(sy-uy)*q) if n>=12 else (ux,uy)          # no jump when the last bright pixels go behind a leaf
    if sun is None: veil=vis=occ
    else:
        out=np.hypot(max(0,-ux,ux-w),max(0,-uy,uy-h))/w;m=min(ux,w-ux,uy,h-uy)/w;q=float(np.clip((m+.012)/.05,0,1));q=q*q*(3-2*q);vis=occ*q;veil=occ*q+(1-q)*float(np.exp(-out/.11))
        if veil<.01: return x
    o=np.zeros_like(x);R=np.hypot(xx-sx,yy-sy)/w
    o+=(np.exp(-R/.055)*.50*vis+(np.exp(-R/.22)*.11+np.exp(-R/.75)*.018)*veil)[...,None]*np.array([1.,.93,.80],'f4')     # glare in the glass
    a=np.arctan2(yy-sy,xx-sx);sp=sum(np.exp(-((np.angle(np.exp(1j*(a-t)))/.018)**2))*g for t,g in((.31,1.),(.31+np.pi,1.),(1.36,.7),(1.36+np.pi,.7),(2.41,.8),(2.41+np.pi,.8)));o+=(sp*np.exp(-R/.045)*.30)[...,None]*np.array([1.,.95,.85],'f4')*vis
    for q,r,c,g,ring in((.42,.011,(.35,1.,.55),.05,0),(.78,.030,(.55,.75,1.),.018,1),(1.22,.018,(1.,.55,.35),.030,0),(1.55,.055,(.45,1.,.75),.012,1),(1.92,.026,(.75,.5,1.),.022,0)):
        px,py=sx+(cx-sx)*q,sy+(cy-sy)*q;d=np.hypot((xx-px),(yy-py)*1.03)/w/r;m=1/(1+np.exp(np.clip((d-1)*(8 if r<.03 else 4.2),-60,60)));m=m*(.35+.65*np.clip(d,0,1)**4) if ring else m;o+=m[...,None]*np.array(c,'f4')*g*.42*gh*vis
    return x+o*amt
def _n1(t,seed):
    """smooth noise along time, one knot a unit"""
    i=int(np.floor(t));u=t-i;u=u*u*u*(u*(6*u-15)+10);g=lambda k:np.random.default_rng((seed*7919+k+100000)%2**31).uniform(-1,1);return g(i)*(1-u)+g(i+1)*u
def sway(t,amt):
    """what a head held still by a flying bird cannot quite take out: shift (share of the width) and roll (degrees) at time t in seconds"""
    f=lambda s,*q:sum(a*_n1(t*h,s+i) for i,(h,a) in enumerate(q));return amt*f(11,(.9,.0033),(2.3,.0016),(6.1,.0006)),amt*f(23,(.8,.0038),(2.7,.0020),(7.3,.0011)),amt*f(37,(.6,.52),(1.9,.24),(5.2,.09))
def mellow(a,k,hue):
    """autumn yellow as a leaf has it, not as a lemon: chroma drawn in by k, green by k*hue; red things, blue things and grey things are left alone"""
    l=(a@np.array([.2126,.7152,.0722],'f4'))[...,None];mx=np.maximum(a.max(-1),1e-4);y=np.clip((np.minimum(a[...,0],a[...,1])-a[...,2])/mx*1.6-.35,0,1)*np.clip(a[...,0]/np.maximum(a[...,1],1e-4)*3-2.2,0,1)*np.clip(a[...,1]/np.maximum(a[...,0],1e-4)*4-2,0,1)
    w=(y*k)[...,None].astype('f4');return (l+(a-l)*(1-w))*(1-w*np.array([0,hue,0],'f4'))
def shoot(lin,seed=0,exp=1.,bake=0.,wb=(1.02,1,.97),noise=.0022,ca=.0005,vig=.16,bloom=.028,sat=1.0,con=1.05,sharp=.25,veil=0.,fill=.42,flare=0.,sun=None,nr=0.,ev=None,fr=None,soft=0.,ghost=1.,knee=0.,wob=0.,wob0=0,shade=0.,dark=0.,gold=None,halo=0.):
    c_=lambda q:float(np.interp(fr or 0,*zip(*q))) if isinstance(q,(list,tuple)) else q;fill,sharp,noise,veil,shade,halo=c_(fill),c_(sharp),c_(noise),c_(veil),c_(shade),c_(halo)
    if ev and fr is not None: exp=exp*2**float(np.interp(fr,*zip(*ev)))                      # the iris: [frame, stops] pairs
    h,w=lin.shape[:2];x=np.nan_to_num(lin.astype('f4'));x=mellow(x,*gold) if gold else x;x=(sunflare(x,flare/exp,sun,ghost) if flare else x)*exp*np.array(wb,'f4');x=openshade(np.minimum(x,40),fill,halo=halo) if fill else np.minimum(x,40);b=np.minimum(x,9);g=sum(gauss(b,w*s)*k for s,k in((.0025,.5),(.012,.3),(.07,.2)));x=x*(1-bloom)+g*bloom+veil
    if isinstance(soft,(list,tuple)): soft=float(np.interp(fr or 0,*zip(*soft)))
    if isinstance(sat,(list,tuple)): sat=float(np.interp(fr or 0,*zip(*sat)))
    if soft: x=cv2.GaussianBlur(np.minimum(x,6.),(0,0),soft*w/1920)                          # no lens draws the rim of a white opening as a staircase: light bleeds a photosite or so over it
    if wob and fr is not None:
        a_=float(np.interp(fr+wob0,*zip(*wob))) if isinstance(wob,(list,tuple)) else wob;dx,dy,ro=sway((fr+wob0)/24.,a_);M_=cv2.getRotationMatrix2D(((w-1)/2,(h-1)/2),ro,1.024);M_[:,2]+=(dx*w,dy*w);x=np.maximum(cv2.warpAffine(x.astype('f4'),M_,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT),0)
    if shade: l_=(x@np.array([.2126,.7152,.0722],'f4'))[...,None];k_=shade*np.exp(-l_/.12);x=x*(1-k_)+k_*(l_+(x-l_)*np.array([.55,.8,.45],'f4'))          # a camera's own white balance never leaves open shade as blue as the sky that lights it
    yy,xx=np.mgrid[0:h,0:w].astype('f4');cx,cy=(w-1)/2,(h-1)/2;r2=((xx-cx)**2+(yy-cy)**2)/(cx*cx+cy*cy);x*=(1/(1+vig*r2)**2)[...,None]
    if ca:
        for i,k in((0,1+ca),(2,1-ca)): x[...,i]=cv2.remap(x[...,i],cx+(xx-cx)*k,cy+(yy-cy)*k,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    r=np.random.default_rng(seed)
    if noise: n=cv2.GaussianBlur(r.standard_normal((h,w,3)).astype('f4'),(0,0),.55)*1.45;x=np.maximum(x+n*np.sqrt(np.maximum(x,0)*.9+.004+.02*dark)*noise*3.2*(1+dark*np.exp(-x/.05)),0)
    if knee: r_=1.02-knee;x=np.where(x>knee,knee+r_*(1-np.exp(-np.maximum(x-knee,0)/r_)),x)       # log footage: the brightest three stops are folded in, so the sky climbs to white instead of running into it
    s,l=tone(x,con);l=(s@np.array([.2126,.7152,.0722],'f4'))[...,None];s=l+(s-l)*sat
    if nr:                                                                                   # a small sensor's own noise reduction: faint texture melts, firm edges stay, colour is softer than light
        w3=np.array([.2126,.7152,.0722],'f4');s=s.astype('f4');Y=s@w3;C_=s-Y[...,None];k=w/1280;m=cv2.boxFilter(Y,-1,(int(5*k)|1,)*2);v=cv2.boxFilter(Y*Y,-1,(int(5*k)|1,)*2)-m*m;a_=np.clip(v,0,1)/(np.clip(v,0,1)+(.026*nr)**2);a_=cv2.boxFilter(a_,-1,(3,3));Y=m+(Y-m)*(a_*.92+.08);C_=cv2.GaussianBlur(C_,(0,0),1.5*k*nr**.5);s=Y[...,None]+C_
    if sharp:                                                                                # in-camera sharpening acts on luma, with a small halo, less in noise
        Y=(s@np.array([.2126,.7152,.0722],'f4'));d=(Y-cv2.GaussianBlur(Y,(0,0),.8))*1.15+(Y-cv2.GaussianBlur(Y,(0,0),1.7))*.35;d=np.sign(d)*np.maximum(np.abs(d)-.0025,0);d=np.clip(d*sharp,-.11,.09);s=s+d[...,None]
    return (np.clip(s,0,1)*255+r.random((h,w,1))-.5).round().clip(0,255).astype('u1')[...,::-1]
def codec(frames,crf=21,intra=True):
    """through H.264 and back, like every clip anyone has ever seen"""
    h,w=frames[0].shape[:2];t=tempfile.mktemp(suffix='.mp4');p=subprocess.run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-crf',str(crf),'-preset','fast']+(['-g','1'] if intra else [])+['-pix_fmt','yuv420p',t],input=b''.join(f.tobytes() for f in frames));q=subprocess.run(['ffmpeg','-v','error','-i',t,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout;os.unlink(t);return list(np.frombuffer(q,'u1').reshape(-1,h,w,3))
def despeck(a,k=2.2):
    """single stray samples (a ray that found the sun by luck) are taken out; anything two pixels wide stays"""
    m=np.stack([cv2.medianBlur(np.minimum(a[...,i],60).astype('f4'),3) for i in range(3)],-1);b=((a.max(-1)>m.max(-1)*k+.05)&(cv2.blur(m.max(-1),(5,5))<1.2))[...,None];return np.where(b,m,a)
def lin(p,raw=.22,speck=False):
    """scene light of a frame; a share of the untouched samples stays in, so sparkle and fine texture survive the denoiser"""
    d=load(p);a=pick(d,'Combined','RGB').astype('f4')
    if raw and any('Noisy Image' in k for k in d):                                          # frames kept without their samples (the near half of sip) have nothing to mix in
        n=pick(d,'Noisy Image','RGB').astype('f4');m=cv2.dilate(a,np.ones((3,3)))*3.+.03;a=a*(1-raw)+np.minimum(np.nan_to_num(n),m)*raw
    a=despeck(a) if speck else a
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(p)),'fog.json')): import fog;a=fog.over(a,d,p)
    return a
def sun_of(p):
    """the sun's place in this frame, written next to the EXR by the renderer"""
    import json;q=os.path.join(os.path.dirname(os.path.abspath(p)),'sun.json');return json.load(open(q)).get(str(int(os.path.basename(p)[:4]))) if os.path.exists(q) else None
def look(name):
    """development settings of a shot, kept in one file for tests, blind rounds and the final cut"""
    import json;return json.load(open('/home/user/bird-world/v2/looks.json')).get(name,{})
if __name__=='__main__':
    q=sys.argv[3] if len(sys.argv)>3 else '1';k=dict(exp=float(q)) if q.replace('.','',1).isdigit() else look(q)
    c=lin(sys.argv[1],k.pop('raw',.22),k.pop('speck',False));print('lin pct',np.percentile(c,[1,25,50,75,99]).round(3));cv2.imwrite(sys.argv[2],codec([shoot(c,sun=sun_of(sys.argv[1]),**k)])[0],[1,95])

"""assemble.py edit.json out.mp4 [first last] - develops every frame of the cut through the same digital camera, joins shots with the bird's own head snaps (motion-blurred, no wipes), blinks at both ends
edit.json: {"size":[1920,1080],"shots":[{"dir":"film/leaf","a":0,"b":119,"exp":.9,"wb":[1,1,1],"con":1.22,"out":{"dir":[1,.1],"n":5}}...]}"""
import sys,os,json,math,subprocess,numpy as np,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from concurrent.futures import ThreadPoolExecutor
from camera import shoot,look,sun_of,lin as rawlin;from devel import load,pick;from lids import events,lid;from calm import calm;import level
cv2.setNumThreads(1);R='/home/user/bird-world/v2/'
def beyond(x,pad):
    """what lies outside the frame is not known: carry the edge outwards and let it dissolve, so it shows neither bands nor a mirrored sun"""
    h,w=x.shape[:2];y=cv2.copyMakeBorder(x,pad,pad,pad,pad,cv2.BORDER_REPLICATE);q=cv2.resize(cv2.GaussianBlur(cv2.resize(y,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA),(0,0),4.5),(w+2*pad,h+2*pad),interpolation=cv2.INTER_LINEAR)
    d=np.hypot(np.maximum(np.maximum(pad-np.arange(w+2*pad),np.arange(w+2*pad)-(pad+w-1)),0)[None],np.maximum(np.maximum(pad-np.arange(h+2*pad),np.arange(h+2*pad)-(pad+h-1)),0)[:,None]);a=np.clip(d/40,0,1)[...,None].astype('f4');return y*(1-a)+q*a
def smear(x,dx,dy,off,grow=0.):
    """a saccade: the view slides by off and streaks along (dx,dy). Nothing in a neck moves evenly or dead straight, and a shutter needs time to open and close:
    the streak follows a slight arc, gathers speed (grow>0) or loses it (grow<0) while the shutter is open, and its two ends fade instead of stopping dead"""
    h,w=x.shape[:2];L=np.hypot(dx,dy)*w;n=int(np.ceil(L*1.25/.7))+1;pad=int(w*.45);y=beyond(x.astype('f4'),pad);o=np.zeros((h,w,3),'f4');W=0.
    for u in (np.linspace(-1,1,n) if n>2 else (0.,)):
        g=min(1.,(1-abs(u))/.55+1e-3);g=g*g*(3-2*g);g*=1-.45*grow*u;k=.625*u;c=.045*L*(1-u*u-.6);r=math.radians(1.5)*min(1.,L/200)*u
        ox=np.clip(pad+(off[0]+dx*k)*w-dy*w/max(L,1e-6)*c,2,2*pad-2);oy=np.clip(pad+(off[1]+dy*k)*w+dx*w/max(L,1e-6)*c,2,2*pad-2);q=math.cos(r),math.sin(r);cx,cy=(w-1)/2,(h-1)/2
        o+=g*cv2.warpAffine(y,np.array([[q[0],-q[1],ox+cx-q[0]*cx+q[1]*cy],[q[1],q[0],oy+cy-q[1]*cx-q[0]*cy]]),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);W+=g
    return cv2.GaussianBlur(o/W,(0,0),min(2.,.07*L)) if L>6 else o/W                             # the lens cannot follow focus through a snap
def ease(u): return u*u*(3-2*u)
def plan(S):
    """list of (shot, frame, transition) for the finished cut"""
    L=[]
    for i,s in enumerate(S):
        for f in range(s['a'],s['b']+1): L.append((i,f,f-s['a'],s['b']-f))
    return L
def larger(x,w,h):
    """scene light at the size of the master, before lens, grain and tone curve act on it, so those are native to the finished format; compressed first, or the sun would ring. The interpolation softens: a little of it is given back at the scale of the old pixel"""
    k=w/x.shape[1];y=np.log1p(np.maximum(x,0)*8);y=cv2.resize(y,(w,h),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(y,(0,0),.62*k);d=y-b;y=y+.55*np.clip(d,-.22,.22);return (np.expm1(np.maximum(y,0))/8).astype('f4')
def frame(J,k):
    S=J['shots'];i,f,h,t=J['_L'][k];s=S[i];K={**look(s.get('look',os.path.basename(s['dir']))),**s.get('dev',{})};q=(K.pop("raw",.22),K.pop("speck",False));x=calm(R+s['dir'],f,*q,*np.atleast_1d(s['calm']).tolist()) if s.get('calm') else rawlin(R+f"{s['dir']}/{f:04d}.exr",*q);x=level.apply(x,R+s['dir'],f);mv=None                    # the head held still (tools/level.py)
    if t<s.get('out',{}).get('n',0): n=s['out']['n'];u=1-(t+.5)/n;d=s['out']['dir'];sp=.34*ease(u);mv=(d,sp,.30*u**2.2,1.)
    p=S[i-1].get('out') if i else None
    if p and h<p.get('m',p['n']): n=p.get('m',p['n']);u=1-(h+.5)/n;d=p['dir'];sp=.30*ease(u);mv=(d,sp,-.26*u**2.,-1.)
    if mv: d,sp,o,gr=mv;x=smear(x,d[0]*sp,d[1]*sp,(d[0]*o,d[1]*o),gr)
    q=s.get('flash')                                                                         # into the sun, or out of a white cloud: the iris lags behind
    if q and t<q['n']: x=x*(1+(q['k']-1)*ease(1-(t+.5)/q['n']))
    q=S[i-1].get('flash') if i else None
    if q and h<q['m']: x=x*(1+(q['j']-1)*ease(1-(h+.5)/q['m']))
    w,h=J['size']
    if J.get('master') and x.shape[1]<w: x=larger(x,w,h)
    g=float(lid(J['_B'],k))                                                                  # lids
    H,W=x.shape[:2];yy=np.linspace(-1,1,H)[:,None,None]
    if g<1: q=np.clip((g*1.25-np.abs(yy+.12))/.28,0,1);x=x*q*q*(.15+.85*g);K['flare']=K.get('flare',0)*min(1.,g/.6)**1.5;n=len(J['_L']);e=ease(min(1,k/7))*ease(min(1,max(0,n-1-k)/J.get('fade',9)));X=np.linspace(-1,1,W)[None,:,None]
    x=x.astype('f4')
    u=sun_of(R+f"{s['dir']}/{f:04d}.exr")
    if u and mv: u=[u[0]-mv[0][0]*mv[2],u[1]-mv[0][1]*mv[2]]
    y=shoot(x,seed=k,sun=u,fr=f,**K)
    if g<1:                                                                                  # sun through closed lids: one curve for the whole film, whatever the grade of the shot behind them
        l=((1-g)**2*.022*e*np.exp(-((X*.8)**2+(yy+.35)**2)/1.4)*np.array([1.,.40,.20],'f4')).astype('f4');l=shoot(l,seed=k+7,exp=1.,noise=.0038,fill=.34,con=1.,sat=.92,vig=.07,nr=.4).astype('f4')/255
        y=np.clip((1-(1-y.astype('f4')/255)*(1-l))*255+.5,0,255).astype('u1')
    if (W,H)!=(w,h): y=cv2.resize(y,(w,h),interpolation=cv2.INTER_CUBIC);l=y.astype('f4');y=np.clip(l+.45*(l-cv2.GaussianBlur(l,(0,0),1.1)),0,255).astype('u1')
    return y
if __name__=='__main__':
    J=json.load(open(sys.argv[1]));J['_L']=plan(J['shots']);J['_L']+=[J['_L'][-1]]*J.get('tail',0);J['_B']=events(J);n=len(J['_L']);a,b=(int(sys.argv[3]),int(sys.argv[4])+1) if len(sys.argv)>4 else (0,n);w,h=J['size']
    miss=[(J['shots'][i]['dir'],f) for i,f,_,_ in J['_L'][a:b] if not os.path.exists(R+f"{J['shots'][i]['dir']}/{f:04d}.exr")]
    if miss: print('MISSING',len(miss),miss[:6]);sys.exit(1)
    P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{h}','-r','24','-i','-']+(['-ss',str(a/24),'-i',J['sound'],'-shortest','-af','volume=-1.5dB','-c:a','aac','-b:a','256k'] if J.get('sound') else [])+['-c:v','libx264','-crf',str(J.get('crf',16)),'-preset','slow','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',sys.argv[2]],stdin=subprocess.PIPE)
    with ThreadPoolExecutor(int(os.environ.get('JOBS','4'))) as X:
        for k in range(a,b,16): [P.stdin.write(y.tobytes()) for y in X.map(lambda q:frame(J,q),range(k,min(b,k+16)))]
    P.stdin.close();P.wait();print('frames',b-a,'seconds',round((b-a)/24,2))

"""calm.py - the denoiser leaves slow blotches in soft, defocused parts, and they are different in every frame: played back, the blur simmers.
Neighbouring frames of the same shot are moved onto this one by optical flow and averaged. Only what is smooth is touched, only the blotch-sized part of the difference is taken over
(grain and edges stay as they are), and a neighbour that does not agree - occlusion, a head snap - gets no weight. Needs no extra rendering."""
import os,threading,numpy as np,cv2;from collections import OrderedDict
from camera import lin
RAD=3;_C=OrderedDict();_K=threading.Lock();_G={}
def _get(d,f,raw,speck):
    """linear frame, its tone (0..255, eye-like) and a small soft copy for the flow; the last few are kept"""
    k=(d,f)
    with _K:
        if k in _C: _C.move_to_end(k);return _C[k]
        g=_G.setdefault(k,threading.Lock())
    with g:
        with _K:
            if k in _C: return _C[k]
        x=np.maximum(lin(f'{d}/{f:04d}.exr',raw,speck),0).astype('f4');y=np.maximum(x@np.array([.25,.65,.1],'f4'),0);t=255*(y/(y+.35))**.6;s=cv2.resize(cv2.GaussianBlur(t,(0,0),3.),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA);v=(x,t.astype('f4'),np.clip(s,0,255).astype('u1'))
        with _K:
            _C[k]=v;_G.pop(k,None)
            while len(_C)>36: _C.popitem(last=False)
        return v
def mask(t):
    """1 where nothing sharp is near"""
    h=t-cv2.GaussianBlur(t,(0,0),3.);s=np.sqrt(cv2.GaussianBlur(h*h,(0,0),7.));return np.clip(1-(s-1.8)/2.6,0,1)
def calm(d,f,raw=.22,speck=False,rad=RAD,lim=3.6,tol=3.,fs=5.):
    x,t,s=_get(d,f,raw,speck);m=mask(t)
    if m.max()<=0 or not rad: return x.copy()
    h,w=t.shape;yy,xx=np.mgrid[0:h,0:w].astype('f4');D=cv2.DISOpticalFlow_create(1);c=x/(1+x);A=c.copy();W=np.ones((h,w),'f4');tone=lambda v:cv2.GaussianBlur(255*(v/(v+.35))**.6,(0,0),4.);b=tone(x)
    for o in range(-rad,rad+1):
        if not o or not os.path.exists(f'{d}/{f+o:04d}.exr'): continue
        n,tn,sn=_get(d,f+o,raw,speck);fl=D.calc(s,sn,None);v=np.hypot(fl[...,0],fl[...,1])*2/abs(o)
        if np.percentile(v,75)>14: continue                                                   # a head snap: blurred anyway, and the flow cannot be trusted
        fl=cv2.GaussianBlur(fl,(0,0),fs);fl=cv2.resize(fl,(w,h),interpolation=cv2.INTER_LINEAR)*2;mx,my=xx+fl[...,0],yy+fl[...,1]
        q=cv2.remap(n,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);e=np.abs(tone(q)-b).max(2);k=np.exp(-(e/tol)**2)*np.exp(-(cv2.resize(cv2.GaussianBlur(v,(0,0),5.),(w,h))/16)**4)*((mx>1)&(my>1)&(mx<w-2)&(my<h-2));k=cv2.GaussianBlur(k.astype('f4'),(0,0),3.);A+=q/(1+q)*k[...,None];W+=k
    D=cv2.GaussianBlur(A/W[...,None]-c,(0,0),1.6);g=lambda c:(c/(.35+.65*c))**.6*255;q=np.abs(g(np.clip(c+D,0,1))-g(c)).max(2);D*=(m*np.exp(-(cv2.GaussianBlur(q,(0,0),1.6)/lim)**2))[...,None]   # the blotches are one or two levels deep; anything stronger is structure and stays
    y=np.clip(c+D,0,np.maximum(c,.995));return y/(1-y)                # averaged as compressed light: one clipped sparkle must not outvote its neighbours
if __name__=='__main__':                                                                         # calm.py shot a b out.jpg : before and after, in numbers and in pictures
    import sys,time;from stab import measure;from camera import shoot,look,sun_of
    s,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);d=f'/home/user/bird-world/v2/film/{s}';O={0:[],1:[]};t0=time.time()
    for f in range(a,b+1):
        K=look('leaf' if s=='coda' else s);r,p=K.pop('raw',.22),K.pop('speck',False)
        for i in(0,1): O[i].append(cv2.resize(shoot(calm(d,f,r,p) if i else _get(d,f,r,p)[0].copy(),seed=f,sun=sun_of(f'{d}/{f:04d}.exr'),**K),(960,540),interpolation=cv2.INTER_AREA))
    print(f'{(time.time()-t0)/(b-a+1):.1f} s per frame')
    for i in(0,1): E,B,P=measure(O[i]);print(['before','after '][i],f'step {np.abs(E).mean():.3f} boil {B.mean():.3f} (max {B.max():.2f}) pop {P.mean():.2f} (max {P.max():.2f})')
    if len(sys.argv)>4:
        i=len(O[0])//2;m=mask(_get(d,a+i,r,p)[1]);D=[np.clip(128+40*cv2.GaussianBlur(o[i].astype('f4')-(o[i-1].astype('f4')+o[i+1])/2,(0,0),4),0,255).astype('u1') for o in(O[0],O[1])];M=cv2.cvtColor(cv2.resize((m*255).astype('u1'),(960,540)),8)
        cv2.imwrite(sys.argv[4],np.vstack([np.hstack([O[0][i],O[1][i]]),np.hstack(D),np.hstack([M,np.clip(128+12*(O[1][i].astype('f4')-O[0][i]),0,255).astype('u1')])]))

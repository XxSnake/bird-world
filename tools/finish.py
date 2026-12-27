"""finish.py framedir out.mp4 [--w 1920] [--sound out/sound.wav] [--first a --last b --step s] [--crf 16]
Linear half-float frames -> steadied in time along the motion -> film grade -> glow, grain -> H.264"""
import argparse,os,sys,subprocess,numpy as np,cv2
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from view import tm,load
ap=argparse.ArgumentParser();ap.add_argument('dir');ap.add_argument('out');ap.add_argument('--w',type=int,default=1920);ap.add_argument('--sound');ap.add_argument('--first',type=int,default=0);ap.add_argument('--last',type=int,default=2591);ap.add_argument('--step',type=int,default=1);ap.add_argument('--crf',type=int,default=16);ap.add_argument('--temporal',type=float,default=1);ap.add_argument('--stills',default='');A=ap.parse_args()
cv2.setNumThreads(1)
def path(f): return f'{A.dir}/{f:05d}.rgb16f'
def enc(c): return np.log2(1+np.maximum(c,0)*16)/5       # perceptual space for matching and averaging
def dec(e): return (np.exp2(e*5)-1)/16
def grey(e): return (np.clip(e@np.array([.25,.65,.10],'f4'),0,1)*255).astype('u1')
def smoothstep(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def steady(f):
    c=enc(load(path(f)))
    if A.temporal<=0: return dec(c)
    h,w=c.shape[:2];g=cv2.resize(grey(c),(w//2,h//2),interpolation=cv2.INTER_AREA);acc=c.copy();W=np.ones((h,w,1),'f4');D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    base=cv2.GaussianBlur(c,(0,0),1.2);X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    for k in (-A.step,A.step):
        q=f+k
        if q<0 or q>2591 or not os.path.exists(path(q)): continue
        n=enc(load(path(q)));fl=D.calc(g,cv2.resize(grey(n),(w//2,h//2),interpolation=cv2.INTER_AREA),None);fl=cv2.resize(fl,(w,h))*2
        z=cv2.remap(n,X+fl[...,0],Y+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);d=np.abs(cv2.GaussianBlur(z,(0,0),1.2)-base).max(2,keepdims=True)
        m=np.linalg.norm(fl,axis=2,keepdims=True);a=np.exp(-(d/.030)**2)*(1-.75*smoothstep(12,45,m))*.80*A.temporal;acc+=z*a;W+=a
    return dec(acc/W)
def frame(f):
    c=np.maximum(steady(f),0).astype('f4');h,w=c.shape[:2]
    # halation: bright things bleed a little, warm
    l=np.maximum(c-.95,0);l=np.minimum(l,6)
    s1=cv2.GaussianBlur(l,(0,0),w/170);q=cv2.resize(l,(w//4,h//4),interpolation=cv2.INTER_AREA);s2=cv2.resize(cv2.GaussianBlur(q,(0,0),w/4/26),(w,h),interpolation=cv2.INTER_LINEAR)
    c=c+(s1*.10+s2*.10)*np.array([1.05,.95,.80],'f4')
    W2=A.w;H2=W2*h//w
    if W2!=w:
        e=enc(c).astype('f4');e=cv2.resize(e,(W2,H2),interpolation=cv2.INTER_LANCZOS4);bl=cv2.GaussianBlur(e,(0,0),W2/w*.85);d=e-bl;e=e+np.clip(d*.62,-.05,.05);c=np.maximum(dec(e),0)
    y=tm(c)
    X,Y=np.meshgrid(np.linspace(-1,1,W2,dtype='f4'),np.linspace(-1,1,H2,dtype='f4'));v=1-.085*smoothstep(.75,1.9,X*X+Y*Y);y=y*v[...,None]
    r=np.random.default_rng(f);gr=r.standard_normal((H2,W2),'f4');gr=cv2.GaussianBlur(gr,(0,0),.7);L=y.mean(2);y=y+(gr*.0105*(1-.55*L))[...,None]
    o=(np.clip(y,0,1)*255+r.random((H2,W2,1),'f4')).astype('u1')
    if str(f) in A.stills.split(','): cv2.imwrite(f'{os.path.dirname(A.out)}/still_{f:05d}.png',o[...,::-1])
    return o.tobytes(),W2,H2
if __name__=='__main__':
    fs=[f for f in range(A.first,A.last+1,A.step) if os.path.exists(path(f))];w,h=np.frombuffer(open(path(fs[0]),'rb').read(8),'i4');H2=A.w*h//w;H2-=H2%2
    cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{A.w}x{A.w*h//w}','-r',str(24/A.step),'-i','-']
    if A.sound: cmd+=['-ss',str(A.first/24),'-i',A.sound,'-map','0:v','-map','1:a','-c:a','aac','-b:a','256k','-shortest']
    cmd+=['-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','slow' if A.w>1000 else 'medium','-crf',str(A.crf),'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',A.out]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    with Pool(4) as P:
        for i,(b,_,_) in enumerate(P.imap(frame,fs,chunksize=2)):
            p.stdin.write(b)
            if i%200==0: print(i,'/',len(fs),flush=True)
    p.stdin.close();sys.exit(p.wait())

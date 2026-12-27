"""ground.py - real surface colour for the Dali basin: undo the satellite's own sunlight, repair the over-corrected shaded slopes, lay the January snow on the crest."""
import numpy as np,cv2,sys
sys.path.insert(0,'/home/user/bird-world/v2/tools')
G='/home/user/bird-world/v2/geo/'
a=np.load(G+'s2_dec10.npy').astype('f4')/1e4;sn=np.load(G+'s2_snow.npy').astype('f4')/1e4;rgb,nir=a[...,:3],a[...,3]
z=cv2.resize(np.load(G+'dem20.npy'),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC)
az,el=np.radians(float(sys.argv[1])),np.radians(float(sys.argv[2]))
gy,gx=np.gradient(cv2.GaussianBlur(z,(0,0),1.5),10.);n=np.stack([-gx,gy,np.ones_like(z)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)
s=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)]);ci=(n@s).astype('f4');ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
shade=1-ss(.18,.48,ci);W=1-shade;B=lambda x,q:cv2.GaussianBlur(x,(0,0),q)
nd=(nir-rgb[...,0])/(nir+rgb[...,0]+1e-4)
lum=rgb@np.array([.3,.6,.1],'f4');det=np.clip(lum/(B(lum,5)+1e-4),.6,1.5)
far=B(rgb*W[...,None],35)/(B(W,35)[...,None]+1e-3)                 # colour of the sunlit neighbourhood
fix=far*det[...,None]**.7;out=rgb*(1-shade[...,None])+fix*shade[...,None]
out/=np.clip(.45+.55*ci/np.sin(el),.55,1.5)[...,None]**.55         # gentle removal of slope shading
# snow: real January snow where the crest is high, broken up by slope
b=sn.min(-1);rng=np.random.default_rng(3)
def fbm(h,w,s0,o=5):
    r=np.zeros((h,w),'f4');amp=1
    for i in range(o): k=max(2,int(s0/2**i));r+=amp*cv2.resize(rng.standard_normal((h//k+3,w//k+3)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC);amp*=.55
    return r
N=fbm(*z.shape,60);sno=ss(3560,3960,z+N*120+900*(n[...,1])*.35)*(1-.75*ss(.50,.85,1-n[...,2]*1.0+0*z))*(1-.55*ss(.35,.7,np.sqrt(gx**2+gy**2)/1.6));sno=np.maximum(sno,ss(.30,.6,b)*ss(3450,3750,z)*.8);sno=np.clip(sno*(1+.35*N),0,1)
out=out*(1-sno[...,None])+np.array([.80,.83,.87],'f4')*sno[...,None]
np.save(G+'albedo.npy',np.clip(out,0,1).astype('f2'));np.save(G+'ndvi.npy',nd.astype('f2'));np.save(G+'snow.npy',sno.astype('f2'))
v=(np.clip(out*3.2,0,1)**(1/2.2)*255).astype('u1')[...,::-1];cv2.imwrite(G+'albedo_view.jpg',cv2.resize(v[1700:4100,400:3300],None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA));print(out.mean((0,1)),np.percentile(nd,[5,50,95]))

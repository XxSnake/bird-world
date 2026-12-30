"""mend.py shot patchshot a b x0,y0,z0,x1,y1,z1|box [try] - lays re-rendered parts (film.py PATCH=...) into finished frames. The seam runs through picture that is the same on both sides and is spread over a soft edge;
a last small difference in light between the two is taken out along that edge. The frames as they were go to film/<shot>/unmended once."""
import sys,os,json,shutil,numpy as np,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools');import OpenEXR
from camera import load,pick
F='/home/user/bird-world/v2/film/';s,q,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);T=len(sys.argv)>6
J=json.load(open(f'{F}{q}/raw/space.json'));X=[float(x) for x in sys.argv[5].split(',')] if sys.argv[5]!='box' else [];B=np.array([[X[i],X[j],X[k]] for i in(0,3) for j in(1,4) for k in(2,5)] if X else json.load(open(f'{F}{q}/raw/box.json')));os.makedirs(f'{F}{s}/unmended',exist_ok=True)
for f in range(a,b+1):
    p,r=f'{F}{s}/{f:04d}.exr',f'{F}{q}/{f:04d}.exr'
    if not(os.path.exists(p) and os.path.exists(r) and str(f) in J): print(f,'missing');continue
    o=pick(load(p),'Combined','RGB').astype('f4');n=pick(load(r),'Combined','RGB').astype('f4');H,W=o.shape[:2]
    c=(B-np.array(J[str(f)]['loc']))@np.array(J[str(f)]['rot']);d=-c[:,2]
    if d.max()<.1: continue
    if d.min()<.3: x=(0,W);y=(int(.4*H),H)
    else: u=(.5+c[:,0]/d*J['lens']/36)*W;v=(.5-c[:,1]/d*J['lens']/36*W/H)*H;x=(u.min(),u.max());y=(v.min(),v.max())
    m=np.zeros((H,W),'f4');g=10;x0,x1,y0,y1=int(max(0,x[0]-g)),int(min(W,x[1]+g)),int(max(0,y[0]-g)),int(min(H,y[1]+g))
    if x1<=x0 or y1<=y0: continue
    P=60;m=cv2.copyMakeBorder(m,P,P,P,P,cv2.BORDER_CONSTANT);m[y0+P-(P if y0==0 else 0):y1+P+(P if y1==H else 0),x0+P-(P if x0==0 else 0):x1+P+(P if x1==W else 0)]=1.;m=cv2.GaussianBlur(cv2.dilate(m,np.ones((17,17))),(0,0),5.)[P:-P,P:-P]
    e=(m>.04)&(m<.96)&(n.max(2)>0);k=np.clip(np.median(np.log(o[e]+1e-3)-np.log(n[e]+1e-3),0),-.12,.12) if e.sum()>50 else np.zeros(3);n=n*np.exp(k).astype('f4');w=(m*(n.max(2)>0))[...,None];z=o*(1-w)+n*w
    if T: np.save(f'{F}{q}/try_{f:04d}.npy',z.astype('f2'));print(f,'light',k.round(3),'edge',np.abs(np.log(o[e]+1e-2)-np.log(n[e]+1e-2)).mean().round(3));continue
    if not os.path.exists(f'{F}{s}/unmended/{f:04d}.exr'): shutil.copyfile(p,f'{F}{s}/unmended/{f:04d}.exr')
    OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{'ViewLayer.Combined':np.ascontiguousarray(np.clip(z,0,6e4).astype('f2'))}).write(p+'.tmp');os.replace(p+'.tmp',p);print('mended',f,k.round(3),flush=True)

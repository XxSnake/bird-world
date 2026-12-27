"""flicker.py framedir first last - how much does the picture boil once real motion is taken out?
Compares each frame with its neighbours warped along the flow: before and after the steadying of finish.py"""
import sys,os,numpy as np,cv2
D,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);sys.argv=['x',D,'y','--w','1280']
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import finish as F
from view import load,tm
def warp(p,q):
    g=lambda c:(np.clip(c@np.array([.25,.65,.1],'f4'),0,1)*255).astype('u1')
    fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(p),g(q),None);h,w=p.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4'))
    return cv2.remap(q,X+fl[...,0],Y+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
R=[];S=[]
for f in range(a+1,b-1): R.append(tm(load(F.path(f))).astype('f4'));S.append(tm(np.maximum(F.steady(f),0)).astype('f4'))
for n,V in (('raw',R),('steadied',S)):
    e=[];lum=[]
    for i in range(1,len(V)-1):
        m=.5*(warp(V[i],V[i-1])+warp(V[i],V[i+1]));e.append(np.abs(V[i]-m).mean(2));lum.append(V[i].mean()-m.mean())
    e=np.stack(e);sharp=np.mean([cv2.Laplacian(v,cv2.CV_32F).std() for v in V]);print(f'{a}-{b} {n:9s} residual mean {e.mean()*255:.2f}/255  p95 {np.quantile(e,.95)*255:.1f}/255  whole-frame pulse {np.abs(lum).max()*255:.2f}/255  sharpness {sharp:.4f}')

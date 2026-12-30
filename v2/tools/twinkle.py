"""twinkle.py shot t0 dirA dirB .. - how much one and the same point of a crown changes from frame to frame (five frames, display units 0-255), in the drawn frames and in those that went through flight.py (dir name with + at its end)"""
import sys,os,json,numpy as np,cv2,warnings;warnings.filterwarnings('ignore');sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
q=sys.argv[1:];sys.argv=[a for a in sys.argv if '=' in a]or['x'];import flight as F;import dapple
from devel import load,pick
sh,t0=q[0],int(q[1]);P=F.path();D=F.F_;i0=t0+F.OFF[sh]-P['T'][0];Vs={k:np.load(f'{D}{sh}/pos/{t0+k:04d}.npz')['q'].astype('f4') for k in range(-2,3)};X=Vs[0]+P['C'][i0].astype('f4');H,W=X.shape[:2];sky=(Vs[0]==0).all(2);S_=X[...,:2]@dapple.EX;h=X[...,2]-np.interp(S_,*dapple.ground());n=X[...,:2]@dapple.EN
Z=[('crowns',~sky&(h>2.6)&(np.abs(n)<9)),('road',~sky&(np.abs(h)<.15)&(np.abs(n)<4))]
def proj(k,R,f): c=(X-P['C'][i0+k].astype('f4'))@R.astype('f4');d=-c[...,2];return (W/2+f*c[...,0]/d-.5).astype('f4'),(H/2-f*c[...,1]/d-.5).astype('f4'),np.linalg.norm(X-P['C'][i0+k].astype('f4'),axis=2)
f0=W*24/36;V=[]
for k in range(-2,3): u,v,r=proj(k,P['R'][i0+k],f0);V.append(np.abs(cv2.remap(np.linalg.norm(Vs[k],axis=2),u,v,cv2.INTER_NEAREST,borderValue=-9)-r)<.25)
ref=None
for d in q[2:]:
    new=d.endswith('+');d=d.rstrip('+');A=[]
    for k in range(-2,3):
        x=np.nan_to_num(np.ascontiguousarray(pick(load(f'{D}{d}/{t0+k:04d}.exr'),'Combined','RGB')[...,:3])).astype('f4').clip(0,99).mean(2);ref=ref or np.percentile(x,70);i=i0+k;R=F.turn(P['y'][i],P['p'][i],P['r'][i]) if new else P['R'][i];u,v,_=proj(k,R,f0*(1.046 if new else 1));A.append(np.where(V[k+2],cv2.remap(np.clip(1-np.exp(-1.2*x/ref),0,1)**(1/2.2),u,v,cv2.INTER_LINEAR,borderValue=np.nan),np.nan))
    A=np.stack(A);c=np.isfinite(A).sum(0)>=4;print(d,' '.join('%s %.1f'%(z,255*np.nanmean(np.nanstd(A,0)[m&c])) for z,m in Z))

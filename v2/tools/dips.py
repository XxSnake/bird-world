"""dips.py shot a b - does any finished frame fall out of line with its neighbours? The light of nine fields of the picture, every frame against the middle of the four around it; quick (reads the scene light, no optical flow)"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools');import numpy as np,os
from camera import load,pick
from concurrent.futures import ThreadPoolExecutor as E
s,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);F=[f for f in range(a,b+1) if os.path.exists(f'/home/user/bird-world/v2/film/{s}/{f:04d}.exr')]
def one(f):
    c=np.clip(np.nan_to_num(pick(load(f'/home/user/bird-world/v2/film/{s}/{f:04d}.exr'),'Combined','RGB').astype('f4')),0,8).mean(-1)[::3,::3];h,w=c.shape;return [np.log(np.mean(c[h*i//3:h*(i+1)//3,w*j//3:w*(j+1)//3])+1e-3) for i in range(3) for j in range(3)]
with E(3) as p: V=np.array(list(p.map(one,F)))
bad=0
for i in range(len(F)):
    k=[j for j in range(max(0,i-2),min(len(F),i+3)) if j!=i and abs(F[j]-F[i])<=2];d=V[i]-np.median(V[k],0)
    if np.abs(d).max()>.10: bad+=1;print(F[i],np.round((np.exp(d)-1)*100).astype(int).tolist(),flush=True)
print(s,len(F),'frames, out of line:',bad)

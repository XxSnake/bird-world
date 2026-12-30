"""path.py - the bird's own numbers for part 08: where its eye was and where it looked, every frame of the closing flight, read from the camera records of the finished frames themselves (film/<shot>/raw/space.json)"""
import json,numpy as np
F='/home/user/bird-world/v2/film/';Q={}
for sh,o,a,b in(('flya',-312,0,311),('fly',0,0,204),('rise',0,205,887)):
    J=json.load(open(F+sh+'/raw/space.json'))
    for f in range(a,b+1): q=J[str(f)];Q[f+o]=(q['loc'],q['rot'])
K=sorted(Q);assert K==list(range(-312,888));C=np.array([Q[k][0] for k in K]);R=np.array([Q[k][1] for k in K]);L=C-R[:,:,2]*30.;roll=np.arctan2(R[:,2,0],R[:,2,1]);np.savez('/home/user/bird-world/v2/making/path.npz',t=np.array(K)/24.,cam=C,look=L,roll=roll);v=np.linalg.norm(np.diff(C,axis=0),axis=1)*24;print(len(K),C[0].round(1),C[-1].round(1),'speed',v.min().round(2),v.max().round(1),'largest step between frames',(v/24).max().round(2),'length',(v/24).sum().round(0))

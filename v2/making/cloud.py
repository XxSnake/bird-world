"""cloud.py - the town as the bird's eye measured it: the place in space of every pixel of the trial frames, gathered into one cloud of coloured points"""
import sys;sys.path[:0]=['/home/user/bird-world/v2/tools','/home/user/bird-world/v2/making'];open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,glob
from camera import load,pick
R='/home/user/bird-world/v2/round/';FS=[R+f'k9/b/{i:04d}.exr' for i in map(int,sys.argv[1].split(','))]+[R+q for q in sys.argv[2:]];A=np.array([615949.53,2842661.75])
def vox(P,C,d,out,own):
    """one point in every small cube, the cubes growing with the distance from the road"""
    lv=np.clip(np.round(np.log2(np.maximum(d,1.)/60.)),0,7).astype('i8')
    for l in range(8):
        k=lv==l
        if not k.any(): continue
        z=.16*2.**l;q=np.floor(P[k]/z).astype('i8')+(1<<20);key=(q[:,0]<<42)|(q[:,1]<<21)|q[:,2];_,i=np.unique(key,return_index=True);key=key[i]
        n=~np.isin(key,own[l]);own[l]=np.concatenate([own[l],key[n]]);out.append((P[k][i][n].astype('f4'),C[k][i][n],np.full(n.sum(),l,'u1')))
a=np.radians(22);EX=np.array([np.cos(a),np.sin(a)]);EN=np.array([-np.sin(a),np.cos(a)]);out=[];own=[np.zeros(0,'i8') for _ in range(8)]
for p in FS:
    try: d=load(p)
    except Exception as e: print(p,e);continue
    if 'Position.X' not in d: print('no positions',p);continue
    P=np.stack([d['Position.'+c] for c in 'XYZ'],-1).reshape(-1,3);c=pick(d,'Combined','RGB').reshape(-1,3);ok=(np.abs(P).sum(-1)>1e-6)&np.isfinite(c).all(-1);P,c=P[ok],c[ok];g=np.percentile(c.mean(-1),75);c=c/max(g,1e-4)*.42;c=np.clip(1-np.exp(-1.35*c),0,1)**(1/2.2)
    s,n=P[:,:2]@EX,P[:,:2]@EN;D=np.hypot(np.maximum(np.maximum(-60-s,s-190),0),np.maximum(np.abs(n)-14,0))+np.maximum(P[:,2]-60,0)*.5;vox(P,(c*255).astype('u1'),D+30,out,own);print(p[-13:],sum(len(q[0]) for q in out),flush=True)
P=np.concatenate([q[0] for q in out]);C=np.concatenate([q[1] for q in out]);L=np.concatenate([q[2] for q in out]);np.savez('/home/user/bird-world/v2/making/cloud.npz',P=P,C=C,L=L);print(len(P),np.bincount(L))

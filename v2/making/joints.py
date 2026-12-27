"""joints.py - the bones behind the walkers: joint positions of a few bodies over one stride, for the making-of. Needs the Rocketbox files"""
import sys,os;open('/proc/self/oom_score_adj','w').write('1000');sys.path.insert(0,'/home/user/bird-world/v2/tools')
import numpy as np,glob;import bake_people as b
CAST=[('Female_Adult_01','walk_neutral_01'),('Male_Adult_04','walk_stroll_01'),('Female_Child_01','walk_neutral_01'),('Female_Adult_08','walk_stroll_01'),('Male_Adult_10','walk_neutral_01'),('Female_Adult_14','walk_neutral_01'),('Male_Adult_06','walk_stroll_01'),('Female_Adult_05','walk_neutral_01'),('Male_Child_02','walk_neutral_01'),('Gardener_Male_01','walk_stroll_01'),('Female_Adult_11','walk_stroll_01'),('Male_Adult_12','walk_neutral_01'),('Business_Female_02','walk_neutral_01'),('Male_Adult_17','walk_neutral_01')]
D={};C={}
for nm,c in((n,('f_' if 'Female' in n else 'm_')+w) for n,w in CAST):
    f=glob.glob(b.RB+f'Animations/*/{c}*.fbx');g=glob.glob(b.RB+f'Avatars/*/{nm}/Export/{nm}.fbx')
    if not f or not g: print('missing',nm,c,len(f),len(g),[os.path.basename(x) for x in glob.glob(b.RB+'Animations/*/*walk*')][:12]);continue
    if c not in C: C[c]=b.clip(f[0])
    bd=b.body(g[0]);names,par,R0=bd[:3];n=len(names);cn,G,_=C[c];ix={q:i for i,q in enumerate(cn)};nn=[q.replace('Bip02','Bip01') for q in names];rot0=b.norm(R0[:,:3,:3]);P=np.zeros((len(G),n,3));Q=np.zeros((len(G),n,3,3));pel=next(i for i,q in enumerate(nn) if q.endswith('Pelvis'));hz=R0[pel,2,3]
    for i in range(n):
        j=par[i];off=np.linalg.inv(rot0[j])@(R0[i,:3,3]-R0[j,:3,3]) if j>=0 else R0[i,:3,3]
        Q[:,i]=b.norm(G[:,ix[nn[i]],:3,:3]) if nn[i] in ix else (Q[:,j]@(np.linalg.inv(rot0[j])@rot0[i]) if j>=0 else rot0[i]);P[:,i]=P[:,j]+np.einsum('fij,j->fi',Q[:,j],off) if j>=0 else off
        if i==pel: g_=G[:,ix[nn[i]],:3,3];P[:,i]=g_*(hz/np.median(g_[:,2]))
    keep=[i for i,q in enumerate(nn) if not any(k in q for k in('Finger','Nub','Eye','Jaw','Lip','Brow','Cheek','Tongue','Lid','Mouth','Nose','Masseter','Caninus','lip','Footsteps','Hair','Toe0Nub'))];D[nm+'|'+c]=P.astype('f4');D[nm+'|par']=np.array(par);D[nm+'|keep']=np.array(keep);print(nm,c,P.shape,len(keep),[nn[i] for i in keep][:40])
np.savez('/home/user/bird-world/v2/making/joints.npz',**D)

"""trials.py round shot out.jpg - develop every trial of a round with the shot's look, one row per tag"""
import sys,glob,os,cv2,numpy as np;sys.path.insert(0,'/home/user/bird-world/v2/tools');from camera import *
B='/home/user/bird-world/v2/round/'+sys.argv[1];H=[]
for d in sorted(glob.glob(B+'/*/')):
    P=sorted(glob.glob(d+'*.exr'))
    if P: r=[]; [r.append((lambda k:codec([shoot(lin(p,k.pop('raw',.22),k.pop('speck',False)),seed=int(os.path.basename(p)[:4]),sun=sun_of(p),**k)],crf=24)[0])(look(sys.argv[2]))) for p in P]; H.append(np.hstack(r)); print(d)
w=max(h.shape[1] for h in H);cv2.imwrite(sys.argv[3],np.vstack([np.pad(h,((0,0),(0,w-h.shape[1]),(0,0))) for h in H]),[1,90])

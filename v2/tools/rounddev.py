"""rounddev.py round shot... - develop a round's EXR frames (each with its own grain) to round/<r>/dev/<shot>/%04d.png"""
import sys,glob,os,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools');from camera import *
import glob
from concurrent.futures import ProcessPoolExecutor
B='/home/user/bird-world/v2/round/'+sys.argv[1]
def one(a):
    p,o,n=a;k=look(n);c=lin(p,k.pop('raw',.22),k.pop('speck',False));cv2.imwrite(o,codec([shoot(c,seed=int(os.path.basename(p)[:4]),sun=sun_of(p),**k)],crf=24)[0]);return o
J=[]
for q in sys.argv[2:]:
    n=q;d=f'{B}/dev/{n}';os.makedirs(d,exist_ok=True);J+=[(p,f'{d}/{os.path.basename(p)[:4]}.png',n) for p in sorted(glob.glob(f'{B}/{n}/*.exr'))]
if __name__=='__main__':
    with ProcessPoolExecutor(2) as X: print(len(list(X.map(one,J))),'frames developed')

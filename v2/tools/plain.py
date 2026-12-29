"""plain.py shot a b outdir - developed frames held still (no sway of the head), so they lie exactly on the other layers of the same frames"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools');import cv2,os
cv2.setNumThreads(1);open('/proc/self/oom_score_adj','w').write('1000')
from camera import *
q,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];K=look(q);K['wob']=0;raw=K.pop('raw',0);sp=K.pop('speck',False)
for f in range(a,b+1):
    p=f'film/{q}/{f:04d}.exr';t=f'{o}/{f:04d}.jpg'
    if os.path.exists(t) and not os.getenv('AGAIN'): continue
    cv2.imwrite(t,shoot(lin(p,raw,sp),sun=sun_of(p),seed=f+1000,fr=f,**K),[1,95])

"""crops.py out.jpg cols width  frame.rgb16f:x0,y0,x1,y1 ... - enlarged crops through the film grade"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from view import load,tm
import numpy as np,cv2
o,n,W=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);c=[]
for a in sys.argv[4:]:
    f,b=a.rsplit(':',1);x0,y0,x1,y1=map(int,b.split(','));x=tm(load(f))[y0:y1,x0:x1];c.append(cv2.resize(x,(W,int(x.shape[0]*W/x.shape[1])),interpolation=cv2.INTER_CUBIC))
rows=[]
for i in range(0,len(c),n):
    r=c[i:i+n];h=max(x.shape[0] for x in r);r=[np.pad(x,((0,h-x.shape[0]),(0,0),(0,0))) for x in r]+[np.zeros((h,W,3),'f4')]*(n-len(r));rows.append(np.hstack(r))
cv2.imwrite(o,(np.clip(np.vstack(rows),0,1)*255).astype('u1')[...,::-1])

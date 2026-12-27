"""stabmap.py shot a b out.jpg - per-frame stability, and where in the frame the worst leftovers sit"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from stab import *
s,a,b,o=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];F=frames(s,a,b);E,B,P=measure(F)
print('boil',' '.join(f'{a+1+i}:{v:.2f}' for i,v in enumerate(B)));print('pop',' '.join(f'{a+1+i}:{v:.1f}' for i,v in enumerate(P)))
G=[cv2.cvtColor(f,6).astype('f4') for f in F];h,w=G[0].shape;yy,xx=np.mgrid[0:h,0:w].astype('f4');D=cv2.DISOpticalFlow_create(1);T=[]
for i in np.argsort(-B)[:3]+1:
    R=[]
    for j in(i-1,i+1): fl=D.calc(G[i].astype('u1'),G[j].astype('u1'),None);R.append(cv2.remap(G[j],xx+fl[...,0],yy+fl[...,1],1,borderMode=2))
    d=cv2.GaussianBlur(G[i]-(R[0]+R[1])/2,(0,0),2);T.append(np.hstack([F[i-1],F[i],cv2.cvtColor(np.clip(128+d*8,0,255).astype('u1'),8)]))
    cv2.putText(T[-1],str(a+i),(20,60),0,2,(0,0,255),3)
cv2.imwrite(o,cv2.resize(np.vstack(T),None,fx=.6,fy=.6,interpolation=3))

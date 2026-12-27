"""peek.py k1,k2,... out.jpg [cols] - a few frames of the finished cut, exactly as assemble.py makes them, without making the video"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from assemble import *
J=json.load(open(R+'film/edit.json'));J['_L']=plan(J['shots']);J['_B']=events(J);T=[];n=int(sys.argv[3]) if len(sys.argv)>3 else 5
for k in map(int,sys.argv[1].split(',')):
    f=cv2.resize(frame(J,k),(480,270),interpolation=3);cv2.putText(f,str(k),(8,24),0,.7,(0,0,255),2);T.append(f)
T+=[T[-1]*0]*(-len(T)%n);cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]))

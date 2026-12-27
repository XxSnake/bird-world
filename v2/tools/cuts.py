"""cuts.py video first out.jpg k1,k2,... - contact sheet: seven frames around each cut (film frame numbers; first = film frame at which the video starts)"""
import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]);a=int(sys.argv[2]);T=[]
for k in map(int,sys.argv[4].split(',')):
    r=[]
    for d in(-9,-4,-2,-1,0,1,2,4,9,20):
        c.set(1,k+d-a);ok,f=c.read();f=cv2.resize(f,(480,270),interpolation=3) if ok else np.zeros((270,480,3),'u1');cv2.putText(f,str(k+d),(8,24),0,.7,(0,0,255),2);r.append(f)
    T+=[np.hstack(r[:5]),np.hstack(r[5:])]
cv2.imwrite(sys.argv[3],np.vstack(T))

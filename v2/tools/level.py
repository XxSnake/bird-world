"""level.py shot [KEEP=.2 SG=5 SR=10 ROOM=.018 FAST=1.0] - steadies the head in a finished shot without touching its frames: reads film/<shot>/path.json, writes film/<shot>/level.json, one 3x3 matrix a frame
(picture with width 1), which tools/assemble.py applies when it develops the frame. A turn of the head is a pure rotation, so the picture can be turned back exactly, near and far alike.
Small quick tremble goes, except for the share KEEP; where the bird really turns its head (faster than FAST degrees a frame) nothing is touched."""
import sys,json,math,numpy as np
from scipy.ndimage import gaussian_filter1d as gf,maximum_filter1d as mx
F_='/home/user/bird-world/v2/film/'
def turn(y,p,r):
    f=np.array([math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]);a=np.cross(f,[0,0,1.]);a/=np.linalg.norm(a);u=np.cross(a,f);x=a*math.cos(r)+u*math.sin(r);z=-f;return np.stack([x,np.cross(z,x),z],1)
def angles(R):
    f=-R[:,:,2];yaw=np.unwrap(np.arctan2(f[:,1],f[:,0]));pit=np.arcsin(f[:,2].clip(-1,1));g=np.cross(f,[0,0,1.]);g/=np.linalg.norm(g,axis=1)[:,None];up=np.cross(g,f);return yaw,pit,np.unwrap(np.arctan2((R[:,:,0]*up).sum(1),(R[:,:,0]*g).sum(1)))
def plan(sh,KEEP=.2,SG=5.,SR=10.,ROOM=.018,FAST=1.0):
    J=json.load(open(F_+sh+'/path.json'));T=sorted(int(k) for k in J);R=np.array([J[str(t)]['rot'] for t in T]);L=np.array([J[str(t)]['lens'] for t in T])/36.;y,p,r=angles(R);d=np.degrees(np.hypot(np.gradient(y)*np.cos(p),np.gradient(p)));m=np.clip(gf(mx((d>FAST).astype(float),9),2.)*1.3,0,1)*1.
    s=lambda q,g:-(1-KEEP)*(q-gf(q,g,mode='nearest'))*(1-m);lim=ROOM/L;dy=np.clip(s(y,SG),-lim,lim);dp=np.clip(s(p,SG),-lim*9/16,lim*9/16);dr=np.clip(s(r,SR),-math.radians(2.5),math.radians(2.5));O={};z=1+2*ROOM+.004
    for i,t in enumerate(T):
        A=turn(y[i]+dy[i],p[i]+dp[i],r[i]+dr[i]);f=L[i];K=lambda f:np.array([[f,0,-.5],[0,-f,-9/32.],[0,0,-1.]]);O[t]=(K(f)@R[i].T@A@np.linalg.inv(K(f*z))).round(9).tolist()
    q=lambda a:np.degrees(np.abs(a-gf(a,3.)).max());return O,dict(tremble_before=[round(q(a),2) for a in(y,p,r)],after=[round(q(a+b),2) for a,b in((y,dy),(p,dp),(r,dr))],most_shift=round(float(np.abs(dy*L).max()),4),turning=round(float((m>.5).mean()),2))
_C={}
def apply(x,d,f):
    """x: linear picture of frame f in folder d"""
    import cv2,os
    if d not in _C: q=d+'/level.json';_C[d]=json.load(open(q)) if os.path.exists(q) else {}
    M=_C[d].get(str(f))
    if M is None: return x
    H,W=x.shape[:2];S=np.array([[W,0,-.5],[0,W,-.5],[0,0,1.]]);N=S@np.array(M)@np.linalg.inv(S);y=cv2.warpPerspective(np.sqrt(np.maximum(x,0)).astype('f4'),N,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE);return np.maximum(y,0)**2
if __name__=='__main__':
    V=dict(a.split('=') for a in sys.argv[2:] if '=' in a);O,I=plan(sys.argv[1],**{k:float(v) for k,v in V.items()});json.dump(O,open(F_+sys.argv[1]+'/level.json','w'));print(sys.argv[1],len(O),I)

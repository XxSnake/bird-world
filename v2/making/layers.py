"""layers.py - the same frame five times: lines of the geometry, clay in the sun, the first grains of light, the finished light without mist, the mist, the grade. Called by tools/settle.py while a frame still has everything"""
import sys,os;sys.path[:0]=['/home/user/bird-world/v2/tools']
import numpy as np,cv2,math
M='/home/user/bird-world/v2/making/layers/';INK=np.array([.0085,.010,.0135],'f4');GOLD=np.array([1.,.70,.34],'f4')
def geometry(P,cam,sun):
    """normals from neighbouring positions, taking the nearer side at every edge"""
    P=P.astype('f4');sky=np.abs(P).sum(-1)<1e-6;d=np.where(sky,1e5,np.linalg.norm(P-cam,axis=-1)).astype('f4');k=3 if P.shape[1]>1500 else 2
    def der(ax):
        a=np.roll(P,k,ax)-P;b=P-np.roll(P,-k,ax);da=np.abs(np.roll(d,k,ax)-d);db=np.abs(d-np.roll(d,-k,ax));return np.where((da<db)[...,None],a,b)
    n=np.cross(der(1),der(0));n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;v=P-cam;n=np.where(((n*v).sum(-1)>0)[...,None],-n,n);return n.astype('f4'),d,sky
def tone(x): x=np.maximum(x,0);x=x*(1+x/9.)/(1+x*.62);return np.clip(x,0,1)**(1/2.2)
def make(P,cam,sunv,noisy,lin,exp):
    n,d,sky=geometry(P,cam,sunv);n=np.stack([cv2.bilateralFilter(n[...,i],5,.25,2) for i in range(3)],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9;v=P.reshape(-1,3)[~sky.ravel()][::97].mean(0)-cam;v[2]=0;v/=np.linalg.norm(v);side=np.array([-v[1],v[0],0.]);L_=(-.62*v+.55*side+np.array([0,0,.62])).astype('f4');L_/=np.linalg.norm(L_);nl=np.maximum(n@L_,0)*.8+.2*np.maximum(n@np.array(sunv,'f4'),0);nl=cv2.GaussianBlur(cv2.medianBlur(nl.astype('f4'),5),(0,0),.8);up=cv2.GaussianBlur((.5+.5*n[...,2]).astype('f4'),(0,0),2.);hz=np.where(sky,1.,1-np.exp(-d/2600.))[...,None]
    clay=np.array([.42,.395,.36],'f4')*(nl[...,None]*np.array([2.0,1.7,1.35],'f4')+up[...,None]*np.array([.30,.36,.46],'f4'));clay=clay*(1-hz)+np.array([.030,.036,.048],'f4')*hz;clay=np.where(sky[...,None],INK*1.6,clay)
    # lines: equal heights, spaced wider with distance, and the outline of everything
    s=np.exp2(np.round(np.log2(np.clip(d/110.,.5,64))));z=P[...,2]/s;g=np.maximum(np.abs(np.roll(z,1,0)-z),np.abs(np.roll(z,1,1)-z));fr_=np.abs((z%1.)-.5);ln=np.clip(1.4-(.5-fr_)/np.maximum(g,1e-4),0,1)*(g<.45);l=np.log(d);e=np.maximum(np.abs(np.roll(l,1,0)-l),np.abs(np.roll(l,1,1)-l));ed=np.clip((e-.03)*9,0,1);L=np.where(sky,0,ln*.55+0)*np.exp(-d/6000.)+ed*.8;L=cv2.GaussianBlur(L.astype('f4'),(0,0),.7)*1.3;gl=cv2.GaussianBlur(L,(0,0),7)*.35;wire=INK+(L+gl)[...,None]*GOLD*1.2
    return dict(wire=tone(wire),clay=tone(clay),noisy=tone(noisy*exp*1.1),light=tone(lin*exp*1.1))
def dump(fr,I):
    for k,x in I.items(): os.makedirs(M+k,exist_ok=True);cv2.imwrite(M+f'{k}/{fr:04d}.jpg',(np.clip(x,0,1)*255+.5).astype('u1')[...,::-1],[1,94])

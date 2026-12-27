"""m09.py frames - the name of the film. The whole closing flight, drawn once from above; the eye sinks until the path is a single stroke, and the title stands over it. Then the lids close: the film opens with them"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/making')
from kit import *
DUR=5.
p=np.load(M+'path.npz');C=p['cam'][::2];D=np.stack([C[:,:2]@EX-70,C[:,:2]@EN-0.,C[:,2]-3.],1);r=np.random.default_rng(4);DU=np.stack([r.uniform(-260,260,900),r.uniform(-190,190,900),r.gamma(1.6,9,900)],1);DS=r.random(900)
def frame(f):
    t=f/FPS;a=ease(t,-.4,3.0);el=math.radians(np.interp(a,[0,1],[64,1.2]));az=math.radians(np.interp(a,[0,1],[-128,-90]));d=np.interp(a,[0,1],[330,430]);e=np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)])*d+[0,0,10.];cam=Cam(e,[0,0,np.interp(a,[0,1],[4,56])],38);L=np.zeros((H,W,3),'f4');n=int(len(D)*ease(t,.1,2.3))
    x,y,z=cam(DU)
    for i in range(len(DU)):
        if z[i]>5 and 0<x[i]<W and 0<y[i]<H: k=.16*DS[i]*ease(t,.0,1.)*(1-ease(t,3.9,4.5));cv2.circle(L,(int(x[i]*16),int(y[i]*16)),int(16*(.7+.9*DS[i])),[float(c)*k for c in (1.,.85,.62)],-1,cv2.LINE_AA,4)
    x,y,z=cam(D);v=np.linalg.norm(np.gradient(D,axis=0),axis=1)*12
    for i in range(1,n):
        k=(1.5*math.exp(-(n-i)/26.)*(1-ease(t,2.2,2.8))+.75)*(1-ease(t,4.0,4.6));cv2.line(L,(int(x[i-1]*16),int(y[i-1]*16)),(int(x[i]*16),int(y[i]*16)),[float(c)*k for c in GOLD],2 if v[i]>5 else 3,cv2.LINE_AA,4)
    img=np.clip(INK*3+tone(glow(L,(.7,.5,.32),(2.,9.,34.)))**(1/1.5),0,1).astype('f4');s='小鸟眼中的世界';sz=112;w=sum(font('serif',sz).getlength(c) for c in s)+.22*sz*(len(s)-1);rise(img,s,'serif',sz,W/2-w/2,H*.215,t,1.7,4.65,.22,BONE,1.,.09)
    q='云南 · 大理 · 玉洱路';w=sum(font('sans',28).getlength(c) for c in q)+.35*28*(len(q)-1);rise(img,q,'sans',28,W/2-w/2,H*.215+182,t,2.5,4.55,.35,(214,206,190),.9,.04)
    return img*(1-ease(t,4.55,4.95))
if __name__=='__main__':
    F=sys.argv[1];F=list(range(int(F.split('-')[0]),int(F.split('-')[1])+1)) if '-' in F else [int(q) for q in F.split(',')]
    for f in F: save(sys.argv[2] if len(sys.argv)>2 else 'm09',f,frame(f))

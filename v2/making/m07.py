"""m07.py frames - part 07: the closing flight drawn in space. Cloud: positions of rendered pixels (cloud.py). Path, gaze, focus: the numbers the film itself is flown with (path.py)"""
import sys;sys.path[:0]=['/home/user/bird-world/v2/making','/home/user/bird-world/v2/tools']
from kit import *
from scipy.interpolate import PchipInterpolator
DUR=10.;SH=(108,170,240)
@njit(parallel=True)
def splat(P,C,L,o,f,r,u,k,w,h,fo):
    n=len(P);Z=np.full((h,w),1e9,np.float32);I=np.zeros((h,w,3),np.float32);X=np.empty(n,np.int32);Y=np.empty(n,np.int32);D=np.empty(n,np.float32);S=np.empty(n,np.int8)
    for i in prange(n):
        a,b,c=P[i,0]-o[0],P[i,1]-o[1],P[i,2]-o[2];z=a*f[0]+b*f[1]+c*f[2];D[i]=-1
        if z<1.5: continue
        x=w/2+(a*r[0]+b*r[1]+c*r[2])/z*k;y=h/2-(a*u[0]+b*u[1]+c*u[2])/z*k
        if x<-4 or y<-4 or x>w+3 or y>h+3: continue
        X[i]=int(x);Y[i]=int(y);D[i]=z;S[i]=min(3,int(.62*.16*2.**L[i]*k/z+.35))
    for part in prange(12):                                                                  # every thread owns a band of lines
        y0,y1=part*h//12,(part+1)*h//12
        for i in range(n):
            z=D[i]
            if z<0: continue
            s=S[i];ya,yb=Y[i]-s//2,Y[i]+(s+1)//2
            if yb<y0 or ya>=y1: continue
            fa=math.exp(-z/fo)
            for y in range(max(ya,y0),min(max(yb,ya+1),y1)):
                for x in range(max(X[i]-s//2,0),min(max(X[i]+(s+1)//2,X[i]-s//2+1),w)):
                    if z<Z[y,x]:
                        Z[y,x]=z
                        for c in range(3): I[y,x,c]=C[i,c]*fa
    return I,Z
_G={}
def world():
    if not _G:
        d=np.load(M+'cloud.npz');C=(d['C'].astype('f4')/255)**1.5;g=C.mean(-1,keepdims=True);C=(g+(C-g)*1.15)*np.array([.80,.88,1.04],'f4');_G.update(P=d['P'],C=C.astype('f4'),L=d['L'],p=np.load(M+'path.npz'))
    return _G
def lines(img,Z,cam,P,col,wd,al,hid=.18,glow_=None):
    """a line in space; what the town hides of it is only hinted at"""
    x,y,z=cam(P);al=np.broadcast_to(al,len(P))
    for i in range(len(P)-1):
        if z[i]<.5 or z[i+1]<.5 or al[i]<=.004: continue
        if max(abs(x[i]),abs(x[i+1]))>6000 or max(abs(y[i]),abs(y[i+1]))>6000: continue
        a,b=int(cl(x[i],0,W-1)),int(cl(y[i],0,H-1));v=1. if Z[b,a]>z[i]-.6 else hid;q=float(al[i]*v);cv2.line(img,(int(x[i]*16),int(y[i]*16)),(int(x[i+1]*16),int(y[i+1]*16)),[float(c)*q for c in col],wd,cv2.LINE_AA,4)
FILM=[(t,p) for t,p in ((-10.,'k7/a/0001'),(2.,'k2/a/0046'),(6.8,'k2/a/0158'))]
_I={}
def picture(bt):
    """what the bird sees at that moment: the film's own frame where it is finished, the nearest trial until then"""
    import os,glob
    n=int(round((bt+13.)*24));v=n-312;q=[(f'film/flya/{n:04d}.exr' if n<312 else f'film/fly/{v:04d}.exr' if v<205 else f'film/rise/{v:04d}.exr')]
    p=R+q[0]
    if not os.path.exists(p):
        A=[(int(os.path.basename(g)[:4]),g) for g in glob.glob(R+'round/k9/b/*.exr')+glob.glob(R+'round/k10/b/*.exr')]+[(1-312,R+'round/k7/a/0001.exr'),(46,R+'round/k2/a/0046.exr'),(158,R+'round/k2/a/0158.exr')];p=min(A,key=lambda a:abs(a[0]-v))[1]
    if p not in _I:
        from camera import load,pick
        c=pick(load(p),'Combined','RGB').astype('f4');c=cv2.resize(c,(640,360),interpolation=cv2.INTER_AREA);g=np.percentile(c.mean(-1),70);_I[p]=np.clip(1-np.exp(-1.2*np.maximum(c,0)/max(g,1e-4)*.62),0,1)**(1/2.2)
        if len(_I)>6: _I.pop(next(iter(_I)))
    return _I[p]
KT=np.array([(0,-13.),(.8,-12.),(2.2,-6.),(4.,3.),(5.2,8.7),(6.4,13.),(8.,22.),(9.4,36.2),(10.,36.9)],float);BT=PchipInterpolator(KT[:,0],KT[:,1])
def P2(s,n,z): return np.array([*(s*EX+n*EN),z],float)
# the watcher: seconds, place (along the road, across, height), what it looks at, lens
WK=np.array([(0,214,-26,13, 176,2,4, 26),(1.5,213,-30,16, 170,2,4, 26),(2.6,186,-36,22, 134,2,5, 26),(4.2,104,-46,30, 42,0,6, 25),(6.2,58,-64,44, -26,0,12, 24),(8.2,176,-114,76, 48,0,18, 24),(9.,250,-148,100, 112,0,26, 24),(10.,322,-150,118, 118,0,26, 24)],float);WP=PchipInterpolator(WK[:,0],WK[:,1:])
def frame(f):
    t=f/FPS;G=world();p=G['p'];q=WP(t);cam=Cam(P2(*q[:3]),P2(*q[3:6]),q[6]);bt=float(BT(t));ap=ease(t,0.,1.4)*(1-ease(t,DUR-.4,DUR))
    I,Z=splat(G['P'],G['C'],G['L'],cam.o.astype('f8'),cam.f,cam.r,cam.u,cam.k,W,H,900.);sw=ease(t,.0,2.2);I*=ap*.62;I=I+cv2.GaussianBlur(I,(0,0),2.2)*.35
    T=p['t'];C=p['cam'];LK=p['look'];i=int(np.clip(np.searchsorted(T,bt),1,len(T)-1));u=(bt-T[i-1])/(T[i]-T[i-1]);e=C[i-1]*(1-u)+C[i]*u;g=LK[i-1]*(1-u)+LK[i]*u;d=g-e;d/=np.linalg.norm(d)
    A=np.zeros((H,W,3),'f4');fut=np.arange(i,len(T),3);lines(A,Z,cam,C[fut],GOLD,1,.20*ap)
    past=np.arange(0,i,2);age=(bt-T[past]);lines(A,Z,cam,np.vstack([C[past],e]),GOLD,3,np.append(.45+.75*np.exp(-age/2.5),1.2)*ap,.30)
    # a bead for every quarter second: far apart where it dives, close together where it lingers
    b=np.arange(0,i,6);x,y,z=cam(C[b])
    for j in range(len(b)):
        if z[j]>1 and 0<x[j]<W and 0<y[j]<H: v=1. if Z[int(y[j]),int(x[j])]>z[j]-.6 else .3;cv2.circle(A,(int(x[j]*16),int(y[j]*16)),int(16*np.clip(150/z[j],1.6,4.5)),[float(c)*1.5*v*ap for c in GOLD],-1,cv2.LINE_AA,4)
    # the gaze runs ahead of the body: where the eye rested over the last two seconds
    k=np.arange(max(0,i-60),i,2);D=LK[k]-C[k];D/=np.linalg.norm(D,axis=1)[:,None];lines(A,Z,cam,np.vstack([C[k]+D*16.,e+d*16.]),np.array(SH)/255.,2,np.append(np.linspace(0,.8,len(k)),.8)*ap,.5)
    # the eye itself: a pyramid with the picture it sees, and the plane that is sharp
    rgt=np.cross(d,[0,0,1.]);rgt/=np.linalg.norm(rgt);up=np.cross(rgt,d);far=np.linalg.norm(cam.o-e);dep=np.clip(far*.17,4.,20.);hw=dep*18/22.;hh=hw*9/16.;c4=[e+d*dep+rgt*a*hw+up*b_*hh for a,b_ in((-1,1),(1,1),(1,-1),(-1,-1))]
    for c in c4: lines(A,Z,cam,np.linspace(e,c,14),(1.,.96,.88),1,.8*ap,.55)
    lines(A,Z,cam,np.concatenate([np.linspace(c4[j],c4[(j+1)%4],12) for j in range(4)]),(1.,.96,.88),2,.9*ap,.7)
    fo=14.+60*float(ease(bt/.93,9.5,11.5));fw=fo*18/22.;fh=fw*9/16.;th=np.linspace(0,1,24)
    fc=[e+d*fo+rgt*a*fw+up*b_*fh for a,b_ in((-1,1),(1,1),(1,-1),(-1,-1))];lines(A,Z,cam,np.concatenate([fc[j]*(1-th[:,None])+fc[(j+1)%4]*th[:,None] for j in range(4)]),np.array(SH)/255.,1,.75*ap,.4)
    img=tone((INK*2+I+glow(A,(.7,.5,.3),(2.,8.,26.)))*1.0)**(1/2.2) if False else np.clip(INK*3+tone(I*1.25)**(1/1.25)+tone(glow(A,(.6,.4,.22),(2.,8.,24.))),0,1).astype('f4')
    x,y,z=cam(np.array(c4))
    if (z>.5).all():
        pic=picture(bt);m=cv2.getPerspectiveTransform(np.array([[0,0],[640,0],[640,360],[0,360]],'f4'),np.stack([x,y],1).astype('f4'));w_=cv2.warpPerspective(pic,m,(W,H),flags=cv2.INTER_AREA);a_=cv2.warpPerspective(np.ones((360,640),'f4'),m,(W,H))[...,None]*.92*ap;img=img*(1-a_)+w_*a_
    # its own instruments: speed and height, read off the path
    i0,i1=max(i-3,0),min(i+3,len(T)-1);sp=np.linalg.norm(C[i1]-C[i0])/(T[i1]-T[i0]);gz=C[i][2];xx=W-96-300;k_=ease(t,.8,1.6)*(1-ease(t,DUR-.4,DUR))
    for j,(s_,v_,un) in enumerate((('速度',f'{sp:.1f}','米／秒'),('飞行时刻',f'{max(bt+13,0):.1f}','秒'))):
        yy=92+j*96;put(img,text(s_,'sans',22),xx,yy,(190,186,176),k_);put(img,text(v_,'sans',54),xx+112,yy-22,BONE,k_);put(img,text(un,'sans',22),xx+112+font('sans',54).getlength(v_)+12,yy+4,(190,186,176),k_)
    for j,(c_,s_) in enumerate(((np.array((236,190,112))/255.,'飞过的路，每点四分之一秒'),(np.array(SH)/255.,'视线与焦平面'))): yy=92+2*96+j*38;img[yy+16:yy+19,xx:xx+34]=img[yy+16:yy+19,xx:xx+34]*(1-k_)+np.array(c_,'f4')*k_;put(img,text(s_,'sans',21),xx+48,yy,(214,210,200),k_)
    return caption(img,'08','鸟的飞行',[('先看见，再转身；犹豫、俯冲、停一下，再被风托起来',.6,5.),('整座古城由渲染帧里每个像素的真实位置拼成',5.3,DUR)],t,DUR)
if __name__=='__main__':
    import time
    F=sys.argv[1];F=list(range(int(F.split('-')[0]),int(F.split('-')[1])+1)) if '-' in F else [int(q) for q in F.split(',')]
    for f in F: a=time.time();save(sys.argv[2] if len(sys.argv)>2 else 'm07',f,frame(f));print(f,round(time.time()-a,1),flush=True)

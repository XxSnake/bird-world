"""erode.py - the wall of Cangshan between the 30 m posts of the measured heights: rain is let run down the real slopes until they carry their own gullies (5 m grid).
What comes out never moves the mountain: only the difference to the measured surface is kept (geo/tex/mt_d.png, metres), with how deep a spot lies (mt_c.png) and where snow would lie (mt_s.png)."""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/scene')
import numpy as np,cv2,numba as nb,time
from basin import ground,bil,alb,ndv,X0,Y1,G
B=(-9000.,-7000.,-1000.,9000.);ST=5.
def base():
    x=np.arange(B[0]+ST/2,B[2],ST);y=np.arange(B[3]-ST/2,B[1],-ST);X,Y=np.meshgrid(x,y);return X,Y,ground(X.ravel(),Y.ravel()).reshape(X.shape).astype('f4')
def fract(shape,r,lo,hi):
    """rough ground between two wavelengths (in cells)"""
    o=np.zeros(shape,'f4');w=lo
    while w<=hi: q=cv2.resize(r.normal(size=(int(shape[0]/w)+3,int(shape[1]/w)+3)).astype('f4'),(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC);o+=q*(w**.95);w*=1.9
    return o
@nb.njit(fastmath=True,cache=True)
def rain(h,hard,n,seed,life=70,inertia=.12,cap=5.5,mins=.01,er=.32,dep=.22,evap=.018):
    np.random.seed(seed);H,W=h.shape
    for _ in range(n):
        x=np.random.random()*(W-3)+1;y=np.random.random()*(H-3)+1;dx=0.;dy=0.;v=1.;w=1.;s=0.
        for _ in range(life):
            i=int(y);j=int(x);u=x-j;t=y-i;a=h[i,j];b=h[i,j+1];c=h[i+1,j];d=h[i+1,j+1];gx=(b-a)*(1-t)+(d-c)*t;gy=(c-a)*(1-u)+(d-b)*u;z=a*(1-u)*(1-t)+b*u*(1-t)+c*(1-u)*t+d*u*t
            dx=dx*inertia-gx*(1-inertia);dy=dy*inertia-gy*(1-inertia);l=(dx*dx+dy*dy)**.5
            if l<1e-6: break
            dx/=l;dy/=l;nx=x+dx;ny=y+dy
            if nx<1 or ny<1 or nx>=W-2 or ny>=H-2: break
            i2=int(ny);j2=int(nx);u2=nx-j2;t2=ny-i2;z2=h[i2,j2]*(1-u2)*(1-t2)+h[i2,j2+1]*u2*(1-t2)+h[i2+1,j2]*(1-u2)*t2+h[i2+1,j2+1]*u2*t2;dh=z2-z
            c_=max(-dh/5.,mins)*v*w*cap
            if s>c_ or dh>0:
                q=min(dh,s) if dh>0 else (s-c_)*dep
                s-=q;h[i,j]+=q*(1-u)*(1-t);h[i,j+1]+=q*u*(1-t);h[i+1,j]+=q*(1-u)*t;h[i+1,j+1]+=q*u*t
            else:
                q=min((c_-s)*er*hard[i,j],-dh)
                for a_ in range(-1,3):
                    for b_ in range(-1,3):
                        k=max(0.,1.6-((a_-t)**2+(b_-u)**2)**.5)
                        if 0<=i+a_<H and 0<=j+b_<W: h[i+a_,j+b_]-=q*k/9.6
                s+=q
            v=min((max(v*v-dh*1.2,0.))**.5,6.);w*=1-evap;x=nx;y=ny
def run():
    t=time.time();X,Y,Z=base();r=np.random.default_rng(3);gx,gy=cv2.Sobel(Z,cv2.CV_32F,1,0,ksize=3)/(8*ST),cv2.Sobel(Z,cv2.CV_32F,0,1,ksize=3)/(8*ST);sl=cv2.GaussianBlur(np.hypot(gx,gy),(0,0),8);am=np.clip((sl-.10)/.25,0,1)
    f=fract(Z.shape,r,2.5,40.);f/=f.std();h=(Z+f*3.1*am).astype('f8');hard=np.clip(1+.45*fract(Z.shape,r,8,120)/fract(Z.shape,r,8,120).std(),.25,2.).astype('f8')*np.clip(am+.05,0,1)
    for k in range(3): rain(h,hard,900000,11+k,er=.17,dep=.30);print('rain',k,round(time.time()-t),flush=True)
    h=cv2.GaussianBlur(h.astype('f4'),(0,0),.75);d=h-Z;d-=cv2.GaussianBlur(d,(0,0),16.)*.85;d=np.clip(d,-18,18)*np.clip(am*1.6,0,1);full=Z+d
    c=sum(k*np.clip((cv2.GaussianBlur(full,(0,0),s)-full)/q,-1,1) for s,q,k in((1.3,1.2,.30),(3.,3.,.40),(7.,7.,.40)))
    g2=np.hypot(cv2.Sobel(full,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(full,cv2.CV_32F,0,1,ksize=3))/(8*ST)
    print('detail std',d[am>.5].std(),'crease',np.percentile(c,[5,50,95]),'slope',np.percentile(g2,[50,95]))
    P=G+'tex/';cv2.imwrite(P+'mt_d.png',((d/40+.5)*65535).clip(0,65535).astype('u2'));cv2.imwrite(P+'mt_c.png',((c/2.4+.5)*255).clip(0,255).astype('u1'));cv2.imwrite(P+'mt_g.png',(g2/2.*255).clip(0,255).astype('u1'))
    L=np.array([-.62,-.45,.64]);nx=-cv2.Sobel(full,cv2.CV_32F,1,0,ksize=3)/(8*ST);ny=cv2.Sobel(full,cv2.CV_32F,0,1,ksize=3)/(8*ST);n=1/np.sqrt(nx*nx+ny*ny+1);s=((nx*L[0]+ny*L[1]+L[2])*n).clip(0,1);cv2.imwrite('/tmp/claude-0/s/765087100334/scratchpad/b2/er.jpg',(np.hstack([s,c/2.4+.5])[600:1700]*255).clip(0,255).astype('u1'));print(round(time.time()-t))
if __name__=='__main__': run()

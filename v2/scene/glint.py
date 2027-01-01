"""glint.py - the sparks on the lake, one by one. A path tracer with a few samples and a denoiser turns the glitter of the sun into one soft white sheet; a real lens draws every facet that throws the sun at it as a disc of its aperture.
Where such facets are follows from the light: a point of the water shines when its slope is halfway between eye and sun. How many there are at a place is the wind's work (slope variance, gusts, slicks: the same numbers as the mesh in sea.py).
Each lives for a few hundredths of a second. They are laid into the finished frame through the share of each pixel that sees open water (the AOV 'wet'), so reeds in front hide them."""
import math,os,json,numpy as np
from numba import njit,prange
S_=dict(dens=float(os.environ.get('GD','60')),gain=float(os.environ.get('GG','1.')),mss=.019,near=1.2,far=70.)
@njit(parallel=True,fastmath=True)
def splat(W,H,X,Y,R,F,TX,TY,ap,rd,rr,cut):
    """discs of radius R (px) and light F on a W x H picture; aperture ap (m), barrel: ring of radius rr at rd in front of the lens"""
    nb=16;out=np.zeros((nb,H,W),np.float32);n=len(X)
    for b in prange(nb):
        o=out[b]
        for i in range(b,n,nb):
            r=R[i];x0,y0=X[i],Y[i];ix0,ix1=max(0,int(x0-r-1.5)),min(W-1,int(x0+r+1.5));iy0,iy1=max(0,int(y0-r-1.5)),min(H-1,int(y0+r+1.5))
            for y in range(iy0,iy1+1):
                for x in range(ix0,ix1+1):
                    dx=x+.5-x0;dy=y+.5-y0;d=math.sqrt(dx*dx+dy*dy);a=r+.5-d
                    if a<=0: continue
                    a=min(a,1.)
                    if rr>0 and r>1.5:                                                       # cat's eye towards the edge of the frame
                        px=dx/r*ap+rd*TX[i];py=-dy/r*ap+rd*TY[i];q=(rr-math.sqrt(px*px+py*py))/ap*r+.5
                        if q<=0: continue
                        a*=min(q,1.)
                    e=d/max(r,1.);o[y,x]+=F[i]*a*(.92+.16*e*e*e*e)
    s=np.zeros((H,W),np.float32)
    for y in prange(H):
        for b in range(nb):
            for x in range(W): s[y,x]+=out[b,y,x]
    return s
def smooth(x,a,b): q=np.clip((x-a)/(b-a),0,1);return q*q*(3-2*q)
def layer(W,H,t,cam,foc,stop,lens,sun,level,gust,axis,ring=None,shut=.4,seed=11,fps=24.,fade=None):
    """cam(t) -> place, 3x3 (columns: right, up, back); gust(x,y,t) -> how rough the water is there; axis: (origin, along, across) of the strip of lake that can be seen"""
    C,Rm=cam(t);C=np.array(C,float);O,A,B=axis;dt=.10;k0=int(math.floor(t/dt));L=[];D0=S_['dens'];far,wide=S_['far'],.40
    a0=float((C[:2]-O)@A)+S_['near'];b0=float((C[:2]-O)@B)
    for k in range(k0-4,k0+1):
        r=np.random.default_rng((seed,k&0xffff));la,lb=110.,80.;n=int(D0*2.1*la*lb*dt/.13);xa,xb,u,li,br,tb=(r.random(n).astype('f4') for _ in range(6))
        a=a0+(xa*la-a0)%la;b=b0-lb/2+(xb*lb-(b0-lb/2))%lb;life=.05+.22*li**1.8;age=(t-(k+tb)*dt)/life
        ok=(age>0)&(age<1)&(a-a0<far)&(np.abs(b-b0)<wide*(a-a0)+1.2);L.append(np.stack([q[ok] for q in(a,b,u,np.sin(np.pi*age.clip(0,1)).clip(0,1)**.7,br)],1))
    a,b,u,en,br=np.concatenate(L).T;p=O+a[:,None]*A+b[:,None]*B;X=np.c_[p,np.full(len(p),level)];V=C-X;D=np.linalg.norm(V,axis=1);V/=D[:,None];h=V+sun;h/=np.linalg.norm(h,axis=1,keepdims=True)
    s2=(h[:,0]**2+h[:,1]**2)/h[:,2]**2;gu=gust(p[:,0],p[:,1],t);m2=S_['mss']*(.10+.90*gu**2);P=(np.exp(-s2/m2)+.05*np.exp(-s2/(3.2*m2)))*(S_['mss']/m2)**.5;v=smooth(P*.48,u*.8,u*1.2)*en*(P>.004);ok=v>.02
    X,D,v,br,h,V=(q[ok] for q in(X,D,v,br,h,V));ct=(h*V).sum(1);fr=.02+.98*(1-ct)**5;apt=lens/1000/stop/2;fpx=W*lens/36.
    F=S_['gain']*fr/.06*(.35+2.4*br**3)*v*(8./D)**2;F=F*smooth(D,*fade)*(.10+1.5*br**2) if fade else F;out=np.zeros((H,W),'f4');pr=[]
    for j in(-.5,.5): c,M=cam(t+j*shut/fps);w=(X-np.array(c))@np.array(M);z=np.maximum(-w[:,2],.2);pr.append(np.stack([w[:,0]/z,w[:,1]/z])*fpx)
    trail=np.hypot(*(pr[1]-pr[0])) if len(X) else np.zeros(1);rr_=np.maximum(apt*np.abs(1/foc-1/np.maximum(D,.2))*fpx,1.05);K=int(np.clip(math.ceil(float(np.percentile(trail/rr_,99))/.9),4,40));Ps=[]      # as many steps as it takes for the trail of a spark to be a line and not a row of beads
    for j in range(K):
        c,M=cam(t+((j+.5)/K-.5)*shut/fps);w=(X-np.array(c))@np.array(M);z=-w[:,2];Ps.append((np.where(z>.2,w[:,0]/np.maximum(z,.2),9),np.where(z>.2,w[:,1]/np.maximum(z,.2),9),z))
    for tx,ty,z in Ps:
        R=np.maximum(apt*np.abs(1/foc-1/np.maximum(z,.2))*fpx,1.05);x=W/2+tx*fpx;y=H/2-ty*fpx;ok=(x>-R)&(x<W+R)&(y>-R)&(y<H+R)
        out+=splat(W,H,x[ok],y[ok],R[ok],(F*(17.*W/1280/R)**2)[ok].astype('f4').clip(0,60)/K,tx[ok],ty[ok],apt,*(ring or(0.,0.)),0.)
    return out
class Sparks:
    """hung on a shot (shot.glint): asks the camera for the pixels that see water, and lays the sparks in when a frame is done"""
    def __init__(s,sea,axis,seed=11,fade=None): s.sea,s.axis,s.seed,s.fade=sea,axis,seed,fade
    def open(s,view):
        import bpy
        if 'wet' not in view.aovs: a=view.aovs.add();a.name='wet';a.type='VALUE'
        t=bpy.data.materials['water'].node_tree;n=t.nodes.new('ShaderNodeOutputAOV');n.aov_name='wet';n.inputs['Value'].default_value=1.
    def close(s,p,f,pose,shot,fps=24.):
        import OpenEXR;from lib import SUN;from sea import gusts;q=s.sea;a,e=math.radians(SUN['az']),math.radians(SUN['el']);sun=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)])
        def cam(t): x=t*fps;i=int(math.floor(x));u=x-i;A,B=pose[i],pose[i+1];return A[0]*(1-u)+B[0]*u,A[1]*(1-u)+B[1]*u
        F=OpenEXR.File(p);C=F.parts[0].channels if len(F.parts)==1 else {k:c for g in F.parts for k,c in g.channels.items()};kw=[k for k in C if 'wet' in k];kc=next(k for k in C if 'Combined' in k);c=np.nan_to_num(C[kc].pixels[...,:3].astype('f4'));wet=C[kw[0]].pixels.astype('f4');wet=(wet[...,0] if wet.ndim==3 else wet).clip(0,1);H,W=wet.shape;t=f/fps
        L=layer(W,H,t,cam,*((shot.dof[0](t),shot.dof[1](t) if callable(shot.dof[1]) else shot.dof[1]) if shot.dof else (1e6,22.)),shot.lens,sun,q.level,lambda x,y,t:gusts(x,y,q.wind,t,q.calm,q.con,q.slick),s.axis,shot.ring,shot.shut,s.seed,fps,s.fade)
        import cv2;wet=cv2.GaussianBlur(wet,(0,0),.7);C[kc].pixels=c+(L*wet)[...,None]*np.array((1.,.93,.80),'f4');OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{k:np.ascontiguousarray(v.pixels) for k,v in C.items() if k not in kw}).write(p+'.tmp');os.replace(p+'.tmp',p)

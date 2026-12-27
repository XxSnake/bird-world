"""plaincloth.py - repaint the plain vat-blue length of the atlas: cloudy, uneven dye instead of straight streaks (zaran8 -> zaran9)"""
import numpy as np,cv2
R='/home/user/bird-world/v2/geo/tex/';a=cv2.imread(R+'zaran8.png');W,H,PX=1100,3696,880.;r=np.random.default_rng(77);Y,X=np.mgrid[0:H,0:W].astype('f4')/PX
def nz(cs,o=5,ax=1.,ay=1.):
    q_=np.zeros((H,W),'f4');k=1.
    for i in range(o): q=cs/2**i;m=(max(3,int(W/PX/q/ax)),max(3,int(H/PX/q/ay)));q_+=k*cv2.resize(r.standard_normal(m[::-1]).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC);k*=.58
    return q_/q_.std()
for c,deep in((13,.30),(5,.45)):
    # lifted out of the vat by hand: pools, tide marks where it lay folded, a paler patch, small undyed flecks
    warpx=X+.05*nz(.6,3);tide=np.abs(np.sin(np.pi*(warpx/.46+Y/1.9+.35*nz(.9,3))));tide=np.exp(-(tide/.10)**2)
    dk=deep+.13*nz(.9,6)+.05*nz(.22,5)+.10*tide-.05*np.roll(tide,18,1)+.03*nz(.5,3,.25,1.4);w=np.clip(nz(.035,3)-3.5,0,1)*.6;w=cv2.GaussianBlur(w,(0,0),1.2)
    dk=np.clip(dk,0,1)[...,None];w=w[...,None];ind=np.array([.007,.020,.068])*dk+np.array([.080,.158,.290])*(1-dk);o=ind*(1-w)+np.array([.50,.58,.64])*w;y=(1+.035*np.repeat(r.standard_normal((1,W)),H,0)*np.clip(.5+.5*nz(.4,2),0,1)+.035*np.repeat(r.standard_normal((H,1)),W,1)*np.clip(.5+.5*nz(.4,2),0,1))[...,None];o=o*y
    s=np.where(o<.0031308,o*12.92,1.055*np.maximum(o,1e-5)**(1/2.4)-.055);a[:,c*W:(c+1)*W]=(np.clip(s,0,1)*255).astype('u1')[...,::-1]
cv2.imwrite(R+'zaran9.png',a);cv2.imwrite('/home/user/bird-world/v2/test/z9.jpg',cv2.resize(np.hstack([a[:,13*W:14*W],a[:,5*W:6*W],a[:,W:2*W]]),(660,740),interpolation=3))

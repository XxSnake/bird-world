"""winter.py - it is early December in Dali: the people who came in short sleeves or bare legs get long sleeves cut from their own cloth, or dark tights. Writes <tex>_bodyw_color.png / _normal.png beside the originals"""
import cv2,numpy as np,os
D='/home/user/bird-world/v2/people/tex/'
W=dict(f001='sleeve',f008='sleeve',f019='sleeve',f011='tights',f012='tights',f018='tights',m011='sleeve',m014='sleeve')
for n,what in W.items():
    a=cv2.imread(D+n+'_body_color.png',-1);c=a[...,:3].astype('f4')/255;h,w=c.shape[:2];y,x=np.mgrid[:h,:w]/np.array([h,w]).reshape(2,1,1);H=cv2.cvtColor(c,cv2.COLOR_BGR2HSV);m=(np.abs(H[...,0]-20)<14)&(H[...,1]>.12)&(H[...,1]<.75)&(H[...,2]>.35)&(np.abs(x-.5)>.155)
    m&=(y>.26)&((y<.548)|(what=='tights')) if n[0]=='f' else (y>.26)&(y<.845);m=cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((w//60,)*2,'u1'));m=cv2.dilate(m,np.ones((w//110,)*2,'u1'));m[int(h*.845):]*=n[0]=='f';s=cv2.GaussianBlur(m.astype('f4'),(0,0),w/900)[...,None]
    nf=D+n+'_body_normal.png';N=cv2.imread(nf,-1) if os.path.exists(nf) else None;t=(slice(int(h*.05),int(h*.26)),slice(int(w*.37),int(w*.63)))
    def tile(q): p=cv2.resize(q[t],(w//3,h//3));p=np.vstack([np.hstack([p,p[:,::-1]]),np.hstack([p[::-1],p[::-1,::-1]])]);return np.tile(p,(2,2,1))[:h,:w]
    if what=='sleeve': r=tile(c)
    else: r=np.full_like(c,.052)*(1+.25*np.random.default_rng(3).normal(size=(h,w,1)).clip(-1,1).astype('f4'))
    o=a.copy();o[...,:3]=np.clip((c*(1-s)+r*s)*255,0,255);cv2.imwrite(D+n+'_bodyw_color.png',o)
    if N is not None:
        Q=N.copy();q=N[...,:3].astype('f4');hh,ww=q.shape[:2];S_=cv2.resize(s,(ww,hh))[...,None]
        if (hh,ww)==(h,w) and what=='sleeve': Q[...,:3]=np.clip(q*(1-S_)+tile(q)*S_,0,255);cv2.imwrite(D+n+'_bodyw_normal.png',Q)
        else: cv2.imwrite(D+n+'_bodyw_normal.png',N)
    print(n,what,round(float(m.mean()),3))

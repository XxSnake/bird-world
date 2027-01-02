"""dev.py dir f1,f2.. cols out - contact sheet of studio renders"""
import sys;from kit import *
import OpenEXR
def load(p):
    c=OpenEXR.File(p).channels();a=next(c[k].pixels for k in('RGBA','Combined.RGBA') if k in c) if any(k in c for k in('RGBA','Combined.RGBA')) else np.stack([c[k].pixels for k in 'RGBA'],-1);return a.astype('f4')
def develop(p,exp=1.):
    """studio picture over the ink, a little light spilling from the bright parts"""
    a=load(p).copy();h=p.replace('/m05/','/m05h/')
    if h!=p and os.path.exists(h):                                                        # hands that the dye had caught: their own colour at the brightness they were rendered with (m05.py, HANDS=1)
        e=load(h);a[...,:3]=a[...,:3]*(1-e[...,3:4])+e[...,:3]*(a[...,:3]@np.array([.2126,.7152,.0722],'f4'))[...,None]
    x=np.maximum(a[...,:3],0)*exp+INK*(1-a[...,3:4]);b=cv2.GaussianBlur(np.maximum(x-1.,0),(0,0),x.shape[1]/110);x=x+b*.5+.05*cv2.GaussianBlur(x,(0,0),x.shape[1]/40);x=x*(1+x/9.)/(1+x*.62);return np.clip(x,0,1)**(1/2.2)
if __name__=='__main__':
    d,f,c,o=sys.argv[1:5];c=int(c);I=[cv2.resize(develop(f'{d}/{int(q):04d}.exr'),(960,540),interpolation=cv2.INTER_AREA) for q in f.split(',') if os.path.exists(f'{d}/{int(q):04d}.exr')]
    while len(I)%c: I.append(I[0]*0)
    cv2.imwrite(o,(np.vstack([np.hstack(I[i:i+c]) for i in range(0,len(I),c)])*255).astype('u1')[...,::-1],[1,92])

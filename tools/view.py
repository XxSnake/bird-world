import sys,numpy as np
from PIL import Image
def tm(c,exp=1.0):
    """filmic grade: open shadows, soft shoulder, hue kept in the golds, whites roll off to warm white"""
    c=np.maximum(c*exp*1.55,0).astype('f4')
    l=(c@np.array([.2126,.7152,.0722],'f4'))[...,None]
    w=1-np.exp(-np.maximum(l-.9,0)*.42); c=c*(1-.62*w)+l*.62*w
    toe=.0035; y=(c*(1+c/7.5))/(1+c*.92)            # reinhard-like shoulder
    y=np.clip((y-toe)/(1-toe),0,1)**(1/2.2)
    y=y+(y-.5)*.16*(1-(2*y-1)**2)*1.0               # gentle S
    lum=(y@np.array([.2126,.7152,.0722],'f4'))[...,None]
    y=lum+(y-lum)*1.06
    sh=np.clip(1-lum*2.2,0,1); y=y+sh*np.array([-.004,.001,.012],'f4')
    return np.clip(y,0,1)
def load(f):
    r=open(f,'rb').read(); w,h=np.frombuffer(r[:8],'i4')
    return np.frombuffer(r[8:],'f2' if f.endswith('16f') else 'f4').reshape(h,w,3).astype('f4')
if __name__=='__main__':
    for f in sys.argv[2:]:
        Image.fromarray((tm(load(f),float(sys.argv[1]))*255+.5).astype('u1')).save(f.rsplit('.',1)[0]+'.png')

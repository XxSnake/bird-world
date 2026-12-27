import sys,numpy as np,cv2
sys.path.insert(0,'tools'); from view import tm
r=open('assets/far.pano','rb').read(); w,h=np.frombuffer(r[:8],'i4'); a=np.frombuffer(r[16:],'f4').reshape(h,w,4)
def crop(azc,fov,out,W=1500):
    # azc degrees in local frame (0=+x east down the street, 180=west to Cangshan, 90=north)
    c=((180-azc)/360%1)*w; 
    c=(azc/360+.5)*w; n=int(fov/360*w); ix=(int(c)+n//2-np.arange(n))%w; im=a[:,ix,:3]
    b=(tm(im.astype('f4'),1.0)*255).astype('u1'); s=W/n; cv2.imwrite(out,cv2.resize(b,None,fx=s,fy=s)[...,::-1])
crop(180,80,'out/p_w.png'); crop(0,80,'out/p_e.png'); crop(120,80,'out/p_nw.png')

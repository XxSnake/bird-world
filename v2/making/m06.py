"""m06.py frames - part 06: one shot of the film, taken apart. The same frames in five states, each drawn over the one before by a line of light: geometry, clay, first light, finished light, grade. Pictures: making/layers (tools/pack.py writes them while the film is rendered) and the finished frames"""
import sys;sys.path[:0]=['/home/user/bird-world/v2/making','/home/user/bird-world/v2/tools']
from kit import *
DUR=10.;F0=370                                                                               # the first frame of the film's shot that is shown
ST=[('wire','几何','等高线与轮廓'),('clay','体块','没有颜色，只有形'),('noisy','光线','每个像素 8 条光路，带噪点'),('light','聚光','前后九帧的光路借来叠在一起，再轻轻去噪'),('final','镜头','光晕、暗角、颗粒、胶片的颜色')]
AT=[.0,1.9,3.5,4.9,6.5]
_C={}
def pic(k,f):
    p=M+f'layers/{k}/{f:04d}.jpg'
    if k=='final' and not os.path.exists(p): p=R+f'film/dev/rise/{f:04d}.jpg'
    a=cv2.imread(p)[...,::-1].astype('f4')/255;return a if a.shape[1]==W else cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
def frame(f):
    t=f/FPS;n=F0+f;k0=ease(t,0.,.7)*(1-ease(t,DUR-.35,DUR));i=max(j for j in range(5) if t>=AT[j]);img=pic(ST[i][0],n);u=(t-AT[i])/1.15
    if i and u<1.12:                                                                         # the new state comes in behind a slanting line of light
        old=pic(ST[i-1][0],n);yy,xx=np.mgrid[0:H,0:W].astype('f4');e=u*u*(3-2*u) if u<1 else 1.;x=-260+(W+520)*(e if u<1 else 1+(u-1)*2);d=x-(xx+(yy-H/2)*.28);m=cl(d/3+.5)[...,None];img=old*(1-m)+img*m;g=(np.exp(-np.abs(d)/2.2)*.9+np.exp(-np.abs(d)/34.)*.22)[...,None]*np.array([1.,.80,.50],'f4')*(1-ease(u,1.,1.12));img=1-(1-np.clip(img,0,1))*(1-np.clip(g,0,1))
    img=(img*k0).astype('f4');y=H-236
    img[:260]*=1-np.linspace(1,0,260,dtype='f4')[:,None,None]**1.4*(np.clip((np.arange(W,dtype='f4')[None,:,None]-560)/600,0,1)*(1-ease(t,AT[4]+.1,AT[4]+1.2))*.84+.5*ease(t,AT[4]+.1,AT[4]+1.2)*(1-ease(t,8.3,9.1)))*ease(t,.4,1.)
    # which state it is: five marks, the present one bright
    for j,(k,a,b) in enumerate(ST):
        on=j==i;al=(1. if on else .68)*ease(t,.4,1.)*(1-ease(t,8.2,8.8));x=W-96-5*132+j*132;yb=74;img[yb:yb+2,x:x+112]=img[yb:yb+2,x:x+112]*(1-al)+np.array((236,184,104) if on else (200,196,188),'f4')/255*al;q=text(a,'sans',26);put(img,q*1.,x+1,yb+13,(0,0,0),al*.55);put(img,q,x,yb+12,BONE,al)
    return caption(img,'07','光与镜头',[(ST[j][2],AT[j]+(.6 if j==0 else .45),AT[j+1]+.25 if j<4 else DUR) for j in range(5)],t,DUR)
if __name__=='__main__':
    F=sys.argv[1];F=list(range(int(F.split('-')[0]),int(F.split('-')[1])+1)) if '-' in F else [int(q) for q in F.split(',')];o=sys.argv[2] if len(sys.argv)>2 else 'm06'
    if len(sys.argv)>3: pic_=pic;pic=lambda k,f:pic_(k,int(sys.argv[3]))                      # one frame stands for all: a look before the film is there
    for f in F: save(o,f,frame(f))

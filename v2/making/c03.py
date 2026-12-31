"""c03.py - parts 03, 04, 05: type, dimension lines and counters over the studio renders. c03.py part first-last"""
import sys,json;sys.path[:0]=['/home/user/bird-world/v2/making','/home/user/bird-world/v2/tools']
from kit import *
from dev import develop
import tally,os
N_=tally.read('rise')[0]                                                                  # counted in the scene the film is rendered from
AU=(236,184,104)
def ramp(t,a,b,c,d): return ease(t,a,b)*(1-ease(t,c,d))
def seg(img,p,q,al,wd=1,col=AU):
    """a thin line, alpha blended"""
    if al<=.003: return
    m=np.zeros(img.shape[:2],'f4');cv2.line(m,(int(p[0]*16),int(p[1]*16)),(int(q[0]*16),int(q[1]*16)),1.,wd,cv2.LINE_AA,4);x0,x1=sorted((int(p[0]),int(q[0])));y0,y1=sorted((int(p[1]),int(q[1])));s=(slice(max(y0-3,0),max(y1+4,0)),slice(max(x0-3,0),max(x1+4,0)));img[s]=img[s]*(1-m[s][...,None]*al)+np.array(col,'f4')/255*m[s][...,None]*al
def dim(img,cam,a,b,s,k,off=(0,0),side=1,size=26,at=.5):
    """a dimension: the line grows from the middle, ticks at its ends, the figure beside it"""
    if k<=0: return
    x,y,z=cam(np.array([a,b]))
    if (z<.05).any(): return
    p,q=np.array([x[0],y[0]])+off,np.array([x[1],y[1]])+off;m=(p+q)/2;u=(q-p)/max(1e-6,np.linalg.norm(q-p));n=np.array([-u[1],u[0]]);g=out(k,0,1);p_,q_=m+(p-m)*g,m+(q-m)*g;seg(img,p_,q_,.95*min(1,k*3),2)
    for e in(p_,q_): seg(img,e-n*9,e+n*9,.95*min(1,k*3),2)
    f=font('sans',size);w=f.getlength(s);o=p+(q-p)*at+n*side*(26 if abs(u[0])>.7 else 22);put(img,text(s,'sans',size),o[0]-(w/2 if abs(u[0])>.7 else (0 if n[0]*side>0 else w)),o[1]-size*.8,BONE,ease(k,.35,.9))
def lead(img,cam,a,s,k,d=(90,-70),size=26,sub=None):
    """a leader: a point, a slanting line, the word on a shelf"""
    x,y,z=cam(np.array([a]))
    if k<=0 or z[0]<.05: return
    p=np.array([x[0],y[0]]);q=p+np.array(d)*out(k,0,.6);cv2.circle(img,(int(p[0]),int(p[1])),5,[c/255 for c in AU],-1,cv2.LINE_AA) if k>.02 else None;seg(img,p,q,.95*min(1,k*4),2);f=font('sans',size);w=f.getlength(s)+8;sg=1 if d[0]>0 else -1;seg(img,q,q+np.array([sg*w*ease(k,.4,.9),0]),.95*ease(k,.35,.6),2);put(img,text(s,'sans',size),q[0]+(4 if sg>0 else -w+4),q[1]-size*1.45,BONE,ease(k,.5,1.))
    if sub: put(img,text(sub,'sans',20),q[0]+(4 if sg>0 else -w+4),q[1]+6,(200,196,188),ease(k,.6,1.))
def count(img,v,un,t,k,label,left=False):
    if left: w=font('sans',64).getlength(f'{v:,}');put(img,text(f'{v:,}','sans',64),98,64,BONE,k);put(img,text(un,'sans',24),98+w+14,104,(200,196,188),k);put(img,text(label,'sans',22),100,150,(200,196,188),k);return
    x=W-96-font('sans',64).getlength(f'{v:,}')-font('sans',24).getlength(un)-14;put(img,text(f'{v:,}','sans',64),x,64,BONE,k);put(img,text(un,'sans',24),W-96-font('sans',24).getlength(un),104,(200,196,188),k);put(img,text(label,'sans',22),W-96-font('sans',22).getlength(label),150,(200,196,188),k)
W3=lambda s,n,z:np.array([*(s*EX+n*EN),z],float)
def base(d,f,exp=1.):
    p=lambda q:R+f'making/r/{d}/{q:04d}.exr'
    if not os.path.exists(p(f)) and os.path.exists(p(f-1)) and os.path.exists(p(f+1)): return tween(base(d,f-1,exp),base(d,f+1,exp))
    a=develop(p(f),exp).astype('f4');a=a/255 if a.max()>2 else a
    return a if a.shape[1]==W else cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC)
def tween(a,b):
    """the frame half way between two rendered ones (sections 04 and 05 are rendered on twos): everything is followed along its own motion, from both sides"""
    g=lambda q:cv2.cvtColor((np.clip(cv2.resize(q,(W//2,H//2),interpolation=cv2.INTER_AREA),0,1)*255).astype('u1'),cv2.COLOR_BGR2GRAY);d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);A,B=g(a),g(b);up=lambda q:cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR)*2
    F,G=up(d.calc(A,B,None)),up(d.calc(B,A,None));yy,xx=np.mgrid[0:H,0:W].astype('f4');wp=lambda i,fl:cv2.remap(i,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);p,q=wp(a,-.5*F),wp(b,-.5*G)
    ea=np.linalg.norm(F+cv2.remap(G,xx+F[...,0],yy+F[...,1],cv2.INTER_LINEAR),axis=2);eb=np.linalg.norm(G+cv2.remap(F,xx+G[...,0],yy+G[...,1],cv2.INTER_LINEAR),axis=2);u,v=[np.exp(-(wp(e,-.5*f_)/3.)**2)+.02 for e,f_ in((ea,F),(eb,G))];return (p*u[...,None]+q*v[...,None])/(u+v)[...,None]
class Notes(dict):
    def __missing__(s,k):
        mid=lambda x,y:type(x)(mid(i,j) for i,j in zip(x,y)) if isinstance(x,(list,tuple)) else (x+y)/2 if isinstance(x,float) else (x+y)//2 if isinstance(x,int) and not isinstance(x,bool) else x
        a,b=dict.get(s,str(int(k)-1)),dict.get(s,str(int(k)+1))
        if a is None or b is None: raise KeyError(k)
        return {q:mid(a[q],b[q]) if q in b else a[q] for q in a}
_N={}
def notes(d):
    if d not in _N: _N[d]=Notes(json.load(open(R+f'making/r/{d}/cam.json')))
    return _N[d]
D3A,D3B=7.4,4.6
def p03(f):
    t=f/FPS;A=t<D3A;d,g=('m03a',f) if A else ('m03b',f-int(round(D3A*FPS)));img=base(d,g,1. if A else 1+.55*ease(g/FPS,3.1,4.3));c=notes(d)[str(g)];cam=Cam(c['loc'],c['to'],c['lens'])
    if A:
        count(img,c['tiles'],'片',t,ramp(t,1.3,1.9,6.9,7.3),'已落下的瓦')
        k=ramp(t,3.5,4.6,5.3,5.6)
        dim(img,cam,W3(-6.2,6.3,.1),W3(6.2,6.3,.1),'正房面阔 12.4 米',k,(0,26),1) if k>0 else None
        lead(img,cam,W3(0,-7.65,4.6),'照壁',ramp(t,5.0,5.9,6.9,7.3),(430,170),sub='把夕阳折回院子');lead(img,cam,W3(-3.,9.,7.35),'正房',ramp(t,4.8,5.7,6.9,7.3),(-250,-26));lead(img,cam,W3(-9.6,0.,6.2),'厢房',ramp(t,5.2,6.1,6.9,7.3),(-90,-70))
    else:
        u=t-D3A;count(img,c['tiles'],'片',t,ramp(u,.9,1.4,4.1,4.4),'城楼上的瓦',True);k=ramp(u,1.7,2.8,4.1,4.4);top=c['top'];s1=6.5
        dim(img,cam,W3(s1,c['n1']+7.5,0.),W3(s1,c['n1']+7.5,top),f'通高 {top:.1f} 米',k,(0,0),1,at=.8)
    if t<.35 or abs(t-D3A)<.16: k=ease(t,0.,.35) if t<1 else abs(t-D3A)/.16;img=img*k
    return caption(img.astype('f4'),'03','一砖一瓦',[('一片瓦、一面坡、一座院子',.6,3.9),('三坊一照壁：白族人家的院子',4.1,7.3),(f'苍山门照着实景照片砌起来：正面 {N_["bricks"]:,} 块砖石',7.7,D3A+D3B)],t,D3A+D3B)
D4=10.
def p04(f):
    t=f/FPS;img=base('m04',f)*ease(t,0.,.4)*(1-ease(t,D4-.3,D4));c=notes('m04')[str(f)]
    if 'leaves' in c and t>2.2: count(img,int(c["leaves"]),'片',t,ramp(t,2.6,3.2,9.4,9.8),'画面里的叶子')
    return caption(img.astype('f4'),'04','一片叶子',[('先长出一片叶子的脉络',.6,3.2),('叶成枝，枝成树',3.4,6.4),(f'树成一条街：最密的一棵银杏，长着 {N_["leaves_max"]:,} 片叶子',6.6,D4)],t,D4)
D5=10.
def p05(f):
    t=f/FPS;img=base('m05',f)*ease(t,0.,.4)*(1-ease(t,D5-.3,D5))
    return caption(img.astype('f4'),'05','一街的人',[('先学会走路：每个人都有自己的步子',.6,3.),('再有身体',3.2,5.2),(f'最后是衣服、背篓、草帽和白族头饰；结尾镜头里走着 {N_["people"]} 个人',5.4,D5)],t,D5,'人物：Microsoft Rocketbox · 服饰与配件为自制')
if __name__=='__main__':
    p,F=sys.argv[1:3];F=list(range(int(F.split('-')[0]),int(F.split('-')[1])+1)) if '-' in F else [int(q) for q in F.split(',')]
    for f in F: save('m'+p,f,dict([('03',p03),('04',p04),('05',p05)])[p](f))

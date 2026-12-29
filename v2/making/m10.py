"""m10.py frames - part 06: the count. The closing flight runs backwards, from high above the town down to the gate; whatever is counted lights up where it really stands, far things first, and the number runs with it.
Numbers and places: making/tally.py (written down by the scene that is rendered). What hides a point: making/depth (tools/finish.py)"""
import sys,json;sys.path[:0]=['/home/user/bird-world/v2/making','/home/user/bird-world/v2/tools']
from kit import *
import tally
from scipy.interpolate import PchipInterpolator
DUR=14.;NO='06'
N,WH=tally.read('rise')
SP={}
for p_ in(R+'round/n1/o3/space.json',R+'film/rise/raw/space.json'): SP.update(json.load(open(p_)) if os.path.exists(p_) else {})      # trials first, the final flight over them (the same flight)
KN=PchipInterpolator([0.,3.3,5.2,6.4,8.4,9.6,11.2,DUR],[884,812,735,680,590,548,512,486])
GRN,BLU,SAN,GLD,RED,WRM=[np.array(c,'f4') for c in((.50,.95,.42),(.42,.66,1.),(1.,.86,.66),(1.,.66,.16),(1.,.30,.16),(1.,.93,.84))]
def order(P,far=True):
    """from the outskirts towards the gate"""
    d=np.hypot(P[:,0],P[:,1])*np.random.default_rng(4).uniform(.86,1.14,len(P));i=np.argsort(-d if far else d);return i
def roofs():
    """every roof as the outline of its eaves, drawn in points"""
    A=np.concatenate(WH['houses']);A=A[A[:,2]<900];rk=np.empty(len(A));rk[order(A)]=np.arange(len(A))/len(A);out_=[];w=[]
    q=np.array([(-1,-1),(1,-1),(1,1),(-1,1)],float);c,s=np.cos(A[:,3]),np.sin(A[:,3]);X=A[:,None,0]+q[:,0]*A[:,4:5]*c[:,None]-q[:,1]*A[:,5:6]*s[:,None];Y=A[:,None,1]+q[:,0]*A[:,4:5]*s[:,None]+q[:,1]*A[:,5:6]*c[:,None]
    for j in range(4):
        k=(j+1)%4;l=np.hypot(X[:,k]-X[:,j],Y[:,k]-Y[:,j]);near=np.hypot(A[:,0],A[:,1])
        for sel,st in((near<420,.22),((near>=420)&(near<1100),.6),(near>=1100,1.6)):
            i=np.where(sel)[0];n=np.maximum(2,(l[i]/st).astype(int));o=np.repeat(i,n);t=(np.arange(len(o))-np.repeat(np.cumsum(n)-n,n)+.5)/np.repeat(n,n);out_.append(np.c_[X[o,j]*(1-t)+X[o,k]*t,Y[o,j]*(1-t)+Y[o,k]*t,A[o,2]+.25]);w.append(rk[o])
    return np.concatenate(out_).astype('f4'),np.concatenate(w).astype('f4')
def cat(P,lift): i=order(P);rk=np.empty(len(P),'f4');rk[i]=np.arange(len(P))/len(P);Q=P[:,:3].astype('f4').copy();Q[:,2]+=lift;return Q,rk
def crowns(m=700):
    """the ginkgos' crowns, as sparks in the leaves"""
    r=np.random.default_rng(8);G=WH['ginkgo'][order(WH['ginkgo'])];d=r.normal(size=(len(G)*m,3));d/=np.linalg.norm(d,axis=1)[:,None];d*=r.random((len(d),1))**.33*np.array([2.3,2.3,3.8]);Q=np.repeat(G,m,0)+d+np.array([0,0,6.6]);return Q.astype('f4'),((np.repeat(np.arange(len(G)),m)+r.random(len(Q))*3)/(len(G)+3)).astype('f4')
_C=[]
def cats():
    """points, rank, colour, size in the world (m), leeway behind what hides it (m), from, to, number, unit, name"""
    if not _C:
        h,hr=roofs();T=[('trees',*cat(WH['trees'],4.5),GRN,1.5,13.,.7,3.5,N['trees'],'棵','树'),('houses',h,hr,BLU,.12,1.6,3.3,5.3,N['houses'],'栋','房子'),('heaters',*cat(WH['heaters'],1.),WRM,.8,2.5,5.1,6.5,N['heaters'],'台','屋顶太阳能'),('tiles',*cat(WH['tiles'],.15),SAN,.30,.9,6.3,8.5,N['tiles'],'片','瓦'),('cars',*cat(WH['cars'],1.2),RED,1.3,3.,8.3,9.5,N['cars'],'辆','车'),('leaves',*crowns(),GLD,.22,5.,9.3,11.,N['leaves'],'片',f'银杏叶，长在 {N["ginkgo"]} 棵树上')]
        _C.extend(T)
    return _C
@njit(parallel=True,fastmath=True)
def lay(P,rk,pr,rest,o,f,r,u,k,w,h,Z,size,slack,I):
    """light for every point that has been counted: a flash as it is counted, a steady glow after"""
    n=len(P);B=np.zeros((12,h,w),np.float32)
    for c in prange(12):
        for i in range(c,n,12):
            if rk[i]>pr: continue
            a,b,e=P[i,0]-o[0],P[i,1]-o[1],P[i,2]-o[2];z=a*f[0]+b*f[1]+e*f[2]
            if z<2.: continue
            x=w/2+(a*r[0]+b*r[1]+e*r[2])/z*k;y=h/2-(a*u[0]+b*u[1]+e*u[2])/z*k
            if x<1 or y<1 or x>=w-1 or y>=h-1: continue
            if math.sqrt(a*a+b*b+e*e)>Z[int(y),int(x)]*1.012+slack: continue
            s=min(size*k/z,5.);g=rest+(1-rest)*math.exp(-(pr-rk[i])/.05);v=g*min(1.,max(.16,s*s));m=int(min(3.,s*.5));ix,iy=int(x),int(y)
            for q in range(max(0,iy-m),min(h,iy+m+1)):
                for p in range(max(0,ix-m),min(w,ix+m+1)): B[c,q,p]+=v*(1. if m==0 else math.exp(-((q-iy)**2+(p-ix)**2)/(.6*m*m+.4)))
    for y in prange(h):
        for x in range(w):
            for c in range(12): I[y,x]+=B[c,y,x]
def back(n):
    """the film's own frame, turned down to a night plate"""
    p=R+f'film/rise/{n:04d}.exr'
    if not os.path.exists(p): A=[int(q[:4]) for q in os.listdir(R+'round/n1/o3x') if q.endswith('.exr')];p=R+f'round/n1/o3x/{min(A,key=lambda a:abs(a-n)):04d}.exr'
    from camera import load,pick
    c=np.maximum(pick(load(p),'Combined','RGB').astype('f4'),0);c=cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC);g=np.percentile(c.mean(-1),70);c=np.clip(1-np.exp(-1.15*c/max(g,1e-4)*.62),0,1);y=c@np.array([.25,.62,.13],'f4');return np.clip(y[...,None]+(c-y[...,None])*.35,0,1)*np.array([.80,.92,1.12],'f4')
def far_(n):
    p=M+f'depth/{n:04d}.npz'
    return cv2.resize(np.load(p)['z'].astype('f4'),(W,H),interpolation=cv2.INTER_NEAREST) if os.path.exists(p) else np.full((H,W),1e9,'f4')
def num(img,v,un,label,y,k,big=True):
    s=f'{v:,}';a,b=(76,26) if big else (30,18);w=font('sans',a).getlength(s);uw=font('sans',b).getlength(un);x=W-96-uw-14-w;put(img,text(s,'sans',a),x+2,y+2,(0,0,0),k*.5);put(img,text(s,'sans',a),x,y,BONE,k);put(img,text(un,'sans',b),W-96-uw,y+(a-b)*.98,(214,210,200),k)
    lw=font('sans',24 if big else 20).getlength(label);put(img,text(label,'sans',24 if big else 20),(W-96-lw) if big else x-lw-20,y+(112 if big else 9),(236,184,104) if big else (190,186,176),k)
def frame(f):
    t=f/FPS;n=int(round(float(KN(t))));q=SP[str(n)] if str(n) in SP else SP[str(min((int(j) for j in SP if j.isdigit()),key=lambda j:abs(j-n)))];Rm=np.array(q['rot']);o=np.array(q['loc']);r,u,fw=Rm[:,0],Rm[:,1],-Rm[:,2];k=SP['lens']/36.*W;Z=far_(n);ap=ease(t,0.,.7)*(1-ease(t,DUR-.4,DUR))
    fin=ease(t,11.2,12.);bg=back(n)*(.30+.18*fin);A=np.zeros((H,W,3),'f4')
    for nm,P,rk,col,size,slack,a,b,v,un,lb in cats():
        pr=float(ease(t,a,b-.25))
        if t<a: continue
        rest=.55*(1-ease(t,b,b+.8))+.07+.38*fin;I=np.zeros((H,W),'f4');lay(P,rk,pr*1.0001,rest,o,fw,r,u,k,W,H,Z,size,slack,I);A+=np.minimum(I,2.6)[...,None]*col
    img=np.clip(bg**(1/1.6)*.92+tone(glow(A,(.55,.32,.16),(2.,7.,22.))*1.05),0,1).astype('f4');img*=ap;m=np.clip((np.arange(W,dtype='f4')-1080)/560,0,1)[None,:,None]*np.clip(1-(np.arange(H,dtype='f4')-430-170*fin)/330,0,1)[:,None,None];img*=1-(.58+.26*fin)*m*ap
    # the ledger: what is being counted, large; what has been counted, below
    C=cats();i=max([j for j in range(len(C)) if t>=C[j][6]] or [0]);done_=[j for j in range(len(C)) if t>=C[j][7]-.02 and j<i or fin>0]
    if t<11.3:
        a,b,v,un,lb=C[i][6:];num(img,int(round(v*float(ease(t,a,b-.25)))),un,lb,60,ease(t,a,a+.25)*(1-ease(t,11.0,11.3)) if i==len(C)-1 else ease(t,a,a+.25)*(1-ease(t,C[i+1][6]-.15,C[i+1][6])))
    else: s=float(ease(t,11.3,12.7));num(img,round(N['faces']/1e8*s,1),'亿个多边形','全部摆开以后，这个镜头里一共有',60,ease(t,11.3,11.6)*ap)
    for row,j in enumerate(reversed(range(i if t<11.3 else len(C)))): num(img,C[j][8],C[j][9],C[j][10],236+row*46,.85*ap*ease(t,C[j+1][6] if j+1<len(C) else 11.3,(C[j+1][6] if j+1<len(C) else 11.3)+.35),False)
    e=ease(t,11.9,12.5)*ap;s_=f'同一个模型反复摆放，每摆一次算一次；不重复的有 {N["faces_once"]/1e4:,.0f} 万个';put(img,text(s_,'sans',20),W-96-font('sans',20).getlength(s_),236+len(C)*46+18,(190,186,176),e*.9)
    return caption(img,NO,'清点',[('从高空倒着飞回来，把结尾这个镜头里的东西数一遍',.6,4.6),('远处的山林、街巷，到屋顶上的每一片瓦',4.9,8.9),('亮点标出的，是它们在场景里的真实位置',9.2,DUR)],t,DUR,'数字由正式渲染用的场景文件逐项统计')
if __name__=='__main__':
    import time
    F=sys.argv[1];F=list(range(int(F.split('-')[0]),int(F.split('-')[1])+1)) if '-' in F else [int(q) for q in F.split(',')]
    for f in F: a=time.time();save(sys.argv[2] if len(sys.argv)>2 else 'm10',f,frame(f));print(f,round(time.time()-a,1),flush=True)

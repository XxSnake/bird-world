"""m01.py frames [scale] - parts 01 and 02: the surveyed lines grow out of the gate, the relief lifts them, a sheet of light turns clay into country. 17 s, one camera move"""
import sys;from kit import *
import pickle
A1,B0,DUR=8.0,8.0,17.0
def lines():
    p=M+'lines.npz'
    if not os.path.exists(p):
        import shapely
        g=shapely.from_wkb(np.load(R+'geo/b_wkb.npy',allow_pickle=True));c,i=shapely.get_coordinates(g,return_index=True);k=i[1:]==i[:-1];s=np.concatenate([c[:-1][k],c[1:][k]],1).astype('f4');cen=np.stack([shapely.get_x(shapely.centroid(g)),shapely.get_y(shapely.centroid(g))],1)
        r=pickle.load(open(R+'geo/roads.pkl','rb'));a=[];w=[];big={'trunk':3.,'primary':2.6,'secondary':2.2,'tertiary':1.7,'standard_gauge':1.5,'residential':1.1,'pedestrian':1.3}
        for n,_,q in r:
            for u,v in zip(q[:-1],q[1:]):
                m=max(1,int(np.hypot(*(v-u))/60));t=np.linspace(0,1,m+1)[:,None];z=u+(v-u)*t;a.append(np.concatenate([z[:-1],z[1:]],1));w+=[big.get(n,.7)]*m
        np.savez(p,b=s,cen=cen.astype('f4'),r=np.concatenate(a).astype('f4'),w=np.array(w,'f4'))
    return np.load(p)
D=lines();Z=dem();ZM=float(Z.max());B,RD,RW,CEN=D['b'],D['r'],D['w'],D['cen'];z_=lambda q:np.stack([bil(Z,q[:,0],q[:,1]),bil(Z,q[:,2],q[:,3])],1);BZ,RZ=z_(B)+2,z_(RD)+3;dist=lambda q:np.hypot((q[:,0]+q[:,2])/2,(q[:,1]+q[:,3])/2);BD,RDD=dist(B),dist(RD);CD=np.sort(np.hypot(*CEN.T))
SUN=(lambda a,e:np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]))(math.radians(128),math.radians(24))
def camera(t):
    e=ease(t,.4,12.5);d=math.exp(np.interp(ease(t,.2,9.5),[0,1],[math.log(520),math.log(15500)]))*(1+.06*ease(t,9.5,17.));el=math.radians(np.interp(ease(t,1.2,10.5),[0,1],[86,27])-12.*ease(t,9.5,17.));az=AX+math.radians(-30*ease(t,1.5,12.)-43*ease(t,7.5,17.));tg=np.array([-2600.,300.,500.])*ease(t,2.,10.)+np.array([2300.,3600.,0.])*ease(t,8.,17.);return Cam(tg+d*np.array([math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)]),tg,34)
def draw(cam,q,z,k,lev,L,sc):
    """segments as light: long ones as lines, those smaller than a pixel as the light they would give"""
    h,w=L.shape;x0,y0,a=cam(np.c_[q[:,:2],z[:,0]*k]);x1,y1,b=cam(np.c_[q[:,2:],z[:,1]*k]);x0,y0,x1,y1=[v*sc for v in(x0,y0,x1,y1)];ok=(a>5)&(b>5)&(np.maximum(x0,x1)>-20)&(np.minimum(x0,x1)<w+20)&(np.maximum(y0,y1)>-20)&(np.minimum(y0,y1)<h+20)&(lev>.004);l=np.hypot(x1-x0,y1-y0);lg=ok&(l>1.6)&(l<4000);sm=ok&~(l>1.6)
    if sm.any(): xi=((x0+x1)/2)[sm].astype(int).clip(0,w-1);yi=((y0+y1)/2)[sm].astype(int).clip(0,h-1);L+=np.bincount(yi*w+xi,weights=(lev*np.maximum(l,.10))[sm],minlength=w*h).reshape(h,w).astype('f4')*.8
    if lg.any():
        P=np.stack([np.stack([x0,y0],1),np.stack([x1,y1],1)],1)[lg];v=lev[lg];e=np.array([.004,.10,.2,.35,.6,1.,1.8,3.2,1e9])
        for i in range(8):
            m=(v>=e[i])&(v<e[i+1])
            if m.any(): c=np.zeros((h,w),'u1');cv2.polylines(c,list((P[m]*16).round().astype('i4')),False,255,1,cv2.LINE_AA,4);L+=c.astype('f4')/255*float(v[m].mean())
    return L
ALB=None
def frame(t,f,sc=1.):
    global ALB
    w,h=int(W*sc),int(H*sc);c=camera(t);k=float(ease(t,8.2,11.6)**1.15);Rf=60*math.exp(ease(t,.3,7.4)*math.log(320));img=np.tile(INK,(h,w,1)).astype('f4');fade=1-.72*ease(t,11.2,13.);fr=np.interp(t,[11.7,14.0,15.2],[-17000,4000,30000]);O=None
    if k>.002:
        O=cast(Z,k,c.o,c.f,c.r,c.u,c.k*sc,w,h,SUN,ZM,60000.);hit=O[...,3]>0;x,y,z,d,s=[O[...,i] for i in range(5)];e=30.;X=[hz.reshape(h,w) for hz in(bil(Z,x-e,y),bil(Z,x+e,y),bil(Z,x,y-e),bil(Z,x,y+e))];n=np.stack([(X[0]-X[1])*k,(X[2]-X[3])*k,np.full((h,w),2*e,'f4')],-1);n/=np.linalg.norm(n,axis=-1,keepdims=True);nl=np.maximum(n@SUN.astype('f4'),0)*s;up=.5+.5*n[...,2];lk=bil(LK,x,y,10.).reshape(h,w)<0;m_=x*EN[0]+y*EN[1]
        clay=(np.array([.40,.385,.36],'f4')*(nl[...,None]*np.array([1.25,1.12,.95],'f4')+up[...,None]*np.array([.12,.14,.18],'f4')));clay=np.where(lk[...,None],np.array([.045,.055,.07],'f4'),clay)
        hz_=1-np.exp(-np.maximum(d,0)/52000);clay=clay*(1-hz_[...,None])+np.array([.05,.055,.07],'f4')*hz_[...,None]
        rv=cl((fr-m_-900*np.sin(x/2600.))/900.);rv=np.where(hit,rv,cl((fr-((c.o[0]+22000*RY(c,w,h,sc)[...,0])*EN[0]+(c.o[1]+22000*RY(c,w,h,sc)[...,1])*EN[1]))/16000.))
        if rv.max()>0:
            if ALB is None: ALB=np.load(R+'geo/albedo.npy').astype('f4')
            q=np.stack([cv2.remap(ALB[...,i],((x-X0)/10-.5).astype('f4'),((Y1-y)/10-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for i in range(3)],-1);sky=np.array([.30,.44,.66],'f4');col=q*(nl[...,None]*np.array([7.4,6.0,4.3],'f4')+up[...,None]*np.array([.50,.70,1.05],'f4'));dy=RY(c,w,h,sc);fz=(1-np.maximum(-dy[...,2],0))**5;wv=.94+.06*np.sin(x/37.+y/61.+t*2)*np.sin(y/23.-x/90.);wat=(np.array([.020,.050,.060],'f4')*(1-fz[...,None])+sky*1.1*fz[...,None])*wv[...,None];col=np.where(lk[...,None],wat,col);hh=1-np.exp(-np.maximum(d,0)/62000*np.exp(-np.maximum(z,0)/2200.));hc=np.array([.42,.56,.76],'f4');col=col*(1-hh[...,None])+hc*hh[...,None];el=np.maximum(dy[...,2],0);sk=np.array([.47,.58,.75],'f4')*np.exp(-el*20)[...,None]+np.array([.045,.15,.44],'f4')*(1-np.exp(-el*20))[...,None];col=np.where(hit[...,None],col,sk)
        else: col=0.
        base=np.where(hit[...,None],clay,INK);base=base*ease(t,8.2,9.6)+INK*(1-ease(t,8.2,9.6));img=base*(1-rv[...,None])+col*rv[...,None];band=(np.exp(-((rv-.45)/.13)**2)*1.5+np.exp(-((rv-.5)/.24)**2)*.35)*(rv>.001)*(rv<.999)*hit*(.55+.45*nl/(nl.max()+1e-6));band=band+.8*cv2.GaussianBlur(band.astype('f4'),(0,0),26*sc);img+=band[...,None]*np.array([1.7,1.15,.58],'f4')
    L=np.zeros((h,w),'f4');far=np.clip(c.o[2]/900.,.6,4.);lv=lambda dd,b:b*(1+4*np.exp(-np.maximum(Rf-dd,0)/(.10*Rf)))*(dd<Rf);lb=lv(BD,.30/far**.55);lr=lv(RDD,1.)*RW*.34/far**.35
    if fr>-16000:
        for q,l_ in((B,lb),(RD,lr)): l_*=np.clip(1-(fr-((q[:,0])*EN[0]+(q[:,1])*EN[1]))/2500.,0,1)
    if O is not None and k>.03:                                                              # lines behind a ridge are hidden by it
        dv=np.where(O[...,3]>0,O[...,3],1e9 if k<.05 else 1.).astype('f4')
        for q,zz,l_ in((B,BZ,lb),(RD,RZ,lr)):
            i=np.where(l_>.004)[0];u,v,zc=c(np.c_[q[i,:2],zz[i,0]*k]);de=near(dv,u*sc,v*sc,1e9);l_[i[np.linalg.norm(np.c_[q[i,:2],zz[i,0]*k]-c.o,axis=1)>de*1.02+40]]=0
    for q,zz,l_ in((B,BZ,lb),(RD,RZ,lr)): draw(c,q,zz,k,l_*fade,L,sc)
    G=glow(np.minimum(L,6.),s=(2.2*sc,9*sc,34*sc));img=img+G[...,None]*GOLD*1.15
    # the front of the growth: a thin ring
    if t<7.6: a=np.linspace(0,2*np.pi,361);u,v,zc=c(np.c_[Rf*np.cos(a),Rf*np.sin(a),0*a]);r_=np.zeros((h,w),'u1');cv2.polylines(r_,[np.c_[u*sc*16,v*sc*16].round().astype('i4')],False,255,1,cv2.LINE_AA,4);img+=(r_/255.*.10*(1-ease(t,6.6,7.6)))[...,None].astype('f4')*GOLD
    img=tone(img*1.45)**(1/2.2);img=cv2.resize(img.astype('f4'),(W,H),interpolation=cv2.INTER_LANCZOS4) if sc!=1 else img.astype('f4')
    n=int(np.searchsorted(CD,Rf)) if t<7.4 else len(CD)
    if t<A1:
        caption(img,'01','城的骨架',[('从苍山门向外，把测绘数据里的每一条路、每一栋房子画出来',.9,9.)],t,A1,'道路与建筑轮廓：© OpenStreetMap 贡献者 · Overture Maps');o=ease(t,.7,1.3)*(1-ease(t,A1-.5,A1-.15));s_=f'{n:,}';put(img,text(s_,'serif',64),W-96-text(s_,'serif',64).shape[1]+64,H-196,BONE,o);l_='栋建筑';put(img,text(l_,'sans',25,.1),W-96-text(l_,'sans',25,.1).shape[1]+12,H-116,(222,218,208),o)
    else:
        caption(img,'02','山与湖',[('卫星测得的高程，把平面的城顶成苍山',.7,3.6),('一束光扫过，白模换上卫星照片里的真实颜色',4.0,8.8)],t-B0,DUR-B0,'地形：Copernicus DEM GLO-30 · 地表：Copernicus Sentinel-2')
        for (x,y,zz),s1,s2,t0,up in LAB:
            u,v,zc=c(np.array([[x,y,zz*k]]));u,v=float(u[0]),float(v[0]);a=out(t,t0,t0+.7)*(1-ease(t,DUR-.6,DUR-.2))
            if a>0 and zc[0]>0 and 60<u<W-300 and 140<v<H-60: y1=int(v-up*a);x_=int(u);cv2.line(img,(x_,int(v)),(x_,y1),tuple(float(q) for q in np.array(BONE)/255*a+(1-a)*img[min(int(v),H-1),min(x_,W-1)]),1,cv2.LINE_AA);put(img,text(s1,'serif',34,.08),u+14,y1-8,BONE,a);put(img,text(s2,'sans',21,.04),u+15,y1+38,(222,218,208),a*.9)
    return img
_R={}
def RY(c,w,h,sc):
    k=(tuple(c.o),w)
    if k not in _R: _R.clear();x,y=np.meshgrid((np.arange(w)+.5-w/2)/(c.k*sc),-(np.arange(h)+.5-h/2)/(c.k*sc));d=c.f+x[...,None]*c.r+y[...,None]*c.u;_R[k]=(d/np.linalg.norm(d,axis=-1,keepdims=True)).astype('f4')
    return _R[k]
LK=np.load(R+'geo/lakesd.npy')
def _top():
    j,i=np.mgrid[0:Z.shape[0],0:Z.shape[1]];x=X0+(i+.5)*20;y=Y1-(j+.5)*20;m=np.where((x>-12000)&(x<-3000)&(abs(y)<9000),Z,-1);q=np.unravel_index(m.argmax(),m.shape);return float(x[q]),float(y[q]),float(m[q])
TX,TY,TZ=_top();LAB=[((TX,TY,TZ),'苍山','主峰马龙峰 4,122 米',11.0,130),((6200.,1500.,1965.3-GZ),'洱海','湖面 1,965 米',11.5,80),((-22.,-9.,30.),'苍山门',f'{GZ+float(bil(Z,[-22.],[-9.])[0]):,.0f} 米',12.1,130)]
if __name__=='__main__':
    F=sys.argv[1];F=[int(q) for q in F.split(',')] if ',' in F or '-' not in F else range(int(F.split('-')[0]),int(F.split('-')[1])+1);sc=float(sys.argv[2]) if len(sys.argv)>2 else 1.
    import time
    for f in F:
        if len(sys.argv)<=3 and sc>=1. and os.path.exists(M+f'out/m01/{f:04d}.jpg'): continue
        t0=time.time();save('m01' if sc>=1. else 'm01t',f,frame(f/FPS,f,sc));print(f,round(time.time()-t0,1),flush=True)

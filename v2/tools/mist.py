"""mist.py - the thin evening mist of a town: supper smoke that has settled between the roofs, thicker over the fields and at the foot of the mountain, a few plumes still rising.
Marched on the CPU like fog.py, whose fields and phase function it borrows; it follows the ground of the survey. town(lin,P,meta,frame,raw=...)"""
import numpy as np,math,cv2,os
from numba import njit,prange
from fog import field3,field2,s3,s2,sg,sun_in,sunlight,airlight
R='/home/user/bird-world/v2/';GX,GY,GZ=615949.53,2842661.75,2029.7;X0,Y1=600000-GX,2872000-GY
AX=math.radians(22);EX=np.array([math.cos(AX),math.sin(AX)]);EN=np.array([-math.sin(AX),math.cos(AX)])
@njit(fastmath=True,inline='always')
def dens(T,H,B,x,y,z,t,p,fine,M):
    """p: x0,y0,size, sigma, billow, soft, wind x,y, base haze, its height"""
    b=s2(B,(x-p[0])/p[2],(y-p[1])/p[2]);h=z-b;w=s2(H,(x-p[0])/p[2],(y-p[1])/p[2]);d=p[8]*math.exp(-max(h,0.)/p[9])
    if x<p[0]+60. or x>p[0]+p[2]-60. or y<p[1]+60. or y>p[1]+p[2]-60.: return d              # beyond the map there is only haze: the fields repeat, and would hang a piece of the basin on the mountain
    if p[17]>0. and h<p[17]+7.+1.6*p[24]:                                                              # the river of mist that fills the street to the height of the first floors, crowns standing out of it
        vs=x*p[19]+y*p[20]
        if -31.<vs<262.:
            ar=min(1.,(262.-vs)/40.)*(1.-.52*min(1.,max(0.,(34.-vs)/30.)) if vs>-17. else .22);vn=-x*p[20]+y*p[19];vs+=1.3*t
            ca=min(1.,max(0.,(vs-24.)/30.));ca=ca*ca*(3-2*ca);bu=math.exp(-((vs-1.3*t-47.)/13.)**2);gl=p[23]*math.exp(-((vs-1.3*t-4.)/20.)**2);tp=p[17]+(2.0+p[24])*ca+(3.7+p[22])*bu+(2.6+.28*p[24])*gl;e=0.;hm=1.
            if ca<1.:
                q1=s3(T,vs/21.+.7,vn/16.+.1,z/19.-.03*t);e=1.9*s3(T,vs/64.+.13,vn/40.+.4,.2+.006*t)+.85*q1
                if fine<400.: q2=s3(T,(vs+5.*q1)/11.+.3,(vn-4.*q1)/6.6+.2,z/8.-.05*t);e+=.95*(.5-min(abs(q2),1.2))+.26*s3(T,(vs+3.*q2)/4.6,(vn+2.5*q2)/3.6+.6,z/4.-.10*t)      # drawn out into threads, torn, never a row of heads
                if fine<140.: e+=.13*s3(T,vs/1.8+.4*q2,vn/1.5+.6,z/2.-.15*t)
                hm=1.*(1-ca)*(max(.4,1.+.13*e)-1.)+1.
            if ca>0.:                                                                            # over the town before the wind gets up the mist lies like water: one level top, long swells, a torn skin a hand deep
                w1=s3(T,vs/88.+.3,vn/60.+.1,.6+.004*t);c_=(1.55+.16*p[24])*w1
                if fine<420.: w2=s3(T,(vs+7.*w1)/34.+.1,(vn-5.*w1)/23.+.8,z/14.+.010*t);c_+=.74*w2;hm*=max(.5,1.+.30*w2+.30*w1)
                if fine<170.: w3=s3(T,(vs+4.*w2)/9.5+.5,(vn+3.*w2)/5.2+.2,z/7.-.03*t);c_+=min(1.,(170.-fine)/70.)*(.10*(.5-min(abs(w3),1.2))+(.10*s3(T,(vs+w3)/2.9,(vn-w3)/2.1+.4,z/2.6-.07*t) if fine<45. else 0.))
                c_+=bu*(1.5*w1+1.1*w2 if fine<420. else 1.5*w1);e=e*(1-ca)+c_*ca;d+=p[18]*ca*ar*.045*math.exp(-abs(h-tp-e)/3.2)
            of=(1-ca)*min(1.,max(0.,(abs(vn)-11.)/16.));k=(tp+1.1*ca+e-h-of*(3.1-1.6*q1 if ca<1. else 0.))/(3.4+.8*ca)
            if k>0.: k=min(k,1.);d+=p[18]*(1.+(.5+.19*p[22])*bu)*min(1.,ar+.5*gl)*(1.-.45*of)*k*k*(3-2*k)*hm
    if z>p[12] and p[13]>0.:                                                                # the jade belt: a band of cloud lying along the front of the mountain, half way up
        q=s2(H,(x*.31-p[0])/p[2],(y*.31-p[1])/p[2])/14.;c=p[14]+38.*s3(T,x/5200.+.13,y/5200.+.4,.3)+22.*s3(T,x/1500.,y/1500.,.1+.001*t);g=p[15]*(.55+.42*s3(T,(x-9.*t)/2600.+.6,(y-3.6*t)/2600.+.2,z/3000.+.0015*t)+.26*s3(T,(x-9.*t)/760.,(y-3.6*t)/760.+.5,z/900.+.008*t)+.15*s3(T,(x-9.*t)/250.+.3,(y-3.6*t)/250.,z/300.+.020*t)+.08*s3(T,(x-9.*t)/88.+.3,(y-3.6*t)/88.+.7,z/105.+.045*t))
        if p[25]>0.: ga=s3(T,(x-9.*t)/3700.+.21,(y-3.6*t)/3700.+.73,.55);gb=s3(T,(x-9.*t)/980.+.4,(y-3.6*t)/980.+.1,z/420.+.9);g=g*(1.-p[25]+p[25]*min(1.9,max(0.,.62+1.25*ga+.55*gb)));c+=p[25]*(95.*s3(T,x/2500.+.35,y/2500.+.8,.7)+40.*gb)      # a belt that has begun to break: gaps, scraps that hang higher or lower
        v=(g-abs(z-c)*(.8 if z>c else 1.3))/55.-.22                                    # no crumbs: a scrap too thin to be a cloud is none
        if v>0.: v=min(v,1.);d+=p[13]*v*v*(3-2*v)*min(1.,max(0.,(p[16]-h)/60.))
        return d
    if h>w*2.2+p[4]*2.: return d
    wx=x-p[6]*t;wy=y-p[7]*t;up=h-w;e=.62*s3(T,wx/760.,wy/760.,z/1500.+.0016*t)+.36*min(1.,max(.16,(3000.-fine)/2000.))*s3(T,(wx*.8+wy*.6)/240.+.31,(wy*.8-wx*.6)/240.+.17,z/520.+.006*t)
    sx=wx+.50*z+7.*s3(T,wy/95.+.3,wx/150.,.2+.004*t);sy=wy+.85*z+9.*s3(T,wx/95.+.6,wy/150.,.7+.004*t)                  # the small billows lean with height and wander: upright and in line with the wind they stood like the edge of a curtain
    if fine<1400.: e+=.22*min(1.,(1400.-fine)/600.)*s3(T,(sx*.6-sy*.8)/74.+.7,(sy*.6+sx*.8)/74.+.2,z/110.+.018*t)
    if fine<1100.:                                                                           # threads drawn out and torn; they lie across the street, for in line with it they would stack up to one upright edge
        ax=wx*.45+wy*.893+14.*s3(T,wy/60.,z/60.,.4+.01*t);ay=wy*.45-wx*.893+.6*z+11.*s3(T,wx/70.+.2,z/50.,.8+.012*t);q=abs(s3(T,ax/175.+.13,ay/52.+.47,z/44.+.016*t));e+=.62*min(1.,(1100.-fine)/500.)*(.62-min(q,1.5))*.46*max(.10,min(1.5,.72+.85*s3(T,wx/310.+.2,wy/250.+.55,.3)))
    if fine<430.: e+=min(1.,(430.-fine)/160.)*(.13*s3(T,(sx*.7+sy*.7)/29.+.4,(sy*.7-sx*.7)/29.+.8,z/34.+.045*t)+.06*min(1.,max(0.,(300.-fine)/140.))*s3(T,sx/12.6+.2,sy/12.6+.6,z/14.+.08*t))
    if fine<150.: e+=min(1.,(150.-fine)/70.)*.085*(.5-min(1.2,abs(s3(T,(sx*.8+sy*.5)/8.4+.3,(sy*.8-sx*.5)/4.4+.1,z/5.+.06*t))))
    if fine<45.: e+=min(1.,(45.-fine)/25.)*.035*s3(T,sx/2.5+.7,sy/2.5+.2,z/2.4+.1*t)      # and in it threads as fine as the eye can follow
    k=(w+p[4]*e-h)/(p[5]*(1.+min(max(fine-600.,0.)/1500.,2.4)) if fine<1e8 else p[5])    # far away the top of the sea is a soft haze, not a row of little heads
    if k<=0: return d
    k=min(k,1.);return d+p[3]*s2(M,(x-p[0])/p[2],(y-p[1])/p[2])*k*k*(3-2*k)*max(.15,1.+.55*e)
@njit(parallel=True,fastmath=True)
def shadow(T,H,B,t,p,g,n,sx,sy,sz,M,steps=22,L0=12.,fine=1e9):
    S=np.zeros(n,np.float32)
    for i in prange(n[0]):
        for j in range(n[1]):
            b=s2(B,(g[0]+i*g[3]-p[0])/p[2],(g[1]+j*g[3]-p[1])/p[2])
            for k in range(n[2]):
                x=g[0]+i*g[3];y=g[1]+j*g[3];z=b+k*g[4];a=0.;L=L0;l=0.
                for q in range(steps):
                    m=l+L*.5;zz=z+sz*m;d=dens(T,H,B,x+sx*m,y+sy*m,zz,t,p,fine,M)
                    if k*g[4]+sz*m>g[5]: break
                    a+=d*L;l+=L;L*=1.18
                S[i,j,k]=a
    return S
@njit(fastmath=True)
def st_(x): x=min(max(x+.5,0.),1.);return x*x*(3-2*x)
@njit(fastmath=True)
def lit(T,s,n,z,hh,us,un,uz,V):
    """how much of the sun reaches the air beside the gate: s,n along and across the street, z over the foot of the wall, us..uz towards the sun (which stands beyond the gate). The wall, the tower on it, the arch, the row of houses on the sunny side and the crowns before them all cast their shadow into the mist, and the light between them stands in it as shafts"""
    if s<-31. or us>-.2: return 1.
    v=1.;f1=max(0.,(s+18.)/-us);f2=(s+31.)/-us;w1=.35+.010*f1;n1,z1=n+un*f1,z+uz*f1;n2,z2=n+un*f2,z+uz*f2
    b=st_((9.65-z1)/w1)*st_((19.-abs(n1))/w1)
    if b>0.:
        a1=1. if s<-18. else st_((2.7-abs(n1))/.3)*st_((3.3+math.sqrt(max(0.,7.29-n1*n1))-z1)/.3);a2=st_((2.7-abs(n2))/.4)*st_((3.3+math.sqrt(max(0.,7.29-n2*n2))-z2)/.4);v*=1.-b*(1.-a1*a2)
    if s>-24.5:
        fm=(s+24.5)/-us;nm,zm=abs(n+un*fm),z+uz*fm
        if 9.<zm<20.5: W=8.2 if zm<12.9 else 9.9-1.3*(zm-12.9) if zm<14.1 else 6.7 if zm<16.7 else 8.4-1.4*(zm-16.7) if zm<19.2 else 4.9;v*=1.-st_((W-nm)/(.4+.010*fm))*st_((19.7-zm)/.5)
    if s>-14. and un<-.05:
        if n>-9.:
            f=(n+9.)/-un
            if s+us*f>-12.: v*=1.-.66*st_((6.4+.9*s3(T,(s+us*f)/13.+.4,.3,.6)-hh-uz*f)/(1.6+.05*f))
        if V.shape[0]>1:                                                                 # the crowns' own shadows, cast into the air: measured leaf by leaf
            a=(s+31.)*2.;b=(n+22.)*2.;c=max(0.,z)*2.
            if 0.<=a<V.shape[0]-1.01 and 0.<=b<V.shape[1]-1.01 and c<V.shape[2]-1.01:
                i=int(a);j=int(b);k=int(c);a-=i;b-=j;c-=k;gv=min(1.,max(0.,(s-26.)/22.));v*=.42+.26*gv+(.58-.26*gv)*(((V[i,j,k]*(1-a)+V[i+1,j,k]*a)*(1-b)+(V[i,j+1,k]*(1-a)+V[i+1,j+1,k]*a)*b)*(1-c)+((V[i,j,k+1]*(1-a)+V[i+1,j,k+1]*a)*(1-b)+(V[i,j+1,k+1]*(1-a)+V[i+1,j+1,k+1]*a)*b)*c)   # light wanders in the mist: no shadow in it is black
        elif n>-5.6:
            f=(n+5.6)/-un;h=hh+uz*f;q=s+us*f
            if 2.8<h<12. and q>-6.: v*=1.-(.75 if s<30. else .45)*st_((h-3.3)/1.)*st_((11.-h)/2.)*min(1.,max(0.,.55+1.9*s3(T,q/88.+.31,h/64.+.17,.4)))
    return v
@njit(parallel=True,fastmath=True)
def march(D,far,cam,T,H,B,S,g,t,p,sun,E,A0,A1,air,vis,plu,jit,N,t9,M,S2,g2,W,G,V):
    h,w=far.shape;O=np.zeros((h,w,4),np.float32)
    for y in prange(h):
        for x in range(w):
            if not W[y,x]: continue
            dx,dy,dz=D[y,x,0],D[y,x,1],D[y,x,2];mu=dx*sun[0]+dy*sun[1]+dz*sun[2];tr=1.;c0=c1=c2=0.;j=jit[y&63,x&63];t1=min(far[y,x],t9);l=min(3.,t1*.5);K=plu.shape[0];pl=np.zeros(K);pt=np.zeros(K);d2=dx*dx+dy*dy
            for i in range(K):                                                               # a plume is thinner than the steps: it gets samples of its own and enters the march at its own depth
                zz=20.;lc=0.
                for q in range(4): lean=plu[i,3]*max(zz,0.)**1.25;lc=((plu[i,0]+lean*plu[i,6]-cam[0])*dx+(plu[i,1]+lean*plu[i,7]-cam[1])*dy)/d2;zz=min(max(cam[2]+dz*lc-plu[i,2],0.),plu[i,5])
                if lc<=3.: continue
                rr=.30+.15*zz;ha=(rr*2.4+2.)/math.sqrt(d2);la=lc-ha;lb=min(lc+ha,far[y,x]);pl[i]=min(lc,t1*.999)
                if lb<=la: continue
                tt=0.
                for q in range(18):
                    e=la+(lb-la)*(q+j)/18.;px=cam[0]+dx*e;py=cam[1]+dy*e;zz=cam[2]+dz*e-plu[i,2]
                    if zz<0. or zz>plu[i,5]: continue
                    lean=plu[i,3]*zz**1.25;ux=px-plu[i,0]-lean*plu[i,6];uy=py-plu[i,1]-lean*plu[i,7];ux+=2.6*(zz/12.)**1.1*s3(T,plu[i,0]*.01+.3,zz/52.-.05*t,.2+.03*t);uy+=2.6*(zz/12.)**1.1*s3(T,plu[i,1]*.01+.7,zz/52.-.05*t,.6+.03*t);rr=.30+.15*zz;v=1.-(ux*ux+uy*uy)/(rr*rr)
                    v+=(.45+.9*min(1.,zz/14.))*s3(T,ux/22.+plu[i,0]*.01,uy/22.,zz/27.-.085*t)
                    if v>0.: tt+=min(v,1.4)/(rr*rr+.25)*min(1.,zz/1.2)*max(0.,1.-zz/plu[i,5])**1.3
                pt[i]=tt*plu[i,4]*(lb-la)/18.
            q=0;hh=cam[2]+dz*l-s2(B,(cam[0]+dx*l-p[0])/p[2],(cam[1]+dy*l-p[1])/p[2])
            while l<t1 and q<N*4:                                                            # long strides in clear air, short ones among the roofs
                q+=1;st=max(p[11]+max(l*.55,l-70.)/N,.45*(hh-p[4]*2.-22.));l2=min(l+st,t1);ds=l2-l
                if ds<=0: break
                s=l+ds*j;px=cam[0]+dx*s;py=cam[1]+dy*s;pz=cam[2]+dz*s;b=s2(B,(px-p[0])/p[2],(py-p[1])/p[2]);hh=pz-b
                if hh>420. and dz>0 and p[13]<=0.: break
                d=dens(T,H,B,px,py,pz,t,p,s,M)
                if G[0]>0. and d>0. and s<130. and pz-G[0]>7.5:                                # over the parapet the air is clear: what hangs there would stand as a brown rag before the white sky
                    vs=px*G[1]+py*G[2]
                    if -34.<vs<26.: d*=1.-.9*min(1.,(pz-G[0]-7.5)/3.)*min(1.,(26.-vs)/14.)
                if G[0]>0. and d>0. and s<220.:                                              # between the houses the mist hangs in rags: breath of a hand's breadth to a few metres, combed along the street by the draught through the gate
                    vs=px*G[1]+py*G[2]+1.4*t;vn=-px*G[2]+py*G[1];vf=.75*s3(T,vs/34.+.21,vn/13.+.6,pz/15.+.02*t)+.5*s3(T,vs/11.+.7,vn/5.2,pz/5.6+.05*t)+.26*s3(T,vs/3.9+.1,vn/2.1+.3,pz/2.2+.1*t);gt=min(1.,max(0.,(vs-1.4*t+4.)/44.));d*=1.+(1.-min(1.,max(0.,(vs-1.4*t-24.)/30.)))*(max(.3,min(2.,1.+p[21]*(.5+.5*min(1.,max(0.,(vs-1.4*t+18.)/50.)))*vf))-1.)*min(1.,(220.-s)/90.)
                for i in range(K):
                    if l<=pl[i]<l2: d+=pt[i]/ds
                if d>0:
                    a=1-math.exp(-d*ds);k=tr*a;u2=(px-g2[0])/g2[3];v2=(py-g2[1])/g2[3];nr=S2.shape[0]>1 and 1<u2<S2.shape[0]-2 and 1<v2<S2.shape[1]-2 and hh<g2[4]*(S2.shape[2]-1.01);k2=min(max(hh/g[4],0.),S.shape[2]-1.001);tau=sg(S2,g2,px,py,g2[2]+max(hh,0.)) if nr else sg(S,g,px,py,g[2]+k2*g[4]);so=sun_in(tau,mu)*(lit(T,px*G[1]+py*G[2],-px*G[2]+py*G[1],pz-G[0],hh,sun[0]*G[1]+sun[1]*G[2],-sun[0]*G[2]+sun[1]*G[1],sun[2],V) if G[3]>0. and s<400. else 1.);am=.35+.65*math.exp(-max(0.,45.-hh)/60.);ta=math.exp(-3.*s/vis);ab=math.exp(-3.8*s/vis);oc=1.
                    if G[0]>0. and s<130.:                                                       # at the foot of the wall half the sky is stone, in the passage nearly all of it
                        vs=px*G[1]+py*G[2];zz=pz-G[0]
                        if vs>-31. and vs<44. and zz<16.: oc=(.10+.25*min(1.,abs(vs+24.5)/6.5)**2 if zz<6.2 else 1.) if vs<-18. else min(1.,.34+.66*min(1.,(vs+18.)/62.+max(0.,zz-2.)/15.))
                    c0+=k*((E[0]*so+(A0[0]*(1-am)+A1[0]*am)*oc)*ta+air[y,x,0]*(1-ta));c1+=k*((E[1]*so+(A0[1]*(1-am)+A1[1]*am)*oc)*ta+air[y,x,1]*(1-ta));c2+=k*((E[2]*so+(A0[2]*(1-am)+A1[2]*am)*oc)*ab+air[y,x,2]*(1-ab));tr*=1-a
                    if tr<.004: break
                l=l2
            O[y,x,0]=c0;O[y,x,1]=c1;O[y,x,2]=c2;O[y,x,3]=tr
    return O
_C={}
def light(meta):
    """sun and sky energy, measured once per sky picture: the 8k file is half a gigabyte when open"""
    import json;f=R+'tools/skylight.json';J=json.load(open(f)) if os.path.exists(f) else {};k=f"{meta['sky']}|{meta['k']}|{meta['sun']['el']:.2f}"
    if k not in J: E,A=sunlight(meta['sky'],meta['k'],meta['sun']['el']);J[k]=[[float(x) for x in E],[float(x) for x in A]];json.dump(J,open(f,'w'),indent=1)
    return np.array(J[k][0]),np.array(J[k][1])
LOOK=dict(sigma=.0036,billow=13.,soft=17.,thick=11.,base=.00022,baseh=130.,sunk=.8,skyk=.9,steps=110,far=9000.,plumes=9,foot=1.,climb=95.,sea=None,rise=(0.,0.),even=1.,inn=1.,near=None,clk=0,full=False,belt=None,torn=0.,gate=None,lane=None,rag=.4,shade=None,bank=None,tide=0.,cook=None,wind=(3.4,1.3),org=(-7600.,-6200.,9000.))
def sm_(x,a,b): u=min(1.,max(0.,(x-a)/(b-a)));return u*u*(3-2*u)
def shade(n):
    if n is None: return np.ones((1,1,1),'f4')
    if n not in _C: _C[n]=np.load(R+'geo/'+n).astype('f4')
    return _C[n]
def setup(meta,thick,foot,plumes,climb=95.,sea=None,rise=1.,even=1.,org=(-7600.,-6200.,9000.),inn=1.,cook=None):
    k=(thick,foot,plumes,climb,meta['sky'],sea,rise,even,tuple(org),inn,str(cook))
    if k in _C: return _C[k]
    n=1024;x0,y0,size=org;x=x0+(np.arange(n))/n*size;y=y0+np.arange(n)/n*size;X,Y=np.meshgrid(x,y,indexing='ij');dem=np.load(R+'geo/dem20.npy').astype('f4')-GZ;B=cv2.remap(dem,((X-X0)/20-.5).astype('f4'),((Y1-Y)/20-.5).astype('f4'),cv2.INTER_LINEAR);B=cv2.GaussianBlur(B,(0,0),4)
    s=X*EX[0]+Y*EX[1];m=X*EN[0]+Y*EN[1];w=field2(n,31,2.6,10);H=thick*(1+even*(.75*w+.45*field2(n,32,2.2,60)));H+=thick*(1.6*np.exp(-((s+2700)/900.)**2)*foot+.9*np.clip((-s-500)/1500,0,1));ss=lambda x,a,b:(lambda u:u*u*(3-2*u))(np.clip((x-a)/(b-a),0,1));In=ss(s,-40.,-14.) if sea else 0*s;M=(1+(sea+(.62-sea)*rise-1)*In) if sea else 0*s+1;H*=(1-(.62-.10*rise)*In) if sea else 1-.55*np.exp(-((s-30)/170.)**2-(m/150.)**2);
    if sea: H=np.where(H>0,H*(1-ss(B,48.,112.)),H)-9.*ss(B,84.,140.)                         # the sea lies in the basin: it thins out where the foot of the mountain rises, no scraps left on the spurs
    if sea: M=M*(1-.985*ss(B,62.,128.))                                                    # and thins to nothing there, for in the hollows of the spurs it left hard little crumbs
    if inn<1.: H=np.where(H>0,H*(1-(1-inn)*ss(s,-70.,-16.)*(1-ss(s,900.,1500.))),H)       # within the wall the town keeps it lower
    H-=np.clip((B-climb)/2.4,0,90);H=np.clip(H,-60,150).astype('f4')
    a,e=math.radians(meta['sun']['az']),math.radians(meta['sun']['el']);sv=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]);E,A=light(meta);r=np.random.default_rng(8);P=[]
    for s_,m_,h_,le,de,to in(cook or []): q=s_*EX+m_*EN;P.append([*q,float(cv2.remap(B,np.array([[(q[1]-y0)/size*n]],'f4'),np.array([[(q[0]-x0)/size*n]],'f4'),1)[0,0])+h_,le,de,to,math.cos(.37),math.sin(.37)])
    while len(P)<plumes:                                                                     # who is cooking already
        s_,m_=-60-r.gamma(1.7,190),r.uniform(-1,1)*(60+r.gamma(1.5,150))
        if len(P)<3: s_,m_=((38,44),(-108,58),(4,-62))[len(P)]
        q=s_*EX+m_*EN;P.append([*q,float(cv2.remap(B,np.array([[(q[1]-y0)/size*n]],'f4'),np.array([[(q[0]-x0)/size*n]],'f4'),1)[0,0])+6.5,r.uniform(.07,.24),r.uniform(.05,.42),r.uniform(16,44),*(lambda a_:(math.cos(a_),math.sin(a_)))(r.normal(.37,.45))])
    print('mist: sun',E.round(2),'sky',A.round(2));_C[k]=(field3(),H,B.astype('f4'),np.array([x0,y0,size]),sv,E,A,np.array(P,float).reshape(-1,8),M.astype('f4'));return _C[k]
def sieve(far):
    """which pixels must be marched: the four corners of every 2x2 cell step, and everything near a jump in depth"""
    h,w=far.shape;z=np.log(np.clip(far,1.,3e4)).astype('f4');k=np.ones((3,3),'u1');e=cv2.dilate(z,k)-cv2.erode(z,k)>.05;W=e.copy();W[::2,::2]=True;W[-1]=True;W[:,-1]=True;return W
def fillin(O,W):
    w=W.astype('f4');K=np.array([[1,2,1],[2,4,2],[1,2,1]],'f4');n=cv2.filter2D(w,-1,K,borderType=cv2.BORDER_REFLECT);o=np.stack([cv2.filter2D(O[...,i]*w,-1,K,borderType=cv2.BORDER_REFLECT)/np.maximum(n,1e-6) for i in range(4)],-1);return np.where(W[...,None],O,o)
def follow(O,far,lin,r=3,eps=.004):
    """positions hold one sample per pixel while the picture is the mean of many: along twigs and roof lines the mist would come in dots. There it is fitted to the picture itself (guided filter), so half-covered pixels get half the mist"""
    k=np.ones((3,3),'u1');z=np.log(np.clip(far,1.,3e4)).astype('f4');v_=(O[...,1]+.25*O[...,3]).astype('f4');e=((cv2.dilate(z,k)-cv2.erode(z,k)>.35)|(cv2.dilate(v_,k)-cv2.erode(v_,k)>.07*cv2.blur(v_,(5,5))+.004)).astype('f4');m=np.clip(cv2.GaussianBlur(cv2.dilate(e,k),(0,0),1.2)*1.4,0,1)[...,None];b=lambda x:cv2.boxFilter(x,-1,(2*r+1,)*2)
    g=np.log(np.maximum(lin@np.array([.2126,.7152,.0722]),1e-4)).astype('f4');g=(g-g.min())/max(1e-6,float(np.ptp(g)));mg=b(g);vg=b(g*g)-mg*mg;R_=[]
    for i in range(4): o=O[...,i].astype('f4');mo=b(o);a=(b(g*o)-mg*mo)/(vg+eps);R_.append(np.clip(b(a)*g+b(mo-a*mg),cv2.erode(o,np.ones((2*r+1,)*2,'u1')),cv2.dilate(o,np.ones((2*r+1,)*2,'u1'))))
    from fog import smooth
    return smooth(O)*(1-m)+np.stack(R_,-1)*m
@njit(parallel=True,fastmath=True)
def wood(P,far,T,T2):
    """the forest on the mountain, crown by crown, as light and dark: fixed to the ground, fading with nearness, where real trees stand"""
    h,w=far.shape;o=np.ones((h,w),np.float32)
    for y in prange(h):
        for x in range(w):
            f=far[y,x]
            if f<900. or f>2e4 or P[y,x,2]<120.: continue
            X,Y,Z=P[y,x,0],P[y,x,1],P[y,x,2];a=min(1.,(f-900.)/700.)*min(1.,(Z-120.)/80.);b=min(1.,(4200./f)**2);u=X*.83+Y*.56;v=Y*.83-X*.56
            o[y,x]=math.exp(a*(.05*b*s3(T2,X/311.,Y/311.,Z/260.)+.04*b*s3(T2,u/173.+.3,v/173.+.6,Z/190.+.2)+.045*s3(T,u/1310.+.1,v/1310.+.8,Z/900.)))
    return o
def travel(P,meta,fr):
    """how far, in pixels, every point of the picture runs across the sensor while the shutter is open (camera only), and in which direction; leaves that rush by lend their direction to the gaps between them"""
    h,w=P.shape[:2];C=meta['cam'];k=meta['lens']/36.*w;far=(np.abs(P).sum(-1)<1e-6)
    def proj(c,Q): R_=np.array(c['rot'],float);q=(Q-np.array(c['loc'],float))@R_;z=np.minimum(q[...,2],-.05);return np.stack([-q[...,0]/z*k,q[...,1]/z*k],-1)
    a=C.get(str(fr-1),C[str(fr)]);b=C.get(str(fr+1),C[str(fr)]);n=int(str(fr-1) in C)+int(str(fr+1) in C)
    if not n: return np.zeros((h,w,2),'f4')
    yy,xx=np.mgrid[0:h,0:w];c0=C[str(fr)];ray=np.stack([(xx+.5-w/2)/k,-(yy+.5-h/2)/k,-np.ones((h,w))],-1)@np.array(c0['rot'],float).T;Q=np.where(far[...,None],np.array(c0['loc'],float)+ray*2e4,P);d=((proj(b,Q)-proj(a,Q))*meta.get('shut',.3)/n).astype('f4');l=np.linalg.norm(d,axis=-1,keepdims=True);d*=np.minimum(1.,.12*w/np.maximum(l,1e-3))
    W_=np.minimum(np.linalg.norm(d,axis=-1),60.)[...,None]**1.5+.05;g=lambda x:cv2.GaussianBlur(x.astype('f4'),(0,0),w/320.);q=g(d*W_)/g(W_)[...,None];return q
def along(X,d,share=1.,n=11,start=3.):
    """the mean of a picture along each pixel's own path"""
    h,w=X.shape[:2];X=X.astype('f4');yy,xx=np.mgrid[0:h,0:w].astype('f4');l=np.linalg.norm(d,axis=-1)*share;m=np.clip((l-start)/(start*1.5),0,1)[...,None]
    if m.max()<=0: return X
    n=int(np.clip(np.percentile(l,99.5)/2.2,n,72))                                          # close enough together that a bright gap does not turn into a string of beads
    o=sum(cv2.remap(X,(xx+d[...,0]*float(u)).astype('f4'),(yy+d[...,1]*float(u)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for u in np.linspace(-.5*share,.5*share,n))/n;return X*(1-m)+o*m
def share(O,far,mz,lin,big=2500.,run=None):
    """leaf or what lies behind it: the mean depth over all samples of a pixel (mist pass, square root of depth) gives the share of the nearest and of the farthest surface around it, and the mist in front of each is mixed by that share"""
    from fog import smooth
    O0=O;O=smooth(O);z=np.sqrt(np.clip(far/big,0,1)).astype('f4');lo,hi=z.copy(),z.copy();A,B_=O.copy(),O.copy();h,w=z.shape
    wd=np.zeros((h,w),bool)
    for r_ in(1,3,6,11,18):                                                                  # a trunk that rushes by is smeared over many pixels: what it covers must be looked for as far away
        for dy,dx in((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
            M_=np.float32([[1,0,dx*r_],[0,1,dy*r_]]);zz=cv2.warpAffine(z,M_,(w,h),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);need=((zz<lo)&(lo>mz))|((zz>hi)&(hi<mz))
            if not need.any(): continue
            oo=cv2.warpAffine(O.astype('f4'),M_,(w,h),flags=cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE);k=(zz<lo)&(lo>mz);lo=np.where(k,zz,lo);A[k]=oo[k];k=(zz>hi)&(hi<mz);hi=np.where(k,zz,hi);B_[k]=oo[k]      # only until both sides of the mean are found
            if r_>3: wd|=need
    a=np.clip((hi-mz)/np.maximum(hi-lo,1e-5),0,1)[...,None];e=np.clip(np.abs(z-mz)/np.maximum(mz,.02)/.03-.15,0,1)[...,None];M1=O*(1-e)+(A*a+B_*(1-a))*e;x_=(e[...,0]>.02)&wd;m_=np.clip(cv2.GaussianBlur(cv2.dilate(x_.astype('f4'),np.ones((5,5),'u1')),(0,0),1.5)*1.3,0,1)[...,None];M1=M1*(1-m_)+cv2.GaussianBlur(M1.astype('f4'),(0,0),1.8)*m_      # ten samples make a rough ramp of a smear; the picture there is soft, so may the mist be
    M1=M1 if run is None else along(M1,run,.9)
    w_=np.clip((far-900.)/900.,0,1);w_=cv2.GaussianBlur(cv2.erode(w_.astype('f4'),np.ones((3,3),'u1')),(0,0),1.)[...,None];return M1*(1-w_)+follow(O0,far,lin)*w_     # out on the mountain one sample falls on a crown, the next on the slope far behind it: there the picture leads
def veiled(lin,O):
    """light that has come through mist has been bent a little on the way: the thicker it is, the softer what stands behind it"""
    tr=np.clip(O[...,3:4],0,1);x=lin.astype('f4');s_=x.shape[1]/1920.;b1=cv2.GaussianBlur(x,(0,0),1.3*s_);b2=cv2.GaussianBlur(x,(0,0),2.6*s_);w1=np.clip((.86-tr)/.30,0,1);w2=np.clip((.50-tr)/.36,0,1)
    return (x*(1-w1)+(b1*(1-w2)+b2*w2)*w1)*tr+O[...,:3]
def town(lin,P,meta,fr,raw=False,fps=24.,cache=None,mz=None,**kw):
    if cache and os.path.exists(cache):                                                      # marched once, kept beside the frame
        O=np.load(cache).astype('f8');P_=np.array(meta['cam'][str(fr)]['loc'],float);far=np.where(np.abs(P).sum(-1)<1e-6,1e6,np.linalg.norm(P-P_,axis=-1));lin=lin*wood(P,far,field3(),field3(128,9,1.5))[...,None] if kw.get('sea') else lin;run=travel(P,meta,fr) if kw.get('gate') is not None and mz is not None else None;lin=lin if run is None else along(lin,run,.42);O=follow(O,far,lin) if mz is None else share(O,far,mz,lin,run=run);return veiled(lin,O)
    q={**LOOK,**kw};f0=fr;fr=fr+q['clk'];h,w=lin.shape[:2];c=meta['cam'][str(f0)];cam=np.array(c['loc'],float);Rm=np.array(c['rot'],float);rs=float(np.clip((fr-q['rise'][0])/max(1e-6,q['rise'][1]-q['rise'][0]),0,1)) if q['sea'] else 1.;T,H,B,hp,s,E,A,plu,M=setup(meta,q['thick'],q['foot'],q['plumes'],q['climb'],q['sea'],round(rs*rs*(3-2*rs),3),q['even'],q['org'],q['inn'],q['cook']);t=fr/fps;yy,xx=np.mgrid[0:h,0:w].astype('f8');k=meta['lens']/36.;D=np.stack([(xx+.5-w/2)/w/k,-(yy+.5-h/2)/w/k,-np.ones_like(xx)],-1);D/=np.linalg.norm(D,axis=-1,keepdims=True);D=D@Rm.T
    sky=(np.abs(P).sum(-1)<1e-6);far=np.where(sky,1e6,np.linalg.norm(P-cam,axis=-1));p=np.array([*hp,q['sigma'],q['billow'],q['soft'],*q['wind'],q['base'],q['baseh'],0.,.8 if not q['near'] else .45,q['belt'][0]-210. if q['belt'] else 1e9,q['belt'][2] if q['belt'] else 0.,q['belt'][0] if q['belt'] else 0.,q['belt'][1] if q['belt'] else 0.,q['belt'][3] if q['belt'] else 0.,*(q['lane'] or (0.,0.)),EX[0],EX[1],q['rag'],q['bank'][2]*sm_(fr,q['bank'][0],q['bank'][1]) if q['bank'] else 0.,1.-sm_(fr,q['bank'][0]-4,q['bank'][1]+14) if q['bank'] else 0.,q['tide']*(1.-sm_(fr,80.,112.)),q['torn']]);g=np.array([q['org'][0],q['org'][1],0.,q['org'][2]/214.28,9.,300.]);S=shadow(T,H,B,t,p,g,(214,214,16),*s,M);S2=np.zeros((1,1,1),'f4');g2=g
    if q['near']: a_=q['near'];g2=np.array([cam[0]-a_*.72,cam[1]-a_*.5,0.,a_/200.,2.6,90.]);S2=shadow(T,H,B,t,p,g2,(200,200,18),*s,M,20,3.5,150.)
    r=np.random.default_rng(1);b=r.random((64,64))
    for _ in range(24): b=b-cv2.GaussianBlur(np.tile(b,(3,3)),(0,0),1.5)[64:128,64:128];b=np.argsort(np.argsort(b.ravel())).reshape(64,64)/4096.
    j=(b+fr*.6180339)%1.;hz=np.array(meta['hz'])*meta['k'];A0=(.45*A+.30*hz.mean(0))*q['skyk'];A1=(.80*A+.25*hz.mean(0))*q['skyk'];W=np.ones((h,w),bool) if q['full'] else sieve(far);O=march(D,far,cam,T,H,B,S,g,t,p,s,E*q['sunk'],A0,A1,airlight(D,meta),meta.get('vis',30000.),plu,j,q['steps'],q['far'],M,S2,g2,W,np.array([q['gate'] or 0.,EX[0],EX[1],0. if q['gate'] is None else 1.]),shade(q['shade']));O=O if q['full'] else fillin(O,W);cache and (np.save(cache+'.tmp.npy',O.astype('f2')),os.replace(cache+'.tmp.npy',cache))
    if raw: return O
    lin=lin*wood(P,far,field3(),field3(128,9,1.5))[...,None] if kw.get('sea') else lin;run=travel(P,meta,f0) if kw.get('gate') is not None and mz is not None else None;lin=lin if run is None else along(lin,run,.42);O=follow(O,far,lin) if mz is None else share(O,far,mz,lin,run=run);return veiled(lin,O)

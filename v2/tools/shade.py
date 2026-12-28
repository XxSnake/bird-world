"""shade.py - how much sunlight gets through the crowns of the avenue to any point of the air: a volume in street metres, half a metre apart. shade.py row.npz sun_azimuth sun_elevation"""
import numpy as np,math,sys
from numba import njit,prange
R='/home/user/bird-world/v2/';z=np.load(sys.argv[1]);az,el=map(math.radians,map(float,sys.argv[2:4]));T=z['T'];AX=math.radians(22)
BUILD=((1.,1.,1.),(1.42,1.30,.84),(-.92,1.10,1.02),(1.20,1.36,.94),(-1.30,1.05,.76));n=(492,88,44);O=np.zeros(n,'f4');L=[]
for q,(s,m,a,k,i) in enumerate(T):
    c=z[f'c{int(i)}']*np.array(BUILD[q*7%5])*k;a-=AX;x=s+c[:,0]*math.cos(a)-c[:,1]*math.sin(a);y=m+c[:,0]*math.sin(a)+c[:,1]*math.cos(a);h=c[:,2]-.05;L.append(np.stack([x,y,h],1)[::4].astype('f4'));u=np.stack([(x+31)*2,(y+22)*2,h*2],1).astype(int);g=((u>=0)&(u<n)).all(1);np.add.at(O,tuple(u[g].T),k*k/len(c)*110000/9.)
np.save('/tmp/claude-0/s/765087100334/scratchpad/leaves.npy',np.concatenate(L))
O*=9*.0013*.5/.125;print('extinction where there are leaves, per metre: median',np.median(O[O>0]).round(2),'90%',np.quantile(O[O>0],.9).round(2))
@njit(parallel=True,fastmath=True)
def cast(O,us,un,uz):
    V=np.ones(O.shape,np.float32);A,B,C=O.shape
    for i in prange(A):
        for j in range(B):
            for k in range(C):
                a=0.
                for q in range(1,150):
                    l=(q-.5);x=i+us*l;y=j+un*l;w=k+uz*l;x0=int(math.floor(x));y0=int(math.floor(y));z0=int(w)
                    if w>=C-1.01 or x0<0 or y0<0 or x0>A-2 or y0>B-2: break
                    f=x-x0;g=y-y0;h=w-z0;a+=.5*((((O[x0,y0,z0]*(1-f)+O[x0+1,y0,z0]*f)*(1-g)+(O[x0,y0+1,z0]*(1-f)+O[x0+1,y0+1,z0]*f)*g))*(1-h)+((O[x0,y0,z0+1]*(1-f)+O[x0+1,y0,z0+1]*f)*(1-g)+(O[x0,y0+1,z0+1]*(1-f)+O[x0+1,y0+1,z0+1]*f)*g)*h)
                    if a>6.: break
                V[i,j,k]=math.exp(-a)
    return V
e=np.array([math.sin(az),math.cos(az)]);us=(e[0]*math.cos(AX)+e[1]*math.sin(AX))*math.cos(el);un=(-e[0]*math.sin(AX)+e[1]*math.cos(AX))*math.cos(el);V=cast(O,us,un,math.sin(el));np.save(R+'geo/shade_fly.npy',V.astype('f2'));print('sun along the street',us,un,math.sin(el),'light at 4, 8, 12 m:',[V[100:400,30:58,int(2*h)].mean().round(2) for h in(4,8,12)])

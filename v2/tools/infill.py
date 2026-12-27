"""infill.py - the open footprints miss many houses; fill built-up gaps with rectangles that copy the size and bearing of their real neighbours, leaving roads, lanes, courts and green land open. Also rasterises roads and the lake outline."""
import numpy as np,shapely,cv2,sys,pyarrow.parquet as pq
from scipy.spatial import cKDTree
from numba import njit
sys.path.insert(0,'/home/user/bird-world/v2/tools');from dem import T,GATE
G='/home/user/bird-world/v2/geo/';BX=(-3000,-4500,6000,6500);RES=.5;W=int((BX[2]-BX[0])/RES);H=int((BX[3]-BX[1])/RES);px=lambda p:np.round((np.asarray(p)-BX[:2])/RES*16).astype('i4')
def loc(g):
    def f(p): x,y=T.transform(p[:,0],p[:,1]);return np.stack([np.array(x)-GATE[0],np.array(y)-GATE[1]],1)
    return shapely.transform(g,f)
def rd(n,c): t=pq.read_table(G+n,columns=c);return t,loc(shapely.from_wkb(np.array(t['geometry'].to_pylist(),dtype=object)))
occ=np.zeros((H,W),'u1');b=shapely.from_wkb(np.load(G+'b_wkb.npy',allow_pickle=True));r=shapely.minimum_rotated_rectangle(b);k=shapely.get_type_id(r)==3;r=r[k];q=shapely.get_coordinates(r).reshape(-1,5,2)[:,:4]
c=q.mean(1);k=(c[:,0]>BX[0])&(c[:,0]<BX[2])&(c[:,1]>BX[1])&(c[:,1]<BX[3]);q=q[k];c=c[k];dn=np.zeros((H//20+1,W//20+1),'f4')
for p in q: cv2.fillConvexPoly(occ,px(p),1,shift=4)
real=occ.copy();dens=cv2.blur(cv2.resize(occ.astype('f4'),(W//8,H//8),interpolation=cv2.INTER_AREA),(23,23))
t,s=rd('segment.parquet',['geometry','class','subtype']);cl=t['class'].to_pylist();wd={'motorway':24,'trunk':24,'primary':18,'secondary':15,'tertiary':11,'residential':7,'living_street':6.5,'unclassified':6,'service':5,'pedestrian':7,'footway':3,'path':2.5,'track':3.5,'steps':2.5};road=np.zeros((H,W),'u1');lines=[]
for g,kd in zip(s,cl):
    if shapely.get_type_id(g)!=1: continue
    p=shapely.get_coordinates(g);w=wd.get(kd,4)
    if p[:,0].max()<BX[0] or p[:,0].min()>BX[2] or p[:,1].max()<BX[1] or p[:,1].min()>BX[3]: continue
    cv2.polylines(road,[px(p)],False,1,max(1,int(w/RES)),shift=4);lines.append((kd,w,p))
occ|=road;nd=np.load(G+'ndvi.npy').astype('f4');alb=np.load(G+'albedo.npy').astype('f4');X0,Y1=600000-GATE[0],2872000-GATE[1]
def at(a,x,y): return a[np.clip(((Y1-y)/10).astype(int),0,a.shape[0]-1),np.clip(((x-X0)/10).astype(int),0,a.shape[1]-1)]
e=np.roll(q,-1,1)-q;L=np.linalg.norm(e,axis=2);ang=np.arctan2(e[:,0,1],e[:,0,0]);lo,sh=np.maximum(L[:,0],L[:,1]),np.minimum(L[:,0],L[:,1]);ang=np.where(L[:,0]<L[:,1],ang+np.pi/2,ang);ok=(lo<26)&(sh>4)&(sh<9.5);tr=cKDTree(c[ok]);Q=np.stack([lo,sh,ang],1)[ok]
rng=np.random.default_rng(11);N=1500000;x=rng.uniform(BX[0]+30,BX[2]-30,N);y=rng.uniform(BX[1]+30,BX[3]-30,N);d=dens[np.clip(((y-BX[1])/4).astype(int),0,dens.shape[0]-1),np.clip(((x-BX[0])/4).astype(int),0,dens.shape[1]-1)];n=at(nd,x,y);l=at(alb,x,y).mean(1)
old=(x>60)&(x<1750)&(y>-420)&(y<1150);k=((d>.13)|old&(d>.05))&(n<np.where(old,.50,.33))&(l>.045)&(l<.36);x,y,old=x[k],y[k],old[k];print('candidates',len(x))
dd,ii=tr.query(np.stack([x,y],1),k=6);j=ii[np.arange(len(x)),rng.integers(0,6,len(x))];m=Q[j]*np.array([1,1,1]);ln=m[:,0]*rng.uniform(.8,1.2,len(x));w=np.clip(m[:,1]*rng.uniform(.85,1.1,len(x)),3.8,8.2);a=m[:,2]+rng.normal(0,.015,len(x))+(rng.random(len(x))<.35)*np.pi/2;o=np.argsort(-ln*w*rng.uniform(.6,1.4,len(x)))
@njit
def place(occ,x,y,ln,w,a,gap,x0,y0,res):
    keep=np.zeros(len(x),np.bool_);H,W=occ.shape
    for i in range(len(x)):
        c,s=np.cos(a[i]),np.sin(a[i]);hl,hw=ln[i]/2+gap[i],w[i]/2+gap[i];bad=False;u=-hl
        while u<=hl and not bad:
            v=-hw
            while v<=hw:
                X=int((x[i]+u*c-v*s-x0)/res);Y=int((y[i]+u*s+v*c-y0)/res)
                if X<0 or Y<0 or X>=W or Y>=H or occ[Y,X]: bad=True;break
                v+=.45
            u+=.45
        if bad: continue
        keep[i]=True;hl,hw=ln[i]/2,w[i]/2;u=-hl
        while u<=hl:
            v=-hw
            while v<=hw: occ[int((y[i]+u*s+v*c-y0)/res),int((x[i]+u*c-v*s-x0)/res)]=1;v+=.3
            u+=.3
    return keep
x,y,ln,w,a,old=[q_[o] for q_ in(x,y,ln,w,a,old)];gap=np.where(old,rng.uniform(.0,.9,len(x)),rng.uniform(.4,2.6,len(x)));kp=place(occ,x,y,ln,w,a,gap,BX[0],BX[1],RES);print('added',kp.sum(),'old town',(kp&old).sum(),'real there',((c[:,0]>60)&(c[:,0]<1750)&(c[:,1]>-420)&(c[:,1]<1150)).sum())
np.save(G+'infill.npy',np.stack([x,y,ln,w,a],1)[kp].astype('f4'));cv2.imwrite(G+'tex/occ.png',occ);cv2.imwrite(G+'tex/road.png',road)
import pickle;pickle.dump(lines,open(G+'roads.pkl','wb'))
v=np.zeros((H,W,3),'u1');v[occ>0]=(120,120,120);v[real>0]=(230,230,230);v[road>0]=(60,140,230);f=lambda X,Y:(int((X-BX[0])/RES),int((Y-BX[1])/RES));p,q_=f(-100,-500),f(1900,1250);cv2.imwrite(G+'infill.jpg',cv2.resize(v[p[1]:q_[1],p[0]:q_[0]][::-1],None,fx=.35,fy=.35,interpolation=cv2.INTER_AREA))
# lake: biggest water polygon near the basin, as a signed distance on the 10 m grid
t,g=rd('water.parquet',['geometry']);A=shapely.area(g);k=np.argsort(-A)[:3];print('water areas km2',(A[k]/1e6).round(1));m=np.zeros((4600,3400),'u1')
for i in range(len(g)):
    if A[i]<3000: continue
    for pg in shapely.get_parts(g[i]):
        if shapely.get_type_id(pg)!=3: continue
        pt=shapely.get_coordinates(shapely.get_exterior_ring(pg));u=np.stack([(pt[:,0]-X0)/10,(Y1-pt[:,1])/10],1);cv2.fillPoly(m,[np.round(u*16).astype('i4')],1 if i==k[0] else 2,shift=4)
        for h in range(shapely.get_num_interior_rings(pg)): pt=shapely.get_coordinates(shapely.get_interior_ring(pg,h));u=np.stack([(pt[:,0]-X0)/10,(Y1-pt[:,1])/10],1);cv2.fillPoly(m,[np.round(u*16).astype('i4')],0,shift=4)
lk=(m==1).astype('u1');sd=(cv2.distanceTransform(1-lk,cv2.DIST_L2,5)-cv2.distanceTransform(lk,cv2.DIST_L2,5))*10;np.save(G+'lakesd.npy',sd.astype('f4'));np.save(G+'ponds.npy',(m==2))

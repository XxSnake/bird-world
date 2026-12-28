"""the plan around the Cangshan gate as OpenStreetMap surveyed it, drawn in street metres (s east, n north)"""
import glob,sys,math,xml.etree.ElementTree as ET,numpy as np,pandas as pd,json
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt,matplotlib.font_manager as fm;fm.fontManager.addfont('/home/user/bird-world/v2/fonts/LiuJianMaoCao-Regular.ttf');plt.rcParams['font.family']=[fm.FontProperties(fname='/home/user/bird-world/v2/fonts/LiuJianMaoCao-Regular.ttf').get_name(),'DejaVu Sans']
from pyproj import Transformer
T=Transformer.from_crs(4326,32647,always_xy=True);G=np.array(T.transform(100.15560,25.69723));A=math.radians(22.);EX=np.array([math.cos(A),math.sin(A)]);EN=np.array([-math.sin(A),math.cos(A)])
def sn(lon,lat): p=np.stack(T.transform(lon,lat),-1)-G;return np.stack([p@EX,p@EN],-1)
N,Wy={},{}
for f in glob.glob('geo/osm_*.osm'):
    for e in ET.parse(f).getroot():
        if e.tag=='node': N[e.get('id')]=(float(e.get('lon')),float(e.get('lat')),{k.get('k'):k.get('v') for k in e.findall('tag')})
        if e.tag=='way': Wy[e.get('id')]=([k.get('ref') for k in e.findall('nd')],{k.get('k'):k.get('v') for k in e.findall('tag')})
fig,ax=plt.subplots(figsize=(19,12));lim=(-190,150,-105,105);out={}
for i,(nd,t) in Wy.items():
    p=np.array([N[k][:2] for k in nd if k in N]);
    if len(p)<2: continue
    q=sn(p[:,0],p[:,1])
    if q[:,0].max()<lim[0] or q[:,0].min()>lim[1] or q[:,1].max()<lim[2] or q[:,1].min()>lim[3]: continue
    nm=t.get('name','')
    if 'building' in t: ax.fill(q[:,0],q[:,1],fc='#c9b79c' if i!='737470898' else '#d9534f',ec='k',lw=.6);
    elif 'highway' in t: ax.plot(q[:,0],q[:,1],'-',lw={'trunk':7,'primary':6,'tertiary':5,'secondary':5}.get(t['highway'],2),color='#6688cc',alpha=.6);nm=nm or t['highway']
    elif 'barrier' in t: ax.plot(q[:,0],q[:,1],'g-',lw=1.5);nm='wall:'+t['barrier']
    else: ax.plot(q[:,0],q[:,1],':',color='#339955',lw=1.2);nm=nm or str({k:v for k,v in t.items()})[:40]
    c=q[(q[:,0]>lim[0])&(q[:,0]<lim[1])&(q[:,1]>lim[2])&(q[:,1]<lim[3])];c=c.mean(0) if len(c) else q.mean(0)
    if nm and 'building' not in t or i in('737470898','1146560463'): ax.text(*c,nm+' '+i,fontsize=7)
    if i in('737470898','1146560463','35872568','51718754','39160233','622590800') or 'highway' in t: out[i]=(t,np.round(q,1).tolist())
for i,(a,b,t) in N.items():
    if t:
        q=sn(a,b)
        if lim[0]<q[0]<lim[1] and lim[2]<q[1]<lim[3]: ax.plot(*q,'r.',ms=4);ax.text(*q,str({k:v for k,v in t.items() if ':' not in k})[:60],fontsize=6,color='r')
try:
    from shapely import wkb;d=pd.read_parquet('geo/building.parquet');print(d.columns.tolist(),len(d))
except Exception as e: print(e)
ax.set_xlim(lim[0],lim[1]);ax.set_ylim(lim[2],lim[3]);ax.set_aspect('equal');ax.grid(alpha=.3);ax.set_xticks(range(-190,151,10));ax.set_yticks(range(-100,101,10));ax.tick_params(labelsize=7);plt.tight_layout();plt.savefig(sys.argv[1],dpi=100)
for i,(t,q) in out.items(): print(i,{k:v for k,v in t.items() if ':' not in k},[tuple(x) for x in q if abs(x[0])<200 and abs(x[1])<120])

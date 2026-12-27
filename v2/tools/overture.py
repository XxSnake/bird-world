"""Fetch only the Dali window out of Overture Maps (buildings/roads largely from OpenStreetMap, ODbL) by HTTP range requests."""
import requests,re,io,sys,struct,pyarrow.parquet as pq,pyarrow as pa,threading
from concurrent.futures import ThreadPoolExecutor
B='https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/';R='release/2026-12-16.0/'
BOX=(99.98,25.54,100.32,25.96)          # lon0 lat0 lon1 lat1: Cangshan crest to the east shore of Erhai
L=threading.local()
def ses():
    if not hasattr(L,'s'): L.s=requests.Session()
    return L.s
def get(k,a,b):
    for i in range(5):
        try:
            r=ses().get(B+k,headers={'Range':f'bytes={a}-{b-1}'},timeout=90)
            if r.status_code==206 and len(r.content)==b-a: return r.content
        except requests.RequestException: pass
    raise IOError(k)
class RF(io.RawIOBase):
    def __init__(s,k,n,tail,ta): s.k,s.n,s.t,s.ta,s.p=k,n,tail,ta,0
    def readable(s): return True
    def seekable(s): return True
    def size(s): return s.n
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def read(s,n=-1):
        if n<0: n=s.n-s.p
        a,b=s.p,min(s.n,s.p+n); s.p=b
        return s.t[a-s.ta:b-s.ta] if a>=s.ta else get(s.k,a,b)
def ls(p):
    t='';o=[]
    while 1:
        x=requests.get(B,params={'list-type':'2','prefix':p,**({'continuation-token':t} if t else {})},timeout=60).text
        o+=[(k,int(z)) for k,z in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',x)]
        m=re.search(r'<NextContinuationToken>([^<]+)',x)
        if not m: return o
        t=m.group(1)
def one(a):
    k,n=a;t=get(k,n-8,n);m=struct.unpack('<I',t[:4])[0];ta=n-8-m;f=RF(k,n,get(k,ta,n),ta);P=pq.ParquetFile(f);md=P.metadata;ix={md.schema.column(i).path:i for i in range(md.num_columns)};hit=[]
    for g in range(md.num_row_groups):
        rg=md.row_group(g);q={c:rg.column(ix['bbox.'+c]).statistics for c in('xmin','xmax','ymin','ymax')}
        if any(v is None for v in q.values()) or (q['xmin'].min<=BOX[2] and q['xmax'].max>=BOX[0] and q['ymin'].min<=BOX[3] and q['ymax'].max>=BOX[1]): hit.append(g)
    return k,P,hit
def run(th,ty,out):
    fs=ls(f'{R}theme={th}/type={ty}/')
    with ThreadPoolExecutor(24) as X: H=[h for h in X.map(one,fs) if h[2]]
    print(ty,'files',len(fs),'hit',len(H),'groups',sum(len(h[2]) for h in H),flush=True);T=[]
    def rd(j):
        P,g=j;t=P.read_row_group(g);b=t.column('bbox').combine_chunks();x0,x1,y0,y1=[b.field(c).to_numpy(zero_copy_only=False) for c in('xmin','xmax','ymin','ymax')]
        return t.filter(pa.array((x0<=BOX[2])&(x1>=BOX[0])&(y0<=BOX[3])&(y1>=BOX[1])))
    for k,P,h in H:
        for g in h: T.append(rd((P,g)))
    t=pa.concat_tables(T,promote_options='default') if T else None
    if t is not None: pq.write_table(t,out);print(ty,t.num_rows,'rows ->',out,flush=True)
if __name__=='__main__': run(*sys.argv[1:4])

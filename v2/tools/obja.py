"""obja.py - search Objaverse annotations (names, tags, licence) for street-life models; keep only CC0 / CC-BY."""
import requests,gzip,json,re,sys,os
from concurrent.futures import ThreadPoolExecutor
B='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
def sh(i):
    n=f'000-{i:03d}';p=f'meta/{n}.json.gz';os.makedirs('meta',exist_ok=True)
    if not os.path.exists(p):
        for k in range(4):
            try: r=requests.get(B+f'metadata/{n}.json.gz',timeout=100);r.raise_for_status();open(p,'wb').write(r.content);break
            except Exception as e: err=e
        else: return []
    d=json.loads(gzip.open(p).read());o=[]
    for u,m in d.items():
        l=m.get('license')
        if l not in('by','cc0'): continue
        o.append((u,m['name'],m.get('faceCount'),l,m['user']['username'],m.get('likeCount',0),' '.join(t['name'] for t in m.get('tags',[]))[:120],m.get('viewerUrl')))
    return o
with ThreadPoolExecutor(10) as X: R=[r for q in X.map(sh,range(160)) for r in q]
json.dump(R,open('index.json','w'));print(len(R))

"""ph.py model|texture|hdri res name... - fetch CC0 assets from Poly Haven with their file lists"""
import requests,sys,os,json
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'scene-asset-fetch/1.0'};kind,res,names=sys.argv[1],sys.argv[2],sys.argv[3:]
def dl(u,p):
    if os.path.exists(p) and os.path.getsize(p)>0: return
    os.makedirs(os.path.dirname(p),exist_ok=True)
    for i in range(4):
        try:
            r=requests.get(u,headers=H,timeout=120);r.raise_for_status();open(p+'.t','wb').write(r.content);os.replace(p+'.t',p);return
        except Exception as e: err=e
    print('FAIL',u,err)
def one(n):
    try:
        f=requests.get('https://api.polyhaven.com/files/'+n,headers=H,timeout=60).json()
        if kind=='hdri': q=f['hdri'].get(res) or f['hdri']['8k'];dl(q['hdr']['url'],f'hdri/{n}.hdr');return n,q['hdr']['size']//1000000
        if kind=='model':
            g=f['gltf'].get(res) or f['gltf']['1k'];g=g['gltf'];dl(g['url'],f'model/{n}/{n}.gltf');s=g['size']
            for k,v in g['include'].items(): dl(v['url'],f'model/{n}/{k}');s+=v['size']
            return n,s//1000000
        s=0
        for m in('Diffuse','nor_gl','Rough','Displacement','AO'):
            if m in f: q=f[m].get(res) or f[m]['2k'];q=q.get('jpg') or q.get('png');dl(q['url'],f'tex/{n}/{m}.'+q['url'].rsplit('.',1)[1]);s+=q['size']
        return n,s//1000000
    except Exception as e: return n,'ERR '+str(e)[:80]
with ThreadPoolExecutor(6) as X: print(list(X.map(one,names)))

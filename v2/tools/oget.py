"""oget.py uid... - fetch CC-BY / CC0 models from Objaverse and keep a credit line for each"""
import requests,gzip,json,os,sys
from concurrent.futures import ThreadPoolExecutor
O='/home/user/bird-world/v2/obja/';B='https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
p=O+'paths.json'
if not os.path.exists(p): open(p,'wb').write(gzip.decompress(requests.get(B+'object-paths.json.gz',timeout=100).content))
P=json.load(open(p));R={r[0]:r for r in json.load(open(O+'index.json'))};cr=O+'credits.json';C=json.load(open(cr)) if os.path.exists(cr) else {}
def one(u):
    f=O+f'glb/{u}.glb';os.makedirs(O+'glb',exist_ok=True)
    if not os.path.exists(f):
        for k in range(3):
            try: r=requests.get(B+P[u],timeout=110);r.raise_for_status();open(f,'wb').write(r.content);break
            except Exception as e: print(u,str(e)[:90])
        else: return
    r=R[u];C[u]={'name':r[1],'author':r[4],'licence':'CC0' if r[3]=='cc0' else 'CC BY 4.0','url':r[7]};return u[:6],r[1][:30],os.path.getsize(f)//1000000
with ThreadPoolExecutor(6) as X: [print(q) for q in X.map(one,sys.argv[1:])]
json.dump(C,open(cr,'w'),indent=1,ensure_ascii=False)

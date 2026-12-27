import requests,re,json
from concurrent.futures import ThreadPoolExecutor
H={'User-Agent':'Mozilla/5.0'};D={}
def g(q):
    try: h=requests.get(f'https://mixkit.co/free-stock-video/{q}/',headers=H,timeout=40).text
    except Exception as e: return q,{}
    return q,{m[1]:m[0] for m in re.findall(r'href="/free-stock-video/([a-z0-9\-]+?)-(\d+)/"',h)}
Q=['autumn','autumn-leaves','china','drone-mountain','mountain-lake','aerial-town','old-town','village','street','people-walking','lake','asia','japan','temple','rooftop','forest-aerial','yellow-leaves','park','pagoda','birds-flying','bird','roof','city-aerial','pedestrians']
with ThreadPoolExecutor(6) as X:
    for q,d in X.map(g,Q): print(q,len(d));D.update({k:(v,q) for k,v in d.items()})
json.dump(D,open('mixkit.json','w'));print(len(D))
K=('china','chinese','japan','asia','temple','pagoda','leav','autumn','roof','village','town','mountain','lake','street','bird','alley','tree')
for k,(v,q) in sorted(D.items(),key=lambda x:x[1][1]):
    if any(w in v for w in K): print(k,v[:75],q)

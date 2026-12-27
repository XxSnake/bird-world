"""commons.py out.json query... - search Wikimedia Commons politely; keep title, size, licence, author, thumb url."""
import requests,json,sys,time,re
S=requests.Session();S.headers['User-Agent']='SceneReferenceCollector/1.0 (python-requests)'
def api(**k):
    for i in range(60):
        r=S.get('https://commons.wikimedia.org/w/api.php',params={'format':'json','maxlag':'5',**k},timeout=60)
        if r.status_code==200 and 'error' not in r.json(): return r.json()
        time.sleep(min(6,float(r.headers.get('retry-after',2))+.25*i))
    return {}
import os
D=json.load(open(sys.argv[1])) if os.path.exists(sys.argv[1]) else {}
for q in sys.argv[2:]:
    a=dict(action='query',prop='imageinfo',iiprop='url|size|mime|extmetadata',iiurlwidth='1280',iiextmetadatafilter='LicenseShortName|Artist|DateTimeOriginal|ImageDescription')
    if q.startswith('Category:'): a.update(generator='categorymembers',gcmtitle=q,gcmtype='file',gcmlimit='100')
    else: a.update(generator='search',gsrsearch=q,gsrnamespace='6',gsrlimit='50')
    P=api(**a).get('query',{}).get('pages',{});n=0
    for p in P.values():
        ii=(p.get('imageinfo') or [None])[0]
        if not ii or p['title'] in D: continue
        m=ii.get('extmetadata',{});g=lambda k:re.sub('<[^>]+>','',str(m.get(k,{}).get('value','')))[:160].strip()
        D[p['title']]=dict(q=q,w=ii.get('width'),h=ii.get('height'),mime=ii.get('mime'),dur=ii.get('duration'),url=ii['url'],thumb=ii.get('thumburl'),lic=g('LicenseShortName'),by=g('Artist'),date=g('DateTimeOriginal'),desc=g('ImageDescription'));n+=1
    print(q,len(P),'new',n,flush=True);json.dump(D,open(sys.argv[1],'w'),ensure_ascii=False,indent=0);time.sleep(1.2)
json.dump(D,open(sys.argv[1],'w'),ensure_ascii=False,indent=0);print(len(D))

"""freesound.py "query" [min_s max_s] - lists CC0 recordings (id, seconds, downloads, title, user)
freesound.py get id ... - checks the licence on the sound's own page, saves the high-quality preview and a line for the credits"""
import sys,re,html,json,os,time,requests
D=os.path.dirname(os.path.abspath(__file__))+'/../sound/rec/';H={'User-Agent':'Mozilla/5.0 (X11; Linux x86_64)'};J=D+'credits.json'
def find(q,a=0,b=9999,n=14):
    h=requests.get('https://freesound.org/search/',params=dict(q=q,f=f'license:"Creative Commons 0" duration:[{a} TO {b}]',s='Downloads (most first)'),headers=H,timeout=40).text;o=[]
    for m in re.finditer(r'data-sound-id="(\d+)"\s+data-username="([^"]*)"\s+data-user-id="(\d+)"(.*?)tabindex',h,re.S):
        g=lambda k:html.unescape((re.search(k+r'="([^"]*)"',m[4]) or [0,''])[1]);o.append((m[1],round(float(g('data-duration') or 0)),g('data-num-downloads'),g('data-title')[:80],m[2],g('data-mp3')))
    return o[:n]
if __name__=='__main__':
    if sys.argv[1]=='get':
        C=json.load(open(J)) if os.path.exists(J) else {}
        for i in sys.argv[2:]:
            if i in C: continue
            for k in range(6):
                h=requests.get(f'https://freesound.org/s/{i}/',headers=H,timeout=40);t=h.text
                if h.status_code==200 and '<title>' in t: break
                print('wait',i,h.status_code);time.sleep(20*(k+1))
            else: continue
            l=re.search(r'creativecommons\.org/(publicdomain/zero|licenses/[a-z\-]+)/[\d.]+',t);m=re.search(r'https://cdn\.freesound\.org/previews/\d+/'+i+r'_\d+-[lh]q\.mp3',t);ti=html.unescape(re.search(r'<title>([^<]*)',t)[1]);l=l[0] if l else '?'
            if 'publicdomain/zero' not in l: print('NOT CC0',i,l);continue
            open(D+i+'.mp3','wb').write(requests.get(m[0].replace('-lq','-hq'),headers=H,timeout=120).content);C[i]=dict(title=ti,url=h.url,licence='CC0 1.0');json.dump(C,open(J,'w'),indent=1,ensure_ascii=False);print('ok',i,ti[:90],os.path.getsize(D+i+'.mp3')//1000,'kB');time.sleep(5)
    else:
        for r in find(sys.argv[1],*sys.argv[2:4]): print(*r[:5],sep=' | ')

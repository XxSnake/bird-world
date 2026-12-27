"""credits.py - rewrite the two model/texture lists of CREDITS.md from what the scene code really loads"""
import json,re,glob,os
R=os.path.dirname(os.path.abspath(__file__))+'/../';src=''.join(open(f).read() for f in glob.glob(R+'scene/*.py'));C=json.load(open(R+'obja/credits.json'));s=open(R+'CREDITS.md').read()
used={u:c for u,c in C.items() if re.search(r"['\"]"+u[:6],src)};row=lambda c:f"| {c['name']} | {c['author']} | {c['licence']} | {c['url']} |"
old=[l for l in s.split('\n') if l.startswith('| ') and 'sketchfab.com' in l];keep=[l for l in old if any(c['url'] in l for c in C.values()) ];new=[row(c) for u,c in used.items() if not any(c['url'] in l for l in old)]
if new: s=s.replace(old[-1],old[-1]+'\n'+'\n'.join(new))
for head,d in(('贴图：','ph/tex'),('模型：','ph/model')):
    n=sorted(x for x in os.listdir(R+d) if x in src or head=='模型：' or f'{head}' and x in s);s=re.sub(head+'[^\n]*',head+'、'.join(n),s,count=1)
open(R+'CREDITS.md','w').write(s);print('added',new,'| not loaded by code:',[c['name'] for u,c in C.items() if u not in used][:20])

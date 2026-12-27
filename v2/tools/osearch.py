import json,re,sys
R=json.load(open('/home/user/bird-world/v2/obja/index.json'))
for q in sys.argv[1:]:
    q,*lim=q.split('@');lim=int(lim[0]) if lim else 14;P=[re.compile(w,re.I) for w in q.split('&')]
    h=[r for r in R if all(p.search(r[1]+' | '+r[6]) for p in P)];h.sort(key=lambda r:-(r[5]+40*bool(P[0].search(r[1]))))
    print(f'== {q}: {len(h)}');[print(' ',r[0][:32],r[1][:46],'|f',r[2],'|',r[3],'|♥',r[5],'|',r[4][:18],'|',r[6][:50]) for r in h[:lim]]

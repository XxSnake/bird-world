"""rounds.py - carries the blind log over to the making-of: one picture of every judged shot of ours, as the judges got it, beside its scores (making/rounds). Rounds whose clips are gone keep their scores and have no picture"""
import json,os,re,cv2,glob
R='/home/user/bird-world/v2/';C=os.environ.get('CLIPS','/tmp/claude-0/s/765087100334/scratchpad/clips')+'/';M=R+'making/rounds/';T=json.load(open(M+'index.json'));H={(t['i'],t['round'],t['shot']) for t in T};n=0
for i,l in enumerate(open(R+'blind/log.jsonl')):
    L=json.loads(l);r=L['round'];kf=R+f'blind/{r}.key.json';K=json.load(open(kf)) if os.path.exists(kf) else {}
    for s,name in L['ours']:
        sh=re.sub(r'_(exam|tail|key)$','',str(name));s=s if isinstance(s,list) else [s]
        if (i,r,sh) in H or i<=110: continue
        im='';code=[c for c,v in K.items() if not v.get('real') and os.path.basename(v['src']).startswith(sh)]
        for c in code:
            g=sorted(glob.glob(C+f'{r}/*/{c}/*.jpg'))
            if g and not im: im=f'{i:03d}_{sh}.jpg';cv2.imwrite(M+im,cv2.imread(g[len(g)//2]),[1,92])
        T.append(dict(i=i,round=r,shot=sh,score=s,img=im));n+=bool(im)
json.dump(sorted(T,key=lambda t:t['i']),open(M+'index.json','w'),ensure_ascii=False,indent=0);print(len(T),'entries,',n,'new pictures')

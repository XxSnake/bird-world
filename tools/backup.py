"""backup.py "message" - copy what a person needs to rebuild the film (code, scenes, edit lists, looks, judging log, credits; no footage of others, no assets, no frames) into the git clone, commit, push"""
import os,re,shutil,subprocess,sys
R='/home/user/bird-world';G='/home/user/bird-world-repo';SK={'ref','round','out','bin','people','geo','lib','ph','font','fonts','__pycache__','glb','meta','film_test','test','model','assets','.git'};EX=('.py','.sh','.md','.json','.txt','.c','.cpp','.h');NO={'v2/obja/index.json','v2/obja/paths.json'}
BAD=re.compile(rb'@(outlook|gmail|qq|163|hotmail)\.|ghp_[A-Za-z0-9]{20}|github_pat_|sk-[A-Za-z0-9]{20}|AKIA[0-9A-Z]{16}|BEGIN [A-Z ]*PRIVATE KEY|SESSDATA',re.I);keep={'.gitignore','README.md'};n=0
# small assets worth keeping: slow to gather by hand, or likely to vanish at the source. Left out on purpose: geo/osm_*.osm (mappers' names), geo/place.parquet (phones, mail addresses)
PACK=['v2/geo/'+x for x in('building.parquet','segment.parquet','water.parquet','b_wkb.npy','roads.pkl','infill.npy','dem20.npy','ponds.npy','tex/signs.png','tex/gate.png','tex/crumple.png')]+['v2/sound/music/clear-skies.mp3']+[f'v2/sound/rec/{x}.mp3' for x in(404663,420390,454092,467294,525052,568819,643531,688055,728743,734740,844604,848876)]+['v2/fonts/'+x+'-Regular.ttf' for x in('LiuJianMaoCao','MaShanZheng','ZCOOLXiaoWei')]+['v2/fonts/ofl/'+x+'-OFL.txt' for x in('liujianmaocao','mashanzheng','zcoolxiaowei')]
for d,ds,fs in os.walk(R):
    ds[:]=[q for q in ds if q not in SK]
    for f in fs:
        p=os.path.join(d,f);r=os.path.relpath(p,R);still=r.startswith('v2/film/stills/') and f.endswith('.jpg') and os.path.getsize(p)<1.5e6
        if os.path.islink(p) or r in NO or not(f.endswith(EX) or still) or os.path.getsize(p)>5e6 or f in('sun.json','fog.json'): continue
        b=open(p,'rb').read()
        if r!='tools/backup.py' and BAD.search(b): print('HELD BACK, looks private:',r);continue
        q=os.path.join(G,'README_v1.md' if r=='README.md' else r);os.makedirs(os.path.dirname(q),exist_ok=True);keep.add(os.path.relpath(q,G))
        if not os.path.exists(q) or open(q,'rb').read()!=b: open(q,'wb').write(b);n+=1
for r in PACK:
    p,q=os.path.join(R,r),os.path.join(G,r);keep.add(r);os.makedirs(os.path.dirname(q),exist_ok=True)
    if not os.path.exists(q) or os.path.getsize(q)!=os.path.getsize(p) or open(q,'rb').read()!=open(p,'rb').read(): shutil.copyfile(p,q);n+=1
run=lambda *a:subprocess.run(['git','-C',G,*a],capture_output=True,text=True)
for t in run('ls-files').stdout.splitlines():
    if t not in keep and t.startswith(('v2/','src/','tools/')): os.path.exists(os.path.join(G,t)) and os.remove(os.path.join(G,t))
print('files',len(keep),'changed',n,'size MB',round(sum(os.path.getsize(os.path.join(G,k)) for k in keep if os.path.exists(os.path.join(G,k)))/1e6,1))
if len(sys.argv)>1:
    run('add','-A');run('add','-f',*PACK);m=sys.argv[1]+'\n\n'+(open(R+'/out/.trailer').read() if os.path.exists(R+'/out/.trailer') else '');c=run('commit','-m',m);print(c.stdout[-300:] or c.stderr[-300:]);p=run('push','-u','origin','main');print(p.returncode,(p.stderr or p.stdout)[-300:])

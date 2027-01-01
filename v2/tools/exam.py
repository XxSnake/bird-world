"""exam.py round film.mp4 n_real shot=f1,..,f6 [shot=...] - stricter blind batch: several of our own shots, straight out of the finished film, against n_real real clips (shot@keys=... takes frames of film/<shot> by their own numbers, before they are in the film); prints two shuffled orders"""
import sys,os,json,random,subprocess,hashlib,glob,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from camera import *
R='/home/user/bird-world/v2/';W='/tmp/claude-0/s/765087100334/scratchpad/';rn,film,nr=sys.argv[1],sys.argv[2],int(sys.argv[3]);c=cv2.VideoCapture(film);spec=[]
for q in sys.argv[4:]:
    s,fr=q.split('=');keys=s.endswith('@keys');assert keys or '@' not in s,'write <shot>@keys=f1,..,f6 - anything else would silently take frames of the old film: '+q;s=s.split('@')[0];fr=[int(x) for x in fr.split(',')];assert len(fr)==6;d=f'{R}round/final/{rn}/{s}_exam';os.makedirs(d,exist_ok=True);spec.append(dict(src=d,real=False,group='A'))
    for f in fr:
        if keys: k=look(s);x=codec([shoot(lin(p:=f'{R}film/{s}/{f:04d}.exr',k.pop('raw',.22),k.pop('speck',False)),seed=f,sun=sun_of(p),fr=f,**k)],crf=24)[0]      # not in the film yet: rendered key frames, developed the same way
        else: c.set(1,f);ok,x=c.read();assert ok
        cv2.imwrite(f'{d}/{f:04d}.png',x)
C={'10050':1,'10090':1,'11123':1,'15590':2,'1611':1,'16123':1,'25065':2,'25102':2,'27163':2,'28611':1,'41417':1,'42490':1,'43126':2,'4437':1,'45258':2,'45270':2,'51783':2};n={k:0 for k in C}
for q in sorted(glob.glob(R+'blind/*.key.json')):
    for v in json.load(open(q)).values():
        k=v['src'].split('/')[-1][:-4]
        if k in n: n[k]+=1
r=random.SystemRandom();spec+=[dict(src=f'{R}ref/ctl/{k}.mp4',t=C[k]+r.random(),real=True,group='A') for k in sorted(C,key=lambda k:(n[k],r.random()))[:nr]]
json.dump(spec,open(f'{W}{rn}.json','w'));subprocess.run([sys.executable,R+'tools/blind.py',rn,f'{W}{rn}.json'],cwd=W,check=True,stdout=subprocess.DEVNULL)
D=sorted(glob.glob(f'{W}clips/{rn}/A/*'));assert len(D)==len(spec)
for q in D: assert len({hashlib.md5(open(x,'rb').read()).hexdigest() for x in glob.glob(q+'/*.jpg')})==6,q
for _ in(0,1): r.shuffle(D);print('\n'.join(D),'\n')

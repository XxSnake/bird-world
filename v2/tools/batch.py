"""batch.py round shot_part f1,...,f6 [src | film.mp4 [first]] - blind batch from finished frames (film/<shot>, or src): develops them, adds five real clips not used in the last batches, prints two shuffled orders"""
import sys,os,json,random,subprocess,hashlib,glob,cv2;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from camera import *
R='/home/user/bird-world/v2/';W='/tmp/claude-0/s/765087100334/scratchpad/';rn,name,fr=sys.argv[1:4];shot=name.split('_')[0];src=sys.argv[4] if len(sys.argv)>4 else R+'film/'+shot;d=f'{R}round/final/{rn}/{name}';os.makedirs(d,exist_ok=True)
if src.endswith('.mp4'):                                                                       # straight out of the finished video: film frame numbers, minus the film frame at which that video starts
    c=cv2.VideoCapture(src)
    for f in map(int,fr.split(',')): c.set(1,f-int(sys.argv[5] if len(sys.argv)>5 else 0));ok,x=c.read();assert ok;cv2.imwrite(f'{d}/{f:04d}.png',x)
else:
  for f in map(int,fr.split(',')): p=f'{src}/{f:04d}.exr';k=look(shot);c=lin(p,k.pop('raw',.22),k.pop('speck',False));cv2.imwrite(f'{d}/{f:04d}.png',codec([shoot(c,seed=f,sun=sun_of(p),**k)],crf=24)[0])
C={'10050':1,'10090':1,'11123':1,'15590':2,'1611':1,'16123':1,'25065':2,'25102':2,'27163':2,'28611':1,'41417':1,'42490':1,'43126':2,'4437':1,'45258':2,'45270':2,'51783':2};n={k:0 for k in C}
for q in sorted(glob.glob(R+'blind/*.key.json')):
    for v in json.load(open(q)).values():
        k=v['src'].split('/')[-1][:-4]
        if k in n: n[k]+=1
r=random.SystemRandom();pick=sorted(C,key=lambda k:(n[k],r.random()))[:5]                    # the least used first
json.dump([dict(src=d,real=False,group='A')]+[dict(src=f'{R}ref/ctl/{k}.mp4',t=C[k]+r.random(),real=True,group='A') for k in pick],open(f'{W}{rn}.json','w'));subprocess.run([sys.executable,R+'tools/blind.py',rn,f'{W}{rn}.json'],cwd=W,check=True,stdout=subprocess.DEVNULL)
D=sorted(glob.glob(f'{W}clips/{rn}/A/*'));assert len(D)==6
for q in D: assert len({hashlib.md5(open(x,'rb').read()).hexdigest() for x in glob.glob(q+'/*.jpg')})==6,q
for _ in(0,1): r.shuffle(D);print('\n'.join(D),'\n')

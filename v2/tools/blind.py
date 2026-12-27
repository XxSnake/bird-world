"""blind.py round spec.json - make an honest blind test.
spec: [{"src":"video.mp4","t":12.5,"real":true,"group":"A"}, ...]. Every clip becomes 6 frames, 0.4 s apart, 1280x720, same JPEG quality, random code name.
The answers go to v2/blind/<round>.key.json, never next to the pictures."""
import sys,json,os,random,cv2,numpy as np,glob
rnd,spec=sys.argv[1],json.load(open(sys.argv[2]));O=f'/tmp/claude-0/s/765087100334/scratchpad/clips/{rnd}';K='/home/user/bird-world/v2/blind';os.makedirs(O,exist_ok=True);os.makedirs(K,exist_ok=True)
R=random.SystemRandom();key={};groups={}
def frames(s):
    if os.path.isdir(s['src']):
        f=sorted(glob.glob(s['src']+'/*.png'))or sorted(glob.glob(s['src']+'/*.jpg'));n=len(f);ix=[int(round(k)) for k in np.linspace(s.get('a',0),s.get('b',n-1),6)];return [cv2.imread(f[i]) for i in ix]
    c=cv2.VideoCapture(s['src']);fps=c.get(5);o=[]
    for k in range(6):
        c.set(1,int((s['t']+k*.4)*fps));ok,i=c.read()
        if ok: o.append(i)
    return o
R.shuffle(spec)
for s in spec:
    code=''.join(R.choice('abcdefghjkmnpqrstuvwxyz23456789') for _ in range(5));d=f"{O}/{s['group']}/{code}";os.makedirs(d)
    for k,i in enumerate(frames(s)):
        h,w=i.shape[:2];t=16/9
        if w/h>t: q=int(h*t);i=i[:,(w-q)//2:(w+q)//2]
        elif w/h<t: q=int(w/t);i=i[(h-q)//2:(h+q)//2]
        i=cv2.resize(i,(1280,720),interpolation=cv2.INTER_AREA);cv2.imwrite(f'{d}/{k+1}.jpg',i,[cv2.IMWRITE_JPEG_QUALITY,90])
    key[code]=dict(real=s['real'],src=s['src'],t=s.get('t'),group=s['group']);groups.setdefault(s['group'],[]).append(code)
json.dump(key,open(f'{K}/{rnd}.key.json','w'),indent=0)
for g in sorted(groups): print(f'{O}/{g}',sorted(groups[g]))

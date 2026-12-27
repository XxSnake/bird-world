"""Sound of "The World in a Bird's Eyes". Everything here is synthesised; nothing is sampled.
Reads out/flight.csv (bin/dumpcam) so that air, wings, leaves and music follow the actual flight.
usage: python3 tools/sound.py out/sound.wav"""
import numpy as np, sys, wave
from scipy import signal
SR=48000; DUR=108.0; N=int(SR*DUR); TAIL=int(SR*6); M=N+TAIL
rng=np.random.default_rng(11); tt=np.arange(M)/SR
F=np.genfromtxt('out/flight.csv',delimiter=',',names=True)
ft=F['t']; P=np.c_[F['x'],F['y'],F['z']]; D=np.c_[F['dx'],F['dy'],F['dz']]; ddt=ft[1]-ft[0]
speed=np.linalg.norm(np.gradient(P,ddt,axis=0),axis=1)
def ctl(v,sm=.05):                       # control curve at audio rate
    k=max(3,int(sm/ddt))|1; w=np.hanning(k+2)[1:-1]; v=np.convolve(np.pad(v,k//2,mode='edge'),w/w.sum(),'valid')
    return np.interp(tt,ft,v)
def keys(*k): k=np.array(k,float); return np.interp(tt,k[:,0],k[:,1])
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
def bp(x,lo,hi,o=2): return signal.sosfilt(signal.butter(o,[lo,hi],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,'high',fs=SR,output='sos'),x)
def pink(n):
    X=np.fft.rfft(rng.standard_normal(n)); f=np.fft.rfftfreq(n,1/SR); X[1:]/=np.sqrt(np.maximum(f[1:],20)/20); X[0]=0; y=np.fft.irfft(X,n); return y/y.std()
def st(): return np.stack([pink(M),pink(M)])
def pan(x,p): a=(np.clip(p,-1,1)+1)*np.pi/4; return np.stack([x*np.cos(a),x*np.sin(a)])
wind=ctl(F['wind'],.1); spd=ctl(speed,.12); hgt=ctl(F['h'],.1); world=np.interp(tt,ft,F['world'])
near_leaf=ctl(np.exp(-((F['h']-7.5)/3.8)**2)+.25,.2)           # how much canopy is around the ears
high=ss(11,24,hgt)
out=np.zeros((2,M)); wet=np.zeros((2,M))
def add(x,g=1,w=0): 
    global out,wet
    out+=x*g; wet+=x*g*w
# ---------------------------------------------------------------- air of the place
a=st(); bed=np.stack([hp(lp(c,480),110) for c in a]); add(bed*(.0042+.013*np.clip(wind,0,2)**1.3)*(1-.75*ss(66.8,68.2,tt)*(1-ss(73,78,tt))),1)
b=st(); mid=np.stack([bp(c,300,1500) for c in b]); add(mid*(.002+.013*np.clip(wind-.15,0,2)**1.4)*(1-.9*high),1)
# leaves: a dry shimmer made of band noise broken into grains, thicker with wind and closeness
def grains(rate,lo,hi,n=M):
    y=np.zeros(n); r=np.maximum(rate,0)/SR; idx=np.nonzero(rng.random(n)<r)[0]; amp=rng.gamma(1.2,.6,idx.size); y[idx]=amp*rng.choice([-1,1],idx.size)
    L=int(.012*SR); env=np.exp(-np.arange(L)/(.0022*SR)); ker=bp(rng.standard_normal(L+400),lo,hi)[400:]*env; return signal.fftconvolve(y,ker/np.abs(ker).max())[:n]
gr=np.clip(wind,.05,2.2)**1.5*near_leaf*(1-.97*high)
fizz=np.stack([bp(c,2600,8500) for c in st()])
add(fizz*gr*.0085*(1+.35*np.interp(tt,np.linspace(0,114,900),rng.standard_normal(900))),1,.15)
for ch in range(2):
    g=grains(260*gr+14,2200,9000); x=np.zeros((2,M)); x[ch]=g; add(x,.020,.2)
# the golden wave: surf made of leaves, approaching from the mountain, breaking over us at 60 s
surge=ss(53,60.0,tt)**2.2*(1-ss(60.6,67.0,tt)*.72)*(1-ss(66.4,67.3,tt))
s=st(); low=np.stack([bp(c,95,420) for c in s]); body=np.stack([bp(c,500,3200) for c in s]); top=np.stack([hp(c,3500) for c in s])
swell=1+.25*np.sin(2*np.pi*.9*(tt-60)+.6)*ss(58,60,tt)
add(low*surge*swell*.075+body*surge*swell*.050+top*surge**1.6*.030,1,.12)
# ---------------------------------------------------------------- our own body
air=st(); v=np.clip(spd/8,0,1.6)
lo_=np.stack([bp(c,180,700) for c in air]); hi_=np.stack([bp(c,700,2600) for c in air])
flut=1+.25*np.interp(tt,np.linspace(0,114,4000),signal.savgol_filter(rng.standard_normal(4000),9,2))
quiet=1-.72*ss(67.2,69,tt)*(1-ss(98,99.5,tt)*.5)
add((lo_*v**2*.045+hi_*v**3*.030)*flut*quiet,1)
fl=F['flap']; bu=F['burst']; ts=[]
d=np.gradient(fl); 
for i in range(1,len(fl)-1):
    if fl[i]>fl[i-1] and fl[i]>=fl[i+1] and fl[i]>.35: ts.append((ft[i],fl[i]))
wb=np.zeros((2,M)); L=int(.075*SR); e=np.arange(L)/SR; 
for k,(t0,am) in enumerate(ts):
    i=int(t0*SR); n=rng.standard_normal(L+600); sl=.38 if 46<t0<60 else 1; f1=520*(.75+.25*sl)*rng.uniform(.92,1.08)
    env=np.sin(np.pi*np.clip(e/.058,0,1))**1.6; x=bp(n,f1*.55,f1*2.0)[600:]*env*.085+np.sin(2*np.pi*(95*e-240*e*e))*np.exp(-e/.016)*.055
    p=.30*(-1)**k; wb[:,i:i+L]+=pan(x,p)*am
gain=keys((0,.0),(13,.0),(13.3,1.1),(16,.75),(27,.6),(40,.7),(41,.8),(45,.9),(60,.6),(67,.5),(98,.5),(100.8,1),(108,0)); add(wb*gain,.85,.10)
# ruffle: feathers settling after landing, a shake on waking
def ruffle(t0,g,n=9,span=.45):
    for j in range(n):
        i=int((t0+span*j/n)*SR); L=int(.05*SR); e=np.arange(L)/L; x=bp(rng.standard_normal(L+400),900,4200)[400:]*np.sin(np.pi*e)**2*g*np.sin(np.pi*(j+.5)/n); wb2=pan(x,.35*(-1)**j); out[:,i:i+L]+=wb2
ruffle(6.7,.018); ruffle(41.35,.016,6,.3); ruffle(100.95,.022,8,.4)
def tick(t0,g=.02,p=0):                   # claws on bark / tile
    i=int(t0*SR); L=int(.03*SR); e=np.arange(L)/SR; x=(bp(rng.standard_normal(L+400),1500,5200)[400:]*np.exp(-e/.003)+.5*np.sin(2*np.pi*720*e)*np.exp(-e/.006))*g; out[:,i:i+L]+=pan(x,p); wet[:,i:i+L]+=pan(x,p)*.3
for t0 in (7.18,8.6,9.8,11.1,13.05,41.2,41.27,42.5,43.55,44.62,100.77,100.84,101.75,103.35): tick(t0,.022,rng.uniform(-.3,.3))
def leafpass(t0,g,p0,p1):                 # one leaf turning over beside the ear: papery, a dozen soft taps, crossing the head
    i=int(t0*SR); rate=rng.uniform(13,19); n=int(rng.integers(6,11))
    for j in range(n):
        q=j/(n-1); L=int(.034*SR); e=np.arange(L)/L; x=bp(rng.standard_normal(L+400),1800,rng.uniform(5200,8200))[400:]*np.sin(np.pi*e**.6)**2*g*np.sin(np.pi*(j+.7)/(n+.4))**1.5*rng.uniform(.6,1); k=i+int((j/rate+rng.uniform(-.006,.006))*SR); y=pan(x,p0+(p1-p0)*q); out[:,k:k+L]+=y; wet[:,k:k+L]+=y*.35
for t0,g,p0,p1 in ((67.35,.017,-.7,.2),(67.95,.011,.8,.3),(68.35,.020,-.3,-.9),(68.95,.013,.2,.9),(69.25,.024,.6,-.5),(69.95,.013,-.8,-.2),(70.45,.016,.1,.8),(71.2,.010,-.6,-.9)): leafpass(t0,g,p0,p1)
# ---------------------------------------------------------------- living things around
def chirp(t0,f0,f1,dur,g,p,h=.25,w=.45,vib=0):
    i=int(t0*SR); L=int(dur*SR); e=np.arange(L)/L; f=f0+(f1-f0)*e**.7+vib*np.sin(2*np.pi*28*e*dur); ph=2*np.pi*np.cumsum(f)/SR; x=(np.sin(ph)+h*np.sin(2*ph))*np.sin(np.pi*e)**.8*g
    if i+L<M: y=pan(x,p); out[:,i:i+L]+=y; wet[:,i:i+L]+=y*w
def sparrow(t0,g,p):
    t=t0
    for _ in range(rng.integers(2,6)): f=rng.uniform(3300,4700); chirp(t,f,f*rng.uniform(.72,1.22),rng.uniform(.045,.09),g*rng.uniform(.6,1),p+rng.uniform(-.05,.05)); t+=rng.uniform(.09,.26)
def bulbul(t0,g,p):
    t=t0
    for f0,f1,d in ((2300,2900,.12),(2950,2500,.10),(2500,3300,.16),(3200,2350,.20)): chirp(t,f0*rng.uniform(.97,1.03),f1,d,g,p,.12,.8); t+=d+rng.uniform(.03,.08)
t=1.6
while t<107:
    if not(56.5<t<76): sparrow(t,.012*rng.uniform(.4,1)*(1 if t<66 else .5),rng.uniform(-.9,.9))
    t+=rng.uniform(1.4,4.2)
for t0,g,p in ((2.4,.010,-.7),(8.9,.012,.6),(19.5,.012,-.8),(25.0,.012,.7),(42.0,.013,-.5),(80.5,.006,.5),(94.0,.007,-.6),(102.6,.012,.7)): bulbul(t0,g,p)
def me(t0,g=.030): chirp(t0,3700,5200,.055,g,0,.2,.35); chirp(t0+.085,5100,4100,.075,g*.8,0,.2,.35)   # our own small voice
for t0 in (6.95,12.75,43.65,101.3): me(t0,.022)
def gull(t0,g,p):
    t=t0
    for k in range(rng.integers(2,4)):
        L=int(rng.uniform(.28,.42)*SR); e=np.arange(L)/L; f=(900+520*np.sin(np.pi*e**.6))*rng.uniform(.95,1.05); ph=2*np.pi*np.cumsum(f)/SR; x=(np.sin(ph)+.6*np.sin(2*ph)+.35*np.sin(3*ph))*np.sin(np.pi*e)**.7*g; i=int(t*SR); y=pan(x,p); out[:,i:i+L]+=y*.5; wet[:,i:i+L]+=y*1.4; t+=rng.uniform(.42,.6)
for t0,g,p in ((75.6,.0045,.7),(78.2,.007,.35),(80.4,.006,-.2),(82.6,.004,-.7)): gull(t0,g,p)
# street: a far murmur of voices without words, footsteps in leaves, a bicycle
def voice(n,f0):
    pr=int(n/SR*4.2)+3; syl=np.interp(np.arange(n)/SR,np.arange(pr)/4.2+rng.uniform(-.05,.05,pr),rng.choice([0,.15,.6,1,.8],pr)); phr=(np.interp(np.arange(n)/SR,np.arange(0,n/SR+4,1.7),rng.random(int(np.ceil((n/SR+4)/1.7))))>.42).astype(float); phr=lp(phr,3,1); syl=lp(syl,9,1)*phr
    f=f0*(1+.13*np.interp(np.arange(n)/SR,np.arange(pr)/4.2,rng.standard_normal(pr))); ph=np.cumsum(f)/SR; src=signal.sawtooth(2*np.pi*ph)*.6+.12*rng.standard_normal(n); y=np.zeros(n)
    for fc,q,g in ((rng.uniform(420,720),90,1),(rng.uniform(1000,1700),130,.55),(2500,220,.18)): y+=g*bp(src,fc-q,fc+q,1)
    return y*syl
n8=M//4; mur=np.zeros((2,M)); SRo=SR
for k in range(9):
    y=voice(M,rng.choice([112,128,146,195,214,235])*rng.uniform(.95,1.05)); mur+=pan(y,rng.uniform(-.9,.9))
mur=np.stack([lp(hp(c,220),1900) for c in mur]); mur/=mur.std()
crowd=keys((0,.10),(6,.22),(13,.30),(17,.16),(26,.18),(28.5,.75),(31,1.0),(35,.75),(38,.5),(41,.45),(46,.40),(50,.62),(54,.40),(58,.15),(61,.1),(66,.04),(68,0),(76,.03),(92,.05),(98,.18),(101,.30),(106,.10),(108,.10),(114,0)); add(mur*crowd,.0062,.9)
steps=np.zeros((2,M)); t=27.5
while t<54:
    L=int(.12*SR); e=np.arange(L)/SR; x=bp(rng.standard_normal(L+400),900,5200)[400:]*np.sin(np.pi*np.clip(e/.12,0,1))**1.5*rng.uniform(.5,1); steps[:,int(t*SR):int(t*SR)+L]+=pan(x,.55*np.sin(t*.9)); t+=rng.uniform(.42,.60) if t<46 else rng.uniform(.9,1.3)
add(steps*keys((0,0),(27.5,0),(30,1),(33,.8),(38,.9),(41,.2),(48,.5),(51,.7),(54,0),(114,0)),.0075,.3)
def bell(t0,f,g,p,dec=1.1,parts=((1,1,1),(2.76,.55,.7),(5.40,.28,.45),(8.93,.12,.25)),w=.5):
    L=int(min(dec*5,6)*SR); i=int(t0*SR); 
    if i+L>M: L=M-i
    e=np.arange(L)/SR; x=sum(a*np.sin(2*np.pi*f*r*e+rng.uniform(0,6))*np.exp(-e/(dec*d)) for r,a,d in parts if f*r<18000)*g*(1-np.exp(-e/.0008)); y=pan(x,p); out[:,i:i+L]+=y; wet[:,i:i+L]+=y*w
for t0,g,p in ((30.25,.016,-.35),(30.40,.018,-.32),(31.05,.020,-.15),(31.20,.022,-.1)): bell(t0,2350,g,p,.35)          # bicycle bell
for t0 in np.concatenate([np.sort(rng.uniform(34,45.5,11)),np.sort(rng.uniform(56.5,64,20)),np.sort(rng.uniform(93,104,7))]):    # iron wind-bells under the eaves
    bell(t0,rng.choice([1174.7,1318.5,1480,1760,1975.5])*rng.uniform(.997,1.003),.0075*rng.uniform(.4,1),rng.uniform(-.8,.8),.8,((1,1,1),(2.31,.5,.8),(3.86,.3,.5),(5.9,.12,.3)),.9)
bell(69.6,587.33,.012,.1,2.6,((1,1,1),(2.0,.3,.8),(2.76,.35,.6),(5.4,.1,.3)),1.0)                                              # one far temple bell in the silence
# ---------------------------------------------------------------- music: D pentatonic, plucked strings, bowed air, one flute line
N2=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def hz(s): k=N2[s[0]]+(1 if '#' in s else 0)+12*(int(s[-1])+1); return 440*2**((k-69)/12)
mus=np.zeros((2,M)); mw=np.zeros((2,M))
_pc={}
def pluck(t0,note,g=.1,p=0,bright=.5,dec=.9965,w=.55):
    f=hz(note); L=int(SR*4.5); per=SR/f; n=int(per); key=(note,round(bright,1),dec)
    if key not in _pc:
        ex=rng.uniform(-1,1,n); ex=signal.lfilter([bright],[1,-(1-bright)],ex); ex-=ex.mean(); x=np.zeros(L); x[:n]=ex
        A=np.zeros(n+2); A[0]=1; A[n]=A[n+1]=-dec*.5; y=signal.lfilter([1],A,x)       # Karplus-Strong as an IIR comb
        y=np.interp(np.arange(L)*(n+.5)/per,np.arange(L),y)                                  # fine tuning
        y=y+.35*bp(y,180,420,1)+.2*bp(y,900,1600,1); y=lp(y,6500,1); e=np.arange(L)/SR; y*=np.exp(-e/1.9); _pc[key]=y/np.abs(y).max()
    i=int(t0*SR); y=pan(_pc[key]*g*1.5,p); L=min(L,M-i); mus[:,i:i+L]+=y[:,:L]; mw[:,i:i+L]+=y[:,:L]*w
def pad(t0,t1,notes,g,att=2.0,rel=2.5,cut=1400,w=.6):
    i=int(t0*SR); L=min(int((t1-t0+rel)*SR),M-i); e=np.arange(L)/SR; env=ss(0,att,e)*(1-ss(t1-t0,t1-t0+rel,e)); y=np.zeros((2,L))
    for nt in notes:
        f=hz(nt)
        for k in range(6):
            det=f*2**(rng.uniform(-6,6)/1200); vb=1+.0022*np.sin(2*np.pi*rng.uniform(4.2,5.4)*e+rng.uniform(0,6))*ss(.5,2.5,e); ph=np.cumsum(det*vb)/SR+rng.random(); x=signal.sawtooth(2*np.pi*ph); y+=pan(x,rng.uniform(-.8,.8))
    y=np.stack([lp(lp(c,cut),cut*1.6) for c in y])*env*g/np.sqrt(len(notes)*6); mus[:,i:i+L]+=y; mw[:,i:i+L]+=y*w
def flute(seq,g,p=0,w=.75):
    for t0,nt,d in seq:
        f=hz(nt); L=int((d+.35)*SR); i=int(t0*SR); e=np.arange(L)/SR; env=ss(0,.09,e)*(1-ss(d,d+.35,e))*(1+.10*np.sin(2*np.pi*4.9*e)*ss(.35,.9,e)); vb=2**((.10*np.sin(2*np.pi*4.9*e+.5)*ss(.35,.9,e)-.45*np.exp(-e/.028))/12); ph=2*np.pi*np.cumsum(f*vb)/SR
        x=np.sin(ph)+.32*np.sin(2*ph)+.12*np.sin(3*ph)+.05*np.sin(4*ph); br=bp(rng.standard_normal(L),f*.9,f*2.4,1)*.22; x=(x+br)*env*g; y=pan(x,p); L=min(L,M-i); mus[:,i:i+L]+=y[:,:L]; mw[:,i:i+L]+=y[:,:L]*w
# I waking: light in a leaf
pad(-.0,5.6,('D3','A3'),.030,2.6,2.2,600)
for t0,n,g,p in ((.9,'A4',.055,-.2),(2.3,'D5',.050,.2),(3.7,'B4',.050,-.1),(5.0,'F#5',.060,.25),(5.9,'E5',.040,-.3),(6.6,'A5',.052,.1),(7.25,'D5',.040,-.3),(8.6,'B5',.036,.3),(9.85,'F#5',.040,-.2),(11.15,'E5',.036,.2),(12.4,'A5',.050,0)): pluck(t0,n,g,p,.45)
pad(8.8,13.3,('D3','A3','E4'),.026,2.5,.8,800)
# II leap and III forest: running plucks, a chord every four beats
bt=.30; pats={'D':['D4','A4','D5','F#5','E5','D5','A4','F#4'],'B':['B3','F#4','B4','D5','F#5','D5','B4','F#4'],'G':['G3','D4','B4','D5','E5','D5','B4','A4'],'A':['A3','E4','A4','B4','E5','B4','A4','E4']}
ch=['D','B','G','A','D','B','G','A']; t=14.1
pluck(13.62,'D3',.12,0,.6); pad(13.6,18.6,('D3','A3','F#4'),.052,.5,1.2,1500)
for c_,(r_) in zip(ch[:4],(('D3','A3','F#4'),('B2','F#3','D4'),('G2','D3','B3'),('A2','E3','B3'))):
    pad(t,t+8*bt,r_,.050,.7,1.0,1500)
    for k,nn in enumerate(pats[c_]): pluck(t+k*bt+rng.normal(0,.006),nn,(.070 if k%4==0 else .046)*rng.uniform(.88,1.08),.45*np.sin(k*1.3+t),.55)
    t+=8*bt
pluck(23.7,'D5',.05,.2); pluck(24.05,'A5',.05,-.2); pluck(24.6,'F#5',.045,.1); pad(23.4,26.6,('B2','F#3','A3','D4'),.040,1.0,.7,1100)
flute(((18.9,'A4',.55),(19.5,'B4',.28),(19.8,'D5',.85),(20.8,'E5',.30),(21.1,'D5',.28),(21.4,'B4',1.1)),.020,-.1)
# IV dive, then street
for k,nn in enumerate(['F#6','E6','D6','B5','A5','F#5','E5','D5','B4','A4','F#4','D4']): pluck(27.0+k*.105,nn,.050,.6-.1*k,.6)
pluck(28.35,'D3',.13,0,.7); pluck(28.35,'A3',.09,.1,.6); t=28.9; bt=.27
for c_ in ['D','G','D','A','B','G']:
    for k,nn in enumerate(pats[c_]):
        if k in (0,2,3,5,6) : pluck(t+k*bt*.5+rng.normal(0,.005),nn,(.060 if k==0 else .040)*rng.uniform(.85,1.1),.5*np.sin(k*2.1+t),.62,.9945)
    t+=4*bt*1.13
flute(((30.2,'D5',.26),(30.5,'E5',.26),(30.8,'F#5',.55),(31.5,'E5',.26),(31.8,'D5',.26),(32.1,'B4',.8),(33.2,'A4',.26),(33.5,'B4',.26),(33.8,'D5',.9)),.017,.15)
pad(28.6,36.0,('D3','A3','D4'),.030,1.2,2.0,1000)
# the white wall: only the shadow and a few notes
for t0,n,g,p in ((36.4,'A4',.05,.2),(37.3,'D5',.05,-.1),(38.2,'E5',.05,.25),(39.1,'B4',.045,-.2),(40.0,'F#5',.05,.1),(41.3,'D5',.045,0),(43.7,'A5',.050,.2)): pluck(t0,n,g,p,.45)
pad(37.0,44.6,('G2','D3','B3'),.026,2.0,2.0,800)
# V the leaf, time stretches
pad(45.2,50.0,('D3','A3','F#4','B4'),.036,2.4,2.4,1100); pad(49.8,54.2,('B2','F#3','D4','A4'),.038,2.2,2.4,1100); pad(54.0,58.4,('G2','D3','A3','D4'),.040,2.2,2.2,1200)
for t0,n,g,p in ((46.2,'F#5',.05,-.2),(47.9,'A5',.05,.2),(49.4,'B5',.045,-.1),(50.45,'D6',.050,.15),(52.0,'A5',.045,-.2),(53.6,'F#5',.045,.2),(55.2,'E5',.045,0),(56.8,'D5',.045,.1)): pluck(t0,n,g,p,.4)
flute(((46.6,'A4',1.5),(48.3,'D5',1.3),(49.8,'E5',.5),(50.4,'F#5',1.7),(52.4,'E5',.7),(53.2,'D5',.6),(53.9,'B4',1.9)),.019,0)
# VI the wave
pad(57.0,67.0,('A2','E3','A3','D4'),.055,3.0,.35,1700); pad(60.0,67.0,('D3','A3','D4','F#4','A4'),.075,1.6,.30,2400); pad(63.4,67.05,('A4','D5','E5'),.050,2.0,.25,3200)
t=60.4; bt=.21
for r in range(4):
    for k,nn in enumerate((['D4','A4','D5','E5','F#5','E5','D5','A4'],['G4','B4','D5','E5','B5','E5','D5','B4'],['A4','D5','E5','A5','B5','A5','E5','D5'],['D5','E5','F#5','A5','D6','A5','F#5','E5'])[r]): pluck(t,nn,.050+.012*r,.5*np.sin(k*1.7),.62); t+=bt-.004*r
# VII silence ... then the mountain
pad(72.4,80.0,('D2','D3','A3'),.085,3.4,3.0,1300); pad(73.8,80.0,('F#4','A4','D5'),.052,3.2,3.0,2300); pad(79.6,86.2,('B2','F#3','B3','D4','F#4'),.072,2.4,2.8,2000); pad(85.8,92.4,('G2','D3','B3','D4','A4'),.066,2.4,2.8,1900); pad(92.0,98.6,('A2','E3','A3','D4'),.052,2.2,3.0,1400); pad(98.2,104.5,('D3','A3'),.034,2.0,3.6,700)
flute(((74.9,'A4',1.0),(76.0,'D5',.9),(77.0,'E5',.45),(77.5,'F#5',2.1),(80.0,'E5',.55),(80.6,'D5',.55),(81.2,'B4',1.1),(82.4,'D5',1.9),(85.0,'E5',.6),(85.7,'F#5',.6),(86.4,'A5',1.7),(88.4,'F#5',.6),(89.1,'E5',.6),(89.8,'D5',2.2)),.030,0,.9)
for t0,n in ((74.3,'D3'),(77.6,'A4'),(79.6,'B2'),(82.6,'F#4'),(85.8,'G2'),(88.6,'D5'),(92.0,'A2')): pluck(t0,n,.075,0,.5)
for k,nn in enumerate(['A5','F#5','E5','D5','B4','A4','F#4','E4','D4']): pluck(94.4+k*.42+.03*k*k*.3,nn,.044,.4*np.sin(k*1.9),.45)
for t0,n,g,p in ((101.0,'A4',.045,-.2),(102.4,'D5',.045,.2),(103.9,'F#5',.040,-.1),(105.3,'E5',.038,.2),(106.7,'D5',.036,0)): pluck(t0,n,g,p,.4)
# ---------------------------------------------------------------- room of mountains
L=int(3.6*SR); e=np.arange(L)/SR; ir=np.stack([rng.standard_normal(L),rng.standard_normal(L)]); ir=np.stack([lp(c,5200,1)*.7+lp(c,1500,1)*np.exp(-e/2.0) for c in ir])*np.exp(-e/.85)*ss(0,.018,e); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
mg=keys((0,1),(108,1),(114,1))*(1-0*tt)
music=mus*mg; W1=np.stack([signal.fftconvolve(wet[c],ir[c])[:M] for c in range(2)]); W2=np.stack([signal.fftconvolve(mw[c]*mg,ir[c])[:M] for c in range(2)])
fx=out+W1*.55; mx=music+W2*.42
mix=fx*1.25+mx*.95
# the held breath above the trees: everything falls away
breath=1-ss(66.95,67.75,tt)*(1-ss(72.0,75.0,tt))*.62; mix=mix*breath
# seamless loop: whatever still rings at the end belongs to the beginning
loop=mix[:,:N].copy(); loop[:,:TAIL]+=mix[:,N:N+TAIL]*np.hanning(2*TAIL)[TAIL:]
X=int(.6*SR); r=np.linspace(0,1,X)
loop=np.stack([hp(np.concatenate([c[-SR:],c]),28)[SR:] for c in loop])
pk=np.abs(loop).max(); loop=np.tanh(loop/pk*1.25)/np.tanh(1.25)*.89
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); q=(np.clip(loop.T,-1,1)*8388607).astype('<i4'); w.writeframes(q.reshape(-1,1).view('u1').reshape(-1,4)[:,:3].tobytes()); w.close()
print('peak before limiting %.3f'%pk)
for a in range(0,108,6): m=loop[:,a*SR:(a+6)*SR]; print(f'{a:3d}-{a+6:3d}s rms {20*np.log10(m.std()+1e-9):6.1f} dB  music/fx {20*np.log10((mx[:,a*SR:(a+6)*SR].std()+1e-9)/(fx[:,a*SR:(a+6)*SR].std()+1e-9)):5.1f} dB')

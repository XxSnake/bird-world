"""sound2.py edit.json out.wav - the bird's day, heard from inside its head. Everything is synthesised here; no recording is sampled.
Cut times come from the edit itself, so sound and picture cannot drift apart."""
import numpy as np,sys,json,wave,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lids import events,lid as lidfn
from scipy import signal
J=json.load(open(sys.argv[1]));SR=48000;S=J['shots'];T=[0.]
for s in S: T.append(T[-1]+(s['b']-s['a']+1)/24.)
DUR=T[-1];N=int(DUR*SR);M=N+3*SR;tt=np.arange(M)/SR;rng=np.random.default_rng(31);AT={}
for i,s in enumerate(S): AT.setdefault(s.get('id',s['dir'].split('/')[-1]),(T[i],T[i+1]))
bp=lambda x,a,b,o=2:signal.sosfilt(signal.butter(o,[a,b],'band',fs=SR,output='sos'),x)
lp=lambda x,f,o=2:signal.sosfilt(signal.butter(o,f,'low',fs=SR,output='sos'),x)
hp=lambda x,f,o=2:signal.sosfilt(signal.butter(o,f,'high',fs=SR,output='sos'),x)
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def pink(n): X=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);X[1:]/=np.sqrt(np.maximum(f[1:],20)/20);X[0]=0;y=np.fft.irfft(X,n);return y/y.std()
st=lambda:np.stack([pink(M),pink(M)])
def pan(x,p): a=(np.clip(p,-1,1)+1)*np.pi/4;return np.stack([x*np.cos(a),x*np.sin(a)])
def slow(rate,seed,lo=0.,hi=1.):
    r=np.random.default_rng(seed);k=int(M/SR*rate)+4;v=r.random(k);return lo+(hi-lo)*np.interp(tt*rate,np.arange(k),signal.savgol_filter(v,3,1))
def on(id,fi=.10,fo=.10):
    """presence of a place: the picture cuts with a head snap, the ear follows a breath behind"""
    a,b=AT[id];return ss(a-fi*.3,a+fi,tt)*(1-ss(b-fo*.3,b+fo,tt))
out=np.zeros((2,M));wet=np.zeros((2,M))
def add(x,w=0.):
    global out,wet
    out+=x;wet+=x*w
def put(t0,y,w=0.):
    i=int(t0*SR);L=min(y.shape[1],M-i)
    if i>=0 and L>0: out[:,i:i+L]+=y[:,:L];wet[:,i:i+L]+=y[:,:L]*w
def rms(x): return x/(np.sqrt((x**2).mean())+1e-9)
db=lambda d:10**(d/20)
# ---- wind around the feathers: loudness and brightness rise with the speed of each flight
SPD=dict(leaf=(.05,.05),roof=(.75,.95),feet=(.05,.05),cloth=(.07,.09),street=(.07,.10),crest=(.80,.55),lake=(.80,.75),pagoda=(.55,.60),weed=(.05,.06),reed=(.05,.05),coda=(.05,.04));v=np.zeros(M)
for id,(a,b) in SPD.items():
    if id in AT: t0,t1=AT[id];v+=on(id,.35,.35)*(a+(b-a)*np.clip((tt-t0)/(t1-t0),0,1))
X_=lambda id,t:AT[id][0]+t-next(s['a'] for s in S if s['id']==id)/24.                                       # moment t of a shot, on the clock of the cut
if 'street' in AT: v+=1.05*ss(X_('street',4.22),X_('street',4.6),tt)*(1-ss(AT['street'][1]-.05,AT['street'][1]+.5,tt))
if 'feet' in AT: v+=.8*(1-ss(X_('feet',.05),X_('feet',.45),tt))*on('feet',.2,.1)+.9*ss(X_('feet',2.05),X_('feet',2.35),tt)*(1-ss(AT['feet'][1]-.05,AT['feet'][1]+.4,tt))
if 'reed' in AT: v+=.78*(1-ss(X_('reed',.55),X_('reed',1.28),tt))*on('reed',.2,.1)
v*=slow(2.2,1,.80,1.12);A=st();lowr,mid,air=np.stack([bp(c,70,260) for c in A]),np.stack([bp(c,260,1100) for c in A]),np.stack([bp(c,1100,4200) for c in A])
add(lowr*v**1.6*db(-31)+mid*v**2.*db(-31)+air*v**2.8*db(-37))
# ---- wingbeats: soft paired puffs, in bursts, then glide
def flap(t0,n,rate=9.5,g=1.):
    for i in range(n):
        L=int(.075*SR);e=np.arange(L)/L;x=bp(rng.standard_normal(L+600),150,1500)[600:]*np.sin(np.pi*e)**1.6*(1-.5*e);k=g*np.sin(np.pi*(i+.8)/(n+.6))**.6;put(t0+i/rate+rng.normal(0,.004),np.stack([x*rng.uniform(.8,1),x*rng.uniform(.8,1)])*k*db(-25))
for id,ts in dict(roof=((.25,7),(2.6,5)),cloth=((.05,4),),crest=((.0,9),(1.15,5),(4.9,4)),lake=((.3,5),(3.,5)),pagoda=((.4,5),(3.6,6))).items():
    if id in AT: [flap(AT[id][0]+a,n,g=.9) for a,n in ts if AT[id][0]+a<AT[id][1]-.3]
if 'leaf' in AT: flap(AT['leaf'][1]-.55,7,11,1.15)
if 'street' in AT: flap(X_('street',1.33),2,14,.5);flap(X_('street',2.40),2,14,.5);flap(X_('street',4.30),9,13,1.25)
# ---- leaves: dry ticks, thicker when a gust passes
def grains(rate,lo,hi):
    y=np.zeros(M);i=np.nonzero(rng.random(M)<np.maximum(rate,0)/SR)[0];y[i]=rng.gamma(1.2,.6,i.size)*rng.choice([-1,1],i.size);L=int(.012*SR);k=bp(rng.standard_normal(L+400),lo,hi)[400:]*np.exp(-np.arange(L)/(.0022*SR));return signal.fftconvolve(y,k/np.abs(k).max())[:M]
gu=slow(.8,5,.15,1.)**1.6;gu=gu+(2.2*ss(X_('street',2.6),X_('street',3.7),tt)*(1-ss(AT['street'][1]-.1,AT['street'][1]+.4,tt)) if 'street' in AT else 0.);lv=sum(on(i,.3,.3)*k for i,k in(('leaf',.8),('feet',.35),('street',.42),('coda',.7),('pagoda',.10),('weed',.12)) if i in AT);add(np.stack([grains(lv*gu*520,1800,8200),grains(lv*gu*520,1800,8200)])*db(-29),.15);B=st();add(np.stack([bp(c,900,6500) for c in B])*lv*gu*db(-41),.1)
# ---- cloth: heavy wet cotton, low flutter and one snap near the ear
if 'cloth' in AT:
    a,b=AT['cloth'];C=st();fl=.5+.5*np.sin(2*np.pi*(3.1*tt+.5*np.sin(2*np.pi*.6*tt)));add(np.stack([bp(c,90,900) for c in C])*on('cloth',.2,.2)*(.35+.65*fl)*db(-33)*slow(3,9,.4,1.2),.2)
    for q in(.9,1.75,2.7,3.6): L=int(.16*SR);e=np.arange(L)/L;x=bp(rng.standard_normal(L+500),200,2600)[500:]*np.sin(np.pi*e**.55)**2;put(a+q,pan(x,rng.uniform(-.8,.8))*db(-27),.25)
    t=a+.4
    while t<b-.3: f=rng.uniform(900,1700);L=int(.09*SR);e=np.arange(L)/SR;put(t,pan(np.sin(2*np.pi*(f*e+f*2.2*e*e))*np.exp(-e/.020),rng.uniform(-.5,.5))*db(-39),.6);t+=rng.uniform(.28,.8)       # drips into the vat
# ---- street: murmur without words, steps in dry leaves, one bicycle bell
def voice(f0,seed):
    r=np.random.default_rng(seed);sy=np.repeat(r.random(int(M/SR*4.6)+2),int(SR/4.6)+1)[:M];ph=np.cumsum(f0*(1+.10*slow(3.1,seed+1,-1,1)))/SR;s=signal.sawtooth(2*np.pi*ph)*.5+.05*rng.standard_normal(M);F=(r.uniform(380,720),r.uniform(1000,1900),2600);y=sum(bp(s,f*.86,f*1.16,1)*g for f,g in zip(F,(1,.5,.18)));gate=lp((sy>.42).astype(float),9);pa=lp((slow(.5,seed+2)>.45).astype(float),3);return lp(y*gate*pa,2300)
if 'street' in AT:
    cr=sum(pan(voice(r_,40+3*i),p) for i,(r_,p) in enumerate(((118,-.6),(205,.5),(236,-.2),(132,.75),(187,-.85),(98,.1),(222,.3))));add(rms(cr)*(on('street',.35,.3)+.22*on('roof',.4,.4)+.10*on('cloth',.3,.3))*db(-36),.55);t=AT['street'][0]+.3
    while t<AT['street'][1]-.2: L=int(.13*SR);e=np.arange(L)/L;x=bp(rng.standard_normal(L+400),700,5200)[400:]*np.sin(np.pi*e**.6)**2*(rng.random(L)<.35);put(t,pan(x,rng.uniform(-.7,.7))*db(-31),.2);t+=rng.uniform(.16,.42)
    for q in(0,.16): L=int(1.1*SR);e=np.arange(L)/SR;put(AT['street'][0]+3.05+q,pan(sum(g*np.sin(2*np.pi*f*e)*np.exp(-e/d) for f,g,d in((2310,1,.30),(3950,.5,.18),(5610,.25,.10))),.55)*db(-35),.5)
# ---- on the ground: other people's shoes are weather. Heel, sole, and the dry leaves under them; our own claws are almost nothing
if 'feet' in AT:
    def step(t0,g,p,leafy=1.):
        L=int(.30*SR);e=np.arange(L)/SR;th=np.sin(2*np.pi*(78-34*e/.3)*e)*np.exp(-e/.045)*.9;hl=bp(rng.standard_normal(L+500),260,2100)[500:]*np.exp(-e/.012)*.55;cr=bp(rng.standard_normal(L+500),1500,7500)[500:]*(rng.random(L)<.10)*np.exp(-((e-.075)/.05)**2)*2.6*leafy;put(t0,pan(th+hl+cr,p)*db(g),.22)
    for t_,sp,side,at_ in((-.1,.52,.55,2.25),(1.2,.55,-.75,3.25),(.35,.31,-.8,1.15),(.5,.33,-.65,1.55),(.2,.86,.25,4.4)):
        q=t_
        while q<2.3: near=abs(q-at_);step(X_('feet',q)+rng.normal(0,.012),-17-13*min(near,1.6)-(5 if sp<.4 else 0)-(9 if sp>.8 else 0),side*min(1.,.35+near*.6),rng.uniform(.6,1.2));q+=sp*rng.uniform(.96,1.04)
    for q in(.47,1.30,1.61): L=int(.03*SR);e=np.arange(L)/SR;[put(X_('feet',q)+k*.013,pan(bp(rng.standard_normal(L+300),3200,9500)[300:]*np.exp(-e/.0035),(-.3,.3)[k])*db(-31),.1) for k in(0,1)]
    flap(AT['feet'][0]+.0,5,12.5,1.25);flap(X_('feet',1.14),2,15,.45);flap(X_('feet',2.10),6,13,1.2);sk_=ss(X_('feet',1.95),X_('feet',2.15),tt)*(1-ss(X_('feet',2.3),X_('feet',2.9),tt));add(np.stack([grains(sk_*620,1500,7000),grains(sk_*620,1500,7000)])*db(-24),.15);add(rms(sum(pan(voice(r_,70+3*i),p) for i,(r_,p) in enumerate(((124,-.6),(212,.45),(190,-.2),(108,.7),(241,.1)))))*on('feet',.3,.25)*db(-33),.5)
# ---- in the grass on the old wall: the stalks we have shaken, dry heads brushing one another, then one breath of wind
if 'weed' in AT:
    a,b=AT['weed'];flap(a-.34,8,12.5,1.2);q=np.exp(-np.maximum(tt-a-.10,0)/.42)*ss(a+.02,a+.12,tt)+.55*ss(a+1.45,a+1.95,tt)*(1-ss(a+2.2,a+2.8,tt))+.10*on('weed',.2,.2);q=q*(.72+.28*np.sin(2*np.pi*3.4*(tt-a)))*(1-ss(b-.05,b+.35,tt));add(np.stack([grains(q*900,2600,9500),grains(q*900,2600,9500)])*db(-27),.12);W=st();add(np.stack([bp(c,1700,8000) for c in W])*q*db(-39),.1)
    for t_ in(.30,1.29): L=int(.03*SR);e=np.arange(L)/SR;[put(a+t_+k*.014,pan(bp(rng.standard_normal(L+300),2600,7500)[300:]*np.exp(-e/.004),(-.3,.3)[k])*db(-32),.1) for k in(0,1)]          # claws on tile
# ---- the reeds: stems hiss past on both sides, the stalk takes our weight and creaks, dry blades go on talking; one gust through the whole bed
if 'reed' in AT:
    a,b=AT['reed'];flap(X_('reed',.80),7,13,1.25)
    for t_,p,g in((.24,.7,-27),(.52,-.8,-25),(.78,.8,-24),(1.02,-.6,-26)): L=int(.17*SR);e=np.arange(L)/L;x=bp(rng.standard_normal(L+500),900,7000)[500:]*np.sin(np.pi*e**.6)**2*(.55+.45*(rng.random(L)<.3));put(X_('reed',t_),pan(x,p)*db(g),.12)
    u=np.maximum(tt-X_('reed',1.30),0);q=ss(X_('reed',1.27),X_('reed',1.34),tt)*np.exp(-u/.75)*(.6+.4*np.cos(5.4*u))+.62*ss(X_('reed',2.0),X_('reed',2.55),tt)*(1-ss(X_('reed',2.9),X_('reed',3.6),tt))+.14*on('reed',.2,.2);q=q*(1-ss(b-.05,b+.35,tt));add(np.stack([grains(q*1100,1100,7000),grains(q*1100,1100,7000)])*db(-27),.12);W=st();add(np.stack([bp(c,900,5600) for c in W])*q*db(-35),.1)
    for t_ in(1.30,1.335): L=int(.03*SR);e=np.arange(L)/SR;put(X_('reed',t_),pan(bp(rng.standard_normal(L+300),1200,4200)[300:]*np.exp(-e/.005),0)*db(-29),.1)
    L=int(.34*SR);e=np.arange(L)/SR;put(X_('reed',1.36),pan(bp(signal.sawtooth(2*np.pi*np.cumsum(46+22*np.sin(np.pi*e/.34))/SR)*np.sin(np.pi*e/.34)**2,380,1500),.05)*db(-36),.15)
    W=st();sw=slow(1.3,23,.3,1.);add(np.stack([bp(c,180,1500) for c in W])*on('reed',.4,.4)*sw*db(-41),.1);add(np.stack([grains(on('reed',.4,.4)*sw*60,500,2400),grains(on('reed',.4,.4)*sw*60,500,2400)])*db(-35),.2)
# ---- eave bells over the roofs and at the towers
def bell(t0,f,g,p,d=1.4):
    L=int(4*SR);e=np.arange(L)/SR;put(t0,pan(sum(a*np.sin(2*np.pi*f*r*e+rng.random()*6)*np.exp(-e/(d*q)) for r,a,q in((1,1,1),(2.71,.45,.55),(5.15,.22,.3),(8.2,.08,.16))),p)*db(g),.9)
for id,L_ in dict(roof=((1.0,1480,-39,-.4),(1.22,1760,-42,.2),(3.1,1318,-40,.5)),pagoda=((.9,1174,-37,-.3),(1.35,1480,-40,.1),(2.9,1318,-38,.35),(4.3,988,-39,-.1),(4.55,1480,-42,.4)),weed=((2.35,1480,-44,.4),(4.62,1174,-39,-.3),(4.95,1480,-42,.1))).items():
    if id in AT: [bell(AT[id][0]+a,f,g,p) for a,f,g,p in L_]
TWR=AT['pagoda'][0]+.15 if 'pagoda' in AT else X_('weed',4.12) if 'weed' in AT and AT['weed'][1]>X_('weed',4.8) else None      # the moment the towers come clear
if TWR: L=int(7*SR);e=np.arange(L)/SR;put(TWR,pan(sum(a*np.sin(2*np.pi*f*e+.6*np.sin(2*np.pi*.9*e))*np.exp(-e/d) for f,a,d in((98,1,4.5),(196.6,.6,3.2),(262,.35,2.4),(411,.22,1.5),(655,.10,.8)))*ss(0,.012,e),-.1)*db(-27),.8)   # the temple bell, once
# ---- small birds, bulbul answering, gulls over the lake
def tw(t0,f0,f1,d,g,p,vib=0.):
    L=int(d*SR);e=np.arange(L)/L;f=f0+(f1-f0)*e+vib*np.sin(2*np.pi*28*e*d);ph=2*np.pi*np.cumsum(f)/SR;put(t0,pan((np.sin(ph)+.18*np.sin(2*ph))*np.sin(np.pi*e)**.8,p)*db(g),.5)
for id,n,g in(('leaf',9,-37),('roof',6,-40),('street',7,-39),('cloth',4,-41),('pagoda',4,-42),('weed',5,-39),('reed',3,-42),('coda',5,-39)):
    if id not in AT: continue
    a,b=AT[id]
    for t0 in np.sort(rng.uniform(a+.2,b-.3,n)):
        p=rng.uniform(-.9,.9);f=rng.uniform(3300,5200)
        for i in range(rng.integers(1,4)): tw(t0+i*rng.uniform(.085,.13),f*rng.uniform(.95,1.1),f*rng.uniform(.70,.95),rng.uniform(.045,.08),g+rng.uniform(-5,0),p)
def bulbul(t0,g,p):
    for d,a,b,l in((0,2100,2700,.12),(.16,2900,2350,.10),(.30,2300,3100,.16),(.50,2650,2050,.20)): tw(t0+d,a,b,l,g,p)
if 'leaf' in AT: bulbul(1.15,-36,.55);bulbul(3.5,-41,-.7)
if 'coda' in AT: bulbul(AT['coda'][0]+1.0,-37,.55)
def me(t0,g=-27): tw(t0,3900,5300,.055,g,.0);tw(t0+.095,5200,4300,.075,g-2,.0)                      # our own voice, inside the head
if 'leaf' in AT: me(AT['leaf'][0]+2.55,-30)
if 'crest' in AT: me(AT['crest'][0]+3.0,-28);me(AT['crest'][0]+3.42,-30)
if 'lake' in AT:
    a,b=AT['lake']
    for q,p,g in((.5,-.6,-38),(1.9,.5,-36),(2.35,.55,-39),(3.8,-.2,-41)):
        for i in range(3): L=int(.24*SR);e=np.arange(L)/L;f=(1150-330*e+260*np.sin(np.pi*e))*(1-.05*i);ph=2*np.pi*np.cumsum(f)/SR;put(a+q+i*.29,pan((np.sin(ph)+.6*np.sin(2*ph)+.35*np.sin(3*ph)+.2*np.sin(4*ph))*np.sin(np.pi*e**.7),p)*db(g-4*i),.7)
    W=st();sw=slow(1.1,17,.3,1.);add(np.stack([bp(c,160,1300) for c in W])*on('lake',.4,.5)*sw*db(-38),.1);add(np.stack([grains(on('lake',.4,.5)*sw*70,500,2400),grains(on('lake',.4,.5)*sw*70,500,2400)])*db(-33),.2)
# ---- music: few notes on plucked strings, one bowed breath; the high snow gets the only wide chord
mus=np.zeros((2,M))
def hz(n): return 440*2**((dict(C=-9,D=-7,E=-5,F=-4,G=-2,A=0,B=2)[n[0]]+(1 if '#' in n else 0))/12+int(n[-1])-4)
def pluck(t0,n,g=-24,p=0.,br=.45,dec=.9968):
    f=hz(n);L=int(4.5*SR);P=int(SR/f);ex=rng.uniform(-1,1,P);ex=signal.lfilter([br],[1,-(1-br)],ex);ex-=ex.mean();x=np.zeros(L);x[:P]=ex;a=np.zeros(P+2);a[0]=1;a[P]=-dec*(1-.5);a[P+1]=-dec*.5;y=signal.lfilter([1],a,x);fr=(P+.5)/(SR/f);y=np.interp(np.arange(L)*fr,np.arange(L),y);y=y/np.abs(y).max()*np.exp(-np.arange(L)/SR/1.9);i=int(t0*SR);L=min(L,M-i)
    if i>=0 and L>0: mus[:,i:i+L]+=pan(y[:L],p)*db(g)
def pad(t0,t1,ns,g,a=1.4,r=2.,cut=1100):
    i=int(max(t0,0)*SR);L=min(int((t1-t0+r)*SR),M-i);e=np.arange(L)/SR;env=ss(0,a,e)*(1-ss(t1-t0,t1-t0+r,e));y=np.zeros((2,L))
    for n in ns:
        for k in range(5): f=hz(n)*2**(rng.normal(0,5)/1200);y+=pan(signal.sawtooth(2*np.pi*(f*e+.0016*f/5*np.sin(2*np.pi*5*e+k)/6.28+rng.random())),rng.uniform(-.8,.8))
    mus[:,i:i+L]+=rms(np.stack([lp(c,cut,2) for c in y]))*env*db(g)
R=lambda id,q:AT[id][0]+q
def seq(id,L_,g=-24):
    if id in AT: [pluck(R(id,t),n,g+d,p) for t,n,d,p in L_]
seq('leaf',((.7,'A4',-3,-.2),(2.0,'E5',-4,.2),(3.42,'B4',-2,-.1),(3.9,'F#5',-3,.2),(4.7,'D5',-3,0),(5.6,'A5',-4,.1)))
seq('roof',((.05,'D3',0,0),(.06,'A4',-3,-.2),(.55,'B4',-4,.2),(1.05,'D5',-3,-.1),(1.55,'E5',-4,.2),(2.05,'F#5',-3,0),(2.8,'E5',-4,-.2),(3.3,'D5',-4,.2),(3.8,'A4',-3,0),(4.3,'B4',-4,.1)))
seq('feet',((.42,'D3',0,0),(.44,'A4',-3,-.2),(1.22,'B4',-4,.2),(1.53,'D5',-4,-.1),(2.1,'F#5',-3,.1)))
seq('cloth',((.05,'G3',0,0),(.4,'D5',-4,.3),(1.0,'E5',-4,-.3),(1.9,'B4',-4,.1),(2.8,'A4',-4,-.2),(3.6,'D5',-5,.2)))
seq('street',((.02,'D3',1,0),(.03,'F#5',-3,.2),(.45,'A5',-4,-.2),(.9,'F#5',-4,.2),(1.35,'E5',-3,0),(1.8,'D5',-4,-.1),(2.25,'E5',-3,.2),(2.25,'B3',-1,0),(2.7,'B4',-4,-.2),(3.6,'A4',-3,.1),(3.85,'D5',-4,.2),(4.1,'E5',-3,-.1),(4.5,'F#5',-2,0)))
for id,ns,g in(('leaf',('D3','A3'),-39),('roof',('D3','A3','F#4'),-37),('cloth',('G3','D4','B4'),-39),('feet',('B2','F#3','D4'),-39),('street',('B2','F#3','D4','A4'),-36)):
    if id in AT: pad(AT[id][0]-.1,AT[id][1]-.5,ns,g)
if 'crest' in AT:
    a,b=AT['crest'];pad(a,a+1.1,('A2','E3'),-34,.5,.6,700);pad(a+1.15,b-.3,('D2','A2','D3','A3','F#4','A4','E5'),-27,1.6,2.6,2100);[pluck(a+t,n,g,p) for t,n,g,p in((1.55,'D3',-22,0),(1.56,'A4',-25,-.3),(2.3,'E5',-26,.3),(3.9,'F#5',-26,0),(5.4,'A5',-28,.2))]
if 'lake' in AT: a,b=AT['lake'][0],AT.get('reed',AT['lake'])[1];pad(a,b-.6,('G2','D3','B3','D4','F#4'),-33,1.2,2.6,1300);[pluck(a+t,n,g,p) for t,n,g,p in((.9,'B4',-27,.2),(2.0,'A4',-27,-.2),(3.2,'F#4',-28,.1),(4.4,'D4',-29,0))]
if 'pagoda' in AT: a,b=AT['pagoda'][0],AT.get('weed',AT['pagoda'])[1];pad(a+.4,b-.6,('D3','A3','E4','A4'),-34,1.8,2.4,1200);[pluck(a+t,n,g,p) for t,n,g,p in((1.7,'A4',-27,-.2),(2.7,'D5',-27,.2),(3.9,'E5',-27,0),(5.0,'F#5',-28,.1))]
if 'weed' in AT and 'pagoda' not in AT: a,b=AT['weed'];pad(a+.3,b-.5,('D3','A3','E4','A4'),-34,1.8,2.4,1200);[pluck(a+t,n,g,p) for t,n,g,p in((.62,'A4',-27,-.2),(1.9,'D5',-27,.2),(3.1,'E5',-27,0),(4.3,'F#5',-27,.1))]
if 'coda' in AT: a,b=AT['coda'];pluck(a+.5,'A4',-27,-.2);pluck(a+1.8,'E5',-28,.2);pluck(a+2.9,'D5',-28,0);pluck(a+2.92,'D3',-28,0);me(a+2.2,-33)
# ---- the lids: when the eyes close the world goes dull, not silent
lid=.30+.70*lidfn(events(J),tt*24)
dull=np.stack([lp(c,900) for c in out+wet*0]);out=out*lid+dull*(1-lid)*.9
L=int(2.6*SR);e=np.arange(L)/SR;ir=np.stack([rng.standard_normal(L) for _ in range(2)])*np.exp(-e/.62)*(1-np.exp(-e/.012));ir=np.stack([lp(hp(c,180),5200) for c in ir]);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
rv=np.stack([signal.fftconvolve(wet[c]+mus[c]*.55,ir[c])[:M] for c in range(2)]);mix=np.stack([hp(c,32) for c in out+mus+rv*.55])
env=ss(0,.6,tt)*(1-ss(DUR-1.1,DUR-.05,tt));mix=(mix*env)[:,:N];g=db(-19)/np.sqrt((mix**2).mean());y=mix*g;pk=np.abs(y).max();y=np.sign(y)*np.where(np.abs(y)>.7,.7+.5*np.tanh((np.abs(y)-.7)/.5),np.abs(y))
# limiter that looks at the real (4x oversampled) peak and 5 ms ahead, so nothing goes above -1.5 dB true peak after encoding
from scipy.ndimage import minimum_filter1d,uniform_filter1d
for _ in range(2):
    tp=np.abs(signal.resample_poly(y,4,1,axis=1)).max(0)[:4*y.shape[1]].reshape(-1,4).max(1);w_=int(.005*SR);gl=np.minimum(1,db(-1.6)/np.maximum(tp,1e-9));gl=uniform_filter1d(minimum_filter1d(gl,2*w_+1),2*w_+1);y=y*gl
w=wave.open(sys.argv[2],'wb');w.setnchannels(2);w.setsampwidth(3);w.setframerate(SR);q=(np.clip(y.T,-.98,.98)*8388607).astype('<i4');w.writeframes(np.frombuffer(q.tobytes(),'u1').reshape(-1,4)[:,:3].tobytes());w.close()
print('sec',round(DUR,2),'peak before',round(float(pk),2),'after',round(float(np.abs(y).max()),2),'rms dB',round(float(20*np.log10(np.sqrt((y**2).mean()))),1));print({k:round(float(20*np.log10(np.sqrt((y[:,int(a*SR):int(b*SR)]**2).mean()))),1) for k,(a,b) in AT.items()})

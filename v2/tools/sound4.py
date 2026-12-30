"""sound4.py edit4.json out.wav - soundtrack of the long version. Nothing is synthesised: one piece of music (Scott Buckley, "Clear Skies", CC BY 4.0) runs through the whole film uncut,
so that its height begins with the last flight down the street and its last breath falls on the mountain; under it real recordings (Freesound, CC0; see sound/rec/credits.json),
each through a spectral gate first, broadband sounds kept low and dark. Cut times come from the edit itself, times inside a shot are its own clock."""
import numpy as np,sys,json,wave,os
from scipy import signal
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from lids import events,lid as lidfn
R='/home/user/bird-world/v2/';J=json.load(open(sys.argv[1]));SR=48000;S=J['shots'];T=[0.]
for s in S: T.append(T[-1]+(s['b']-s['a']+1)/24.)
PIC=T[-1];TAIL=J.get('tail',0)/24.;N=int((PIC+TAIL)*SR);M=N+6*SR;tt=np.arange(M)/SR;AT={s['id']:(T[i],T[i+1]) for i,s in enumerate(S)};A0={s['id']:s['a'] for s in S}
X=lambda id,t:AT[id][0]+t-A0[id]/24.                                                         # second t of a shot, on the clock of the cut
db=lambda d:10**(d/20)
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def on(id,fi=.25,fo=.35): a,b=AT[id];return ss(a-fi*.3,a+fi,tt)*(1-ss(b-fo*.3,b+fo,tt))
sos=lambda t,f,o=2:signal.butter(o,f,t,fs=SR,output='sos')
def raw(b,a,e):
    w=wave.open(R+f'sound/wav/{b}.wav');w.setpos(int(a*SR));return np.frombuffer(w.readframes(int((e-a)*SR)),'<i2').reshape(-1,2).astype('f8').T/32768
def gate(x,depth=16.,q=35):
    """spectral gate: per frequency, whatever is no louder than the steady floor of the recording is turned down by depth dB"""
    n=2048;f,t,Z=signal.stft(x,SR,nperseg=n,noverlap=n*3//4);P=np.abs(Z);P=signal.convolve2d(P.mean(0),np.ones((3,7))/21,mode='same',boundary='symm');fl=np.percentile(P,q,axis=1)[:,None]*1.9+1e-9;g=np.clip((P/fl)**2/(1+(P/fl)**2)*1.25-.12,db(-depth),1);g=signal.convolve2d(g,np.ones((3,5))/15,mode='same',boundary='symm');return signal.istft(Z*g[None],SR,nperseg=n,noverlap=n*3//4)[1][:,:x.shape[1]]
def rec(b,a,e,hp=None,lp=None,depth=16.,q=35,fi=.02,fo=.06,o=2):
    """seconds a..e of a recording: gated, filtered, faded at both ends, loudest 50 ms at 0 dB (rms)"""
    pad=.6;a_=max(0,a-pad);x=raw(b,a_,e+pad);x=gate(x,depth,q) if depth else x
    if hp: x=signal.sosfiltfilt(sos('high',hp,o),x)
    if lp: x=signal.sosfiltfilt(sos('low',lp,o),x)
    i=int((a-a_)*SR);x=x[:,i:i+int((e-a)*SR)];n=x.shape[1];t=np.arange(n)/SR;x=x*ss(0,fi,t)*(1-ss(n/SR-fo,n/SR,t));h=2400;r=np.sqrt((x[:,:n//h*h].reshape(2,-1,h)**2).mean((0,2))).max();x=x/(r+1e-9);return 3.*np.tanh(x/3.)                       # a click ten times louder than its surroundings is bent down, not cut
def loop(x,L,xf=.8):
    """carries a bed on for L seconds, each join an equal-power crossfade"""
    k=int(xf*SR);u=np.linspace(0,np.pi/2,k);o=x
    while o.shape[1]<L*SR: o=np.concatenate([o[:,:-k],o[:,-k:]*np.cos(u)+x[:,:k]*np.sin(u),x[:,k:]],1)
    return o[:,:int(L*SR)]
def pan(x,p):
    """moves a stereo recording to the side without folding it to mono"""
    l,r=min(1.,1-p),min(1.,1+p);return np.stack([x[0]*l+.25*max(-p,0)*x[1],x[1]*r+.25*max(p,0)*x[0]])
BUS={k:np.zeros((2,M)) for k in('dry','far')}
def put(t0,x,g,p=0.,far=0.):
    i=int(t0*SR);j=max(0,-i);i=max(i,0);L=min(x.shape[1]-j,M-i)
    if L>0: y=pan(x[:,j:j+L],p)*db(g);BUS['dry'][:,i:i+L]+=y*(1-.6*far);BUS['far'][:,i:i+L]+=y*far
def bed(id,x,g,p=0.,far=0.,fi=.4,fo=.5,env=None):
    a,b=AT[id];t0=max(0,a-fi*.3);n=min(x.shape[1],int((b-a+fo+fi)*SR));e=on(id,fi,fo)[int(t0*SR):int(t0*SR)+n]
    if env is not None: e=e*env[int(t0*SR):int(t0*SR)+n]
    put(t0,x[:,:len(e)]*e,g,p,far)
# ---- 1. small birds near the twig: awake with the first light, and there again at the rest before the last flight
SPAR=[(1.35,1.95),(3.75,4.35),(6.35,6.95),(8.35,8.85),(14.65,15.3),(17.75,18.35),(24.65,25.3),(27.0,27.6),(30.3,30.9),(36.6,37.3)]
def sparrow(t,i,g,p,far=.3): a,e=SPAR[i%len(SPAR)];put(t,rec('404663',a,e,hp=1800,depth=20,q=50),g,p,far)
for t,i,g,p in((.55,0,-31,.5),(1.75,3,-34,.35),(2.9,4,-37,-.6),(3.7,1,-32,.55),(4.95,6,-38,-.3),(6.9,7,-37,-.5),(7.75,2,-36,.45)): sparrow(X('leaf',t),i,g,p)
for t,i,g,p in((.5,2,-33,-.5),(1.6,5,-36,.4),(2.5,7,-34,-.45)): sparrow(X('coda',t),i,g,p)
for t,i,g,p in((.6,8,-39,.5),(2.6,9,-40,-.4),(5.9,6,-39,.3),(6.4,4,-41,-.6)): sparrow(X('weed',t),i,g,p,.5)
VIL=rec('734740',2.,20.,hp=900,lp=9000,depth=18,q=45,fi=.5,fo=.5);bed('leaf',VIL,-39,far=.4);bed('roof',loop(rec('734740',20.,44.,hp=350,lp=8000,depth=16,q=40,fi=.5,fo=.5),15),-36,far=.5);bed('coda',rec('734740',44.,56.,hp=900,lp=9000,depth=18,q=45,fi=.5,fo=.5),-38,far=.4)
# ---- 2. the morning bell, far away over the roofs: two strokes
B=rec('734740',129.1,136.,hp=180,lp=3800,depth=10,q=20,fi=.004,fo=2.5);put(X('roof',.9),B,-29,-.25,.8)
# ---- 3. our own wings: one small bird, recorded close
W=[(0.62,2.35),(1.05,1.95),(1.3,2.5)]
math_=lambda t:float(np.exp(-((t-7.2)/1.8)**2))
def wings(t,i=0,g=-27,p=0.): a,e=W[i];put(t,rec('467294',a,e,hp=110,lp=7000,depth=10,q=20,fi=.03,fo=.3),g,p)
wings(X('leaf',8.72),0,-25);wings(X('roof',2.7),1,-31);wings(X('feet',.02),1,-28);wings(X('feet',2.74),0,-27);wings(X('cloth',5.1),1,-29);wings(X('cloth',8.6),2,-31);wings(X('street',10.72),0,-26);wings(X('crest',.7),2,-31);wings(X('crest',6.9),1,-32);wings(X('mere',1.2),1,-31);wings(X('mere',9.8),2,-30);wings(X('reed',.78),1,-29);wings(X('reed',5.72),0,-27);wings(X('weed',0.),1,-30);wings(X('weed',7.05),0,-27);wings(X('weed',12.),2,-33);wings(X('flya',3.7),0,-26);wings(X('flya',8.),2,-31);
# the pigeons over the roofs: the same small wings, many of them, far off and never together
q_=np.random.default_rng(8)
for k in range(34):
    t_=4.4+7.6*q_.random()**.9;i_=int(q_.integers(0,3));a_,e_=W[i_];x_=rec('467294',a_,e_,hp=260,lp=5200,depth=14,q=25,fi=.05,fo=.3);z_=int(q_.integers(0,x_.shape[1]//3));put(X('roof',t_),x_[:,z_:],-45+4.*math_(t_)-3*q_.random(),float(np.clip(-.7+1.5*(t_-4.4)/7.6+q_.normal(0,.2),-1,1)),.55)
wings(X('fly',.35),0,-26);wings(X('fly',3.3),2,-31);wings(X('fly',6.2),1,-32);wings(X('rise',10.9),0,-28);wings(X('rise',16.),2,-34)
# the bird itself, right at our ear: claws let go of the bark and take hold again, then the feathers are shaken out (Matteo_Fusi, CC0)
if 'perch' in AT:
    for t,a,e,g,p in((1.60,6.55,6.66,-33,.35),(2.04,7.02,7.12,-29,.35),(2.09,8.28,8.36,-34,.3)): put(X('perch',t),rec('420390',a,e,hp=1400,lp=9500,depth=14,q=30,fi=.003,fo=.05),g,p)
    put(X('perch',2.33),rec('843855',49.95,50.62,hp=260,lp=7000,depth=12,q=20,fi=.04,fo=.22),-25,0.);sparrow(X('perch',.95),0,-34,-.45);sparrow(X('perch',3.1),5,-37,.5);bed('perch',VIL,-39,far=.4)
# ---- 4. on the ground: shoes in dry leaves, close by
for t,a,e,g,p in((.15,8.15,8.95,-33,-.6),(.62,11.25,12.,-35,.5),(1.05,6.5,7.4,-29,.55),(1.62,15.5,16.4,-33,-.7)): put(X('feet',t),rec('420390',a,e,hp=160,lp=9000,depth=12,q=20,fi=.02,fo=.12),g,p)
# ---- 5. people: a real pedestrian street in China, at the distance of a bird
C1=rec('728743',262.,296.,hp=230,lp=3600,depth=12,q=30,fi=.6,fo=.8);C2=rec('728743',330.,352.,hp=230,lp=3600,depth=12,q=30,fi=.6,fo=.8)
bed('feet',C1[:,:6*SR],-34,far=.2);bed('cloth',C1[:,8*SR:20*SR],-42,far=.6);bed('street',C2[:,:12*SR],-33,far=.25);bed('flya',loop(C1[:,15*SR:33*SR],16),-33,far=.25)
near=np.interp(tt,[X('flya',0),X('flya',3.),X('fly',1.6),X('fly',7.),X('fly',8.),X('rise',10.2),X('rise',11.5),X('rise',13.9)],[.55,1.,1.,1.,.55,.7,.4,.0]);bed('fly',C1[:,18*SR:30*SR],-33,far=.25,env=near);bed('rise',C2[:,11*SR:17*SR],-34,far=.5,env=near)
BELL=[(1.55,3.9),(12.55,15.4),(19.35,22.)]
def bike(t,i,g,p): a,e=BELL[i];put(t,rec('688055',a,e,hp=900,depth=20,q=50,fi=.004,fo=.8),g,p,.35)
bike(X('street',2.6),0,-36,.5);bike(X('street',8.1),2,-38,-.5);bike(X('flya',6.4),2,-37,.5);bike(X('flya',11.2),0,-38,-.4);bike(X('fly',2.05),1,-37,-.55)
# the pool under the pagodas: it lands on the stone edge, the beak goes into the water, four drops fall back from it (AardsReal, paespedro, CC0)
if 'sip' in AT:
    wings(X('sip',-.25),1,-31)
    for t,i,a,e,g,p in((1.88,'842164',.44,.70,-24,.05),(2.12,'174718',.0,.30,-35,.06),(2.28,'842164',.44,.70,-32,.1),(2.48,'174718',.0,.30,-36,-.05),(2.74,'174718',.0,.30,-37,-.08)): put(X('sip',t),rec(i,a,e,hp=220,lp=7500,depth=0,fi=.002,fo=.12),g,p,.15)
    bed('sip',rec('568819',54.,65.,hp=220,lp=5200,depth=12,q=30,fi=.3,fo=.5),-43);bed('sip',VIL,-40,far=.5);sparrow(X('sip',.7),2,-37,-.5);sparrow(X('sip',3.3),7,-35,.45)
# ---- 6. cloth on the line
FL=rec('643531',14.,24.,hp=90,lp=1900,depth=10,q=25,fi=.4,fo=.5);bed('cloth',FL,-32,env=1-ss(X('cloth',8.6),X('cloth',9.6),tt))
# ---- 7. wind, only where we are really high, dark and slow
G=rec('454092',138.,166.,hp=70,lp=1100,depth=0,fi=1.,fo=1.5,o=2);bed('crest',G,-38,fi=.8,fo=.6,env=.7+.6*ss(X('crest',9.5),X('crest',12.8),tt));bed('weed',rec('454092',60.,78.,hp=70,lp=1100,depth=0,fi=1.,fo=1.5),-40,env=ss(X('weed',7.),X('weed',9.),tt));k=np.interp(tt,[X('rise',10.4),X('rise',11.9),X('rise',13.9),X('rise',17.8),X('rise',22.5)],[0,1.,.8,.35,.0]);bed('rise',rec('454092',2.,22.,hp=70,lp=1100,depth=0,fi=1.,fo=1.5),-38,env=k)
# ---- 8. the lake: black-headed gulls (the winter guests of Erhai) and water at the edge
for t,a,e,g,p in((1.5,20.1,21.6,-37,-.5),(3.6,24.6,26.,-36,.4),(5.0,29.,30.6,-34,.6),(6.6,20.1,21.6,-34,-.3),(8.3,24.6,26.,-36,-.7),(11.2,29.,30.6,-39,.2)): put(X('mere',t),rec('848876',a,e,hp=500,lp=5200,depth=18,q=45,fi=.02,fo=.2),g,p,.75)
put(X('reed',2.9),rec('848876',24.6,26.,hp=500,lp=5200,depth=18,q=45,fi=.02,fo=.2),-40,.5,.8)
bed('mere',loop(rec('568819',16.,27.,hp=220,lp=7000,depth=12,q=30,fi=.4,fo=.5),15),-36,env=1-.75*ss(X('mere',9.5),X('mere',12.5),tt));bed('reed',rec('568819',54.,65.,hp=220,lp=7000,depth=12,q=30,fi=.3,fo=.5),-34);bed('reed',loop(rec('844604',24.,31.,hp=250,lp=3200,depth=8,q=30,fi=.3,fo=.5),11),-40)
# ---- 9. small chimes under the eaves of the gate, as we pass below
CH=[(3.3,5.2),(8.0,9.7),(18.45,20.5)]
def chime(t,i,g,p): a,e=CH[i];put(t,rec('525052',a,e,hp=1500,depth=16,q=40,fi=.003,fo=.9),g,p,.6)
chime(X('fly',6.9),0,-36,.35);chime(X('rise',18.),2,-35,-.4);chime(X('weed',2.3),1,-40,.4)
# ---- the air around it all: early reflections and a short tail from decaying noise, only for what is far away
r=np.random.default_rng(5);n=int(1.9*SR);e=np.arange(n)/SR;ir=np.stack([signal.sosfilt(sos('low',4200),r.standard_normal(n))*np.exp(-e/.42)*ss(0,.02,e) for _ in range(2)]);ir/=np.sqrt((ir**2).sum(1,keepdims=True));wet=np.stack([signal.fftconvolve(BUS['far'][c],ir[c])[:M] for c in(0,1)]);fx=BUS['dry']+.75*wet
# ---- eyelids: with closed eyes the world is a little farther away
g_=lidfn(events(J),tt*24.);g_=np.interp(tt,tt[::480],signal.savgol_filter(g_[::480],9,1));fx=signal.sosfilt(sos('low',1500),fx)*(1-g_)*.8+fx*g_;fx*=1-ss(PIC-.4,PIC+1.2,tt)
# ---- music: from the quiet part of the piece to its height, joined twelve/thirteen bars on (same bar of the pattern), so that its last breath falls on the closing eyes
CL,L0=(J.get('music') or dict(c=8.0,at=0.)).values();m=raw('clear-skies',CL,min(194.9,CL+N/SR-L0+2.));mu=np.zeros((2,M));i_=int(L0*SR);n_=min(m.shape[1],M-i_);mu[:,i_:i_+n_]=m[:,:n_]
mu*=ss(-.4,2.2,tt-L0);mu*=10**(np.interp(tt,[0,12,30,55,85,T[S.index(next(s for s in S if s['id']=='flya'))]],[9.,8.,6.,4.,2.,0.])/20)
mix=mu*db(J.get('mu',1.))+fx*db(J.get('fx',6.));end=N/SR;mix*=1-ss(end-2.6,end-.05,tt);mix=mix[:,:N]
# ---- loudness to -17 LUFS-like (K-weighted), then a gentle look-ahead limiter at -1.5 dB
def kw(x): return signal.sosfilt(signal.butter(2,60,'high',fs=SR,output='sos'),x)+.58*signal.sosfilt(signal.butter(1,1700,'high',fs=SR,output='sos'),x)
b=kw(mix);h=int(.4*SR);p=(b[:,:b.shape[1]//h*h].reshape(2,-1,h)**2).mean(2).sum(0);L=-.691+10*np.log10(p+1e-12);g=p[L>-60];g=g[10*np.log10(g)-.691>10*np.log10(g.mean())-.691-10];LU=-.691+10*np.log10(g.mean());mix*=db(J.get('lufs',-17.)-LU)
pk=np.abs(mix).max(0);c=db(-1.5);need=np.minimum(1,c/np.maximum(pk,1e-9));from scipy.ndimage import minimum_filter1d,uniform_filter1d;red=uniform_filter1d(minimum_filter1d(need,961),961);mix*=red;print('integrated',round(LU,1),'peak after',round(20*np.log10(np.abs(mix).max()),2),'most limiting dB',round(20*np.log10(red.min()),2),'seconds',round(N/SR,2))
def save(p,x): w=wave.open(p,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x.T,-1,1)*32767+np.random.default_rng(1).random(x.T.shape)-.5).round().clip(-32768,32767).astype('<i2').tobytes());w.close()
save(sys.argv[2],mix)
if len(sys.argv)>3: save(sys.argv[3],(fx*db(J.get('fx',6.)))[:,:N]*db(J.get('lufs',-17.)-LU))

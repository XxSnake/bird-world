"""tone.py - sound of the making-of: Scott Buckley, "Resolutions" (CC BY 4.0), cut so that its height falls on the name of the film; and three real recordings (Freesound, CC0) where the picture has their source: shoes and a street in part 05, a small bird's wings in 07, chimes under the title"""
import numpy as np,wave,subprocess,sys;from scipy import signal
R='/home/user/bird-world/v2/';SR=48000;DUR=96.;HIT=91.4;TOP=137.0;N=int(DUR*SR);t=np.arange(N)/SR
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def wav(f,a,e): p=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(e-a),'-i',R+f,'-ac','2','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout;return np.frombuffer(p,'<i2').reshape(-1,2).astype('f8').T/32768
def rms(x): h=2400;n=x.shape[1]//h*h;return np.sqrt((x[:,:n].reshape(2,-1,h)**2).mean((0,2))).max()
def rec(b,a,e,hp,lp,g,fi=.05,fo=.3): x=wav(f'sound/wav/{b}.wav',a,e);x=signal.sosfiltfilt(signal.butter(2,[hp,lp],'band',fs=SR,output='sos'),x);n=x.shape[1];u=np.arange(n)/SR;return x*ss(0,fi,u)*(1-ss(n/SR-fo,n/SR,u))/rms(x)*10**(g/20)
def put(m,at,x): i=int(at*SR);k=min(x.shape[1],N-i);m[:,i:i+k]+=x[:,:k]
P={'01':0,'03':17.,'04':29.,'05':39.,'10':49.,'06':63.,'07':73.,'08':83.,'09':91.}      # by the names of the files: m10 is the count, shown sixth
m=wav('sound/music/resolutions.mp3',TOP-HIT,TOP-HIT+DUR)[:,:N];m*=ss(-.2,1.6,t)*10**(np.interp(t,[0,35,70,91],[4.5,3.,1.,0.])/20)*(1-ss(93.2,95.9,t))
put(m,P['05']+.6,rec('728743',262.,271.,230,3600,-37,1.5,1.5))
for a,b,e,g in((1.0,8.15,8.95,-36),(3.4,11.25,12.,-38),(6.1,15.5,16.4,-37)): put(m,P['05']+a,rec('420390',b,e,160,9000,g,.02,.12))
for a,(b,e),g in((.5,(.62,2.35),-30),(5.2,(1.3,2.5),-33)): put(m,P['07']+a,rec('467294',b,e,110,7000,g,.03,.3))
put(m,P['09']+1.4,rec('525052',18.45,20.5,1500,12000,-38,.003,.9))
kw=lambda x:signal.sosfilt(signal.butter(2,60,'high',fs=SR,output='sos'),x)+.58*signal.sosfilt(signal.butter(1,1700,'high',fs=SR,output='sos'),x)
h=int(.4*SR);b=kw(m);p=(b[:,:N//h*h].reshape(2,-1,h)**2).mean(2).sum(0);L=-.691+10*np.log10(p+1e-12);g=p[L>-60];g=g[10*np.log10(g)>10*np.log10(g.mean())-10];LU=-.691+10*np.log10(g.mean());m*=10**((-17.5-LU)/20)
from scipy.ndimage import minimum_filter1d as mf,uniform_filter1d as uf
pk=np.abs(m).max(0);q=uf(mf(np.minimum(1,.84/np.maximum(pk,1e-9)),961),961);m*=q;w=wave.open(R+'making/out/making.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(m.T,-1,1)*32767).round().astype('<i2').tobytes());w.close();print('LU before',round(LU,1),'limit',round(20*np.log10(q.min()),2),'peak',round(np.abs(m).max(),3))

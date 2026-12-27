"""I cannot hear, so I look: spectrogram, waveform and tuning of the plucked notes."""
import numpy as np,wave,cv2,sys
from scipy import signal
w=wave.open(sys.argv[1]);n=w.getnframes();b=np.frombuffer(w.readframes(n),'u1').reshape(-1,3);x=(b[:,0].astype(int)|(b[:,1].astype(int)<<8)|(b[:,2].astype('i1').astype(int)<<16)).reshape(-1,2)/8388608.
m=x.mean(1);f,t,S=signal.stft(m,48000,nperseg=4096,noverlap=2048);S=20*np.log10(np.abs(S)+1e-7)
fr=np.geomspace(50,14000,420);I=np.stack([np.interp(fr,f,S[:,k]) for k in range(S.shape[1])],1)[::-1]
im=cv2.applyColorMap((np.clip((I+100)/75,0,1)*255).astype('u1'),cv2.COLORMAP_MAGMA);im=cv2.resize(im,(1800,560))
for s in range(0,108,6):
    X=int(s/108*1800);cv2.line(im,(X,0),(X,560),(90,90,90),1);cv2.putText(im,str(s),(X+3,14),0,.45,(255,255,255),1)
for q in (100,300,1000,3000,10000):
    Y=int(560*(1-np.log(q/50)/np.log(14000/50)));cv2.putText(im,str(q),(2,Y),0,.4,(200,255,200),1)
wv=np.full((160,1800,3),20,'u1');e=len(m)//1800
for k in range(1800):
    c=m[k*e:(k+1)*e];cv2.line(wv,(k,int(80-c.max()*78)),(k,int(80-c.min()*78)),(120,200,255),1)
cv2.imwrite(sys.argv[2],np.vstack([im,wv]))
print('channels corr %.2f, clip %d, loop step %.4f'%(np.corrcoef(x.T)[0,1],(np.abs(x)>.995).sum(),np.abs(x[0]-x[-1]).max()))

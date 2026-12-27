"""settle.py file.exr... - the mist goes into the finished frame for good and the positions go away: a tenth of the size. The mist itself can no longer be changed after this"""
import sys,os,time;sys.path.insert(0,'/home/user/bird-world/v2/tools');open('/proc/self/oom_score_adj','w').write('1000')
import numpy as np,json,OpenEXR,mist
from camera import load,pick,despeck
MK='/home/user/bird-world/v2/making/'
for p in sys.argv[1:]:
    p=os.path.abspath(p);d=load(p)
    if 'Position.X' not in d: continue
    t=time.time();meta=json.load(open(os.path.dirname(p)+'/fog.json'));fr=int(os.path.basename(p)[:4]);a=despeck(pick(d,'Combined','RGB').astype('f4'));P=np.stack([d['Position.'+c] for c in 'XYZ'],-1);x=mist.town(a,P,meta,fr,mz=next((d[k].reshape(a.shape[:2]).astype('f4') for k in d if 'Mist' in k),None),**meta['town'])
    if fr%30==15 and any(q in p for q in('/flya/','/fly/','/rise/')): os.makedirs(MK+'pos',exist_ok=True);np.savez(MK+f'pos/{p.split(chr(47))[-2]}_{fr:04d}.npz',P=P[::2,::2].astype('f4'),C=a[::2,::2].astype('f2'))      # a grain of the town for the cloud of part 07
    if '/rise' in p and 356<=fr<=640:                                                        # for the making-of: the same frames in layers
        import math;sys.path.insert(0,'/home/user/bird-world/v2/making');import layers;e_,z_=math.radians(meta['sun']['el']),math.radians(meta['sun']['az']);n_=pick(d,'Noisy Image','RGB') if any('Noisy' in k for k in d) else a;layers.dump(fr,layers.make(P,np.array(meta['cam'][str(fr)]['loc'],'f4'),[math.sin(z_)*math.cos(e_),math.cos(z_)*math.cos(e_),math.sin(e_)],n_,a,.6))
    OpenEXR.File({'compression':OpenEXR.DWAA_COMPRESSION,'type':OpenEXR.scanlineimage,'dwaCompressionLevel':18.},{'Combined.'+c:np.ascontiguousarray(np.clip(np.nan_to_num(x[...,i]),0,6e4).astype('f2')) for i,c in enumerate('RGB')}).write(p+'.tmp');os.replace(p+'.tmp',p);print('settled',os.path.basename(p),round(time.time()-t,1),os.path.getsize(p)>>10,'kB',flush=True)

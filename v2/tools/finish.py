"""finish.py shot f0 f1 - raw frames in film/<shot>/raw become finished frames in film/<shot>: the samples of the neighbours are laid in (gather.py), what the making-of needs is kept, and raw frames nobody needs any more go.
A frame waits until the four on either side of it are there (or do not exist in this shot)."""
import sys,os,json,math,numpy as np;sys.path[:0]=['/home/user/bird-world/v2/tools','/home/user/bird-world/v2/making']
import OpenEXR,gather
R=4;F_='/home/user/bird-world/v2/film/'
def run(shot,a,b):
    d=F_+shot;raw=d+'/raw';J=json.load(open(raw+'/space.json'));q=raw+'/cams.json';C=json.load(open(q)) if os.path.exists(q) else None;F={};has=lambda k:os.path.exists(f'{raw}/{k:04d}.exr');done=lambda k:os.path.exists(f'{d}/{k:04d}.exr')
    if os.path.exists(raw+'/sun.json'): open(d+'/sun.json','w').write(open(raw+'/sun.json').read())
    for t in range(a,b+1):
        if done(t) or not has(t): continue
        if not all(has(k) for k in range(max(a,t-R),min(b,t+R)+1)): continue
        for k in list(F):
            if k<t-R: del F[k]
        for k in range(max(a,t-R),min(b,t+R)+1):
            if k not in F: F[k]=gather.read(f'{raw}/{k:04d}.exr')
        o,n=gather.final(t,F,J,R);D,N,P,A=F[t]
        if C and C['range'][0]<=t<=C['range'][1] and str(t) in C:
            import layers;e,z=(math.radians(C['sun'][k]) for k in('el','az'));layers.dump(t,layers.make(P,np.array(C[str(t)],'f4'),[math.sin(z)*math.cos(e),math.cos(z)*math.cos(e),math.sin(e)],N,o,.74))
        if shot=='rise':                                                                      # how far every third pixel is: the making-of lights up what stands there, and must know what hides it
            os.makedirs(F_+'../making/depth',exist_ok=True);e_=np.array(J[str(t)]['loc'],'f4');q_=P[1::3,1::3];z_=np.linalg.norm(q_-e_,axis=-1);z_[np.abs(q_).sum(-1)<1e-6]=6e4;np.savez_compressed(F_+f'../making/depth/{t:04d}.npz',z=np.clip(z_,0,6e4).astype('f2'))
        if os.environ.get('KEEPPOS') or shot in('flya','street','roof','leaf','coda','weed'):         # where every pixel lies, seen from the eye: tools/steady.py lays the light of the ground over whole seconds
            os.makedirs(d+'/pos',exist_ok=True);V=P-np.array(J[str(t)]['loc'],'f4');V[(P==0).all(2)]=0;np.savez_compressed(f'{d}/pos/{t:04d}.npz',q=V.astype('f2'))
        if shot in('rise','fly','flya') and t%16==0: os.makedirs(F_+'../making/pos',exist_ok=True);np.savez(F_+f'../making/pos/{shot}_{t:04d}.npz',P=P[::2,::2].astype('f4'),C=o[::2,::2].astype('f2'))
        p=f'{d}/{t:04d}.exr';OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{'ViewLayer.Combined':np.ascontiguousarray(np.clip(np.nan_to_num(o),0,6e4).astype('f2'))}).write(p+'.tmp');os.replace(p+'.tmp',p);print('finished',shot,t,'frames per pixel',round(float(n.mean()),2),flush=True)
    for x in sorted(os.listdir(raw)):
        if x.endswith('.exr') and x[:4].isdigit() and all(done(k) for k in range(max(a,int(x[:4])-R),min(b,int(x[:4])+R)+1)): os.remove(f'{raw}/{x}')
run(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]))

"""pack.py file.exr... - keep a finished frame as half floats (a third of the size); positions stay full precision. Shots whose look mixes in no untouched samples (raw 0) lose that layer"""
import sys,os,json,numpy as np,OpenEXR
LK=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../looks.json'))
def rgb(C,w):
    """a pass as height x width x 3, whether the file keeps it whole or as three separate channels"""
    q=[C[k].pixels for k in sorted(C) if w in k];return q[0][...,:3] if q[0].ndim==3 else np.stack(q[:3],-1)
for p in sys.argv[1:]:
    f=OpenEXR.File(p);C=f.parts[0].channels if len(f.parts)==1 else {k:c for q in f.parts for k,c in q.channels.items()}
    lean=LK.get(os.path.basename(os.path.dirname(os.path.abspath(p))),{}).get('raw',.22)==0;nn=[k for k in C if 'Noisy' in k]
    if any(c.pixels.dtype==np.float16 for c in C.values()) and not(lean and nn): continue
    cj=os.path.join(os.path.dirname(os.path.abspath(p)),'cams.json');ps=[k for k in C if 'Position' in k]
    if ps and os.path.exists(cj):                                                            # frames for the making-of: taken apart while everything is still there
        J=json.load(open(cj));fr=int(os.path.basename(p)[:4])
        if J['range'][0]<=fr<=J['range'][1] and str(fr) in J:
            import math;sys.path.insert(0,'/home/user/bird-world/v2/making');import layers;g=lambda w:rgb(C,w).astype('f4');e_,z_=(math.radians(J['sun'][k]) for k in('el','az'))
            layers.dump(fr,layers.make(g('Position'),np.array(J[str(fr)],'f4'),[math.sin(z_)*math.cos(e_),math.cos(z_)*math.cos(e_),math.sin(e_)],np.nan_to_num(g('Noisy')),np.nan_to_num(g('Combined')),.74))
        sh=os.path.basename(os.path.dirname(os.path.abspath(p)))
        if sh in('rise','fly','flya') and fr%16==0:                                          # every sixteenth frame gives its points in space to the cloud of part 07 (making/cloud.py)
            g=lambda w:rgb(C,w)[::2,::2];os.makedirs('/home/user/bird-world/v2/making/pos',exist_ok=True);np.savez(f'/home/user/bird-world/v2/making/pos/{sh}_{fr:04d}.npz',P=g('Position').astype('f4'),C=np.nan_to_num(g('Combined')).astype('f2'))
        for k in ps: del C[k]
    bake=LK.get(os.path.basename(os.path.dirname(os.path.abspath(p))),{}).get('bake',0.)
    if bake and nn:                                                                          # the share of untouched samples goes in now, as camera.lin does it, and the layer can go
        import cv2;kc=next(k for k in C if 'Combined' in k);a=C[kc].pixels[...,:3].astype('f4');n=C[nn[0]].pixels[...,:3].astype('f4');m=cv2.dilate(a,np.ones((3,3)))*3.+.03;C[kc].pixels=a*(1-bake)+np.minimum(np.nan_to_num(n),m)*bake
    o={}
    for k,c in C.items():
        if lean and k in nn: continue
        x=c.pixels
        if x.ndim==3: x=np.ascontiguousarray(np.clip(np.nan_to_num(x[...,:3]),-6e4,6e4).astype('f2'))
        elif 'Position' in k: x=np.ascontiguousarray(x.astype('f4'))
        else: x=np.ascontiguousarray(np.clip(np.nan_to_num(x),-6e4,6e4).astype('f2'))
        o[k]=x
    OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},o).write(p+'.tmp');os.replace(p+'.tmp',p)

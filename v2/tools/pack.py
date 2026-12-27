"""pack.py file.exr... - keep a finished frame as half floats (a third of the size); positions stay full precision. Shots whose look mixes in no untouched samples (raw 0) lose that layer"""
import sys,os,json,numpy as np,OpenEXR
LK=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/../looks.json'))
for p in sys.argv[1:]:
    f=OpenEXR.File(p);C=f.parts[0].channels if len(f.parts)==1 else {k:c for q in f.parts for k,c in q.channels.items()}
    lean=LK.get(os.path.basename(os.path.dirname(os.path.abspath(p))),{}).get('raw',.22)==0;nn=[k for k in C if 'Noisy' in k]
    if any(c.pixels.dtype==np.float16 for c in C.values()) and not(lean and nn): continue
    o={}
    for k,c in C.items():
        if lean and k in nn: continue
        x=c.pixels
        if x.ndim==3: x=np.ascontiguousarray(np.clip(np.nan_to_num(x[...,:3]),-6e4,6e4).astype('f2'))
        elif 'Position' in k: x=np.ascontiguousarray(x.astype('f4'))
        else: x=np.ascontiguousarray(np.clip(np.nan_to_num(x),-6e4,6e4).astype('f2'))
        o[k]=x
    OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},o).write(p+'.tmp');os.replace(p+'.tmp',p)

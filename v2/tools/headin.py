"""headin.py - frames drawn with the real shutter (film.py HEAD=film/head.json, film/riseh) take the place of the made ones in film/rise"""
import os,sys,glob,numpy as np,OpenEXR;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from devel import load,pick
F='/home/user/bird-world/v2/film/'
for p in sorted(glob.glob(F+'riseh/0*.exr')):
    if 'part' in p: continue
    q=F+'rise/'+os.path.basename(p);a=np.nan_to_num(np.ascontiguousarray(pick(load(p),'Combined','RGB')[...,:3])).astype('f4');b=np.ascontiguousarray(pick(load(q),'Combined','RGB')[...,:3]).astype('f4');k=np.median(a[::4,::4].mean(2))/np.median(b[::4,::4].mean(2))
    OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{'ViewLayer.Combined':np.clip(a,0,6e4).astype('f2')}).write(q+'.tmp');os.replace(q+'.tmp',q);print(os.path.basename(p),'light new/old',round(float(k),3))

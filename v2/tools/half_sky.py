"""half_sky.py name... - an 8k sky as half floats: twice the detail of the 4k one for the memory of a 4k one and a half"""
import sys,cv2,numpy as np,OpenEXR
for n in sys.argv[1:]:
    p='/home/user/bird-world/v2/ph/hdri/'+n;a=cv2.imread(p+'_8k.hdr',cv2.IMREAD_UNCHANGED)[...,::-1];print(n,a.shape,float(a.max()));OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':np.ascontiguousarray(np.clip(a,0,6e4).astype('f2'))}).write(p+'_8k.exr')

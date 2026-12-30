"""meld.py a b shotA shotB - two scenes that show the same place from the same eye melt into one another over the frames a..b: film/<shotA> (the scene we leave) into film/<shotB>, whose frames as they were go to unmended/.
Leaves and the flecks of light on the ground, which the two scenes scatter differently, then change as a gust would change them and not from one frame to the next."""
import sys,os,shutil,numpy as np;sys.path.insert(0,'/home/user/bird-world/v2/tools');import OpenEXR
from camera import load,pick
F='/home/user/bird-world/v2/film/';a,b,A,B=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4];os.makedirs(f'{F}{B}/unmended',exist_ok=True)
for f in range(a,b+1):
    p=f'{F}{B}/{f:04d}.exr';u=f'{F}{B}/unmended/{f:04d}.exr';os.path.exists(u) or shutil.copyfile(p,u);x=(f-a+1)/(b-a+2);w=x*x*(3-2*x)
    o=pick(load(f'{F}{A}/{f:04d}.exr'),'Combined','RGB').astype('f4');n=pick(load(u),'Combined','RGB').astype('f4');z=o*(1-w)+n*w
    OpenEXR.File({'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage},{'ViewLayer.Combined':np.ascontiguousarray(np.clip(z,0,6e4).astype('f2'))}).write(p+'.tmp');os.replace(p+'.tmp',p);print('melted',f,round(w,3),flush=True)

"""path.py - the bird's own numbers for part 07: where it was, where it looked, how far its eye was focused, every frame of the closing flight. Taken from the lines of scene/ascent.py themselves"""
import sys;sys.path[:0]=['/home/user/bird-world/v2/scene']
import numpy as np,math,re,film as f
from ascent import *
s=open('/home/user/bird-world/v2/scene/ascent.py').read();a=s.index("    KEY=np.array([(-14.2");b=s.index("    keep=[];rq=");n1=f.noise1;exec('\n'.join(l[4:] if l.startswith('    ') else l for l in s[a:b].split('\n')),globals())
T=np.arange(-312,827)/24.;C=np.array([cam(t) for t in T]);L=np.array([look(t) for t in T]);R_=np.array([rol(t) for t in T]);np.savez('/home/user/bird-world/v2/making/path.npz',t=T,cam=C,look=L,roll=R_);print(C[0].round(1),C[312].round(1),C[-1].round(1))

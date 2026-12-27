"""fogbake.py file.exr... - march the fog for finished frames ahead of the cut (the marcher must not run in several threads at once)"""
import sys,os;sys.path.insert(0,'/home/user/bird-world/v2/tools')
import numpy as np,fog
from devel import load
for p in sys.argv[1:]:
    if os.path.exists(os.path.dirname(os.path.abspath(p))+'/fog.json'): d=load(p);h,w=d['Position.X'].shape;fog.over(np.zeros((h,w,3),'f4'),d,p)

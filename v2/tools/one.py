"""one.py shot in.exr out.jpg [key=value ...] - develops one frame with the shot's look, for looking at closely"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from camera import *
import cv2
s,p,o=sys.argv[1:4];k=look(s);[k.update({a.split('=')[0]:float(a.split('=')[1])}) for a in sys.argv[4:]];c=lin(p,k.pop('raw',.22),k.pop('speck',False));cv2.imwrite(o,shoot(c,seed=3,sun=sun_of(p),**k))

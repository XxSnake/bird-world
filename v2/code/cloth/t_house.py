import sys,time;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from bai import *
import bai
s=reset();sky(az=140);k=Kit();k.house(20,33,8.2,8.5,3,1);k.house(33.2,43,8.2,8,2,1);k.flush();z=float(gs(30));print({m:sum(b[2]) for m,b in k.B.items()})
g=NT('gr');q=W2(np.array([0.,70,70,0]),np.array([-20.,-20,8.3,8.3]));mesh('g',np.c_[q,np.full(4,z+.12)],[(0,1,2,3)],scan('gg','asphalt_04',3.),uv=np.array([[[0,0],[70,0],[70,28],[0,28]]],float))
c=W2(44,-9.);l=W2(30,10);camera((*c,z+4.2),(*l,z+4.0),26);output(R+'test/house.exr',1200,720,32);t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)

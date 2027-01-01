"""t_near.py - the two near trees on bare ground: whole, and a trunk close by"""
from lib import *;import trees2,sys,time
reset();sky('syferfontein_18d_clear_puresky',226);T=trees2.grab(['near0','near1']);T['near1'].location=(11,2,0);mesh('g',np.array([(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)]),np.array([(0,1,2,3)]),m_plain('gg',(.2,.19,.17)) if 'm_plain' in globals() else None)
for i,(c,l,f) in enumerate((((5,-17,3.2),(5,0,6.),24),((3.,-6.,3.),(0,0,3.2),30),((8.,-4.5,3.),(11,2,3.4),30))):
    camera(c,l,f);output(R+f'round/n1/tree/{i:04d}.png',1200,800,40);t=time.time();bpy.ops.render.render(write_still=True);print('r',round(time.time()-t,1))

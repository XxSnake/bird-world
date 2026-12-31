import sys,time;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from basin import *
import film as f;from air import apply
reset();sky('autumn_field_puresky',132);f.basin();buildings(0,0,1500);forest((-5600,-3300,-180,3300),1/120.);apply(vis=26000)
camera((60,20,float(ground(60.,20.))+30),(-3000,-500,700),50);output(R+'test/forest.exr',960,540,20);t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)

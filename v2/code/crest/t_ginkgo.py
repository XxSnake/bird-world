import sys,time;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from air import *
s=reset();sky();sky('autumn_field_puresky',35);p=plants(['gk0','gk0_lv','gk1','gk1_lv','gk2','gk2_lv']);p['gk1'].location=p['gk1_lv'].location=(9,5,0);p['gk2'].location=p['gk2_lv'].location=(-8,7,0)
g=NT('gr');mesh('g',[(-80,-80,0),(80,-80,0),(80,80,0),(-80,80,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.16,.15,.14),Roughness=.9)));apply()
i=sys.argv[1];camera(*{'far':((-7,-19,1.8),(1.5,0,6.1),26),'near':((-2.2,-7.5,7.2),(-.5,0,7.6),70)}[i]);c=bpy.context.scene.camera.data
if i=='near': c.dof.use_dof=True;c.dof.focus_distance=5.;c.dof.aperture_fstop=1.6;c.lens=85
output(R+f'test/gk_{i}.exr',960,540,28);t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)

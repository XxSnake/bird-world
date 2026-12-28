import sys,time;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from air import *
s=reset();sky('syferfontein_18d_clear_puresky',float(sys.argv[2]) if len(sys.argv)>2 else 60);N=[f'gn{i}' for i in range(5)];p=plants([n+e for n in N for e in('','_lv')])
for i,n in enumerate(N):
    for e in('','_lv'): p[n+e].location=((i-2)*8.2,0,0)
g=NT('gr');mesh('g',[(-80,-80,0),(80,-80,0),(80,80,0),(-80,80,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.16,.15,.14),Roughness=.9)));apply()
camera((0,-34,2.),(0,0,6.),35)
output(R+'test/gn.exr',1920,640,24);t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)

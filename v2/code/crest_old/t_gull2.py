import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from basin import *
import film
s=reset();sky('autumn_field_puresky',200);G,v0=film.gulls(8,4);print('ext',v0.min(0),v0.max(0))
film.flap(G,v0,1.3,lambda i,t:((i%4)*1.7-2.5+.0*t,2.*t+(i//4)*.4,(i//4)*1.2))
g=NT('gr');mesh('g',[(-80,-80,-9),(80,-80,-9),(80,80,-9),(-80,80,-9)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.05,.09,.12),Roughness=.3)))
camera((0,-6,1.6),(0,2.6,.7),32);output(R+'test/gull2.exr',1000,500,20);bpy.ops.render.render(write_still=True)

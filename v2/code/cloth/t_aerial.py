import sys,time,json;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from basin import *
which=sys.argv[1];W,H,N=[int(q) for q in sys.argv[2].split('x')];t=time.time();s=reset();sky(az=140);m=m_ground();I=(-9000,-7000,7000,9000);terrain(m,I,20,'in');terrain(m,(X0+40,Y1-45900,X0+33900,Y1-60),80,'out',hole=I);lake()
gz=lambda x,y,h:float(ground(np.array([float(x)]),np.array([float(y)]))[0])+h
V={'town':((1950,-420,gz(1950,-420,150)),(-2500,900,330),30),'lake':((6300,900,LAKE+2.2),(-3000,1500,900),32),'high':((-1700,-1500,gz(-1700,-1500,420)),(3200,900,-120),26)}[which]
if which!='lake': buildings(1200,200,4200);roads(1200,200,2600);solar();trees(1200,200,3200)
else: buildings(4000,900,2800);trees(3900,900,2200)
print('built',time.time()-t);camera(*V);output(R+f'test/{which}.exr',W,H,N);json.dump({'cam':list(V[0])},open(R+f'test/{which}.exr.json','w'));t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)

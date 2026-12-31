import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from basin import *
import trees2
s=reset();sky('autumn_field_puresky',215);N=['ever0','ever1','ever2','ever3','ever4','ever5','euc0','gold0','gold1','rust0'];p=trees2.grab(N);r=np.random.default_rng(1)
g=NT('gr');mesh('g',[(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.09,.085,.05),Roughness=.9)))
for i,n in enumerate(N): instances(p[n],np.array([[i*9.-41,0,0]]),[r.random()*6],[1.],'a'+n)
p=trees2.grab(N);n=900;x,y=r.uniform(-120,120,n),r.uniform(25,300,n);w=r.choice(10,n,p=[.16,.15,.13,.13,.13,.12,.06,.04,.04,.04])
for i,m in enumerate(N): k=w==i;instances(p[m],np.stack([x[k],y[k],0*x[k]],1),r.random(k.sum())*6.28,r.uniform(.6,1.1,k.sum()),'b'+m)
camera((0,-62,26),(0,20,3.),40);output(R+'test/trees3.exr',1280,640,24);import time;t=time.time();bpy.ops.render.render(write_still=True);print('render',time.time()-t)

"""t_detail.py out.png - pruned trees, the bus and the signal arms, seen close by"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth')
from basin import *
import trees2,ascent,fleet
s=reset();sky('autumn_field_puresky',215);N=['ever0','ever1','ever2','ever3','euc0','rust0'];p=trees2.grab(N);g=NT('gr');mesh('g',[(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.09,.085,.05),Roughness=.9)))
if '--raw' not in sys.argv: ascent.prune()
for i,n in enumerate(N): instances(p[n],np.array([[i*9.-28,8,0]]),[0.],[1.],'a'+n)
ascent.furniture(lambda a,b:0.*np.asarray(a),None) if False else None
o=fleet.model('bus');print([m.name for m in o.data.materials]);o.location=(-10,-9,0)
cap=[];real=ascent.mesh;ascent.mesh=lambda *a,**k:(cap.append(a[0]),real(*a,**k))[1];gs0=ascent.gs;ascent.gs=lambda q:np.asarray(q)*0.;w0=ascent.W2;C=np.array([-66.,15.5]);ascent.W2=lambda a,b:w0(np.asarray(a)-C[0],np.asarray(b)-C[1])+np.array([14.,-12.]);ascent.furniture(lambda a,b:0.,None)
camera((0,-44,9),(0,5,5.),34);output(sys.argv[1],1280,640,24)
bpy.ops.render.render(write_still=True)

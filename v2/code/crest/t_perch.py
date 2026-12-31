"""t_perch.py out [W H N] [VAR=..] - the bird's own feet, by themselves: twig, feet, breast against a blurred slope of gold; for looking at the model without the street"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from lib import *
import bird,os
a=[q for q in sys.argv[1:] if '=' not in q];V=dict(q.split('=') for q in sys.argv[1:] if '=' in q);E=lambda k,d:float(V.get(k,d));reset();sky('syferfontein_18d_clear_puresky',226)
R=.0035;fw,up,sd=np.array([1.,0,0]),np.array([0,0,1.]),np.array([0,-1.,0]);T=np.zeros(3)
v,f,c=bird.feet(T,fw,up,sd,R,lift=(E('L0',0),E('L1',0)));bird.mesh('feet',v,f,bird.skin(),col=c[f],smooth=True)
import perch;perch.twig(T,sd,R)
b,F,C=bird.body(T+np.array([E('BX',-.026),0,E('BZ',.0270)]),bird.U(np.array([.75,0,.66])),bird.U(np.array([-.66,0,.75])),sd,.0300,.0195,.0185);bird.mesh('down',b,F,bird.plume(),col=C[F],smooth=True)
b,F,C=bird.trousers(*bird.tops(T,fw,up,sd,R,lift=(E('L0',0),E('L1',0))),fw);bird.mesh('shank',b,F,bird.plume(),col=C[F],smooth=True)
g=NT('ground');p=g('TexCoord').outputs['Object'];n=g.noise(p,1.3,5,.6);mesh('gr',[[-20,-20,-6],[20,-20,-6],[20,20,-6],[-20,20,-6]],[[0,1,2,3]],g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(n,.45,.55),(.12,.12,.12),(.55,.36,.06)),Roughness=.9)))
W,H,N=[int(q) for q in (a[1:4] or (640,360,32))];o=camera((0,0,0),(0,1,0),E('LN',34));e=np.array([E('EX',.012),E('EY',0),E('EZ',.064)]);aim(o,e,e+np.array([E('DX',.04),0,-1.]),0.);o.data.dof.use_dof=True;o.data.dof.focus_distance=E('FD',float(np.linalg.norm(e-T))-.005);o.data.dof.aperture_fstop=E('FN',11.);o.data.clip_start=.004
if E('BI',1): bird.bill().parent=o
output(a[0],W,H,N);sc=bpy.context.scene;sc.render.use_motion_blur=False;sc.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)

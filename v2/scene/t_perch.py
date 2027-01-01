"""t_perch.py out [W H N] [VAR=..] - the bird's own feet, by themselves: twig, feet, breast against a blurred slope of gold; for looking at the model without the street"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/scene');from lib import *
import bird,os
a=[q for q in sys.argv[1:] if '=' not in q];V=dict(q.split('=') for q in sys.argv[1:] if '=' in q);E=lambda k,d:float(V.get(k,d));reset();sky('syferfontein_18d_clear_puresky',E('LA',226))
R=.0035;fz=math.radians(E('FZ',205.));fw,up=np.array([math.sin(fz),math.cos(fz),0]),np.array([0,0,1.]);sd=np.cross(fw,up);T=np.zeros(3)             # the way the bird faces in the film
v,f,c=bird.feet(T,fw,up,sd,R,lift=(E('L0',0),E('L1',0)));bird.mesh('feet',v,f,bird.skin(),col=c[f],smooth=True)
import perch;P_,KN=perch.twig(T,sd,R)
if E('PL',1):
    import close,litter;close.FINE=True;close.CURL=.62;litter.VE,litter.RO,litter.LIFE,litter.EDGE=1.5,.18,1.,.16;litter.NERVE[0]=True;far=[k for k in KN if abs(np.dot(k[0]-T,sd))>.035];H=perch.Hero([(k[0]-k[1]*.004,k[0]+k[1]*.030+up*.004,.0011,.9) for k in far],seed=8,name='perchleaf');m_=H.o.modifiers.new('soft','SUBSURF');m_.levels=m_.render_levels=2
b,F,C=bird.body(T+fw*E('BX',-.031)+up*E('BZ',.034),bird.U(fw*.75+up*.66),bird.U(-fw*.66+up*.75),sd,.0300,.0195,.0185);bird.mesh('down',b,F,bird.plume(),col=C[F],smooth=True)
b,F,C=bird.trousers(*bird.tops(T,fw,up,sd,R,lift=(E('L0',0),E('L1',0))),fw);bird.mesh('shank',b,F,bird.plume(),col=C[F],smooth=True)
g=NT('ground');p=g('TexCoord').outputs['Object'];n=g.noise(p,1.3,5,.6);mesh('gr',[[-20,-20,-6],[20,-20,-6],[20,20,-6],[-20,20,-6]],[[0,1,2,3]],g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(n,.45,.55),(.12,.12,.12),(.55,.36,.06)),Roughness=.9)))
W,H,N=[int(q) for q in (a[1:4] or (640,360,32))];o=camera((0,0,0),(0,1,0),E('LN',34));e=fw*E('EX',-.002)+sd*E('EY',0)+up*E('EZ',.071);aim(o,e,e+fw*E('DX',.028)-up,0.);o.data.dof.use_dof=True;o.data.dof.focus_distance=E('FD',float(np.linalg.norm(e-T))-.005);o.data.dof.aperture_fstop=E('FN',11.);o.data.clip_start=.004
if E('BI',1): bird.bill().parent=o
output(a[0],W,H,N);sc=bpy.context.scene;sc.render.use_motion_blur=False;sc.cycles.use_denoising=True;bpy.ops.render.render(write_still=True)

"""m04.py frames WxHxSPP outdir - one leaf, its twig, its tree, its street: one pull back over four powers of ten. Studio renders for part 04"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/making')
from stage import *
import bai,close
from close import *
from street import W2,EX,EN
F,spec,O=sys.argv[1:4];F=[int(q) for q in F.split(',') if q] if ',' in F or '-' not in F else list(range(int(F.split('-')[0]),int(F.split('-')[1])+1));W_,H_,N_=[int(q) for q in spec.split('x')];FPS=24
s=studio(floor=(.016,.0165,.018),size=520.,z=0.,spp=N_,wh=(W_,H_))
TR=['gn0','gn1','gn2','gn3','gn4'];need=TR if max(F)>95 else TR[:1]
with bpy.data.libraries.load(R+'lib/ginkgo5.blend',link=False) as (a,b): b.objects=[n for n in a.objects if n.split('_')[0] in need]
OB={o.name:o for o in b.objects};nl={k:len(OB[k+'_lv'].data.vertices)//13 for k in need}
for k in need: bpy.context.scene.collection.objects.link(OB[k]);bpy.context.scene.collection.objects.link(OB[k+'_lv'])
thin([k+'_lv' for k in need],.9);print('leaves per tree',nl)
# the tree the leaf belongs to stands at the origin; the others come in two rows, along +x, 6.4 m apart
r=np.random.default_rng(12);SP=[(OB['gn0'],OB['gn0_lv'],0.,0.,0.)];N_TREES=1
if len(need)>1:
    for i in range(-4,17):
        for sd in(0,1):
            if i==0 and sd==0: continue
            k=TR[r.integers(0,5)];x=i*6.4+r.normal(0,.3);y=sd*9.5+r.normal(0,.15);z=r.random()*6.28;sc=r.uniform(.8,1.12);L=[]
            for n in(k,k+'_lv'): o=OB[n].copy();bpy.context.scene.collection.objects.link(o);o.location=(x,y,0);o.rotation_euler=(0,0,z);o.scale=(sc,)*3;L.append(o)
            SP.append((*L,x,y,z))
    for k in TR[1:]:
        for n in(k,k+'_lv'): OB[n].hide_render=True
    N_TREES=len(SP)
# growth in the shader: how far a point is from the root along the wood, against how far this tree has got
GV=[]
def growing(m,leafy):
    g=NT.__new__(NT);g.m=m;g.t=m.node_tree;o=next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL');src=o.inputs[0].links[0].from_socket;M=g.math;p=g('SeparateXYZ',Vector=g('TexCoord').outputs['Object']);rr=M('SQRT',M('ADD',M('MULTIPLY',p.outputs[0],p.outputs[0]),M('MULTIPLY',p.outputs[1],p.outputs[1])));q=M('ADD',M('MULTIPLY',p.outputs[2],.75),M('MULTIPLY',rr,1.5));q=M('ADD',q,M('MULTIPLY',g.noise(g('TexCoord').outputs['Object'],1.3,2),1.6))
    l=g('SeparateXYZ',Vector=g('ObjectInfo').outputs['Location']);dl=M('ABSOLUTE',l.outputs[0]);v=g('Value');u=g('Value');GV.append((v.outputs[0],u.outputs[0],1.4 if leafy else 0.));own=M('LESS_THAN',M('ADD',dl,M('ABSOLUTE',l.outputs[1])),.1);G=M('ADD',M('MULTIPLY',own,v.outputs[0]),M('MULTIPLY',M('SUBTRACT',1.,own),M('SUBTRACT',u.outputs[0],M('MULTIPLY',dl,.42))));x=M('SUBTRACT',G,q);vis=g.ramp(x,0.,.05);k=g.ramp(x,0.,1.5);e=M('MULTIPLY',M('SUBTRACT',1.,k),1.)
    ad=g('AddShader',i0=src,i1=g('Emission',Color=(1.,.60,.22),Strength=M('MULTIPLY',e,1.1 if leafy else 2.4)));g.t.links.new(g('MixShader',i0=vis,i1=g('BsdfTransparent'),i2=ad).outputs[0],o.inputs[0])
close.FINE=True;close.TINT=(.10,.02);close.AGE=.75
c0=np.array([-2.35,-3.05,3.0]);hero=Hero([(c0+[-.55,.35,.16],c0+[.16,-.04,.03],.0042,.85),(c0+[-.40,.10,-.06],c0+[-.02,.10,-.12],.0030,.8)],seed=11)
wood=[m for m in bpy.data.materials if m.name.startswith('gk_bark')];lvm=[m for m in bpy.data.materials if m.name.startswith('ginkgo_leaf')]
[growing(m,False) for m in wood];[growing(m,True) for m in lvm]
# the first leaf: the one nearest the lens; it is drawn vein by vein
eye=np.array([-.25,-1.,.12]);eye/=np.linalg.norm(eye);cen=np.einsum('nij,j->ni',hero.R,[0,1.25*.039,0])+hero.B;sc_=cen@eye+.0*cen[:,0]-.35*np.abs((cen-cen.mean(0))@[1,0,0]);h=int(np.argmax(sc_));Y_=np.array([.18,.10,-1.]);Y_/=np.linalg.norm(Y_);Z_=eye-Y_*(eye@Y_);Z_/=np.linalg.norm(Z_);hero.R[h]=np.stack([np.cross(Y_,Z_),Y_,Z_],-1);hc=hero.B[h]+Y_*.05
m=bpy.data.materials['leafhi'];g=NT.__new__(NT);g.m=m;g.t=m.node_tree;o_=next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL');src=o_.inputs[0].links[0].from_socket;M=g.math;P_=g('NewGeometry').outputs['Position'];d_=g('VectorMath',_set={'operation':'DISTANCE'},i0=P_,i1=tuple(hero.B[h])).outputs['Value'];V1=g('Value');V2=g('Value');x=M('SUBTRACT',V1.outputs[0],d_);uv=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);w_=g.noise(g('CombineXYZ',X=M('MULTIPLY',uv.outputs[0],3.),Y=M('MULTIPLY',uv.outputs[1],2.)),4.,3);ve=M('POWER',M('ABSOLUTE',M('SINE',M('ADD',M('MULTIPLY',uv.outputs[0],62.),M('MULTIPLY',w_,2.2)))),6.)
body=g.ramp(M('SUBTRACT',V2.outputs[0],d_),0.,.012);line=M('MULTIPLY',M('MULTIPLY',ve,g.ramp(x,0.,.002)),M('SUBTRACT',1.,body));tip=M('MULTIPLY',g.ramp(x,0.,.001),g.ramp(x,.006,.0));gl=M('ADD',line,M('MULTIPLY',tip,1.));base=g('MixShader',i0=body,i1=g('BsdfTransparent'),i2=src);g.t.links.new(g('AddShader',i0=base,i1=g('Emission',Color=(1.,.66,.28),Strength=M('MULTIPLY',gl,2.6))).outputs[0],o_.inputs[0])
tb=bpy.data.objects['hero_twig'].data.materials[0];g=NT.__new__(NT);g.m=tb;g.t=tb.node_tree;o_=next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL');src=o_.inputs[0].links[0].from_socket;d_=g('VectorMath',_set={'operation':'DISTANCE'},i0=g('NewGeometry').outputs['Position'],i1=tuple(hero.B[h])).outputs['Value'];V3=g('Value');g.t.links.new(g('MixShader',i0=g.ramp(g.math('SUBTRACT',V3.outputs[0],d_),0.,.01),i1=g('BsdfTransparent'),i2=src).outputs[0],o_.inputs[0])
s.cycles.transparent_max_bounces=48
lamp('SUN',(-30,34,26),(0,0,0),4.6,(1.,.82,.58),1.2);lamp('SUN',(24,-40,30),(0,0,0),1.5,(.75,.86,1.),14)
def pose(t):
    hero.update(t*.6,.35);V1.outputs[0].default_value=float(np.interp(t,[.1,1.35],[.0,.125]));V2.outputs[0].default_value=float(np.interp(t,[1.05,1.9,2.3,3.4],[-.02,.10,.13,.9]));V3.outputs[0].default_value=float(np.interp(t,[1.9,3.3],[-.01,1.2]))
    for v,u,lag in GV: v.default_value=float(np.interp(t,[2.5,5.2],[-.5,20.]))-lag;u.default_value=float(np.interp(t,[4.6,8.9],[-.5,66.]))-lag
    a=ease(t,1.5,8.6);D=math.exp(np.interp(a,[0,1],[math.log(.155),math.log(41.)]));e=np.array([-.25,-1.,.12])*(1-a)+np.array([-.62,-1.,.34])*a;e/=np.linalg.norm(e);k=out(t,2.6,8.6);foc=hc+(np.array([20.,3.,4.2])-hc)*ease(t,3.4,9.2)*(1 if len(need)>1 else .0)+(np.array([0.,0.,5.4])-hc)*ease(t,2.4,5.2)*(1-ease(t,3.4,9.2));p=foc+e*D;p[2]=max(p[2],1.2);return p,foc,float(np.interp(t,[0,3,8],[55,42,32]))
c=camera((0,0,5),(0,1,5),35);c.data.clip_start=.01;os.makedirs(O,exist_ok=True);print('trees',N_TREES,'leaves in the street',sum(nl[q[0].name.split('.')[0]] for q in SP))
# how many leaves have opened: the same rule as in the shader, leaf by leaf (its noise taken at its mean)
LQ={}
for k_ in need:
    me=OB[k_+'_lv'].data;v_=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',v_);v_=v_.reshape(-1,13,3).mean(1);LQ[k_]=np.sort(.75*v_[:,2]+1.5*np.hypot(v_[:,0],v_[:,1])+.8)
def opened(t):
    v=float(np.interp(t,[2.5,5.2],[-.5,20.]))-1.4;u=float(np.interp(t,[4.6,8.9],[-.5,66.]))-1.4;n=int(np.searchsorted(LQ['gn0'],v)) if t>2.5 else 0
    for q in SP[1:]: n+=int(np.searchsorted(LQ[q[0].name.split('.')[0]],u-.42*abs(q[2]))) if t>4.6 else 0
    return n+len(hero.B)
import json
def note(f,l,q,ln_,**k):
    """what the captions and dimension lines need to find their place"""
    p=O+'/cam.json';J=json.load(open(p)) if os.path.exists(p) else {};J[str(f)]=dict(loc=[float(x) for x in l],to=[float(x) for x in q],lens=float(ln_),**k);json.dump(J,open(p,'w'))
import time
for f in F:
    p=f'{O}/{f:04d}.exr'
    if os.path.exists(p): continue
    a=time.time();l,q,n=pose(f/FPS);note(f,l,q,n,leaves=opened(f/FPS));aim(c,l,q);c.data.lens=n;c.data.dof.use_dof=f<110;c.data.dof.focus_distance=float(np.linalg.norm(np.array(l)-hc));c.data.dof.aperture_fstop=5.6;shot(p);print('frame',f,round(time.time()-a,1),flush=True)

"""stage.py - a dark studio for the models of the film: pieces that fly in, clay that turns into material behind a moving sheet of light"""
import os,sys;os.environ.setdefault('BYTECOL','1');open('/proc/self/oom_score_adj','w').write('1000')
R='/home/user/bird-world/v2/';sys.path[:0]=[R+'scene',R+'tools']
import bpy,numpy as np,math
from lib import *
import lib
M=R+'making/'
def cl(x,a=0.,b=1.): return np.minimum(np.maximum(x,a),b)
def ease(t,a,b): x=cl((t-a)/(b-a));return x*x*(3-2*x)
def out(t,a,b): return 1-(1-cl((t-a)/(b-a)))**3
def studio(bg=(.0045,.0055,.0075),floor=None,size=400.,z=0.,spp=24,wh=(1280,720)):
    s=reset();w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.10,.125,.17,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
    if floor:
        g=NT('floor');p=g('NewGeometry').outputs['Position'];d=g('VectorMath',_set={'operation':'LENGTH'},i0=p).outputs['Value'];c=g.mix(g.ramp(d,size*.02,size*.30),floor,bg);o=g('MixShader',i0=g.ramp(d,size*.05,size*.32),i1=g('BsdfDiffuse',Color=c),i2=g('Emission',Color=bg,Strength=1.));m=g.done(o);mesh('floor',[(-size,-size,z),(size,-size,z),(size,size,z),(-size,size,z)],[(0,1,2,3)],m)
    s.render.resolution_x,s.render.resolution_y=wh;s.render.resolution_percentage=100;s.cycles.samples=spp;s.cycles.use_adaptive_sampling=False;s.render.film_transparent=True;s.cycles.max_bounces=6;return s
def lamp(kind,loc,to,power,col=(1,1,1),size=6.):
    from mathutils import Vector
    l=bpy.data.lights.new('l',kind);l.energy=power;l.color=col
    if kind=='SUN': l.angle=math.radians(size)
    else: l.size=size
    o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=loc;o.rotation_mode='QUATERNION';o.rotation_quaternion=(Vector(loc)-Vector(to)).to_track_quat('Z','Y');return o
FRONT=[]
def clayed(d=(1,0,0),width=.5,clay=(.42,.395,.36),band=(1.,.62,.26),skip=('floor',)):
    """every material becomes clay until the front has passed: position along d compared with one animated number"""
    d=np.array(d,float);d/=np.linalg.norm(d)
    for m in bpy.data.materials:
        if m.name.startswith(skip) or not m.use_nodes or m.get('clay'): continue
        m['clay']=1;g=NT.__new__(NT);g.m=m;g.t=m.node_tree;o=next((n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if o is None or not o.inputs[0].is_linked: continue
        src=o.inputs[0].links[0].from_socket;p=g('NewGeometry').outputs['Position'];q=g('VectorMath',_set={'operation':'DOT_PRODUCT'},i0=p,i1=tuple(d)).outputs['Value'];v=g('Value');FRONT.append(v.outputs[0]);x=g.math('SUBTRACT',v.outputs[0],q);k=g.ramp(x,0.,width);e=g.math('MULTIPLY',g.math('MULTIPLY',k,g.math('SUBTRACT',1.,k)),4.)
        cl_=g('BsdfPrincipled',Base_Color=clay,Roughness=.85);mx=g('MixShader',i0=k,i1=cl_,i2=src);ad=g('AddShader',i0=mx,i1=g('Emission',Color=band,Strength=g.math('MULTIPLY',e,1.6)));g.t.links.new(ad.outputs[0],o.inputs[0])
def front(x):
    for s in FRONT: s.default_value=float(x)
def shot(path,spp=None):
    s=bpy.context.scene
    try: s.render.image_settings.media_type='IMAGE'
    except Exception: pass
    s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.image_settings.color_depth='16';s.render.filepath=path;bpy.ops.render.render(write_still=True)
class Swarm:
    """tiles (or anything instanced on faces) flying to their places: P,X,Y rest pose; t0 when each one lands"""
    def __init__(s,name,P,X,Y,t0,proto,uv=None,drop=2.6,dur=.7,seed=3,k=1.):
        import bai
        r=np.random.default_rng(seed);s.P,s.X,s.Y=P,X/np.linalg.norm(X,axis=1,keepdims=True),Y/np.linalg.norm(Y,axis=1,keepdims=True);s.t0=t0;s.dur=dur;s.off=np.stack([r.normal(0,.5,len(P)),r.normal(0,.5,len(P)),drop*r.uniform(.6,1.4,len(P))],1);s.ax=r.normal(size=(len(P),3));s.ax/=np.linalg.norm(s.ax,axis=1,keepdims=True);s.an=r.uniform(-2.6,2.6,len(P));s.k=k;s.o=bai.tile_instances(P,X,Y,name=name,proto=proto,uv=uv,k=k)
    def at(s,t):
        a=1-out(t,s.t0-s.dur,s.t0);vis=(t>s.t0-s.dur).astype(float);th=s.an*a;c,q=np.cos(th)[:,None],np.sin(th)[:,None]
        rot=lambda v:v*c+np.cross(s.ax,v)*q+s.ax*(s.ax*v).sum(1,keepdims=True)*(1-c)
        P=s.P+s.off*a[:,None]**1.3;h=.5*s.k*(vis*np.minimum(1,(1-a)*4+.0))[:,None];X,Y=rot(s.X),rot(s.Y);v=np.stack([P-X*h-Y*h,P+X*h-Y*h,P+X*h+Y*h,P-X*h+Y*h],1);s.o.data.vertices.foreach_set('co',v.astype('f4').ravel());s.o.data.update()
class Grow:
    """the boxes of a Kit, each rising from its own foot; when(center, foot z, top z) -> start time"""
    def __init__(s,K,when,dur=.6,name='g'):
        s.L=[];s.dur=dur
        for m,(q,uv,_) in K.B.items():
            v=np.concatenate(q);u=np.concatenate(uv);i=np.repeat(np.arange(len(q)),[len(a) for a in q]);n=len(q);lo=np.full((n,3),1e9);hi=np.full((n,3),-1e9);np.minimum.at(lo,i,v);np.maximum.at(hi,i,v);mt=K.M.get(m)
            if mt is None:
                import bai;mt=bai.m_plain_(m,(.3,.2,.12))
            o=mesh(name+'_'+m,v,np.arange(len(v)).reshape(-1,4),mt,uv=u.reshape(-1,4,2));s.L.append((o,v,i,lo,hi,when((lo+hi)/2,lo[:,2],hi[:,2])))
    def at(s,t):
        for o,v,i,lo,hi,t0 in s.L:
            k=out(t,t0,t0+s.dur);w=v.copy();w[:,2]=lo[i,2]+(v[:,2]-lo[i,2])*k[i];o.hide_render=bool((k<=.001).all());bad=(k<=.001)[i];w[bad]=lo[i][bad];o.data.vertices.foreach_set('co',w.astype('f4').ravel());o.data.update()

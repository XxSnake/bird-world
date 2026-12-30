"""lib.py - shared helpers for the Cycles scenes: engine, sky, materials, instancing, multilayer output."""
import bpy,numpy as np,math,os
R='/home/user/bird-world/v2/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU'
    c.use_adaptive_sampling=True;c.adaptive_threshold=.02;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.denoising_input_passes='RGB_ALBEDO_NORMAL';c.denoising_prefilter='ACCURATE'
    c.max_bounces=8;c.diffuse_bounces=3;c.glossy_bounces=3;c.transmission_bounces=6;c.transparent_max_bounces=24;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=6
    s.render.use_persistent_data=True;c.debug_use_compact_bvh=bool(int(os.environ.get('COMPACT','0')));s.view_settings.view_transform='Raw';s.render.film_transparent=False;return s
SUN={};SKY={}
TILTSIGN=1
def sky(name='autumn_field_puresky',az=140,strength=1.,tilt=0.,sun=None):
    import json;q=json.load(open(R+'scene/skies.json'))[name];u0=q['u'];SUN.update(az=az,el=q['el']-tilt);SKY.update(name=name,u=u0,k=strength)
    w=bpy.data.worlds.new('sky');bpy.context.scene.world=w;w.use_nodes=True;n=w.node_tree.nodes;l=w.node_tree.links
    bg=n.get('Background') or n.new('ShaderNodeBackground');out=n.get('World Output') or n.new('ShaderNodeOutputWorld');l.new(bg.outputs[0],out.inputs[0])
    e=n.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(R+f'ph/hdri/{name}_8k.exr' if os.environ.get('SKY8') and os.path.exists(R+f'ph/hdri/{name}_8k.exr') else next(q for q in(R+f'ph/hdri/{name}_8k.hdr',R+f'ph/hdri/{name}.hdr')[bool(int(os.environ.get('BYTECOL','0'))):] if os.path.exists(q)));e.interpolation='Cubic';m=n.new('ShaderNodeMapping');t=n.new('ShaderNodeTexCoord')
    m.inputs['Rotation'].default_value[2]=(.5-u0)*2*math.pi-math.radians(90-az);v=t.outputs['Generated']
    if tilt:                                                                                 # the same afternoon a quarter of an hour later: the whole sky leans over towards the sun
        rt=n.new('ShaderNodeVectorRotate');rt.rotation_type='AXIS_ANGLE';rt.inputs['Axis'].default_value=(math.cos(math.radians(az)),-math.sin(math.radians(az)),0.);rt.inputs['Angle'].default_value=math.radians(tilt)*TILTSIGN;l.new(v,rt.inputs['Vector']);v=rt.outputs[0]
    l.new(v,m.inputs[0]);l.new(m.outputs[0],e.inputs[0]);l.new(e.outputs[0],bg.inputs[0]);sun and disc(n,l,e,bg,sun);bg.inputs[1].default_value=strength;kb=float(os.environ.get('SKYB','1'))
    if kb!=1.:                                                                              # what the lens sees of the sky is as photographed; what the sky gives to the shade is as strong as it is on a clear winter day
        lp=n.new('ShaderNodeLightPath');mr=n.new('ShaderNodeMapRange');l.new(lp.outputs['Is Camera Ray'],mr.inputs[0]);mr.inputs[3].default_value=strength*kb;mr.inputs[4].default_value=strength;l.new(mr.outputs[0],bg.inputs[1])
    w.cycles.sampling_method='MANUAL';w.cycles.sample_map_resolution=4096;return w
def disc(n,l,e,bg,sun):
    """the disc of the photographed sun was clipped: give it back the strength it has on a clear day, colour (r,g,b); the lens itself sees the disc as photographed"""
    w=n.new('ShaderNodeRGBToBW');k=n.new('ShaderNodeMath');k.operation='GREATER_THAN';k.inputs[1].default_value=150.;x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';l.new(e.outputs[0],w.inputs[0]);l.new(w.outputs[0],k.inputs[0]);lp=n.new('ShaderNodeLightPath');nc=n.new('ShaderNodeMath');nc.operation='SUBTRACT';nc.inputs[0].default_value=1.;l.new(lp.outputs['Is Camera Ray'],nc.inputs[1]);kk=n.new('ShaderNodeMath');kk.operation='MULTIPLY';l.new(k.outputs[0],kk.inputs[0]);l.new(nc.outputs[0],kk.inputs[1]);l.new(kk.outputs[0],x.inputs[0]);l.new(e.outputs[0],x.inputs[6]);x.inputs[7].default_value=(*sun,1);x.clamp_factor=True;l.new(x.outputs[2],bg.inputs[0])
def cloudshade(clear,H=5200.,scale=1/2100.,cover=.50,deep=.16,seed=(0.,0.)):
    """what the clouds throw on the land: a sheet high above that only shadow rays meet, holes where the sun comes through; always open over `clear` = (x, y, metres)"""
    a,e=math.radians(SUN['az']),math.radians(SUN['el']);o=np.array([math.sin(a),math.cos(a)])*H/math.tan(e);g=NT('cloudshade');M=g.math;P=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Position']).outputs;x=M('SUBTRACT',P[0],float(o[0]));y=M('SUBTRACT',P[1],float(o[1]));q=g('CombineXYZ',X=M('ADD',x,seed[0]),Y=M('ADD',M('MULTIPLY',y,1.35),seed[1]),Z=0.);f=g.ramp(g.noise(q,scale,7,.55),cover,cover+.07);d=M('SQRT',M('ADD',M('POWER',M('SUBTRACT',x,clear[0]),2.),M('POWER',M('SUBTRACT',y,clear[1]),2.)));f=M('MULTIPLY',f,g.ramp(d,clear[2],clear[2]*1.7));c=g.mix(f,(1.,1.,1.),(deep,deep*1.02,deep*1.05));m=g.done(g('BsdfTransparent',Color=c));R_=16000.;ob=mesh('cloudshade',[(o[0]-R_,o[1]-R_,H),(o[0]+R_,o[1]-R_,H),(o[0]+R_,o[1]+R_,H),(o[0]-R_,o[1]+R_,H)],[(0,1,2,3)],m)
    for k in('visible_camera','visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter'): setattr(ob,k,False)
def sunlamp(power,col=(1,.80,.58),el=None):
    """direct sun for skies whose own disc was clipped when photographed"""
    if el is not None: SUN['el']=el
    l=bpy.data.lights.new('sun','SUN');l.energy=power;l.color=col;l.angle=math.radians(float(os.environ.get('SDISC','.42')));o=bpy.data.objects.new('sun',l);bpy.context.scene.collection.objects.link(o);a,e=math.radians(SUN['az']),math.radians(SUN['el']);from mathutils import Vector
    o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y')
BYTECOL=bool(int(os.environ.get('BYTECOL','0')))                                             # face colours in 4 bytes instead of 16: for scenes that would not fit in memory
def mesh(name,v,f,mat=None,uv=None,col=None,fmat=None,smooth=False):
    """v (n,3), f (m,4) quads (or (m,3) triangles); uv per corner (m,4,2); col per corner or face (m,3|4)"""
    v=np.asarray(v,'f4');f=np.asarray(f,'i4');k=f.shape[1];me=bpy.data.meshes.new(name);me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel());me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype='i4'))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    if col is not None:
        c=np.asarray(col,'f4');a=me.color_attributes.new('Col','BYTE_COLOR' if BYTECOL and c.size and c.max()<=1. else 'FLOAT_COLOR','CORNER');c=np.repeat(c[:,None],k,1) if c.ndim==2 else c;c=c if c.shape[-1]==4 else np.concatenate([c,np.ones(c.shape[:-1]+(1,),'f4')],-1);a.data.foreach_set('color',c.ravel())
    if fmat is not None: me.polygons.foreach_set('material_index',np.asarray(fmat,'i4'))
    me.polygons.foreach_set('use_smooth',np.full(len(f),smooth));me.update(calc_edges=True)
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    for m in (mat if isinstance(mat,(list,tuple)) else [mat] if mat else []): me.materials.append(m)
    return o
class NT:
    """tiny node-graph writer: g=NT(mat); x=g('TexNoise',Scale=3,Vector=v)"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.t=s.m.node_tree;s.t.nodes.clear();s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def __call__(s,kind,_o=None,_set={},**k):
        n=s.t.nodes.new('ShaderNode'+kind)
        for a,b in _set.items(): setattr(n,a,b)
        for a,b in k.items():
            a=a.replace('_',' ');q=n.inputs[int(a[1:])] if a[0]=='i' and a[1:].isdigit() else n.inputs[a];s.put(q,b)
        return n if _o is None else n.outputs[_o]
    def put(s,q,b):
        if isinstance(b,bpy.types.NodeSocket): s.t.links.new(b,q)
        elif isinstance(b,bpy.types.Node): s.t.links.new(b.outputs[0],q)
        else: q.default_value=(tuple(b)+(1,) if hasattr(b,'__len__') and len(b)==3 and q.type=='RGBA' else b)
    def math(s,op,a,b=0.,c=None,clamp=False):
        n=s('Math',_set={'operation':op,'use_clamp':clamp});s.put(n.inputs[0],a);s.put(n.inputs[1],b)
        if c is not None: s.put(n.inputs[2],c)
        return n.outputs[0]
    def ramp(s,x,a,b,c=0.,d=1.): n=s('MapRange',_set={'interpolation_type':'SMOOTHSTEP'},Value=x);[s.put(n.inputs[i],q) for i,q in zip((1,2,3,4),(a,b,c,d))];return n.outputs[0]
    def mix(s,t,a,b,mode='MIX'):
        n=s('Mix',_set={'data_type':'RGBA','blend_type':mode});s.put(n.inputs[0],t);s.put(n.inputs[6],a);s.put(n.inputs[7],b);return n.outputs[2]
    def noise(s,v,scale,detail=4,rough=.55,dist=0.): return s('TexNoise',Vector=v,Scale=scale,Detail=detail,Roughness=rough,Distortion=dist).outputs[0]
    def scale(s,v,k): return s('Mapping',_o=0,Vector=v,Scale=k if hasattr(k,'__len__') else (k,)*3)
    def bump(s,h,dist=1.,strength=1.,n=None):
        q=s('Bump',Height=h,Distance=dist,Strength=strength)
        if n is not None: s.put(q.inputs['Normal'],n)
        return q.outputs[0]
    def done(s,sh): s.put(s.out.inputs[0],sh);return s.m
def instances(proto,pos,yaw,scale,name,tilt=0.,rng=np.random.default_rng(1)):
    """legacy face instancing: one tiny quad per copy carries place, turn and size - light on memory, no node tree needed"""
    n=len(pos);
    if n==0: return
    pos=np.asarray(pos,'f4');c,s=np.cos(yaw),np.sin(yaw);z=np.zeros(n);X=np.stack([c,s,rng.normal(0,1,n)*tilt],1);Y=np.stack([-s,c,rng.normal(0,1,n)*tilt],1);h=.5*np.asarray(scale)[:,None]
    v=np.stack([pos-X*h-Y*h,pos+X*h-Y*h,pos+X*h+Y*h,pos-X*h+Y*h],1).reshape(-1,3);f=np.arange(4*n).reshape(-1,4);o=mesh(name,v,f)
    o.instance_type='FACES';o.use_instance_faces_scale=True;o.instance_faces_scale=1.;o.show_instancer_for_render=False;o.show_instancer_for_viewport=False
    if proto.parent is not None and proto.parent.instance_type=='FACES': proto=proto.copy();bpy.context.scene.collection.objects.link(proto)
    proto.parent=o;proto.location=(0,0,0);proto.matrix_parent_inverse.identity();proto['proto']=1;return o
def orphans():
    """a pattern whose copies have all been cleared away must not stay behind by itself: it would stand at the origin, in the middle of the square before the gate"""
    k=[o for o in bpy.data.objects if o.get('proto') and o.parent is None]
    for o in k: print('frame orphan gone',o.name,flush=True);bpy.data.objects.remove(o)
    for o in bpy.data.objects:                                                               # a scooter under a grey sheet, first in its row by the gate: from the air it looked like nothing anyone could name
        if o.type=='MESH' and o.data.name.startswith('sccover0'): o.hide_render=True;print('frame put away',o.name,flush=True)
_C={}
def ph_model(name):
    """one mesh in memory per scan, however many groves use it"""
    if name not in _C: _C[name]=[o.data for o in ph_load(name)];[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.data in _C[name]]
    r=[]
    for d in _C[name]: o=bpy.data.objects.new(d.name,d);bpy.context.scene.collection.objects.link(o);r.append(o)
    return r
CENTRE=[True]
def ph_load(name):
    """load a Poly Haven scan, join it into one object standing at the origin; returns list of variants"""
    old=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=R+f'ph/model/{name}/{name}.gltf');new=[o for o in bpy.data.objects if o not in old];ms=[o for o in new if o.type=='MESH']
    for o in ms:
        mw=o.matrix_world.copy();o.parent=None
        if CENTRE[0] and name in('grass_medium_01','searsia_lucida'): mw.translation=(0,0,0)      # the variants are laid out in a row in the file: planted as they are, every tuft stood a metre or two beside its place
        o.data.transform(mw);o.matrix_world.identity();o.data.name=o.name
    for o in new:
        if o.type!='MESH': bpy.data.objects.remove(o)
    return ms
def camera(loc,look,lens=28,roll=0.,name='cam'):
    c=bpy.data.cameras.new(name);c.lens=lens;c.sensor_width=36;c.clip_end=1e5;c.clip_start=.02;o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);aim(o,loc,look,roll);bpy.context.scene.camera=o;return o
def aim(o,loc,look,roll=0.):
    from mathutils import Vector,Matrix
    d=(Vector(look)-Vector(loc)).normalized();q=d.to_track_quat('-Z','Y');o.location=loc;o.rotation_mode='QUATERNION';o.rotation_quaternion=q@Matrix.Rotation(roll,3,'Z').to_quaternion()
def output(path,w=1280,h=720,spp=48):
    s=bpy.context.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=spp;v=s.view_layers[0];v.use_pass_position=True;v.use_pass_z=True
    try: s.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    s.render.image_settings.file_format='OPEN_EXR_MULTILAYER';s.render.image_settings.color_depth='32';s.render.image_settings.exr_codec='ZIP';s.render.filepath=path

FO=[0]                                                                                       # frames between the clock of a shot and the clock its scene was written for
def morph(o,va,vb,f):
    """a mesh that really moves while the shutter is open: va half a frame before f, vb half a frame after; Cycles blurs between them"""
    me=o.data;f=f+FO[0]
    if me.shape_keys is None:
        o.shape_key_add(name='a',from_mix=False);k=o.shape_key_add(name='b',from_mix=False);k.slider_min,k.slider_max=-1.,2.
    K=me.shape_keys;b=K.key_blocks;b[0].data.foreach_set('co',np.asarray(va,'f4').ravel());b[1].data.foreach_set('co',np.asarray(vb,'f4').ravel())
    fc=None
    try: fc=K.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0]              # one action per mesh for the whole shot
    except Exception: pass
    if fc is None:
        for q,v in((f-.5,0.),(f+.5,1.)): b[1].value=v;b[1].keyframe_insert('value',frame=q)
        fc=K.animation_data.action.layers[0].strips[0].channelbags[0].fcurves[0]
    for p,(q,v) in zip(fc.keyframe_points,((f-.5,0.),(f+.5,1.))): p.co=(q,v);p.handle_left=(q-.1,v);p.handle_right=(q+.1,v);p.interpolation='LINEAR'
    fc.update()
    me.update()
def slim(most=1024):
    """before a scene that only just fits is handed to the renderer: scans at the size the picture can show, and the survey arrays that built the land let go"""
    import cv2,hashlib,sys,gc,ctypes
    if not BYTECOL: return
    d=R+'ph/slim/';os.makedirs(d,exist_ok=True);n=0
    for i in list(bpy.data.images):
        if i.is_float or max(i.size)<=most or i.name.split('.')[0] in('albedo8','ndvi8','signs','gate') or i.filepath.endswith('.hdr'): continue
        b=bytes(i.packed_file.data) if i.packed_file else (open(bpy.path.abspath(i.filepath),'rb').read() if i.filepath and os.path.exists(bpy.path.abspath(i.filepath)) else None)
        if not b: continue
        p=d+hashlib.sha1(b).hexdigest()[:16]+'.png'
        if not os.path.exists(p):
            a=cv2.imdecode(np.frombuffer(b,'u1'),cv2.IMREAD_UNCHANGED)
            if a is None: continue
            k=most/max(a.shape[:2]);cv2.imwrite(p,cv2.resize(a,(round(a.shape[1]*k),round(a.shape[0]*k)),interpolation=cv2.INTER_AREA))
        cs=i.colorspace_settings.name;al=i.alpha_mode
        if i.packed_file: i.unpack(method='REMOVE')
        i.source='FILE';i.filepath=p;i.reload();i.colorspace_settings.name=cs;i.alpha_mode=al;n+=1
    f=0
    for m in list(sys.modules.values()):
        if not str(getattr(m,'__file__','')).startswith(R): continue
        for k,v in list(vars(m).items()):
            if isinstance(v,np.ndarray) and v.nbytes>2e7: print('  lets go',m.__name__,k,v.nbytes//10**6,'MB');f+=v.nbytes;setattr(m,k,v[:1].copy())
    bpy.ops.outliner.orphans_purge(do_recursive=True);gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0);print('slim: scans made smaller',n,'arrays let go',f//10**6,'MB')

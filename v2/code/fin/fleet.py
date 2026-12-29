"""fleet.py - what drives through Dali on a winter afternoon: normalised models (front to +x, wheels on the road), light enough to scatter, each with paint of its own"""
from lib import *
from basin import oglb
import zlib
# key: uid, length (m), half turn needed, name of the paint material, share in traffic, colours it comes in
FLEET=dict(
 model3=('5ef9b845aaf44203b6d04e2c677e444f',4.7,180,('primary',),.12,('white','grey','red','blue')),
 eclass=('119c5e10733142b197aa53b86f6aeb04',4.9,180,('mat_body',),.12,('black','silver','white')),
 mazda=('87208c2766804afea1466d9253d8a2f3',4.6,0,('Clearcoat',),.12,('red','white','grey','silver')),
 logan=('e4f9463f6e004b90bb977d12f6375b9c',4.3,0,('Kuzov',),.10,('silver','white','gold','blue')),
 a45=('9482f251f9c34a6e91d7777db5934cfc',4.3,180,None,.05,(None,)),
 duster=('30bc2e09de66426bb67be72c95fa2476',4.3,0,('varnish',),.10,('white','brown','grey','red')),
 q7=('65917c52e0b24f1289126128600ed7aa',4.9,0,('varnish',),.12,('black','white','grey')),
 tucson=('7674a3bd168a451daf73fc0a33d39589',4.45,0,('varnish',),.12,('white','silver','blue','brown')),
 van=('5c0007c0c6ed4d298b8c80646efa09d2',3.7,'pca',('S_Boya',),.07,('white','silver')),
 ducato=('8a651ad182414bb0a8b6c6d8d5bd7c01',5.4,0,('varnish',),.03,('white',)),
 truck=('663a0953c038434a918cb85725c88ffa',5.4,0,('bodycolor',),.03,('white','blue')),
 truck2=('3be03b6a43aa41898c9ca806b8787052',5.6,180,('BODY',),.02,('white',)),
 bus=('14fe03d792914d51b6c6250b393c44fd',9.6,0,None,.0,(None,)))                # the only bus there is carries the lettering of another continent: it stays in the depot
PAINT=dict(white=(.62,.62,.60),silver=(.34,.35,.36),grey=(.12,.125,.13),black=(.012,.012,.014),blue=(.022,.055,.13),red=(.105,.0065,.0060),brown=(.085,.055,.035),gold=(.30,.25,.17),green=(.03,.07,.05))
def paint(o,mat,col,seed=0):
    """the same model in another colour, with a clear coat and road dust along the sills"""
    d=o.data.copy();n=bpy.data.objects.new(o.name+'p',d);bpy.context.scene.collection.objects.link(n)
    for i,m in enumerate(d.materials):
        if m is None or mat is None or not any(q in m.name for q in mat): continue
        m=m.copy();d.materials[i]=m;g=NT.__new__(NT);g.t=m.node_tree;b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');inp=b.inputs['Base Color'];src=inp.links[0].from_socket if inp.links else None;P=g('TexCoord').outputs['Object'];z=g('SeparateXYZ',Vector=P).outputs[2]
        if src is not None: lum=g('RGBToBW',Color=src).outputs[0];c=g.mix(g.ramp(lum,.01,.07),src,PAINT[col])
        else: c=g.mix(0.,PAINT[col],PAINT[col])
        du=g.math('MULTIPLY',g.ramp(z,.72,.16,0,.72),g.ramp(g.noise(P,2.2,5,.6),.30,.62));du=g.math('MAXIMUM',du,g.ramp(g.noise(P,3.1,6,.7),.40,.74,.015,.11));c=g.mix(du,c,(.17,.145,.11));inp.default_value=(*PAINT[col],1);g.put(inp,c);b.inputs['Metallic'].default_value=0. if col in('white','black') else .55 if col=='red' else .80;b.inputs['Coat IOR'].default_value=1.62;[b.inputs[k].links and g.t.links.remove(b.inputs[k].links[0]) for k in('Metallic','Roughness')];b.inputs['Roughness'].default_value=.27;b.inputs['Coat Weight'].default_value=1.;b.inputs['Coat Roughness'].default_value=.025
    return n
def lighten(o,most):
    n=len(o.data.polygons)
    if n<=most: return
    for m in [m for m in o.data.materials if m]: pass
    m=o.modifiers.new('d','DECIMATE');m.ratio=most/n;dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me
def model(key,most=22000):
    most=70000 if key=='model3' else 40000 if key=='eclass' else most
    """one clean object for a key of FLEET"""
    u,l,half,mat,*_=FLEET[key];o=oglb(u,l=l,name='fl_'+key);v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2;v[:,2]-=np.percentile(v[:,2],.05)
    if half=='pca':                                                                          # this one came parked askew on a slab of its own
        import bmesh;bm=bmesh.new();bm.from_mesh(o.data);z=[i for i,m in enumerate(o.data.materials) if m and 'Zemin' in m.name];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in z],context='FACES');bmesh.ops.delete(bm,geom=[q for q in bm.verts if not q.link_faces],context='VERTS');bm.to_mesh(o.data);bm.free();v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);p=v[:,:2]-v[:,:2].mean(0);best=min(np.arange(0,180,.5),key=lambda a:(lambda q:np.ptp(np.percentile(q,[.5,99.5])))(p@np.array([-math.sin(math.radians(a)),math.cos(math.radians(a))])))
        a=math.radians(best);d=np.array([math.cos(a),math.sin(a)]);d=d if d@np.array([-1.,-1.])>0 else -d;v[:,:2]=np.stack([p@d,p@np.array([-d[1],d[0]])],1);v[:,:2]-=(v[:,:2].min(0)+v[:,:2].max(0))/2;v*=l/np.ptp(v[:,0]);v[:,2]-=np.percentile(v[:,2],.05)
    elif half==180: v[:,:2]*=-1
    elif half: a=math.radians(half);v[:,:2]=v[:,:2]@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
    o.data.vertices.foreach_set('co',v.ravel());o.data.update();lighten(o,most)
    if key=='bus':                                                                           # the maker of this model gave it sky-blue wheels
        for m in o.data.materials:
            if m.name.split('.')[0] not in('material','material_4'): continue
            b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED')
            for k in('Base Color','Metallic','Roughness'):
                for q in list(b.inputs[k].links): m.node_tree.links.remove(q)
            b.inputs['Base Color'].default_value=(.075,.075,.078,1);b.inputs['Metallic'].default_value=0.;b.inputs['Roughness'].default_value=.6
    for m in o.data.materials:                                                                # rims grey with brake dust, not white; the maker's blank plate goes dark
        if m is None or not m.use_nodes: continue
        nm=m.name.split('.')[0];b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if b is None or not((key=='model3' and nm in('wheels','platnomor','hub_rb','hub_rf')) or (key=='mazda' and nm=='Alloy') or (key=='van' and nm=='Rims')): continue
        for k in('Base Color','Metallic','Roughness'):
            for q in list(b.inputs[k].links):
                if not(k=='Base Color' and nm=='wheels'): m.node_tree.links.remove(q)
        if nm=='wheels' and b.inputs['Base Color'].is_linked:
            src=b.inputs['Base Color'].links[0].from_socket;x=m.node_tree.nodes.new('ShaderNodeHueSaturation');x.inputs['Value'].default_value=.30;x.inputs['Saturation'].default_value=.4;m.node_tree.links.new(src,x.inputs['Color']);m.node_tree.links.new(x.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.42;b.inputs['Metallic'].default_value=.3
        else: b.inputs['Base Color'].default_value=(.015,.015,.016,1) if nm=='platnomor' else (.20,.20,.205,1);b.inputs['Metallic'].default_value=.0 if nm=='platnomor' else .5;b.inputs['Roughness'].default_value=.45
    METAL={'metal':((.27,.27,.275),.65,.40),'chrome':((.50,.50,.51),1.,.16),'Chrome':((.50,.50,.51),1.,.16),'metal_dark':((.10,.10,.10),.5,.5),'brakes':((.09,.085,.08),.4,.6),'mirror_left':((.4,.4,.41),1.,.06),'mirror_right':((.4,.4,.41),1.,.06),'rearlights_white':((.35,.35,.35),.3,.12),'Rims_Gray':((.16,.16,.16),.5,.45),'front_lamps':((.30,.30,.31),.6,.10)}
    for m in o.data.materials:                                                                # bright parts came as white plastic: wheels, trim and lamps get their metal back
        q=METAL.get(m.name.split('.')[0]) if m and m.use_nodes else None;b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None) if q else None
        if b is None: continue
        for k,v in(('Base Color',(*q[0],1)),('Metallic',q[1]),('Roughness',q[2])):
            for l_ in list(b.inputs[k].links): m.node_tree.links.remove(l_)
            b.inputs[k].default_value=v
    for m in o.data.materials:                                                                # windows: dark, and they answer the sky
        if m is None or not m.use_nodes: continue
        b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if b is not None and (re.search('glass|window|vitre|glas\\b',m.name,re.I) or b.inputs['Alpha'].default_value<.6 or b.inputs['Transmission Weight'].default_value>.4):
            t=m.node_tree
            for k in('Base Color','Alpha','Transmission Weight','Roughness','Metallic'):
                for q in list(b.inputs[k].links): t.links.remove(q)
            b.inputs['Base Color'].default_value=(.012,.014,.016,1);b.inputs['Alpha'].default_value=1.;b.inputs['Transmission Weight'].default_value=0.;b.inputs['Metallic'].default_value=0.
            g=NT.__new__(NT);g.t=t;w=g.ramp(g.noise(g('TexCoord').outputs['Object'],2.6,6,.72),.36,.68);g.put(b.inputs['Base Color'],g.mix(w,(.014,.015,.017),(.050,.046,.039)));g.put(b.inputs['Roughness'],g.ramp(w,0.,1.,.05,.20))      # nobody has washed these windows since the last rain
    panes(o);return o
import re
_P={}
def pane(name,tint,back=.0):
    """a sheet of glass as the eye meets it: some of the street in it, more toward its edge, the rest seen through it"""
    g=NT(name);fr=g('Fresnel',IOR=1.52).outputs[0];P=g('TexCoord').outputs['Object'];gl=g('BsdfGlossy',Color=(.95,.96,.96),Roughness=g.ramp(g.noise(P,2.6,6,.72),.40,.72,.006,.07));tr=g('BsdfTransparent',Color=tint);di=g('BsdfDiffuse',Color=(.21,.185,.15));a=g('MixShader');g.put(a.inputs[0],g.ramp(g.noise(P,1.9,6,.7),.42,.80,.01,.09));g.put(a.inputs[1],tr);g.put(a.inputs[2],di);m=g('MixShader');g.put(m.inputs[0],g.math('ADD',fr,.035));g.put(m.inputs[1],a);g.put(m.inputs[2],gl);return g.done(m)
def panes(o):
    """lamps lie behind clear covers; and where the maker of a model built seats and a dashboard, one sees them through the windows"""
    d=o.data;v=np.empty(len(d.vertices)*3,'f4');d.vertices.foreach_get('co',v);v=v.reshape(-1,3);H=v[:,2].max();L=np.ptp(v[:,0]);mi=np.empty(len(d.polygons),'i4');d.polygons.foreach_get('material_index',mi);c=np.empty(len(d.polygons)*3,'f4');d.polygons.foreach_get('center',c);c=c.reshape(-1,3);nm=[m.name.lower() if m else '' for m in d.materials]
    gl=[i for i,q in enumerate(nm) if re.search('glass|window|vitre|glas\\b',q)];ins=any(re.search('leather|salon|interior|inside|sits|seat',q) for q in nm)
    if not gl: return
    low=np.isin(mi,gl)&(c[:,2]<.70*H)&(np.abs(c[:,0])>.33*L);hi=np.isin(mi,gl)&~low
    if low.any(): d.materials.append(bpy.data.materials.get('lamp_cover') or pane('lamp_cover',(.90,.90,.90)));mi[low]=len(d.materials)-1
    if ins and hi.any(): d.materials.append(bpy.data.materials.get('car_pane') or pane('car_pane',(.46,.50,.48)));mi[hi]=len(d.materials)-1
    d.polygons.foreach_set('material_index',mi)
    for m in d.materials:                                                                     # red lenses: deep red plastic, not a red mirror
        if m and re.match(r'chrome_red|brakelights?_red|tail|rearlight(?!s_white)',m.name.lower()):
            b=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
            if b is None: continue
            for k,q in(('Base Color',(.34,.010,.008,1)),('Metallic',0.),('Roughness',.22),('Coat Weight',1.),('Coat Roughness',.02)):
                for l_ in list(b.inputs[k].links): m.node_tree.links.remove(l_)
                b.inputs[k].default_value=q
def variants(seed=4,keys=None):
    """[(object, weight)]: every model in the colours one meets it in; the prototypes stand far under the ground"""
    if 'v' in _P: return _P['v']
    r=np.random.default_rng(seed);V=[]
    for k in (keys or FLEET):
        o=model(k);u,l,h,mat,w,cols=FLEET[k]
        for c in cols: q=paint(o,mat,c) if c else o.copy();c or bpy.context.scene.collection.objects.link(q);q.name=f'veh_{k}_{c}';q.location=(0,0,-900);q.hide_render=False;V.append((q,w/len(cols),l))
        bpy.data.objects.remove(o)
    _P['v']=V;return V
def draw(r,last=()):
    """one vehicle for the next gap in the traffic: not a twin of the ones just before it"""
    V=variants();w=np.array([q[1]*(0. if any(q[0].name.split('_')[1]==x for x in last) else 1.) for q in V]);return V[int(r.choice(len(V),p=w/w.sum()))]

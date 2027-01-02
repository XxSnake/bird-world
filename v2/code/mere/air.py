"""air.py - aerial haze inside every material (camera and mirror rays), so edges, blur and reflections all carry the right amount of air"""
from lib import *
def horizon(name='autumn_field_puresky',u0=.601,el=(1.0,4.)):
    """sky colour just above the horizon as a function of the angle from the sun - the haze must meet it seamlessly"""
    import cv2
    i=cv2.imread(R+f'ph/hdri/{name}.hdr',cv2.IMREAD_UNCHANGED)[...,::-1];h,w=i.shape[:2];r=i[int(h*(.5-el[1]/180)):int(h*(.5-el[0]/180))].mean(0);r=cv2.blur(r[None],(w//24,1))[0];d=lambda a:r[int((u0+a/360)%1*w)%w]
    return [np.mean([d(a),d(-a)],0) for a in(0,25,60,110,180)]
def group(vis,H,z0,sun,hz,gain,patch=0.,glow=0.,bank=None,val=0.,mist=None,belt=None,lay=None):
    t=bpy.data.node_groups.new('air','ShaderNodeTree');t.interface.new_socket('Shader',in_out='INPUT',socket_type='NodeSocketShader');t.interface.new_socket('Shader',in_out='OUTPUT',socket_type='NodeSocketShader')
    g=NT.__new__(NT);g.t=t;I=t.nodes.new('NodeGroupInput');O=t.nodes.new('NodeGroupOutput');lp=g('LightPath');geo=g('NewGeometry');L=lp.outputs['Ray Length'];z=g('SeparateXYZ',Vector=geo.outputs['Position']).outputs[2];iz=g('SeparateXYZ',Vector=geo.outputs['Incoming']).outputs[2]
    zo=g.math('ADD',z,g.math('MULTIPLY',iz,L));zm=g.math('MULTIPLY',g.math('ADD',z,zo),.5);e=lambda q:g.math('EXPONENT',g.math('MULTIPLY',g.math('SUBTRACT',q,z0),-1/H))
    rho=g.math('MULTIPLY',g.math('ADD',g.math('ADD',e(z),e(zo)),g.math('MULTIPLY',e(zm),4.)),1/6);tau=g.math('MULTIPLY',g.math('MULTIPLY',L,rho),3./vis)
    if patch: pn=g.noise(geo.outputs['Position'],1/520.,5,.62);low=g.ramp(z,20.,110.,1.,0.);tau=g.math('MULTIPLY',tau,g.math('ADD',1.,g.math('MULTIPLY',low,g.ramp(pn,.30,.72,-patch,patch*1.2))))
    if val: tau=g.math('MULTIPLY',tau,g.math('ADD',1.,g.math('MULTIPLY',g('Attribute',_set={'attribute_name':'hol'}).outputs['Fac'],val)))          # smoke and damp collect in the valleys, spurs stand out of them (terrain carries 'hol')
    if mist:                                                                                 # a thin layer lying on water: (height, visibility in it); exact integral, for it is far thinner than the ray is long
        mh,mv=mist;u=g.math('DIVIDE',g.math('SUBTRACT',z,zo),mh);u=g.math('ADD',u,g.math('MULTIPLY',g.math('LESS_THAN',g.math('ABSOLUTE',u),.004),.008));lym=g.math('DIVIDE',g.math('SUBTRACT',1.,g.math('EXPONENT',g.math('MULTIPLY',g.math('MINIMUM',g.math('MAXIMUM',u,-20.),60.),-1.))),u);k0=g.math('EXPONENT',g.math('MULTIPLY',g.math('MAXIMUM',g.math('SUBTRACT',zo,z0),0.),-1/mh));tau=g.math('ADD',tau,g.math('MULTIPLY',g.math('MULTIPLY',L,g.math("MULTIPLY",lym,k0)),3./mv))
    if lay:                                                                                  # smoke and breath of the night, a few metres deep in lanes and yards; it lies on sloping ground z = a x + b y + c: (a, b, c, depth, visibility in it, how patchy)
        a_,b_,c_,mh,mv,pt=lay;M=g.math;P=geo.outputs['Position'];pl=lambda q:M('ADD',g('VectorMath',_set={'operation':'DOT_PRODUCT'},i0=q,i1=(a_,b_,0.)).outputs['Value'],c_);eye=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=P,i1=g('VectorMath',_o=0,_set={'operation':'MULTIPLY'},i0=geo.outputs['Incoming'],i1=g('CombineXYZ',X=L,Y=L,Z=L).outputs[0]))
        h0=M('MAXIMUM',M('SUBTRACT',zo,pl(eye)),0.);h1=M('MAXIMUM',M('SUBTRACT',z,pl(P)),0.);u=M('DIVIDE',M('SUBTRACT',h1,h0),mh);u=M('ADD',u,M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',u),.004),.008));ly=M('DIVIDE',M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',M('MINIMUM',M('MAXIMUM',u,-20.),60.),-1.))),u);pn=g.ramp(g.noise(g.scale(P,(1/38.,1/38.,1/9.)),1.,5,.58,.6),.36,.66,1.-pt,1.+pt)
        tl=M('MULTIPLY',M('MULTIPLY',M('MULTIPLY',L,M('MULTIPLY',ly,M('EXPONENT',M('DIVIDE',h0,-mh)))),3./mv),M('MULTIPLY',pn,g.ramp(L,260.,900.,1.,0.)));tau=M('ADD',tau,M('MINIMUM',tl,1.5))
    if bank:                                                                                 # fog lies in banks kilometres long and thins out over one place (x,y,radius,share left)
        bx,by,br,bk=bank;P_=g('SeparateXYZ',Vector=geo.outputs['Position']).outputs;M=g.math;u=M('DIVIDE',M('SUBTRACT',P_[0],bx),br);v=M('DIVIDE',M('SUBTRACT',P_[1],by),br*1.6);wob=g.noise(geo.outputs['Position'],1/900.,5,.6);d2=M('ADD',M('ADD',M('MULTIPLY',u,u),M('MULTIPLY',v,v)),M('MULTIPLY',M('SUBTRACT',wob,.5),2.2));hole=g.ramp(d2,.10,1.5,bk,1.);big=g.ramp(g.noise(g.scale(geo.outputs['Position'],(1.,.45,1.)),1/3100.,4,.55),.34,.66,.35,1.75);tau=M('MULTIPLY',tau,M('MULTIPLY',hole,big))
    tr=g.math('SUBTRACT',1.,g.math('EXPONENT',g.math('MULTIPLY',tau,-1.)))
    see=g.math('MINIMUM',g.math('ADD',lp.outputs['Is Camera Ray'],lp.outputs['Is Glossy Ray']),1.);f=g.math('MULTIPLY',tr,see)
    az,el=math.radians(sun[0]),math.radians(sun[1]);sv=(-math.sin(az),-math.cos(az),0.);iv=g('VectorMath',_o=0,_set={'operation':'NORMALIZE'},i0=g('VectorMath',_o=0,_set={'operation':'MULTIPLY'},i0=geo.outputs['Incoming'],i1=(1,1,0)));mu=g('VectorMath',_set={'operation':'DOT_PRODUCT'},i0=iv,i1=sv).outputs['Value']
    r=t.nodes.new('ShaderNodeValToRGB');cr=r.color_ramp;ps=[(.5+.5*math.cos(math.radians(a)),c) for a,c in zip((0,25,60,110,180),hz)];ps.sort(key=lambda q:q[0]);cr.elements[0].position=ps[0][0];cr.elements[-1].position=ps[-1][0];cr.elements[0].color=(*[float(q) for q in ps[0][1]],1);cr.elements[-1].color=(*[float(q) for q in ps[-1][1]],1)
    for p,c in ps[1:-1]: q=cr.elements.new(p);q.color=(*[float(x) for x in c],1)
    t.links.new(g.math('ADD',g.math('MULTIPLY',mu,.5),.5),r.inputs[0]);thin=g.math('SUBTRACT',1.,g.math('EXPONENT',g.math('MULTIPLY',tau,-.8)));col=g.mix(thin,(.30,.47,.80),(1,1,1));fw=gain
    if glow: d3=g('VectorMath',_set={'operation':'DOT_PRODUCT'},i0=geo.outputs['Incoming'],i1=(-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),-math.sin(el))).outputs['Value'];fw=g.math('MULTIPLY',gain,g.math('ADD',1.,g.math('MULTIPLY',g.math('POWER',g.math('MAXIMUM',d3,0.),14.),glow)))      # droplets throw most of the light forward: air brightens toward the sun
    em=g('Emission',Color=g.mix(1.,r.outputs[0],col,'MULTIPLY'),Strength=fw)
    src=I.outputs[0]
    if belt:                                                                                 # the 'jade belt': one long thin cloud that hangs at half height along the wall of Cangshan (height, half thickness, density, brightness, drift m/s)
        bh,bw,bd,bb,bv=belt;M=g.math;mv=g('Mapping',Vector=geo.outputs['Position'])
        for f_ in(-48,900): mv.inputs['Location'].default_value=(0,-bv*f_/24.,0);mv.inputs['Location'].keyframe_insert('default_value',frame=f_)
        for fc in t.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        q=mv.outputs[0];slow=g.noise(g.scale(q,(1/2600.,1/2600.,1/900.)),1.,3,.5);tear=g.noise(g.scale(q,(1/420.,1/420.,1/150.)),1.,8,.62,.8);wisp=g.noise(g.scale(q,(1/120.,1/120.,1/38.)),1.,6,.6,1.2);fat=g.noise(g.scale(q,(1/1500.,1/1500.,1/1500.)),1.,2,.5);bw_=M('MULTIPLY',bw,g.ramp(fat,.32,.66,.25,2.1))
        c0=M('ADD',bh,M('MULTIPLY',M('SUBTRACT',slow,.5),bw*5.));u=M('DIVIDE',M('SUBTRACT',M('ADD',z,M('MULTIPLY',M('SUBTRACT',tear,.5),bw*2.6)),c0),bw_);up=M('EXPONENT',M('MULTIPLY',M('MULTIPLY',u,u),-1.));dn=M('EXPONENT',M('MULTIPLY',M('MULTIPLY',u,u),-3.2));body=M('ADD',M('MULTIPLY',up,M('GREATER_THAN',u,0.)),M('MULTIPLY',dn,M('LESS_THAN',u,0.0001)))
        den=M('MULTIPLY',M('MULTIPLY',body,g.ramp(M('ADD',M('MULTIPLY',tear,.65),M('MULTIPLY',wisp,.35)),.40,.66)),g.ramp(slow,.40,.56,.0,1.));tb=M('SUBTRACT',1.,M('EXPONENT',M('MULTIPLY',den,-bd)));eb=g('Emission',Color=g.mix(g.ramp(den,.1,.9),(.80,.88,1.),(1.,.97,.92)),Strength=bb);mb=g('MixShader');t.links.new(M('MULTIPLY',M('MULTIPLY',tb,see),M('GREATER_THAN',L,900.)),mb.inputs[0]);t.links.new(src,mb.inputs[1]);t.links.new(eb.outputs[0],mb.inputs[2]);src=mb.outputs[0]
    m=g('MixShader');t.links.new(f,m.inputs[0]);t.links.new(src,m.inputs[1]);t.links.new(em.outputs[0],m.inputs[2]);t.links.new(m.outputs[0],O.inputs[0]);return t
def apply(vis=30000.,H=1100.,z0=-65.,gain=.8,patch=0.,glow=0.,bank=None,val=0.,mist=None,belt=None,skip=(),lay=None):
    G=group(vis,H,z0,(SUN['az'],SUN['el']),horizon(SKY['name'],SKY['u']),gain*SKY['k'],patch,glow,bank,val,mist,belt,lay)
    for m in bpy.data.materials:
        if m.name in skip or not m.use_nodes or 'air' in [n.name for n in m.node_tree.nodes]: continue
        for o in [n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL']:
            l=o.inputs[0].links
            if not l: continue
            s=l[0].from_socket;n=m.node_tree.nodes.new('ShaderNodeGroup');n.name='air';n.node_tree=G;m.node_tree.links.new(s,n.inputs[0]);m.node_tree.links.new(n.outputs[0],o.inputs[0]);m.cycles.emission_sampling='NONE'
_P={}
def plants(names):
    """library plants, one mesh each, a fresh object for every caller"""
    need=[n for n in names if n not in _P]
    if need:
        for lib in('ginkgo','ginkgo5','plants'):
            if not any(n.startswith('gn') for n in need) and lib=='ginkgo5': continue
            with bpy.data.libraries.load(R+f'lib/{lib}.blend') as (a,b): ns=[n for n in a.objects if n in need and n not in _P];b.objects=list(ns)
            for n,o in zip(ns,b.objects): _P[n]=o.data
    r={}
    for n in dict.fromkeys(names): o=bpy.data.objects.new(n,_P[n]);bpy.context.scene.collection.objects.link(o);r[n]=o
    return r

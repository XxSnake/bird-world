"""polish.py - what two pairs of strange eyes found wrong in the street, put right for every shot that stands in it"""
from lib import *
def wires(k=.62):
    """a cable is a dull black line: no sheen at grazing sun, and thinner than it was drawn"""
    m=bpy.data.materials.get('wire')
    if m:
        for n in m.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED': n.inputs['Specular IOR Level'].default_value=.02;n.inputs['Roughness'].default_value=1.
    o=bpy.data.objects.get('wires')
    if o:
        v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,4,3);c=v.mean(1,keepdims=True);o.data.vertices.foreach_set('co',(c+(v-c)*k).ravel());o.data.update()
def company(P,EX,EN,seed=9,wide=4.6):
    """nobody strolls alone down the middle of the road: who is by himself there goes over to the pavement, or falls in beside somebody going his way"""
    r=np.random.default_rng(seed);at=lambda q,t=3.:np.asarray(q.path(q.speed*t)[0] if q.path else q.at)[:2];A=np.array([at(q) for q in P]) if P else np.zeros((0,2));n_=0
    for i,q in enumerate(P):
        m=float(A[i]@EN)
        if not q.path or abs(m)>wide: continue
        d=np.linalg.norm(A-A[i],axis=1);d[i]=99
        if d.min()<1.7: continue
        m2=(1 if m>0 else -1)*r.uniform(5.3,6.9);sh=EN*(m2-m);p0=q.path;q.path=(lambda p0,sh:lambda s:(np.asarray(p0(s)[0])+np.r_[sh,np.zeros(len(p0(s)[0])-2)],p0(s)[1]))(p0,sh);A[i]+=sh;n_+=1
    print('sent to the pavement',n_,'of',len(P))
def boles(seed=3):
    """the foot of a street tree: until now one straight cone from the ground to the first fork, which whitewash makes plain to see. It gets rings: roots that splay in the last hand's breadth, then a bole nearly as thick above as below, ribbed, dented, never quite straight"""
    import bmesh
    r=np.random.default_rng(seed)
    for i in range(5):
        D={o.data for o in bpy.data.objects if o.type=='MESH' and o.data.name.split('.')[0]==f'gn{i}'}
        for d in D:
            if d.get('bole'): continue
            b=bmesh.new();b.from_mesh(d);b.verts.ensure_lookup_table();lo=[e for e in b.edges if min(e.verts[0].co.z,e.verts[1].co.z)<.3 and max(e.verts[0].co.z,e.verts[1].co.z)>1.2]
            if not lo: b.free();continue
            top=np.array([max(e.verts,key=lambda v:v.co.z).co[:] for e in lo]);zt=float(np.median(top[:,2]));ct=top[:,:2].mean(0);rt=float(np.median(np.hypot(*(top[:,:2]-ct).T)));bt=np.array([min(e.verts,key=lambda v:v.co.z).co[:] for e in lo]);cb=bt[:,:2].mean(0);rb=float(np.median(np.hypot(*(bt[:,:2]-cb).T)));zb=float(bt[:,2].mean())
            q=bmesh.ops.subdivide_edges(b,edges=lo,cuts=22,use_grid_fill=True);new={v for v in q['geom_inner'] if isinstance(v,bmesh.types.BMVert)}|{e.verts[0] if e.verts[0].co.z<e.verts[1].co.z else e.verts[1] for e in lo if e.is_valid}
            A,B,C=r.uniform(0,6.28,3);k=r.uniform(.03,.07)
            for v in new:
                z=v.co.z;u=min(max((z-zb)/(zt-zb),0),1);c=cb*(1-u)+ct*u;x,y=v.co.x-c[0],v.co.y-c[1];a=math.atan2(y,x);zz=max(z,0.);R=rt*(1.16-.16*u)*(1+.055*math.sin(3*a+A+zz*.9)+.04*math.sin(5*a+B-zz*1.7)+.035*math.sin(2*a+zz*5.3+C)+.025*math.sin(7*a+zz*11+A))+(rb*1.05-rt*1.16)*math.exp(-zz/.17)*(1+.45*math.sin(4*a+C)+.30*math.sin(7*a+B));R=min(max(R,rt*.85),rb*1.5);w=math.sin(math.pi*u);c=c+k*w*np.array([math.cos(A+zz),math.sin(B+zz*.8)]);v.co.x=c[0]+R*math.cos(a);v.co.y=c[1]+R*math.sin(a)
            b.to_mesh(d);b.free();d['bole']=1;d.update();print('bole',i,len(new),'r',round(rb,2),round(rt,2),'to',round(zt,2))
def paint():
    """lime wash put on with a broom three years ago: higher here, lower there, washed thin by rain, black where the street splashes it; some trees were never done"""
    for m in {m for o in bpy.data.objects if o.type=='MESH' and o.data.name[:2]=='gn' and '_lv' not in o.data.name for m in o.data.materials if m and 'gk_bark' in m.name}:
        if m.get('limed'): continue
        m['limed']=1;g=NT.__new__(NT);g.t=m.node_tree;M=g.math;b=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');mx=b.inputs['Base Color'].links[0].from_node
        if mx.type!='MIX' or not mx.inputs[0].links or not mx.inputs[7].links: print('paint: no lime on',m.name,mx.type);continue
        f=mx.inputs[0].links[0].from_socket;lime=mx.inputs[7].links[0].from_socket;ob=g('TexCoord').outputs['Object'];z=g('SeparateXYZ',Vector=ob).outputs[2];q=g('ObjectInfo').outputs['Random'];h=lambda k:M('FRACT',M('MULTIPLY',q,k))
        some=g.ramp(h(13.7),.16,.24);worn=g.ramp(M('ADD',g.noise(g.scale(ob,(1.,1.,.35)),11.,6,.75),M('MULTIPLY',h(5.1),.16)),.44,.66,1.,.12);g.put(mx.inputs[0],M('MULTIPLY',M('MULTIPLY',f,worn),M('MULTIPLY',some,.86)))
        n=g.noise(ob,5.,5,.7);soil=g.ramp(M('ADD',z,M('MULTIPLY',n,.35)),.18,.62);g.put(mx.inputs[7],g.mix(soil,(.085,.072,.055),g.mix(1.,lime,g.mix(g.noise(g.scale(ob,(6.,6.,.6)),2.,4,.7),(.55,.54,.50),(.92,.91,.88)),'MULTIPLY')))
def onetree():
    """the layers that fill a crown belong to one tree and turn with it: colour by where the tree stands, not by which layer a leaf came from"""
    n_=0
    for m in {m for o in bpy.data.objects if o.type=='MESH' and o.data.name[:2]=='gn' and '_lv' in o.data.name for m in o.data.materials if m}:
        t=m.node_tree
        for a in [n for n in t.nodes if n.type=='OBJECT_INFO']:
            L=[l for l in t.links if l.from_node==a and l.from_socket.name=='Random']
            if not L: continue
            s=t.nodes.new('ShaderNodeVectorMath');s.operation='SNAP';s.inputs[1].default_value=(.8,.8,1e4);o_=t.nodes.new('ShaderNodeVectorMath');o_.operation='ADD';o_.inputs[1].default_value=(.13,.29,0);t.links.new(a.outputs['Location'],o_.inputs[0]);t.links.new(o_.outputs[0],s.inputs[0]);w=t.nodes.new('ShaderNodeTexWhiteNoise');w.noise_dimensions='2D';t.links.new(s.outputs[0],w.inputs['Vector'])
            for l in L: to=l.to_socket;t.links.remove(l);t.links.new(w.outputs['Value'],to);n_+=1
    print('one colour to a tree',n_)
def parties(P,EX,EN,seed=9,wide=5.2,keep=.25):
    """who walks alone in the road falls in with somebody: parties of two to four, shoulder to shoulder, with empty road between them"""
    r=np.random.default_rng(seed);at=lambda q,t=3.:np.asarray(q.path(q.speed*t)[0] if q.path else q.at)[:2];A=np.array([at(q) for q in P]) if P else np.zeros((0,2));n_=0
    solo=[i for i,q in enumerate(P) if q.path and abs(float(A[i]@EN))<wide and np.sort(np.linalg.norm(A-A[i],axis=1))[1]>1.5];solo.sort(key=lambda i:float(A[i]@EX));used=set()
    for a,i in enumerate(solo):
        if i in used or r.random()<keep: continue
        used.add(i);k=int(r.choice([1,1,2,3]));c=0
        for j in solo[a+1:]:
            if c==k: break
            if j in used or abs(float((A[j]-A[i])@EX))>34: continue
            used.add(j);c+=1;sd=(1 if c%2 else -1)*(.58 if c<3 else 1.15)+r.normal(0,.05);lg=r.normal(0,.22)
            P[j].path=(lambda p0,sd,lg:lambda s:(lambda q_:(np.asarray(q_[0])+np.r_[[math.cos(q_[1]+math.pi/2)*sd,math.sin(q_[1]+math.pi/2)*sd],np.zeros(len(q_[0])-2)],q_[1]))(p0(s+lg)))(P[i].path,sd,lg);P[j].speed=P[i].speed;n_+=1
    print('joined a party',n_,'of',len(solo),'who walked alone')
def sober(k=.34):
    """a winter crowd is dark: no coat is as white as paper"""
    n_=0
    for m in bpy.data.materials:
        if not m.node_tree or not any(n.type=='VERTEX_COLOR' and n.layer_name=='Coat' for n in m.node_tree.nodes) or m.get('sober'): continue
        m['sober']=1;g=NT.__new__(NT);g.t=m.node_tree;b=next((n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b is None or not b.inputs['Base Color'].links: continue
        s=b.inputs['Base Color'].links[0].from_socket;l=g('RGBToBW',Color=s).outputs[0];g.put(b.inputs['Base Color'],g.mix(g.ramp(l,k*.55,k*1.6),s,g.mix(1.,s,(.52,.50,.47),'MULTIPLY')));n_+=1
    print('coats toned down',n_)

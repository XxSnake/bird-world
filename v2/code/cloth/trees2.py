"""trees2.py - closed-crown trees for middle and far distance: lobed evergreen broadleaves, temple cypresses, Yunnan pines, golden ginkgos; every leaf spray is a folded card"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from lib import *
def m_spray(name,rough=.55,trans=.32):
    g=NT(name);c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];r=g('ObjectInfo').outputs['Random'];p=g('NewGeometry').outputs['Position'];M=g.math
    c=g('HueSaturation',Hue=M('ADD',.470,M('MULTIPLY',r,.055)),Saturation=M('ADD',.72,M('MULTIPLY',M('FRACT',M('MULTIPLY',r,7.7)),.42)),Value=M('ADD',.68,M('MULTIPLY',M('FRACT',M('MULTIPLY',r,3.3)),.62)),Fac=1.,Color=c).outputs[0];c=g.mix(1.,c,g.mix(g.noise(p,.8,3),(.80,.82,.80),(1.18,1.16,1.12)),'MULTIPLY')
    b=g('BsdfPrincipled',Base_Color=c,Roughness=rough);b.inputs['Specular IOR Level'].default_value=.35;t=g('BsdfTranslucent',Color=g.mix(1.,c,(1.25,1.3,.55),'MULTIPLY'));m=g('MixShader');m.inputs[0].default_value=trans;g.put(m.inputs[1],b);g.put(m.inputs[2],t);return g.done(m)
def m_bark(): g=NT('bark2');p=g('TexCoord').outputs['Object'];n=g.noise(g.scale(p,(6,6,1.2)),1.,6,.62);return g.done(g('BsdfPrincipled',Base_Color=g.mix(n,(.022,.019,.016),(.070,.059,.048)),Roughness=.95))
def cards(P,N,size,asp,r,up=.0):
    """folded leaf sprays: 2 quads hinged along the midrib, facing roughly along N"""
    n=len(P);Z=N+r.normal(0,.55,(n,3))+[0,0,up];Z/=np.linalg.norm(Z,axis=1,keepdims=True);Y=np.cross(Z,r.normal(size=(n,3)));Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=np.cross(Y,Z);s=size[:,None];w=s*asp;d=s*r.uniform(-.05,.30,(n,1));a=P-Y*s*.5;b=P+Y*s*.5-Z*d*.6;c=P-Y*s*.08;l=c-X*w*.5-Z*d;q=c+X*w*.5-Z*d;V=np.stack([a,l,b,q],1).reshape(-1,3);i=np.arange(n)[:,None]*4;F=np.concatenate([i+[0,2,1],i+[0,3,2]],1).reshape(-1,3);return V,F
def limb(a,b,r0,r1,r,n=7):
    t=np.linspace(0,1,n);P=np.array(a)*(1-t[:,None])+np.array(b)*t[:,None];L=np.linalg.norm(P[-1]-P[0]);P[1:-1]+=np.cumsum(r.normal(0,L*.012,(n-2,3)),0)*np.sin(np.pi*t[1:-1])[:,None];from close import tube;return tube(P,r0*(1-t)+r1*t,7)
def assemble(name,V,F,C,TV,TF,mats):
    nv=len(V);T=np.concatenate(TF);T=np.concatenate([T[:,[0,1,2]],T[:,[0,2,3]]]);f=np.concatenate([F,T+nv]);v=np.concatenate([V]+TV);c=np.concatenate([np.repeat(C,2,0),np.full((len(T),3),.1)]);return mesh(name,v,f,mats,col=c,fmat=np.r_[np.zeros(len(F)),np.ones(len(T))])
def broad(name,H,R,seed,n=52000,leaf=.17,base=(.050,.080,.022),lobes=22,mats=None,flat=.62):
    r=np.random.default_rng(seed);cz=H*.62;c=[];
    while len(c)<lobes:
        d=r.normal(size=3);d/=np.linalg.norm(d)
        if d[2]<-.45: continue
        p=d*np.array([R*r.uniform(.45,1.),R*r.uniform(.45,1.),H*.34*r.uniform(.5,1.15)])+[0,0,cz]
        if all(np.linalg.norm((p-q[:3])*[1,1,1.2])>R*.22 for q in c): c.append((*p,R*r.uniform(.19,.36)))
        elif r.random()<.03: c.append((*p,R*r.uniform(.14,.25)))
    c=np.array(c);w=c[:,3]**2;k=r.choice(len(c),n,p=w/w.sum());d=r.normal(size=(n,3));d[:,2]=np.abs(d[:,2])*np.where(r.random(n)<.72,1,-1);d/=np.linalg.norm(d,axis=1,keepdims=True);bump=1+.26*np.sin(d[:,0]*7+k)*np.sin(d[:,1]*8+2*k)*np.sin(d[:,2]*6+k*.7)+.17*np.sin(d[:,0]*17+3*k)*np.sin(d[:,2]*15+k);rad=c[k,3]*bump*np.where(r.random(n)<.70,r.uniform(.86,1.12,n),np.where(r.random(n)<.45,1.05+r.exponential(.13,n),r.uniform(.5,.95,n)));P=c[k,:3]+d*rad[:,None]*[1,1,flat+.18]
    ins=np.zeros(n)                                                                          # drop sprays buried inside neighbouring lobes
    for j,q in enumerate(c): ins+=(np.linalg.norm((P-q[:3])/[1,1,flat+.18],axis=1)<q[3]*.80)&(k!=j)
    m=ins==0;P,d,k=P[m],d[m],k[m];nn=len(P);V,F=cards(P,d+[0,0,.35],r.normal(leaf,leaf*.22,nn).clip(leaf*.4),.62,r);C=np.array(base)*(.62+.75*r.random((nn,1)))*r.normal(1,.10,(nn,3)).clip(.7,1.3);C=np.where(r.random((nn,1))<.05,np.array([.16,.13,.035]),C);C*=(.72+.5*np.clip((P[:,2:3]-cz+H*.25)/(H*.6),0,1));TV,TF=[],[];o=nv=len(V);z0=H*.26
    v,f=limb((0,0,-.4),(r.normal(0,.2),r.normal(0,.2),z0),.021*H,.014*H,r);TV.append(v);TF.append(f);nb=len(v)
    for q in c[np.argsort(-c[:,3])][:12]: v,f=limb((0,0,z0*r.uniform(.8,1.05)),q[:3],.009*H,.002*H,r);TV.append(v);TF.append(f+nb);nb+=len(v)
    ob=assemble(name,V,F,C,TV,TF,mats);print(name,nn);return ob
def conifer(name,H,R,seed,n=42000,leaf=.16,base=(.030,.052,.020),mats=None,kind='cypress'):
    """cypress: a dense ragged spindle of upswept sprays; pine: clouded tiers of needles on level boughs"""
    r=np.random.default_rng(seed);TV,TF=[],[];v,f=limb((0,0,-.4),(r.normal(0,.12),r.normal(0,.12),H*.96),.013*H,.002*H,r,9);TV.append(v);TF.append(f);nb=len(v)
    if kind=='cypress':
        t=r.random(n)**1.25;z=H*(.10+.90*t);a=r.random(n)*6.283;pr=np.sin(np.clip((t+.06)/1.06,0,1)**.62*np.pi)**.8*(1-t*.35);pr=np.maximum(pr,.05);fl=1+.20*np.sin(3*a+z*1.4+seed)+.15*np.sin(5*a-z*2.3)+.13*np.sin(a*2+z*4.7+seed);rr=R*pr*fl*np.where(r.random(n)<.8,r.uniform(.86,1.08,n),r.uniform(.4,.95,n));P=np.stack([rr*np.cos(a),rr*np.sin(a),z],1);N=np.stack([np.cos(a),np.sin(a),0*a+.25],1);V,F=cards(P,N,r.normal(leaf*1.25,leaf*.3,n).clip(.05),.42,r)
    else:
        P,N=[],[];nb_=58
        for i in range(nb_):
            z=H*(.34+.62*(i+r.random())/nb_);L=R*(1.05-.72*((z/H-.34)/.62))*r.uniform(.55,1.1);a=i*2.4+r.normal(0,.3);e=np.array([L*math.cos(a),L*math.sin(a),z+L*r.uniform(-.02,.22)]);v,f=limb((0,0,z),e,.007*H,.002*H,r,6);TV.append(v);TF.append(f+nb);nb+=len(v)
            for u in(.45,.66,.84,1.): m=int(n/nb_/4);q=np.array([0,0,z])*(1-u)+e*u;d=r.normal(size=(m,3));d/=np.linalg.norm(d,axis=1,keepdims=True);P.append(q+d*np.array([1,1,.62])*L*.27*r.uniform(.45,1.1,(m,1))+r.normal(0,.12,3)*[1,1,.4]);N.append(d+[0,0,.5])
        P,N=np.concatenate(P),np.concatenate(N);n=len(P);V,F=cards(P,N,r.normal(leaf*1.3,leaf*.3,n).clip(.05),.20,r)
    C=np.array(base)*(.6+.8*r.random((n,1)))*r.normal(1,.09,(n,3)).clip(.7,1.3);C=np.where(r.random((n,1))<.05,np.array([.11,.075,.035]),C);ob=assemble(name,V,F,C,TV,TF,mats);print(name,n);return ob
def build():
    reset();E=[m_spray('evergreen'),m_bark()];A=[m_spray('autumnleaf',.6,.42),E[1]];K=[]
    for i,(h,rr,l,b) in enumerate([(12,5.2,24,(.046,.078,.022)),(15,6.0,28,(.040,.066,.020)),(9.5,4.4,18,(.062,.088,.024)),(13,4.4,20,(.052,.074,.028))]): K.append(broad(f'ever{i}',h,rr,11+i,n=74000,lobes=int(l*1.7),base=b,mats=E))
    for i,(h,rr) in enumerate([(13,1.55),(16,1.9),(11,1.7)]): K.append(conifer(f'cyp{i}',h,rr,31+i,mats=E))
    for i,(h,rr) in enumerate([(15,4.3),(12,3.9)]): K.append(conifer(f'pine{i}',h,rr,41+i,n=78000,mats=E,kind='pine'))
    K.append(broad('gold0',13,4.6,51,n=76000,leaf=.12,base=(.42,.30,.060),lobes=24,mats=A));K.append(broad('rust0',11,4.6,52,n=60000,leaf=.14,base=(.155,.095,.042),lobes=20,mats=A))
    bpy.data.libraries.write(R+'lib/trees2.blend',set(K),compress=False)
_L={}
GLOW=[0.]
def vary(m):
    """no crown is of one colour: sunny sides yellow a little, some boughs are older, some thin"""
    if m.get('vary') or not m.node_tree: return
    m['vary']=1;t=m.node_tree;g=NT.__new__(NT);g.t=t;leaf=any(n.type=='BSDF_TRANSLUCENT' for n in t.nodes)
    if not leaf: return
    P=g('NewGeometry').outputs['Position'];M=g.math;a=g.noise(P,.55,4,.62);b=g.noise(P,.19,3,.6);f=g.mix(g.ramp(a,.33,.67),(.74,.84,.80),(1.30,1.17,.98));f=g.mix(M('MULTIPLY',g.ramp(b,.55,.68),.55),f,(1.75,1.32,.62))
    for n in list(t.nodes):
        k={'BSDF_PRINCIPLED':'Base Color','BSDF_TRANSLUCENT':'Color'}.get(n.type)
        if k and n.inputs[k].is_linked: s=n.inputs[k].links[0].from_socket;g.put(n.inputs[k],g.mix(1.,s,f,'MULTIPLY'))
VARY=[False]
def matte(m):
    if VARY[0]: vary(m)
    if GLOW[0] and not m.get('glow'):
        m['glow']=1
        for n in m.node_tree.nodes:
            if n.type=='MIX_SHADER' and not n.inputs[0].links: n.inputs[0].default_value=max(n.inputs[0].default_value,GLOW[0])
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED' and not m.get('matte'): n.inputs['Specular IOR Level'].default_value=min(n.inputs['Specular IOR Level'].default_value,.16);r=n.inputs['Roughness'];r.default_value=max(r.default_value,.66);m['matte']=1
def grab(names):
    need=[n for n in names if n not in _L]
    if need:
        for lib in('neartree','trees3','trees2'):                                                        # scan-based crowns first, conifers from the older library
            if not os.path.exists(R+f'lib/{lib}.blend') or not need: continue
            with bpy.data.libraries.load(R+f'lib/{lib}.blend') as (a,b): got=[n for n in need if n in a.objects];b.objects=list(got)
            for n,o in zip(got,b.objects): _L[n]=o.data;[matte(m) for m in o.data.materials if m]
            need=[n for n in need if n not in got]
    r={}
    for n in names: o=bpy.data.objects.new(n,_L[n]);bpy.context.scene.collection.objects.link(o);r[n]=o
    return r
if __name__=='__main__': build()

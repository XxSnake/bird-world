"""m05.py frames WxHxSPP outdir - a procession of the street's people: bones first, then clay, then cloth. Studio renders for part 05 (10 s)"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/making')
from stage import *
import people as pp
from people import Person,dress
F,spec,O=sys.argv[1:4];F=[int(q) for q in F.split(',') if q] if ',' in F or '-' not in F else list(range(int(F.split('-')[0]),int(F.split('-')[1])+1));W_,H_,N_=[int(q) for q in spec.split('x')];FPS=24
s=studio(floor=(.020,.0205,.022),size=70.,z=0.,spp=N_,wh=(W_,H_));J=np.load(M+'joints.npz')
class Aug:
    """a body whose joints travel with it as loose points at the end of the vertex list"""
    def __init__(s,n): s.d=pp.Pack(n);s.n=n;s.files=s.d.files
    def __getitem__(s,k):
        v=s.d[k]
        if k.startswith('v_') and f'{s.n}|{k[2:]}' in J.files: v=np.concatenate([v,J[f'{s.n}|{k[2:]}'][:,J[s.n+'|keep']]],1)
        return v
pp.data=lambda n:pp._D.setdefault(n,Aug(n))
CAST=[('Female_Adult_01','walk_neutral_01',{}),('Male_Adult_04','walk_stroll_01',{}),('Female_Child_01','walk_neutral_01',dict(h=1.18)),('Female_Adult_08','walk_stroll_01',dict(bai='young')),('Male_Adult_10','walk_neutral_01',{}),('Female_Adult_14','walk_neutral_01',{}),('Male_Adult_06','walk_stroll_01',dict(grey=.7,stoop=.10)),('Female_Adult_05','walk_neutral_01',dict(bai='young')),('Male_Child_02','walk_neutral_01',dict(h=1.24)),('Gardener_Male_01','walk_stroll_01',dict(grey=.5,stoop=.07)),('Female_Adult_11','walk_stroll_01',dict(bai='old',stoop=.12,grey=.8)),('Male_Adult_12','walk_neutral_01',{}),('Business_Female_02','walk_neutral_01',{}),('Male_Adult_17','walk_neutral_01',{})]
r=np.random.default_rng(6);P=[];K=[]
for lane in range(2):
    for i,(n,c,k) in enumerate(CAST if lane==0 else CAST[7:]+CAST[:7]):
        x0=-.98*i+r.normal(0,.12)+lane*.45;y=lane*1.05+r.normal(0,.12);q=Person(n,('f_' if 'Female' in n else 'm_')+c,300+31*lane+7*i,path=pp.line((x0,y),(x0+30.,y),.05,i),speed=1.12,**k);dress(q,40+i+20*lane)
        q.acc=[a for a in q.acc if a[0]!='parasol' or bpy.data.objects.remove(a[1])];keep=list(J[n+'|keep']);par=J[n+'|par'];q.nj=len(keep);q.bn=[(keep.index(par[j]),a) for a,j in enumerate(keep) if par[j] in keep];P.append(q)
FR1,FR2=[],[]
def vnode(L):
    def f(g): v=g('Value');L.append(v.outputs[0]);return v.outputs[0]
    return f
def stages(m):
    """nothing until the first light has passed, clay until the second, then itself"""
    g=NT.__new__(NT);g.m=m;g.t=m.node_tree;o=next((n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL'),None)
    if o is None or not o.inputs[0].is_linked or m.get('st'): return
    m['st']=1;src=o.inputs[0].links[0].from_socket;M_=g.math;p=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Position']);x=M_('ADD',p.outputs[0],M_('MULTIPLY',p.outputs[2],.16));a=M_('SUBTRACT',vnode(FR1)(g),x);b=M_('SUBTRACT',vnode(FR2)(g),x);ka=g.ramp(a,0.,.10);kb=g.ramp(b,0.,.16)
    e=M_('MULTIPLY',g.ramp(a,0.,.02),g.ramp(a,.40,.0));e2=M_('MULTIPLY',M_('MULTIPLY',kb,M_('SUBTRACT',1.,kb)),4.);cy=g('BsdfPrincipled',Base_Color=(.46,.43,.39),Roughness=.8);u=g('MixShader',i0=kb,i1=cy,i2=src);u=g('MixShader',i0=ka,i1=g('BsdfTransparent'),i2=u);g.t.links.new(g('AddShader',i0=u,i1=g('Emission',Color=(1.,.62,.26),Strength=M_('ADD',M_('MULTIPLY',e,.7),M_('MULTIPLY',e2,1.5)))).outputs[0],o.inputs[0])
for q in P: q.update(0.)
HANDS=os.environ.get('HANDS')                                                             # a light extra pass: true colour of hands and bare limbs over the brightness of the colour they were wrongly dyed with; everything else only hides
if HANDS:
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    def bare(n):
        """which faces of a figure are skin: whole pieces of the cut-out texture, by size, height and colour"""
        d=pp.data(n).d;F_,U,Mi=d['F'],d['U'],d['M'];c_=next(q for q in d.files if 'walk' in q and q.startswith('v_'));v=d[c_][0];z=(v[:,2]-v[:,2].min())/np.ptp(v[:,2]);body=np.array(['body' in str(m).lower() for m in d['mats']])[Mi];k=np.round(U*4096).astype(np.int64);key=F_.astype(np.int64)*(1<<28)+(k[...,0]&16383)*(1<<14)+(k[...,1]&16383);u,inv=np.unique(key.ravel(),return_inverse=True);inv=inv.reshape(-1,3)
        e=np.concatenate([inv[:,[0,1]],inv[:,[1,2]]]);_,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(u),len(u))),directed=False);fl=lab[inv[:,0]];st=next(pp.texname(n,str(m))[0] for m in d['mats'] if 'body' in str(m).lower());im=cv2.cvtColor(cv2.imread(pp.PD+f'tex/{st}_color.png'),cv2.COLOR_BGR2HSV).astype('f4');cu=U.mean(1)%1.;px=im[((1-cu[:,1])*(im.shape[0]-1)).astype(int),(cu[:,0]*(im.shape[1]-1)).astype(int)];o=np.zeros(len(F_),'f4')
        for i in np.unique(fl[body]):
            q=(fl==i)&body;h,sa,_=np.median(px[q],0)/(180,255,255);hi=z[F_[q]].max()
            if h<.08 and ((q.sum()>500 and hi<.72) or (n=='Male_Child_02' and hi<.34 and sa>.45)): o[q]=1
        return o
    import cv2
    for q in P:
        h=bare(q.n);me=q.o.data;assert len(me.polygons)==len(h),(len(me.polygons),len(h));me.attributes.new('bare','FLOAT','FACE').data.foreach_set('value',h)
    def stages(m):
        g=NT.__new__(NT);g.m=m;g.t=m.node_tree;o=next((n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if o is None or not o.inputs[0].is_linked or m.get('st'): return
        m['st']=1;M_=g.math;p=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Position']);x=M_('ADD',p.outputs[0],M_('MULTIPLY',p.outputs[2],.16));a=M_('SUBTRACT',vnode(FR1)(g),x);b=M_('SUBTRACT',vnode(FR2)(g),x);ka=g.ramp(a,0.,.10);kb=g.ramp(b,0.,.16);hole=g('Holdout');src=hole
        im=next((n for n in g.t.nodes if n.type=='TEX_IMAGE' and n.image and n.image.name.endswith('body_color.png')),None);bs=next((n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if im and bs and m.name.startswith('p_'):
            at=g('Attribute',_set={'attribute_name':'bare'}).outputs['Fac'];true=g.mix(1.,im.outputs[0],(.843,.784,.725),'MULTIPLY');y=g('RGBToBW',Color=bs.inputs['Base Color'].links[0].from_socket).outputs[0];k=M_('DIVIDE',1.,M_('MAXIMUM',y,.01));em=g('Emission',Color=true,Strength=k);src=g('MixShader',i0=at,i1=hole,i2=em)
        u=g('MixShader',i0=kb,i1=g('Holdout'),i2=src);u=g('MixShader',i0=ka,i1=g('BsdfTransparent'),i2=u);g.t.links.new(u.outputs[0],o.inputs[0])
for m in list(bpy.data.materials):
    if not m.name.startswith('floor'): stages(m)
    elif HANDS: g=NT.__new__(NT);g.m=m;g.t=m.node_tree;g.t.links.new(g('Holdout').outputs[0],next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
# bones: long eight-sided darts from joint to joint, a bead at every joint
g=NT('bone');p=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Position']);x=g.math('ADD',p.outputs[0],g.math('MULTIPLY',p.outputs[2],.16));k=g.ramp(g.math('SUBTRACT',vnode(FR1)(g),x),-.15,.25);bm=g.done(g('MixShader',i0=k,i1=g('Emission',Color=(1.,.72,.38),Strength=2.4) if not HANDS else g('Holdout'),i2=g('BsdfTransparent')))
SPH=np.array([[1,0,0],[0,1,0],[-1,0,0],[0,-1,0],[0,0,1],[0,0,-1]],float);SF=np.array([[0,1,4,4],[1,2,4,4],[2,3,4,4],[3,0,4,4],[1,0,5,5],[2,1,5,5],[3,2,5,5],[0,3,5,5]])
def bones(t):
    V=[]
    for q in P:
        j=q.pts(t,lambda x,y:0.)[0][-q.nj:]
        for a,b in q.bn:
            A,B=j[a],j[b];d=B-A;L=np.linalg.norm(d)+1e-6;d/=L;u=np.cross(d,[.3,.9,.2]);u/=np.linalg.norm(u);w=np.cross(d,u);c=A+d*L*.16;s_=min(.030,L*.10);V.append(np.stack([A,c+u*s_,c+w*s_,c-u*s_,c-w*s_,B]))
        V+=[SPH*.017+x_ for x_ in j]
        # the skull: a longish crystal on the last bone of the neck, or the walkers look beheaded
        if not hasattr(q,'hd'): q.hd=int(np.argmax(j[:,2]));q.nk=next((a for a,b in q.bn if b==q.hd),q.hd)
        d=j[q.hd]-j[q.nk];d=d/(np.linalg.norm(d)+1e-6)*.55+np.array([0,0,1.]);d/=np.linalg.norm(d);u=np.cross(d,[.3,.9,.2]);u/=np.linalg.norm(u);w=np.cross(d,u);h=.115*float(np.clip(j[q.hd][2]/1.5,.72,1.08));c=j[q.hd]+d*h*1.02;V.append(np.stack([c+u*h*.62,c+w*h*.62,c-u*h*.62,c-w*h*.62,c+d*h,c-d*h]))
    return np.concatenate(V)
v=bones(0.);nb=sum(len(q.bn) for q in P);BF=np.array([[0,1,2,2],[0,2,3,3],[0,3,4,4],[0,4,1,1],[5,2,1,1],[5,3,2,2],[5,4,3,3],[5,1,4,4]]);f=[];n=0
for q in P:
    for _ in q.bn: f.append(BF+n);n+=6
    for _ in range(q.nj+1): f.append(SF+n);n+=6
bo=mesh('bones',v,np.concatenate(f)[:,:3],bm)
lamp('SUN',(12,-16,11),(0,0,0),7.5,(1.,.85,.66),2.);lamp('SUN',(-16,16,9),(0,0,0),4.5,(.60,.74,1.),6)
c=camera((0,0,5),(0,1,5),40);os.makedirs(O,exist_ok=True);print('people',len(P))
def pose(t):
    X=.95*t;[q.update(t+2.) for q in P];bo.data.vertices.foreach_set('co',bones(t+2.).astype('f4').ravel());bo.data.update();X+=2.0
    f1=np.interp(t,[2.0,3.0,6.4,7.4],[X-20.,X-8.6,X-1.2,X+3.]);f2=np.interp(t,[2.8,3.9,7.6,8.7],[X-20.,X-8.6,X-1.2,X+3.])
    for v in FR1: v.default_value=float(f1)
    for v in FR2: v.default_value=float(f2)
    a=ease(t,-1.,10.4);I=lambda *q:float(np.interp(a,np.linspace(0,1,len(q)),q));e=np.array([X+I(.9,-.9,-2.0),I(-2.5,-3.1,-3.6),I(.80,1.15,1.40)]);l=np.array([X+I(-3.0,-4.3,-4.9),.5,I(1.0,.93,.92)]);return e,l,I(35,35,36)
import json
def note(f,l,q,ln_,**k):
    """what the captions and dimension lines need to find their place"""
    p=O+'/cam.json';J=json.load(open(p)) if os.path.exists(p) else {};J[str(f)]=dict(loc=[float(x) for x in l],to=[float(x) for x in q],lens=float(ln_),**k);json.dump(J,open(p,'w'))
import time
for f in F:
    p=f'{O}/{f:04d}.exr'
    if os.path.exists(p): continue
    a=time.time();l,q,n=pose(f/FPS);note(f,l,q,n);aim(c,l,q);c.data.lens=n;c.data.dof.use_dof=True;c.data.dof.focus_distance=float(np.linalg.norm(np.array(l)-q))*.9;c.data.dof.aperture_fstop=2.8;shot(p);print('frame',f,round(time.time()-a,1),flush=True)

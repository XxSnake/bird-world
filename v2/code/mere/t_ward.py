"""bench for ward.py: a dozen houses, lean-tos, sheets, stains, washing"""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/mere')
from roof import *
import roof,ward,film as f
reset();sky('hilly_terrain_01_puresky',float(os.environ.get('LA','20')));c0=np.array([698.,-434.]);r=np.random.default_rng(int(os.environ.get('SD','4')))
bai.HUE=.55;bai.Kit.more={**bai.Kit.more,'pane':m_pane,**ward.MORE};bai.MENDED[0]=.34;roof.EVEN[0]=.30;roof.VARY[0]=True;K=ward.Ward();K.lan=[];K.flats=[];K.tinf=[];K.sags={};K.acw=[];K.rng=r;K.sagk_age=True;K.endvar=True;K.ends=(.66,.90);K.smooth_ridge=True;K.ragged=True;K.laid=True
src=open('/home/user/bird-world/v2/code/mere/roof.py').read();i=src.index("    K.M.update(plaster=scan('k_plasterR'");j=src.index("\n",i);ln=src[i:j].strip();ln=ln[:ln.index(';far=')];exec(ln)
A=c0-np.array([20.,0]);dp=np.array([1.,0]);dn=np.array([0.,1.]);o,U,L,W=[],[],[],[];sol=[];HM=[]
for a in range(4):
    for b in range(3): th=r.normal(0,.05)+(1.5708 if r.random()<.4 else 0);o.append(c0+np.array([a*15.-16,b*12.-8])+r.normal(0,.6,2));U.append([math.cos(th),math.sin(th)]);L.append(r.uniform(8,12));W.append(r.uniform(4.5,6.5))
o,U,L,W=[np.array(q) for q in(o,U,L,W)]
for i in range(len(o)):
    u=U[i]*(1 if r.random()<.5 else -1);frame(u);K.fr=u.copy();s,n=o[i]@bai.EX,o[i]@bai.EN;l,w=L[i]-.25,W[i]-.2;org=float(ground(*o[i]))+.34;K.alias=A_[int(r.choice(len(A_),p=A_p))][0];K.sagk=float(r.uniform(.02,.3));t0_=len(K.tiles)
    if i==4: flat_house(K,s-l/2,s+l/2,n-w/2,n+w/2,3.6,org,sol)
    else:
        fl=int(r.choice([1,2,2]));low_=K.family();K.house(s-l/2,s+l/2,n-w/2,w,fl,1,skirt=False,org=org,ov=.55,low=low_,shop=False);K.plain=False;K.tinf.append((K.tops[-1],K.fr.copy()));K.sags[round(K.tops[-1][0],3)]=K.sagk
    K.age.update({q:(float(r.random()),.3) for q in range(t0_,len(K.tiles))});HM.append((*o[i],8.,5.))
K.ac.clear();backs(K);ward.stains(K);SH=ward.sheds(K,(o,U,L,W),A,dp,dn,frame);frame(EX0);K.alias={};K.sagk=0.;slump(K,A,dp,dn);K.flush();ward.sheets(K,SH,A,dp,dn);Q_=ward.eaveslines(K,A,dp,dn,int(os.environ.get('SW','3')));Q_ and washing(Q_,37)
z=float(ground(*c0));mesh('g',np.array([(c0[0]-90,c0[1]-90,z+.3),(c0[0]+90,c0[1]-90,z+.3),(c0[0]+90,c0[1]+90,z+.3),(c0[0]-90,c0[1]+90,z+.3)]),np.array([(0,1,2,3)]),m_plain_('gg',(.16,.15,.13),.9))
apply(vis=2300,H=56,gain=.85,patch=.62,glow=.85,lay=(0.,0.,z+.3,3.4,float(os.environ.get('MV','190')),.75),skip={m.name for m in bpy.data.materials if m.name.startswith('k_drip')});ward.hazed() #LAYT
e=c0+np.array([float(os.environ.get('CX','-34')),float(os.environ.get('CY','-30'))]);cam=bpy.data.cameras.new('c');cam.lens=float(os.environ.get('LN','35'));co=bpy.data.objects.new('c',cam);bpy.context.scene.collection.objects.link(co);co.location=(*e,z+float(os.environ.get('CZ','11')));from mathutils import Vector;co.rotation_euler=(Vector((c0[0]+2,c0[1]-2,z+3))-co.location).to_track_quat('-Z','Y').to_euler();S=bpy.context.scene;S.camera=co;S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x,S.render.resolution_y=1400,788;S.render.filepath=sys.argv[1];S.render.image_settings.file_format='JPEG';S.view_settings.view_transform='AgX';S.view_settings.exposure=float(os.environ.get('EV','0'));bpy.ops.render.render(write_still=True)

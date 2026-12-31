"""crest.py - over the snow crest of Cangshan (3900 m, measured heights) until town and Erhai open 1900 m below"""
from basin import *
from air import apply
from landmarks import three
C0=np.array([-7000.,0.])
def fbm(n,cell,waves,seed,ridged=False):
    r=np.random.default_rng(seed);o=np.zeros((n,n),'f4')
    for w,a in waves:
        m=max(4,int(n*cell/w)+3);g=cv2.resize(r.standard_normal((m,m)).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC);o+=a*((.8-2*np.abs(g)*.8) if ridged else g)
    return o
class Patch:
    """fine ground around the crossing: measured heights plus rock ribs, ledges and wind-packed snow"""
    def __init__(s,c,size=960.,cell=.50,seed=5):
        n=int(size/cell);s.c,s.n,s.cell=c,n,cell;x=c[0]+(np.arange(n)-n/2)*cell;y=c[1]+(np.arange(n)-n/2)*cell;X,Y=np.meshgrid(x,y);s.x0,s.y0=x[0],y[0];b=ground(X.ravel(),Y.ravel()).reshape(n,n).astype('f4');b=cv2.GaussianBlur(b,(0,0),14/cell)
        rk=fbm(n,cell,[(95,3.6),(48,1.7),(23,.85),(11,.55),(5.2,.36),(2.6,.24),(1.4,.15),(.8,.08)],seed,True);st=fbm(n,cell,[(70,1.),(28,.6)],seed+1);led=.25+.25*np.tanh(2*st);q=1.1;fr=rk/q-np.floor(rk/q);rk=rk*(1-led)+led*q*(np.floor(rk/q)+np.clip((fr-.5)*1.5+.5,0,1));sm=cv2.GaussianBlur(rk,(0,0),6/cell);drift=np.clip(sm+.62+.80*fbm(n,cell,[(46,.9),(19,.35)],seed+2)-rk,0,None);drift=np.where(drift>.02,drift,0);snow=rk+drift;snow=np.where(drift>.02,cv2.GaussianBlur(snow,(0,0),5.5/cell),snow);w=.045*cv2.resize(np.random.default_rng(seed+3).standard_normal((int(n*cell/2.6),int(n*cell/15))).astype('f4'),(n,n),interpolation=cv2.INTER_CUBIC);h=np.where(drift>.02,snow+w*np.clip(drift*2,0,1),rk);s.snow=cv2.GaussianBlur(np.clip(drift/.35,0,1).astype('f4'),(0,0),.7)
        e=np.minimum.reduce([X-x[0],x[-1]-X,Y-y[0],y[-1]-Y]);f=np.clip((e-28)/150,0,1);f=f*f*(3-2*f);s.Z=(b*f+ground(X.ravel(),Y.ravel()).reshape(n,n)*(1-f)+h*f+.6*f).astype('f4');s.X,s.Y=X,Y
    def z(s,x,y):
        x,y=[np.asarray(q,float).ravel() for q in np.broadcast_arrays(np.atleast_1d(x),np.atleast_1d(y))]
        return np.concatenate([cv2.remap(s.Z,((x[i:i+30000]-s.x0)/s.cell).astype('f4').reshape(1,-1),((y[i:i+30000]-s.y0)/s.cell).astype('f4').reshape(1,-1),cv2.INTER_LINEAR).ravel() for i in range(0,len(x),30000)])
    def build(s):
        n=s.n;i=np.arange(n*n).reshape(n,n);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);V=np.stack([s.X.ravel(),s.Y.ravel(),s.Z.ravel()],1);k=s.snow.ravel();return mesh('crest',V,f,m_alpine(),col=np.repeat(k[f][...,None],3,-1),smooth=True)
def m_alpine():
    from bai import scan
    g=NT('alpine');P=g('NewGeometry').outputs['Position'];N=g('NewGeometry').outputs['Normal'];M=g.math
    def tx(t,n,sz,c): i=bpy.data.images.load(next(p for p in [R+f'ph/tex/{t}/{n}.jpg',R+f'ph/tex/{t}/{n}.png'] if os.path.exists(p)),check_existing=True);i.colorspace_settings.name='sRGB' if c else 'Non-Color';return g('TexImage',_set={'image':i,'projection':'BOX','projection_blend':.35},Vector=g.scale(P,1/sz)).outputs[0]
    rk=g.mix(.35,tx('rock_face_03','Diffuse',5.,1),tx('rocky_terrain_02','Diffuse',3.1,1));rk=g('HueSaturation',Hue=.5,Saturation=.22,Value=.50,Fac=1.,Color=rk).outputs[0];rk=g.mix(1.,rk,g.mix(g.ramp(g.noise(P,.09,7,.6),.3,.7),(.55,.56,.60),(1.2,1.19,1.17)),'MULTIPLY');lic=g.ramp(g.noise(P,2.2,6,.68),.62,.70,0,.30);rk=g.mix(lic,rk,(.15,.145,.085))
    a=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];nz=g('SeparateXYZ',Vector=N).outputs[2];br=g.noise(P,1.7,8,.66);sn=g.ramp(M('ADD',M('ADD',g('SeparateXYZ',Vector=a).outputs[0],M('MULTIPLY',M('SUBTRACT',nz,.76),1.7)),M('MULTIPLY',M('SUBTRACT',br,.5),.8)),.42,.55)
    # wind-scoured snow and gravel as photographed from the air, laid twice at unlike scale and heading so no patch returns
    def ae(n,sz,c,turn=False):
        i=bpy.data.images.load(R+f'ph/tex/snow_field_aerial/{n}.jpg',check_existing=True);i.colorspace_settings.name='sRGB' if c else 'Non-Color';q=g('SeparateXYZ',Vector=P).outputs;v=g('CombineXYZ',X=M('ADD',M('MULTIPLY',q[0],.81/sz),M('MULTIPLY',q[1],.59/sz)),Y=M('ADD',M('MULTIPLY',q[0],-.59/sz),M('MULTIPLY',q[1],.81/sz)),Z=0.) if turn else g('CombineXYZ',X=M('MULTIPLY',q[0],1/sz),Y=M('MULTIPLY',q[1],1/sz),Z=0.);return g('TexImage',_set={'image':i,'interpolation':'Cubic'},Vector=v).outputs[0]
    kk=g.ramp(g.noise(P,1/34,5,.6),.44,.56);sc=g.mix(kk,ae('Diffuse',46.,1),ae('Diffuse',63.,1,True));sc=g.mix(1.,sc,(1.62,1.66,1.60),'MULTIPLY');cover=M('MULTIPLY',g.ramp(g.noise(P,1/21,6,.62),.40,.62),.85);sc=g.mix(cover,sc,g.mix(g.noise(P,.4,5,.6),(.80,.82,.85),(.89,.895,.90)));c=g.mix(sn,rk,sc)
    hR=tx('rock_face_03','Displacement',5.,0);hS=g.mix(kk,ae('Displacement',46.,0),ae('Displacement',63.,0,True));h=g.mix(sn,g.mix(1.,hR,(.55,.55,.55),'MULTIPLY'),g.mix(1.,hS,(.40,.40,.40),'MULTIPLY'))
    b=g('BsdfPrincipled',Base_Color=c,Roughness=g.mix(sn,(.9,.9,.9),(.55,.55,.55)),Normal=g.bump(M('ADD',h,M('MULTIPLY',g.mix(sn,g.noise(P,.8,8,.6),M('ADD',M('MULTIPLY',g.noise(g.scale(P,(.14,.95,.5)),1.,3,.45),.085),M('MULTIPLY',g.noise(P,.20,2,.45),.20))),.17)),.9));b.inputs['Specular IOR Level'].default_value=.3;return g.done(b)
def snowcap(o):
    """dust the upward sides of a scanned rock"""
    for m in o.data.materials:
        if m.get('capped'): continue
        m['capped']=1;g=NT.__new__(NT);g.t=m.node_tree;b=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');l=b.inputs['Base Color'].links;src=l[0].from_socket if l else None
        if src is None: continue
        G_=g('NewGeometry');nz=g('SeparateXYZ',Vector=G_.outputs['Normal']).outputs[2];k=g.ramp(g.math('ADD',nz,g.math('MULTIPLY',g.math('SUBTRACT',g.noise(G_.outputs['Position'],1.0,5,.55),.5),1.1)),.62,.86);src=g('HueSaturation',Hue=.5,Saturation=.22,Value=.62,Fac=1.,Color=src).outputs[0];g.put(b.inputs['Base Color'],g.mix(g.math('MULTIPLY',k,.92),src,(.80,.82,.85)))
def crest_shot():
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d))
    sky(os.environ.get('SK','hilly_terrain_01_puresky'),E_('LA',106));f.basin(hole=(C0[0]-450,C0[1]-450,C0[0]+450,C0[1]+450));lake(.19);buildings(1300,0,5200);trees(600,0,3000);three();A=Patch(C0);A.build();r=np.random.default_rng(3)
    # rocks bedded on ribs, more on the bare windward side
    n=9000;x=C0[0]+r.uniform(-230,230,n);y=C0[1]+r.uniform(-230,230,n);z=A.z(x,y);sl=np.hypot(A.z(x+1,y)-A.z(x-1,y),A.z(x,y+1)-A.z(x,y-1))/2;bare=1-cv2.remap(A.snow,((x-A.x0)/A.cell).astype('f4').reshape(1,-1),((y-A.y0)/A.cell).astype('f4').reshape(1,-1),cv2.INTER_LINEAR).ravel();rib=np.sin(x/31+1.7*np.sin(y/47))+np.sin(y/23+1.3*np.sin(x/29));k=(r.random(n)<np.clip(.03+.55*bare*(rib>.2)+.20*(rib>1.25),0,1));x,y,z=x[k],y[k],z[k];pr=[]
    for q in('boulder_01','rock_09','rock_07','namaqualand_boulder_02','namaqualand_boulder_04'): pr+=[o for o in ph_model(q)][:1]
    w=r.integers(0,len(pr),len(x));sz=(r.lognormal(.0,.80,len(x))*(1+.9*(rib[k]>1.25))).clip(.3,8.)
    for j,o in enumerate(pr): snowcap(o);i=w==j;d=max(o.dimensions) if max(o.dimensions)>0 else 1.;d=max(max(v[a] for v in o.bound_box)-min(v[a] for v in o.bound_box) for a in range(3));instances(o,np.stack([x[i],y[i],z[i]-.18*sz[i]],1),r.random(i.sum())*6.28,sz[i]/d,f'rk{j}',.35,r)
    # bleached tussock grass and dwarf rhododendron wherever the snow lies thin
    nb=46;a_=r.random(nb)*6.28;h_=r.uniform(.22,.62,nb);b0=np.stack([r.normal(0,.07,nb),r.normal(0,.07,nb),0*a_-.05],1);ln=np.stack([np.cos(a_)*h_*r.uniform(.25,.8,nb)+.16*h_,np.sin(a_)*h_*r.uniform(.25,.8,nb),h_*r.uniform(.55,.95,nb)],1);w_=np.stack([-np.sin(a_),np.cos(a_),0*a_],1)*.006;mid=b0+ln*np.array([.38,.38,.62]);V=np.concatenate([np.stack([b0-w_,b0+w_,mid+w_*.8,mid-w_*.8],1),np.stack([mid-w_*.8,mid+w_*.8,b0+ln+w_*.15,b0+ln-w_*.15],1)]).reshape(-1,3);g=NT('tussock');rn=g('ObjectInfo').outputs['Random'];tu=mesh('tussock',V,np.arange(len(V)).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=g.mix(rn,(.30,.21,.10),(.46,.36,.20)),Roughness=.8)))
    n=260000;x=C0[0]+r.uniform(-150,170,n);y=C0[1]+r.uniform(-150,170,n);sn_=cv2.remap(A.snow,((x-A.x0)/A.cell).astype('f4').reshape(500,-1),((y-A.y0)/A.cell).astype('f4').reshape(500,-1),cv2.INTER_LINEAR).ravel();pt=np.sin(x/9+2*np.sin(y/13))+np.sin(y/7+1.4*np.sin(x/17))+r.normal(0,.5,n);sl=np.hypot(A.z(x+1,y)-A.z(x-1,y),A.z(x,y+1)-A.z(x,y-1))/2;k=(r.random(n)<np.clip(1.15-1.05*sn_,.012,1)*.55)&(pt>.1)&(sl<1.0);x,y=x[k],y[k];print('tussocks',len(x));instances(tu,np.c_[x,y,A.z(x,y)],r.random(len(x))*6.28,r.uniform(.6,1.35,len(x)),'tus',.16,r)
    sh=[o for o in ph_model('searsia_lucida') if '_a_' in o.name or '_b_' in o.name or '_c_' in o.name];q=np.where(np.sin(x/21+2*np.sin(y/33))>.55)[0];q=q[r.random(len(q))<.05];print('shrubs',len(q))
    for j,o in enumerate(sh[:2]): i=q[j::2];instances(o,np.c_[x[i],y[i],A.z(x[i],y[i])-.15],r.random(len(i))*6.28,r.uniform(.5,1.1,len(i)),f'rhodo{j}',.12,r)
    # Delavay firs: dense real trees over the whole lee slope the camera looks down on, thinning to krummholz at the crest
    n=150000;x=C0[0]+r.uniform(25,1750,n);y=C0[1]+r.uniform(-1100,1500,n);ins=(np.abs(x-C0[0])<470)&(np.abs(y-C0[1])<470);zz=np.where(ins,A.z(x,y),ground(x,y));top_=A.z(*C0)[0];dz=top_-zz;cl=np.sin(x/43+2*np.sin(y/61))+np.sin(y/37+x/97);k=(r.random(n)<np.clip((dz-22)/130,0,1)*np.clip(.62+.30*cl,.04,1));x,y,zz,dz=x[k],y[k],zz[k],dz[k];plant(x,y,(r.lognormal(1.95,.32,len(x))*np.clip(.35+dz/160,.35,1.)).clip(1.2,15),dict(cyp0=.32,cyp1=.16,cyp2=.22,pine0=.14,pine1=.16),6,'firs',z=zz);forest((-5300,-3400,-1900,3800),1/85.,skip=lambda x,y:(x<C0[0]+1700+60*np.sin(y/170.)));apply(vis=E_('LV',5200),H=E_('LH',155),gain=E_('LG',.85),patch=E_('LP',.55),glow=E_('LW',.5),bank=(600,-100,1500,E_('LB',.22)));n1=f.noise1;print('rocks firs',len(w),len(x))
    X=np.linspace(-260,330,591);prof=A.z(C0[0]+X,C0[1]+0*X+.16*X);top=X[np.argmax(prof)];print('crest at',top,prof.max())
    run=lambda t:top-40+15*t+1.2*t*t
    env=np.convolve(np.pad(np.maximum.reduce([np.roll(prof,-k) for k in range(-3,9)]),12,'edge'),np.hanning(27)[1:-1]/np.hanning(27).sum(),'valid')
    def cam(t): s=run(t);return (C0[0]+s,C0[1]+.16*s+1.2*n1(t,2,.4),float(np.interp(s,X,env))+13+1.2*n1(t,3,.4)+5.5*max(0,(s-top)/60)**1.2+9*f.smooth(s-top,-10,60))
    def look(t): c=cam(t);k=f.smooth(t,1.5,4.2) if hasattr(f,'smooth') else np.clip((t-1.6)/2.,0,1)**2*(3-2*np.clip((t-1.6)/2.,0,1));e=-.10*(1-k)-.20*k;return (c[0]+100,c[1]+100*(.16*(1-k)+.02*k)+4*n1(t,5,.4),c[2]+100*e+1.5*n1(t,6,.5))
    return f.Shot(cam,look,27,lambda t:.07*n1(t,7,.4)-.05*math.exp(-((t-2.6)/.7)**2),dur=7.5,shut=.04)

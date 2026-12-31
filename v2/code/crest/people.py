"""people.py - street cast: skinned loops placed per frame; hair darkened, clothes re-dyed per person, cloth weave added so nobody repeats"""
from lib import *
import glob,re,cv2
PD=R+'people/';_D={}
class Pack:
    """one body: the first bake plus the extra gaits, read lazily"""
    def __init__(s,n): s.p=[np.load(PD+q+n+'.npz') for q in('npz/','npzx/') if os.path.exists(PD+q+n+'.npz')];s.files=[f for q in s.p for f in q.files]
    def __getitem__(s,k): return next(q for q in s.p if k in q.files)[k]
def data(n):
    if n not in _D: _D[n]=Pack(n)
    return _D[n]
def clips(n): return [f[4:] for f in data(n).files if f.startswith('v_')]
BAI=dict(young=[((.46,.028,.040),(.80,.79,.76),(.76,.77,.78),(.74,.74,.73)),((.10,.235,.46),(.80,.80,.78),(.78,.78,.78),(.70,.74,.79)),((.52,.045,.10),(.80,.78,.76),(.045,.045,.06),(.62,.68,.76))],old=[((.030,.040,.085),(.20,.27,.40),(.035,.037,.05),(.030,.032,.045)),((.055,.10,.20),(.42,.47,.53),(.03,.03,.045),(.035,.04,.06)),((.10,.035,.045),(.13,.18,.30),(.04,.05,.09),(.03,.03,.04))])
def m_person(tex,kind,hue,sat,val,seed,bai=False,grey=0.):
    """kind body|head|opacity; dye shifts only cloth, never skin"""
    g=NT(f'p_{tex}_{seed}');uv=g('TexCoord').outputs['UV'];im=bpy.data.images.load(PD+f'tex/{tex}_color.png',check_existing=True);t=g('TexImage',_set={'image':im},Vector=uv);c=t.outputs[0];hs=g('SeparateColor',_set={'mode':'HSV'},i0=c);H,S,V=hs.outputs
    skin=g.math('MULTIPLY',g.math('MULTIPLY',g.ramp(g.math('ABSOLUTE',g.math('SUBTRACT',H,.055)),.045,.02),g.ramp(S,.16,.28)),g.math('MULTIPLY',g.ramp(S,.85,.70),g.ramp(V,.25,.42)));M=g.math
    if kind=='body':
        dy=g('HueSaturation',Hue=hue,Saturation=sat,Value=val,Fac=1.,Color=c).outputs[0]
        if bai: dy=g.mix(1.,g('VertexColor',_set={'layer_name':'Col'}).outputs[0],g.mix(g.ramp(V,.04,.60),(.62,.62,.62),(1.12,1.12,1.12)),'MULTIPLY')
        c=g.mix(skin,dy,g.mix(1.,c,(.86,.80,.74),'MULTIPLY'))
    elif kind=='head': c=g.mix(skin,g.mix(grey,g('HueSaturation',Hue=.5,Saturation=.6,Value=.20,Fac=1.,Color=c).outputs[0],(.30,.30,.30)),g.mix(1.,c,(.80,.71,.62) if grey else (.88,.81,.73),'MULTIPLY'))
    else: c=g('HueSaturation',Hue=.5,Saturation=.5,Value=.16 if not ROOM[0] else .24,Fac=1.,Color=c).outputs[0]
    c=g.mix(1.,c,(.82,.82,.82) if kind!='body' else (.98,.98,.98),'MULTIPLY');nf=PD+f'tex/{tex}_normal.png';N=None
    if os.path.exists(nf): ni=bpy.data.images.load(nf,check_existing=True);ni.colorspace_settings.name='Non-Color';N=g('NormalMap',Strength=1.1,Color=g('TexImage',_set={'image':ni},Vector=uv).outputs[0]).outputs[0]
    b=g('BsdfPrincipled',Base_Color=c,Roughness=.78 if kind!='head' else .74);b.inputs['Specular IOR Level'].default_value=.28 if kind!='head' else .14
    if ROOM[0] and kind!='body':                                                             # hair: strands, and the long soft gleam that runs across them
        st=g.noise(g.scale(g('TexCoord').outputs['Object'],(230.,230.,9.)),1.,4,.7);hr=M('SUBTRACT',1.,skin) if kind=='head' else 1.;g.put(b.inputs['Roughness'],g.mix(hr,(.74,)*3,g.mix(st,(.34,)*3,(.62,)*3)));g.put(b.inputs['Specular IOR Level'],M('ADD',.14,M('MULTIPLY',hr,.42)));N2=g.bump(M('MULTIPLY',st,hr),.010,.9,N);g.put(b.inputs['Normal'],N2);g.put(b.inputs['Base Color'],g.mix(hr,c,g.mix(1.,c,g.mix(st,(.45,.42,.40),(1.9,1.65,1.45)),'MULTIPLY')))
    elif N is not None: g.put(b.inputs['Normal'],N)
    b.inputs['Sheen Weight'].default_value=dict(body=.55,head=.25).get(kind,.5);b.inputs['Sheen Roughness'].default_value=.42;b.inputs['Sheen Tint'].default_value=(.95,.92,.88,1)      # wool, down jackets and hair catch the low sun along their edges
    if kind=='head': b.inputs['Subsurface Weight'].default_value=.12;b.inputs['Subsurface Radius'].default_value=(.012,.005,.003);b.inputs['Subsurface Scale'].default_value=1.
    if kind=='opacity': m=g('MixShader');g.put(m.inputs[0],t.outputs[1]);g.put(m.inputs[1],g('BsdfTransparent'));g.put(m.inputs[2],b);return g.done(m)
    return g.done(b)
_T={}
WINTER=[False]                                                                                  # sleeves and tights for those who came dressed for July (tools/winter.py)
def texname(n,mat):
    """material name -> texture stem, e.g. f009_body"""
    k=re.search(r'(body|head|opacity)',mat.lower());k=k.group(1) if k else 'body';c=re.match(r'([a-z]+\d+)',mat.lower())
    st=[os.path.basename(f)[:-10] for f in glob.glob(PD+'tex/*_color.png')];q=[s for s in st if c and s.startswith(c.group(1)) and s.endswith(k)] or [s for s in st if s.endswith(k)];q0=q[0]
    return (q0+'w' if WINTER[0] and q0+'w' in st else q0),k
CN,CL=22,7
ROOM=[False]                                                                                    # trousers with room in them, shoes with soles, bags that hang from a hand (the finale and what is drawn after it)
COATS=[0.]                                                                                      # share of the cast in padded winter coats
CC=[((.014,.014,.016),.17),((.50,.47,.41),.15),((.018,.026,.055),.10),((.24,.165,.095),.11),((.072,.078,.046),.08),((.32,.020,.024),.07),((.30,.17,.14),.05),((.25,.245,.235),.11),((.15,.22,.31),.07),((.050,.11,.13),.04),((.085,.055,.066),.02),((.42,.24,.05),.03)]          # two judges in a row: 'near-black silhouettes'; fewer black coats, more of what the street really wears
PANTS=[(.034,.034,.038),(.050,.064,.095),(.030,.036,.055),(.115,.095,.070),(.060,.058,.056),(.028,.028,.030),(.075,.095,.130),(.045,.040,.036)]
SHOE=[((.62,.61,.58),(.70,.69,.66)),((.030,.030,.032),(.60,.59,.56)),((.030,.028,.027),(.035,.033,.032)),((.17,.105,.060),(.30,.24,.17)),((.30,.31,.33),(.66,.65,.62)),((.05,.06,.10),(.62,.61,.58))]
_K={};_Z={}
def zones(n,d):
    """which vertices a coat covers, from the cut of the texture: sleeves and body, not hands, not head; and the heights of a figure standing straight"""
    if n in _K: return _K[n]
    F,U,Mi=d['F'],d['U'],d['M'];c=next(q for q in d.files if 'walk' in q and q.startswith('v_'));v=d[c][0];nv=len(v);z=(v[:,2]-v[:,2].min())/np.ptp(v[:,2]);body=np.array(['body' in str(m).lower() for m in d['mats']])[Mi];k=np.round(U*4096).astype(np.int64);key=F.astype(np.int64)*(1<<28)+(k[...,0]&16383)*(1<<14)+(k[...,1]&16383);u,inv=np.unique(key.ravel(),return_inverse=True);inv=inv.reshape(-1,3)
    from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
    e=np.concatenate([inv[:,[0,1]],inv[:,[1,2]]]);_,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(u),len(u))),directed=False);fl=lab[inv[:,0]];st=next(texname(n,str(m))[0] for m in d['mats'] if 'body' in str(m).lower());im=cv2.cvtColor(cv2.imread(PD+f'tex/{st}_color.png'),cv2.COLOR_BGR2HSV).astype('f4');cu=U.mean(1)%1.;px=im[((1-cu[:,1])*(im.shape[0]-1)).astype(int),(cu[:,0]*(im.shape[1]-1)).astype(int)];skin=(np.abs(px[:,0]/180-.045)<.045)&(px[:,1]>50)&(px[:,1]<215)&(px[:,2]>95)
    zc=z[F].mean(1);m=np.zeros(nv);keep=np.zeros(nv);q=d['p_'+c[2:]];q=q[-1,:2]-q[0,:2];l=np.array([-q[1],q[0]])/np.linalg.norm(q) if np.linalg.norm(q)>.3 else np.array([1.,0]);la=np.abs((v[:,:2]-np.median(v[(z>.5)&(z<.8)][:,:2],0))@l)/np.ptp(v[:,2])
    for i in np.unique(fl[body]):
        q=(fl==i)&body
        if skin[q].mean()>.6 and q.sum()<.16*body.sum() and not(ROOM[0] and zc[q].mean()>.5 and la[np.unique(F[q])].mean()<.075): keep[F[q].ravel()]=1;continue
        w=np.ones(nv) if zc[q].mean()>.56 else np.clip((z-.470)/.035,0,1);a=np.unique(F[q]);m[a]=np.maximum(m[a],w[a])
    hd=np.unique(F[~body]);m[hd]=0;m[keep>0]=0;_K[n]=(m.astype('f4'),z.astype('f4'))
    V=d[c];H=np.ptp(v[:,2]);zl=(V[:,:,2].min(0)-V[:,:,2].min())/H;leg=np.zeros(nv);bv=np.unique(F[body]);l=np.array([1.,0]);tr=d['p_'+c[2:]];q=tr[-1,:2]-tr[0,:2];l=np.array([-q[1],q[0]])/np.linalg.norm(q) if np.linalg.norm(q)>.3 else l;lat=((V[:,:,:2]-d['p_'+c[2:]][:,None,:2])@l).mean(0)/H
    foot=np.zeros(nv,'i1');ft=bv[zl[bv]<.052];foot[ft]=np.where(lat[ft]>0,1,2);leg[bv]=1.;leg[m>.5]=0;leg[(zl>.52)|(foot>0)]=0;leg[(np.abs(lat)>np.interp(zl,[.33,.40,.47],[.130,.112,.118]))&(zl>.33)]=0;leg[keep>0]*=(zl[keep>0]<.36)      # hands hang where the thighs are
    hand=[np.where((lat*g_>.10)&(zl>.30)&(zl<.60)&(m<.5)&(leg<.5)&(foot==0))[0] for g_ in(1,-1)];_Z[n]=dict(leg=leg.astype('f4'),foot=foot,zl=zl.astype('f4'),hand=hand);return _K[n]
def m_coat(st,seed,col,quilt,base):
    """the figure's own cloth below, a coat over it: stitched in channels, or plain wool"""
    k=('coat',st,seed)
    if k in _T: return _T[k]
    m=base.copy();g=NT.__new__(NT);g.t=m.node_tree;M=g.math;b=next(q for q in g.t.nodes if q.type=='BSDF_PRINCIPLED');a=g('VertexColor',_set={'layer_name':'Coat'}).outputs[0];q=g('SeparateColor',i0=a).outputs;w=g.ramp(q[0],.35,.55);uv=g('TexCoord').outputs['UV'];n=g.noise(uv,34.,5,.62);f=g.noise(uv,160.,3,.6);src=b.inputs['Base Color'].links[0].from_socket;lw=g.ramp(q[2],.25,.5);lu=g('RGBToBW',Color=src).outputs[0];src=g.mix(M('MULTIPLY',lw,g.ramp(lu,.06,.16)),src,g.mix(n,tuple(x*.72 for x in PANTS[seed%len(PANTS)]),tuple(x*1.3 for x in PANTS[seed%len(PANTS)])));cc=g.mix(1.,tuple(col),g.mix(n,(.78,.78,.78),(1.18,1.18,1.18)),'MULTIPLY')
    if quilt: ph=M('MULTIPLY',q[1],math.pi/quilt);s1=M('POWER',M('ABSOLUTE',M('SINE',M('ADD',ph,M('MULTIPLY',n,.5)))),.55);cc=g.mix(g.ramp(s1,.30,.02),cc,tuple(x*.70 for x in col));h=M('ADD',M('MULTIPLY',s1,.014),M('MULTIPLY',n,.016))
    else: h=M('ADD',M('MULTIPLY',n,.012),M('MULTIPLY',f,.002))
    g.put(b.inputs['Base Color'],g.mix(w,src,cc));g.put(b.inputs['Roughness'],g.mix(w,(.78,)*3,(.50,)*3 if quilt else (.92,)*3));old=b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].is_linked else None;bn=g.bump(h,1.,1.);
    if old is None: g.put(b.inputs['Normal'],bn)
    else: mx=g('Mix',_set={'data_type':'VECTOR'});g.put(mx.inputs[0],w);g.put(mx.inputs[4],old);g.put(mx.inputs[5],bn);g.put(b.inputs['Normal'],mx.outputs[1])
    _T[k]=m;return m
def m_shoe(k):
    if ('shoe',k) in _T: return _T['shoe',k]
    up,so=SHOE[k];g=NT(f'shoe{k}');q=g('SeparateColor',i0=g('VertexColor',_set={'layer_name':'Coat'}).outputs[0]).outputs;n=g.noise(g('NewGeometry').outputs['Position'],30.,3);_T['shoe',k]=g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(q[2],.70,.80),g.mix(n,tuple(x*.75 for x in up),tuple(x*1.2 for x in up)),tuple(x*.85 for x in so)),Roughness=.62));return _T['shoe',k]
SN,SK=13,14
def last(L):
    """a plain trainer, heel at x=0, toes at x=L: sections of an upper that sits on a sole a finger thick; the second number says how much of it is sole"""
    t=np.linspace(0,1,SN);wd=np.interp(t,[0,.06,.25,.45,.70,.88,1.],[.030,.036,.036,.037,.049,.040,.012])*L/.27;ht=np.interp(t,[0,.05,.22,.36,.55,.80,.93,1.],[.055,.092,.098,.088,.064,.050,.040,.022])*L/.27;cy=np.interp(t,[0,.5,.75,1.],[0,.002,-.004,-.010]);V=[];S=[]
    for x,w,h,c in zip(t*1.05-.02,wd,ht,cy):
        e=[(-.94,0),(-1.05,.006),(-1.05,.024),(-.97,.027),(-.93,.45*h+.016),(-.62,.86*h+.004),(-.22,h),(.22,h),(.62,.86*h+.004),(.93,.45*h+.016),(.97,.027),(1.05,.024),(1.05,.006),(.94,0)];V+=[(x*L,c+a*w,z+(.012*max(0,x-.8)/.2 if z<.03 else .004*max(0,x-.8)/.2)) for a,z in e];S+=[1.,1.,1.,.9,0,0,0,0,0,0,.9,1.,1.,1.]
    i=np.arange(SN*SK).reshape(SN,SK);F=np.stack([i[:-1],i[1:],np.roll(i[1:],-1,1),np.roll(i[:-1],-1,1)],-1).reshape(-1,4);F=np.concatenate([F[:,[0,1,2]],F[:,[0,2,3]]]);cap=[(0,j+1,j) for j in range(1,SK-1)]+[((SN-1)*SK,(SN-1)*SK+j,(SN-1)*SK+j+1) for j in range(1,SK-1)];return np.array(V),np.concatenate([F,cap]),np.array(S)
def rigid(A,B):
    a,b=A.mean(0),B.mean(0);U_,_,V=np.linalg.svd((A-a).T@(B-b));D=np.diag([1,1,np.sign(np.linalg.det(V.T@U_.T))]);R_=V.T@D@U_.T;return R_,b-R_@a
class Person:
    def __init__(s,name,clip,seed,path=None,at=(0,0),yaw=0.,speed=None,h=None,phase=None,bai=None,grey=0.,stoop=0.):
        r=np.random.default_rng(seed);d=data(name);s.gaze=None;s.hy=s.hp=0.;s.clip=clip;s.v=d['v_'+clip];s.pel=d['p_'+clip];s.rate=1.;s.stoop=stoop
        if 'walk' not in clip and len(s.v)>250: a_=int(r.integers(0,len(s.v)-245));s.v=s.v[a_:a_+245].copy();s.pel=s.pel[a_:a_+245]
        s.fps=28
        if 'walk' not in clip and COATS[0]: s.v=s.v[::2].copy();s.pel=s.pel[::2];s.fps=14          # who stands moves slowly: every other pose is enough, and half the memory
        s.nf=len(s.v);ht=np.ptp(s.v[0][:,2]);s.k=(h or ht*r.uniform(.93,1.0))/ht;s.walk='walk' in clip;s.at=np.array(at,float);s.yaw=yaw;s.path=path;s.t0=r.uniform(0,60) if phase is None else phase
        if s.walk:
            tr=s.pel[-1,:2]-s.pel[0,:2];ft=d['f_'+clip];n=s.nf-1
            if np.linalg.norm(tr)<.3:                                                        # clip walks on the spot: read the speed from the planted foot
                rel=ft[:,:,:2]-s.pel[:,None,:2];dv=np.diff(rel,axis=0);low=ft[:-1,:,2]<ft[:,:,2].min(0)+.03;vel=-np.median(dv[low],0) if low.any() else np.array([0,-.04])
                s.dir=vel/np.linalg.norm(vel);s.stride=np.linalg.norm(vel)*n
            else: s.dir=tr/np.linalg.norm(tr);s.stride=np.linalg.norm(tr)
            ramp=(np.arange(s.nf)/n)[:,None];drift=s.pel[:1,:2]+tr*ramp;s.v=s.v.copy();s.v[:,:,:2]-=drift[:,None];s.v[-1]=s.v[0];s.speed=s.stride/n*30*s.k
            if speed: s.rate=float(np.clip(speed/s.speed,.72,1.30));s.speed*=s.rate
            zf=s.v[:,:,2].min(1);kf=np.array([1,2,1.])/4;zf=np.convolve(np.r_[zf[-2],zf,zf[1]],kf,'valid');s.v[:,:,2]-=np.minimum(zf,s.v[:,:,2].min(1)+.004)[:,None].astype('f4')   # one sole is always on the ground
        else: s.v=s.v-np.r_[s.pel[:,:2].mean(0),0].astype('f4');s.dir=np.array([0,-1.]);s.speed=0
        hue=.5+r.choice([0,0,r.uniform(-.5,.5)]);sat=r.uniform(.35,.95);val=r.uniform(.45,1.1);M=[]
        if COATS[0] and not bai: hue=.5+.012*(hue-.5);sat*=.55;val=.54+.46*(val-.45)          # winter trousers and boots: black, blue, brown
        for m in d['mats']:
            st,k=texname(name,str(m));key=(st,seed if k=='body' else 0,grey if k=='head' else 0)
            if key not in _T: _T[key]=m_person(st,k,hue,sat,val,key[1],bai is not None,grey)
            M.append(_T[key])
        s.n=name;s.bai=bai;col=None
        if bai:
            v=s.v[0];z=(v[:,2]-v[:,2].min())/np.ptp(v[:,2]);q=BAI[bai][seed%3];l=np.array([-s.dir[1],s.dir[0]]);c0=np.median(v[(z>.55)&(z<.62)][:,:2],0);lat=np.abs((v[:,:2]-c0)@l);fr=(v[:,:2]-c0)@s.dir;c=np.where((z<.54)[:,None],q[3],q[1]);c=np.where(((z>.53)&(z<.845)&(lat<.150+.02*(z>.7)))[:,None],q[0],c);c=np.where(((z>.27)&(z<.56)&(fr>-.03)&(lat<.16))[:,None],q[2],c);col=c[d['F']]
        s.coat=None;F_,U_,Mi_=d['F'],d['U'],d['M'];V_=s.v[0]
        if COATS[0] and not bai and np.random.default_rng(seed+9000).random()<COATS[0]:
            q=np.random.default_rng(seed+9100);m_,z_=zones(name,d);kid='Child' in name;col_=np.array(CC[q.choice(len(CC),p=np.array([x[1] for x in CC])/sum(x[1] for x in CC))][0] if not kid else [(.42,.03,.03),(.50,.32,.03),(.45,.16,.20),(.04,.10,.28),(.30,.40,.42)][int(q.integers(0,5))])*q.uniform(.8,1.25);quilt=0 if q.random()<(.2 if kid else .58) else q.uniform(.052,.090);th=(q.uniform(.020,.036) if quilt else q.uniform(.008,.016))*(.8 if kid else 1);ln=not kid and q.random()<(.40 if 'Female' in name else .22);nv=len(m_);H_=np.ptp(s.v[0][:,2])/1.7
            ct=np.zeros((nv+(CN*CL if ln else 0),4),'f4');ct[:nv,0]=m_;ct[:nv,1]=z_*1.7;ct[:nv,2]=np.maximum(_Z[name]['leg'],_Z[name]['foot']>0);ct[:,3]=1.
            if ln:
                ct[nv:,0]=1.;ct[nv:,1]=np.repeat(np.linspace(.54,.54-.17,CL)*1.7,CN);i=np.arange(CN*CL).reshape(CL,CN)+nv;a_=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);t_=np.concatenate([a_[:,[0,2,1]],a_[:,[0,3,2]]]);bi=next(j for j,m in enumerate(d['mats']) if 'body' in str(m).lower());uu=np.stack([np.tile(np.arange(CN)/CN,CL),np.repeat(np.arange(CL)/CL,CN)],-1)*.3;F_=np.concatenate([F_,t_]);U_=np.concatenate([U_,uu[t_-nv]]);Mi_=np.concatenate([Mi_,np.full(len(t_),bi)])
            s.coat=dict(m=m_,F=d['F'],th=th*H_,ln=ln,hood=q.uniform(.03,.055)*H_ if (quilt and q.random()<.75) or kid else 0.,z=z_,lv=(.53-(q.uniform(.12,.21))*np.linspace(0,1,CL)) if ln else None,nv=nv);M=[m_coat(texname(name,str(x))[0],seed,col_,quilt,y) if 'body' in str(x).lower() else y for x,y in zip(d['mats'],M)];V_=s.wear(s.v[0])
        if s.coat and ROOM[0]:
            q=np.random.default_rng(seed+9200);Z_=_Z[name];v0=s.v[0];H_=np.ptp(v0[:,2])/1.7;x_=v0/H_;fem='Female' in name;kid='Child' in name;zl=Z_['zl'];wv=sum(np.sin(x_@(q.normal(0,1,3)*k_)+q.random()*6.28)/math.sqrt(2.) for k_ in(14.,26.,40.));rm=q.uniform(.35,.85) if fem else q.uniform(.75,1.35);hem=np.clip((.17-zl)/.06,0,1)*np.sin(zl*1.7*2*math.pi/.050+x_@(q.normal(0,1,3)*9.));pt=Z_['leg']*np.interp(zl,[.03,.09,.20,.30,.40,.50],[.026,.026,.021,.014,.012,.004])*(1+.30*wv)*rm+Z_['leg']*.0055*hem*rm;s.coat['pt']=(pt*H_).astype('f4');s.coat['th']=s.coat['th']*(1. if quilt else 1.75);s.coat['m']=s.coat['m']*(1+(1.25 if fem else .35)*np.exp(-((zl-.605)/.055)**2)*(1. if not quilt else .45))*np.clip(.80+.34*wv+(.22*np.abs(np.sin(zl*1.7*math.pi/quilt)) if quilt else 0.),.25,1.6);s.coat['shoe']=[]
            nv0=len(V_);sv=[];sf=[];sh=[];zall=s.v[:,:,2].min()
            for g_ in(1,2):
                ix=np.where(Z_['foot']==g_)[0]
                if len(ix)<12: continue
                A_=s.v[:,ix];zf=A_[:,:,2];i0=int(np.argmin(np.sort(zf,1)[:,:max(4,len(ix)//3)].max(1)+zf.mean(1)*.5));A=A_[i0].astype('f8');lo=A[np.argsort(A[:,2])[:max(6,len(ix)//2)]];c_=A[:,:2].mean(0);_,_,VT=np.linalg.svd(lo[:,:2]-lo[:,:2].mean(0));x=VT[0]*np.sign(VT[0]@s.dir+1e-9);y=np.array([-x[1],x[0]]);u=(A[:,:2]-c_)@x;L=float(np.clip(np.ptp(u)+.012*H_,.19*H_,.30*H_));Y,Fs,So=last(L);y0=np.median((A[:,:2]-c_)@y);Y=np.c_[c_+np.outer(Y[:,0]+u.min()-.004,x)+np.outer(Y[:,1]*(1. if g_==1 else -1.)+y0,y),Y[:,2]+zall]
                if g_==2: Fs=Fs[:,::-1]
                s.coat['shoe'].append((ix,A,Y,A.mean(0)));sf.append(Fs+nv0+sum(len(k_) for k_ in sv));sv.append(Y);sh.append(So)
            if sv:
                M=M+[m_shoe(int(q.choice(len(SHOE),p=[.24,.22,.26,.12,.08,.08])))];nf_=sum(len(k_) for k_ in sf);F_=np.concatenate([F_]+sf);U_=np.concatenate([U_,np.zeros((nf_,3,2),U_.dtype)]);Mi_=np.concatenate([Mi_,np.full(nf_,len(M)-1)]);c2=np.zeros((sum(len(k_) for k_ in sv),4),'f4');c2[:,2]=np.concatenate(sh);c2[:,3]=1.;ct=np.concatenate([ct,c2])
            V_=s.wear(s.v[0])
        s.o=mesh(f'{name}_{seed}',V_,F_,M,uv=U_,fmat=Mi_,smooth=True,**({'col':col} if col is not None else {}))
        if s.coat: a=s.o.data.color_attributes.new('Coat','FLOAT_COLOR','POINT');a.data.foreach_set('color',ct.ravel())
        lo=float(s.v.min());hi=float(s.v.max());s.q=(lo,(hi-lo)/65535);s.v=np.round((s.v-lo)/s.q[1]).astype(np.uint16)     # a crowd of long clips: two bytes a number instead of four
    def wear(s,v):
        """put the padding on: outward along the skin, a hood behind the neck, a skirt to the knee that wraps both legs"""
        k=s.coat;F=k['F'];n=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]]);N=np.stack([np.bincount(F.ravel(),np.repeat(n[:,j],3),len(v)) for j in range(3)],1);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;w=v+N*(k['m']*k['th']+(k['pt'] if 'pt' in k else 0.))[:,None];E_=[]
        for ix,A,Y,c in k.get('shoe',()): R_,t_=rigid(A,v[ix].astype('f8'));E_.append(Y@R_.T+t_);m_=R_@c+t_;w[ix]=m_+(w[ix]-m_)*np.array([.55,.55,.45])
        if k['hood']: h=np.exp(-((k['z']-.845)/.022)**2)*k['m']*np.clip(-(N[:,:2]@s.dir)*1.4,0,1)*k['hood'];w[:,:2]-=s.dir[None]*h[:,None];w[:,2]+=h*.25
        if k['ln']:
            H=np.ptp(v[:,2]);z0=v[:,2].min();a=np.arange(CN)*2*np.pi/CN;u=np.stack([np.cos(a),np.sin(a)],1);zz=(v[:,2]-z0)/H;leg=(_Z[s.n]['leg']>.5) if ROOM[0] else k['z']<.56;R=[];C=[]
            for l in k['lv']:
                q=w[leg&(np.abs(zz-l)<.035)][:,:2]
                if len(q)<6: q=w[leg&(np.abs(zz-l)<.09)][:,:2]
                c=(q.max(0)+q.min(0))/2;C.append(c);R.append(((q-c)@u.T).max(0))
            R=np.array(R);C=np.array(C);R=(R+np.roll(R,1,1)+np.roll(R,-1,1))/3;R[1:]=np.maximum(R[1:],R[:1]*.92);R=R*np.linspace(.96 if ROOM[0] else 1.0,1.05,CL)[:,None]+k['th']*(np.linspace(.3,1.1,CL)[:,None] if ROOM[0] else .9)
            # close the ring to its convex outline: distance along u of the support polygon
            du=np.cos(a[:,None]-a[None]);X=np.stack([np.where(du>.2,R[i][None]/np.maximum(du,.2),9.).min(1) for i in range(CL)]);S=np.concatenate([np.c_[C[i]+u*X[i][:,None],np.full(CN,z0+k['lv'][i]*H)] for i in range(CL)]);w=np.concatenate([w,S])
        if E_: w=np.concatenate([w]+E_)
        return w.astype('f4')
    def v_neck(s,v):
        return np.r_[v[s.ic].mean(0)[:2]*.45+v[s.ih].mean(0)[:2]*.55,v[s.ih][:,2].max()-.265*s.o_h]
    def pts(s,t,ground):
        f=((t+s.t0)*30*(s.rate if s.walk else .9))%(s.nf-1);i=int(f);w=f-i
        if not s.walk:                                                                       # stand-still clips run there and back so there is no jump
            L=2*(s.nf-1);f=((t+s.t0)*s.fps)%L;f=L-f if f>s.nf-1 else f;i=min(int(f),s.nf-2);w=f-i
        v=((s.v[i]*(1-w)+s.v[i+1]*w)*s.q[1]+s.q[0]);v=(s.wear(v) if s.coat else v)*s.k;p,yaw=(s.path(s.speed*t) if s.path else (s.at,s.yaw));
        if s.stoop: v=v.copy();z=v[:,2];h=np.ptp(z);u=np.clip((z-z.min()-.52*h)/(.48*h),0,1);v[:,:2]+=s.dir*(s.stoop*h*.5*u**1.4)[:,None];v[:,2]-=s.stoop*h*.10*u**1.5
        a=yaw-math.atan2(s.dir[1],s.dir[0]);c,q=math.cos(a),math.sin(a);x=v[:,0]*c-v[:,1]*q+p[0];y=v[:,0]*q+v[:,1]*c+p[1];g0=ground(p[0],p[1]);gx=np.clip((ground(p[0]+.4,p[1])-ground(p[0]-.4,p[1]))/.8,-.09,.09);gy=np.clip((ground(p[0],p[1]+.4)-ground(p[0],p[1]-.4))/.8,-.09,.09);w3=np.stack([x,y,v[:,2]+g0+(gx*(x-p[0])+gy*(y-p[1]))*np.clip(1.2-v[:,2],0,1)],1).astype('f4')
        if s.gaze: w3=s.turn(w3,p,yaw,t)
        return w3,p,yaw
    def turn(s,w,p,yaw,t):
        """something flew past: the head goes after it, as far as a neck goes, and comes back when it is gone"""
        A=[]
        for u in(-.42,-.30,-.18,-.06):                                                       # a head has weight: it follows a little late
            c=s.gaze(t+u);d=np.array([c[0]-p[0],c[1]-p[1]]);D_=float(np.hypot(*d));a=(math.atan2(d[1],d[0])-yaw+math.pi)%(2*math.pi)-math.pi;e=math.atan2(c[2]-(w[:,2].max()-.12),max(D_,.8));k=np.clip((s.gz[1]-D_)/6.,0,1)*np.clip((math.radians(s.gz[2])-abs(a))/.45,0,1);k=k*k*(3-2*k);A.append((np.clip(a,-1.,1.)*k,np.clip(e,-.1,.42)*k))
        s.hy,s.hp=np.mean(A,0)*s.gz[0]
        if abs(s.hy)+abs(s.hp)<.01: s.hy=s.hp=0.;return w
        z=w[:,2];lo=z.min();H=np.ptp(z);n0,n1=(.800,.850) if 'Child' in s.n else (.848,.890);k=np.clip(((z-lo)/H-n0)/(n1-n0),0,1);k=k*k*(3-2*k);on=k>0;q=w[on];pv=np.r_[np.median(q[:,:2],0),lo+n0*H];f=np.array([math.cos(yaw),math.sin(yaw)]);k=k[on];pv[:2]-=f*.015
        x=q-pv;u=x[:,0]*f[0]+x[:,1]*f[1];v=-x[:,0]*f[1]+x[:,1]*f[0];b=s.hp*k;u,h=u*np.cos(b)-x[:,2]*np.sin(b),u*np.sin(b)+x[:,2]*np.cos(b);b=s.hy*k;u,v=u*np.cos(b)-v*np.sin(b),u*np.sin(b)+v*np.cos(b);w=w.copy();w[on]=np.stack([pv[0]+u*f[0]-v*f[1],pv[1]+u*f[1]+v*f[0],pv[2]+h],1);return w
    def update(s,t,ground=lambda x,y:0.):
        """limbs keep moving while the shutter is open"""
        a,_,_=s.pts(t-.5/24 if t<0 else max(t-.5/24,0.),ground);b,_,_=s.pts(t+.5/24,ground);morph(s.o,a,b,int(round(t*24)));w3,p,yaw=s.pts(t,ground);s.pos=p
        if getattr(s,'acc',None): carry(s,w3,yaw)
_A={}
def acc_mesh(kind,seed):
    """shared small things people carry"""
    r=np.random.default_rng(seed);k=(kind,seed%6)
    if k in _A: return _A[k]
    pal=[(.05,.055,.06),(.30,.05,.045),(.06,.11,.20),(.42,.36,.27),(.16,.20,.12),(.55,.52,.48)];c=pal[seed%6]
    if kind=='pack':
        from basin import oglb
        o=oglb(['94f5ad','e09c9e','bb89df'][seed%3],h=.46,name='pack');v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=.23;o.data.vertices.foreach_set('co',v.ravel());d=o.data;bpy.data.objects.remove(o);_A[k]=d;return d
    if kind=='purse':                                                                        # a photographed leather bag, dyed four ways
        from basin import oglb
        o=oglb('0732e0',l=.31,name='purse');v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);v[:,2]-=np.ptp(v[:,2])+.02;o.data.vertices.foreach_set('co',v.ravel());d=o.data;bpy.data.objects.remove(o);_A[k]=d;return d
    g=NT(f'acc_{kind}{seed%6}');p=g('NewGeometry').outputs['Position']
    if kind=='parasol':                                                                      # eight ribs, cloth sagging between them, thin shaft
        n,m=48,9;a=np.arange(n)*2*np.pi/n;q=np.linspace(0,1,m);V=[];R_=.50
        for t in q: rib=np.abs(np.cos(4*a))**.6;rr=R_*t*(1-.035*(1-rib)*t);V.append(np.stack([rr*np.cos(a),rr*np.sin(a),.24*(1-t**1.9)-.035*(1-rib)*t],1))
        V=np.concatenate(V);i=np.arange(n*m).reshape(m,n);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);w=.006;S=np.array([[x*w,y*w,z] for z in(-.62,.27) for x,y in((1,0),(0,1),(-1,0),(0,-1))]);SF=np.array([[j,(j+1)%4,4+(j+1)%4,4+j] for j in range(4)])+len(V);pc=[(.62,.55,.42),(.45,.10,.12),(.10,.16,.34),(.60,.36,.40),(.07,.07,.08),(.30,.42,.40)][seed%6];b=g('BsdfPrincipled',Base_Color=pc,Roughness=.7);t=g('BsdfTranslucent',Color=pc);x=g('MixShader');x.inputs[0].default_value=.35;g.put(x.inputs[1],b);g.put(x.inputs[2],t);o=mesh('parasol',np.concatenate([V,S]),np.concatenate([F,SF]),[g.done(x)],smooth=True)
    elif kind=='hat':
        n=28;a=np.arange(n)*2*np.pi/n;V=[];pr=[(.185,-.035),(.17,-.018),(.105,.0),(.098,.05),(.088,.085),(.05,.105),(0,.108)] if seed%2 else [(.165,-.06),(.13,-.02),(.102,.0),(.096,.055),(.07,.085),(0,.09)]
        for R_,z in pr: V.append(np.stack([R_*np.cos(a)*1.02,R_*np.sin(a)*.90,z+.012*np.sin(2*a+seed)*(R_>.12)],1))
        V=np.concatenate(V);i=np.arange(len(V)).reshape(-1,n);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);hc=[(.50,.40,.24),(.46,.38,.25),(.06,.06,.065),(.58,.54,.46),(.12,.14,.18),(.45,.30,.20)][seed%6];o=mesh('hat',V,F,[g.done(g('BsdfPrincipled',Base_Color=g.mix(g.noise(p,60.,3),tuple(q*.8 for q in hc),hc),Roughness=.9))],smooth=True)
    elif kind=='baihat':                                                                     # crescent of white down over an embroidered band, one long white tassel on the left
        n=26;a=np.linspace(0,2*np.pi,n,endpoint=False);V=[];F=[];FM=[]
        def add(P,q,m): i0=sum(len(x) for x in V);V.append(P);F.extend((q+i0).tolist());FM.extend([m]*len(q))
        B=np.concatenate([np.stack([R_*np.cos(a),R_*.92*np.sin(a),np.full(n,z)+.020*np.cos(a-math.pi*1.5)],1) for R_,z in((.092,-.022),(.099,-.004),(.099,.026),(.088,.058),(.0,.088))]);i=np.arange(len(B)).reshape(-1,n);add(B,np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4),0)
        b=np.linspace(-1.25,1.25,15);k=8;e=np.arange(k)*2*np.pi/k;rr=.021*np.cos(b/1.25*1.35)**.5+.004;P=np.concatenate([np.stack([(.100+rr[j]*np.cos(e))*math.sin(b[j]),-.030-.018*math.cos(b[j])+rr[j]*np.sin(e),.012+(.100+rr[j]*np.cos(e))*math.cos(b[j])],1) for j in range(15)])*(1+r.normal(0,.012,(15*k,1)));i=np.arange(15*k).reshape(15,k);add(P,np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4),1)
        t=np.linspace(0,1,8);P=np.concatenate([np.stack([np.r_[1,1]*(.102+.02*q),np.r_[-.012,.012]*(1+1.2*q),np.r_[1,1]*(.03-.36*q)],1) for q in t]);i=np.arange(16).reshape(8,2);add(P,np.stack([i[:-1,0],i[:-1,1],i[1:,1],i[1:,0]],-1),1)
        w=NT('baiwhite');pw=w('NewGeometry').outputs['Position'];mw=w.done(w('BsdfPrincipled',Base_Color=(.82,.82,.80),Roughness=.95));u=g('SeparateXYZ',Vector=g('TexCoord').outputs['Object']);fl=g('TexVoronoi',Vector=g('TexCoord').outputs['Object'],Scale=62.);cc=g.mix(g.ramp(fl.outputs['Distance'],.28,.36),g.mix(g('SeparateColor',i0=fl.outputs['Color']).outputs[0],(.62,.05,.10),(.80,.42,.12)),(.72,.05,.08) if seed%2 else (.10,.30,.42));o=mesh('baihat',np.concatenate(V),np.array(F),[g.done(g('BsdfPrincipled',Base_Color=cc,Roughness=.85)),mw],fmat=np.array(FM),smooth=True)
    elif kind=='scarf':                                                                      # an older villager's wound cloth
        n=26;a=np.arange(n)*2*np.pi/n;V=np.concatenate([np.stack([R_*np.cos(a)*1.0*(1+.03*np.sin(3*a+seed)),R_*np.sin(a)*.98,z+.012*np.sin(2*a+seed)],1) for R_,z in((.088,-.036),(.098,-.022),(.102,.006),(.099,.040),(.086,.068),(.054,.090),(0,.098))]);i=np.arange(len(V)).reshape(-1,n);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);hc=[(.035,.05,.12),(.05,.09,.19),(.03,.03,.04)][seed%3];o=mesh('scarf',V,F,[g.done(g('BsdfPrincipled',Base_Color=g.mix(g.noise(p,40.,4),tuple(q*.6 for q in hc),tuple(q*1.3 for q in hc)),Roughness=.95))],smooth=True)
    elif kind=='beanie':                                                                     # knitted cap, turned up at the edge
        n=26;a=np.arange(n)*2*np.pi/n;V=np.concatenate([np.stack([R_*np.cos(a)*1.02,R_*np.sin(a)*.97,z+.004*np.sin(2*a+seed)],1) for R_,z in((.094,-.040),(.104,-.036),(.106,-.004),(.100,.004),(.099,.034),(.086,.068),(.060,.094),(.026,.108),(0,.112))]);i=np.arange(len(V)).reshape(-1,n);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);hc=[(.02,.02,.022),(.32,.30,.27),(.28,.03,.03),(.05,.08,.14),(.36,.25,.13),(.12,.12,.12)][seed%6];ob=g('TexCoord').outputs['Object'];z_=g('SeparateXYZ',Vector=ob);rb=g.math('SINE',g.math('MULTIPLY',g.math('ARCTAN2',z_.outputs[1],z_.outputs[0]),40.));o=mesh('beanie',V,F,[g.done(g('BsdfPrincipled',Base_Color=g.mix(g.ramp(rb,-.8,.6),tuple(q*.55 for q in hc),tuple(q*1.1 for q in hc)),Roughness=.97,Normal=g.bump(rb,.0025)))],smooth=True)
    elif kind=='muffler':                                                                    # a scarf wound once, one end hanging
        n,m=26,10;a=np.arange(n)*2*np.pi/n;e=np.arange(m)*2*np.pi/m;V=[]
        for q in a: rr=.030*(1+.18*math.sin(3*q+seed)+.10*math.sin(7*q));V.append(np.stack([(.076+rr*np.cos(e))*math.cos(q),(.084+rr*np.cos(e))*math.sin(q),1.35*rr*np.sin(e)-.018*math.sin(q)],1))
        V=np.concatenate(V);i=np.arange(n*m).reshape(n,m);F=np.stack([i,np.roll(i,-1,0),np.roll(np.roll(i,-1,0),-1,1),np.roll(i,-1,1)],-1).reshape(-1,4);t=np.linspace(0,1,7);E=np.concatenate([np.stack([np.array([-.03,.045])+.012*math.sin(5*q),np.array([-.112,-.118])-.020*math.sin(2.6*q),np.full(2,-.01-.30*q)],1) for q in t]);j=np.arange(14).reshape(7,2)+n*m;F=np.concatenate([F,np.stack([j[:-1,0],j[:-1,1],j[1:,1],j[1:,0]],-1)]);V=np.concatenate([V,E]);hc=[(.30,.02,.025),(.45,.42,.37),(.05,.05,.055),(.24,.17,.10),(.08,.12,.22),(.38,.26,.05)][seed%6];o=mesh('muffler',V,F,[g.done(g('BsdfPrincipled',Base_Color=g.mix(g.noise(p,55.,4),tuple(q*.6 for q in hc),tuple(q*1.2 for q in hc)),Roughness=.95))],smooth=True)
    elif kind=='basket':                                                                     # split-bamboo back basket, greens on top
        n=30;a=np.arange(n)*2*np.pi/n;V=[];
        for R_,z in((.10,-.22),(.125,-.20),(.150,-.05),(.180,.12),(.198,.215),(.206,.225),(.190,.222),(.150,.14)): V.append(np.stack([R_*np.cos(a),R_*np.sin(a)*.82,np.full(n,z)],1))
        V=np.concatenate(V);i=np.arange(len(V)).reshape(-1,n);F=np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4);ob=g('TexCoord').outputs['Object'];z_=g('SeparateXYZ',Vector=ob);an=g.math('ARCTAN2',z_.outputs[1],z_.outputs[0]);wv=g.math('MULTIPLY',g.math('SINE',g.math('MULTIPLY',an,34.)),g.math('SINE',g.math('MULTIPLY',z_.outputs[2],260.)));bc=g.mix(g.ramp(wv,-.6,.7),(.12,.085,.045),(.42,.32,.18));m0=g.done(g('BsdfPrincipled',Base_Color=bc,Roughness=.8,Normal=g.bump(wv,.004)));k=70;A=r.random(k)*6.28;R_=.16*np.sqrt(r.random(k));c=np.stack([R_*np.cos(A),R_*np.sin(A)*.8,.17+.05*r.random(k)],1);d=r.normal(0,1,(k,3))*np.array([.10,.10,.05])+np.array([0,0,.10]);w_=np.cross(d,[0,0,1.]);w_/=np.linalg.norm(w_,axis=1,keepdims=True).clip(1e-6);w_*=.028;L=np.stack([c-w_*.4,c+d*.5-w_,c+d,c+d*.5+w_],1).reshape(-1,3);h=NT('greens');m1=h.done(h('BsdfPrincipled',Base_Color=h.mix(h.noise(h('NewGeometry').outputs['Position'],14.,2),(.05,.12,.02),(.22,.34,.10)),Roughness=.6));o=mesh('basket',np.concatenate([V,L]),np.concatenate([F,np.arange(4*k).reshape(-1,4)+len(V)]),[m0,m1],fmat=np.r_[np.zeros(len(F),int),np.ones(k,int)],smooth=True)
    else:                                                                                    # shoulder tote / shopping bag
        V=np.array([(-.15,-.05,-.34),(.15,-.05,-.34),(.15,.05,-.34),(-.15,.05,-.34),(-.17,-.03,0),(.17,-.03,0),(.17,.03,0),(-.17,.03,0),(-.07,0,.0),(-.055,0,.0),(-.02,0,.30),(-.03,0,.32),(.07,0,.0),(.055,0,.0),(.02,0,.30),(.03,0,.32)],float);V[8:,2]*=.5 if ROOM[0] else 1.;V[:8]*=(.82,1.25,.80) if ROOM[0] else (1.,1.,1.);V[:8]*=(1,1,1) if seed%3 else (.72,.9,.8);F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(0,3,2,1),(8,9,10,11),(12,13,14,15)];tc=[(.55,.50,.40),(.62,.62,.60),(.10,.12,.25),(.40,.12,.10),(.05,.05,.05),(.35,.42,.30)][seed%6];o=mesh('tote',V,F,[g.done(g('BsdfPrincipled',Base_Color=tc,Roughness=.8))])
    d=o.data;bpy.data.objects.remove(o);_A[k]=d;return d
def dress(P,seed):
    """give a walking or standing person things to carry"""
    r=np.random.default_rng(seed);kid='Child' in P.n;fem='Female' in P.n;P.acc=[];v=P.v[0]*P.q[1]+P.q[0];z=v[:,2];H=np.ptp(z);c=np.hypot(v[:,0],v[:,1]-0)<.16;P.ic=np.where((z>z.min()+.70*H)&(z<z.min()+.78*H)&c)[0];P.ih=np.where(z>z.min()+.965*H)[0];P.o_h=H*P.k/1.7
    def put(kind): d=acc_mesh(kind,int(r.integers(0,60)));o=bpy.data.objects.new(kind,d);bpy.context.scene.collection.objects.link(o);P.acc.append((kind,o,r.choice([-1,1]),r.normal(0,1,3)))
    if len(P.ic)<5: return P
    if P.bai=='young': put('baihat');return put('tote') or P if r.random()<.4 else P
    if P.bai=='old':
        put('scarf')
        if r.random()<.75: put('basket')
        return P
    if r.random()<(.30 if not kid else .5): put('pack')
    elif r.random()<.40 and not kid: put('tote')
    q=r.random()
    if q<(.20 if fem else .03) and not kid: put('parasol')
    elif q<(.45 if fem else .30): put('beanie' if COATS[0] and (r.random()<.55 or (ROOM[0] and kid)) else 'hat')
    if COATS[0] and r.random()<(.38 if fem else .16): put('muffler')
    return P
def carry(P,v,a):
    """v: posed body in world metres, a: heading"""
    c=v[P.ic].mean(0);h=v[P.ih].mean(0);top=v[P.ih][:,2].max();d=np.array([math.cos(a),math.sin(a)]);l=np.array([-d[1],d[0]])
    for kind,o,sd,j in P.acc:
        if kind=='pack': q=np.r_[c[:2]-d*.215,c[2]-.02];e=(.10+.02*j[0],0,a+math.pi/2)
        elif kind in('tote','purse') and ROOM[0] and len(_Z.get(P.n,{}).get('hand',[[],[]])[0 if sd>0 else 1])>5: ix=_Z[P.n]['hand'][0 if sd>0 else 1];hp=v[ix];q=np.r_[hp[:,:2].mean(0),hp[:,2].min()+.02-.17];e=(.05*j[1],.06*j[0],a+math.pi/2+.25*j[2])
        elif kind in('tote','purse'): q=np.r_[c[:2]+l*sd*.25-d*.02,c[2]-.32];e=(0,.05*j[0],a)
        elif kind=='basket': q=np.r_[c[:2]-d*.29,c[2]-.10];e=(.09+.02*j[0],0,a+math.pi/2)
        elif kind=='muffler': q=np.r_[P.v_neck(v)];e=(0,0,a+math.pi/2)
        elif kind in('baihat','scarf','beanie'): q=np.r_[h[:2]-d*.004,top-.086];e=(-P.hp,0,a+math.pi/2+P.hy)
        elif kind=='hat': q=np.r_[h[:2]-d*.005,top-.092];e=(-P.hp,0,a+math.pi/2+P.hy)
        else: q=np.r_[h[:2]+l*sd*.13+d*.04,top+.12+.03*j[0]];e=(.10*j[1],.12*j[2]-.12*sd,a)
        o.location=q;o.rotation_euler=e
def line(a,b,wob=.12,seed=0):
    a,b=np.array(a,float),np.array(b,float);d=(b-a)/np.linalg.norm(b-a);n=np.array([-d[1],d[0]]);ph=seed*1.7
    def f(s): o=wob*(math.sin(s*.31+ph)+.5*math.sin(s*.73+2*ph));do=wob*(.31*math.cos(s*.31+ph)+.36*math.cos(s*.73+2*ph));return a+d*s+n*o,math.atan2(d[1]+n[1]*do,d[0]+n[0]*do)
    return f
ALL=[n for n in sorted(os.path.basename(f)[:-4] for f in glob.glob(PD+'npz/*.npz')) if n not in('Female_Adult_12','Female_Adult_07','Female_Adult_13')]

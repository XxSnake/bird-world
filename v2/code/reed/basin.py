"""basin.py - the Dali basin from measured data: Copernicus heights, Sentinel-2 colour, 152k real footprints, real roads."""
import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/reed')
from lib import *
import cv2,shapely
G=R+'geo/';GX,GY,GZ=615949.53,2842661.75,2029.7;X0,Y1=600000-GX,2872000-GY;LAKE=1965.3-GZ
dem=np.load(G+'dem20.npy')-GZ;alb=np.load(G+'albedo.npy');ndv=np.load(G+'ndvi.npy').astype('f4')
def bil(a,x,y,res):
    x=np.asarray(x,'f8');sh=x.shape;c=((x-X0)/res-.5).ravel();r=((Y1-np.asarray(y,'f8'))/res-.5).ravel();n=len(c);w=4096;m=-(-n//w)*w if n else w;p=lambda q:np.pad(q,(0,m-n)).astype('f4').reshape(-1,w);C,Rr=p(c),p(r);o=[]
    for k in range(0,len(C),16000): o.append(cv2.remap(a.astype('f4'),C[k:k+16000],Rr[k:k+16000],cv2.INTER_CUBIC if a.ndim==2 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    return np.concatenate(o).reshape((m,)+a.shape[2:])[:n].reshape(sh+a.shape[2:])
lakesd=np.load(G+'lakesd.npy')
def ground(x,y):
    z=bil(dem,x,y,20.);d=bil(lakesd,x,y,10.);dry=np.maximum(z,LAKE+.25+np.clip(d,0,400)*.012);sh=np.where(d>0,LAKE-.25+np.clip(d,0,40)*.035,LAKE-.25+np.maximum(d,-60)*.06);t=np.clip((d-10)/60,0,1);return np.where(d<=10,sh,sh*(1-t)+dry*t)
def terrain(mat,box,step,name,hole=None):
    x=np.arange(box[0],box[2]+.1,step);y=np.arange(box[1],box[3]+.1,step);X,Y=np.meshgrid(x,y);Z=ground(X.ravel(),Y.ravel()).reshape(X.shape);w=len(x);h=len(y)
    i=np.arange(w*h).reshape(h,w);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    if hole:
        cx=(X[:-1,:-1]+step/2).ravel();cy=(Y[:-1,:-1]+step/2).ravel();f=f[~((cx>hole[0])&(cx<hole[2])&(cy>hole[1])&(cy<hole[3]))]
    P=np.stack([X.ravel(),Y.ravel(),Z.ravel()],1);uv=np.stack([(P[:,0]-X0)/34000,1-(Y1-P[:,1])/46000],1)[f];return mesh(name,P,f,mat,uv=uv,smooth=True)
CV=[(.65,.72,.62),(1.3,1.24,1.2),1.6]                                                    # how much one crown differs from the next, how high it stands
def m_ground():
    os.makedirs(G+'tex',exist_ok=True);p=G+'tex/albedo.png'
    if not os.path.exists(p):
        a=np.clip(alb.astype('f4'),0,1);s=np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055);cv2.imwrite(p,(s*65535).astype('u2')[...,::-1]);cv2.imwrite(G+'tex/ndvi.png',(np.clip(ndv,0,1)*65535).astype('u2'))
    g=NT('ground');uv=g('TexCoord').outputs['UV'];pos=g('NewGeometry').outputs['Position']
    im=g('TexImage',_set={'image':bpy.data.images.load(p[:-4]+'8.png' if LEAN else p),'interpolation':'Cubic'},Vector=uv);nv=bpy.data.images.load(G+('tex/ndvi8.png' if LEAN else 'tex/ndvi.png'));nv.colorspace_settings.name='Non-Color';nd=g('TexImage',_set={'image':nv,'interpolation':'Cubic'},Vector=uv)
    z=g('SeparateXYZ',Vector=pos).outputs['Z'];forest=g.math('MULTIPLY',g.ramp(nd.outputs[0],.5,.72),g.ramp(z,70,170))
    vo=g('TexVoronoi',Vector=pos,Scale=1/7.5,Randomness=1.);crown=g.math('SUBTRACT',1.,vo.outputs['Distance']);big=g.noise(pos,1/60,5);fine=g.noise(pos,1/3.,6,.6);soil=g.noise(pos,1/14,8,.62)
    var=g.mix(1.,g.mix(g.ramp(big,.3,.7),(.72,.80,.70),(1.25,1.16,1.12)),g.mix(vo.outputs['Color'],CV[0],CV[1]),'MULTIPLY')
    cf=g.mix(1.,im.outputs[0],var,'MULTIPLY');cg=g.mix(1.,im.outputs[0],g.mix(g.ramp(soil,.3,.7),(.74,.74,.74),(1.24,1.23,1.2)),'MULTIPLY');c=g.mix(forest,cg,cf)
    # narrow family strips on the fields between town and lake: winter wheat, broad beans, fallow earth, straw
    q=g('SeparateXYZ',Vector=pos);M=g.math;ca,sa=math.cos(.384),math.sin(.384);fu=M('ADD',M('MULTIPLY',q.outputs[0],ca/61.),M('MULTIPLY',q.outputs[1],sa/61.));fv=M('ADD',M('MULTIPLY',q.outputs[0],-sa/10.5),M('MULTIPLY',q.outputs[1],ca/10.5));fv=M('ADD',fv,M('MULTIPLY',g.noise(pos,1/220,2),2.4));w1=g('TexWhiteNoise',_set={'noise_dimensions':'3D'},Vector=g('CombineXYZ',X=M('FLOOR',M('ADD',fu,M('MULTIPLY',g('TexWhiteNoise',_set={'noise_dimensions':'1D'},W=M('FLOOR',M('MULTIPLY',fv,.2))).outputs[0],3.))),Y=M('FLOOR',fv),Z=0.));wv=w1.outputs[0];crop=g.mix(g.ramp(wv,.30,.34),(.060,.105,.028),(.105,.120,.042));crop=g.mix(g.ramp(wv,.52,.55),crop,(.165,.118,.076));crop=g.mix(g.ramp(wv,.74,.77),crop,(.235,.190,.105));crop=g.mix(g.ramp(wv,.90,.92),crop,(.090,.082,.060));edge=M('MAXIMUM',M('LESS_THAN',M('FRACT',fv),.05),M('LESS_THAN',M('FRACT',fu),.012));crop=g.mix(M('MULTIPLY',edge,.6),crop,(.12,.12,.055));fm=M('MULTIPLY',M('MULTIPLY',g.ramp(nd.outputs[0],.20,.32),M('SUBTRACT',1.,g.ramp(z,70,130))),.62);c=g.mix(fm,c,crop)
    if GULLY[0]:
        crease(0.,0.);p2=G+'tex/crease.png';cv2.imwrite(p2,((np.clip(_cr[0],-1.6,1.6)/3.2+.5)*65535).astype('u2'));H_,W_=_cr[0].shape;ic=bpy.data.images.load(p2);ic.colorspace_settings.name='Non-Color';qv=g('SeparateXYZ',Vector=pos).outputs;cv_=g('CombineXYZ',X=g.math('DIVIDE',g.math('SUBTRACT',qv[0],X0),20.*W_),Y=g.math('SUBTRACT',1.,g.math('DIVIDE',g.math('SUBTRACT',Y1,qv[1]),20.*H_)),Z=0.);cz=g('TexImage',_set={'image':ic,'interpolation':'Cubic'},Vector=cv_).outputs[0]
        c0=c;up=g.ramp(z,90,200);c=g.mix(up,c,g.mix(1.,c,g.mix(g.ramp(cz,.26,.76),(1.14,.91,.76),(.43,.50,.50)),'MULTIPLY'));c=g('HueSaturation',Color=c,Saturation=.86,Value=.96).outputs[0];l_=g('RGBToBW',Color=im.outputs[0]).outputs[0];st_=g.mix(1.,g.mix(g.noise(pos,1/130,5,.6),(1.30,1.06,.62),(1.02,1.0,.60)),g('CombineXYZ',X=l_,Y=l_,Z=l_),'MULTIPLY');c=g.mix(M('MULTIPLY',M('MULTIPLY',g.ramp(l_,.040,.080),up),.72),c,st_)
        bl_=M('ADD',g('SeparateColor',i0=c0).outputs[2],M('ADD',M('MULTIPLY',M('SUBTRACT',g.noise(pos,1/38,7,.70),.5),.55),M('MULTIPLY',M('SUBTRACT',cz,.5),.34)));c=g.mix(g.ramp(bl_,.235,.285),c,c0)      # december: the open slopes are straw and olive, not spring green
        rk_=g.math('MULTIPLY',g.math('MULTIPLY',g.ramp(g.noise(pos,1/85,6,.66),.60,.68),g.math('SUBTRACT',1.,g.ramp(cz,.36,.52))),up);c=g.mix(g.math('MULTIPLY',rk_,.75),c,(.20,.185,.155))
        tr_=g.math('ABSOLUTE',g.math('SUBTRACT',z,g.math('ADD',570.,g.math('MULTIPLY',g.math('SUBTRACT',g.noise(pos,1/900,2),.5),70.))));c=g.mix(g.math('MULTIPLY',g.math('LESS_THAN',tr_,2.6),.9 if not WALLD[0] else .30),c,(.36,.33,.27))
    dm=None
    if WALLD[0]:                                                                             # the wall of Cangshan nearer than its measured posts: gullies the rain has cut (tools/erode.py), pine stands and scrub, snow that stays in the hollows and is blown off the ribs
        qv=g('SeparateXYZ',Vector=pos).outputs;wv_=g('CombineXYZ',X=M('MULTIPLY',M('ADD',qv[0],9000.),1/8000.),Y=M('MULTIPLY',M('ADD',qv[1],7000.),1/16000.),Z=0.);T=[]
        for f_ in('mt_d','mt_c'): i_=bpy.data.images.load(G+f'tex/{f_}.png');i_.colorspace_settings.name='Non-Color';T.append(g('TexImage',_set={'image':i_,'interpolation':'Cubic','extension':'CLIP'},Vector=wv_).outputs[0])
        inb=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('ADD',qv[0],5000.)),3990.),M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',qv[1],1000.)),7990.));on=M('MULTIPLY',inb,g.ramp(z,60,170));dm=M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',T[0],.5),40.*WALLD[0]),on);cr_=T[1]
        st1=M('ADD',M('MULTIPLY',g.noise(pos,1/46.,6,.68,.5),.62),M('MULTIPLY',g.noise(pos,1/210.,5,.62,.4),.38));st2=g.noise(g.scale(pos,(1.,1.,.4)),1/17.,4,.62);pine=g.ramp(M('ADD',M('ADD',st1,M('MULTIPLY',M('SUBTRACT',cr_,.5),.55)),M('MULTIPLY',M('SUBTRACT',st2,.5),.35)),.475,.535);pine=M('MULTIPLY',pine,g.ramp(z,1750,1350,0.,1.))
        ca_=g.mix(1.,c,g.mix(g.ramp(cr_,.32,.70),(1.62,1.40,1.12),(.26,.31,.33)),'MULTIPLY');ca_=g.mix(M('MULTIPLY',pine,.90),g.mix(1.,ca_,(1.66,1.30,.98),'MULTIPLY'),g.mix(1.,ca_,g.mix(vo.outputs['Color'],(.20,.30,.25),(.55,.66,.50)),'MULTIPLY'))
        if SPOTS[0]:                                                                         # white spots half way up are bare meadows and quarries the satellite saw glaring: soil, not snow
            lm_=g('RGBToBW',Color=c0).outputs[0];c0=g.mix(M('MULTIPLY',g.ramp(lm_,.13,.20),g.ramp(z,1720,1520,0.,1.)),c0,(.085,.080,.066));lm_=g('RGBToBW',Color=ca_).outputs[0];ca_=g.mix(M('MULTIPLY',g.ramp(lm_,.10,.17),g.ramp(z,1720,1520,0.,1.)),ca_,(.085,.080,.066))
        sn=M('ADD',g('SeparateColor',i0=c0).outputs[2],M('ADD',M('MULTIPLY',M('SUBTRACT',cr_,.5),.62),M('MULTIPLY',M('SUBTRACT',g.noise(pos,1/26,6,.70),.5),.34)));sm=M('MULTIPLY',g.ramp(sn,.30,.36),g.ramp(z,*((1450,1700) if SPOTS[0] else (1050,1300))));ca_=g.mix(M('MULTIPLY',g.ramp(z,1050,1350),.85),ca_,g.mix(g.noise(pos,1/33,6,.68),(.075,.072,.068),(.20,.185,.16)));ca_=g.mix(sm,ca_,(.70,.73,.78))
        if SPOTS[0]: ca_=g.mix(g.ramp(z,1720,1520,0.,1.),ca_,g.mix(1.,ca_,g.mix(g.noise(pos,1/140,4,.6),(.016,.021,.016),(.046,.044,.032)),'DARKEN'))      # shoulders that catch the sun from behind are pine wood, not bare ground
        c=g.mix(on,c,ca_)
    h=g.math('ADD',g.math('MULTIPLY',g.math('MULTIPLY',crown,CV[2]),forest),g.math('ADD',g.math('MULTIPLY',fine,1.6),g.math('MULTIPLY',big,14.)))
    if dm is not None: h=g.math('ADD',h,dm)
    b=g('BsdfPrincipled',Base_Color=c,Roughness=.92,Normal=g.bump(h,1.));b.inputs['Specular IOR Level'].default_value=.18 if not SPOTS[0] else 0.;return g.done(b)
def m_water(rough=.07):
    g=NT('water');p=g('NewGeometry').outputs['Position'];a=g.noise(g.scale(p,(1/9,1/5,1)),1.,6,.62,.6);b=g.noise(g.scale(p,(1/1.6,1/.9,1)),1.,4,.6,.4);w=g.ramp(g.noise(p,1/420,4,.55,1.2),.36,.66,.25,1.)
    h=g.math('MULTIPLY',g.math('ADD',g.math('MULTIPLY',a,.55),g.math('MULTIPLY',b,.10)),w)
    s=g('BsdfPrincipled',Base_Color=(.012,.040,.038),Roughness=rough,IOR=1.33,Normal=g.bump(h,1.,1.));return g.done(s)
def m_roof():
    """grey clay tile: barrel rows run down the slope (u across, v down, metres)"""
    g=NT('tile');uv=g('TexCoord').outputs['UV'];s=g('SeparateXYZ',Vector=uv);u,v=s.outputs[0],s.outputs[1];p=g('NewGeometry').outputs['Position'];c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]
    row=g.math('ABSOLUTE',g.math('SINE',g.math('MULTIPLY',u,math.pi/.24)));crs=g.math('FRACT',g.math('MULTIPLY',v,1/.17));n1=g.noise(p,.45,6,.6);n2=g.noise(g.scale(uv,(3.2,.22,1)),1.,5,.6);n3=g.noise(p,9.,3)
    col=g.mix(1.,c,g.mix(g.ramp(n1,.3,.72),(.55,.56,.58),(1.35,1.32,1.24)),'MULTIPLY');col=g.mix(g.ramp(n2,.52,.8,0,.6),col,(.035,.034,.030));col=g.mix(g.ramp(n3,.6,.75,0,.4),col,(.20,.19,.165));col=g.mix(g.ramp(row,.0,.5,.62,0),col,(.022,.022,.022))
    h=g.math('ADD',g.math('MULTIPLY',row,.055),g.math('MULTIPLY',crs,.014));b=g('BsdfPrincipled',Base_Color=col,Roughness=.86,Normal=g.bump(h,1.));return g.done(b)
def m_wall():
    """lime plaster over a stone plinth; every house has its own window rhythm (alpha of the colour layer), painted band below the eaves"""
    g=NT('wall');uv=g('TexCoord').outputs['UV'];p=g('NewGeometry').outputs['Position'];s=g('SeparateXYZ',Vector=uv);u,v=s.outputs[0],s.outputs[1];vc=g('VertexColor',_set={'layer_name':'Col'});c,r=vc.outputs[0],vc.outputs[1]
    M=g.math;n=g.noise(p,.5,6,.62);st=g.noise(g.scale(uv,(2.4,.16,1)),1.,5,.62);r2=M('FRACT',M('MULTIPLY',r,7.31));r3=M('FRACT',M('MULTIPLY',r,23.7));su=M('ADD',2.1,M('MULTIPLY',r2,2.3));sv=2.72;U=M('DIVIDE',u,su);Vv=M('DIVIDE',v,sv);fu,fv=M('FRACT',U),M('FRACT',Vv)
    cell=g('TexWhiteNoise',_set={'noise_dimensions':'3D'},Vector=g('CombineXYZ',X=M('FLOOR',U),Y=M('FLOOR',Vv),Z=M('MULTIPLY',r,91.)));cv=cell.outputs[0];cs=g('SeparateColor',i0=cell.outputs[1])
    hw=M('ADD',M('MULTIPLY',.13,1.),M('MULTIPLY',r3,.24));jit=M('ADD',.5,M('MULTIPLY',M('SUBTRACT',cs.outputs[0],.5),.16));du=M('ABSOLUTE',M('SUBTRACT',fu,jit));dv=M('ABSOLUTE',M('SUBTRACT',fv,.56));hh=M('ADD',.19,M('MULTIPLY',r2,.10))
    AND=lambda a,b:M('MULTIPLY',a,b);LT=lambda a,b:M('LESS_THAN',a,b);has=M('GREATER_THAN',cv,M('ADD',.18,M('MULTIPLY',r3,.45)));win=AND(AND(LT(du,hw),LT(dv,hh)),has);fr=AND(AND(LT(du,M('ADD',hw,.022)),LT(dv,M('ADD',hh,.022))),has);mu=AND(win,M('MAXIMUM',LT(du,.012),LT(M('ABSOLUTE',M('SUBTRACT',dv,M('MULTIPLY',hh,.45))),.010)))
    col=g.mix(1.,c,g.mix(g.ramp(n,.3,.7),(.70,.69,.66),(1.05,1.04,1.02)),'MULTIPLY');col=g.mix(g.ramp(st,.46,.78,0,.62),col,(.17,.155,.135));pl=g.math('MULTIPLY',LT(v,M('ADD',.5,M('MULTIPLY',r2,.7))),M('GREATER_THAN',v,-9.));col=g.mix(M('MULTIPLY',pl,.8),col,g.mix(g.noise(p,2.2,4),(.10,.095,.088),(.24,.225,.20)))
    glass=g.mix(M('POWER',cs.outputs[1],3.),(.020,.024,.030),(.34,.31,.27));tone=g.mix(LT(r,.45),(.42,.42,.41),(.13,.075,.045));col=g.mix(fr,col,tone);col=g.mix(win,col,glass);col=g.mix(M('MULTIPLY',mu,.9),col,tone)
    sill=AND(AND(LT(du,M('ADD',hw,.05)),LT(M('ABSOLUTE',M('SUBTRACT',dv,M('ADD',hh,.035))),.02)),has);h=M('SUBTRACT',M('MULTIPLY',sill,.06),M('MULTIPLY',win,.10));b=g('BsdfPrincipled',Base_Color=col,Roughness=M('SUBTRACT',.86,M('MULTIPLY',M('SUBTRACT',win,mu),.72)),Normal=g.bump(h,1.,.6));return g.done(b)
def m_flat():
    g=NT('slab');p=g('NewGeometry').outputs['Position'];c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];n=g.noise(p,.35,7,.66);m=g.noise(p,2.6,5,.6)
    col=g.mix(1.,c,g.mix(g.ramp(n,.3,.7),(.48,.47,.46),(1.25,1.22,1.18)),'MULTIPLY');col=g.mix(g.ramp(m,.58,.72,0,.45),col,(.05,.047,.042));b=g('BsdfPrincipled',Base_Color=col,Roughness=.9);return g.done(b)
WALL=1.                                                    # how white the walls are, over the default mixture (lime-washed villages: 1.5)
WALLD=[0.]                                                 # how deep the rain has cut the mountain wall (1: as tools/erode.py leaves it)
SPOTS=[0.]                                                 # 1: no white spots on the slopes under the snow line
GULLY=[False]                                              # the mountain as a drone sees it: wet dark creases, thin ridges, the walkers' path half way up
_cr=[]
def crease(x,y):
    """how far a spot lies below its surroundings, -1 on a rib .. 1 in a gully, from the measured heights"""
    if not _cr: d=dem.astype('f4');_cr.append(np.clip((cv2.GaussianBlur(d,(0,0),4.5)-d)/11,-1,1)+.6*np.clip((cv2.GaussianBlur(d,(0,0),1.6)-d)/3.5,-1,1))
    return bil(_cr[0],x,y,20.)
MIXED=[False]                                              # roofs and walls of many ages, as a town seen from the air has them
quiet=lambda x,y:(x>-1420)&(x<-640)&(y>930)&(y<1620)      # temple park: no tall houses among the pagodas
def buildings(cx,cy,rad,seed=4,skip=None):
    """real rectangles -> gable roofs along their long side, or concrete slabs with parapet; tones follow the satellite"""
    g=shapely.from_wkb(np.load(G+'b_wkb.npy',allow_pickle=True));c=shapely.centroid(g);x,y=shapely.get_x(c),shapely.get_y(c);k=np.hypot(x-cx,y-cy)<rad;g=g[k];x=x[k];y=y[k];area=shapely.area(g);r=shapely.minimum_rotated_rectangle(g)
    k=(area>9)&(shapely.get_type_id(r)==3);g,x,y,area,r=g[k],x[k],y[k],area[k],r[k];q=shapely.get_coordinates(r).reshape(-1,5,2)[:,:4];rng=np.random.default_rng(seed)
    I=np.load(G+'infill.npy');I=I[np.hypot(I[:,0]-cx,I[:,1]-cy)<rad];ca,sa=np.cos(I[:,4]),np.sin(I[:,4]);u=np.stack([ca,sa],1)*I[:,2:3]/2;v=np.stack([-sa,ca],1)*I[:,3:4]/2;qi=np.stack([I[:,:2]-u-v,I[:,:2]+u-v,I[:,:2]+u+v,I[:,:2]-u+v],1)
    grow=q-q.mean(1,keepdims=True);sz=np.sqrt(area);q=q+grow*(np.clip(.9/sz,0,.09)[:,None,None]);q=np.concatenate([q,qi]);x,y=q[:,:,0].mean(1),q[:,:,1].mean(1);area=np.concatenate([area,I[:,2]*I[:,3]])
    if MIXED[0]:                                                                                # footprints read off satellite pictures are askew by chance; neighbours in a street stand in line
        from scipy.spatial import cKDTree
        a_=q[:,1]-q[:,0];th=np.arctan2(a_[:,1],a_[:,0]);cc=q.mean(1);_,nb=cKDTree(cc).query(cc,17);mz=np.exp(4j*th)[nb[:,1:]].mean(1);df=(th-np.angle(mz)/4+np.pi/4)%(np.pi/2)-np.pi/4;t_=-df*.8*np.clip((abs(mz)-.35)/.25,0,1)*np.clip((420-area)/200,0,1)*(np.abs(df)<.62);R_=np.stack([np.cos(t_),-np.sin(t_),np.sin(t_),np.cos(t_)],1).reshape(-1,2,2);q=cc[:,None]+np.einsum('nij,nkj->nki',R_,q-cc[:,None])
    if skip is not None: tt=np.linspace(0,1,9)[:-1];ed=np.concatenate([q*(1-t)+np.roll(q,-1,1)*t for t in tt],1);kk=~(skip(ed[...,0],ed[...,1]).any(1)|skip(x,y));q,x,y,area=q[kk],x[kk],y[kk],area[kk]
    n=len(q)
    a=q[:,1]-q[:,0];b=q[:,2]-q[:,1];la,lb=np.linalg.norm(a,axis=1),np.linalg.norm(b,axis=1);sw=la<lb;U=np.where(sw[:,None],b,a);V=np.where(sw[:,None],-a,b);L=np.linalg.norm(U,axis=1);W=np.linalg.norm(V,axis=1);U/=L[:,None];V/=W[:,None];o=q.mean(1)
    sat=bil(alb,x,y,10.);lum=sat.mean(1);blue=sat[:,2]/(sat[:,0]+1e-3);old=(x>60)&(x<1750)&(y>-420)&(y<1150)
    fl=np.where(area<28,1,np.where(old,rng.choice([1,2,2,2],n),rng.choice([1,2,2,3,3,4],n)));fl=np.where(W<3.6,1,fl);fl=np.where((area<110)|(W<5.),np.minimum(fl,2),fl);H=np.where(old,fl*2.45,fl*2.75)+rng.uniform(-.3,.5,n)
    flat=(rng.random(n)<np.where(old,.07,.30))|(W>15)|((blue>1.12)&(area>160));flat&=W>3.2;fl=np.where((W>15)|quiet(x,y),1,fl);H=np.where(quiet(x,y),3.2,H);z0=ground(x,y);cor=[ground(q[:,i,0],q[:,i,1]) for i in range(4)];base=np.minimum.reduce(cor)-.6;z0=np.maximum(z0,np.median(cor,0))
    vs,fs,uvs,cs,ms=[],[],[],[],[];nv=0
    def quad(p,uv,col,m):
        nonlocal nv;k=len(p);vs.append(p.reshape(-1,3));fs.append(nv+np.arange(4*k).reshape(-1,4));uvs.append(uv);cs.append(col if col.shape[1]==4 else np.concatenate([col,np.ones((k,1))],1));ms.append(np.full(k,m));nv+=4*k
    def P(i,u,v,z): return np.concatenate([o[i]+U[i]*u[:,None]+V[i]*v[:,None],z[:,None]],1)
    wr=rng.random((n,1));wc=np.where(rng.random((n,1))<.72,np.array([[.50,.485,.455]]),np.array([[.30,.25,.20]]))*rng.uniform(.6,1.1,(n,1));wc=np.where(MIXED[0]*(rng.random((n,1))<.66),np.array([(.52,.50,.46),(.48,.41,.28),(.31,.31,.31),(.42,.31,.22),(.58,.57,.55),(.36,.34,.29),(.52,.40,.21),(.46,.30,.24),(.32,.38,.42),(.27,.145,.10),(.50,.36,.30),(.62,.61,.58)])[rng.integers(0,12,n)]*rng.uniform(.7,1.15,(n,1)),wc) if MIXED[0] else wc;wc=np.minimum(wc*WALL,.80);wc=np.concatenate([wc,wr],1);off=rng.uniform(0,40,n)
    i=np.arange(n);hl,hw=L/2,W/2;top=z0+H
    for s in range(4):
        e=[(-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)][s];A=P(i,hl*e[0],hw*e[1],base);B=P(i,hl*e[2],hw*e[3],base);C=B.copy();C[:,2]=top;D=A.copy();D[:,2]=top;w=L if s%2==0 else W;b0=base-z0
        quad(np.stack([A,B,C,D],1),np.stack([np.stack([off,b0],1),np.stack([off+w,b0],1),np.stack([off+w,H],1),np.stack([off,H],1)],1),wc,1)
    # pitched roofs
    p=np.where(~flat)[0];ov=np.where(W[p]>4,.62,.35);oe=.42;pit=np.tan(np.radians(rng.uniform(22,28,len(p))));rh=hw[p]*pit;zt=top[p]+.05;ez=zt-ov*pit;hlp=hl[p]+oe;hwp=hw[p]+ov;rc=np.array([[.105,.108,.112]])*rng.uniform(.7,1.35,(len(p),1))*rng.normal(1,.035,(len(p),3));warm=rng.random(len(p))<.07;rc[warm]=np.array([.20,.105,.070])*rng.uniform(.7,1.2,(warm.sum(),1))
    if MIXED[0]: m_=len(p);rc=np.array([(.100,.106,.114),(.118,.112,.100),(.125,.100,.080),(.088,.096,.096)])[rng.integers(0,4,m_)]*np.exp(rng.normal(0,.42,(m_,1))).clip(.42,2.3);w_=rng.random(m_);k_=w_<.13;rc[k_]=np.array([.21,.095,.060])*rng.uniform(.6,1.15,(k_.sum(),1));k_=(w_>.925)&(W[p]>4.2);rc[k_]=np.array([.055,.115,.21])*rng.uniform(.7,1.3,(k_.sum(),1));k_=(w_>.875)&(w_<.925);rc[k_]=np.array([.30,.30,.29])*rng.uniform(.6,1.1,(k_.sum(),1))
    sl=np.hypot(hwp,hwp*pit);sag=np.minimum(L[p]*.004,.12)*rng.uniform(0,1.6,len(p))
    for sg in(-1,1):
        for h0,h1 in((-1,0),(0,1)):                                  # two halves so the ridge can sag in the middle
            z=lambda h:zt+rh-np.where(h==0,sag,0);A=P(p,hlp*h0,sg*hwp,ez);B=P(p,hlp*h1,sg*hwp,ez);C=P(p,hlp*h1,0*hwp,z(h1));D=P(p,hlp*h0,0*hwp,z(h0));uu=lambda h:hlp*h+off[p];Z=0*sl;T=np.stack([A,B,C,D],1);UVq=np.stack([np.stack([uu(h0),sl],1),np.stack([uu(h1),sl],1),np.stack([uu(h1),Z],1),np.stack([uu(h0),Z],1)],1)
            if sg==1: T=T[:,::-1];UVq=UVq[:,::-1]
            quad(T,UVq,rc,0);T2=T.copy();T2[...,2]-=.16;quad(T2[:,::-1],UVq[:,::-1],rc*0+np.array([.10,.07,.045]),2)
        A=P(p,sg*hl[p],-hw[p],top[p]);B=P(p,sg*hl[p],hw[p],top[p]);C=P(p,sg*hl[p],0*hw[p],zt+rh-.03);T=np.stack([A,B,C,C],1);quad(T,np.zeros((len(p),4,2))+np.stack([off[p],0*off[p]],1)[:,None],wc[p],3)
    # ridges: a light mortar band
    for w_,z_ in((.17,.20),):
        A=P(p,-hlp,-w_+0*hlp,zt+rh);B=P(p,hlp,-w_+0*hlp,zt+rh);C=P(p,hlp,0*hlp,zt+rh+z_);D=P(p,-hlp,0*hlp,zt+rh+z_);E_=P(p,hlp,w_+0*hlp,zt+rh);F=P(p,-hlp,w_+0*hlp,zt+rh);m=np.full((len(p),3),.17)*rng.uniform(.6,1.5,(len(p),1));z4=np.zeros((len(p),4,2));quad(np.stack([A,B,C,D],1),z4,m,2);quad(np.stack([D,C,E_,F],1),z4,m,2)
    # slabs with parapets
    p=np.where(flat)[0];fc=np.clip(sat[p]*np.array([1.5,1.45,1.4]),.05,.55)*rng.uniform(.75,1.15,(len(p),1));z=top[p]-.75;hx,hy=hl[p],hw[p];z4=np.zeros((len(p),4,2));quad(np.stack([P(p,-hx,-hy,z),P(p,hx,-hy,z),P(p,hx,hy,z),P(p,-hx,hy,z)],1),z4,fc,2);t=.2
    rim=[(-1,-1,1,-1),(1,-1,1,1),(1,1,-1,1),(-1,1,-1,-1)]
    for e in rim:
        A=P(p,hx*e[0],hy*e[1],top[p]);B=P(p,hx*e[2],hy*e[3],top[p]);C=P(p,(hx-t)*e[2],(hy-t)*e[3],top[p]);D=P(p,(hx-t)*e[0],(hy-t)*e[1],top[p]);C2=C.copy();C2[:,2]=z;D2=D.copy();D2[:,2]=z;quad(np.stack([A,B,C,D],1),z4,wc[p],2);quad(np.stack([D,C,C2,D2],1),z4,wc[p],2)
    np.save(G+'tex/slabs.npy',np.stack([o[p,0],o[p,1],top[p]-.75,np.arctan2(U[p,1],U[p,0]),hl[p],hw[p]],1));np.save(G+'tex/pitched.npy',np.stack([o[~flat,0],o[~flat,1],top[~flat],np.arctan2(U[~flat,1],U[~flat,0]),hl[~flat],hw[~flat]],1))
    # stair heads, tanks, solar heaters on the slabs
    k=p[(L[p]>7)&(W[p]>5.5)]
    def box(i,u,v,z,a,b,h,col,m=2):
        q4=[(-1,-1),(1,-1),(1,1),(-1,1)];lo=[P(i,u+a*s,v+b*t_,z) for s,t_ in q4];hi=[P(i,u+a*s,v+b*t_,z+h) for s,t_ in q4];z4=np.zeros((len(i),4,2))
        for j in range(4): quad(np.stack([lo[j],lo[(j+1)%4],hi[(j+1)%4],hi[j]],1),z4,col,m)
        quad(np.stack(hi,1),z4,col,m)
    if MIXED[0]:                                                                                # shop boards, banners and awnings along the bigger houses
        hc=np.array([(.42,.035,.03),(.05,.12,.36),(.50,.28,.03),(.04,.20,.10),(.55,.52,.46),(.30,.05,.22),(.10,.32,.42)]);b_=np.where((L>9)&(W>6)&(rng.random(n)<.40))[0]
        for sg in(-1,1):
            i=b_[rng.random(len(b_))<.62];m=len(i);w2=np.minimum(rng.uniform(1.4,5.5,m),hl[i]*.8);u0=(hl[i]-w2)*rng.uniform(-1,1,m);z1=z0[i]+rng.choice([2.7,2.9,5.6],m)*np.where(H[i]>6,1,.95);h1=rng.uniform(.55,1.2,m);v_=sg*(hw[i]+.10);cc=hc[rng.integers(0,len(hc),m)]*rng.uniform(.6,1.1,(m,1));q_=np.stack([P(i,u0-w2,v_,z1),P(i,u0+w2,v_,z1),P(i,u0+w2,v_,z1+h1),P(i,u0-w2,v_,z1+h1)],1);quad(q_ if sg<0 else q_[:,::-1],np.zeros((m,4,2)),cc,2)
    r1=rng.random(len(k));i=k[r1<.6];m=len(i);box(i,(hl[i]-2)*rng.choice([-1,1],m),(hw[i]-1.8)*rng.choice([-1,1],m),top[i]-.75,np.full(m,1.7),np.full(m,1.4),rng.uniform(2.2,2.8,m),wc[i])
    for _ in range(3):
        i=k[rng.random(len(k))<.45];m=len(i);box(i,(hl[i]-1.4)*rng.uniform(-1,1,m),(hw[i]-1.4)*rng.uniform(-1,1,m),top[i]-.4,rng.uniform(.5,1.1,m),rng.uniform(.4,.7,m),rng.uniform(.4,1.5,m),np.where(rng.random((m,1))<.5,[[.55,.56,.58]],[[.07,.09,.13]])*rng.uniform(.6,1.2,(m,1)))
    ob=mesh('buildings',np.concatenate(vs),np.concatenate(fs),[m_roof(),m_wall(),m_flat(),m_flat()],uv=np.concatenate(uvs),col=np.concatenate(cs),fmat=np.concatenate(ms));print('buildings',n,'faces',len(ob.data.polygons));return x,y,area
MIX=dict(ever0=.19,ever1=.15,ever2=.20,ever3=.17,cyp0=.05,cyp1=.03,cyp2=.05,pine0=.03,pine1=.04,gold0=.035,rust0=.025)
def plant(x,y,h,mix=MIX,seed=1,name='gv',sink=.15,z=None,tilt=.05,full=False):
    """closed-crown library trees at given spots and heights; species follow slow patches, so neighbours tend to be alike"""
    import trees2;rng=np.random.default_rng(seed);x,y,h=[np.asarray(q,'f8') for q in(x,y,h)];z=ground(x,y) if z is None else z;N=list(mix);p=np.cumsum([mix[n] for n in N]);p/=p[-1];u=(.5+.5*np.sin(x/47+2.3*np.sin(y/71+seed))*np.cos(y/39+1.7*np.sin(x/83))+.35*rng.normal(size=len(x)))%1.;w=np.searchsorted(p,u).clip(0,len(N)-1);T=trees2.grab(N)
    for j,n in enumerate(N):
        o=T[n];H=max(v[2] for v in o.bound_box);k=w==j
        if k.any():
            a_=rng.random(k.sum())*6.283;instances(o,np.stack([x[k],y[k],z[k]-sink],1),a_,h[k]/H,f'{name}_{n}_{seed}',tilt,rng)
            if full:                                                                         # a closed crown: the same foliage again, turned, a little lower - against the sky one layer of it was all sprigs
                for w_,(tu,sm) in enumerate(((2.4,.93),(4.4,.82))): c_=o.copy();bpy.context.scene.collection.objects.link(c_);instances(c_,np.stack([x[k],y[k],z[k]-sink],1),a_+tu,h[k]/H*sm,f'{name}{w_}_{n}_{seed}',tilt,rng)
        else: bpy.data.objects.remove(o)
def trees(cx,cy,rad,dens=1/95.,seed=9,protos=None,skip=None,mix=MIX,hm=1.75):
    """trees and thickets wherever the satellite saw green on the plain, clumped, kept off the footprints and roads"""
    rng=np.random.default_rng(seed);n=int(math.pi*rad*rad*dens*3);r=rad*np.sqrt(rng.random(n));t=rng.random(n)*2*math.pi;x,y=cx+r*np.cos(t),cy+r*np.sin(t);z=ground(x,y);nd=bil(ndv,x,y,10.);cl=np.clip((nd-.27)/.36,0,1)**1.4;cp=np.sin(x/29+2*np.sin(y/53))+np.sin(y/23+2*np.sin(x/61))
    k=(z>LAKE+1.5)&(z<150)&(rng.random(n)<cl*np.clip(.30+.62*cp,.015,1));x,y,z=x[k],y[k],z[k]
    g=shapely.from_wkb(np.load(G+'b_wkb.npy',allow_pickle=True));tr=shapely.STRtree(g);hit=np.unique(tr.query(shapely.points(x,y),predicate='dwithin',distance=1.4)[0]);k=np.ones(len(x),bool);k[hit]=False;near=np.zeros(len(x),bool);near[np.unique(tr.query(shapely.points(x,y),predicate='dwithin',distance=17.)[0])]=True;fv=(-x*math.sin(.384)+y*math.cos(.384))/42.;row=np.abs(fv-np.round(fv))<.035;k&=near|row|(bil(ndv,x,y,10.)>.56)|(rng.random(len(x))<.07)   # yards, field edges and true groves, not an even sprinkle
    k=k&~skip(x,y) if skip is not None else k;x,y,z=x[k],y[k],z[k];print('trees',len(x));plant(x,y,np.clip(rng.lognormal(hm,.42,len(x)),1.6,17),mix,seed,'tr',z=z)
def forest(box,dens=1/95.,seed=31,skip=None,hm=2.15,zmin=95.,mix=dict(pine0=.20,pine1=.20,ever0=.16,ever1=.14,ever3=.14,cyp0=.08,cyp2=.06,rust0=.02)):
    """real crowns on the measured mountain slopes: denser where the satellite is greener, darker conifers higher up, ragged gaps and gullies"""
    rng=np.random.default_rng(seed);n=int((box[2]-box[0])*(box[3]-box[1])*dens);x=rng.uniform(box[0],box[2],n);y=rng.uniform(box[1],box[3],n);nd=bil(ndv,x,y,10.);z=ground(x,y);gap=np.sin(x/67+2.2*np.sin(y/113))+np.sin(y/59+1.8*np.sin(x/131))+rng.normal(0,.5,n);k=(z>zmin)&(rng.random(n)<np.clip((nd-.34)/.30,0,1))&(gap>-1.25)&(z<1750+rng.normal(0,60,n))
    cr_=0*x
    if GULLY[0]: cr_=crease(x,y);cl_=np.sin(x/210+1.9*np.sin(y/290))+np.sin(y/170+2.1*np.sin(x/330))+.5*np.sin(x/47+y/61);k&=(rng.random(n)<np.clip(1.04+.42*cr_+.16*cl_,.14,1.))&(np.abs(z-570)>1.)
    if skip is not None: k&=~skip(x,y)
    cr_=cr_[k];x,y,z=x[k],y[k],z[k];hi=np.clip((z-600)/900,0,1);h=np.clip(rng.lognormal(hm,.30 if not GULLY[0] else .40,len(x))*(1-.30*hi)*(1+.38*cr_),2.2,23);u=rng.random(len(x))<hi;print('forest',len(x));plant(x[~u],y[~u],h[~u],mix,seed,'fo',z=z[~u],tilt=.03);plant(x[u],y[u],h[u],dict(cyp0=.3,cyp1=.2,cyp2=.2,pine0=.15,pine1=.15),seed+1,'fh',z=z[u],tilt=.03)
def cloudshade(cover=.45,size=1500.,seed=3.,soft=.10,z=2600.,strength=.80):
    """drifting cloud shadows: a high sheet that only shadow rays can see"""
    g=NT('cloudshade');p=g('NewGeometry').outputs['Position'];n=g.noise(g('VectorMath',_set={'operation':'ADD'},i0=p,i1=(seed*9000,seed*4000,0)).outputs[0],1/size,5,.55);k=g.ramp(n,.5+(.5-cover)*.5-soft,.5+(.5-cover)*.5+soft,0,strength);t=g('BsdfTransparent',Color=(1,1,1));d=g('BsdfTransparent',Color=(0,0,0));m=g('MixShader');g.put(m.inputs[0],k);g.put(m.inputs[1],t);g.put(m.inputs[2],d);o=mesh('cloudsheet',[(-60000,-60000,z),(60000,-60000,z),(60000,60000,z),(-60000,60000,z)],[(0,1,2,3)],g.done(m));o.visible_camera=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False;return o
def lake(rough=.07): v=[(-3000,-20000,LAKE),(16000,-20000,LAKE),(16000,28000,LAKE),(-3000,28000,LAKE)];return mesh('lake',v,[(0,1,2,3)],m_water(rough))

def gable(o): o.data.materials
def oglb(uid,h=None,l=None,rot=0.,name=None):
    """Objaverse model -> one object, feet on the ground, scaled by real length (m) or height"""
    from mathutils import Matrix
    old=set(bpy.data.objects);import glob;bpy.ops.import_scene.gltf(filepath=glob.glob(R+f'obja/glb/{uid}*.glb')[0]);new=[o for o in bpy.data.objects if o not in old];ms=[o for o in new if o.type=='MESH' and len(o.data.polygons)]
    for o in ms:
        mw=o.matrix_world.copy();o.data=o.data.copy() if o.data.users>1 else o.data;o.parent=None;o.data.transform(mw);o.matrix_world.identity();[o.modifiers.remove(m) for m in list(o.modifiers)]
    for o in new:
        if o not in ms: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in ms];bpy.context.view_layer.objects.active=ms[0]
    if len(ms)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active
    for m in {m for m in o.data.materials if m and m.use_nodes}:                              # scans often carry their photograph as emission: nothing here glows by day
        t=m.node_tree;b=next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
        if b is None:                                                                        # an "unlit" material: give the photograph an ordinary surface
            i=next((n for n in t.nodes if n.type=='TEX_IMAGE'),None);u=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
            if i is None or u is None: continue
            b=t.nodes.new('ShaderNodeBsdfPrincipled');b.inputs['Roughness'].default_value=.8;b.inputs['Specular IOR Level'].default_value=.3;t.links.new(i.outputs[0],b.inputs['Base Color']);t.links.new(b.outputs[0],u.inputs[0]);print('unlit ->',m.name)
        q=b.inputs['Emission Color'];[t.links.remove(l_) for l_ in list(q.links)];q.default_value=(0,0,0,1);b.inputs['Emission Strength'].default_value=0.
    v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);a,b=v.min(0),v.max(0);d=b-a
    if l and d[1]>d[0]: rot+=math.pi/2
    k=(l/max(d[0],d[1])) if l else h/d[2];o.data.transform(Matrix.Rotation(rot,4,'Z')@Matrix.Scale(k,4)@Matrix.Translation((-(a[0]+b[0])/2,-(a[1]+b[1])/2,-a[2])));o.name=name or uid[:6];return o
def m_road():
    g=NT('asphalt');p=g('NewGeometry').outputs['Position'];s=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);u,v=s.outputs[0],s.outputs[1];n=g.noise(p,.18,7,.62);f=g.noise(p,7.,4,.7)
    c=g.mix(g.ramp(n,.3,.7),(.052,.052,.054),(.115,.112,.106));c=g.mix(g.ramp(f,.35,.7,0,.35),c,(.16,.155,.145))
    dash=g.math('MULTIPLY',g.math('LESS_THAN',g.math('ABSOLUTE',v),.075),g.math('LESS_THAN',g.math('FRACT',g.math('MULTIPLY',u,1/9.)),.45));wear=g.ramp(g.noise(p,1.4,5,.7),.35,.6);wide=g('VertexColor',_set={'layer_name':'Col'}).outputs[0]
    c=g.mix(g.math('MULTIPLY',g.math('MULTIPLY',dash,wear),wide),c,(.55,.55,.52));return g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.88))
LEAN=bool(int(os.environ.get('BYTECOL','0')))
FLEET=[None]                                                                                    # finale: fleet.variants, instead of the four cars of the second version
def roads(cx,cy,rad,cars=True,seed=2,dens=1/85.,skip=None,cskip=None):
    import pickle;rng=np.random.default_rng(seed);V,F,UV,C=[],[],[],[];nv=0;cp=[]
    for kd,w,p in pickle.load(open(G+'roads.pkl','rb')):
        if np.hypot(p[:,0]-cx,p[:,1]-cy).min()>rad: continue
        d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
        if d[-1]<4: continue
        s=np.linspace(0,d[-1],max(2,int(d[-1]/9)));x,y=np.interp(s,d,p[:,0]),np.interp(s,d,p[:,1]);tx,ty=np.gradient(x),np.gradient(y);l=np.hypot(tx,ty)+1e-6;nx,ny=-ty/l,tx/l;o=[-w/2,-w/6,w/6,w/2];m=len(s);X=np.stack([x+nx*k for k in o],1);Y=np.stack([y+ny*k for k in o],1);Z=ground(X,Y)+.14
        V.append(np.stack([X,Y,Z],-1).reshape(-1,3));i=nv+np.arange(m*4).reshape(m,4);q=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4)[:,::-1];F.append(q);uv=np.stack([np.repeat(s[:,None],4,1),np.repeat(np.array(o)[None],m,0)],-1).reshape(-1,2);UV.append(uv[q-nv]);C.append(np.full((len(q),3),float(w>=9)));nv+=m*4
        if cars and w>=5:
            nn=rng.poisson(d[-1]*dens*(1+(w>=11)));sc=rng.uniform(0,d[-1],nn);px,py=np.interp(sc,d,p[:,0]),np.interp(sc,d,p[:,1]);a=np.arctan2(np.interp(sc,s,ty),np.interp(sc,s,tx));side=rng.choice([-1,1],nn);nl=max(1,int(w/2/3.4));lane=(rng.integers(0,nl,nn)+.5)*(w/2/nl);lat=side*np.where((rng.random(nn)<.35)&(w<11),w/2-1.1,lane);cp.append(np.stack([px-np.sin(a)*lat,py+np.cos(a)*lat,a+np.pi*(side>0)],1))
    if skip is not None: V_=np.concatenate(V);F_=np.concatenate(F);k_=~skip(V_[F_].mean(1)[:,0],V_[F_].mean(1)[:,1]);F,UV,C=[F_[k_]],[np.concatenate(UV)[k_]],[np.concatenate(C)[k_]];cp=[q[~skip(q[:,0],q[:,1])] for q in cp];cp=cp if cskip is None else [q[~cskip(q[:,0],q[:,1])] for q in cp]
    mesh('roads',np.concatenate(V),np.concatenate(F),m_road(),uv=np.concatenate(UV),col=np.concatenate(C))
    if cars and cp and FLEET[0]:
        c=np.concatenate(cp);z=ground(c[:,0],c[:,1])+.15;V_=FLEET[0]();w=np.array([q[1] for q in V_]);w=rng.choice(len(V_),len(c),p=w/w.sum());print('cars',len(c))
        for j,(o,_,_) in enumerate(V_):
            k=w==j
            if k.any(): instances(o.copy() if o.parent is None else o,np.stack([c[k,0],c[k,1],z[k]],1),c[k,2],np.ones(k.sum()),f'cars{j}')
        return
    if cars and cp:
        c=np.concatenate(cp);z=ground(c[:,0],c[:,1])+.15;pr=[oglb('5c0007',l=3.7),oglb('5c0007',l=3.9),oglb('65917c',l=4.9),oglb('7674a3',l=4.4),oglb('b9604d',l=4.2)];w=rng.choice(len(pr),len(c),p=[.25,.2,.2,.2,.15]);print('cars',len(c))
        for j,o in enumerate(pr): k=w==j;instances(o,np.stack([c[k,0],c[k,1],z[k]],1),c[k,2],np.ones(k.sum()),f'cars{j}')
def near_glass(): pass

def sunheat(k=0):
    """the solar water heater of every Yunnan roof: a lying tank, a rack of dark vacuum tubes facing south, thin legs that stand IN the roof whatever its slope"""
    V,F,C=[],[],[]
    def tube(p,q,w,c,n=6,cap=False):
        p,q=np.array(p,float),np.array(q,float);t=(q-p)/np.linalg.norm(q-p);u=np.cross(t,[.31,.17,.93]);u/=np.linalg.norm(u);v=np.cross(t,u);i=len(V);a=np.arange(n)*2*math.pi/n+.4
        V.extend(e+w*(math.cos(x)*u+math.sin(x)*v) for e in(p,q) for x in a);f=[(i+j,i+(j+1)%n,i+n+(j+1)%n,i+n+j) for j in range(n)]
        if cap: V.extend([p-t*w*.25,q+t*w*.25]);f+=[(i+(j+1)%n,i+j,i+2*n,i+2*n) for j in range(n)]+[(i+n+j,i+n+(j+1)%n,i+2*n+1,i+2*n+1) for j in range(n)]
        F.extend(f);C.extend([c]*len(f))
    st=(.30,.31,.32);tk=((.36,.37,.38),(.44,.43,.40),(.10,.17,.27))[k];L=(.95,.80,.95)[k];tube((-L,.45,1.22),(L,.45,1.22),.225,tk,16,True);n=(20,16,22)[k]
    for x in np.linspace(-L+.09,L-.09,n): tube((x,.32,1.08),(x,-1.0,-.12),.026,(.018,.020,.030),5)
    tube((-L,-1.02,-.14),(L,-1.02,-.14),.035,st,4)
    for x in(-L+.08,L-.08): tube((x,.45,1.0),(x,.45,-1.3),.02,st,4);tube((x,-1.0,-.1),(x,-1.0,-1.5),.02,st,4);tube((x,.34,1.02),(x,-1.0,-.17),.022,st,4)
    tube((-L+.08,.45,.9),(L-.08,.45,-.1),.012,st,4);tube((L-.08,.45,.9),(-L+.08,.45,-.1),.012,st,4);tube((L*.6,.45,1.42),(L*.6,.45,1.62),.05,st,6,True)
    g=NT(f'sunheat{k}');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];o=mesh(f'sunheat{k}',np.array(V),np.array(F),g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.36)),col=np.array(C));o.location=(0,0,-500.);return o
def solar(rad=1500,cx=1200,cy=200,seed=5):
    b=np.load(G+'tex/slabs.npy');b=b[np.hypot(b[:,0]-cx,b[:,1]-cy)<rad];rng=np.random.default_rng(seed);b=b[(rng.random(len(b))<.55)&(b[:,4]>2.5)&(b[:,5]>2)];pr=[sunheat(k) for k in range(3)];w=rng.integers(0,3,len(b));u=rng.uniform(-.6,.6,len(b))*b[:,4];v=rng.uniform(-.5,.5,len(b))*b[:,5];c,s=np.cos(b[:,3]),np.sin(b[:,3])
    for j,o in enumerate(pr): k=w==j;instances(o,np.stack([b[k,0]+u[k]*c[k]-v[k]*s[k],b[k,1]+u[k]*s[k]+v[k]*c[k],b[k,2]],1),rng.normal(0,.15,k.sum()),np.ones(k.sum()),f'solar{j}')

def heaters(rad,cx,cy,share=.17,seed=8):
    """solar heaters on tiled roofs too: astride the southern slope, just under the ridge"""
    b=np.load(G+'tex/pitched.npy');b=b[np.hypot(b[:,0]-cx,b[:,1]-cy)<rad];rng=np.random.default_rng(seed);b=b[(rng.random(len(b))<share)&(b[:,4]>2.4)&(b[:,5]>1.9)];n=len(b);c,s=np.cos(b[:,3]),np.sin(b[:,3]);sg=np.where(-c>0,1,-1)*1.;sg=np.where(np.abs(c)<.15,rng.choice([-1,1],n),sg);v=sg*b[:,5]*rng.uniform(.10,.32,n);u=rng.uniform(-.75,.75,n)*b[:,4];z=b[:,2]+(b[:,5]-np.abs(v))*math.tan(math.radians(25))-.02
    kd=rng.choice(3,n,p=[.45,.35,.20])
    for j,o in enumerate([sunheat(k_) for k_ in range(3)]): k=kd==j;instances(o,np.stack([b[k,0]+u[k]*c[k]-v[k]*s[k],b[k,1]+u[k]*s[k]+v[k]*c[k],z[k]],1),rng.normal(0,.22,k.sum()),rng.uniform(.85,1.15,k.sum()),f'heat{j}',.03,rng)
    print('heaters',n)
def shore(cx,cy,rad,n=26000,seed=12,var=0.):
    """the lakeside green corridor: willows, bare trees and reeds in an uneven belt along the measured waterline"""
    from air import plants;rng=np.random.default_rng(seed);x,y=cx+rng.uniform(-rad,rad,n*40),cy+rng.uniform(-rad,rad,n*40);d=bil(lakesd,x,y,10.);pat=np.sin(x/31+3*np.sin(y/83))+np.sin(y/23+2*np.sin(y/140));k=(d>7)&(d<62)&(pat>-1.0+d/70)&(rng.random(len(x))<.95);x,y=x[k][:n],y[k][:n];print('shore',len(x));z=ground(x,y);pr=[]
    zone=np.sin(x/131+2*np.sin(y/97))+np.sin(y/61+1.7*np.sin(x/170));h=(rng.lognormal(1.55,.45,len(x))*(1+.42*np.clip(zone,-1.2,2.)+.55*(rng.random(len(x))<.10))).clip(1.2,19);kk=rng.random(len(x))<np.clip(.50+.40*zone,.05,1);far=np.sin(x/173+1.9*np.sin(y/211)+.6)+.8*np.sin(y/97+1.3*np.sin(x/260));kk&=~((far<-.75)&(rng.random(len(x))<.9*min(var*2,1)));h=h*np.clip(1+var*far,.35,1.9);plant(x[kk],y[kk],h[kk],dict(ever0=.2,ever1=.14,ever2=.24,ever3=.18,cyp1=.03,pine1=.03,rust0=.13,gold0=.05),seed,'shore')
    V,F,C=[],[],[];m=60000;x,y=cx+rng.uniform(-rad,rad,m*16),cy+rng.uniform(-rad,rad,m*16);d=bil(lakesd,x,y,10.);k=(d>-7)&(d<9)&(np.sin(x/19)+np.sin(y/27+1)>-.3);x,y=x[k],y[k];z=ground(x,y).clip(LAKE-.2);n_=len(x);b=9;a=rng.random((n_,b))*6.28;r=rng.random((n_,b))*.9;px=(x[:,None]+r*np.cos(a)).ravel();py=(y[:,None]+r*np.sin(a)).ravel();pz=np.repeat(z,b);h=rng.uniform(1.,2.3,len(px));t=rng.random(len(px))*6.28;w_=.035;lx,ly=rng.normal(0,.22,len(px))*h,rng.normal(0,.22,len(px))*h;dx,dy=np.cos(t)*w_,np.sin(t)*w_
    v=np.stack([np.stack([px-dx,py-dy,pz],1),np.stack([px+dx,py+dy,pz],1),np.stack([px+lx+dx*.4,py+ly+dy*.4,pz+h],1),np.stack([px+lx-dx*.4,py+ly-dy*.4,pz+h],1)],1).reshape(-1,3);c=np.where(rng.random((len(px),1))<.7,[[.33,.25,.13]],[[.17,.18,.07]])*rng.uniform(.6,1.2,(len(px),1));g=NT('reed');mesh('reeds',v,np.arange(len(v)).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=g('VertexColor',_set={'layer_name':'Col'}).outputs[0],Roughness=.8)),col=c);print('reeds',len(px))

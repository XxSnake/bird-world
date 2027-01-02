"""birds.py - birds that fly the way birds do. The wing is a feathered blade on a curve that bends at the shoulder and at the wrist: stretched and swept a little forward on the way down,
half folded with the hand swung back on the way up; the hand lags behind the arm, the blade twists, the tail spreads in a turn and the body leans into it. Heads along -y, half span .5"""
from lib import *
KS=dict(
 pigeon=dict(s=[.030,.06,.10,.15,.20,.235,.28,.33,.38,.42,.455,.48,.50],le=[-.060,-.064,-.074,-.092,-.108,-.112,-.102,-.080,-.050,-.020,.010,.036,.062],te=[.098,.108,.106,.098,.090,.086,.086,.088,.092,.095,.096,.094,.088],wr=.225,
  Y=[-.232,-.214,-.206,-.194,-.176,-.156,-.130,-.095,-.050,.0,.050,.095,.130,.160],R=[.0015,.0055,.0120,.0225,.0275,.0275,.0300,.0440,.0560,.0580,.0480,.0340,.0220,.0120],Z=[.006,.009,.012,.015,.016,.012,.004,-.004,-.008,-.006,.000,.006,.010,.012],tail=(.105,.262,.026,.060),amp=(.80,.12),beat=5.4),
 gull=dict(s=[.02,.05,.10,.16,.21,.27,.33,.39,.44,.48,.50],le=[-.050,-.060,-.080,-.104,-.114,-.102,-.076,-.040,-.002,.036,.064],te=[.064,.066,.060,.047,.034,.030,.036,.046,.056,.066,.072],wr=.215,
  Y=[-.212,-.196,-.176,-.170,-.155,-.135,-.112,-.085,-.045,.0,.045,.09,.125,.155],R=[.001,.0045,.0065,.0135,.0205,.0220,.0215,.0270,.0350,.0370,.0330,.0235,.0145,.0085],Z=[.004,.006,.009,.010,.012,.012,.008,.003,.0,-.002,.0,.004,.008,.010],tail=(.105,.205,.014,.040),amp=(.62,.12),beat=3.1))
def ss(t,a,b): x=np.clip((np.asarray(t,float)-a)/(b-a),0,1);return x*x*(3-2*x)
class Kind:
    def __init__(k,name):
        q=KS[name];k.name=name;k.q=q;V,F,C=[],[],[];pg=name=='pigeon';ny,na=30,14;y=np.interp(np.linspace(0,1,ny),np.linspace(0,1,len(q['Y'])),q['Y']);r,z=np.interp(y,q['Y'],q['R']),np.interp(y,q['Y'],q['Z']);an=np.arange(na)*2*np.pi/na
        for i in range(ny):
            for a in an:
                V.append((r[i]*math.cos(a),y[i],z[i]+r[i]*1.02*math.sin(a)));t_=y[i]
                if pg: C.append((.09,.075,.07,0) if t_<-.207 else (.60,.16,.05,0) if abs(t_+.186)<.0045 and abs(math.cos(a))>.85 else (.045,.050,.058,0) if t_<-.115 else (.055,.075,.075,0) if t_<-.085 else (.15,.16,.18,0) if t_<.10 else (.22,.23,.25,0))
                else: C.append((.30,.035,.02,0) if t_<-.173 else (.05,.05,.055,0) if abs(t_+.138)<.006 and abs(math.cos(a))>.8 else (.50,.52,.55,0) if math.sin(a)>.25 and -.06<t_<.10 else (.80,.795,.78,0))
        F+=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(ny-1) for j in range(na)];k.nb=len(V);k.b0=np.array(V)
        # wings: rows along the span, points across the blade; the outer feathers part at the tips
        ns,nc=46,9;k.ns,k.nc=ns,nc;s=np.r_[np.linspace(q['s'][0],.38,24),np.linspace(.38,.5,23)[1:]];k.s=s;le,te=np.interp(s,q['s'],q['le']),np.interp(s,q['s'],q['te']);c=np.linspace(0,1,nc);tip=ss(s,.34,.44);sec=np.abs(np.sin(s*np.pi/.030));te=te-.006*(1-sec)*(s>.10)-.020*tip*(1-sec)**1.5
        k.le=le;k.Yw=le[:,None]+(te-le)[:,None]*c[None];k.cam=.17*(te-le)[:,None]*np.sin(np.pi*np.minimum(1,c*1.25+.04))[None]*(1-.75*ss(s,.1,.42))[:,None]
        for d in(-1,1):
            n0=len(V)
            for i in range(ns):
                for j in range(nc):
                    V.append((0,0,0));u,w=s[i],c[j]
                    if pg: C.append((.035,.038,.045,.30) if u>.43 or (u>.24 and w>.80) else (.04,.042,.05,.2) if u<.20 and (.50<w<.60 or .76<w<.86) else (.23,.24,.265,.40))
                    else: C.append((.02,.02,.022,.25) if u>.462 or (u>.41 and w>.72) else (.82,.82,.80,.8) if (w<.30 and u>.20) or w>.90 else (.47,.49,.52,.6))
            F+=[(n0+i*nc+j,n0+i*nc+j+1,n0+(i+1)*nc+j+1,n0+(i+1)*nc+j)[::d] for i in range(ns-1) for j in range(nc-1)]
        k.nt=len(V);k.tu=np.array([(j/8-.5)*2 for i in range(6) for j in range(9)]);k.tv=np.array([i/5 for i in range(6) for j in range(9)])
        for u,w in zip(k.tu,k.tv): V.append((0,0,0));C.append(((.035,.038,.045,.30) if w>.78 else (.20,.21,.235,.35)) if pg else (.82,.815,.80,.7))
        F+=[(k.nt+i*9+j,k.nt+i*9+j+1,k.nt+(i+1)*9+j+1,k.nt+(i+1)*9+j) for i in range(5) for j in range(8)]
        g=NT(name+'m');p=g('VertexColor',_set={'layer_name':'plume'});b=g('BsdfPrincipled',Base_Color=p.outputs[0],Roughness=.75);t=g('BsdfTranslucent',Color=p.outputs[0]);m=g('MixShader');g.put(m.inputs[0],p.outputs[1]);g.put(m.inputs[1],b);g.put(m.inputs[2],t)
        k.F=F;k.C=np.array(C,'f4');k.mat=g.done(m);k.n=len(V)
    def shape(k,ph,on,turn=0.,fold=0.):
        """vertices for wing phase ph (0..2 pi, going down between 0 and pi); on: 1 beating .. 0 gliding; fold: wings drawn in"""
        q=k.q;s=k.s;A,mid=q['amp'];lag=.85;wr=q['wr'];st=mid+A*math.cos(ph);sh=mid*.6+(A*1.02)*math.cos(ph-lag)-.10;up=.5-.5*math.sin(ph-.25);arm=on*st+(1-on)*.10;hand=on*sh+(1-on)*-.05
        sw=on*(.95*ss(up,.35,1.)-.16*(1-up))+(1-on)*.14+fold*1.5;ab=on*.30*ss(up,.35,1.)+fold*.6;w=ss(s,wr*.72,wr*1.35);th=arm*(1-w)+hand*w;psi=-ab*(1-w)+sw*w;ds=np.gradient(s);x0=s[0]
        X=x0+np.cumsum(np.cos(th)*np.cos(psi)*ds)-np.cos(th[0])*np.cos(psi[0])*ds[0];B=np.cumsum(np.sin(psi)*ds);Zs=.022+np.cumsum(np.sin(th)*np.cos(psi)*ds);tw=on*(-.34*math.sin(ph))*ss(s,.05,.5)
        V=np.empty((k.n,3));V[:k.nb]=k.b0;rel=k.Yw-k.le[:,None];a=psi*.52;n0=k.nb;m=k.ns*k.nc
        for d in(-1,1): x=X[:,None]-rel*np.sin(a)[:,None]*.75;y=k.le[:,None]*1.+B[:,None]+rel*np.cos(a)[:,None];z=Zs[:,None]+k.cam-rel*np.sin(tw)[:,None];V[n0:n0+m]=np.stack([d*np.maximum(x,.004),y,z],-1).reshape(-1,3);n0+=m
        y0,y1,w0,w1=q['tail'];sp=1+.9*min(abs(turn),1.)+.5*(1-on);V[k.nt:]=np.stack([k.tu*(w0+(w1*sp-w0)*k.tv),y0+(y1-y0)*k.tv*(1-.07*np.abs(k.tu)**2*sp),.012-.004*k.tu**2+.010*k.tv*math.sin(ph)*on],-1);return V
def flock(n,seed,kind='pigeon'):
    """-> birds (object, beats a second, phase, a number of its own), the kind"""
    K=Kind(kind);v=K.shape(1.,1.);r=np.random.default_rng(seed);G=[]
    for i in range(n):
        me=bpy.data.meshes.new(kind);me.from_pydata(v.tolist(),[],K.F);me.attributes.new('plume','FLOAT_COLOR','POINT').data.foreach_set('color',(K.C*np.r_[np.full(3,r.uniform(.7,1.35) if kind=='pigeon' else 1.),1.]).astype('f4').ravel());me.materials.append(K.mat);me.polygons.foreach_set('use_smooth',np.ones(len(K.F),bool));o=bpy.data.objects.new(f'{kind}{i}',me);bpy.context.scene.collection.objects.link(o);G.append((o,K.q['beat']*r.uniform(.88,1.12),r.random()*6.28,r.random()))
    return G,K
def pose(q_,K,t,way,i):
    o,fq,p,r=q_;e=.09;a,b,c=(np.array(way(i,t+u),float) for u in(-e,0.,e));v=(c-a)/(2*e);ac=(c-2*b+a)/e**2;sp=np.linalg.norm(v)+1e-6;yaw=math.atan2(v[1],v[0]);side=np.array([-math.sin(yaw),math.cos(yaw),0]);lat=float(ac@side);climb=v[2]/sp;turn=np.clip(lat/9.8,-1.2,1.2)
    # they beat while they climb or start, and rest on the wing for a moment when they come round level
    g_=.5+.5*math.sin(6.283*(.21+.10*r)*t+p*2.7);on=float(max(ss(g_,.22,.45),ss(climb,-.02,.16)));ph=(6.283*fq*t+p*3.)%6.283;V=K.shape(ph,on,turn);pt=math.asin(np.clip(climb,-.8,.8))
    return V,(b[0],b[1],b[2]-.018*on*math.cos(ph)),(-(.55*pt+.06)*1.,math.atan(turn)*.85,yaw+math.pi/2)
def flap(G,K,t,way,sc=None):
    """poses on both sides of the frame, so that the wing tips draw their own blur"""
    fr=int(round(t*24))
    for i,q in enumerate(G):
        o=q[0];va,la,ra=pose(q,K,t-.5/24,way,i);vb,lb,rb=pose(q,K,t+.5/24,way,i);rb=(rb[0],rb[1],ra[2]+(rb[2]-ra[2]+math.pi)%(2*math.pi)-math.pi);morph(o,va,vb,fr);o.animation_data_clear()
        for f_,l_,r_ in((fr-.5,la,ra),(fr+.5,lb,rb)): o.location=l_;o.rotation_euler=r_;o.keyframe_insert('location',frame=f_);o.keyframe_insert('rotation_euler',frame=f_)
        if sc is not None: o.scale=(sc[i],)*3
if __name__=='__main__':                                                                     # python3 birds.py out.exr pigeon - eight moments of one beat from the side and from below, and the same against the light
    open('/proc/self/oom_score_adj','w').write('1000');import sys
    reset();kind=sys.argv[2];G,K=flock(27,1,kind);sky('table_mountain_2_puresky',121.5)
    for i,(o,*_) in enumerate(G):
        r_,c_=divmod(i,9);ph=c_/8*6.283;v=K.shape(ph if c_<8 else 0,1. if c_<8 else 0.);o.data.vertices.foreach_set('co',v.astype('f4').ravel());o.data.update();o.location=((c_-4)*1.12,0,(1-r_)*1.0+20);o.rotation_mode='XYZ';o.rotation_euler=[(0,0,math.radians(90)),(math.radians(75),0,0),(math.radians(-18),0,math.radians(35))][r_]
    camera((0,-16,20),(0,0,20),52);output(sys.argv[1],1800,560,32);bpy.ops.render.render(write_still=True)

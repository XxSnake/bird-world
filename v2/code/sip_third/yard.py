"""yard.py - a Zhoucheng dyer's yard: damp indigo lengths folded over bamboo rails, solved as cloth, with the low sun behind them"""
from close import *
import clothsim
NP=16
def atlas2():
    """sixteen different lengths, 1.25 x 4.2 m at true scale; stitched and tied resists, each cloth its own hand, hems, dip marks"""
    p=R+'geo/tex/zaran9.png'
    if os.path.exists(p): return p
    PX=880.;W_,H_=1100,3696;out=np.zeros((H_,W_*NP,3),'u1');Y,X=np.mgrid[0:H_,0:W_].astype('f4')/PX
    for c in range(NP):
        r=np.random.default_rng(100+c);M_=np.zeros((H_,W_),'f4');sk=r.normal(0,.012,2);sc=r.uniform(.85,1.35)
        def nz(cs,o=5):
            a=np.zeros((H_,W_),'f4');k=1.
            for i in range(o): q=cs/2**i;m=(max(3,int(W_/PX/q)),max(3,int(H_/PX/q)));a+=k*cv2.resize(r.standard_normal(m[::-1]).astype('f4'),(W_,H_),interpolation=cv2.INTER_CUBIC);k*=.55
            return a/a.std()
        def tie(cx,cy,R_,pet=0,rings_=2,st=1.):
            if r.random()<.012: return
            R_=R_*r.uniform(.84,1.18);st=st*r.uniform(.70,1.);cx,cy=cx+sk[0]*cy+r.normal(0,.20*R_),cy+sk[1]*cx+r.normal(0,.20*R_);x0,x1,y0,y1=[int(max(0,v)) for v in((cx-R_*2.3)*PX,(cx+R_*2.3)*PX,(cy-R_*2.3)*PX,(cy+R_*2.3)*PX)];x1,y1=min(x1,W_),min(y1,H_)
            if x1<=x0 or y1<=y0: return
            x,y=X[y0:y1,x0:x1]-cx,Y[y0:y1,x0:x1]-cy;a=np.arctan2(y,x);ph=r.random()*6.28;e=r.uniform(.82,1.2);pet=max(3,pet+int(r.integers(-1,2))) if pet else 0;w1,w2,w3=r.normal(0,.10,3);wob=w1*np.sin(a+ph)+w2*np.sin(2*a+2.3*ph)+w3*np.sin(3*a-ph);d=np.hypot(x*e,y/e)/R_*(1+((.10+.16*r.random())*np.cos(pet*a+ph+.5*np.sin(a+3*ph)) if pet else 0)+.06*np.sin(a*r.integers(7,13)+ph)+wob);o=np.zeros_like(x)
            for q in range(rings_): t=(q+.9)/rings_;o=np.maximum(o,np.exp(-((d-t)/(.14/rings_**.5))**2)*(.55+.45*np.sin(a*r.integers(13,24)+ph*q))*r.uniform(.6,1.))
            o=np.maximum(o,np.exp(-(d/.17)**2)*.9)
            if R_>.012:                                                                      # thread bites in pleats: rays of undyed cloth run out from the knot and fade
                ns=int(r.integers(11,19));ra=np.sin(a*ns*.5+ph+.6*np.sin(a*3+ph));o=np.maximum(o,np.exp(-((d-.72)/.52)**2)*np.abs(ra)**5*(.55+.35*np.sin(a*2.7+ph*2)));o=np.maximum(o,.30*np.exp(-(d/1.15)**4))
            if R_>.012: g_=r.random()*6.28;o=o*np.clip(.80+r.uniform(0,.55)*np.cos(a-g_)+.22*np.sin(3.1*x/R_+2.2*np.sin(2.3*y/R_+ph)+ph),.12,1.1);o=np.maximum(o,r.uniform(0,.30)*np.exp(-((x*np.cos(g_)+y*np.sin(g_))/R_-.8)**2/.5-((-x*np.sin(g_)+y*np.cos(g_))/R_)**2/.35))   # one side bitten tighter; dye crept in from the other
            o=o*st*np.clip((2.25-np.hypot(x,y)/R_)/.4,0,1);M_[y0:y1,x0:x1]=np.maximum(M_[y0:y1,x0:x1],o)
        def stitch(f,t0,t1,step=.021,s=.0085):
            for t in np.arange(t0,t1,step): x,y=f(t);tie(x+r.normal(0,.0025),y+r.normal(0,.0025),s,0,1,.9)
        def border(): 
            for x in(.055,1.195): stitch(lambda t:(x+.006*math.sin(t*5),t),0,4.2,.05*sc,.018)
        k=c%8;z=c//8
        if k==0:                                                                             # little stars, close
            for i,y in enumerate(np.arange(.08,4.2,.15*sc)):
                for x in np.arange(.06+.09*(i%2),1.25,.18*sc): tie(x+r.normal(0,.014),y+r.normal(0,.014),.050*sc,5 if z else 6,1)
        elif k==1:                                                                           # large medallions between rows of small ones
            y=r.uniform(.3,.7)
            while y<4.3:
                R0=r.uniform(.28,.42);tie(.625,y,R0,8,5);n=int(r.integers(9,14));[tie(.625+(R0+.13)*math.cos(a),y+(R0+.13)*math.sin(a),.055,5,1) for a in np.arange(n)*6.283/n];stitch(lambda t:(t,y+R0+.30+.02*math.sin(t*6)),.02,1.25);y+=2*R0+.62
            border()
        elif k==2:                                                                           # pleated and wrapped: wavering stripes
            wv=.030*nz(1.3,3)+.009*nz(.25,3);q=np.sin(((X if z else X+.25*Y)+wv)*2*np.pi/(.052*sc));M_=np.clip((q-.40)*1.6,0,1)*(.30+.70*np.clip(.5+.6*nz(.10,3),0,1))
        elif k==3:                                                                           # sown grain, thinning to the ends
            for i,y in enumerate(np.arange(.07,4.2,.10*sc)):
                for x in np.arange(.06+.055*(i%2),1.25,.11*sc):
                    if r.random()<.93-.35*abs(y-2.1)/2.1*z: tie(x+r.normal(0,.008),y+r.normal(0,.008),.028*sc,0,1)
        elif k==4:                                                                           # butterflies, no two alike, scattered between stitched lines
            y=.16
            while y<4.2:
                x=.17+(.155 if int(y*10)%2 else 0)
                while x<1.2:
                    b=r.uniform(.95,1.15);an=r.normal(0,.12);ca,sa=math.cos(an),math.sin(an);[tie(x+(sx*.050*ca-sy*.036*sa)*b,y+(sx*.050*sa+sy*.036*ca)*b,(.048 if sy<0 else .034)*b,3,1) for sx in(-1,1) for sy in(-1,1)];x+=.31+r.normal(0,.012)
                h=r.uniform(.29,.33);am,ph=r.uniform(.004,.03),r.random()*6
                if r.random()<.6: stitch(lambda t:(t,y+h*.5+am*math.sin(t*7+ph)),.02,1.25)
                y+=h
        elif k==5: pass                                                                      # plain vat blue
        elif k==6:                                                                           # snow crystals, two sizes, loose
            for i,y in enumerate(np.arange(.12,4.2,.21*sc)):
                for q,x in enumerate(np.arange(.10+.10*(i%2),1.25,.20*sc)): big=(q+i)%2==0;tie(x+r.normal(0,.010),y+r.normal(0,.010),.088 if big else .046,6 if z else 7,2 if big else 1)
        else:                                                                                # crossing vines with blossoms
            for q in range(3):
                f1,p1=r.uniform(3.2,5.),r.random()*6;x0=.21+.41*q;[stitch(lambda t:(x0+s*.10*math.sin(t*f1+p1),t),0,4.2,.034,.0125) for s in(-1,1)]
                for t in np.arange(.2,4.2,3.1416/f1): tie(x0,t+r.normal(0,.03),.056*r.uniform(.8,1.3),5,2)
        M_=cv2.GaussianBlur(np.clip(M_,0,1),(0,0),1.5);bl=cv2.GaussianBlur(M_,(0,0),17);w=np.clip(.82*M_+.26*bl+.030*nz(.05,3)*(M_>.02),0,1);deep=r.uniform(.12,.95);dk=np.clip(deep+.10*nz(1.6,3)+.035*nz(.10,3)+.05*cv2.GaussianBlur(np.tile(r.standard_normal((1,W_)).astype('f4'),(H_,1)),(0,0),8)*4+((.55*(Y/4.2-.5)*1.5) if k==5 and z==0 else 0),0,1);hem=((X<.020)|(X>1.23));pl=np.abs(np.sin(np.pi*(X+.035*nz(1.1,2))/r.uniform(.075,.15)+r.random()*3))**.7;dk=np.clip(dk+(.20*pl-.12)*np.clip(.6+.5*nz(.8,3),0,1.3),0,1)
        dk=np.clip(dk+.16*hem,0,1);w=w*(1-.8*hem);dk,w=dk[...,None],w[...,None];ind=np.array([.007,.020,.068])*dk+np.array([.075,.150,.285])*(1-dk);o=ind*(1-w)+np.array([.56,.63,.68])*w;warp=(1+.05*np.repeat(r.standard_normal((1,W_)),H_,0)+.05*np.repeat(r.standard_normal((H_,1)),W_,1))[...,None];o=o*warp
        s=np.where(o<.0031308,o*12.92,1.055*np.maximum(o,1e-5)**(1/2.4)-.055);out[:,c*W_:(c+1)*W_]=(np.clip(s,0,1)*255).astype('u1')[...,::-1]
    cv2.imwrite(p,out);return p
def crumple():
    """wrung by hand and dried on the rail: a field of sharp little ridges that meet at points, tileable, 1.4 m"""
    p=R+'geo/tex/crumple.png'
    if os.path.exists(p): return p
    n=1400;r=np.random.default_rng(4);Y,X=np.mgrid[0:n,0:n].astype('f4')/n*2*np.pi;h=np.zeros((n,n),'f4')
    for k in range(170):
        f=1+int(r.gamma(2.,1.6));a,b=int(r.integers(-f,f+1)),int(r.integers(1,f+2));ph=r.random()*6.28;d=a*X+b*Y+ph+.5*np.sin(X*r.integers(1,4)+r.random()*6)+.4*np.sin(Y*r.integers(1,4)+r.random()*6);w=np.exp(2.2*(np.cos(X*r.integers(1,3)-r.random()*6.28)+np.cos(Y*r.integers(1,3)-r.random()*6.28)-1.4));q=(np.arcsin(np.sin(d))/1.57);h+=np.clip(w,0,1)*np.abs(q)/math.hypot(a,b)*r.uniform(.4,1.)
    h=h-cv2.GaussianBlur(h,(0,0),90);h=(h-h.min())/np.ptp(h);cv2.imwrite(p,(h*65535).astype('u2'));return p
def bake(rows,frames=132,force=False):
    """solve every cloth once and keep it; three at a time"""
    from concurrent.futures import ProcessPoolExecutor
    D=R+'geo/cloth/';os.makedirs(D,exist_ok=True);J=[]
    for q in rows:
        k=f"{q['w']:.3f}_{q['hf']:.3f}_{q['hb']:.3f}_{q['seed']}_{q['gust']:.2f}_{frames}_b"+(f"_{q['full']:.2f}" if q.get('full') else '');q['key']=D+k+'.npy'
        if force or not os.path.exists(q['key']): J.append((q['w'],q['hf'],q['hb'],q['seed'],frames,q['gust'],q['key'],q.get('full')))
    if J:
        with ProcessPoolExecutor(3) as X: list(X.map(one,J))
def one(a): w,hf,hb,seed,fr,gu,p,fu=a;i,o=clothsim.sim(w,hf,hb,seed,frames=fr,gust=gu,full=fu);np.save(p,o.astype('f4'));np.save(p[:-4]+'_i.npy',np.array([i['nu'],i['nv'],i['W'],i['L'],i['nf'],i['hb']]));return p
def m_dyed():
    """damp cotton: plain weave that shows near the lens, light through it blue-green, doubled where front and back overlap"""
    g=NT('dyed');M=g.math;uv=g('TexCoord').outputs['UV'];im=g('TexImage',_set={'image':bpy.data.images.load(atlas2()),'interpolation':'Cubic'},Vector=uv).outputs[0];wet=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];wt=g('SeparateColor',i0=wet).outputs[0];p=g('NewGeometry').outputs['Position'];s=g('SeparateXYZ',Vector=uv);u,v=M('MULTIPLY',s.outputs[0],NP*1.25),M('MULTIPLY',s.outputs[1],4.2);L=g('LightPath').outputs['Ray Length'];nr=g.ramp(L,4.2,1.2)
    th=M('MULTIPLY',M('SINE',M('MULTIPLY',u,2*math.pi/.0016)),M('SINE',M('MULTIPLY',v,2*math.pi/.0018)));sl=g.noise(g.scale(uv,(NP*1.25*60,4.2*900,1)),1.,2,.5);cr=g.noise(p,16.,6,.66);im=g.mix(1.,im,g.mix(sl,(.86,.87,.88),(1.12,1.11,1.10)),'MULTIPLY');im=g.mix(M('MULTIPLY',wt,.62),im,g.mix(1.,im,(.40,.44,.50),'MULTIPLY'));ci=bpy.data.images.load(crumple(),check_existing=True);ci.colorspace_settings.name='Non-Color';ck=g('TexImage',_set={'image':ci,'interpolation':'Cubic'},Vector=g.scale(uv,(NP*1.25/1.4,4.2/1.4,1))).outputs[0];ck=g('SeparateColor',i0=ck).outputs[0];h=M('ADD',M('ADD',M('MULTIPLY',M('MULTIPLY',th,nr),.0004),M('MULTIPLY',cr,.004)),M('MULTIPLY',ck,.034));bn=g.bump(h,1.,1.)
    b=g('BsdfPrincipled',Base_Color=im,Roughness=M('SUBTRACT',.92,M('MULTIPLY',wt,.34)),Normal=bn);b.inputs['Sheen Weight'].default_value=.12;b.inputs['Specular IOR Level'].default_value=.30;t=g('BsdfTranslucent',Color=g('HueSaturation',Hue=.488,Saturation=.94,Value=1.45,Fac=1.,Color=im).outputs[0],Normal=bn);m=g('MixShader');m.inputs[0].default_value=.50;g.put(m.inputs[1],b);g.put(m.inputs[2],t);return g.done(m)
class Hung:
    def __init__(s,rows,t0=0.):
        """rows: dict(xy centre, a rail heading, z rail top, w, hf, hb, seed, pat, wet, gust)"""
        s.q=rows;s.D=[np.load(q['key'],mmap_mode='r') for q in rows];V,F,U,C=[],[],[],[];nv0=0;s.t0=t0;s.E=[]
        for q in rows:
            nu,nv,W,L,nf,hb=np.load(q['key'][:-4]+'_i.npy');nu,nv=int(nu),int(nv);i=np.arange(nu*nv).reshape(nv,nu);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);r=np.random.default_rng(q['seed']+77);J,I=np.meshgrid(np.arange(nv)/(nv-1),np.arange(nu)/(nu-1),indexing='ij');u=I*min(1,q['w']*1.0/1.25+.1);u=1-u if r.random()<.5 else u;l=J*L+r.uniform(0,max(0.,4.2-L));l=np.where(l>4.19,8.38-l,l);uv=np.stack([(q['pat']+.004+u*.992)/NP,1-l/4.2],-1).reshape(-1,2);s.E.append(s.edge(q,I,J,W,L));dr=np.abs(J*L-hb);w_=np.clip((dr-(1-q['wet'])*max(L-hb,hb)+.5*np.sin(I*9+q['seed'])*.3)/.7,0,1)*(q['wet']>0);F.append(f+nv0);U.append(uv[f]);C.append(np.repeat(w_.reshape(-1)[f][...,None],3,-1));nv0+=nu*nv
        s.n=nv0;s.o=mesh('zaran',s.pts(0.),np.concatenate(F),m_dyed(),uv=np.concatenate(U),col=np.concatenate(C),smooth=True);m=s.o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=1;print('hung',len(rows),nv0)
    def edge(s,q,I,J,W,L):
        """nothing cut by hand is straight: selvedges draw in and curl, hems pucker"""
        k=float(q.get('curl',0.));r=np.random.default_rng(q['seed']+5);o=np.zeros((I.size,3))
        if not k: return o
        z=J*L;a=I*W;b=(1-I)*W;e=J*L;c=(1-J)*L;n=lambda x,s_:sum(np.sin(x*f+r.random()*6.28)*g for f,g in((s_,1.),(s_*2.3,.7),(s_*4.7,.45),(s_*9.1,.25)))/1.6
        for d,sg in((a,1.),(b,-1.)): w=np.exp(-(d/.030)**1.4);o[:,1]+=(k*w*(.010*n(z,9.)+.006)).ravel();o[:,0]+=(sg*k*np.exp(-d/.10)*(.0065*n(z,5.)+.004)).ravel()
        for d in(e,c): w=np.exp(-(d/.045)**1.3);o[:,1]+=(k*w*.0085*n(I*W,34.)).ravel();o[:,2]+=(k*w*.005*n(I*W,11.)).ravel()
        return o
    def pts(s,t):
        O=[]
        for q,d,e_ in zip(s.q,s.D,s.E): f=min(max((t+s.t0)*24,0),len(d)-1.001);i=int(f);w=f-i;p=d[i]*(1-w)+d[i+1]*w+e_;ca,sa=math.cos(q['a']),math.sin(q['a']);O.append(np.stack([q['xy'][0]+p[:,0]*ca-p[:,1]*sa,q['xy'][1]+p[:,0]*sa+p[:,1]*ca,q['z']+p[:,2]],1))
        return np.concatenate(O)
    def update(s,t): morph(s.o,s.pts(max(t-.5/24,0.)),s.pts(t+.5/24),int(round(t*24)))
class Drips:
    """wet hems: beads that swell along the lowest edge, let go and fall; the low sun finds them"""
    def __init__(s,C,floor,n=420,seed=6):
        r=np.random.default_rng(seed);W=[];nv0=0
        for q in C.q:
            nu,nv,*_=np.load(q['key'][:-4]+'_i.npy');nu,nv=int(nu),int(nv)
            if q['wet']>.3: W+=[(nv0+(nv-1)*nu+i,q['wet']) for i in range(nu)]+[(nv0+i,q['wet']) for i in range(nu)]
            nv0+=nu*nv
        W=np.array(W);p=W[:,1]/W[:,1].sum();s.i=W[r.choice(len(W),min(n,len(W)),replace=False,p=p),0].astype(int);n=len(s.i);s.C,s.fl=C,floor;s.T=r.uniform(.9,4.2,n);s.ph=r.random(n)*s.T;s.r=r.uniform(.0014,.0027,n)
        import bmesh;b=bmesh.new();bmesh.ops.create_icosphere(b,subdivisions=2,radius=1.);s.v=np.array([v.co for v in b.verts]);f=np.array([[v.index for v in q.verts] for q in b.faces]);b.free();g=NT('drop');m=g.done(g('BsdfPrincipled',Base_Color=(.75,.86,.95),Roughness=0.,IOR=1.333,**{'Transmission_Weight':1.})) if 0 else None
        g=NT('drop');bs=g('BsdfGlass',Color=(.80,.90,.97),Roughness=0.,IOR=1.333);m=g.done(bs);k=len(s.v);s.o=mesh('drops',s.at(0.),(f[None]+np.arange(n)[:,None,None]*k).reshape(-1,3),m,smooth=True);print('drops',n)
    def at(s,t):
        P=s.C.pts(max(t,0.))[s.i];u=(t+s.ph)%s.T;hang=.62*s.T;fall=np.clip(u-hang,0,None);z=P[:,2]-.004-4.9*fall**2;gr=np.where(u<hang,np.clip(u/hang,.25,1),1.);R_=s.r*gr*(z>s.fl);st=1+.35*(u<hang)*gr;v=s.v[None]*R_[:,None,None]*np.stack([np.ones_like(st),np.ones_like(st),st],1)[:,None];c=np.stack([P[:,0],P[:,1],z],1);return (v+c[:,None]).reshape(-1,3)
    def update(s,t):
        a,b=s.at(t-.5/24),s.at(t+.5/24);k=len(s.v);j=(a.reshape(-1,k,3)[:,:,2].mean(1)<b.reshape(-1,k,3)[:,:,2].mean(1)-.05);A=a.reshape(-1,k,3);A[j]=b.reshape(-1,k,3)[j];morph(s.o,A.reshape(-1,3),b,int(round(t*24)))
class Fray:
    """raw hems: loose warp ends and a few long threads, moving with the cloth"""
    def __init__(s,C,seed=9,step=.0045):
        r=np.random.default_rng(seed);I,J_,W,N_=[],[],[],[];nv0=0;cols=[]
        for q in C.q:
            nu,nv,Wd,*_=np.load(q['key'][:-4]+'_i.npy');nu,nv=int(nu),int(nv);n=int(Wd/step)
            for row,nb in((nv-1,nv-3),(0,2)):
                u=np.sort(r.random(n))*(nu-1.001);i=u.astype(int);I.append(nv0+row*nu+i);J_.append(nv0+nb*nu+i);W.append(u-i);N_.append(np.full(n,1));cols.append(np.repeat([[.10,.16,.28]] if r.random()<.6 else [[.35,.42,.50]],n,0)*r.uniform(.5,1.4,(n,1)))
            nv0+=nu*nv
        s.i,s.j,s.w=np.concatenate(I),np.concatenate(J_),np.concatenate(W)[:,None];n=len(s.i);s.C=C;s.l=(r.gamma(1.5,.0034,n)+(r.random(n)<.012)*r.uniform(.02,.09,n))[:,None];s.d=r.normal(0,.55,(n,3));s.b=r.normal(0,1,(n,3));s.ph=r.random(n)*6.28;q=np.arange(n)[:,None]*6;F=np.concatenate([q+np.array([0,1,3,2]),q+np.array([2,3,5,4])]);cc=np.concatenate(cols);s.o=mesh('fray',s.at(0.),F,m_plain_('fray',(.10,.15,.26),.9));print('fray',n)
    def at(s,t):
        P=s.C.pts(max(t,0.));p=P[s.i]*(1-s.w)+P[s.i+1]*s.w;dn=p-(P[s.j]*(1-s.w)+P[s.j+1]*s.w);dn/=np.linalg.norm(dn,axis=1,keepdims=True)+1e-9;d=dn+s.d+np.array([0,0,-.4]);d[:,0]+=.25*np.sin(5*t+s.ph);d/=np.linalg.norm(d,axis=1,keepdims=True);x=np.cross(d,s.b);x/=np.linalg.norm(x,axis=1,keepdims=True)+1e-9;x*=.00016;m=p+d*s.l*.5+s.b*s.l*.06;e=p+d*s.l+np.array([0,0,-1.])*s.l*.25
        return np.stack([p-x,p+x,m-x,m+x,e-x*.6,e+x*.6],1).reshape(-1,3)
    def update(s,t): morph(s.o,s.at(t-.5/24),s.at(t+.5/24),int(round(t*24)))
def m_stain():
    """dye drips and wet footmarks on the slabs"""
    g=NT('stain');M=g.math;p=g('NewGeometry').outputs['Position'];s=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);k=g.ramp(g.noise(p,.55,6,.62),.50,.64);sp=g.ramp(g.noise(p,9.,3,.5),.62,.68);dr=g.ramp(g.noise(p,30.,2,.5),.66,.70);al=M('MAXIMUM',M('MULTIPLY',k,.80),M('MULTIPLY',M('MAXIMUM',sp,dr),g.ramp(g.noise(p,.9,4),.42,.60)));b=g('BsdfPrincipled',Base_Color=g.mix(g.noise(p,1.3,4),(.020,.026,.040),(.050,.052,.055)),Roughness=g.mix(g.ramp(g.noise(p,2.1,5),.40,.60),(.035,.035,.035),(.40,.40,.40)));m=g('MixShader');g.put(m.inputs[0],M('MULTIPLY',al,.86));g.put(m.inputs[1],g('BsdfTransparent'));g.put(m.inputs[2],b);return g.done(m)
def yard_shot():
    import film as f
    from people import line,dress
    sky('qwantani_late_afternoon_puresky',229);f.basin();S0,N0=560.,95.;c0=W2(S0,N0);buildings(*c0,2600,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<27);trees(*c0,1500,skip=lambda x,y:np.hypot(x-c0[0],y-c0[1])<24);K=Kit();K.lan=[];gz_=float(gs(S0))
    K.house(S0-13,S0+13,N0+8.5,7.5,2,1,skirt=True);K.house(S0-12,S0+13,-(N0-9.6),6.5,1,-1,skirt=False);K.sg=1;K.org=gz_
    K.box('plaster',S0-15.6,S0-15.2,N0-8,N0+8,-.5,3.1);K.box('stone',S0-15.7,S0-15.1,N0-8.1,N0+8.1,-.6,.8);K.box('kerb',S0-15.75,S0-15.05,N0-8.2,N0+8.2,3.1,3.3)
    for q in(-1,1): patch(K,(S0-15.4+q*.8,N0-8.4*1,3.3),(S0-15.4+q*.8,N0+8.4,3.3),(S0-15.4,N0+8.4,3.72),(S0-15.4,N0-8.4,3.72),.06,.03)
    K.ridge(S0-15.5,S0-15.3,N0,3.7);K.M['yard']=scan('k_yard','grey_stone_path',2.3,notile=True,wet=.5,sat=.6,val=.72,bump=1.6);K.box('yard',S0-17,S0+17,N0-9,N0+9,-.3,.12);r=np.random.default_rng(23);rows=[];rail=[];sag=[];pat=list(r.permutation(NP))*4
    for i,s in enumerate(np.r_[S0+7.6,S0+5.2,S0+3.1,S0+.6,S0-1.9,S0-4.6,S0-7.4,S0-10.6]):
        z=gz_+r.uniform(3.3,4.35);ya=r.normal(0,.055);sag.append(r.uniform(.07,.20));rail.append((s,z,ya));x=-6.9+r.uniform(0,.8);op=1.15*math.sin(i*1.45+.6)                    # the gap the bird slips through wanders from rail to rail
        while x<6.4:
            w=float(r.choice([.55,.9,1.15,1.35],p=[.12,.30,.35,.23]))*r.uniform(.92,1.06)
            if abs(x+w/2-op)>w/2+.42:
                H=z-gz_-.12;hf=min(H-r.uniform(.12,.9),r.uniform(1.9,3.7));hb=min(H-.15,hf*r.choice([.28,.6,.92,.96])*r.uniform(.9,1.05));hb=min(hb,8.2-hf)
                if r.random()<.5: hf,hb=hb,hf
                c=W2(s,N0+x+w/2)+(EX*math.sin(ya)*0+EN*0);rows.append(dict(xy=c+EX*(x+w/2)*math.tan(ya),a=AX+np.pi/2-ya+r.normal(0,.012),z=z+.036-sag[-1]*math.sin(np.pi*(x+7)/14),w=w,hf=round(hf,3),hb=round(hb,3),seed=1000+len(rows),pat=int(pat[len(rows)%len(pat)]),wet=float(r.choice([0,0,.35,.7,1.])),gust=round(float(r.uniform(1.3,2.7)),2)))
            x+=w+(r.uniform(-.10,.18) if r.random()<.75 else r.uniform(.4,1.2))
    bake(rows);C=Hung(rows);DR=Drips(C,gz_+.125);FR=Fray(C);V,F=[],[];nv=0
    def rod(P,r_):
        nonlocal nv;v,q=tube(P,r_,12);V.append(v);F.append(q+nv);nv+=len(v)
    for (s,z,ya),sg_ in zip(rail,sag):                                                                      # green-gone-grey bamboo, nodes every forearm, lashed on forked poles
        y=np.linspace(-7.4,7.4,60);P=np.array([np.r_[W2(s,N0+q)+EX*q*math.tan(ya),z-sg_*math.sin(np.pi*(q+7.4)/14.8)] for q in y])+r.normal(0,.0025,(60,3));nd=np.arange(60)%3==0;rod(P,np.linspace(.036,.027,60)*(1+.13*nd))
        for q in(-7.1,-.2+r.normal(0,.3),7.1): 
            if abs(q)<1: q=3.4*r.choice([-1,1])
            c=np.r_[W2(s,N0+q)+EX*q*math.tan(ya),0];b=np.r_[c[:2]+r.normal(0,.12,2),gz_];rod(np.linspace(b,np.r_[c[:2],z+.22],16)+r.normal(0,.004,(16,3)),np.linspace(.052,.036,16)*(1+.10*(np.arange(16)%3==0)))
    mesh('poles',np.concatenate(V),np.concatenate(F),m_bamboo(),smooth=True)
    st=np.array([(S0-16,N0-8.5),(S0+16,N0-8.5),(S0+16,N0+8.5),(S0-16,N0+8.5)]);mesh('stains',np.c_[W2(st[:,0],st[:,1]),np.full(4,gz_+.1245)],[(0,1,2,3)],m_stain(),uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
    a_=np.linspace(0,2*np.pi,33)[:-1];Vv=np.concatenate([np.stack([R_*np.cos(a_),R_*np.sin(a_),0*a_+z],1) for R_,z in((.36,0),(.46,.25),(.50,.55),(.46,.80),(.49,.84),(.44,.86),(.42,.80),(.01,.78))]);Fv=[(j*32+i,j*32+(i+1)%32,(j+1)*32+(i+1)%32,(j+1)*32+i) for j in range(7) for i in range(32)];vat=mesh('vat',Vv,Fv,[m_plain_('vatclay',(.10,.055,.035),.35),m_plain_('dye',(.004,.010,.035),.08)],fmat=np.r_[np.zeros(6*32),np.ones(32)],smooth=True);q=np.array([(S0-12.8,N0-5.2),(S0-11.6,N0-5.5),(S0-12.9,N0-4.0),(S0-8.2,N0+6.4),(S0-3.4,N0-6.3),(S0-2.2,N0-6.4),(S0-12.2,N0+2.6),(S0-13.2,N0+1.7)]);instances(vat,np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.12)],np.arange(len(q))*1.,np.array([1,.9,1.1,1,.95,1.,1.05,.8]),'vats')
    for nm,pp in(('wicker_basket_01',[(S0+2.2,N0-1.9),(S0-6.2,N0+1.9),(S0-11.8,N0+.9)]),('chinese_stool',[(S0-5.6,N0+2.5),(S0-11.3,N0-1.4)]),('potted_plant_04',[(S0-14.2,N0-1.),(S0-14.3,N0+3.6),(S0-13.9,N0-6.4)]),('potted_plant_02',[(S0-14.4,N0+.4),(S0-14.2,N0+4.6)])):
        try: o=ph_model(nm)[0];q=np.array(pp);instances(o,np.c_[W2(q[:,0],q[:,1]),np.full(len(q),gz_+.12)],np.arange(len(q))*2.1,np.ones(len(q)),'pr_'+nm)
        except Exception as e: print('prop',nm,e)
    P=[dress(Person('Female_Adult_14','f_gestic_talk_relaxed_01',5,at=W2(S0-10.9,N0-.35),yaw=AX+.9,h=1.5,bai='old',grey=.6,stoop=.22),21),dress(Person('Female_Adult_09','f_walk_slow_02',9,path=line(W2(S0-9.2,N0-2.6),W2(S0-9.6,N0+2.6),.05,8),h=1.53,bai='old',grey=.4,stoop=.12),24),dress(Person('Female_Adult_09','f_walk_stroll_02',13,path=line(W2(S0-5.7,N0+3.6),W2(S0-5.9,N0-3.6),.05,8),h=1.6,bai='young'),26)]
    for p in P: p.acc=[q for q in p.acc if q[0]!='basket'] if getattr(p,'acc',None) else []
    K.lamps=[];K.flush();apply(vis=30000,H=420.,gain=.8,glow=.25);bpy.context.scene.cycles.diffuse_bounces=6;bpy.context.scene.cycles.max_bounces=12;n1=f.noise1;pos=lambda t:S0+10.6-2.35*t-.16*t*t
    gap=lambda s:np.interp(-s,[-(S0+7.6),-(S0+5.2),-(S0+3.1),-(S0+.6),-(S0-1.9),-(S0-4.6),-(S0-7.4)],[1.15*math.sin(i*1.45+.6) for i in range(7)]);sg=lambda s:np.mean([gap(s+q) for q in np.linspace(-.9,.9,9)])
    cam=lambda t:P3(pos(t),N0+sg(pos(t))+.10*n1(t,2,.5),1.95+.16*n1(t,3,.6)+.28*ease(t,2.5,5.));look=lambda t:P3(pos(t)-5.,N0+.72*sg(pos(t)-2.4)+.25*n1(t,5,.6),2.2+.22*n1(t,6,.7)+.15*ease(t,2.5,5.))
    RL=[S0+7.6,S0+5.2,S0+3.1,S0+.6,S0-1.9,S0-4.6,S0-7.4,S0-10.6]
    def foc(t):
        v=0.;w=0.
        for q in np.linspace(-.12,.12,9): s_=pos(t+q);d_=[s_-x for x in RL if s_-x>1.7];v+=min(d_) if d_ else 3.;w+=1
        return v/w
    def upd(t): C.update(t);DR.update(t);FR.update(t);[p.update(t,lambda x,y:gz_+.12) for p in P]
    return f.Shot(cam,look,46,lambda t:-.10*(sg(pos(t)-1.)-sg(pos(t)+1.))+.03*n1(t,7,.7),upd,dof=(lambda t:foc(t)+.05*n1(t,8,.4),4.5),dur=5.4,shut=.075)
def m_bamboo():
    g=NT('bamboo2');p=g('NewGeometry').outputs['Position'];n=g.noise(p,3.,5,.6);k=g.noise(p,24.,4,.6);return g.done(g('BsdfPrincipled',Base_Color=g.mix(k,g.mix(n,(.17,.14,.085),(.33,.27,.16)),g.mix(n,(.10,.085,.06),(.24,.21,.15))),Roughness=.55,Normal=g.bump(k,.003)))

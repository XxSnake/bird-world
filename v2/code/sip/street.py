"""street.py - Yu'er Road in ginkgo season, looking up at Cangshan Gate"""
from bai import *
from people import *
from PIL import Image,ImageDraw,ImageFont
import cv2
def sign_atlas():
    """shop boards: sixteen across, eight standing; painted, lacquered or cut into a plank, each written by another hand and faded by its own number of years"""
    from fontTools.ttLib import TTFont
    p=R+'geo/tex/signs.png';W=['玉洱银匠','大理乳扇','周城扎染','下关沱茶','喜洲粑粑','鲜花饼','白族刺绣','剑川木雕','手冲咖啡','巍山饵丝','普洱茶庄','风花客栈','甲马版画','漾濞核桃','梅子酒坊','苍洱书店'];Wv=['大理石雕','古城客栈','云南白药','白族银器','洱海鱼庄','雕梅','沱茶','扎染坊'];FN=[R+'fonts/'+q for q in('MaShanZheng-Regular.ttf','ZCOOLXiaoWei-Regular.ttf','YujiBoku-Regular.ttf','LXGWWenKaiTC-Bold.ttf')];CM=[TTFont(q).getBestCmap() for q in FN];r=np.random.default_rng(2)
    ST=[((58,36,22),(206,168,84),1),((24,21,20),(214,186,120),0),((92,24,20),(226,196,120),0),((112,82,52),(34,24,18),1),((196,186,164),(30,28,28),0),((34,44,48),(214,208,196),0),((74,50,32),(226,220,204),1),((20,46,78),(226,222,210),0)]
    A=np.zeros((3072,2048,3),'f4')
    def board(w,x,y,bw,bh,up):
        j=int(r.integers(0,len(ST)));bg,fg,wood=ST[j];ok=[q for q in range(len(FN)) if all(ord(c) in CM[q] for c in w)];ft=ImageFont.truetype(FN[int(r.choice(ok[:3] if len(ok)>1 else ok))],150 if len(w)>3 or up else 165);im=Image.new('L',(bw,bh),0);d=ImageDraw.Draw(im);n=len(w)
        if r.random()<.45: d.rectangle([13,13,bw-14,bh-14],outline=150,width=4)
        for k,c in enumerate(w):
            bb=ft.getbbox(c);cx,cy=(bw/2,bh*(k+1)/(n+1)) if up else (bw*(k+1)/(n+1),bh/2);d.text((cx-(bb[2]+bb[0])/2,cy-(bb[3]+bb[1])/2),c,font=ft,fill=255)
        a=np.asarray(im,'f4')/255.;yy,xx=np.mgrid[0:bh,0:bw].astype('f4');u=yy if not up else xx;v=xx if not up else yy;gr=np.sin(u*.9+2.2*np.sin(v*.006+j)+3*np.sin(u*.11+v*.002))*.5+.5 if wood else 0*xx
        lo=cv2.resize(r.random((7,17)).astype('f4'),(bw,bh),interpolation=cv2.INTER_CUBIC);hi=cv2.GaussianBlur(r.random((bh,bw)).astype('f4'),(0,0),1.6);hi=(hi-hi.mean())/hi.std();wear=np.clip((lo-.55)*2.2+.35*hi,0,1)*r.uniform(.25,.75);B=np.array(bg,'f4')*(1-.30*gr[...,None])*(.80+.35*lo[...,None]);C=B+(np.array(fg,'f4')-B)*(a*(1-wear))[...,None];C*=(.96+.04*hi)[...,None];drip=np.clip(np.interp(yy/bh,[0,.25,1],[.35,.08,0])*(.5+.5*np.sin(xx*.05+3*lo)),0,1);C=C*(1-drip[...,None])+np.array([70,64,56],'f4')*drip[...,None];A[y:y+bh,x:x+bw]=C
    for i,w in enumerate(W): board(w,(i%2)*1024,(i//2)*256,1024,256,False)
    for i,w in enumerate(Wv): board(w,i*256,2048,256,1024,True)
    Image.fromarray(A.clip(0,255).astype('u1')).save(p);return p
def put_signs(K):
    """seen from the road every board reads from left to right, on either side of the street; what hangs out over the pavement is written on both faces"""
    g=NT('signs');im=bpy.data.images.load(sign_atlas());p=g('NewGeometry').outputs['Position'];c=g.mix(1.,g('TexImage',_set={'image':im},Vector=g('TexCoord').outputs['UV']).outputs[0],g.mix(g.noise(p,3.,5,.6),(.62,.61,.60),(1.05,1.05,1.05)),'MULTIPLY');m=g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.6));V,U=[],[]
    for i,(s,n,z,w,h,sg,org,vert) in enumerate(K.signs):
        k=int(K.rng.integers(0,16));b=.03;K.sg,K.org=sg,org
        if vert:
            k%=8;u0,u1,v0,v1=k/8,(k+1)/8,0.,1/3;w,h=.40,1.45
            for e in(1,-1):                                                                  # e=1: the face one sees looking down the road to the west, north on the right hand
                a,b_=(n-w/2,n+w/2) if (sg*e)>0 else (n+w/2,n-w/2);q=np.array([[s+e*.016,a,z-h/2],[s+e*.016,b_,z-h/2],[s+e*.016,b_,z+h/2],[s+e*.016,a,z+h/2]]);V.append(np.c_[W2(q[:,0],q[:,1]*sg),q[:,2]+org]);U.append([(u0,v0),(u1,v0),(u1,v1),(u0,v1)])
            K.box('dark',s-.012,s+.012,n-w/2,n+w/2,z-h/2,z+h/2);K.box('dark',s-.012,s+.012,n+w/2,n+.42,z+h/2-.06,z+h/2-.03);continue
        u0,v0=(k%2)*.5,1-(k//2+1)/12;u1,v1=u0+.5,v0+1/12;q=np.array([[s-w/2,n,z-h/2],[s+w/2,n,z-h/2],[s+w/2,n,z+h/2],[s-w/2,n,z+h/2]]);uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        if sg<0: uv=[uv[1],uv[0],uv[3],uv[2]]
        V.append(np.c_[W2(q[:,0],q[:,1]*sg),q[:,2]+org]);U.append(uv);K.box('dark',s-w/2,s+w/2,n+.01,n+.05,z-h/2-b,z+h/2+b)
    if V: mesh('signs',np.concatenate(V),np.arange(4*len(V)).reshape(-1,4),m,uv=np.array(U,float))
def patch(K,p00,p10,p11,p01,lift,bow=.22,m='dark'):
    """hip-roof side: eave p00-p10, top p01-p11, swept-up corners"""
    p00,p10,p11,p01=[np.array(q,float) for q in(p00,p10,p11,p01)];e=p10-p00;L=np.linalg.norm(e);e/=L;up=(p01+p11)/2-(p00+p10)/2;H=np.linalg.norm(up);a=np.dot(p01-p00,e);b=L-np.dot(p11-p00,e);nu,nv=int(L/.235),int(H/.165);x,v=np.meshgrid((np.arange(nu)+.5)*L/nu,(np.arange(nv)+.3)/nv);x,v=x.ravel(),v.ravel();k=(x>a*v-.1)&(x<L-b*v+.1);x,v=x[k],v[k]
    z=lambda x,v:-bow*4*v*(1-v)+lift*np.abs(2*np.clip((x-a*v)/np.maximum(L-(a+b)*v,.1),0,1)-1)**5*(1-v)**1.5;f=lambda x,v:p00+e*x[:,None]+up*v[:,None]+np.array([0,0,1.])*z(x,v)[:,None];P=f(x,v);r=K.rng;Y=f(x,v+.01)-P;Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=f(x+.05,v)-P;X/=np.linalg.norm(X,axis=1,keepdims=True);flip=np.cross(X,Y)[:,2].mean()<0
    if flip: X=-X
    K.tiles.append(K.world(P+[0,0,.03],X+r.normal(0,.03,X.shape),Y+r.normal(0,.03,Y.shape)));g=np.linspace(0,1,13);q=np.linspace(0,1,7)
    for i in range(12):
        for j in range(6):
            c=[];
            for a_,b_ in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): vv=q[b_];xx=a*vv+(L-(a+b)*vv)*g[a_];c.append(f(np.array([xx]),np.array([vv]))[0]-[0,0,.06])
            K.tri(m,c[::-1] if flip else c);c2=[w-[0,0,.10] for w in c];K.tri('brown',c2 if flip else c2[::-1])
def hip(K,s0,s1,n0,n1,z,ov,rise,inset,lift):
    a=[(s0-ov,n0-ov,z),(s1+ov,n0-ov,z),(s1+ov,n1+ov,z),(s0-ov,n1+ov,z)];i=inset;t=[(s0+i,n0+i,z+rise),(s1-i,n0+i,z+rise),(s1-i,n1-i,z+rise),(s0+i,n1-i,z+rise)]
    for k in range(4): j=(k+1)%4;patch(K,a[k],a[j],t[j],t[k],lift)
    if not GATE['old']: return
    q=np.random.default_rng(int(z*100));v=np.linspace(-.10,1,26);A,T=np.array(a,float),np.array(t,float);fz=lambda v,edge:-.22*4*np.clip(v,0,1)*(1-np.clip(v,0,1))+lift*edge*(1-np.clip(v,0,1))**1.5
    for k in range(4):                                                                       # the four hips: a mortared ridge over each, its foot curling up beyond the eave
        P=A[k]+(T[k]-A[k])*v[:,None];P[:,2]+=fz(v,1.)+np.maximum(-v,0)**1.6*9.+.02+np.convolve(q.normal(0,.014,30),np.ones(5)/5,'valid');w=np.interp(v,[-.10,0,.12,1],[.035,.085,.105,.105]);h=np.interp(v,[-.10,0,.12,1],[.10,.22,.27,.27])
        sweep(K,P,w,h,'gband');sweep(K,P+[0,0,.03]+np.c_[0*v,0*v,h-.055],w*1.32,0*h+.05,'kerb');sweep(K,P[2:]+[0,0,.02],w[2:]*1.25,0*h[2:]+.045,'kerb')
        for u in(.055,.10,.145,.19): i=int(np.interp(u,v,np.arange(26)));c=P[i]+[0,0,h[i]];K.box('gband',c[0]-.05,c[0]+.05,c[1]-.05,c[1]+.05,c[2],c[2]+.20)      # the small beasts
        j=(k+1)%4;e=A[j]-A[k];L=np.linalg.norm(e);e/=L;n=int(L/.235);o=np.array([e[1],-e[0],0.]);o*=np.sign((A[k]-A.mean(0))@o)
        for i in range(n):                                                                   # round tile ends along the eave, one or another missing
            if q.random()<.05: continue
            x=(i+.5)/n;c=A[k]+(A[j]-A[k])*x+[0,0,lift*abs(2*x-1)**5+.015+q.normal(0,.008)]+o*.06;K.box('gband',c[0]-.055,c[0]+.055,c[1]-.055,c[1]+.055,c[2]-.045,c[2]+.085)
def sweep(K,P,w,h,m):
    """a bar with a flat back laid along points P: half width w, height h"""
    T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);S=np.cross(T,[0,0,1.]);S/=np.linalg.norm(S,axis=1,keepdims=True);w=w[:,None];U=np.array([0,0,1.])*h[:,None];R=np.stack([P-S*w,P+S*w,P+S*w*.86+U,P-S*w*.86+U],1);Q=[]
    for i in range(len(P)-1):
        for j in range(4): Q+=[R[i][j],R[i][(j+1)%4],R[i+1][(j+1)%4],R[i+1][j]]
    Q+=list(R[0][::-1])+list(R[-1]);q=np.array(Q,float)[::-1];w_=q.copy();w_[:,:2]=W2(q[:,0],q[:,1]*K.sg);w_[:,2]+=K.org;K.add(m,w_,q[:,1:])
FRONT=[False];WEST=[-168.]
TREE0=[40.]                                                  # the avenue ends forty metres before the gate; between them the way lies open
HEDGE=[True]                                                 # low shrubs between the trunks; from the air, a few of them standing on bare paving look forgotten there
GATE=dict(m='brick',old=False,ring=True)                                                                 # old: merlons of a wall that has been mended for centuries, a proper ring of cut stones round the arch
def gate(K,s0=-31.,s1=-18.):
    K.sg=1;K.org=float(gs(-18))-.2;H=8.8;W=19.;aw=2.7;ah=3.3;B_=GATE['m'];old=GATE['old'];q_=np.random.default_rng(404)
    for sd in(-1,1): K.box(B_,s0,s1,sd*aw,sd*W,-2,H)
    x=np.linspace(-aw,aw,29)
    for a,b in zip(x[:-1],x[1:]):
        c=(a+b)/2;K.box(B_,s0,s1,a,b,ah+math.sqrt(max(0,aw*aw-(min(abs(a),abs(b)) if old else c)**2)),H);z=ah+math.sqrt(max(0,(aw)**2-c*c))
        if not old: K.box('kerb',s1-.02,s1+.10,a,b,z-.02,z+.42)
    for sd in(-1,1): old or K.box('kerb',s1-.02,s1+.10,sd*aw,sd*(aw+.45),0,ah+.2)
    if old and GATE['ring']: ring(K,s1,aw,ah,q_)
    K.par=[]
    for e in(s0,s1-.5):
        K.box(B_,e,e+.5,-W,W,H,H+.55)
        for n in np.arange(-W,W-.5,1.5):
            if not old: K.box(B_,e,e+.5,n,n+.9,H+.55,H+1.3);continue
            a,b=n+q_.normal(0,.03),n+.9+q_.normal(0,.03);t=H+1.3+q_.normal(0,.018);t=t if q_.random()>.16 else t-q_.uniform(.09,.3);K.box(B_,e+q_.normal(0,.012),e+.5,a,b,H+.55,t);e>s0 and K.par.append((a,b,t))
            if q_.random()<.8: K.box('kerb',e-.04,e+.54,a-.03,b+.03,t,t+.07)                    # capping slab, some are gone
    K.box('kerb',s1,s1+.12,-W,W,H-.35,H-.15);r=K.rng;T0=len(K.tiles);old and (K.box('deck',s0+.5,s1-.5,-W+.02,W-.02,H,H+.03),[K.box(B_,s0,s1,sd*(W-.35),sd*W,H,H+.9) for sd in(-1,1)],[K.box('kerb',s0-.03,s1+.03,sd*(W-.40),sd*(W+.05),H+.9,H+.98) for sd in(-1,1)]);a0,a1,b0,b1=s0+2.6,s1-2.6,-8.2,8.2;z=H+.3;K.box('kerb',a0-1,a1+1,b0-1,b1+1,H,z)
    def storey(a0,a1,b0,b1,z,h,nb):
        K.box('brown',a0+.6,a1-.6,b0+.6,b1-.6,z,z+h)
        for i in range(nb+1):
            n=b0+(b1-b0)*i/nb
            for s in(a0,a1): K.box('red',s-.17,s+.17,n-.17,n+.17,z,z+h)
        for i in range(nb):
            n,m=b0+(b1-b0)*i/nb+.25,b0+(b1-b0)*(i+1)/nb-.25;w=(m-n)/4
            for j in range(4):
                q=n+j*w;K.box('red',a1-.62,a1-.52,q+.02,q+w-.02,z+.1,z+h-.6);K.box('paper' if old else 'black',a1-.53,a1-.505,q+.12,q+w-.12,z+h*.36,z+h-.75)
                if old: [K.box('gilt',a1-.52,a1-.50,q+.14,q+w-.14,z+u_,z+u_+.03) for u_ in(.22,h*.36-.12)];K.box('gilt',a1-.52,a1-.50,q+w*.5-.045,q+w*.5+.045,z+.40,z+h*.36-.32)
                for t in np.linspace(q+.12,q+w-.12,5): K.box('red',a1-.52,a1-.49,t-.012,t+.012,z+h*.36,z+h-.75)
                for t in np.arange(z+h*.36,z+h-.75,.2): K.box('red',a1-.52,a1-.49,q+.12,q+w-.12,t-.012,t+.012)
            K.lan.append((a1+.55,(n+m)/2,z+h-.75))
        for s in(a0,a1): K.box('goods2',s-.13,s+.13,b0-.1,b1+.1,z+h-.5,z+h-.12);K.box('goods5',s-.1,s+.1,b0-.1,b1+.1,z+h-.12,z+h+.12)
        for n in np.arange(b0,b1+.1,.62):
            for s,d in((a0,-1),(a1,1)): K.box('goods2',s,s+d*.75,n-.06,n+.06,z+h-.02,z+h+.12);K.box('brown',s,s+d*.45,n-.09,n+.09,z+h-.16,z+h)
        if old:                                                                              # painted beams all round, two tiers of brackets over them, papered side bays
            for s,d in((a0,-1),(a1,1)): K.box('caihua',s+d*.14,s+d*.19,b0-.1,b1+.1,z+h-.66,z+h-.06);K.box('caihua',s+d*.72,s+d*.77,b0-.7,b1+.7,z+h+.10,z+h+.30)
            for n,d in((b0,-1),(b1,1)): K.box('caihua',a0-.1,a1+.1,n+d*.14,n+d*.19,z+h-.66,z+h-.06);K.box('goods2',a0-.1,a1+.1,n-.13,n+.13,z+h-.5,z+h-.12)
            for k,n in enumerate(np.arange(b0,b1+.1,(b1-b0)/round((b1-b0)/.86))):
                for s,d in((a0,-1),(a1,1)): c_=('dgb','dgg')[k%2];K.box(c_,s,s+d*.34,n-.09,n+.09,z+h-.08,z+h+.06);K.box(c_,s,s+d*.62,n-.07,n+.07,z+h+.07,z+h+.19);K.box('gilt',s+d*.62,s+d*.64,n-.07,n+.07,z+h+.07,z+h+.19);K.box(c_,s+d*.24,s+d*.36,n-.27,n+.27,z+h+.06,z+h+.15)
            for k,s in enumerate(np.arange(a0,a1+.1,(a1-a0)/round((a1-a0)/.86))):
                for n,d in((b0,-1),(b1,1)): c_=('dgb','dgg')[k%2];K.box(c_,s-.09,s+.09,n,n+d*.34,z+h-.08,z+h+.06);K.box(c_,s-.07,s+.07,n,n+d*.62,z+h+.07,z+h+.19)
            for n,d in((b0+.6,-1),(b1-.6,1)):
                q_n=3;w=(a1-a0-1.4)/q_n
                for j in range(q_n): x=a0+.7+j*w;K.box('red',x+.05,x+w-.05,n,n+d*.06,z+.1,z+h-.7);K.box('paper',x+.18,x+w-.18,n+d*.06,n+d*.07,z+h*.36,z+h-.85);[K.box('red',t-.014,t+.014,n+d*.07,n+d*.10,z+h*.36,z+h-.85) for t in np.linspace(x+.18,x+w-.18,7)];[K.box('red',x+.18,x+w-.18,n+d*.07,n+d*.10,t-.012,t+.012) for t in np.arange(z+h*.36,z+h-.85,.2)]
        for i in range(nb*6): n=b0+(b1-b0)*i/(nb*6);K.box('red',a1+.85,a1+.9,n-.02,n+.02,z,z+.8) if z<H+1 else None
        if z<H+1: K.box('red',a1+.82,a1+.93,b0-.8,b1+.8,z+.78,z+.88)
    storey(a0,a1,b0,b1,z,3.9,5);hip(K,a0,a1,b0,b1,z+3.95,1.75,1.25,1.0,1.05);z2=z+5.0;storey(a0+1.3,a1-1.3,b0+1.5,b1-1.5,z2,2.7,5);z3=z2+2.75;c=(a0+a1)/2;hip(K,a0+1.3,a1-1.3,b0+1.5,b1-1.5,z3,1.7,2.5,2.35,1.2);K.box('gband' if old else 'kerb',c-.16,c+.16,b0+3.6,b1-3.6,z3+2.35,z3+3.);[horn(K,c,e,d,z3,'gband' if old else 'kerb') for e,d in((b0+3.6,-1),(b1-3.6,1))]
    if old: K.sagk_age=True;[K.age.__setitem__(k,(float(q_.uniform(.25,.75)),float(q_.uniform(.7,1.2)))) for k in range(T0,len(K.tiles))];K.gate_tiles=(T0,len(K.tiles));[(K.box('gband',c-.13,c+.13,u_-.203,u_+.203,z3+3.02,z3+3.125+.012*math.sin(u_*9.1)+.16*math.cos((u_-(b0+b1)/2)/(b1-b0)*2.6)),K.box('gband',c-.09,c+.09,u_-.215,u_+.215,z3+3.02,z3+3.09+.16*math.cos((u_-(b0+b1)/2)/(b1-b0)*2.6))) for u_ in np.arange(b0+4.2,b1-4.1,.42)];[K.box('gband',c-w_,c+w_,(b0+b1)/2-w_,(b0+b1)/2+w_,z3+l_,z3+h_) for w_,l_,h_ in((.22,3.,3.35),(.15,3.35,3.62),(.19,3.62,3.80),(.09,3.80,4.12))];[K.box('kerb',c-.17,c+.17,b0+3.6,b1-3.6,z3+q-.03,z3+q+.03) for q in(2.42,2.96)]
def horn(K,c,e,d,z,m,n=22):
    """the upturned end of the main ridge: one swept piece that thins and curls toward the tip"""
    t=np.linspace(0,1,n+1);y=e+d*(1.30*t-.16*t**4);lo=z+2.84+1.02*t**2.1;h=.34*(1-.72*t**1.3)+.02;w=.13*(1-.62*t);R=[[(c-w[i],y[i],lo[i]),(c+w[i],y[i],lo[i]),(c+w[i]*.7,y[i]-d*.10*t[i],lo[i]+h[i]),(c-w[i]*.7,y[i]-d*.10*t[i],lo[i]+h[i])] for i in range(n+1)];Q=[]
    for i in range(n):
        for j in range(4): q=[R[i][j],R[i][(j+1)%4],R[i+1][(j+1)%4],R[i+1][j]];Q+=q if d>0 else q[::-1]
    q=R[n];Q+=q if d>0 else q[::-1];q=np.array(Q,float);w_=q.copy();w_[:,:2]=W2(q[:,0],q[:,1]*K.sg);w_[:,2]+=K.org;K.add(m,w_,q[:,1:])
def ring(K,s1,aw,ah,r,w=.52,n=25):
    """the mouth of the arch: wedge-shaped cut stones, none quite like its neighbour, standing a hand proud of the brick; below them the jambs in long and short blocks"""
    def block(p):
        """p: outline (n,z) of four corners, counter-clockwise seen from the street"""
        d=s1+.055+r.uniform(-.018,.022);V=[(s1-.35,*q) for q in p]+[(d,*q) for q in p];F=[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)];q=np.array([V[i] for f in F for i in f],float);u=np.array([[(p[i%4][0],p[i%4][1]+(.0 if i<4 else .37)) for i in f] for f in F],float).reshape(-1,2)+r.uniform(0,40,2);w_=q.copy();w_[:,:2]=W2(q[:,0],q[:,1]*K.sg);w_[:,2]+=K.org;K.add('ashlar',w_,u)
    a=np.linspace(0,np.pi,n+1)+np.r_[0,r.normal(0,.010,n-1),0]
    for a0,a1 in zip(a[:-1],a[1:]): g=.0035;R0,R1=aw-.03,aw+w+r.normal(0,.02);c=lambda t,R:(R*math.cos(t),ah+R*math.sin(t));block([c(a0+g,R0),c(a0+g,R1),c(a1-g,R1),c(a1-g,R0)])
    for sd in(-1,1):
        z=-.3;i=0
        while z<ah-.05:
            h=min(r.uniform(.34,.52),ah-z);h=ah-z if ah-z-h<.2 else h;w_=w+(.26 if i%2 else -.02)+r.normal(0,.02);n0,n1=sorted((sd*(aw-.03),sd*(aw+w_)));block([(n0,z+.004),(n1,z+.004),(n1,z+h-.004),(n0,z+h-.004)]);z+=h;i+=1
def plaque(s1=-18.):
    """the stone tablet over the arch, cut characters, a century of rain on it"""
    p=R+'geo/tex/gate.png';im=Image.new('RGB',(1200,420),(176,170,156));d=ImageDraw.Draw(im);d.rectangle([22,22,1177,397],outline=(92,86,76),width=9);ft=ImageFont.truetype(R+'fonts/MaShanZheng-Regular.ttf',300)
    for k,c in enumerate('门山苍'): bb=ft.getbbox(c);d.text((200+400*k-(bb[2]+bb[0])/2,210-(bb[3]+bb[1])/2),c,font=ft,fill=(38,34,31))
    im.save(p);g=NT('plaque');P=g('NewGeometry').outputs['Position'];c=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0];c=g.mix(1.,c,g.mix(g.ramp(g.noise(g.scale(P,(2.2,2.2,.35)),1.,6,.65),.35,.68),(1.,1.,1.),(.34,.33,.31)),'MULTIPLY');m=g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.85));z=float(gs(-18))-.2
    a,b=W2(s1+.09,-1.75),W2(s1+.09,1.75);mesh('plaque',[(*a,z+6.72),(*b,z+6.72),(*b,z+7.95),(*a,z+7.95)],[(0,1,2,3)],m,uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
def used(m):
    """twenty years of a small-town road. What the low sun shows is less its colour than its shine: tracks polished in stretches, never in one piece; cuts for pipes filled in with other asphalt; cracks poured full of bitumen;
    a net of hairlines where the ground has given; oil where cars wait, dust towards the kerb; and nowhere quite level"""
    g=NT.__new__(NT);g.m=m;g.t=m.node_tree;M=g.math;P=g('NewGeometry').outputs['Position'];sz=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);u,v=sz.outputs[0],sz.outputs[1];a_=M('ABSOLUTE',v);UV=lambda x,y,ou=0.:g('CombineXYZ',X=M('ADD',M('MULTIPLY',u,x),ou),Y=M('MULTIPLY',v,y),Z=0.)
    wv=M('MULTIPLY',M('SUBTRACT',g.noise(P,.16,3),.5),1.1);tk=g.ramp(M('ABSOLUTE',M('SUBTRACT',M('ABSOLUTE',M('SUBTRACT',M('ADD',a_,wv),2.2)),.76)),.44,.04);tk=M('MULTIPLY',M('MULTIPLY',tk,g.ramp(g.noise(UV(.10,.55),1.,5,.65),.38,.66,.04,1.)),g.ramp(g.noise(P,1.3,8,.78),.34,.66,.25,1.))
    bx=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=UV(.085,.215,3.3),Scale=1.,Randomness=.85);c3=g('SeparateColor',i0=bx.outputs[1]).outputs;jag=M('ADD',bx.outputs[0],M('MULTIPLY',M('SUBTRACT',g.noise(P,5.,4,.7),.5),.012));sz_=M('ADD',.13,M('MULTIPLY',c3[1],.17));on=M('GREATER_THAN',c3[0],.72);d_=M('SUBTRACT',jag,sz_);pt=M('MULTIPLY',g.ramp(d_,.004,-.004),on);rim=M('MULTIPLY',g.ramp(M('ABSOLUTE',d_),.013,.004),M('MULTIPLY',on,g.ramp(g.noise(P,.8,4,.6),.44,.62,0.,.45)))
    wob=g('VectorMath',_set={'operation':'ADD'},i0=P,i1=g('VectorMath',_set={'operation':'SCALE'},i0=g('TexNoise',Vector=P,Scale=1.1,Detail=6,Roughness=.7).outputs[1],Scale=1.3).outputs[0]).outputs[0]
    tar=M('MULTIPLY',g.ramp(g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=wob,Scale=.19).outputs[0],.0042,.0016),g.ramp(g.noise(P,.085,3,.6),.47,.54));tar=M('MAXIMUM',tar,rim)
    net=M('MULTIPLY',g.ramp(g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=wob,Scale=3.1).outputs[0],.024,.006),g.ramp(g.noise(P,.23,4,.65),.55,.66))
    oil=M('MULTIPLY',g.ramp(M('ABSOLUTE',M('SUBTRACT',a_,2.25)),.75,.05),g.ramp(g.noise(P,1.7,7,.78),.53,.66));spot=M('MULTIPLY',g.ramp(g('TexVoronoi',_set={'feature':'F1'},Vector=wob,Scale=.75).outputs[0],.17,.05),g.ramp(g.noise(P,.31,3),.52,.60));dust=M('MULTIPLY',g.ramp(M('ADD',a_,M('MULTIPLY',M('SUBTRACT',g.noise(P,.5,5,.7),.5),2.6)),3.1,4.5),.75);mot=g.ramp(g.noise(P,.75,9,.80),.30,.70,.35,1.45)
    swell=M('ADD',M('MULTIPLY',g.noise(P,.55,3,.5),.020),M('ADD',M('MULTIPLY',g.noise(P,3.2,4,.6),.0035),M('ADD',M('MULTIPLY',g.noise(P,46.,3,.7),.0034),M('SUBTRACT',M('MULTIPLY',tar,.004),M('ADD',M('MULTIPLY',net,.004),M('MULTIPLY',pt,.006))))))
    for b in [q for q in g.t.nodes if q.type=='BSDF_PRINCIPLED']:
        c0,r0,n0=(b.inputs[k].links[0].from_socket if b.inputs[k].links else None for k in('Base Color','Roughness','Normal'))
        if c0:
            c=g.mix(1.,c0,g.mix(g.noise(P,.21,6,.68),(.74,.75,.77),(1.20,1.18,1.14)),'MULTIPLY');agg=g.ramp(g.noise(P,95.,3,.75),.30,.70);c=g.mix(1.,c,g.mix(agg,(.66,.66,.67),(1.42,1.40,1.36)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(g.noise(P,27.,5,.85),.30,.70),(.70,.70,.71),(1.36,1.34,1.31)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(g.noise(UV(.35,3.2,1.7),1.,6,.72),.30,.70),(.82,.82,.83),(1.18,1.17,1.15)),'MULTIPLY');blo=M('MULTIPLY',g.ramp(g.noise(wob,1.15,3,.5),.585,.605),g.ramp(g.noise(P,.27,3),.42,.54));c=g.mix(M('MULTIPLY',blo,.60),c,(.030,.029,.028));drp=M('MULTIPLY',g.ramp(g.noise(wob,6.5,2,.5),.665,.685),g.ramp(M('ABSOLUTE',M('SUBTRACT',a_,2.1)),1.3,.3));c=g.mix(M('MULTIPLY',drp,.60),c,(.020,.019,.019));c=g.mix(M('MULTIPLY',pt,.80),c,g.mix(c3[2],(.034,.034,.035),(.092,.088,.082)));c=g.mix(M('MULTIPLY',tk,.55),c,(.046,.046,.048));mu=M('MULTIPLY',M('MULTIPLY',g.ramp(a_,2.2,4.3),g.ramp(g.noise(wob,.62,6,.68),.50,.66)),g.ramp(g.noise(P,11.,4,.75),.30,.62));c=g.mix(M('MULTIPLY',mu,.72),c,g.mix(g.noise(P,4.,3),(.060,.040,.020),(.150,.098,.036)));dr=M('MULTIPLY',g.ramp(M('ABSOLUTE',M('ADD',M('SUBTRACT',a_,3.35),M('MULTIPLY',M('SUBTRACT',g.noise(P,.35,5,.6),.5),1.9))),.30,.05),g.ramp(g.noise(P,.12,3),.50,.58));c=g.mix(M('MULTIPLY',dr,.55),c,(.040,.039,.038));c=g.mix(dust,c,(.150,.126,.098));c=g.mix(M('MULTIPLY',M('MAXIMUM',oil,spot),.72),c,(.017,.016,.016));c=g.mix(M('MULTIPLY',net,.60),c,(.022,.021,.020));g.put(b.inputs['Base Color'],g.mix(M('MULTIPLY',tar,g.ramp(g.noise(P,2.1,4,.7),.30,.62,.25,1.)),c,(.016,.016,.017)))
        sh=M('MULTIPLY',M('ADD',M('MULTIPLY',M('MULTIPLY',tk,M('ADD',.25,M('MULTIPLY',agg,1.2))),.085),M('ADD',M('MULTIPLY',oil,.10),M('ADD',M('MULTIPLY',spot,.10),M('MULTIPLY',pt,M('SUBTRACT',M('MULTIPLY',c3[1],.10),.06))))),mot);sh=M('MULTIPLY',sh,M('SUBTRACT',1.,dust))
        g.put(b.inputs['Roughness'],M('SUBTRACT',M('SUBTRACT',r0 if r0 else .85,sh),M('MULTIPLY',M('MULTIPLY',tar,mot),.02)));g.put(b.inputs['Specular IOR Level'],M('ADD',M('ADD',M('MULTIPLY',.115,M('ADD',.45,M('MULTIPLY',agg,1.1))),sh),M('MULTIPLY',tar,-.05)));g.put(b.inputs['Normal'],g.bump(swell,1.,.9,n0))
def ground_strip(K,s0,s1):
    K.sg=1;ss=np.arange(s0,s1+.1,2.);prof=[(-8.6,.17,'pave'),(-4.62,.15,'kerb'),(-4.45,.15,'kerbf'),(-4.45,0,'road'),(-2.2,.045,'road'),(0,.07,'road'),(2.2,.045,'road'),(4.45,0,'kerbf'),(4.45,.15,'kerb'),(4.62,.15,'pave'),(8.6,.17,None)];z=gs(ss)
    def ex(g,c,sz,P):
        u,v=sz.outputs[0],sz.outputs[1];M=g.math;w=g.ramp(g.noise(P,1.6,6,.72),.30,.56) if WORN[0]==1. else M('MULTIPLY',g.ramp(M('ADD',M('MULTIPLY',g.noise(P,2.6,8,.78),.62),M('MULTIPLY',g.noise(P,.23,4,.6),.38)),.44,.60),WORN[0]);d=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',v),.07),M('LESS_THAN',M('FRACT',M('MULTIPLY',u,1/6.)),.42));e=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',M('ABSOLUTE',v),4.1)),.05),1.);c=g.mix(M('MULTIPLY',M('MAXIMUM',d,e),M('MULTIPLY',w,.85)),c,(.50,.50,.47))
        pt=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=g.scale(P,(.16,.24,1)),Scale=1.).outputs[0];c=g.mix(g.ramp(pt,.012,.0,0,.7),c,(.035,.035,.035));tr=g.ramp(M('ABSOLUTE',M('SUBTRACT',M('ABSOLUTE',M('SUBTRACT',M('ABSOLUTE',v),2.2)),.78)),.42,.05,0,.42);c=g.mix(tr,c,(.085,.085,.087));bx=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g.scale(P,(.055,.085,1)) if not SQUARE[0] else g('CombineXYZ',X=M('MULTIPLY',u,.062),Y=M('MULTIPLY',v,.12),Z=0.),Scale=1.,Randomness=.9 if not SQUARE[0] else .5);pd=g.ramp(bx.outputs[0],.215,.20);pr=g('SeparateColor',i0=bx.outputs[1]).outputs[0];pk=M('MULTIPLY',pd,M('GREATER_THAN',pr,.60));c=g.mix(M('MULTIPLY',pk,.72),c,g.mix(pr,(.030,.030,.031),(.115,.112,.108)));rim=M('MULTIPLY',M('MULTIPLY',g.ramp(bx.outputs[0],.228,.217),g.ramp(bx.outputs[0],.200,.211)),M('GREATER_THAN',pr,.60));c=g.mix(M('MULTIPLY',rim,.8),c,(.018,.018,.018))
        oil=M('MULTIPLY',g.ramp(M('ABSOLUTE',M('SUBTRACT',M('ABSOLUTE',v),2.3)),.55,.05),g.ramp(g.noise(g.scale(P,(1.,1.,1.)),2.6,5,.7),.56,.68));c=g.mix(M('MULTIPLY',oil,.6),c,(.022,.021,.020));dirt=g.ramp(M('ABSOLUTE',v),3.5,4.45,0,.6);c=g.mix(M('MULTIPLY',dirt,g.noise(P,2.,5,.6)),c,(.105,.085,.060));big=g.noise(P,.11,5,.6);c=g.mix(1.,c,g.mix(big,(.70,.71,.73),(1.22,1.20,1.16)),'MULTIPLY');c=g.mix(g.ramp(g.noise(P,.9,5,.65),.60,.72,0,.62),c,(.042,.041,.040));return trodden(g,c,sz,P) if CARPET[0] else c
    if CARPET[0]: K.M['pave']=scan('k_pave','large_grey_tiles',3.,sat=.5,val=.62,wet=.35,extra=lambda g,c,sz,P:trodden(g,g.mix(g.ramp(g.noise(P,1.3,6,.7),.46,.66,0,.7),c,(.075,.072,.066)),sz,P,False))
    K.M['road']=scan('k_road','asphalt_02c' if GATE.get('real') else 'asphalt_02',3.4,sat=.35,val=.92 if K.dark is None else K.dark,notile=True,extra=ex);[n.inputs['Specular IOR Level'].__setattr__('default_value',.16) for n in K.M['road'].node_tree.nodes if n.type=='BSDF_PRINCIPLED'];K.M['kerbf']=K.M['kerb']
    if GATE.get('real'): used(K.M['road'])
    for (n0,h0,m),(n1,h1,_) in zip(prof[:-1],prof[1:]):
        w0,w1=W2(ss,n0+0*ss),W2(ss,n1+0*ss);a=np.c_[w0,z+h0];b=np.c_[w1,z+h1];q=np.stack([a[:-1],a[1:],b[1:],b[:-1]],1).reshape(-1,3);u=np.stack([np.stack([ss[:-1],0*ss[1:]+n0],1),np.stack([ss[1:],0*ss[1:]+n0],1),np.stack([ss[1:],0*ss[1:]+n1+(.15 if h0!=h1 and n0==n1 else 0)],1),np.stack([ss[:-1],0*ss[1:]+n1+(.15 if n0==n1 else 0)],1)],1).reshape(-1,2);K.add(m,q,u)
def profile_z(s,n): a=np.abs(n);z=gs(s)+np.where(a>4.45,.155,np.interp(a,[0.,2.2,4.45],[.07,.045,0.]));return np.where(np.asarray(s)<14.,gs(s)+.07,z) if GATE.get('real') else z
LAID=[1e9];SPAN=[None]                                                                      # SPAN: only the leaves between these two marks are laid
LAID=LAID                                                                                  # how far along the street the fallen leaves are laid: under the mist nobody sees them
def carpet(s0,s1,n,seed=6):
    """a week nobody has swept: every tree has let its own ring of gold fall, the wind has pushed it into drifts along the kerbs and the traffic has combed it into streaks"""
    import assets;r=np.random.default_rng(seed);T=np.array(ROW[0]) if len(ROW) else np.zeros((0,5));N=n*9;s=np.where(r.random(N)<(.16 if GATE.get('real') else .40),r.uniform(s0,min(48.,s1),N),r.uniform(s0,s1,N));k=r.random(N);m=np.where(k<.34,np.sign(r.random(N)-.5)*(4.36-r.gamma(1.25,.34 if SQUARE[0] else .22,N)),np.where(k<.70,np.sign(r.random(N)-.5)*(5.45+r.normal(0,.75,N)),r.uniform(-8.35,8.35,N)));a=np.abs(m);D=np.zeros(N)
    for t in T[(T[:,0]>s0-8)&(T[:,0]<s1+8)]: d2=(s-t[0]+.8)**2+((m-t[1]*.86)*1.15)**2;D+=(.35+.65*r.random())*np.exp(-d2/(2*(1.55*t[3])**2))*(1.2 if int(t[4])!=3 else .5)
    g=np.sin(s*.9+2.6*np.sin(s*.19+m*.4))*np.sin(m*1.7+s*.33)+.7*np.sin(s*.31+m*.9+1.)+.5*np.sin(s*2.9+m*3.1)*np.sin(s*1.3-m*2.2);dr=np.clip(.45+.62*(np.sin(s*.62+1.8*np.sin(s*.17))+.5*np.sin(s*1.9+m)),.06,1.5);dr=dr**2.4*1.2 if GATE.get('real') else dr;road=a<4.45;wheel=1-.88*np.exp(-((a-1.45)/.36)**2)-.80*np.exp(-((a-3.0)/.34)**2);mid=(.36 if GATE.get('real') else .22)+.55*np.exp(-(a/.33)**2)
    w=np.where(road,np.clip(.9*D+.06,0,1)*np.clip(wheel,.05,1)*np.clip(.55+.5*g,.05,1.2)*np.where(a<3.4,mid+.5,1.)+(1.1 if SQUARE[0] else 1.5)*dr*np.exp(-((4.42-a)/(.20+(.55*np.clip(np.sin(s*.47+1.3*np.sin(s*.21)+np.sign(m))+.35,0,1) if SQUARE[0] else .06))**1.)**2),np.clip(D+.05,0,1.1)*np.clip(.62+.45*g,.08,1.3)+.7*dr*np.exp(-((a-8.3)/.22)**2))
    if GATE.get('real'): m=np.where(s<16.,r.uniform(-8.3,8.3,N),m);w=np.where(s<14.,.008+.09*np.exp(-((s+9.)/1.2)**2)+.055*np.clip(g-.35,0,2)+.10*np.exp(-((np.abs(m)-7.6)/.35)**2)*np.clip(g,0,1),w*np.clip((s-15.)/24.,.05,1.)*np.clip(.62+.75*np.sin(s*.23+1.1*np.sign(m)+1.3*np.sin(s*.071))+.35*np.sin(s*.61+2.*np.sign(m)),.10,1.35))                 # the avenue ends before the gate: only what the wind carries lies on the open paving
    if GATE.get('real'):                                                                     # some shopkeepers sweep before their own door, down to the gutter; others never do
        rs=np.random.default_rng(23);sw=np.ones(N)
        for sd in(1,-1):
            c_=np.cumsum(rs.uniform(4.,13.,40))-6.;f_=rs.choice([.08,.30,.75,1.1],41,p=[.30,.22,.23,.25]);i_=np.digitize(s+.5*np.sin(m*2.3)+.4*np.sin(m*5.1+s),c_);sw=np.where(m*sd>0,f_[i_],sw)
        w=w*np.where(a>3.2,sw,.6+.4*sw)
    if LOOSE[0]: w=w*(1-.30*LOOSE[0]*(a>3.2)*(a<4.45))+LOOSE[0]*np.where(s>14.,.030*np.where(road,np.clip(wheel,.25,1),1.)*(.5+1.2*r.random(N)**3),.004)
    q=np.where(r.random(N)*1.15<w)[0][:n];q=q[s[q]<LAID[0]];q=q if SPAN[0] is None else q[(s[q]>SPAN[0][0])&(s[q]<SPAN[0][1])];s,m=s[q],m[q];w=w[q];n=len(s);RL_=bool(GATE.get('real'))
    if LOOSE[0] and n>900:
        rc=np.random.default_rng(seed+70);a=np.abs(m);H_=np.where((a>2.4)&(s>14.))[0];c_=rc.choice(H_,max(12,len(H_)//55),replace=False);g_=H_[rc.random(len(H_))<.58];j=c_[rc.integers(0,len(c_),len(g_))];z_=rc.gamma(1.6,.16,len(c_));zz=dict(zip(c_,z_));k_=np.array([zz[x] for x in j]);s=s.copy();m=m.copy();s0_,m0_=s.copy(),m.copy();s[g_]=s0_[j]+rc.normal(0,1,len(g_))*k_*1.9;mm=m0_[j]+rc.normal(0,1,len(g_))*k_*.62;sg_=np.sign(m0_[j]);kb=np.abs(m0_[j])<4.45;m[g_]=np.where(kb,sg_*np.minimum(np.abs(mm),4.42),sg_*np.maximum(np.abs(mm),4.66))
    P=np.c_[W2(s,m),profile_z(s,m)+r.gamma(1.4,.0045,n)*(1+2.2*np.clip(w-.5,0,1))+.004];th=r.random(n)*6.28;tl=r.normal(0,.30,(n,2));Z=np.c_[tl,np.ones(n)];Z/=np.linalg.norm(Z,axis=1,keepdims=True);Y=np.c_[np.cos(th),np.sin(th),np.zeros(n)];Y-=Z*(Y*Z).sum(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=np.cross(Y,Z)
    V,F,UV,C=assets.fan(P,X,Y,Z,(r.normal(.044,.014,n) if RL_ else r.normal(.046,.009,n)).clip(.016,.066),assets.palette(n,r,.05 if RL_ else .02,.34 if RL_ else .16)*r.uniform(.50 if RL_ else .72,1.1,(n,1)),r,seg=2);mesh('litter',V,F,bpy.data.materials.get('ginkgo_leaf') or assets.m_leaf(),uv=UV,col=C);print('carpet',n)
CARPET=[False];WORN=[1.];LOOSE=[0.]                                                          # LOOSE: single leaves strewn over the whole road, drifts less like patches
def trodden(g,c,sz,P,road=True):
    M=g.math;v=M('ABSOLUTE',sz.outputs[1]);w=g('TexVoronoi',_set={'feature':'F1'},Vector=P,Scale=24.);k=g('SeparateColor',i0=w.outputs[1]);ra,rb=k.outputs[0],k.outputs[1];cl=g.noise(P,.62,4,.62);cm=g.noise(P,3.1,4,.6)
    band=g.ramp(v,3.75,4.45,0.,.85) if road else M('ADD',g.ramp(v,6.6,5.2,0.,.42),g.ramp(v,7.7,8.4,0.,.55));d=M('MULTIPLY',M('ADD',M('MULTIPLY',band,1.),M('MULTIPLY',g.ramp(cl,.50,.68),.22 if road else .55)),g.ramp(cm,.32,.62,.25,1.15));on=M('MULTIPLY',M('LESS_THAN',ra,d),g.ramp(w.outputs[0],.030,.018));return g.mix(M('MULTIPLY',on,.9),c,g.mix(rb,(.40,.27,.055),(.16,.085,.03)))
def litter(s0,s1,n,seed=6,dry=False):
    """fallen fans: thick against kerbs and round trunks, thin on the wheel tracks, a few curled brown ones"""
    import assets;r=np.random.default_rng(seed);s=r.uniform(s0,s1,n*4);m=r.uniform(-8.3,8.3,n*4);a=np.abs(m);d=.10+2.9*np.exp(-((a-4.30)/.15)**2)+.75*np.exp(-((a-4.0)/.45)**2)+.85*np.exp(-((a-5.45)/.55)**2)+.9*np.exp(-((a-8.05)/.22)**2)+.20*np.exp(-(a/.35)**2)-.095*np.exp(-((a-1.75)/.55)**2);g=np.sin(s*.7+3*np.sin(s*.13))*np.sin(m*1.1+s*.21)+.6*np.sin(s*.23+m*.5);k=r.random(n*4)<d*np.clip(.55+.55*g,.08,1.3)*.8;s,m=s[k][:n],m[k][:n];n=len(s)
    P=np.c_[W2(s,m),profile_z(s,m)+r.gamma(1.4,.0045,n)+.004];th=r.random(n)*6.28;tl=r.normal(0,.22,(n,2));Z=np.c_[tl,np.ones(n)];Z/=np.linalg.norm(Z,axis=1,keepdims=True);Y=np.c_[np.cos(th),np.sin(th),np.zeros(n)];Y-=Z*(Y*Z).sum(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=np.cross(Y,Z);V,F,UV,C=assets.fan(P,X,Y,Z,(r.normal(.030,.008,n) if dry else r.normal(.042,.008,n)).clip(.02,.06),(np.array([(.150,.098,.050),(.105,.078,.048),(.200,.150,.062),(.085,.088,.040),(.33,.235,.055)])[r.choice(5,n,p=[.36,.27,.17,.10,.10])] if dry else assets.palette(n,r,.01,.14))*r.uniform(.72,1.05,(n,1)),r,seg=3);mesh('litter',V,F,bpy.data.materials.get('ginkgo_leaf') or assets.m_leaf(),uv=UV,col=C);print('litter',n)
def lantern():
    """ribbed silk lantern with gilt caps and a tassel, slightly faded"""
    from landmarks import rings
    t=np.linspace(-1,1,13);v,f=rings([(.05+.20*math.sqrt(max(0,1-q*q*.93)),.36+q*.19,0) for q in t],16,1);v[:,:2]*=(1+.035*np.cos(np.arange(len(v))*np.pi))[:,None];g=NT('silk');p=g('NewGeometry').outputs['Position'];r=g('ObjectInfo').outputs['Random'];c=g.mix(r,(.42,.018,.012),(.62,.07,.035));b=g('BsdfPrincipled',Base_Color=c,Roughness=.6);tr=g('BsdfTranslucent',Color=c);m=g('MixShader');m.inputs[0].default_value=.35;g.put(m.inputs[1],b);g.put(m.inputs[2],tr);silk=g.done(m);gold=m_plain_('gilt',(.42,.27,.08),.45);a,b_=rings([(.085,.13,0),(.085,.17,0),(.0,.171,0)],12,1);c_,d=rings([(.085,.55,0),(.085,.59,0),(.0,.591,0)],12,1);e,h=rings([(.012,.13,0),(.022,.02,0),(.03,-.16,0),(0,-.161,0)],6,1);V=np.concatenate([v,a,c_,e]);F=np.concatenate([f,b_+len(v),d+len(v)+len(a),h+len(v)+len(a)+len(c_)]);M=np.r_[np.zeros(len(f)),np.ones(len(b_)+len(d)),np.zeros(len(h))];return mesh('lantern',V,F,[silk,gold],fmat=M,smooth=True)
def wires(L,z,sag=.5,rad=.011,seed=1):
    V,F=[],[];nv=0;r=np.random.default_rng(seed)
    for a,b in L:
        t=np.linspace(0,1,19);sg=sag*r.uniform(.5,1.5);p=np.array(a)*(1-t[:,None])+np.array(b)*t[:,None];p[:,2]-=sg*4*t*(1-t);d=p[-1]-p[0];x=np.array([-d[1],d[0],0]);x/=np.linalg.norm(x);k=[(rad,0),(0,rad),(-rad,0),(0,-rad)];q=np.stack([p+x*u+np.array([0,0,1.])*w for u,w in k],1);i=nv+np.arange(19*4).reshape(19,4);F.append(np.stack([i[:-1],np.roll(i[:-1],-1,1),np.roll(i[1:],-1,1),i[1:]],-1).reshape(-1,4));V.append(q.reshape(-1,3));nv+=76
    mesh('wires',np.concatenate(V),np.concatenate(F),m_plain_('wire',(.012,.012,.013),.6))
LITTER=[230000]
ROW=[]                                                                                          # where the trees of the street stand: along, across, turn, size, kind
SQUARE=[False]                                                                                 # repairs in the asphalt cut square to the road (from the air their outline is seen)
FULL=[(2.399,.97,1.01),(4.31,.93,.72)]                                                        # how many crowns get the foliage a second and a third time
LEAN=[.06]
BUILD=((1.,1.,1.),(1.42,1.30,.84),(-.92,1.10,1.02),(1.20,1.36,.94),(-1.30,1.05,.76))
GK=[.66,1.08,.88,4.6,8.6]                                                                   # the row: smallest and largest tree, share of full-grown ones, spacing
def build(s0=-16.,s1=330.,people=True,tree_to=270.,tskip=None,gk=3):
    K=Kit();K.lan=[];K.tops=[];K.dark=None if gk==3 else .52;r=np.random.default_rng(77);K.rng=r;RL=GATE.get('real')
    if RL and CARPET[0]: K.wares=[];K.backs=[]
    RL and __import__('westgate').gate(K);RL or gate(K)
    for sd in(1,-1):
        s=(6.6 if sd>0 else 22.6) if RL else (-8. if sd>0 else -10.)
        while s<s1:
            if FRONT[0]:                                                                     # each family with its own width, depth, height, decade and repairs
                L=float(r.choice([r.uniform(4.6,7.5),r.uniform(7.5,11.),r.uniform(11.,15.)],p=[.38,.42,.20]));K.sagk=float(np.clip(r.gamma(1.8,.085),0,.42)) if L>6 else .03;t0=len(K.tiles);K.alias=[{},{},{'plaster':'plaster2'},{'stone':'brick'}][int(r.integers(0,4))];K.alias={'plaster':'cream'} if RL and sd>0 and s<40 else K.alias;K.house(s,s+L,8.35+r.uniform(0,.9),r.uniform(5.2,8.8),int(r.choice([1,2,2,3],p=[.22,.3,.3,.18])),sd,shop=not(CARPET[0] and s<40) or bool(RL and sd>0),skirt=r.random()<.75,low=r.uniform(.84,1.1),ov=r.uniform(.6,1.1));ag=(float(np.clip([r.normal(.05,.05),r.normal(.9,.09),r.beta(1.6,1.9)][int(r.choice(3,p=[.22,.24,.54]))],0,1)),float(r.beta(1.2,1.5)));ag=(ag[0]*.50,ag[1]) if RL else ag;K.age.update({k:ag for k in range(t0,len(K.tiles))});s+=L+r.choice([.12,.12,r.uniform(.5,3.4)],p=[.4,.25,.35]);continue
            L=r.uniform(8.,16.5);fl=int(r.choice([2,2,3],p=[.4,.25,.35])) if sd>0 else int(r.choice([1,2,2],p=[.2,.5,.3]))
            K.house(s,s+L,8.35+r.uniform(0,.5),r.uniform(7.5,9.),fl,sd,shop=not(CARPET[0] and s<40),skirt=r.random()<.8);s+=L+r.choice([.15,.15,r.uniform(1.2,3.)])
    K.sagk=0.;K.alias={}
    ground_strip(K,14. if RL else WEST[0],s1+60);K.org=0;K.sg=1;RL and __import__('westgate').apron(K,s1)
    # lanterns under the canopies
    for (a,b,n0,n1,H,rz,sg,org) in K.tops:
        if r.random()<.5:
            for x in np.arange(a+1.2,b-.6,3.2): K.lan.append((x,sg*(n0-.95),2.45+org-gs(-18)+.2))
    put_signs(K);lo=lantern();q=np.array(K.lan);P=np.c_[W2(q[:,0],q[:,1]),q[:,2]+gs(-18)-.2];instances(lo,P,r.random(len(P))*6.28,r.uniform(.8,1.1,len(P)),'lanterns',.05,r)
    ac=ph_model('exterior_aircon_unit')[0];q=np.array([(s,sg*n,z+o) for s,n,z,sg,o in K.ac]);instances(ac,np.c_[W2(q[:,0],q[:,1]),q[:,2]],np.where(q[:,1]>0,AX+np.pi,AX),np.ones(len(q)),'acs')
    for a,z in((8.,120.),): pass
    for w,z in K.lamps[:26]: l=bpy.data.lights.new('sh','POINT');l.energy=26;l.color=(1,.72,.45);l.shadow_soft_size=.18;o=bpy.data.objects.new('sh',l);o.location=(*w,z);bpy.context.scene.collection.objects.link(o)
    K.flush()
    # ginkgos in both kerb lines, each turned, scaled and thinned differently
    T=[]
    for sd in(1,-1):
        s=(TREE0[0] if RL else 3.)+r.uniform(0,3)
        while s<tree_to: T.append((s,sd*(5.45+r.normal(0,.12)),r.random()*6.28,(r.uniform(GK[0],GK[1]) if r.random()<GK[2] else r.uniform(.34,.52)*GK[0]/.66),int(r.integers(0,3)) if gk==3 else int(r.choice(5,p=[.27,.24,.23,.12,.14]))));s+=r.uniform(GK[3],GK[4])+(r.uniform(3,7) if r.random()<.09 else 0)
    if gk!=3:                                                                                # the road goes on climbing outside the gate, under the same trees
        RL or plaque();q_=np.random.default_rng(12)
        for sd in(1,-1):
            s=-1e3 if RL else -38.-q_.uniform(0,3)
            while s>WEST[0]+3.: T.append((s,sd*(5.45+q_.normal(0,.15)),q_.random()*6.28,q_.uniform(.55,.95),int(q_.integers(0,5))));s-=q_.uniform(5.,9.)
            if FRONT[0]:                                                                     # and on, beyond the crossing
                s=(-152. if RL else -121.)-q_.uniform(0,3)
                while s>-272: T.append((s,-3.4+sd*(7.3+q_.normal(0,.2)),q_.random()*6.28,q_.uniform(.6,1.05),int(q_.integers(0,5))));s-=q_.uniform(5.,9.5)
    if tskip: T=[q for q in T if not tskip(q[0],q[1])]
    if SQUARE[0]: T=[q for q in T if not(10<q[0]<150 and q[3]<.62)]                              # no nursery cones between the old crowns
    T=np.array(T);ROW[:]=[T];RL and __import__('westgate').rowpits(T);pre='gk' if gk==3 else 'gn';p=plants([f'{pre}{i}{e}' for i in range(gk) for e in('','_lv')]+['bare0'])
    for m in p[pre+'0'].data.materials:
        if 'gk_bark' in m.name:                                                               # lime-washed trunk feet
            if RL:                                                                            # seen from a wing's length: long ridges, black clefts between them, grey lichen on the weather side
                g=NT.__new__(NT);g.t=m.node_tree;b=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');M_=g.math;o_=g('TexCoord').outputs['Object'];w_=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=g.scale(o_,(15.,15.,2.1)),i1=g.scale(g('TexNoise',_o=1,Vector=o_,Scale=3.,Detail=3.),(1.6,1.6,1.6)));vo=g('TexVoronoi',_set={'feature':'DISTANCE_TO_EDGE'},Vector=w_,Scale=1.,Randomness=1.).outputs[0];rd=g.ramp(vo,.02,.26);fi=g.noise(g.scale(o_,(60.,60.,14.)),1.,5,.7);c_=b.inputs['Base Color'].links[0].from_socket;c_=g.mix(1.,c_,g.mix(rd,(.26,.25,.24),(1.05,1.03,1.)),'MULTIPLY');c_=g.mix(1.,c_,g.mix(fi,(.72,.72,.72),(1.22,1.21,1.18)),'MULTIPLY');g.put(b.inputs['Base Color'],c_);g.put(b.inputs['Normal'],g.bump(M_('ADD',M_('MULTIPLY',rd,.022),M_('MULTIPLY',fi,.006)),1.))
            g=NT.__new__(NT);g.t=m.node_tree;b=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');src=b.inputs['Base Color'].links[0].from_socket;ob=g('TexCoord').outputs['Object'];z=g('SeparateXYZ',Vector=ob).outputs[2];g.put(b.inputs['Base Color'],g.mix(g.math('MULTIPLY',g.ramp(g.math('ADD',z,g.math('ADD',g.math('MULTIPLY',g.noise(g.scale(ob,(1,1,.25)),7.,5,.7),.34),g.math('MULTIPLY',g('ObjectInfo').outputs['Random'],(.62 if RL else 1.75) if CARPET[0] else .55))),*((1.56,1.535) if RL else (1.62,1.44))),g.ramp(g.noise(ob,5.,7,.7),.30,.48,.25,1.)),src,g.mix(g.noise(ob,9.,5,.6),*(((.30,.28,.245),(.56,.54,.49)) if RL else ((.20,.18,.15),(.42,.40,.36)) if CARPET[0] else ((.30,.27,.22),(.62,.60,.55))))))
    if CARPET[0]:                                                                            # one kind of tree, no two of one figure: broad ones, lean ones, some mirrored
        vr=np.arange(len(T))*7%5
        for i in range(gk):
            for e in('','_lv'):
                o=p[f'{pre}{i}{e}']
                for v_,sc in enumerate(BUILD):
                    k=(T[:,4]==i)&(vr==v_)
                    if not k.any(): continue
                    c_=o.copy();bpy.context.scene.collection.objects.link(c_);instances(c_,np.c_[W2(T[k,0],T[k,1]),profile_z(T[k,0],T[k,1])-.05],T[k,2],T[k,3],f"{'lv' if e else 'tr'}{i}{v_}",LEAN[0],np.random.default_rng(5+v_));c_.scale=sc
                    if RL and e:                                                             # full crowns: the same foliage once or twice more, turned, a little smaller - no polygon more in memory
                        for h_,(tu,sm,sh) in enumerate(FULL):
                            k2=k&(((T[:,0]*7.13+T[:,1]*3.7+h_*.41)%1.)<sh)
                            if k2.any(): c_=o.copy();bpy.context.scene.collection.objects.link(c_);instances(c_,np.c_[W2(T[k2,0],T[k2,1]),profile_z(T[k2,0],T[k2,1])+.12],T[k2,2]+tu,T[k2,3]*sm,f"lx{h_}{i}{v_}",.05,np.random.default_rng(55+v_+9*h_));c_.scale=sc
                bpy.data.objects.remove(o)
    else:
     for i in range(gk):
        k=T[:,4]==i;P=np.c_[W2(T[k,0],T[k,1]),profile_z(T[k,0],T[k,1])-.05];instances(p[f'{pre}{i}'],P,T[k,2],T[k,3],f'tr{i}',.055,np.random.default_rng(5));instances(p[f'{pre}{i}_lv'],P,T[k,2],T[k,3],f'lv{i}',.055,np.random.default_rng(5))
    hs=[o for o in ph_model('searsia_lucida') if any(q in o.name for q in('_c_','_d_'))];n=520;s=r.uniform(42 if RL else 4,tree_to,n);k=(np.sin(s*.21+2)>-.35)&HEDGE[0];s=s[k];sd=r.choice([-1,1],len(s));m=sd*(5.45+r.uniform(-.28,.28,len(s)))
    for j,o in enumerate(hs[:2]): q=np.arange(len(s))%2==j;instances(o,np.c_[W2(s[q],m[q]),profile_z(s[q],m[q])],r.random(q.sum())*6.28,r.uniform(.45,.72,q.sum()),f'hedge{j}',.06,r)
    (carpet if CARPET[0] else litter)((-10 if RL else -16) if CARPET[0] else -10,tree_to+(8 if CARPET[0] else 20),LITTER[0])
    if gk!=3:                                                                                # weeds and seedlings rooted in the joints of the wall
        q_=np.random.default_rng(8);n=90;zt=float(gs(-18))-.2;m=q_.uniform(-18,18,n);e_=q_.random(n)<.6;P=np.c_[W2(np.where(e_,-18.3+q_.normal(0,.12,n),-17.99),m),zt+np.where(e_,9.35,q_.uniform(5.,8.7,n))];P=__import__('westgate').world(np.where(e_,-12.3,-11.99),m,np.where(e_,10.82,q_.uniform(5.,9.6,n))) if RL else P
        for j,o in enumerate(hs[:2]): k_=np.arange(n)%2==j;instances(o,P[k_],q_.random(k_.sum())*6.28,q_.uniform(.10,.34,k_.sum()),f'weed{j}',.4,q_)
    la=ph_model('street_lamp_01')[0];h=max(v[2] for v in la.bound_box);s=np.arange(12,tree_to,27.);sd=np.where(np.arange(len(s))%2,1,-1);RL and (bpy.data.objects.remove(la),__import__('westgate').street_lamps(K,[(24.,-5.05),(33.,5.05)]+[(a_,b_*5.05) for a_,b_ in zip(s,sd) if a_>42]),K.flush2(),K.B.clear());RL or instances(la,np.c_[W2(s,sd*4.95),profile_z(s,sd*4.95)],np.where(sd>0,AX-np.pi/2,AX+np.pi/2),np.full(len(s),4.3/h),'lamps')
    cars=[*([] if gk==3 or FRONT[0] else [('b9604d',4.2,-62,3.2,0),('7674a3',4.4,-88,-3.1,1)]),('5c0007',3.7,52.,3.35,0),('7674a3',4.4,38,3.3,0),('b9604d',4.2,-1,0,0),('5c0007',3.7,141,-3.35,1),('65917c',4.9,176,3.35,0)]
    if FRONT[0]:                                                                             # the finale: parked along the kerb, straight, none twice
        import fleet;q_=np.random.default_rng(19);V_={v[0].name:v[0] for v in fleet.variants()};cars=[]
        for n_,s,m,b in(*() ,) if RL and not __import__('westgate').CARS_ else (*(() if CARPET[0] else (('veh_van_white',52.,3.55,0),('veh_tucson_blue',38.,3.5,1))),('veh_duster_brown' if CARPET[0] else 'veh_logan_silver',84.,-3.5,1),('veh_van_white' if CARPET[0] else 'veh_logan_gold',141.,-3.5,0),('veh_q7_black',176.,3.5,1)): o=V_[n_].copy();bpy.context.scene.collection.objects.link(o);gr=(float(profile_z(s+1.3,m))-float(profile_z(s-1.3,m)))/2.6;o.location=(*W2(s,m),float(profile_z(s,m))-.004);o.rotation_mode='XYZ';o.rotation_euler=(0,-math.atan(gr)*(1-2*b),AX+np.pi*b+q_.normal(0,.012))
    for u,l,s,m,b in cars:
        if RL and s<14: continue
        if s<0 and s>-5: continue
        o=oglb(u,l=l)
        if u in('7674a3','65917c'): from roof import dull;dull(o,.0 if u=='7674a3' else .5,.42 if u=='7674a3' else 1.)
        gr=(float(profile_z(s+1.3,m))-float(profile_z(s-1.3,m)))/2.6;print('car grade',round(gr,3));o.location=(*W2(s,m),float(profile_z(s,m))-.022-dict([('5c0007',.228)]).get(u,0.));o.rotation_euler=(0,-math.atan(gr)*(1-2*b),AX+np.pi*b+.02)
    for i,(s,m,a) in enumerate([(38,7.2,1.2),(39,7.25,1.35),(40.1,7.2,1.25),(84,-7.1,-1.3),(85.1,-7.2,-1.2),(128,7.2,1.3),(129,7.1,1.1),(160,-7.2,-1.3)] if not RL else []): o=oglb(('518a7d','33afed')[i%2] if i<4 else ('17ab00','518a7d')[i%2],l=1.85,name=f'sc{i}');o.location=(*W2(s,m),float(profile_z(s,m)));o.rotation_euler=(0,0,AX+a)
    pc=[o for o in ph_model('planter_box_01')];q=np.arange(46 if RL else 18,tree_to,17.)+r.uniform(-3,3,len(np.arange(46 if RL else 18,tree_to,17.)));sd=r.choice([-1,1],len(q));instances(pc[0],np.c_[W2(q,sd*7.75),profile_z(q,sd*7.75)],np.full(len(q),AX),np.ones(len(q)),'plant');L=[]
    for s in np.arange(46 if RL else 10,s1,24.): z=float(gs(s));a=np.r_[W2(s,8.2),z+7.];b=np.r_[W2(s+r.uniform(-6,6),-8.2),z+6.2];L.append((a,b));[L.append((np.r_[W2(s,sd*8.0),z+5.6+.18*j],np.r_[W2(s+24,sd*8.0),float(gs(s+24))+5.6+.18*j])) for sd in(-1,1) for j in range(3)]
    if CARPET[0]: L=[q for q in L if abs(float(np.dot(np.array(q[0])[:2]-np.array(q[1])[:2],EN)))<7.]        # seen from above and against the light a line across the street is a row of beads
    if RL:                                                                                   # what hangs along every old street in Yunnan: cables tied in bundles under the eaves from house to house, slack, never two at one height, a grey box where they branch
        q_=np.random.default_rng(71)
        for sg_ in(1,-1):
            hs_=sorted([t for t in K.tops if t[6]==sg_ and t[0]>14],key=lambda t:t[0]);pv=None
            for a_,b_,n0,n1,H_,rz,_,org in hs_:
                z_=H_-q_.uniform(.30,.45) if H_<5 else q_.uniform(4.15,4.50);k_=max(2,int((b_-a_)/2.6)+1);ps=[(x,sg_*(n0-.055),z_+q_.normal(0,.05)+org) for x in np.linspace(a_+.15,b_-.15,k_)]
                for j in range(int(q_.integers(3,6))):
                    pts=[np.r_[W2(x,y-sg_*.012*(j%3)),z-.022*j+.0] for x,y,z in ps];L+=[(p0,p1) for p0,p1 in zip(pts[:-1],pts[1:])];pv is not None and j<len(pv) and L.append((pv[j],pts[0]));pp_=pts if j==0 else pp_;ends=[pts[-1]] if j==0 else ends+[pts[-1]]
                pv=ends
                if q_.random()<.55: x=q_.uniform(a_+.5,b_-.5);y0,y1=sorted((sg_*(n0-.16),sg_*(n0-.02)));K.org=org;K.sg=1;K.box('kerb',x,x+q_.uniform(.28,.42),y0,y1,z_-.52,z_-.12)
        K.org=0;K.flush2() if hasattr(K,'flush2') else None;K.B.clear()
    wires(L,0,**(dict(sag=.16) if RL else {}));P=[]
    if people:
        N=[n for n in ALL if n not in('Male_Adult_12','Female_Adult_13','Male_Child_02')];r=np.random.default_rng(31);r.shuffle(N);KID=[n for n in N if 'Child' in n];W=[n for n in N if 'Female_Adult' in n or 'Business_F' in n];MN=[n for n in N if 'Male' in n and 'Child' not in n and n[0]!='F'];OLDM=[n for n in('Gardener_Male_01','Male_Adult_12','Male_Adult_08') if n in ALL+['Male_Adult_12']];cnt=dict(k=0,w=0,m=0);j=0
        def add(clip,who=None,**k):
            """who: w woman, m man, k child, bai young woman in festive dress, gran / gramp older villagers"""
            nonlocal j;j+=1;who=who or r.choice(['w','m']);x={};who='w' if RL and who=='bai' else who
            if who=='bai': n=('Female_Adult_09','Female_Adult_14')[j%2];x=dict(bai='young',h=r.uniform(1.55,1.64))
            elif who=='gran': n=('Female_Adult_14','Female_Adult_09')[j%2];x=dict(bai='old',grey=r.uniform(.35,.8),stoop=r.uniform(.10,.24),h=r.uniform(1.46,1.54))
            elif who=='gramp': n=OLDM[j%len(OLDM)];x=dict(grey=r.uniform(.4,.85),stoop=r.uniform(.05,.16),h=r.uniform(1.56,1.66))
            else:
                L=dict(w=W,m=MN,k=KID)[who];n=L[cnt[who]%len(L)];cnt[who]+=1;x=dict(h=r.uniform(1.05,1.34) if who=='k' else r.uniform(1.53,1.70) if who=='w' else r.uniform(1.63,1.82))
            if RL and clip in('idle_waiting_01','idle_neutral_03','idle_look_around_01') and r.random()<1.: clip=str(r.choice(['cell_phone_textmessage','hold_bag_idle','gestic_talk_neutral_02','cell_phone_talk_01','gestic_listen_neutral_01','take_picture'],p=[.32,.06,.24,.14,.10,.14]))      # hardly anyone stands with his arms hanging
            sx='f' if 'Female' in n else 'm';c=clip if clip in clips(n) else dict(hold_bag_idle='idle_waiting_01',cell_phone_talk_01='cell_phone_textmessage').get(clip,'idle_look_around_01');P.append(Person(n,f'{sx}_{c}',100+j,**{**x,**k}));return P[-1]
        GAIT=dict(quick=['walk_neutral_01','walk_neutral_02','walk_neutral_03','walk_fast_01'],easy=['walk_stroll_01','walk_stroll_02','walk_neutral_02','walk_neutral_03'],old=['walk_slow_01','walk_slow_02','walk_stroll_02'])
        def walkers(s,m,d,kind):
            """one party on foot: a common pace, everyone with a gait of their own, never in a straight rank"""
            d=-1 if RL and s>26 and int(s*7)%6 else d                                        # most people are on their way to the gate, as the bird is
            pace=dict(solo=r.uniform(1.05,1.5),pair=r.uniform(.78,1.1),family=r.uniform(.62,.85),friends=r.uniform(.8,1.1),old=r.uniform(.5,.68),bai=r.uniform(.7,.9))[kind];who=dict(solo=[r.choice(['w','m'])],pair=list(r.permutation(['w','m'])) if r.random()<.7 else ['w','w'],family=['w','k','m'] if r.random()<.6 else ['gran','k','w'],friends=['w','w','m','w'][:int(r.integers(3,5))],old=[r.choice(['gran','gramp'])] if r.random()<.6 else ['gran','gran'],bai=['bai','w'] if r.random()<.5 else ['bai','bai','w'])[kind];sl=r.uniform(-.05,.05) if abs(m)<5 else r.uniform(-.012,.012)
            for q,w in enumerate(who):
                off=(q-.5*(len(who)-1))*r.uniform(.50,.80)+r.normal(0,.08);lag=r.normal(0,.28)+(r.uniform(.5,1.3) if w=='k' and r.random()<.6 else 0)-(r.uniform(.5,1.1) if q==3 else 0);A=W2(s+d*lag,m+off);g=GAIT['quick' if kind=='solo' else 'old' if w in('gran','gramp') else 'easy'];add(g[int(r.integers(0,len(g)))],w,path=line(A,A+(EX*d+EN*sl)*10,.10,j),phase=r.random()*4,speed=pace)
        def circle(s,m,who,talk=True):
            """people standing together, turned to one another, one speaking"""
            n=len(who);R_=.42+.16*n;p0=r.random()*6.28
            for q,w in enumerate(who): a_=p0+q*6.283/n+r.normal(0,.22);c=W2(s,m)+R_*r.uniform(.85,1.2)*np.array([np.cos(a_),np.sin(a_)]);add((r.choice(['gestic_talk_neutral_02','gestic_talk_relaxed_01']) if q==0 else r.choice(['gestic_listen_neutral_01','gestic_laugh_low','idle_neutral_03','hold_bag_idle'])) if talk else r.choice(['idle_waiting_01','idle_neutral_03','idle_look_around_01']),w,at=c,yaw=a_+math.pi+r.normal(0,.42))
        def still(s,m,c,w,yaw): add(c,w,at=W2(s,m),yaw=yaw)
        s=17.
        while s<206:                                                                            # pavements: knots of people and empty stretches
            near=34<s<118;m=r.choice([-1,1])*r.uniform(6.1,7.5);walkers(s,m,r.choice([-1,1]),str(r.choice(['solo','pair','family','friends','old','bai'],p=[.26,.30,.13,.11,.12,.08])));s+=(r.gamma(1.3,2.0) if r.random()<.7 else r.uniform(7,14))*(.72 if near else 1.35)
        for s,m,d,k in ((30.5,-4.6,1,'pair'),(27.6,-5.0,1,'friends'),(37,5.2,-1,'family'),(36.2,4.1,-1,'solo'),(46,-5.3,-1,'pair'),(53,4.6,1,'old'),(41.5,-1.2,1,'solo'),(63,-4.8,-1,'solo'),(71,5.4,-1,'pair')) if RL else ((30,-1.9,1,'pair'),(33.5,1.1,-1,'friends'),(37,-3.4,1,'solo'),(41,.2,1,'bai'),(45,-2.7,-1,'family'),(50,1.7,-1,'old'),(54,-4.1,1,'pair'),(26,.8,1,'solo'),(23,-3.1,-1,'friends'),(63,-4.3,-1,'solo')): walkers(s+r.uniform(-1,1),m,d,k)
        def cross(s,m0,m1,w,v,ds=0.,g=None,lag=0.):
            """somebody cutting across the road; at t=3 half way over"""
            A,B=W2(s-ds/2,m0),W2(s+ds/2,m1);u=(B-A)/np.linalg.norm(B-A);A=(A+B)/2-u*v*(3.+lag);add(g or GAIT['easy'][int(r.integers(0,4))],w,path=line(A,A+u*10,.08,j),phase=r.random()*4,speed=v)
        cross(92,-4.6,4.4,'w',1.35,3.,'walk_fast_01');cross(92.8,-4.6,4.2,'k',1.40,3.,None,.45);cross(84,4.6,-4.2,'m',1.25,-4.);cross(77.5,-4.6,4.6,'bai',1.0,5.);cross(76.8,-4.6,4.6,'w',1.0,5.,None,.3);cross(70,4.6,-4.6,'gran',.62,1.5);cross(98,5.5,-3.0,'m',1.5,-9.,'walk_fast_01',-.4);cross(61,-4.6,4.6,'k',1.9,2.,'walk_fast_01');cross(60.2,-4.6,4.6,'k',1.8,2.4,'walk_fast_01',.5)
        if gk!=3:
            for s,m,d,k in((-8,1.2,1,'pair'),(-14,-1.4,-1,'family'),(-24,.6,1,'friends'),(-36,-1.,1,'pair'),(-47,1.6,-1,'solo'),(-58,-.6,1,'family'),(4,-2.2,1,'pair'),(11,2.4,-1,'solo')): walkers(s,m,d,k)
        if GATE.get('real'):                                                                  # before the gate: whoever comes here has a picture taken
            walkers(22.5,2.7,-1,'friends');circle(9.5,-3.3,['gramp','gran','gramp']);circle(3.5,5.6,['m','w']);circle(-52.,-3.2,['w','m','w']);[still(*q) for q in((16.8,-1.9,'take_picture','w',AX+math.pi-.05),(13.7,-1.5,'idle_waiting_01','k',AX+.15),(13.9,-2.1,'idle_look_around_01','m',AX+.1),(6.2,-5.0,'cell_phone_textmessage','m',AX+.9),(8.8,-5.1,'idle_waiting_01','gran',AX+math.pi/2),(14.6,6.4,'cell_phone_talk_01','w',AX+2.2),(-44.,3.4,'idle_look_around_01','gramp',AX+1.2),(-9.4,8.,'idle_waiting_01','m',AX+.3))]
            for s,m,d,k in((-2,8.6,1,'solo'),(-6.,10.8,-1,'pair'),(3.4,9.4,-1,'friends'),(8.5,-8.0,1,'pair'),(-4.5,-9.2,1,'family'),(1.,-11.4,-1,'solo'),(11.,7.4,1,'pair'),(17.5,7.1,-1,'pair'),(22.,-7.3,-1,'solo'),(28.,7.4,1,'family'),(33.,-7.2,1,'pair'),(5.5,5.4,-1,'friends'),(-7.5,5.2,1,'pair'),(-8.5,-5.8,-1,'solo')): walkers(s,m,d,k)
            for s,m,d,k in((15.5,-.6,-1,'pair'),(24.5,2.6,-1,'family'),(1.5,1.3,-1,'old'),(-20,-1.2,1,'solo'),(12.4,1.7,1,'pair'),(-64,1.8,-1,'pair')): walkers(s,m,d,k)
            q_=np.random.default_rng(77)                                                       # a party from a coach, close round the one with the flag, half of them looking elsewhere
            still(19.6,-5.6,'gestic_presentation_left_01','w',AX+math.pi*.5)
            for i in range(3): a_=q_.uniform(-1.9,1.9);d_=q_.uniform(1.1,3.3);still(19.6+d_*math.sin(a_)*1.15,-5.6+.5+d_*math.cos(a_)*.62,str(q_.choice(['gestic_listen_neutral_01','idle_neutral_03','idle_look_around_01','cell_phone_textmessage','take_picture','hold_bag_idle','gestic_laugh_low'])),str(q_.choice(['w','m','w','gran','gramp','k'],p=[.34,.26,.16,.09,.09,.06])),AX-math.pi/2+q_.normal(0,.75))
        circle(57.5,-4.0,['w','m','w']);circle(69,6.7,['gramp','gramp']);circle(83.5,-6.9,['w','w']);circle(132,6.8,['m','w']);circle(97,6.9,['m','gran','w'])
        for q in((47.4,.3,'take_picture','m',AX+math.pi+.2),(44.9,-.35,'idle_neutral_03','bai',AX+.1),(88.4,-5.2,'take_picture','m',AX+math.pi-.12),(90.2,6.5,'gestic_presentation_left_01','m',AX+math.pi),(90.7,7.2,'idle_look_around_01','w',AX+math.pi+.5),(76,7.75,'hold_bag_idle','w',AX+math.pi/2+.2),(79.4,-7.7,'idle_waiting_01','m',AX-math.pi/2-.3),(80.1,-7.6,'gestic_presentation_left_01','gran',AX+math.pi/2),(62.5,7.7,'idle_look_around_01','gran',AX-math.pi/2),(101,-6.9,'cell_phone_textmessage','w',AX+1.4),(66,-6.4,'cell_phone_talk_01','m',AX+2.4),(108,-7.6,'idle_waiting_01','gramp',AX+math.pi/2),(150,5.6,'take_picture','m',AX+math.pi),(160,6.9,'cell_phone_textmessage','m',AX-1.6),(165,-6.8,'idle_look_around_01','w',AX+1.9)): still(*q)
        [dress(q,700+i) for i,q in enumerate(P)];print('people',len(P))
    return K,P
PZ=lambda x,y:float(profile_z(*np.linalg.solve(np.stack([EX,EN],1),np.array([x,y]))))
def street_shot():
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d));sky('syferfontein_18d_clear_puresky',E_('LA',226));f.basin();o=bpy.data.objects['in'];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=corridor(v[:,0],v[:,1],-14,410,33.)|corridor(v[:,0],v[:,1],-165,-10,8.4);v[k,2]-=1.6;o.data.vertices.foreach_set('co',v.ravel());o.data.update();bpy.context.scene.cycles.diffuse_bounces=5;bpy.context.scene.cycles.max_bounces=10
    buildings(0,0,3800,skip=lambda x,y:corridor(x,y,-34,345,20.)|corridor(x,y,-170,-30,12.));trees(-300,0,2600,skip=lambda x,y:corridor(x,y,-40,345,19.)|corridor(x,y,-170,-30,8.));forest((-5600,-3300,-180,3300),1/75.,skip=lambda x,y:np.abs((np.arctan2(y-W2(128,0)[1],x-W2(128,0)[0])-(AX+np.pi)+np.pi)%(2*np.pi)-np.pi)>.62);K,P=build(gk=5)
    n1=f.noise1;cam=lambda t:(lambda s,m,h:(*W2(s,m),float(gs(s))+h))(124-4.6*t-.12*t*t,2.75-.46*t+.35*n1(t,2,.45),3.0+.16*t+.16*n1(t,3,.8));look=lambda t:(lambda s,m,h:(*W2(s,m),float(gs(s))+h))(74-4.6*t,.35+.5*n1(t,5,.4),4.7+.3*n1(t,6,.45)+.1*t)
    from close import Fall,Flutter
    def gust(t): u=min(max((t-3.0)/1.6,0),1);return .5*t+7.5*(1.6*(u**3-.5*u**4)+max(t-4.6,0)),.5+7.5*u*u*(3-2*u)
    def shed(p):
        # leaves come down under the crowns, in puffs, hardly ever over the middle of the road or above the tree tops
        s_=p[:,0]*EX[0]+p[:,1]*EX[1];n_=p[:,0]*EN[0]+p[:,1]*EN[1];h_=p[:,2]-gs(s_);puff=np.clip(.5+.9*np.sin(s_*.31+1.7*np.sin(s_*.11))*np.sin(s_*.17+n_*.5+h_*.35),.05,1);return np.clip(.10+np.exp(-((np.abs(n_)-4.8)/1.7)**2),0,1)*puff*np.where(h_>8.,np.exp(-(h_-8.)/1.2),1.)*(h_>-.2)
    q=np.array([W2(a_,b_) for a_ in(66.,125.) for b_ in(-8.,8.)]);z0=float(gs(np.array([66.,125.])).min());fall=Fall((*q.min(0),z0-.2),(*q.max(0),z0+12.5),2300,wind=EX,gust=gust,dens=shed,size=.030);flu=Flutter([f'gn{i}_lv' for i in range(5)]);apply(vis=E_('LV',5000),H=E_('LH',140),gain=E_('LG',.85),glow=E_('LW',.7))
    def upd(t): [p.update(t,PZ) for p in P];fall.update(t);flu.update(t,.8+.35*gust(t)[1]/2.)
    return f.Shot(cam,look,45,lambda t:.03*n1(t,7,.4),upd,dof=(lambda t:26.+3*n1(t,9,.3),1.3),dur=8,shut=.36)
def corridor(x,y,a,b,w): s=x*EX[0]+y*EX[1];n=x*EN[0]+y*EN[1];return (s>a)&(s<b)&(np.abs(n)<w)

"""westgate.py - the Cangshan gate as it really stands.

Plan from OpenStreetMap (ways 737470898, 737470897, 35872568, 51718754, 1146560463), in street metres: the bastion reaches from s=-12 to s=-34 and is 36.6 m wide, stubs of the old wall
8 m thick run on to |n|=33. Yu'er Road does NOT run through it: before the gate it parts into two one-way lanes that go round the bastion to the trunk road; through the arch leads a paved
way for people on foot. Outside: a paved square under big trees, a row of bollards, a zebra, the trunk road, and beyond it the archway of the Third Month Street.
Heights and proportions were measured in photographs of the gate from the town side (arch 5 m wide, 7.8 m high; wall 10.8 m with its parapet; ridge at 20 m)."""
import math,os,numpy as np,bpy
from bai import *
import gatewall as gw
from PIL import Image,ImageDraw,ImageFont
E0,E1=-12.,-34.;AW,AH=2.5,5.3;H,HP=9.7,10.75;HW0=18.3;BAT=.075;C0=-23.
Z0=lambda: float(gs(E0))                                                                     # everything is measured from the pavement before the east face
LANT=[];NOCORNER=[False]                                                                    # against the sky the corner lanterns cut the gap under the eaves into hard white scraps
wid=lambda z: HW0+.10*(5.4-np.asarray(z,float))                                              # half width of the bastion, wider at its foot
def fy(z): return E0+.0+BAT*(5.4-np.asarray(z,float))                                          # the east face leans back a little as it rises
def world(s,n,z):
    """street metres to the scene; s is counted from the leaning east face"""
    z=np.asarray(z,float);s=np.asarray(s,float)+BAT*(5.4-z);return np.stack([*np.moveaxis(W2(*np.broadcast_arrays(s,np.asarray(n,float))),-1,0),np.broadcast_to(z,np.broadcast_shapes(s.shape,np.shape(n)))+Z0()],-1)
def quads(name,Q,mat,uv=None):
    """Q (N,4,3) in street coordinates with z above the gate's ground"""
    Q=np.asarray(Q,float);V=np.concatenate([W2(Q[...,0],Q[...,1]),Q[...,2:]+Z0()],-1);return mesh(name,V.reshape(-1,3),np.arange(len(Q)*4).reshape(-1,4),mat,uv=uv)
def cyl(K,m,s,n,z0,z1,r0,r1=None,k=12):
    r1=r0 if r1 is None else r1;a=np.arange(k+1)*2*np.pi/k;Q=[];U=[]
    for a0,a1 in zip(a[:-1],a[1:]):
        c=lambda a,r,z:(s+r*math.cos(a),n+r*math.sin(a),z);Q+=[c(a0,r0,z0),c(a1,r0,z0),c(a1,r1,z1),c(a0,r1,z1)];U+=[(a0*r0,z0),(a1*r0,z0),(a1*r0,z1),(a0*r0,z1)]
    q=np.array(Q,float);w=q.copy();w[:,:2]=W2(q[:,0],q[:,1]);w[:,2]+=K.org;K.add(m,w,np.array(U,float))
def cap(K,m,s,n,z,r,k=12):
    a=np.arange(k)*2*np.pi/k;p=[(s+r*math.cos(t),n+r*math.sin(t),z) for t in a]
    for i in range(1,k-1,2): q=[p[0],p[i],p[i+1],p[(i+2)%k]];q=np.array(q,float);w=q.copy();w[:,:2]=W2(q[:,0],q[:,1]);w[:,2]+=K.org;K.add(m,w,q[:,:2])
# ------------------------------------------------------------------ roofs that sweep up from the middle of the eave
def side(K,A,B,T0,T1,lift,ext,P=2.7,bow=.30,mask=True):
    """one slope: eave from A to B, upper line T0 to T1; the corners rise by lift and reach out by ext"""
    A,B,T0,T1=[np.array(q,float) for q in(A,B,T0,T1)];e=B-A;L=np.linalg.norm(e);e/=L;o=np.array([e[1],-e[0],0.]);mid=(T0+T1)/2-(A+B)/2;o*=-np.sign(o@mid);up=mid;Hh=np.linalg.norm(up);a=float((T0-A)@e);b=L-float((T1-A)@e);z1=np.array([0,0,1.])
    def f(x,v):
        c=np.clip((x-a*v)/np.maximum(L-(a+b)*v,.1),0,1)*2-1;w=np.abs(c)**P*(1-v)**1.6;return A+e*(x+np.sign(c)*ext*w)[:,None]+up*v[:,None]+o*(ext*w)[:,None]+z1*(lift*w-bow*4*v*(1-v))[:,None]
    nu,nv=int((L+2*ext)/.235),int(Hh/.165);x,v=np.meshgrid((np.arange(nu)+.5)*L/nu,(np.arange(nv)+.3)/nv);x,v=x.ravel(),v.ravel();k=(x>a*v-.08)&(x<L-b*v+.08);x,v=x[k],v[k];P_=f(x,v);r=K.rng;Y=f(x,v+.01)-P_;Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=f(x+.05,v)-P_;X/=np.linalg.norm(X,axis=1,keepdims=True);fl=np.cross(X,Y)[:,2].mean()<0
    X=-X if fl else X;K.tiles.append(K.world(P_+[0,0,.03]+r.normal(0,.006,P_.shape),X+r.normal(0,.03,X.shape),Y+r.normal(0,.03,Y.shape)));g=np.linspace(0,1,29);q=np.linspace(0,1,9)
    for i in range(28):
        for j in range(8):
            c=[f(np.array([a*q[b_]+(L-(a+b)*q[b_])*g[a_]]),np.array([q[b_]]))[0]-[0,0,.05] for a_,b_ in((i,j),(i+1,j),(i+1,j+1),(i,j+1))];K.tri('dark',c[::-1] if fl else c);c2=[w-[0,0,.13] for w in c];K.tri('raft',c2 if fl else c2[::-1])
    return f,L,a,b,e,o
def bar(K,m,P,w,h):
    import street;P=np.asarray(P,float);street.sweep(K,P,np.broadcast_to(np.asarray(w,float),(len(P),)).copy(),np.broadcast_to(np.asarray(h,float),(len(P),)).copy(),m)
def eaves(K,f,L,o,q,n0,n1):
    """round tile ends, drip tiles, the painted ends of two rows of rafters under them"""
    n=int(L/.235)
    for i in range(n):
        x=np.array([(i+.5)*L/n]);c=f(x,np.array([0.]))[0]+o*.05
        if q.random()>.03: K.box('gband',c[0]-.055,c[0]+.055,c[1]-.055,c[1]+.055,c[2]-.045,c[2]+.085)
    g=np.linspace(0,L,int(L/.6)+1);p=np.array([f(np.array([x]),np.array([0.]))[0] for x in g])-o*.06-[0,0,.15];bar(K,'redp',p,.03,.10)
    n=int(L/.30)
    for i in range(n):
        x=np.array([(i+.5)*L/n])
        for v,dz,sz,m in((.012,-.235,.045,'dgb'),(.12,-.30,.055,'dgg')): c=f(x,np.array([v]))[0]+[0,0,dz];K.box(m,c[0]-sz,c[0]+sz,c[1]-sz,c[1]+sz,c[2]-sz,c[2]+sz)
def hipbar(K,f,L,end,q):
    """the mortared ridge over a hip, its foot curling out beyond the eave"""
    v=np.linspace(0,1,22);p=np.array([f(np.array([0. if end==0 else L])+(f.a if end==0 else -f.b)*t,np.array([t]))[0] for t in v]);d=p[0]-p[1];d/=np.linalg.norm(d);t=np.linspace(.45,.0,5)[:-1,None];p=np.concatenate([p[0]+d*t+np.array([0,0,1.])*t**1.7*.55,p]);u=np.r_[-np.linspace(.45,0,5)[:-1]/2.,v];w=np.interp(u,[-.23,0,.12,1],[.035,.085,.105,.10]);h=np.interp(u,[-.23,0,.12,1],[.10,.20,.27,.27]);bar(K,'gband',p+[0,0,.02],w,h);bar(K,'kerb',p+[0,0,.02]+np.c_[0*h,0*h,h-.03],w*1.3,.05)
    for t in(.05,.10,.15,.20,.25): i=int(np.interp(t,u,np.arange(len(u))));c=p[i]+[0,0,h[i]];K.box('gband',c[0]-.05,c[0]+.05,c[1]-.05,c[1]+.05,c[2],c[2]+.20)
def roof_(K,es,en,ts,tn,z,rise,lift,ext,q,bow=.30):
    """four sides round the point (C0,0): eave rectangle es x en (half sizes), upper line ts x tn, rise"""
    A=[(C0-es,-en,z),(C0+es,-en,z),(C0+es,en,z),(C0-es,en,z)];T=[(C0-ts,-tn,z+rise),(C0+ts,-tn,z+rise),(C0+ts,tn,z+rise),(C0-ts,tn,z+rise)]
    for k in range(4):
        j=(k+1)%4;f,L,a,b,e,o=side(K,A[k],A[j],T[k],T[j],lift,ext,bow=bow);f.a=a;f.b=b;eaves(K,f,L,o,q,0,0);hipbar(K,f,L,0,q)
# ------------------------------------------------------------------ the tower
def dougong(K,p,out,al,z,tiers,dep,k):
    """one bracket set: arms that step outwards tier by tier"""
    s,n=p;os,on=out;as_,an=al;c0,c1=('dgb','dgg') if k%2 else ('dgg','dgb')
    def arm(m,d,ho,ha,z0,z1,g=0.): cs,cn=s+os*d+as_*g,n+on*d+an*g;hs,hn=abs(os)*ho+abs(as_)*ha,abs(on)*ho+abs(an)*ha;K.box(m,cs-hs,cs+hs,cn-hn,cn+hn,z0,z1)
    K.box(c0,s-.13,s+.13,n-.13,n+.13,z,z+.13)
    for i in range(tiers):
        d=dep*(i+1)/tiers;zz=z+.13+.20*i;arm(c1,d/2,d/2+.05,.05,zz,zz+.11);arm(c0,d,.05,.20+.03*i,zz+.10,zz+.20);arm('gilt',d+.06,.012,.05,zz+.01,zz+.10)
        for sd in(-1,1): arm(c1,d,.05,.05,zz+.19,zz+.25,sd*(.20+.03*i))
def storey(K,hs,hn,z,h,bays,core,q,lower):
    """colonnade: painted columns, beams with their paintings, brackets in close order; behind it brick and lattice"""
    N=np.r_[-hn,-hn+np.cumsum(np.array(bays)*2*hn/sum(bays))];S=np.array([-hs,-hs/3,hs/3,hs]);cs,cn=core;pts=[(C0+a,b) for a in(-hs,hs) for b in N]+[(C0+a,b) for a in S[1:-1] for b in(-hn,hn)]
    for s,n in pts: cyl(K,'red',s,n,z,z+h*.55,.185,.18);cyl(K,'caihua',s,n,z+h*.55,z+h,.185,.175);cyl(K,'kerb',s,n,z-.02,z+.22,.27,.20)
    for e in(-hs,hs):
        K.box('caihua',C0+e-.11,C0+e+.11,-hn,hn,z+h-.52,z+h-.06);K.box('redp',C0+e-.15,C0+e+.15,-hn-.2,hn+.2,z+h-.06,z+h+.04);K.box('gilt',C0+e-.05,C0+e+.05,-hn,hn,z+h-.60,z+h-.55);K.box('dgb',C0+e-.04,C0+e+.04,-hn,hn,z+h-.84,z+h-.60)
    for e in(-hn,hn):
        K.box('caihua',C0-hs,C0+hs,e-.11,e+.11,z+h-.52,z+h-.06);K.box('redp',C0-hs-.2,C0+hs+.2,e-.15,e+.15,z+h-.06,z+h+.04);K.box('dgb',C0-hs,C0+hs,e-.04,e+.04,z+h-.84,z+h-.60)
    k=0;dep=.95 if lower else .85;t=3
    for e in(-hs,hs):
        for n in np.linspace(-hn,hn,int(2*hn/.62)+1): dougong(K,(C0+e,n),(np.sign(e),0),(0,1),z+h+.04,t,dep,k);k+=1
    for e in(-hn,hn):
        for s in np.linspace(C0-hs,C0+hs,int(2*hs/.62)+1): dougong(K,(s,e),(0,np.sign(e)),(1,0),z+h+.04,t,dep,k);k+=1
    top=z+h+.04+.13+.6
    for e in(-1,1): K.box('dgb',C0+e*(hs+dep)-.05,C0+e*(hs+dep)+.05,-hn-dep,hn+dep,top,top+.14);K.box('dgb',C0-hs-dep,C0+hs+dep,e*(hn+dep)-.05,e*(hn+dep)+.05,top,top+.14)
    # the walls behind: brick at the ends, red lattice doors between
    K.box('citybrick' if lower else 'redp',C0-cs,C0+cs,-cn,cn,z,z+h+.8)
    for e in(-1,1):
        x=C0+e*cs
        for i,(a,b) in enumerate(zip(N[:-1],N[1:])):
            a,b=max(a,-cn),min(b,cn)
            if b-a<.6 or (lower and i in(0,len(bays)-1)): continue
            m=4;w=(b-a-.2)/m
            for j in range(m):
                u=a+.1+j*w;K.box('red',x+e*.02,x+e*.10,u+.03,u+w-.03,z+.05,z+h-.5);K.box('paper',x+e*.10,x+e*.112,u+.12,u+w-.12,z+h*.38,z+h-.62);K.box('gilt',x+e*.10,x+e*.12,u+.14,u+w-.14,z+.22,z+h*.38-.14)
                for y in np.linspace(u+.12,u+w-.12,5): K.box('red',x+e*.112,x+e*.14,y-.012,y+.012,z+h*.38,z+h-.62)
                for y in np.arange(z+h*.38,z+h-.62,.17): K.box('red',x+e*.112,x+e*.14,u+.12,u+w-.12,y-.012,y+.012)
    out=dep+.55
    for e in(-1,1):
        for i,(a,b) in enumerate(zip(N[:-1],N[1:])): LANT.append((C0+e*(hs+out),(a+b)/2+q.normal(0,.05),z+h-.78+q.normal(0,.03)))
        for g in(() if NOCORNER[0] else (-1,1)): LANT.append((C0+e*(hs+out),g*(hn+.75),z+h-.60))
    for e in(() if NOCORNER[0] else (-1,1)): LANT.append((C0,e*(hn+out),z+h-.78))
    return top+.14
def tower(K,q):
    z=H+.32;K.box('kerb',C0-5.9,C0+5.9,-8.7,8.7,H,z);K.box('deck',C0-5.5,C0+5.5,-8.3,8.3,z,z+.03)
    t=storey(K,5.0,7.75,z,3.32,(3.,3.2,4.1,3.2,3.),(3.1,5.9),q,True);roof_(K,7.0,9.75,3.45,6.25,t-.05,1.75,1.65,.85,q,.24);K.box('dark',C0-5.5,C0+5.5,-8.2,8.2,t+.22,t+.27)      # lower eave: tips 21 m apart; a ceiling under it
    z2=t+1.60;t2=storey(K,3.2,6.0,z2,1.52,(2.2,2.4,3.,2.4,2.2),(3.0,5.8),q,False);e2=t2-.05
    # upper roof: hipped below, gabled above
    es,en=5.15,7.85;gs_,gn=2.55,5.25;r1=1.62;roof_(K,es,en,gs_,gn,e2,r1,1.70,.80,q,.18);zg=e2+r1;zr=zg+2.45;rn=gn-.02;K.box('dark',C0-es+1.45,C0+es-1.45,-en+1.45,en-1.45,e2+.27,e2+.32)
    for g in(-1,1): K.box('dgb',C0-gs_-.02,C0+gs_+.02,min(g*(gn-.40),g*(gn+.06)),max(g*(gn-.40),g*(gn+.06)),zg-.16,zg+.03)      # the sill of the gable
    for e in(-1,1): f,L,a,b,d,o=side(K,(C0+e*gs_,-rn,zg-.02),(C0+e*gs_,rn,zg-.02),(C0,-rn,zr),(C0,rn,zr),.0,.0,bow=.12);
    for g in(-1,1):
        n=g*(gn-.35);K.tri('redp',[(C0-gs_+.1,n,zg-.1),(C0+gs_-.1,n,zg-.1),(C0,n,zr-.1),(C0,n,zr-.1)] if g<0 else [(C0+gs_-.1,n,zg-.1),(C0-gs_+.1,n,zg-.1),(C0,n,zr-.1),(C0,n,zr-.1)])
        for e in(-1,1): v=np.linspace(0,1,12);p=np.c_[C0+e*gs_*(1-v)*1.02,np.full(12,g*(gn-.06)),zg+(zr-zg)*v-.12*4*v*(1-v)+.02];bar(K,'gband',p,.10,.30);bar(K,'dgb',p-[0,-g*.05*0,.40],.045,.34);p2=p[:1]+np.array([[e*.0,g*.0,.0]])
    v=np.linspace(-1,1,31);p=np.c_[np.full(31,C0),v*(rn-.05),zr+.02+.30*np.abs(v)**3.2];bar(K,'ridge',np.c_[p[:,:2],np.full(31,zr-.22)],.13,p[:,2]-zr+.26);bar(K,'gband',p,.17,.12);bar(K,'ridge',p+[0,0,.12],.12,.44);bar(K,'kerb',p+[0,0,.56],.18,.08)
    for g in(-1,1):                                                                          # the fish that swallow the ends of the ridge, tails up
        t_=np.linspace(0,1,12);y=g*(rn-.25+.35*np.sin(t_*2.6)*(1-t_*.5));zz=zr+.45+1.15*t_;bar(K,'ridge',np.c_[np.full(12,C0),y,zz],.11*(1-.65*t_)+.02,.42*(1-.7*t_)+.05);cyl(K,'dark',C0,g*(rn-.05),zr+1.5,zr+2.0,.012,.006,5)
    zc=zr+.62;[cyl(K,'ridge',C0,0.,zc+a,zc+b,r0,r1_,10) for a,b,r0,r1_ in((0,.18,.30,.30),(.18,.30,.22,.16),(.30,.52,.16,.24),(.52,.70,.24,.12),(.70,.86,.12,.18),(.86,1.02,.18,.07),(1.02,1.18,.07,.11),(1.18,1.30,.11,.04),(1.30,1.85,.018,.008))]
    # the great board on the side that looks at the mountain
    im=Image.new('RGB',(1600,360),(22,26,34));d=ImageDraw.Draw(im);d.rectangle([10,10,1589,349],outline=(150,104,40),width=12);ft=ImageFont.truetype(R+'fonts/LXGWWenKaiTC-Bold.ttf',270)
    for k,c in enumerate('極拱雲滇'): bb=ft.getbbox(c);d.text((215+390*k-(bb[2]+bb[0])/2,180-(bb[3]+bb[1])/2),c,font=ft,fill=(214,150,48))
    p=R+'geo/tex/dianyun.png';im.save(p);g=NT('dianyun');m=g.done(g('BsdfPrincipled',Base_Color=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0],Roughness=.5));s=C0-3.2-.95;zb=z2+.72;quads('dianyun',[[(s,3.6,zb),(s,-3.6,zb),(s-.28,-3.6,zb+1.5),(s-.28,3.6,zb+1.5)]],m,uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
    return zr
# ------------------------------------------------------------------ the wall
def m_bastion(real=False):
    """grey bricks in lime over a foot of paler dressed stone; streaks of white saltpetre all over the upper half, as in every photograph of it"""
    g=NT('citywall_r' if real else 'citywall');M=g.math;uv=g('TexCoord').outputs['UV'];P=g('NewGeometry').outputs['Position'];sz=g('SeparateXYZ',Vector=uv);u,v=sz.outputs[0],sz.outputs[1]
    wob=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=uv,i1=g('CombineXYZ',X=M('MULTIPLY',M('SUBTRACT',g.noise(P,.55,3),.5),.05),Y=M('MULTIPLY',M('SUBTRACT',g.noise(P,.38,3),.5),.07),Z=0.))
    def bond(w,h,mort,c1,c2,cm):
        b=g('TexBrick',Vector=wob,Color1=c1,Color2=c2,Mortar=cm,Scale=1.);b.offset=.5;b.squash=1.
        for k,q in(('Mortar Size',mort),('Mortar Smooth',.25),('Bias',0.),('Brick Width',w),('Row Height',h)): b.inputs[k].default_value=q
        return b.outputs['Color'],b.outputs['Fac']
    cb,fb=bond(.41,.112,.0065,(.215,.205,.185,1),(.120,.117,.108,1),(.260,.250,.225,1));cs,fs=bond(.78,.24,.006,(.255,.244,.215,1),(.170,.163,.145,1),(.110,.104,.092,1));low=M('LESS_THAN',v,3.35);c=g.mix(low,cb,cs);fm=g.mix(low,fb,fs)
    if real: c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];fm=0.
    fine=g.noise(P,21.,6,.7);mid=g.noise(P,4.2,6,.66);big=g.noise(P,.33,6,.62);c=g.mix(1.,c,g.mix(g.ramp(fine,.28,.72),(.74,.74,.73),(1.24,1.23,1.21)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(big,.3,.7),(.72,.73,.74),(1.20,1.17,1.10)),'MULTIPLY')
    st=g.noise(g.scale(uv,(2.3,.085,1)),1.,6,.68);run=M('MULTIPLY',g.ramp(st,.54,.72),g.ramp(v,3.4,10.4,.10,1.));c=g.mix(M('MULTIPLY',run,.72),c,(.040,.040,.036))      # rain runs down from the parapet
    s1=g.noise(g.scale(uv,(.62,1.9,1)),1.,8,.74,.9);s2=g.noise(g.scale(uv,(.13,.21,1)),1.,3,.5);s3=g.noise(g.scale(uv,(3.1,9.,1)),1.,4,.7);sal=M('MULTIPLY',g.ramp(M('ADD',M('MULTIPLY',s1,.72),M('MULTIPLY',s3,.28)),.515,.60),M('MULTIPLY',g.ramp(s2,.42,.60),g.ramp(v,3.4,6.5,.05,1.)));c=g.mix(M('MULTIPLY',sal,.66),c,g.mix(fine,(.38,.37,.345),(.60,.59,.56)))      # saltpetre blooms, white, torn, in horizontal drifts
    mo=M('MULTIPLY',g.ramp(g.noise(P,1.1,7,.7),.54,.68),M('MAXIMUM',g.ramp(v,1.1,.1),g.ramp(v,9.2,10.6)));c=g.mix(M('MULTIPLY',mo,.7),c,(.050,.056,.026));foot=g.ramp(v,.65,.05,0,.7);c=g.mix(M('MULTIPLY',foot,g.ramp(mid,.3,.6)),c,(.105,.090,.068))
    top=g.ramp(g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs[2],.6,.8);c=g.mix(top,c,g.mix(1.,g.mix(g.ramp(big,.3,.7),(.085,.083,.077),(.170,.163,.146)),g.mix(g.ramp(mid,.3,.65),(1.12,1.1,1.06),(.62,.64,.60)),'MULTIPLY'))
    dirt=M('MULTIPLY',low,M('MULTIPLY',g.ramp(g.noise(g.scale(uv,(1.1,.35,1)),1.,6,.7,.6),.42,.66),.72));c=g.mix(dirt,c,(.105,.098,.084));c=g.mix(M('MULTIPLY',low,M('MULTIPLY',g.ramp(g.noise(P,9.,5,.72),.55,.66),.6)),c,(.075,.072,.064))
    nn=g('SeparateXYZ',Vector=g('NewGeometry').outputs['Normal']).outputs;vlt=g.ramp(M('ABSOLUTE',M('ADD',M('MULTIPLY',nn[0],float(EX[0])),M('MULTIPLY',nn[1],float(EX[1])))),.25,.6,.22,1.)      # inside the vault light comes in along the wall: hands and carts have worn it smooth
    h=M('ADD',M('MULTIPLY',fm,-.011),M('MULTIPLY',M('ADD',M('MULTIPLY',fine,.007),M('MULTIPLY',mid,.010)),vlt));b=g('BsdfPrincipled',Base_Color=c,Roughness=.93,Normal=g.bump(h,1.));b.inputs['Specular IOR Level'].default_value=.2;return g.done(b)
def prism(name,sec,s0f,s1f,mat):
    """a block between two leaning faces: sec = list of (n,z) outlines, counter-clockwise from the east"""
    Q=[];U=[]
    for p in sec:
        k=len(p);p=[(float(a),float(b)) for a,b in p];E=[(s0f(b),a,b) for a,b in p];W=[(s1f(b),a,b) for a,b in p];Q+=[E,W[::-1]];U+=[[(a,b) for a,b in p],[(-a,b) for a,b in p[::-1]]]
        for i in range(k): j=(i+1)%k;d=math.hypot(p[j][0]-p[i][0],p[j][1]-p[i][1]);Q.append([E[i],W[i],W[j],E[j]]);lv=abs(p[j][1]-p[i][1])>abs(p[j][0]-p[i][0]);U.append([(E[i][0],p[i][1]),(W[i][0],p[i][1]),(W[j][0],p[j][1]),(E[j][0],p[j][1])] if lv else [(E[i][0],p[i][0]+40),(W[i][0],p[i][0]+40),(W[j][0],p[j][0]+40),(E[j][0],p[j][0]+40)])
    return quads(name,Q,mat,uv=np.array(U,float))
def body(mat):
    """the core of bastion and stubs, with the tunnel through it"""
    f=lambda z:fy(z)-.30;b=lambda z:E1-BAT*(5.4-z);Zs=np.r_[-3.,0.,H];sec=[]
    for sd in(-1,1):
        for z0,z1 in zip(Zs[:-1],Zs[1:]): p=[(sd*AW,z0),(sd*(wid(z0)-.02),z0),(sd*(wid(z1)-.02),z1),(sd*AW,z1)];sec.append(p if sd>0 else p[::-1])
    a=np.linspace(0,math.pi,33)
    for a0,a1 in zip(a[:-1],a[1:]): n0,n1=AW*math.cos(a1),AW*math.cos(a0);z0,z1=AH+AW*math.sin(a1),AH+AW*math.sin(a0);sec.append([(n0,z0),(n1,z1),(n1,H),(n0,H)])
    prism('bastion',sec,f,b,mat);W=[]
    for sd in(-1,1):
        n0,n1=17.2,33.;q=[(sd*n0,-3.),(sd*n1,-3.),(sd*(n1-.6),8.6),(sd*n0,8.6)];W.append(q if sd>0 else q[::-1])
    prism('stubs',W,lambda z:-18.6+BAT*(4-z),lambda z:-27.2-BAT*(4-z),mat)
    s=np.linspace(E0-.32,E1+.03,16);z=AH;V=[];UV=[]                                            # the soffit in one curve
    r=AW-.03
    for q in s:
        for t in a: V.append((*W2(q,r*math.cos(t)),Z0()+z+r*math.sin(t)));UV.append((q,3.6+t*AW))
    i=np.arange(len(V)).reshape(len(s),len(a));F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);mesh('soffit',np.array(V),F,mat,uv=np.array(UV)[F],smooth=True)
def courses(r):
    """the east face brick by brick: outlines and how far each stands out; the panel round the arch lies a hand deeper than the wall"""
    Q,D,L=[],[],[];PN,PZ=AW+.42,9.05;out=AW+.54
    def course(z,h,a,b,row,l0,l1,d,skip=None,pal=0):
        x=a-r.uniform(0,.4);k=row%4==3
        while x<b:
            l=(l0*.5 if k else r.uniform(l0,l1))*(1+r.normal(0,.012));x0,x1=max(x,a),min(x+l,b);x+=l+.010
            if x1-x0<.045: continue
            if skip:
                if x0>-skip and x1<skip: continue
                if x0<-skip<x1: x1=-skip
                if x0<skip<x1: x0=skip
                if x1-x0<.03: continue
            y=z+.010*math.sin(x0*.37+z*.5)+.006*math.sin(x0*1.3+row);t=r.normal(0,.0016);Q.append([(x0,y-t),(x1,y+t),(x1,y+h+t),(x0,y+h-t)]);D.append(d);L.append(pal)
    z=-.45;row=0
    while z<3.35: h=r.uniform(.20,.27);h=min(h,3.40-z) if 3.40-z<.40 else h;w=float(wid(z));course(z,h,-w-.02,w+.02,row,.55,1.05,.085,AW-.02,1);z+=h+.009;row+=2 if row%4==1 else 1
    while z<H-.10:
        h=.112+r.normal(0,.0012);w=float(wid(z));arch=AW-.02 if z+h/2<AH else math.sqrt(max(out*out-(z+h/2-AH)**2,0.))
        if z+h<PZ: course(z,h,-w,w,row,.38,.42,.062,PN);course(z,h,-PN+.01,PN-.01,row,.38,.42,-.10,arch or None)
        else: course(z,h,-w,w,row,.38,.42,.062)
        z+=h+.0095;row+=1
    for d,h in((.13,.075),(.17,.075)): w=float(wid(z));course(z,h,-w-.05,w+.05,0,.38,.42,d);z+=h+.008       # a drip of two courses where the parapet begins
    while z<HP-.10: h=min(.112,HP-.06-z);w=float(wid(z));course(z,h,-w,w,row,.38,.42,.050);z+=h+.0095;row+=1
    return np.array(Q,float),np.array(D),np.array(L)
def face(mat):
    r=np.random.default_rng(1390);gw.S1=E0;gw.AW,gw.AH,gw.H,gw.W=AW,AH,H,HW0;gw.world=world;q,d,pal=courses(r);N=len(q);d=d+r.normal(0,.0085,N)+np.where(r.random(N)<.15,-r.uniform(.012,.040,N),0)+.030*np.sin(q[:,0,0]*.31+1.)*np.sin(q[:,0,1]*.42+.6)*(d>0);c=gw.grey(N,r,.140,.200)*np.array([1.17,1.02,.80]);lm=c.sum(1,keepdims=True)/3;c=c*np.maximum(1.,.105/lm);st=(r.uniform(.255,.33,(N,1))*np.array([1.09,1.,.80]))*(1+r.normal(0,.010,(N,3)));st=np.where(r.random((N,1))<.07,st*r.uniform(.70,.88,(N,1)),st);c=np.where((pal==1)[:,None],st,c)
    for _ in range(26): a,b=r.uniform(-HW0,HW0),r.uniform(3.6,9);w,h=r.uniform(.6,2.8),r.uniform(.4,1.7);x_,y_=(q[:,0,0]-a)/w,(q[:,0,1]-b)/h;m=(x_**2+y_**2+.55*np.sin(x_*3.1+a)*np.cos(y_*2.3+b)+r.normal(0,.10,N)<1)&(pal==0);c[m]*=r.choice([.80,.86,1.14,1.22])*np.array([1.,1.,r.uniform(.92,1.08)])
    keep=r.random(N)>.00015;b_=np.minimum(d-.30,-.02);out=(q[keep],d[keep],c[keep]);Q_=q[keep]
    for k in(0,1):                                                                           # wall and sunken panel have different depths
        m=(d[keep]<0) if k else (d[keep]>=0);gw.laid(Q_[m],d[keep][m],-.35 if k else -.24,c[keep][m],r,f'gw_bricks{k}',mat);V=world(np.full((m.sum(),4),E0+(-.112 if k else .048)),Q_[m][...,0]+np.array([-.007,.007,.007,-.007]),Q_[m][...,1]+np.array([-.007,-.007,.007,.007]));n=int(m.sum());cm=np.array([.215,.206,.186])*r.uniform(.6,1.1,(n,1));mesh(f'gw_mortar{k}',V.reshape(-1,3),np.arange(4*n).reshape(-1,4),mat,uv=Q_[m],col=cm)
    qa,da=gw.arch(r);qa=qa[:,::-1];gw.laid(qa,da-.15,-.40,gw.grey(len(qa),r,.085,.175),r,'gw_arch',mat)
    PN,PZ=AW+.42,9.05;J=[]
    for sd in(-1,1): J.append([(sd*PN,0.),(sd*PN,PZ)])
    V=[world([E0-.13,E0+.05,E0+.05,E0-.13],[p[0][0]]*4,[p[0][1],p[0][1],p[1][1],p[1][1]]) for p in J]+[world([E0-.13,E0+.05,E0+.05,E0-.13],[-PN,-PN,PN,PN],[PZ]*4)];mesh('gw_return',np.concatenate(V),np.arange(12).reshape(-1,4),mat,uv=np.array([[(0,1.1),(.18,1.1),(.18,3.3),(0,3.3)]]*3),col=np.tile([.13,.126,.116],(3,1)))
    print('bricks',N,'arch',len(qa));return r
def tablet():
    """grey marble in a pale frame, the name in worn gold, read from the right"""
    im=Image.new('RGB',(1200,560),(104,101,92));d=ImageDraw.Draw(im);d.rectangle([46,46,1153,513],fill=(62,72,82));d.rectangle([46,46,1153,513],outline=(96,92,82),width=8);ft=ImageFont.truetype(R+'fonts/YujiBoku-Regular.ttf',320)
    for k,c in enumerate('門山蒼'): bb=ft.getbbox(c);d.text((235+365*k-(bb[2]+bb[0])/2,280-(bb[3]+bb[1])/2),c,font=ft,fill=(206,164,60))
    p=R+'geo/tex/gate_real.png';im.save(p);g=NT('tablet');P=g('NewGeometry').outputs['Position'];c=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0];c=g.mix(1.,c,g.mix(g.ramp(g.noise(g.scale(P,(2.2,2.2,.6)),1.4,6,.68),.35,.68),(1.05,1.05,1.05),(.50,.49,.46)),'MULTIPLY');m=g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.6));z0,z1,w=8.28,9.0,.80;s=E0-.045
    V=[world([s]*4,[-w,w,w,-w],[z0,z0,z1,z1])]+[world([s-.10,s,s,s-.10],[a,a,b,b],[c_,c_,d_,d_]) for a,b,c_,d_ in((-w,-w,z0,z1),(w,w,z0,z1))]+[world([s-.10,s,s,s-.10],[-w,-w,w,w],[z]*4) for z in(z0,z1)];U=np.array([[(0,0),(1,0),(1,1),(0,1)]]+[[(.01,.01),(.03,.01),(.03,.03),(.01,.03)]]*4);mesh('tablet',np.concatenate(V),np.arange(20).reshape(-1,4),m,uv=U)
def merlons(K,q):
    """toward the town the parapet is plain; the battlements look at the mountain"""
    w=float(wid(HP))
    K.box('citybrick',E0-.10-.42,E0-.05-.30,-w,w,H,HP-.02);x_=-w-.05
    while x_<w+.05: l_=min(q.uniform(.55,1.25),w+.05-x_);z_=q.normal(0,.010)+.022*math.sin(x_*.43)+.014*math.sin(x_*1.21+2.);q.random()<.03 or K.box('kerb',E0-.56+q.normal(0,.008),E0-.18+q.normal(0,.010),x_+.004,x_+l_-.004,HP-.05,HP+.055+z_);x_+=l_
    e=E1+BAT*0+.35
    K.box('citybrick',e-.05,e+.45,-w,w,H,H+.55);[K.box('citybrick',e-.05,e+.45,n,n+1.35+q.normal(0,.03),H+.55,H+1.45+q.normal(0,.02)) for n in np.arange(-w,w-1.2,2.02)]
    for sd in(-1,1): K.box('citybrick',E1+.4,E0-.3,sd*(w-.42),sd*w,H,HP-.05);K.box('kerb',E1+.4,E0-.3,sd*(w-.46),sd*(w+.05),HP-.05,HP+.04)
    for sd in(-1,1):                                                                         # and along the stubs
        for n in np.arange(18.,32.2,2.02): K.box('citybrick',-27.6,-27.15,sd*n,sd*(n+1.35),8.6,10.0)
        K.box('citybrick',-27.6,-27.15,sd*17.8,sd*32.4,8.6,9.2);K.box('citybrick',-19.0,-18.6,sd*17.8,sd*32.4,8.6,9.5);K.box('citybrick',-27.6,-18.6,sd*32.0,sd*32.4,8.6,9.5)
    K.box('deck',E1+.5,E0-.45,-w+.3,w-.3,H,H+.03);[K.box('deck',-27.2,-18.9,sd*17.4,sd*32.1,8.6,8.63) for sd in(-1,1)]
    for sd in(-1,1):                                                                          # steps from the walk of the stubs up to the bastion
        for i in range(6): K.box('kerb',-24.6,-22.2,sd*(18.2+.32*i),sd*(18.2+.32*(i+1)),8.63,H-.17*i)
def gate(K):
    """everything of the gate; the kit's origin stays at its ground"""
    q=np.random.default_rng(404);K.sg=1;K.org=Z0();LANT.clear();[K.M.__setitem__(k,f_()) for k,f_ in {**dflt(),**MORE}.items() if K.M.get(k) is None];mb=m_bastion();K.M['citybrick']=mb;K.M['citywall']=mb;K.M['raft']=bai_p('k_raft',(.055,.115,.135),.8);K.M['redp']=bai_p('k_redp',(.30,.042,.030),.6);K.M['cream']=scan('k_cream','white_plaster_02',2.6,notile=True,wet=.66,val=1.02,sat=.6,tint=(1.,.83,.55));K.M['ridge']=scan('k_ridge','grey_plaster_02',1.3,sat=.3,val=.92,notile=True,wet=.6)
    body(mb);r=face(m_bastion(True));tablet();merlons(K,q);T0=len(K.tiles);tower(K,q);[K.age.__setitem__(k,((int(q.integers(3,9))+.94)/53.7,float(q.uniform(.25,.6)))) for k in range(T0,len(K.tiles))];K.sagk_age=True;K.gate_tiles=(T0,len(K.tiles));K.par=[]
    # lamps along the passage, floor lights at its foot
    for sd in(-1,1):
        pass                                                                                 # no lamps along the vault: against the low sun their boxes read as holes in the wall
    for n0,h in((-7.2,1.9),(7.4,1.9)): K.box('redp',E0+.62,E0+.70,n0-.16,n0+.16,.55,h);K.box('gilt',E0+.70,E0+.71,n0-.05,n0+.05,.75,h-.25);K.box('black',E0+.64,E0+.68,n0-.03,n0+.03,.1,.55)
    import street;V,F=[],[];D=E0+.10
    for z0,rad,seed in((9.45,.012,0),(9.38,.009,2)): n=np.arange(-HW0+.3,HW0-.2,.12);p=((n+seed*.37)%1.75)/1.75;gw.tube_(V,F,world(np.full(len(n),D+.03),n,z0-.15*(4*p*(1-p))*(.5+.2*seed)),rad)
    for n0,z1,z2,rad in((6.35,9.4,2.1,.016),(-9.4,9.4,.4,.020)): z=np.linspace(z1,z2,40);gw.tube_(V,F,world(np.full(40,D+rad),n0+.012*np.sin(z*2.1+n0),z),rad)
    mesh('gcables',np.concatenate(V),np.concatenate(F),bai_p('k_cable',(.016,.016,.017),.6));K.box('gw_g',E0+.42,E0+.66,6.12,6.62,1.45,2.15)
def bai_p(n,c,q): import bai;return bai.m_plain_(n,c,q)
def opal():
    """milk glass: glows where the sun stands behind it and throws no more than half a shadow"""
    g=NT('k_globe');M=g.math;P=g('NewGeometry');N_=g('SeparateXYZ',Vector=P.outputs['Normal']).outputs[2];q=P.outputs['Position'];spot=g.ramp(g.noise(q,26.,5,.7),.50,.72);run=g.ramp(g.noise(g.scale(q,(1.,1.,.10)),21.,4,.65),.48,.70)          # years of dust: grey on top, runs below it, fly specks; the plastic has yellowed
    dust=M('MULTIPLY',g.ramp(N_,-.15,.85),.62);dust=M('MAXIMUM',dust,M('MULTIPLY',run,.42));dust=M('MAXIMUM',dust,M('MULTIPLY',spot,.35));col=g.mix(dust,(.60,.55,.43),(.255,.235,.195));b=g('BsdfPrincipled',Base_Color=col,Roughness=.34);t=g('BsdfTranslucent',Color=g.mix(dust,(.70,.62,.46),(.24,.21,.16)));m=g('MixShader');m.inputs[0].default_value=.36;g.put(m.inputs[1],b);g.put(m.inputs[2],t);x=g('MixShader');lp=g('LightPath');g.put(x.inputs[0],g.math('MULTIPLY',lp.outputs['Is Shadow Ray'],.62));g.put(x.inputs[1],m);g.put(x.inputs[2],g('BsdfTransparent',Color=(.95,.92,.85)));return g.done(x)
# ------------------------------------------------------------------ the ground around it
def zone(s,n):
    """height of the paving before, in and behind the gate"""
    s,n=np.asarray(s,float),np.asarray(n,float);from basin import ground;w=np.clip((np.abs(n)-42.)/22.,0,1);w=w*w*(3-2*w);p=W2(s,n);return (gs(s)+.07)*(1-w)+(ground(p[...,0].ravel(),p[...,1].ravel()).reshape(s.shape)+.12)*w
LOOP=dict(n=np.array([(3.2,6.),(.6,13.),(-2.4,24.),(-4.2,31.5),(-8.6,36.3),(-16,38.),(-40,36.6),(-66,34.6),(-78.,33.9)],float),s=np.array([(3.2,-6.),(.4,-14.),(-1.8,-26.),(-5.6,-33.6),(-13.,-37.6),(-24.,-38.2),(-45,-38.6),(-57.,-39.6),(-63.,-44.5),(-67.5,-52.)],float))
def m_setts(name='setts',w=.62,h=.31,c0=(.080,.079,.075),c1=(.114,.110,.102),along=False,extra=None):
    """slabs of dark limestone laid across the way, polished by soles and tyres, tar and oil in the joints"""
    g=NT(name);M=g.math;P=g('NewGeometry').outputs['Position'];sz=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']);u,v=sz.outputs[0],sz.outputs[1];q=g('CombineXYZ',X=u if along else v,Y=v if along else u,Z=0.);wob=g('VectorMath',_o=0,_set={'operation':'ADD'},i0=q,i1=g('CombineXYZ',X=M('MULTIPLY',M('SUBTRACT',g.noise(P,.8,3),.5),.05),Y=M('MULTIPLY',M('SUBTRACT',g.noise(P,.6,3),.5),.05),Z=0.))
    b=g('TexBrick',Vector=wob,Color1=(*c0,1),Color2=(*c1,1),Mortar=(.030,.028,.024,1),Scale=1.);b.offset=.5;b.offset_frequency=2;b.squash=1.25;b.squash_frequency=3
    for k,x in(('Mortar Size',.007),('Mortar Smooth',.35),('Bias',0.),('Brick Width',w),('Row Height',h)): b.inputs[k].default_value=x
    c,fm=b.outputs['Color'],b.outputs['Fac'];fine=g.noise(P,26.,6,.72);mid=g.noise(P,3.3,6,.68);big=g.noise(P,.16,5,.6);c=g.mix(1.,c,g.mix(g.ramp(fine,.28,.72),(.70,.70,.70),(1.30,1.29,1.26)),'MULTIPLY');c=g.mix(1.,c,g.mix(g.ramp(big,.30,.70),(.62,.63,.65),(1.36,1.32,1.24)),'MULTIPLY');c=g.mix(M('MULTIPLY',g.ramp(mid,.54,.68),.55),c,(.030,.029,.027))
    bx=g('TexVoronoi',_set={'feature':'F1','distance':'CHEBYCHEV'},Vector=g('CombineXYZ',X=M('MULTIPLY',u,.13),Y=M('MULTIPLY',v,.10),Z=0.),Scale=1.,Randomness=.7);pr=g('SeparateColor',i0=bx.outputs[1]).outputs[0];pd=M('MULTIPLY',g.ramp(bx.outputs[0],.250,.238),M('GREATER_THAN',pr,.72));c=g.mix(M('MULTIPLY',pd,.8),c,g.mix(pr,(.034,.034,.035),(.120,.116,.108)))      # squares taken up and closed with tar
    b2=g('TexBrick',Vector=wob,Color1=(0,0,0,1),Color2=(0,0,0,1),Mortar=(1,1,1,1),Scale=1.);b2.offset=.5;b2.offset_frequency=2;b2.squash=1.25;b2.squash_frequency=3
    for k,x in(('Mortar Size',.045),('Mortar Smooth',1.),('Bias',0.),('Brick Width',w),('Row Height',h)): b2.inputs[k].default_value=x
    lane=M('SUBTRACT',v,M('MULTIPLY',M('SUBTRACT',g.noise(P,.11,2),.5),3.4));tr=M('EXPONENT',M('MULTIPLY',M('POWER',M('DIVIDE',lane,2.1),2.),-1.));grit=g.noise(P,5.5,5,.7)
    c=g.mix(M('MULTIPLY',M('MULTIPLY',b2.outputs['Fac'],g.ramp(grit,.36,.62)),M('SUBTRACT',.85,M('MULTIPLY',tr,.45))),c,(.036,.033,.027))                    # what the broom leaves: dirt from the joints creeps over the edges of the slabs, less where everybody walks
    c=g.mix(1.,c,g.mix(M('MULTIPLY',tr,g.ramp(mid,.25,.6,.55,1.)),(.90,.90,.90),(1.42,1.40,1.35)),'MULTIPLY')      # soles have polished a way to the arch
    gum=g('TexVoronoi',_set={'feature':'F1'},Vector=P,Scale=1.7,Randomness=1.);gp=g('SeparateColor',i0=gum.outputs[1]);c=g.mix(M('MULTIPLY',g.ramp(M('SUBTRACT',gum.outputs[0],M('MULTIPLY',gp.outputs[1],.030)),.020,.012),M('GREATER_THAN',gp.outputs[0],.35)),c,(.028,.027,.026))      # chewing gum
    sp=g.noise(P,.85,6,.72);c=g.mix(M('MULTIPLY',g.ramp(sp,.60,.66),.42),c,(.040,.037,.032))                    # spilt water, tea, oil
    if extra: c=extra(g,c,sz,P)
    h_=M('ADD',M('MULTIPLY',fm,-.010),M('ADD',M('MULTIPLY',fine,.0022),M('MULTIPLY',mid,.004)));r=g.mix(g.ramp(g.noise(P,.9,5,.6),.35,.65),(.50,.50,.50),(.86,.86,.86));bs=g('BsdfPrincipled',Base_Color=c,Roughness=M('ADD',M('MULTIPLY',g.ramp(g.noise(P,.9,5,.6),.35,.65),.30),.55),Normal=g.bump(h_,1.));bs.inputs['Specular IOR Level'].default_value=.22;return g.done(bs)
def ribbon(P,w,name,mat,dz,step=1.4,uvw=1.):
    """a road along a polyline"""
    from scipy.interpolate import PchipInterpolator as PI;l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];t=np.arange(0,l[-1]+step/2,step).clip(0,l[-1]);c=np.stack([np.interp(t,l,P[:,0]),np.interp(t,l,P[:,1])],1);k=np.hanning(9)[1:-1];k/=k.sum();c=np.stack([np.convolve(np.pad(c[:,i],3,'reflect',reflect_type='odd'),k,'valid') for i in(0,1)],1);T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.stack([-T[:,1],T[:,0]],1);O=[]
    for (a,za,ma),(b,zb,_) in zip(w[:-1],w[1:]):
        rk=np.clip(np.minimum(t-3.,l[-1]-t)/4.,0,1);rk=(rk*rk*(3-2*rk))[:,None];p=c+N*a;q=c+N*b;Q=np.stack([p,q],1);z=zone(Q[...,0],Q[...,1])+dz*(.15+.85*rk)+np.array([za,zb])*rk;V=np.concatenate([W2(Q[...,0],Q[...,1]),z[...,None]],-1).reshape(-1,3);i=np.arange(len(V)).reshape(-1,2);F=np.stack([i[:-1,0],i[1:,0],i[1:,1],i[:-1,1]],1);n=np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,3]]-V[F[0,0]])[2];F=F if n>=0 else F[:,::-1];uv=np.stack([np.repeat(t,2),np.tile([a,b+(.15 if a==b else 0)],len(t))],1)*uvw;O.append(mesh(f'{name}_{len(O)}',V,F,ma,uv=uv[F]))
    return c,N
def ground_real(K,grime=None):
    """one sheet of paving from the end of the street to the trunk road, cut round the bastion; over it the two lanes, kerbs, beds"""
    a=np.r_[np.arange(-76.8,-34.,1.6),np.arange(-34.,-11.9,2.),np.arange(-10.,14.05,1.5),14.05];b=np.r_[np.arange(-64,-20,2.),np.arange(-20,20.1,1.),np.arange(22,64.1,2.)];S,N=np.meshgrid(a,b);z=zone(S,N);V=np.concatenate([W2(S,N),z[...,None]],-1).reshape(-1,3);V[__import__('ascent').HW(V[:,0],V[:,1],-1.),2]-=.55;i=np.arange(S.size).reshape(S.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);uv=np.stack([S.ravel(),N.ravel()],1);sc=S.ravel()[F].mean(1);nc=N.ravel()[F].mean(1)
    ext=lambda g,c,sz,P:c
    m1=m_setts();m2=m_setts('setts_w',.72,.36,(.092,.088,.079),(.130,.123,.109));soil=scan('gsoil','rocky_terrain_02',2.6,sat=.7,val=.50,tint=(1.,.92,.76),notile=True)
    east=(sc>-13);path=(sc<=-13)&(np.abs(nc)<14.5);lot=(sc<=-34)&(np.abs(nc)>=14.5)&(np.abs(nc)<34);rest=~(east&(np.abs(nc)<44))&~path&~lot
    asph=scan('lot','asphalt_02c',3.3,sat=.35,val=.62,notile=True,extra=grime)
    for nm,k,m in(('fore',east&(np.abs(nc)<44),m1),('path',path,m2),('lot',lot,asph),('gsoil',rest,soil)):
        if k.any(): mesh('wg_'+nm,V,F[k],m,uv=uv[F[k]],smooth=True)
    road=scan('looproad','asphalt_02c',3.3,sat=.35,val=.70,notile=True,extra=grime);kb=K.M['kerb'];pv=scan('looppave','large_grey_tiles',3.,sat=.5,val=.52,notile=True,extra=grime);C={}
    for k in LOOP: C[k]=ribbon(LOOP[k][1 if k=='n' else 1:],[(-5.1,.14,pv),(-3.4,.14,kb),(-3.25,.14,kb),(-3.25,.0,road),(3.25,.0,kb),(3.25,.14,kb),(3.4,.14,pv),(5.1,.14,None)],'loop_'+k,None,.03)
    B=lambda m,s0,s1,n0,n1,z0,z1:K.box(m,s0,s1,n0,n1,z0,z1);r=np.random.default_rng(88)
    def at(s,n): K.org=float(zone(np.array([s]),np.array([n]))[0])
    # a kerb and a narrow bed of clipped shrubs at the foot of the wall
    for n0,n1 in((-17.6,-10.4),(3.6,17.6)):
        for q in np.arange(n0,n1-.1,1.8): at(E0+1.6,q);e=min(q+1.8,n1);B('kerb',E0+2.15,E0+2.30,q,e-.01,-.1,.15);B('pave',E0-.2,E0+2.15,q,e,-.1,.145)
    # raised beds under the trees outside, edged with pale stone
    for sd in(-1,1):
        for ref,a_,b_ in((4.8,4.45,4.75),(13.6,13.75,13.45)): slope('bedkerb',-66.,-38.,sd*ref,[(sd*q_,h_) for q_,h_ in((a_,-.2),(a_,.40),(a_+(b_-a_)*.07,.42),(b_,.42),(b_,.30))],K.M['kerb'],1.)
        slope('bedtop',-66.,-38.,sd*9.,[(sd*q_,.36) for q_ in np.linspace(4.74,13.46,8)],K.M['bed'])
        for e in(-66.3,-38.0):
            for q in np.arange(4.45,13.7,1.55): at(e,sd*q);B('kerb',e,e+.3,sd*q,sd*(q+1.53),-.2,.42)
    from basin import ground                                                                 # the paved mouth of the Third Month Street round the archway
    a=np.arange(-152.,-103.4,.8);b=np.arange(-14.,13.1,.9);S,N=np.meshgrid(a,b);p=W2(S.ravel(),N.ravel());z=ground(p[:,0],p[:,1])+.118;i=np.arange(S.size).reshape(S.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);uv=np.stack([S.ravel(),N.ravel()],1);import ascent;hw=ascent.HW(p[:,0],p[:,1],-1.3);F=F[~hw[F].any(1)];mesh('wg_sanyue',np.c_[p,z-.05*ascent.HW(p[:,0],p[:,1],.0)],F,m2,uv=uv[F],smooth=True)
    # bollards where the square meets the trunk road
    for n in np.arange(-4.2,4.6,1.4): at(-70.,n);cyl(K,'kerb',-70.,n,-.1,.72,.13,.12,10);cap(K,'kerb',-70.,n,.72,.12,10)
    K.org=0.;return C
def beside(K,sg,people=None):
    """what lines the open space: ivy wall, waiting pavilion, sign posts, scooters, parked cars"""
    r=np.random.default_rng(707);B=lambda m,s0,s1,n0,n1,z0,z1:K.box(m,s0,s1,n0,n1,z0,z1);K.sg=1
    def at(s,n): K.org=float(gs(s))+.07
    # low wall of the school, hidden under ivy
    for s in np.arange(4.5,17.4,1.6): at(s,-8);B('stone',s,s+1.6,-8.55,-8.15,-.3,2.25);B('kerb',s,s+1.6,-8.62,-8.08,2.25,2.36)
    for s in(17.6,21.6): at(s,-8.3);B('gband',s-.35,s+.35,-8.75,-8.05,-.2,3.3);B('dark',s-.5,s+.5,-8.9,-7.9,3.3,3.42);B('dark',s-.36,s+.36,-8.76,-8.04,3.42,3.56)
    at(19.6,-8.3);[B('ygrn',s-.02,s+.02,-8.35,-8.31,.15,2.1+.3*math.sin((s-18)/3.2*math.pi)) for s in np.arange(18.05,21.2,.14)];[B('ygrn',18.,21.2,-8.36,-8.30,z,z+.05) for z in(.2,1.1,1.95)]
    text_board('school','大理一中',(19.4,-8.18,1.35),1.75,.62,(16,72,150),(236,238,240),face=1)
    # pavilion where the electric carts stop
    for s in(4.9,8.3,11.7):
        at(s,-6.1);[B('mar',s-.09,s+.09,n-.09,n+.09,0,2.75) for n in(-6.75,-5.75)]
    for a,b in((4.9,8.3),(8.3,11.7)): at((a+b)/2,-6.7);B('mar',a+.05,b-.05,-6.80,-6.72,.55,2.2);B('mar',a,b,-6.80,-6.70,2.35,2.6);B('mar',a,b,-5.8,-5.7,2.35,2.6);B('mar',a+.2,b-.2,-6.45,-6.05,.42,.50);[B('mar',x,x+.08,-6.4,-6.1,0,.42) for x in(a+.4,b-.5)]
    at(8.3,-6.7);B('mar',4.96,11.64,-6.87,-6.81,.50,2.40)
    for n in np.arange(-4.4,4.3,1.1): K.org=float(zone(np.array([14.]),np.array([n+.5]))[0]);B('kerb',13.70,14.34,n,n+1.085,-.25,.014)      # a sill of stone where the asphalt ends
    at(8.3,-6.2);z=2.7
    for e in(-1,1): q=[(4.3,-6.25+e*.95,z),(12.3,-6.25+e*.95,z),(12.3,-6.25,z+.62),(4.3,-6.25,z+.62)];side(K,q[0],q[1],q[3],q[2],.0,.0,bow=.05)
    bar(K,'gband',np.array([(4.2,-6.25,z+.62),(8.3,-6.25,z+.60),(12.4,-6.25,z+.62)]),.10,.22)
    poster('post_a',(6.6,-6.70,1.42),2.2,1.45,0);poster('post_b',(10.0,-6.70,1.42),2.6,1.45,1)
    # the post with two round boards seen from behind, the white lamp mast, the blue boards of the car park
    at(3.2,-6.2)
    at(1.,12.);cyl(K,'whitep',-6.4,15.6,0,5.2,.07,.055,10);B('whitep',-6.44,-6.36,15.1,16.1,4.2,4.26);B('cream_',-6.42,-6.38,15.15,15.6,2.6,4.1);[B('lampw',-6.52,-6.28,n-.12,n+.12,4.1,4.36) for n in(14.7,16.5)];B('whitep',-6.42,-6.38,14.7,16.5,4.36,4.40)
    text_board('park_a','P',(5.6,9.55,2.45),1.05,1.5,(12,74,176),(238,240,242),face=1,sub='停车',post=True,K=K);text_board('park_b','P',(8.2,7.4,1.35),.62,1.9,(12,74,176),(238,240,242),face=1,sub='停车场',post=True,K=K)
def disc(K,c,r):
    s,n,z=c
    for a0 in np.arange(0,2*np.pi-.01,np.pi/12):
        a1=a0+np.pi/12;K.tri('alu',[(s,n,z),(s,n+r*math.cos(a0),z+r*math.sin(a0)),(s,n+r*math.cos((a0+a1)/2),z+r*math.sin((a0+a1)/2)),(s,n+r*math.cos(a1),z+r*math.sin(a1))]);K.tri('alu',[(s-.02,n,z),(s-.02,n+r*math.cos(a1),z+r*math.sin(a1)),(s-.02,n+r*math.cos((a0+a1)/2),z+r*math.sin((a0+a1)/2)),(s-.02,n+r*math.cos(a0),z+r*math.sin(a0))])
    for y in(-.28,.28): K.box('gband',s+.0,s+.03,n+y*r-.02,n+y*r+.02,z-r*.85,z+r*.85)
def text_board(name,t,c,w,h,bg,fg,face=1,sub=None,post=False,K=None):
    """an enamelled board; c = centre, looking east"""
    W_,H_=int(420*w),int(420*h);im=Image.new('RGB',(W_,H_),bg);d=ImageDraw.Draw(im);d.rectangle([8,8,W_-9,H_-9],outline=fg,width=5);F=lambda k:ImageFont.truetype(R+'fonts/LXGWWenKaiTC-Bold.ttf',int(k))
    k=min(W_/len(t)*.86,H_*(.52 if sub else .72));d.text((W_/2,H_*(.34 if sub else .5)),t,font=F(k),fill=fg,anchor='mm')
    if sub:
        if w<h*.5:
            for i,ch in enumerate(sub): d.text((W_/2,H_*(.62+.15*i)),ch,font=F(min(W_*.6,H_*.14)),fill=fg,anchor='mm')
        else: d.text((W_/2,H_*.77),sub,font=F(W_/len(sub)*.7),fill=fg,anchor='mm')
    p=R+f'geo/tex/{name}.png';im.save(p);g=NT(name);m=g.done(g('BsdfPrincipled',Base_Color=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0],Roughness=.4));s,n,z=c;z+=float(gs(s))+.07-Z0();quads(name,[[(s,n-w/2,z-h/2),(s,n+w/2,z-h/2),(s,n+w/2,z+h/2),(s,n-w/2,z+h/2)]],m,uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
    if post: K.org=float(gs(s))+.07;K.box('whitep',s-.05,s-.01,n-w/2-.02,n+w/2+.02,c[2]-h/2-.02,c[2]+h/2+.02);cyl(K,'whitep',s-.08,n,0,c[2]+h/2,.045,.045,8)
def poster(name,c,w,h,k):
    """lit boxes in the pavilion: one picture of a landscape, one page of text"""
    r=np.random.default_rng(k+3);W_,H_=900,600;y=np.linspace(0,1,H_)[:,None,None];a=(np.array([32,104,138])*(1-y)+np.array([150,196,196])*y)*np.ones((H_,W_,3)) if k==0 else np.ones((H_,W_,3))*np.array([26,30,48]);im=Image.fromarray(a.astype('u1'));d=ImageDraw.Draw(im)
    if k==0: x=np.arange(W_);m=360+60*np.sin(x/140)+34*np.sin(x/47+1)+12*np.sin(x/17);d.polygon([*zip(x.tolist(),m.tolist()),(W_,H_),(0,H_)],fill=(30,70,74));d.ellipse([560,120,700,260],fill=(232,214,150))
    else:
        F_=lambda k:ImageFont.truetype(R+'fonts/LXGWWenKaiTC-Bold.ttf',k);d.text((60,30),'苍山门',font=F_(64),fill=(226,190,104));d.text((280,52),'CANGSHAN GATE',font=F_(34),fill=(190,196,210))
        for i,t in enumerate(('大理古城西门，明洪武十五年（1382）建城时所辟，','西望苍山，因山得名。城台青砖包砌，下为条石，','上建重檐歇山城楼。城门外即三月街，每年农历','三月十五至二十一日，各族群众在此赶街、赛马、','对歌，相传始于唐代。','','古城游览图    公共自行车    公交 三月街口站','请勿攀爬城墙，共同爱护文物')): d.text((60,136+54*i),t,font=F_(33),fill=(206,210,222))
    p=R+f'geo/tex/{name}.png';im.save(p);g=NT(name);m=g.done(g('BsdfPrincipled',Base_Color=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0],Roughness=.15));s,n,z=c;z+=float(gs(s))+.07-Z0();quads(name,[[(s+w/2,n,z-h/2),(s-w/2,n,z-h/2),(s-w/2,n,z+h/2),(s+w/2,n,z+h/2)]],m,uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]))
def ivy(N=30000):
    """the wall of the school yard: a hanging of ivy, green with rust in it"""
    r=np.random.default_rng(5);s=r.uniform(4.3,17.3,N);z=2.45*r.beta(1.7,1.15,N)+.05;top=r.random(N)<.22;n=np.where(top,-8.35+r.normal(0,.28,N),-8.10+r.gamma(2.,.075,N));z=np.where(top,2.36+r.gamma(1.5,.07,N),z+.10*np.sin(s*1.7));k=(np.sin(s*1.3+2*np.sin(z*2.1))+r.normal(0,.7,N)>-.9)|top;s,n,z,top=s[k],n[k],z[k],top[k];N=len(s);c=np.c_[W2(s,n),gs(s)+z];e1,e2,e3=np.r_[EX,0],np.r_[EN,0],np.array([0,0,1.]);nr=e2*np.where(top,.35,1.)[:,None]+e1*r.normal(0,.42,(N,1))+e3*(np.where(top,1.,.45)[:,None]+r.normal(0,.28,(N,1)));nr/=np.linalg.norm(nr,axis=1,keepdims=True);a=r.normal(0,.6,N)[:,None];dn=-e3*np.cos(a)+e1*np.sin(a);dn-=nr*(dn*nr).sum(1,keepdims=True);dn/=np.linalg.norm(dn,axis=1,keepdims=True);sd=np.cross(dn,nr);sz=r.gamma(9,.0074,N).clip(.03,.12)
    P=np.array([(0,-.42,0),(-.40,-.36,.04),(-.58,.08,.09),(-.20,.12,.02),(0,.66,-.06),(.20,.12,.02),(.58,.08,.09),(.40,-.36,.04)]);P=P[None]*sz[:,None,None]*(1+r.normal(0,.10,(N,8,1)));V=c[:,None]+P[...,:1]*sd[:,None]+P[...,1:2]*dn[:,None]+P[...,2:]*nr[:,None];T=np.array([(0,2,1),(0,3,2),(0,4,3),(0,5,4),(0,6,5),(0,7,6)]);F=(T[None]+np.arange(N)[:,None,None]*8).reshape(-1,3);pal=np.array([(.030,.062,.018),(.045,.085,.022),(.070,.110,.030),(.022,.045,.016),(.16,.055,.022),(.13,.10,.03)]);col=pal[r.choice(6,N,p=[.32,.26,.16,.16,.05,.05])]*r.uniform(.6,1.3,(N,1));g=NT('ivyw');c_=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];d=g('BsdfPrincipled',Base_Color=c_,Roughness=.42);t=g('BsdfTranslucent',Color=c_);m=g('MixShader');m.inputs[0].default_value=.30;g.put(m.inputs[1],d);g.put(m.inputs[2],t);mesh('ivyw',V.reshape(-1,3),F,g.done(m),col=np.repeat(col,6,0));print('ivy',N)
def dflt():
    import ascent as A,roof;return dict(caihua=lambda:A.m_caihua(2.5),deck=lambda:scan('k_deck','large_grey_tiles',2.3,sat=.35,val=.44,wet=.5,notile=True,extra=roof.aged),paper=lambda:bai_p('k_paper',(.30,.245,.165),.9),gilt=lambda:bai_p('k_gilt',(.24,.155,.050),.55),dgb=lambda:bai_p('k_dgb',(.040,.165,.52),.6),dgg=lambda:bai_p('k_dgg',(.045,.235,.255),.6))
MORE=dict(alu=lambda:bai_p('k_alu',(.27,.275,.28),.5),banner=lambda:bai_p('k_banner',(.115,.030,.040),.7),globe=lambda:opal(),lampst=lambda:scan('k_lampst','grey_plaster_02',1.1,sat=.3,val=.80,wet=.5),mar=lambda:bai_p('k_mar',(.085,.022,.020),.55),whitep=lambda:bai_p('k_whitep',(.55,.55,.53),.5),lampw=lambda:bai_p('k_lampw',(.60,.56,.44),.4),cream_=lambda:bai_p('k_cream_',(.50,.47,.40),.7),ygrn=lambda:bai_p('k_ygrn',(.075,.105,.060),.5),gw_g=lambda:bai_p('k_gwg',(.21,.215,.21),.55),bed=lambda:scan('k_bed','large_grey_tiles',2.4,sat=.45,val=.66,notile=True,wet=.5))
# ------------------------------------------------------------------ outside
def paifang(K):
    """the stone and timber archway of the Third Month Street, straight across the trunk road"""
    q=np.random.default_rng(31);s0=-137.;c=-1.8;from basin import ground;hz=float(ground(*W2(np.array([s0]*3),np.array([c-5.,c,c+5.])).T).min())+.11;K.sg=1;K.org=hz;B=lambda m,a,b,n0,n1,z0,z1:K.box(m,s0+a,s0+b,c+n0,c+n1,z0,z1);N=(-9.6,-3.9,3.9,9.6)
    for i,n in enumerate(N): h=8.6 if i in(1,2) else 5.7;B('lime',-.36,.36,n-.36,n+.36,0,h);B('kerb',-.95,.95,n-.5,n+.5,0,1.15);B('kerb',-.75,.75,n-.42,n+.42,1.15,1.7);LANT.append((s0+.75,c+n,h*.62+hz-Z0()))
    for a,b,z in((-3.9,3.9,6.1),(-9.6,-3.9,4.2),(3.9,9.6,4.2)):
        B('caihua',-.18,.18,a,b,z,z+.55);B('lime',-.13,.13,a,b,z+.55,z+1.45);B('caihua',-.18,.18,a,b,z+1.45,z+1.85);B('redp',.19,.22,a+.4,b-.4,z-.72,z-.08)
        k=0
        for n in np.arange(a+.3,b,.55):
            for e in(-1,1): dougong(K,(s0+e*.18,c+n),(e,0),(0,1),z+1.85,2,.6,k);k+=1
    global C0;keep=C0;C0=s0;T0=len(K.tiles)
    for a,b,z,h in((-3.9,3.9,8.5,1.25),(-9.6,-3.9,6.6,1.0),(3.9,9.6,6.6,1.0)):
        m=(a+b)/2+c;hn=(b-a)/2+.75
        for e in(-1,1): f,L,x0,x1,d,o=side(K,(s0+e*1.55,m-hn,z),(s0+e*1.55,m+hn,z),(s0,m-hn+.7,z+h),(s0,m+hn-.7,z+h),.75,.35,bow=.10);eaves(K,f,L,o,q,0,0)
        v=np.linspace(-1,1,15);bar(K,'gband',np.c_[np.full(15,s0),m+v*(hn-.6),z+h+.30*np.abs(v)**3],.13,.42)
    C0=keep;[K.age.__setitem__(k,((int(q.integers(4,12))+.92)/53.7,float(q.uniform(.3,.7)))) for k in range(T0,len(K.tiles))]
    im=Image.new('RGB',(900,380),(24,44,92));d=ImageDraw.Draw(im);d.rectangle([10,10,889,369],outline=(196,150,60),width=14);ft=ImageFont.truetype(R+'fonts/YujiBoku-Regular.ttf',250);[d.text((170+280*k,190),ch,font=ft,fill=(222,178,74),anchor='mm') for k,ch in enumerate('街月三')];p=R+'geo/tex/sanyue.png';im.save(p);g=NT('sanyue');m=g.done(g('BsdfPrincipled',Base_Color=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0],Roughness=.45));z=hz-Z0()+6.75;s=s0+.32;quads('sanyue',[[(s,c-1.7,z),(s,c+1.7,z),(s+.12,c+1.7,z+1.25),(s+.12,c-1.7,z+1.25)]],m,uv=np.array([[(0,0),(1,0),(1,1),(0,1)]]));K.org=0.
def kiosk(K,s,n,ls,ln,q):
    """a timber booth with a tiled roof"""
    K.org=float(zone(np.array([s]),np.array([n]))[0])+(.36 if 4.7<abs(n)<13.5 and -66<s<-38 else 0.);B=K.box;B('brown',s-ls,s+ls,n-ln,n+ln,0,.95)
    for a in np.linspace(-ls,ls,5): [B('dark',s+a-.06,s+a+.06,n+e*ln-.06,n+e*ln+.06,0,2.5) for e in(-1,1)]
    for a in np.linspace(-ln,ln,3): [B('dark',s+e*ls-.06,s+e*ls+.06,n+a-.06,n+a+.06,0,2.5) for e in(-1,1)]
    B('brown',s-ls+.03,s+ls-.03,n-ln+.03,n+ln-.03,.95,2.2) if q.random()<.6 else B('black',s-ls+.25,s+ls-.25,n-ln+.25,n+ln-.25,.95,2.3);B('dark',s-ls-.05,s+ls+.05,n-ln-.05,n+ln+.05,2.35,2.5)
    for e in(-1,1): side(K,(s-ls-.6,n+e*(ln+.6),2.45),(s+ls+.6,n+e*(ln+.6),2.45),(s-ls-.6,n,3.45),(s+ls+.6,n,3.45),.12,.0,bow=.05)
    bar(K,'gband',np.array([(s-ls-.6,n,3.5),(s,n,3.44),(s+ls+.6,n,3.5)]),.10,.20);K.org=0.
def pits(K,T,q):
    """an old tree in a paved bed stands in a square of its own earth, edged with stone, swept into it what fell"""
    V,F,U=[],[],[];k=0
    for s,n,h in T:
        w=q.uniform(.80,1.05);g=np.linspace(-1,1,13);X,Y=np.meshgrid(g,g);r_=np.hypot(X,Y);x,y=s+X*w,n+Y*w;z=zone(x,y)+.372+.11*np.exp(-(r_/.42)**2)+.012*np.sin(9*X+s)*np.sin(8*Y+n);V.append(np.c_[W2(x.ravel(),y.ravel()),z.ravel()]);i=np.arange(169).reshape(13,13);F.append(np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)+k);U.append(np.c_[x.ravel(),y.ravel()]);k+=169;K.org=float(zone(np.array([s]),np.array([n]))[0])
        for e in(-1,1): K.box('kerb',s-w-.12,s+w+.12,n+e*(w+.06)-.06,n+e*(w+.06)+.06,.2,.405);K.box('kerb',s+e*(w+.06)-.06,s+e*(w+.06)+.06,n-w,n+w,.2,.405)
    F=np.concatenate(F);V=np.concatenate(V);F=F if np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])[2]>0 else F[:,::-1];mesh('pits',V,F,scan('pitsoil','rocky_terrain_02',1.7,sat=.75,val=.42,tint=(1.,.90,.76),notile=True),uv=np.concatenate(U)[F],smooth=True);K.org=0.
def rowpits(T):
    """the trees along the avenue stand in squares left open in the paving: trodden earth, a stone edge a finger proud of the slabs, no two quite square"""
    q=np.random.default_rng(37);V,F,U,k=[],[],[],0;EV,EF,EU,ek=[],[],[],0
    for t in T:
        s,n=t[0],t[1]
        if not 14.5<s<195.: continue
        w,l=q.uniform(.46,.56),q.uniform(.50,.68);g=np.linspace(-1,1,9);X,Y=np.meshgrid(g,g);x,y=s+X*l,n+Y*w;r_=np.hypot(X*l,Y*w);z=profile(x,y)+.0030+.045*np.exp(-(r_/.24)**2)+.004*np.sin(7*X+s)*np.sin(6*Y+n);V.append(np.c_[W2(x.ravel(),y.ravel()),z.ravel()]);i=np.arange(81).reshape(9,9);F.append(np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)+k);U.append(np.c_[x.ravel(),y.ravel()]);k+=81
        for a0,a1,b0,b1 in((s-l-.10,s+l+.10,n-w-.10,n-w),(s-l-.10,s+l+.10,n+w,n+w+.10),(s-l-.10,s-l,n-w,n+w),(s+l,s+l+.10,n-w,n+w)):
            if q.random()<.10: continue                                                      # one of the four is missing now and then
            j=q.normal(0,.006,2);A=np.array([(a0+j[0],b0+j[1]),(a1+j[0],b0+j[1]),(a1+j[0],b1+j[1]),(a0+j[0],b1+j[1])]);h=q.uniform(.010,.026);zb=profile(A[:,0],A[:,1]);p=W2(A[:,0],A[:,1]);b=np.c_[p,zb-.03];tp=np.c_[p,zb+h];EV+=[b,tp];f=np.array([(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])+ek;EF.append(f);ek+=8;uv=np.r_[A,A+.03];EU.append(uv[f-ek+8])
    F=np.concatenate(F);V=np.concatenate(V);F=F if np.cross(V[F[0,1]]-V[F[0,0]],V[F[0,2]]-V[F[0,0]])[2]>0 else F[:,::-1];mesh('rowpits',V,F,scan('rowsoil','rocky_terrain_02',1.7,sat=.7,val=.36,tint=(1.,.90,.76),notile=True),uv=np.concatenate(U)[F],smooth=True);mesh('rowedge',np.concatenate(EV),np.concatenate(EF),bpy.data.materials.get('k_kerb') or scan('rowkerb','large_grey_tiles',2.3,sat=.4,val=.8,notile=True),uv=np.concatenate(EU))
def slope(name,s0,s1,ref,prof,mat,joint=0.):
    """a long stone or slab that follows the fall of the ground instead of going down in steps: prof = (n, height) across, ref = where the ground is read"""
    s=np.arange(s0,s1+.01,.5);d=np.zeros(len(s))
    if joint: j=np.arange(s0+joint,s1-.1,joint);s=np.r_[s,j-.009,j,j+.009];d=np.r_[d,0*j,0*j+.016,0*j];o=np.argsort(s,kind='stable');s,d=s[o],d[o]
    z=zone(s,0*s+ref);P=np.array(prof,float);S,N=np.meshgrid(s,P[:,0],indexing='ij');H=z[:,None]+P[None,:,1]-d[:,None];V=np.c_[W2(S.ravel(),N.ravel()),H.ravel()];i=np.arange(S.size).reshape(S.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);k=np.argmin(np.ptp(V[F][...,2],axis=1));F=F if np.cross(V[F[k,1]]-V[F[k,0]],V[F[k,2]]-V[F[k,0]])[2]>0 else F[:,::-1];a=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];A=np.repeat(a[None],len(s),0);mesh(name,V,F,mat,uv=np.stack([S.ravel(),A.ravel()],1)[F])
def square(K):
    """the paved square outside: old elms and evergreens with limed trunks, booths, parked cars, lamps"""
    from basin import plant;import fleet;q=np.random.default_rng(63)
    for s,n,a,b in((-63.,8.2,1.9,1.3),(-62.5,-8.6,2.4,1.4),(-46.5,11.2,1.5,1.1),(-44.,-11.4,1.7,1.2)): kiosk(K,s,n,a,b,q)
    T=[(-41.,6.4,11.5),(-49.5,7.0,12.6),(-57.,6.6,10.8),(-42.5,-6.7,12.2),(-51.,-7.2,13.5),(-59.5,-6.4,11.),(-45.,12.4,9.5),(-54.,12.,10.5),(-47.,-12.2,10.),(-56.,-12.3,11.6)];T=np.array(T);p=W2(T[:,0],T[:,1]);z=zone(T[:,0],T[:,1])+.36
    plant(p[:,0],p[:,1],T[:,2],dict(near0=.5,near1=.5),5,'sq',z=z,tilt=.03);pits(K,T,q)
    m=[];
    for sd in(-1,1):
        for s in np.arange(-70.,-36.,7.4): m.append((s+q.normal(0,.6),sd*(23.8+q.normal(0,.3)),q.uniform(5.5,9.5)))
        for s in np.arange(-74.,-8.,8.2): m.append((s+q.normal(0,.8),sd*(43.6+q.normal(0,.5)),q.uniform(5.,9.)))
    m=np.array(m);p=W2(m[:,0],m[:,1]);plant(p[:,0],p[:,1],m[:,2],dict(ever0=.25,ever1=.25,ever3=.2,gold0=.2,euc0=.1),6,'sqb',z=zone(m[:,0],m[:,1]),tilt=.04)
    last=[]
    for sd in(-1,1):
        for row,yaw in((17.4,0.),(29.6,0.)):
            for s in np.arange(-69.,-37.,2.75):
                if q.random()<.34: continue
                o,_,L=fleet.draw(q,last)
                if L>5.4: continue
                last=(last+[o.name.split('_')[1]])[-4:];o=o.copy();o.name='lotcar';bpy.context.scene.collection.objects.link(o);o.animation_data_clear();o.rotation_mode='XYZ';n=sd*(row+q.normal(0,.12));sc=s+q.normal(0,.08);o.location=(*W2(sc,n),float(zone(np.array([sc]),np.array([n]))[0]));o.rotation_euler=(0,0,AX+math.pi/2+(math.pi if q.random()<.5 else 0)+q.normal(0,.025))
    P=[];g=NT('bayline');ho=g('MixShader',i0=g.ramp(g.noise(g('NewGeometry').outputs['Position'],3.,6,.74),.40,.52),i1=g('BsdfTransparent'),i2=g('BsdfPrincipled',Base_Color=(.46,.455,.43,1),Roughness=.85));mt=g.done(ho)
    for sd in(-1,1):
        for row in(17.4,29.6):
            for s in np.arange(-70.4,-36.,2.75): a=np.array([(s,row-2.5),(s+.10,row-2.5),(s+.10,row+2.5),(s,row+2.5)]);a[:,1]*=sd;P.append([(*W2(*t),float(zone(np.array([t[0]]),np.array([t[1]]))[0])+.012) for t in (a if sd>0 else a[::-1])])
    P=np.array(P);mesh('baylines',P.reshape(-1,3),np.arange(len(P)*4).reshape(-1,4),mt)
def lanterns():
    """big silk lanterns under every eave"""
    import street;q=np.array(LANT);r=np.random.default_rng(3);instances(street.lantern(),np.c_[W2(q[:,0],q[:,1]),q[:,2]+Z0()-.55*1.5],r.random(len(q))*6.28,r.uniform(1.65,1.85,len(q)),'glanterns',.05,r)
def flush_more(K,T0):
    """what was added after the kit had been emptied into the scene"""
    if K.B: K.flush2();K.B={}
    K.wares and wares(K)
    q=K.tiles[T0:]
    if q: P,X,Y=[np.concatenate(t) for t in zip(*q)];r=np.random.default_rng(78);tile_instances(P,X,Y,name='tiles2',uv=np.concatenate([K.weather(T0+i,t,r) for i,t in enumerate(q)]))
BANN=[]
def banners():
    """the cloths on the lamp posts: four prints, each hanging in folds of its own"""
    if not BANN: return
    from fontTools.ttLib import TTFont;GL_=set(TTFont(R+'fonts/YujiBoku-Regular.ttf').getBestCmap())
    r=np.random.default_rng(61);W_,H_=300,780;A=Image.new('RGB',(4*W_,H_));f1=lambda k:ImageFont.truetype(R+'fonts/YujiBoku-Regular.ttf',k);f2=lambda k:ImageFont.truetype(R+'fonts/LXGWWenKaiTC-Bold.ttf',k)
    for i,(bg,fg,t,sub) in enumerate((((112,28,38),(232,208,160),'大理古城','DALI OLD TOWN'),((112,28,38),(232,208,160),'風花雪月','下关风 上关花'),((24,66,104),(236,238,232),'蒼山洱海','苍山雪 洱海月'),((112,28,38),(232,208,160),'玉洱銀杏','2026 银杏季'))):
        im=Image.new('RGB',(W_,H_),bg);d=ImageDraw.Draw(im);d.rectangle([14,14,W_-15,H_-15],outline=fg,width=3);y=np.arange(0,W_-60,3)
        d.ellipse([95,42,205,152],outline=fg,width=4);[d.line([(105+12*q,128-abs(4-q)*9),(111+12*q,140)],fill=fg,width=4) for q in range(8)];d.arc([112,60,190,140],200,340,fill=fg,width=5)
        brush=all(ord(c) in GL_ for c in t)                                                  # a cloth is written in one hand: no brush glyph for one of its characters, then none for any
        for k,c in enumerate(t):
            ft=f1(118) if brush else f2(110)
            d.text((W_/2,232+122*k),c,font=ft,fill=fg,anchor='mm')
        d.text((W_/2,698),sub,font=f2(30),fill=fg,anchor='mm');d.line([(40,668),(W_-40,668)],fill=fg,width=2);d.line([(40,728),(W_-40,728)],fill=fg,width=2);A.paste(im,(i*W_,0))
    p=R+'geo/tex/banners.png';A.save(p);g=NT('banners');P_=g('NewGeometry').outputs['Position'];c=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0];c=g.mix(1.,c,g.mix(g.ramp(g.noise(P_,2.3,5,.6),.35,.68),(1.05,1.05,1.05),(.72,.72,.74)),'MULTIPLY');a=g('BsdfPrincipled',Base_Color=c,Roughness=.8);b=g('BsdfTranslucent',Color=c);m=g('MixShader');m.inputs[0].default_value=.28;g.put(m.inputs[1],a);g.put(m.inputs[2],b);m=g.done(m);V,F,U=[],[],[];nv=0;nu,nz=7,12
    for k,(s0,n0,n1,z0,z1,o) in enumerate(BANN):
        i=k//2%4;u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nz));ph=r.uniform(0,6.28,3);w=(1-v)*(.035*np.sin(u*5+ph[0]+v*2)+.05*np.sin(v*3.4+ph[1])+.02*np.sin(u*11+v*7+ph[2]));sw=(1-v)*r.normal(0,.05);n=n0+(n1-n0)*u+sw*.3;V.append(np.stack([*np.moveaxis(W2(s0+w,n),-1,0),o+z0+(z1-z0)*v+.01*np.sin(u*6+ph[0])*(1-v)],-1).reshape(-1,3));q=np.arange(nu*nz).reshape(nz,nu);f=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],-1).reshape(-1,4);u_=(u if (n1-n0)>0 else 1-u);uv=np.stack([(i+u_)/4,v],-1).reshape(-1,2);F.append(f+nv);U.append(uv[f]);nv+=nu*nz
    mesh('banners',np.concatenate(V),np.concatenate(F),m,uv=np.concatenate(U),smooth=True);BANN.clear()
def lathe(K,m,s,n,prof,k=28):
    """a turned piece: prof = (height, radius) from the bottom up"""
    for (z0,r0),(z1,r1) in zip(prof[:-1],prof[1:]): cyl(K,m,s,n,z0,z1,r0,r1,k)
def street_lamps(K,S):
    """the lamps of Yu'er Road: a carved stone-grey post with a globe on top, two scrolled arms with silk-white lanterns, two maroon banners"""
    globe=[(4.80+.21*(1-math.cos(t)),max(.205*math.sin(t),.004)) for t in np.linspace(.42,math.pi,12)];silk=[(0,.055),(.012,.088),(.05,.112),(.11,.128),(.18,.134),(.25,.128),(.31,.112),(.35,.088),(.362,.05)]
    for s,n in S:
        K.org=float(gs(s))+.155;K.sg=1;d=-np.sign(n);L=lambda m,P,k=28:lathe(K,m,s,n,P,k)
        L('lampst',[(0,.17),(.10,.17),(.13,.155),(.50,.145),(.53,.175),(.57,.185),(.61,.170),(.64,.12),(.72,.092),(4.60,.072),(4.66,.095),(4.72,.105),(4.80,.10),(4.83,.07)]);[L('lampst',[(z-.02,.076),(z,.10),(z+.04,.112),(z+.08,.10),(z+.10,.076)]) for z in(1.6,2.6,3.6,4.35)];L('globe',globe)
        for e,l in((d,1.55),(-d,.85)):
            t=np.linspace(0,1,25);bar(K,'lampst',np.c_[np.full(25,s),n+e*l*t,4.15+.10*np.sin(t*7.)],.050,.095);bar(K,'lampst',np.c_[np.full(25,s),n+e*l*t*.8,3.9+.28*t+.06*np.sin(t*9.)],.034,.060)
            y=n+e*l;cyl(K,'lampst',s,y,3.97,4.16,.016,.016,6);lathe(K,'lampst',s,y,[(3.925,.105),(3.94,.095),(3.965,.045),(3.985,.012)],24);lathe(K,'globe',s,y,[(3.565+a,b) for a,b in silk],24);lathe(K,'lampst',s,y,[(3.52,.03),(3.535,.055),(3.565,.060)],24)
        k_=int(abs(s)*7)%5
        for e in(() if k_==3 else (1,) if k_==1 else (1,-1)): K.box('lampst',s+.02,s+.05,n+e*.08,n+e*.62,3.42,3.45);BANN.append((s+.035,n+e*.11,n+e*.60,2.12,3.42,K.org))                  # the wind has taken some of them
    K.org=0.;banners()
CARS_=False                                                                                     # cars on the avenue itself
def scanned(u,l,most,px=1024,cut=None,name=None):
    """a thing somebody photographed all round and shared: brought to size, thinned, its picture kept no larger than it will be seen"""
    import fleet,tempfile;from basin import oglb
    o=oglb(u,l=l,name=name or 'wr_'+u);import bmesh;b=bmesh.new();b.from_mesh(o.data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=l*6e-5);b.to_mesh(o.data);b.free()      # seams sewn up first, or thinning tears the skin into splinters
    fleet.lighten(o,most);q=o.data.attributes.get('custom_normal')
    if q: o.data.attributes.remove(q)
    o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));o.data.set_sharp_from_angle(angle=.75)
    for m in o.data.materials:
        if m is None or not m.use_nodes: continue
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE' and n.image and max(n.image.size)>px: im=n.image;k=px/max(im.size);im.scale(max(1,int(im.size[0]*k)),max(1,int(im.size[1]*k)))
            if n.type=='BSDF_PRINCIPLED' and not n.inputs['Roughness'].links: n.inputs['Roughness'].default_value=max(n.inputs['Roughness'].default_value,.45)
    return o
def wares(K):
    """what the shops put out: fruit in boxes, potatoes, baskets, cabbages; shelves and crates at the back of the room"""
    T,Bk=K.wares,K.backs
    if not T: return
    K.wares=[];K.backs=[];r=np.random.default_rng(97);A=lambda sg:math.atan2(EN[1],EN[0])+(-math.pi/2 if sg>0 else math.pi/2)
    S={k:scanned(*q) for k,q in dict(fruit=('315ef0b6',1.05,26000),pot=('d02bc82a',.56,9000),pear=('f4c3ab39',.50,6000),mix=('cf9d11b2',1.25,34000),veg=('51f604eb',.46,12000),pearb=('df99c4f1',.40,9000),bask=('fa8b4476',.42,9000),cab=('a2ce58a7',.24,3000),pump=('7732bb8b',.26,3000)).items()};n_=0
    def put(k,s,n,z,sg,org,yaw=0.,sc=1.):
        nonlocal n_
        o=S[k].copy();o.name='ware';bpy.context.scene.collection.objects.link(o);o.rotation_mode='XYZ';o.location=(*W2(s,n*sg),z+org);o.rotation_euler=(0,0,A(sg)+yaw);o.scale=(sc,)*3;n_+=1
    for i,(x,w,n0,z,sg,org) in enumerate(T):
        kd=(int(r.permutation(5)[0]) if i%5 or i==0 else 4) if i==0 else (kd+int(r.integers(1,5)))%5;c=x+w/2;j=lambda a=.05:r.normal(0,a)
        if kd==0: put('fruit',c,n0+.36,z,sg,org,j(),min(1.15,w/1.05))
        elif kd==1:
            q=x+.30
            while q<x+w-.22: put(str(r.choice(['pot','pear','pear','pot','bask'])),q,n0+.33+j(.03),z,sg,org,j(.12)+math.pi*int(r.integers(0,2)),r.uniform(.88,1.04));q+=r.uniform(.56,.64)
        elif kd==2: put('mix',c,n0+.36,z,sg,org,j(),min(1.,w/1.25))
        elif kd==3:
            q=x+.25
            while q<x+w-.15: put(str(r.choice(['veg','pearb','bask','veg'])),q,n0+.36+j(.05),z,sg,org,r.random()*6.28,r.uniform(.85,1.1));q+=r.uniform(.42,.55)
        else:
            for _ in range(int(w*13)): k=str(r.choice(['cab','cab','pump']));put(k,r.uniform(x+.12,x+w-.12),r.uniform(n0+.12,n0+.60),z-.01,sg,org,r.random()*6.28,r.uniform(.75,1.15))
        if r.random()<.45: put(str(r.choice(['pot','pear'])),x+r.uniform(.2,w-.2),n0-.30,z-.72,sg,org,j(.2),r.uniform(.95,1.1))      # and one more on the ground before the table
    if Bk:
        b=scanned('26f01d69',3.0,24000,1024);v=np.empty(len(b.data.vertices)*3,'f4');b.data.vertices.foreach_get('co',v);d=float(v.reshape(-1,3)[:,1].max())
        for a_,b_,n1,z,sg,org in Bk: o=b.copy();o.name='ware';bpy.context.scene.collection.objects.link(o);k=(b_-a_-.12)/3.0;o.rotation_mode='XYZ';o.scale=(k*(1 if r.random()<.5 else -1),k,min(k,1.05));o.location=(*W2((a_+b_)/2,(n1-d*k)*sg),z+org);o.rotation_euler=(0,0,A(sg));n_+=1
        bpy.data.objects.remove(b)
    [bpy.data.objects.remove(o) for o in S.values()];print('wares',n_,'tables',len(T),'rooms',len(Bk))
def cover(o,col,seed):
    """a rain cover pulled over a parked machine: highest over bars and seat, hanging in folds to the hubs"""
    r=np.random.default_rng(seed);v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);x0,x1=v[:,0].min()-.05,v[:,0].max()+.05;nx,ny=56,40;xs=np.linspace(x0,x1,nx);i=np.clip(((v[:,0]-x0)/(x1-x0)*(nx-1)).round().astype(int),0,nx-1);H=np.zeros(nx);np.maximum.at(H,i,v[:,2]);H=np.maximum(np.convolve(np.pad(H,4,'edge'),np.hanning(11)[1:-1]/np.hanning(11).sum(),'valid')[:nx],.45);W=np.zeros(nx);np.maximum.at(W,i,np.abs(v[:,1])*(v[:,2]>.35));W=np.convolve(np.pad(W,4,'edge'),np.hanning(11)[1:-1]/np.hanning(11).sum(),'valid')[:nx].clip(.10,.40)
    t=np.linspace(-1,1,ny);X,T=np.meshgrid(xs,t);a=np.abs(T);hh=H[None,:]+.02;ww=W[None,:]+.05;top=a<.45;ph=r.random(3)*6.28;f=.022*np.sin(X*17+ph[0]+2*np.sin(X*5))+.014*np.sin(X*31+ph[1]);u=(a-.45)/.55
    Y=np.where(top,a/.45*ww*.62,ww*(.62+.42*np.sqrt(np.clip(u,0,1)))+f*np.clip(u,0,1)*1.6)*np.sign(T);Z=np.where(top,hh-.05*(a/.45)**2+.012*np.sin(X*9+T*4+ph[2]),hh-.05-(hh-.05-(.20+.05*np.sin(X*6+ph[1])))*np.clip(u,0,1)**1.15);e=np.minimum((X-x0),(x1-X));Z=np.where(e<.03,np.minimum(Z,.32),Z)
    P=np.stack([X,Y,Z],-1).reshape(-1,3);k=np.arange(nx*ny).reshape(ny,nx);F=np.stack([k[:-1,:-1],k[:-1,1:],k[1:,1:],k[1:,:-1]],-1).reshape(-1,4)
    nm='raincover%d'%seed;g=NT(nm);Q=g('TexCoord').outputs['Object'];c=g.mix(g.noise(Q,4.,5,.7),tuple(q*.72 for q in col),tuple(min(.8,q*1.2) for q in col));m=g.done(g('BsdfPrincipled',Base_Color=c,Roughness=.42,Normal=g.bump(g.noise(g.scale(Q,(9.,5.,3.)),1.,5,.62),.022,1.)));return mesh('sccover%d'%seed,P,F,m,smooth=True)
def forecourt():
    """what is left standing about in front of the gate on a winter morning: rows of electric scooters, a few cars half on the paving, one car coming round the bastion"""
    import fleet;from basin import oglb;r=np.random.default_rng(515);M_=[scanned(u,l_,60000 if u=='078f002e' else 36000,name='fco'+u) for u,l_ in(('518a7d',1.86),('2205f4',1.72),('5e3ba095',1.74),('91b031e0',1.72),('a1b186f0',1.70),('b6c212a1',1.72))]
    M_=[M_[0],M_[2],M_[4],M_[5]]+[cover(M_[a_],c_,i_) for i_,(a_,c_) in enumerate(((2,(.17,.18,.185)),(1,(.028,.042,.085)),(2,(.10,.028,.030))))]+[tinted(M_[i_],*q) for i_,q in((0,(.5,.12,.40)),(0,(.62,.75,.6)),(0,(.5,.10,1.1)),(0,(.12,.8,.55)),(1,(.5,.12,1.2)),(1,(.95,.8,.55)),(1,(.5,.35,.85)),(1,(.60,.7,.45)),(1,(.95,.35,1.1)),(2,(.60,.9,.7)),(2,(.5,.6,1.9)),(2,(.5,.3,.45)),(3,(.47,.42,.42)),(3,(.5,.10,1.15)),(3,(.98,.75,.55)),(4,(.5,.15,.65)))]+[q for q in(M_[1],M_[3]) if bpy.data.objects.remove(q)];k=0;pk=[]
    for s0,ds,n0,dn,m,yw in((15.6,-.74,-6.9,0.,5,-math.pi/2),(3.6,-.78,-9.6,-.12,7,-math.pi/2),(6.4,-.80,8.3,.16,8,math.pi/2),(33.5,-.76,6.9,0.,5,math.pi/2),(29.,-.78,-7.0,0.,4,-math.pi/2),(-1.8,-.80,12.2,.42,5,math.pi*.75),(40.,-1.05,7.15,.03,3,math.pi/2),(85.,-1.1,-7.1,0.,2,-math.pi/2),(129.,-1.1,7.1,0.,2,math.pi/2),(160.,-1.,-7.2,0.,2,-math.pi/2)):
        for i in range(m):
            if r.random()<.18: continue
            pk=pk or list(r.permutation(len(M_)));o=M_[int(pk.pop())].copy();bpy.context.scene.collection.objects.link(o);s_,n_=s0+ds*i*1.08+r.normal(0,.09),n0+dn*i+r.normal(0,.16);z=float(gs(s_))+(.155 if s_>14 else .075);o.location=(*W2(s_,n_),z);o.rotation_mode='XYZ';o.rotation_euler=(.07 if 'cover' not in o.name else 0.,0,AX+yw+r.normal(0,.17)+(math.pi if r.random()<.22 else 0));k+=1
    [bpy.data.objects.remove(o) for o in M_];V_={v[0].name:v[0] for v in fleet.variants()}
    def put(nm,s_,n_,yaw):
        o=V_[nm].copy();o.name='fcar';bpy.context.scene.collection.objects.link(o);o.animation_data_clear();o.rotation_mode='XYZ';o.location=(*W2(s_,n_),float(zone(np.array([s_]),np.array([n_]))[0])+.01);o.rotation_euler=(0,0,AX+yaw)
    for nm,s_,n_,yaw in(('veh_tucson_white',-1.6,-16.8,2.05),('veh_mazda_silver',-6.2,-22.4,1.80),('veh_eclass_black',-8.4,20.6,-1.35),('veh_van_silver',-7.,26.6,1.72),('veh_logan_silver',9.8,14.6,.1),('veh_model3_white',10.1,17.4,3.2)):
        if nm in V_: put(nm,s_,n_,yaw)
    for nm,s_,n_,b in(('veh_eclass_black',103.,3.65,1),('veh_mazda_grey',57.4,3.7,1)) if CARS_ else ():
        if nm in V_: put(nm,s_,n_,math.pi*b+r.normal(0,.025));shed_on(V_[nm],s_,n_,math.pi*b,r)
    CARS_ and movers(V_,r);plates();roadware();stalls();print('forecourt: scooters',k)
def hedges():
    """clipped shrubs and a little rough grass in the two beds between the bastion and the stubs of the wall, and along the lanes"""
    from basin import plant;r=np.random.default_rng(29);n=150;sd=np.where(r.random(n)<.5,1,-1);s=r.uniform(-18.0,-13.2,n);m=sd*r.uniform(19.6,31.5,n);k=(np.sin(m*1.1+s)+r.normal(0,.5,n)>-.5);s,m=s[k],m[k];p=W2(s,m);plant(p[:,0],p[:,1],r.uniform(.8,2.1,len(s)),dict(ever0=.45,ever1=.35,ever3=.20),15,'hdg',z=zone(s,m)-.15,tilt=.05)
    s=np.r_[r.uniform(-60,-36,26),r.uniform(-70,-36,20)];m=np.r_[r.uniform(43,47,26),-r.uniform(44.5,49,20)];p=W2(s,m);plant(p[:,0],p[:,1],r.uniform(1.2,3.,len(s)),dict(ever0=.5,ever1=.3,ever3=.20),16,'hdh',z=zone(s,m)-.15,tilt=.05)
def tinted(o,h,sa,v):
    """the same machine in other paint"""
    n=o.copy();bpy.context.scene.collection.objects.link(n)
    for sl in n.material_slots:
        m=sl.material
        if m is None or not m.use_nodes: continue
        m=m.copy();sl.link='OBJECT';sl.material=m;t=m.node_tree
        for b in [b for b in t.nodes if b.type=='BSDF_PRINCIPLED']:
            c=b.inputs['Base Color'];x=t.nodes.new('ShaderNodeHueSaturation');x.inputs['Hue'].default_value=h;x.inputs['Saturation'].default_value=sa;x.inputs['Value'].default_value=v
            if c.is_linked: src=c.links[0].from_socket;t.links.new(src,x.inputs['Color'])
            else: x.inputs['Color'].default_value=c.default_value
            t.links.new(x.outputs[0],c)
    return n
def shed_on(o,s_,n_,yaw,r):
    """what a tree lets fall on a car in half a day: most of it caught at the foot of the windscreen and along the gutters"""
    import assets;v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);o.data.calc_loop_triangles();T=np.empty(len(o.data.loop_triangles)*3,'i4');o.data.loop_triangles.foreach_get('vertices',T);q=v[T.reshape(-1,3)];N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(N,axis=1);N=N/(a[:,None]+1e-12);N*=np.sign(N[:,2:]+1e-9);c=q.mean(1);top=c[:,2]>.62*v[:,2].max()-.08
    # only skin the sky sees: the highest surface in its own small square
    g=np.floor(c[:,:2]/.06).astype(int);key=g[:,0]*1000+g[:,1];o_=np.argsort(-c[:,2]);_,f=np.unique(key[o_],return_index=True);hi=dict(zip(key[o_][f],c[o_][f][:,2]));sky=c[:,2]>np.array([hi[k] for k in key])-.03
    x=c[:,0]/np.ptp(v[:,0]);w=a*np.clip(N[:,2]-.35,0,1)*top*sky*(.35+2.4*np.exp(-((x-.20)/.035)**2)+1.6*np.exp(-((x+.36)/.05)**2)+.5*(np.sin(c[:,0]*2.1+s_)+np.sin(c[:,1]*3.3)>.4))
    if w.sum()<=0: return
    n=int(r.uniform(35,110));i=r.choice(len(w),n,p=w/w.sum());b=r.dirichlet((1,1,1),n);P=(q[i]*b[...,None]).sum(1);Z=N[i]+r.normal(0,.12,(n,3));Z/=np.linalg.norm(Z,axis=1,keepdims=True);c_,s2=math.cos(AX+yaw),math.sin(AX+yaw);R_=np.array([[c_,s2,0],[-s2,c_,0],[0,0,1.]]);P=P@R_+np.r_[W2(s_,n_),float(zone(np.array([s_]),np.array([n_]))[0])+.016];Z=Z@R_;th=r.random(n)*6.28;Y=np.c_[np.cos(th),np.sin(th),0*th];Y-=Z*(Y*Z).sum(1,keepdims=True);Y/=np.linalg.norm(Y,axis=1,keepdims=True);X=np.cross(Y,Z)
    V,F,UV,C=assets.fan(P,X,Y,Z,r.normal(.044,.012,n).clip(.02,.066),assets.palette(n,r,.05,.3)*r.uniform(.6,1.1,(n,1)),r,seg=2);mesh('litter_c',V,F,bpy.data.materials.get('ginkgo_leaf') or assets.m_leaf(),uv=UV,col=C)
def movers(V_,r):
    """what drives on the avenue while the bird comes down it: (name, metres from the gate at t=0, metres per second (east is plus), lane)"""
    for nm,s0,v,m in(('veh_tucson_blue',118.,5.4,-1.5),('veh_q7_black',84.,-4.6,1.5)):
        if nm not in V_: continue
        o=V_[nm].copy();o.name='yecar_m';bpy.context.scene.collection.objects.link(o);o.animation_data_clear();o.rotation_mode='XYZ';dr=1 if v>0 else -1
        for f in range(-330,240,6):
            t=f/24;s_=s0+v*t;s_=56.+3.*math.log1p(math.exp((s_-56.)/3.)) if v<0 else s_;z=float(gs(s_))+.05;gr=(float(gs(s_+1.3))-float(gs(s_-1.3)))/2.6;o.location=(*W2(s_,m+.10*math.sin(s_*.09)),z);o.rotation_euler=(0,-math.atan(gr)*dr,AX+(0 if v>0 else math.pi));o.keyframe_insert('location',frame=f);o.keyframe_insert('rotation_euler',frame=f)
def plates():
    """blue number plates, front and back, on every car that comes near"""
    r=np.random.default_rng(17);n=60;A=Image.new('RGB',(480,140*n));ft=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',150);dg='0123456789';le='ABCDEFGHJKLMNPQRSTUVWXYZ'
    def ch(c,w,h,fg):                                                                       # each character fills a tall narrow box of its own, as stamped plates have it
        im=Image.new('L',(260,260));ImageDraw.Draw(im).text((130,130),c,font=ft,fill=255,anchor='mm',stroke_width=5);q=im.getbbox();im=im.crop(q);w=int(w*.46) if c=='1' else w;return im.resize((w,h),Image.LANCZOS)
    for i in range(n):
        ev=i>=48;y=np.linspace(0,1,140)[:,None,None];im=Image.fromarray(((np.array([226,240,232])*(1-y)+np.array([92,190,128])*y) if ev else np.array([16,52,140])+0*y).astype('u1').repeat(480,1).reshape(140,480,3) if ev else np.full((140,480,3),(16,52,140),'u1'));d=ImageDraw.Draw(im);fg=(18,20,20) if ev else (236,239,242);d.rounded_rectangle([5,5,474,134],12,outline=fg,width=4)
        t=('D'+''.join(r.choice(list(dg),5)) if ev else ''.join(r.choice(list(dg),5)) if i%3==0 else r.choice(list(le))+''.join(r.choice(list(dg),4)) if i%3==1 else ''.join(r.choice(list(dg),2))+r.choice(list(le))+''.join(r.choice(list(dg),2)));N=len(t);w=46 if N==5 else 42;gap=(480-28-2*w-34-N*w)/(N+1.);x=16.
        for c in '云L': q=ch(c,w,92,fg);im.paste(fg,(int(x+(w-q.width)/2),24),q);x+=w+gap*.9
        d.ellipse([x+4,64,x+16,76],fill=fg);x+=16+gap
        for c in t: q=ch(c,w,92,fg);im.paste(fg,(int(x+(w-q.width)/2),24),q);x+=w+gap
        A.paste(im,(0,140*i))
    p=R+'geo/tex/plates.png';A.save(p);g=NT('plates');m=g.done(g('BsdfPrincipled',Base_Color=g('TexImage',_set={'image':bpy.data.images.load(p)},Vector=g('TexCoord').outputs['UV']).outputs[0],Roughness=.4));C={};k=0;ke=0
    for o in list(bpy.data.objects):
        if o.type!='MESH' or o.location.z<-500 or (o.location.length<1. and not o.animation_data and o.parent is None) or o.name.split('.')[0] not in('fcar','yecar_m','lotcar') and not o.name.startswith('veh_'): continue
        if o.data.name not in C:
            Q=[];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);a_=v[np.abs(v[:,1])<.30]
            for e in(1,-1):
                X=(v[:,0]*e).max()
                for z in(.62,.50,.75,.40):
                    q=a_[np.abs(a_[:,2]-z)<.10]
                    if len(q)<3: continue
                    x=(q[:,0]*e).max()
                    if 'model3' in o.data.name: z,x=(.725,2.312) if e<0 else (.43,x+.01)
                    if X-x<.45: x*=e;Q.append([(x+e*.012,-.22*e,z-.07),(x+e*.012,.22*e,z-.07),(x+e*.008,.22*e,z+.07),(x+e*.008,-.22*e,z+.07)]);break
            C[o.data.name]=Q
        if not C[o.data.name]: continue
        ev='model3' in o.data.name;ke+=ev;i=48+ke%12 if ev else (k*7+3)%48;Q=np.array(C[o.data.name]);u=np.array([(0,1-(i+1)/n),(1,1-(i+1)/n),(1,1-i/n),(0,1-i/n)]);q=mesh('plate',Q.reshape(-1,3),np.arange(4*len(Q)).reshape(-1,4),m,uv=np.tile(u,(len(Q),1)).reshape(-1,4,2));q.parent=o;k+=1
    print('plates',k)
def roadware():
    """what every city road collects: patches where a pipe was dug up, iron covers, gratings along the kerb, a drip of oil where cars stand"""
    r=np.random.default_rng(29);z_=lambda s,n:profile(s,n)
    def grid(s0,s1,n0,n1,nu,nv,lift): u,v=np.meshgrid(np.linspace(s0,s1,nu),np.linspace(n0,n1,nv));P=np.stack([*np.moveaxis(W2(u,v),-1,0),z_(u,v)+lift],-1);i=np.arange(nu*nv).reshape(nv,nu);return P.reshape(-1,3),np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    g=NT('patch');P=g('NewGeometry').outputs['Position'];f=g.noise(P,95.,3,.75);f2=g.noise(P,38.,4,.75);m=g.noise(P,1.3,5,.6);ag=g.ramp(f,.30,.70);pc=g.mix(1.,g.mix(g.ramp(m,.3,.7),(.034,.034,.035),(.066,.064,.061)),g.mix(ag,(.50,.50,.51),(1.60,1.57,1.52)),'MULTIPLY');pc=g.mix(g.math('MULTIPLY',g.ramp(g.noise(P,4.2,5,.7),.54,.70),.45),pc,(.105,.092,.074));mp=g('BsdfPrincipled',Base_Color=pc,Roughness=.90,Normal=g.bump(g.math('ADD',g.math('MULTIPLY',f,.0022),g.math('MULTIPLY',f2,.0045)),1.));g.put(mp.inputs['Specular IOR Level'],g.math('MULTIPLY',ag,.12));mp=g.done(mp)
    g=NT('seal');ms=g('BsdfPrincipled',Base_Color=(.014,.014,.015),Roughness=.80);ms.inputs['Specular IOR Level'].default_value=.12;ms=g.done(ms)
    V,F,k=[],[],0;SV,SF,sk=[],[],0
    for s0,n0,l,w in((49.5,-3.9,9.5,.62),(82.,-3.6,1.1,7.4),(131.,2.2,8.,.6),(166.,.6,3.,1.3)):
        q=r.normal(0,.04,2);v,f=grid(s0+q[0],s0+l+q[0],n0+q[1],n0+w+q[1],max(2,int(l/.5)+1),max(2,int(w/.5)+1),.006);V.append(v);F.append(f+k);k+=len(v)
        for a in((s0-.012,s0+l+.012,n0-.012,n0+.012),(s0-.012,s0+l+.012,n0+w-.012,n0+w+.012),(s0-.012,s0+.012,n0,n0+w),(s0+l-.012,s0+l+.012,n0,n0+w)): a=[a[0]+q[0],a[1]+q[0],a[2]+q[1],a[3]+q[1]];v,f=grid(*a,max(2,int((a[1]-a[0])/.5)+1),max(2,int((a[3]-a[2])/.5)+1),.008);SV.append(v);SF.append(f+sk);sk+=len(v)
    for s0,n0,n1,am,sl in((34.1,-1.6,4.4,.14,-.3),(56.3,-4.4,4.4,.22,.9),(101.8,-4.4,3.1,.25,-1.1),(139.6,-2.7,4.4,.2,.7),(176.,-4.4,4.4,.2,.5)):
        m_=int(abs(n1-n0)/.09)+2;y=np.linspace(n0,n1,m_);x=s0+sl*(y-n0)/8.8+np.cumsum(r.normal(0,.022,m_))+am*np.sin(y*1.3+s0);w_=np.clip(r.gamma(2.,.0026,m_)*np.sin(np.linspace(.25,2.9,m_)),.0012,.011);P=np.stack([np.c_[W2(x-w_,y),z_(x-w_,y)+.0035],np.c_[W2(x+w_,y),z_(x+w_,y)+.0035]],1).reshape(-1,3);i=np.arange(2*m_).reshape(m_,2);SV.append(P);SF.append(np.stack([i[:-1,0],i[:-1,1],i[1:,1],i[1:,0]],-1)[:,::-1]+sk);sk+=2*m_
    mesh('patches',np.concatenate(V),np.concatenate(F),mp);mesh('seams',np.concatenate(SV),np.concatenate(SF),ms)
    # iron covers: a ring let into the asphalt, a lid with raised studs and two pick holes, soot and tyre rubber in the pattern, worn grey only on the studs; round it the square where the road was cut
    g=NT('iron');o=g('TexCoord').outputs['UV'];q=g('SeparateXYZ',Vector=o).outputs;M=g.math;P=g('NewGeometry').outputs['Position'];rr=M('SQRT',M('ADD',M('POWER',q[0],2.),M('POWER',q[1],2.)));an=M('ARCTAN2',q[1],q[0]);cell=lambda a,k:M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('MULTIPLY',a,k)),.5))
    st=M('MULTIPLY',g.ramp(M('MAXIMUM',cell(M('ADD',q[0],q[1]),15.),cell(M('SUBTRACT',q[0],q[1]),15.)),.36,.27),M('LESS_THAN',rr,.262));band=M('MULTIPLY',g.ramp(M('ABSOLUTE',M('SUBTRACT',rr,.285)),.013,.009),1.);slot=g.ramp(M('ABSOLUTE',M('SUBTRACT',rr,.312)),.0065,.0035);rim=g.ramp(M('ABSOLUTE',M('SUBTRACT',rr,.334)),.017,.013);hub=M('MULTIPLY',M('LESS_THAN',rr,.085),1.);st=M('MULTIPLY',st,M('SUBTRACT',1.,hub));h_=M('MAXIMUM',M('MAXIMUM',st,band),M('MAXIMUM',rim,M('MULTIPLY',hub,.8)))
    rs=g.noise(P,7.,5,.65);gr=g.noise(P,60.,4,.7);wr=M('MULTIPLY',M('MULTIPLY',h_,g.ramp(gr,.38,.62)),.55);c=g.mix(g.ramp(rs,.38,.66),(.022,.021,.020),(.050,.036,.027));c=g.mix(wr,c,(.088,.084,.080));c=g.mix(M('MULTIPLY',g.ramp(g.noise(P,11.,4,.6),.52,.66),M('SUBTRACT',1.,h_)),c,(.110,.090,.066));c=g.mix(slot,c,(.004,.004,.004))
    b_=g('BsdfPrincipled',Base_Color=c,Roughness=M('SUBTRACT',.86,M('MULTIPLY',wr,.42)),Metallic=0.,Normal=g.bump(M('SUBTRACT',M('ADD',M('MULTIPLY',h_,.007),M('MULTIPLY',gr,.0012)),M('MULTIPLY',slot,.012)),1.));g.put(b_.inputs['Specular IOR Level'],M('ADD',.05,M('MULTIPLY',wr,.45)));mi=g.done(b_)
    V,F,U,k=[],[],[],0;a=np.arange(48)*2*np.pi/48;CV,CF,ck=[],[],0;rc=np.random.default_rng(83)
    for s0,n0 in((18.,1.9),(29.3,-1.1),(44.6,2.3),(58.,-2.2),(74.2,.9),(90.5,-1.6),(107.,2.),(124.6,-.8),(143.,1.5),(161.,-2.1),(-5.,2.7),(7.,-3.6)):
        t_=rc.random()*6.28;R0=.35;s_=s0+np.r_[0,R0*np.cos(a)];n_=n0+np.r_[0,R0*np.sin(a)];sink=rc.uniform(-.002,.006);V.append(np.c_[W2(s_,n_),z_(s_,n_)+.0085-sink*.5]);F.append(np.stack([np.full(48,k),k+1+np.arange(48),k+1+(np.arange(48)+1)%48],1));uv=np.c_[np.r_[0,R0*np.cos(a+t_)],np.r_[0,R0*np.sin(a+t_)]];U.append(uv[F[-1]-k]);k+=49
        if s0<14 or s0 not in(44.6,107.): continue
        w_=rc.uniform(.50,.62);x0,x1,y0,y1=s0-w_+rc.normal(0,.05),s0+w_+rc.normal(0,.05),n0-w_+rc.normal(0,.05),n0+w_+rc.normal(0,.05);v,f=grid(x0,x1,y0,y1,4,4,.0050);CV.append(v);CF.append(f+ck);ck+=len(v)
    mesh('covers',np.concatenate(V),np.concatenate(F),mi,uv=np.concatenate(U));mesh('collars',np.concatenate(CV),np.concatenate(CF),mp)
    g=NT('oil');u=g('TexCoord').outputs['UV'];q=g('VectorMath',_set={'operation':'LENGTH'},i0=u).outputs['Value'];P=g('NewGeometry').outputs['Position'];al=g.math('MULTIPLY',g.ramp(g.math('ADD',q,g.math('MULTIPLY',g.noise(P,5.,5,.7),.9)),1.25,.55),.62);d=g('BsdfPrincipled',Base_Color=(.013,.013,.013),Roughness=.78);d.inputs['Specular IOR Level'].default_value=.10;x=g('MixShader');g.put(x.inputs[0],al);g.put(x.inputs[1],g('BsdfTransparent'));g.put(x.inputs[2],d);mo=g.done(x);V,F,U,k=[],[],[],0
    for _ in range(26): s0=r.uniform(20,190);n0=r.choice([-1,1])*r.uniform(2.6,3.9) if r.random()<.7 else r.uniform(-2,2);R0=r.uniform(.18,.6);v,f=grid(s0-R0*1.5,s0+R0*1.5,n0-R0,n0+R0,3,3,.0045);uv=np.stack(np.meshgrid(np.linspace(-1,1,3),np.linspace(-1,1,3)),-1).reshape(-1,2);V.append(v);F.append(f+k);U.append(uv[f]);k+=9
    mesh('oil',np.concatenate(V),np.concatenate(F),mo,uv=np.concatenate(U))
def profile(s,n):
    import street;s,n=np.broadcast_arrays(np.asarray(s,float),np.asarray(n,float));return np.asarray(street.profile_z(s.ravel(),n.ravel())).reshape(s.shape)
def fill():
    """bare earth and rough grass wherever paving, road and hillside do not quite meet: one sheet a hand below them all, stretched between their edges"""
    import ascent;from street import corridor;from basin import ground
    a=np.arange(-154,22.1,1.5);b=np.arange(-84,84.1,1.5);S,N=np.meshgrid(a,b);p=W2(S.ravel(),N.ravel());x,y=p[:,0],p[:,1];s,n=S.ravel(),N.ravel();g=ground(x,y);pav=(s>=-76.8)&(s<=14.05)&(np.abs(n)<=64);hw=ascent.HW(x,y,0.);o=bpy.data.objects.get('wg_sanyue')
    def mouth(o):
        """ease the side road up to the edge of the trunk road"""
        v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);q=v[:,:2]@np.stack([EX,EN],1);k=(q[:,0]>-126)&(q[:,0]<-104)&(np.abs(q[:,1])<17)
        if not k.any(): return
        e=ascent._hb(q[k,1])-9.2;w=np.clip(1-(e-q[k,0])/9.,0,1);w=w*w*(3-2*w);v[k,2]=v[k,2]*(1-w)+(np.array([float(ascent.HZ[0](a_,b_)) for a_,b_ in zip(e,q[k,1])])-.03)*w;o.data.vertices.foreach_set('co',v.ravel());o.data.update()
    [mouth(bpy.data.objects[q]) for q in('wg_sanyue','roads') if q in bpy.data.objects]
    push=corridor(x,y,-77.,13.,64.5)|ascent.HW(x,y,3.4)|corridor(x,y,-190.,-104.,46.);sy=corridor(x,y,-153.,-102.,14.5)&~pav;push&=~sy;z=g-.06;e_=ascent._hb(n[sy])-9.2;w_=np.clip(1-(e_-s[sy])/9.,0,1);w_=w_*w_*(3-2*w_);z[sy]=(g[sy]-.12)*(1-w_)+(np.array([float(ascent.HZ[0](a_,b_)) for a_,b_ in zip(e_,n[sy])])-.20)*w_;zp=zone(S,N).ravel();z[pav]=zp[pav]-.10;hz=np.array([float(ascent.HZ[0](q,w)) for q,w in zip(s[hw],n[hw])])-.13 if hw.any() else 0;z[hw]=np.where(pav[hw],np.minimum(z[hw],hz),hz);free=push&~pav&~hw;Z=z.reshape(S.shape);Fr=free.reshape(S.shape)
    for _ in range(500): Q=np.pad(Z,1,'edge');Z=np.where(Fr,(Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/4,Z)
    from scipy.ndimage import binary_dilation;m=binary_dilation(Fr,iterations=2)|(sy&(s>-124)&~hw).reshape(S.shape);i=np.arange(S.size).reshape(S.shape);F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);F=F[m.ravel()[F].any(1)];o=mesh('fill',np.c_[p,Z.ravel()],F,scan('fillsoil','rocky_terrain_02',2.6,sat=.8,val=.46,tint=(.90,1.,.70),notile=True),uv=np.stack([s,n],1)[F],smooth=True);print('fill',len(F))
def apron(K,s1):
    """the strip of paving right up to the walls: no house stands over a gap"""
    ss=np.arange(14.,s1+60.,2.);z=gs(ss)+.166
    for sd in(-1,1):
        n0,n1=8.55*sd,10.6*sd;a=np.c_[W2(ss,n0+0*ss),z];b=np.c_[W2(ss,n1+0*ss),z+.01];q=np.stack([a[:-1],a[1:],b[1:],b[:-1]],1).reshape(-1,3);u=np.stack([np.stack([ss[:-1],0*ss[1:]+n0],1),np.stack([ss[1:],0*ss[1:]+n0],1),np.stack([ss[1:],0*ss[1:]+n1],1),np.stack([ss[:-1],0*ss[1:]+n1],1)],1).reshape(-1,2);K.add('pave',q,u)
def garments_tex():
    """twelve cloths as the stalls sell them: indigo tie-dye, embroidered red, stripes, plain wool"""
    r=np.random.default_rng(61);W,H_=128,192;A=np.zeros((H_*2,W*8,3),'f4');y,x=np.mgrid[0:H_,0:W].astype('f4')
    base=[(28,52,110),(24,44,92),(150,28,34),(196,186,168),(92,24,58),(30,86,92),(188,120,40),(38,38,44),(208,96,120),(36,66,130),(120,150,170),(166,60,36),(70,92,60),(222,214,200),(54,30,70),(24,40,84)]
    for k,c in enumerate(base):
        i,j=k//8,k%8;a=np.tile(np.array(c,'f4'),(H_,W,1));kd=k%4
        if k in(0,1,9,15):                                                                  # white rings left by the thread
            m=np.zeros((H_,W),'f4')
            for _ in range(9): cx,cy,R0=r.uniform(8,120),r.uniform(8,184),r.uniform(10,26);d=np.hypot(x-cx,y-cy)*(1+.10*np.sin(np.arctan2(y-cy,x-cx)*7+r.random()*6));m=np.maximum(m,np.exp(-((d-R0)/2.6)**2));m=np.maximum(m,.8*np.exp(-((d-R0*.5)/2.2)**2))
            a=a*(1-m[...,None])+m[...,None]*np.array([208,214,222],'f4')
        elif k in(2,4,11):
            m=((np.sin(x*.42)*np.sin(y*.42))>.55)&((y%64)<26);a[m]=np.array([224,176,84],'f4');a[(y%64>28)&(y%64<32)]=np.array([238,226,200],'f4')
        elif k in(6,8,12): a[((y//7)%3)==0]*=.55;a[((y//7)%5)==0]=np.array([226,214,190],'f4')
        a*=(.86+.10*np.sin(x*.21+3*np.sin(y*.02+k))+r.normal(0,.025,(H_,W)))[...,None];A[i*H_:(i+1)*H_,j*W:(j+1)*W]=a
    p=R+'geo/tex/garments.png';Image.fromarray(A.clip(0,255).astype('u1')).save(p);return p
def stalls():
    """clothes on rails, awnings and cloths before the open shops"""
    r=np.random.default_rng(83);g=NT('garment');c=g('TexImage',_set={'image':bpy.data.images.load(garments_tex())},Vector=g('TexCoord').outputs['UV']).outputs[0];c=g.mix(1.,c,(.44,.43,.42),'MULTIPLY');d=g('BsdfPrincipled',Base_Color=c,Roughness=.9);t=g('BsdfTranslucent',Color=c);m=g('MixShader');m.inputs[0].default_value=.22;g.put(m.inputs[1],d);g.put(m.inputs[2],t);mg=g.done(m);V,F,U=[],[],[];k=0;nx,nz=6,8
    AV,AF,AC=[],[],[];ak=0;PV,PF=[],[];pk=0
    def pole(p,q,w=.014):
        nonlocal pk
        p,q=np.array(p,float),np.array(q,float);d_=(q-p)/np.linalg.norm(q-p);a=np.cross(d_,[0,0,1.] if abs(d_[2])<.9 else [1.,0,0]);a/=np.linalg.norm(a);b=np.cross(d_,a);R4=[a,b,-a,-b];PV.append(np.array([p+w*e for e in R4]+[q+w*e for e in R4]));PF.append(np.array([(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])+pk);pk+=8
    def cloth(s,n,z,w,h,sd,cell,al):
        """one garment on its hanger: shoulders sloping from the collar, two sleeves hanging free, the body in soft folds; every fifth a plain length of dyed cloth over the rail"""
        nonlocal k
        z0=float(profile(s,n));ci,cj=cell//8,cell%8;flat=r.random()<.2
        def patch(X,Z,Yd,u_,v_):
            nonlocal k
            nz,nx=X.shape;x=W2(s+X*al[0]+Yd*al[1],n+X*al[1]+Yd*al[0]);V.append(np.concatenate([x,(z+Z+z0)[...,None]],-1).reshape(-1,3));i=np.arange(nx*nz).reshape(nz,nx);F.append(np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)+k);k+=nx*nz;U.append(np.stack([(cj+.04+.92*np.clip(u_,0,1))/8,1-(ci+.03+.94*np.clip(v_,0,1))/2],-1).reshape(-1,2))
        ph=r.random(4)*6.28;u,v=np.meshgrid(np.linspace(-1,1,13),np.linspace(0,1,10));f=(.020*np.sin(u*7.+ph[0]+v)+.012*np.sin(u*13+ph[1]))*(.25+v)+.02*np.sin(v*4+ph[2])
        if flat: patch(u*w*.46,-v*h*r.uniform(1.,1.25)-.006*np.sin(u*9+ph[3])*v,f*1.2,(u+1)/2,v);return
        a=np.abs(u);sl=.17*w*np.clip((a-.26)/.74,0,1)+.045*np.clip(1-a/.27,0,1)*(sd*0+1);bw=w*.31*np.interp(v,[0,.12,.45,1],[1.,.96,.90,r.uniform(.98,1.22)]);patch(u*bw,-(sl*(1-v)**1.5+v*h)+.012*np.sin(u*6+ph[3])*v,f,.18+.64*(u+1)/2,v)
        L_=h*r.uniform(.46,.68);tw=w*.19
        for e in(1,-1):
            q,t=np.meshgrid(np.linspace(0,1,4),np.linspace(0,1,7));an=r.uniform(.10,.30);x=e*(w*.31-.035+q*tw*(1-.30*t)+t*L_*math.sin(an));patch(x,-(.155*w+q*.045+t*L_*math.cos(an)),.012*np.sin(q*5+t*5+ph[1])+.012,(.18-.16*q) if e<0 else (.82+.16*q),.10+.55*t)
        hz=z0+z;b_=np.array([[-.02,.0,.0],[.02,0,.0],[.012,0,.055],[-.012,0,.055]]);pole((*W2(s,n),hz-.05),(*W2(s,n),hz+.045),.0035)
    P3=lambda s,n,z:np.r_[W2(s,n),float(profile(s,n))+z]
    for s0,s1,sd,col in((7.4,13.4,1,0),(15.,20.6,1,1),(25.5,30.5,1,2),(53.,58.,-1,3),(74.,79.,1,1),(89.,94.,-1,0),(108.,113.5,1,2),(126.,131.,-1,1),(143.,149.,1,3),(165.,170.,-1,2)):
        n=7.95*sd;B=[(.085,.085,.12),(.20,.060,.062),(.27,.235,.17),(.06,.11,.15)][col]
        for z in(2.42,1.26):
            pole(P3(s0,n,z+.03),P3(s1,n,z+.03));x=s0+.15;run=int(r.integers(0,16))
            while x<s1-.1:
                if r.random()<.38: run=int(r.integers(0,16))
                w=r.uniform(.40,.58);cloth(x+w/2,n+r.normal(0,.02),z-r.uniform(0,.03),w,r.uniform(.62,1.05),sd,(run+int(r.random()<.35)*int(r.integers(1,5)))%16,(1.,r.uniform(-.22,.22)));x+=w*r.uniform(.55,1.0)
        for q in(s0,(s0+s1)/2,s1): pole(P3(q,n,0),P3(q,n,2.5),.018)
        xs=np.linspace(s0-.3,s1+.3,9);nn=np.array([8.75,7.6,6.55,6.5])*sd;zz=np.array([3.10,2.86,2.58,2.36])              # the awning, sagging between its arms
        for i in range(8):
            for j in range(3):
                q=[]
                for a,b in((i,j),(i+1,j),(i+1,j+1),(i,j+1)): sg_=.05*math.sin(a/8*math.pi*2)**2*(b in(1,2));q.append(P3(xs[a],nn[b],zz[b]-sg_+(.02*math.sin(a*2.1) if b==3 else 0)))
                AV.append(np.array(q));AF.append([ak,ak+1,ak+2,ak+3]);ak+=4;AC.append(np.array(B)*(1. if (i%2 or col in(0,3)) else 1.9)*r.uniform(.9,1.1))
        for q in(s0-.2,s1+.2): pole(P3(q,8.6*sd,2.2),P3(q,6.6*sd,2.55),.014)
    mesh('garments',np.concatenate(V),np.concatenate(F),mg,uv=np.concatenate(U)[np.concatenate(F)],smooth=True)
    g=NT('awn');cc=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];Pp=g('NewGeometry').outputs['Position'];cc=g.mix(1.,cc,g.mix(g.ramp(g.noise(Pp,1.7,6,.68),.3,.7),(.62,.61,.58),(1.15,1.13,1.08)),'MULTIPLY');d=g('BsdfPrincipled',Base_Color=cc,Roughness=.85);t=g('BsdfTranslucent',Color=cc);m=g('MixShader');m.inputs[0].default_value=.25;g.put(m.inputs[1],d);g.put(m.inputs[2],t);mesh('awnings',np.concatenate(AV),np.array(AF),g.done(m),col=np.array(AC));g=NT('rail');mesh('rails',np.concatenate(PV),np.concatenate(PF),g.done(g('BsdfPrincipled',Base_Color=(.16,.16,.165),Roughness=.45,Metallic=.6)));print('garments',len(V))

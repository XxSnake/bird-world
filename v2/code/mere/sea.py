"""sea.py - lake surface as one polar mesh around the camera: dense near the bird, coarse at the horizon; a measured-like wind-sea slope budget split between geometry and shader ripple"""
from basin import *
from numba import njit,prange
CRISP=[0.]                                                  # near the eye the mesh carries every ripple: no scatter of the normals there (metres where it sets in)
RAG=[0.]                                                    # how ragged the rims of the calm lanes are
@njit(parallel=True,fastmath=True)
def heights(x,y,sp,lam,ax,ay,w,ph,amp,t,gu):
    z=np.zeros(len(x),np.float32);dx=np.zeros(len(x),np.float32);dy=np.zeros(len(x),np.float32);un=np.zeros(len(x),np.float32)
    for i in prange(len(x)):
        a=0.;b=0.;c=0.;u=0.
        for j in range(len(lam)):
            e_=min(1.,1.25/(lam[j]+.25));m_=1.+(gu[i]-1.)*e_;f=(lam[j]/sp[i]-2.2)/2.2
            f=min(max(f,0.),1.);u+=.5*((m_*amp[j])**2)*(ax[j]**2+ay[j]**2)*(1-f*f)
            if f<=0: continue
            q=ax[j]*x[i]+ay[j]*y[i]-w[j]*t+ph[j];s=np.sin(q);k=amp[j]*f*m_;a+=k*s;l=np.cos(q)*k*.8;h=np.sqrt(ax[j]**2+ay[j]**2);b+=l*ax[j]/h;c+=l*ay[j]/h
        z[i]=a;dx[i]=b;dy[i]=c;un[i]=u
    return z,dx,dy,un
def gusts(x,y,wind,t,calm,con=(.72,.30,.16,1.55),slick=.72):
    """wind is never even: cat's paws darken the water in patches, slicks lie as long smooth streaks down the wind, and there is a lee behind anything that stands in it"""
    c,q=math.cos(wind),math.sin(wind);a=(x*c+y*q)-1.6*t;b=-x*q+y*c;w1=26*np.sin(a/90.+1.7*np.sin(b/61.));g=np.sin((b+w1)/19.+1.1*np.sin(a/57.))+np.sin(a/43.+1.9*np.sin((b+.5*w1)/37.)+2.)+.6*np.sin((b-.4*w1)/8.3+a/31.)+.45*np.sin(a/11.+2.2*np.sin(b/9.));o=con[0]+con[1]*g
    sl=np.sin((b+w1*.8+5*np.sin(a/23.))/7.7)*np.sin((b-w1*.3)/29.+1.);o=o*(1-slick*np.clip((sl-.72)/.18,0,1));o=np.clip(o,con[2],con[3])
    for px,py,al,l,w,k in calm: ca,sa=math.cos(al),math.sin(al);u=((x-px)*ca+(y-py)*sa)/l;v=(-(x-px)*sa+(y-py)*ca)/w;v=v+RAG[0]*(.40*np.sin(u*5.3+px)+.30*np.sin(u*13.7+1.3*py)+.22*np.sin(u*31.+px*2.1+.8*np.sin(u*9.)));o=o*(1-(1-k)*np.exp(-(u*u+v*v)**1.5))
    return o.astype('f4')
class Sea:
    def __init__(s,wind=(math.radians(35)),mss=.019,seed=5,heading=None,half=40,na=960,nr=2500,r0=.35,far=15000.,level=LAKE,lam=(.09,14.),calm=(),con=(.72,.30,.16,1.55),slick=.72):
        s.wind,s.calm,s.con,s.slick=wind,calm,con,slick
        rng=np.random.default_rng(seed);n=150;s.lam=np.exp(np.linspace(np.log(lam[0]),np.log(lam[1]),n))*rng.uniform(.97,1.03,n);th=wind+rng.normal(0,.85,n)+np.where(rng.random(n)<.22,1.9,0.);k=2*np.pi/s.lam;s.ax,s.ay=k*np.cos(th),k*np.sin(th);s.w=np.sqrt(9.81*k+7.3e-5*k**3);s.ph=rng.random(n)*6.28
        sl=np.exp(-.5*((np.log(s.lam)-np.log(.26))/.95)**2)+.17;sl=sl/np.sqrt((sl**2).sum()/2)*math.sqrt(mss);s.amp=sl/k*rng.uniform(.6,1.4,n);s.level=level
        r=r0*(far/r0)**(np.linspace(0,1,nr)**1.12);a=np.linspace(-math.radians(half),math.radians(half),na)+(heading if heading is not None else 0.);R_,A=np.meshgrid(r,a,indexing='ij');s.R,s.X,s.Y=R_.ravel(),(R_*np.cos(A)).ravel(),(R_*np.sin(A)).ravel();s.sp=np.maximum(np.gradient(r)[:,None]*np.ones(na),R_*(a[1]-a[0])).ravel()
        i=np.arange(nr*na).reshape(nr,na);f=np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4);s.o=mesh('sea',np.zeros((nr*na,3)),f,bpy.data.materials.get('water') or m_water(),smooth=True)
    def update(s,c,t):
        x,y=s.X+c[0],s.Y+c[1];gu=gusts(x,y,s.wind,t,s.calm,s.con,s.slick);z,dx,dy,un=heights(x,y,s.sp,s.lam,s.ax,s.ay,s.w,s.ph,s.amp,t,gu);v=np.stack([x-dx,y-dy,s.level+z],1).astype('f4');s.o.data.vertices.foreach_set('co',v.ravel());A=s.o.data.attributes.get('un') or s.o.data.attributes.new('un','FLOAT','POINT');A.data.foreach_set('value',un);A=s.o.data.attributes.get('gu') or s.o.data.attributes.new('gu','FLOAT','POINT');A.data.foreach_set('value',gu);s.o.data.update()
        for n in bpy.data.materials['water'].node_tree.nodes:
            if n.name.startswith('W4'): n.inputs['W'].default_value=t*.55
            if n.name.startswith('GL'): n.inputs['W'].default_value=t*13.
def m_water():
    g=NT('water');p=g('NewGeometry').outputs['Position'];L=g('LightPath').outputs['Ray Length'];M=g.math
    def n4(sc,det,r): n=g('TexNoise',_set={'noise_dimensions':'4D'},Vector=g.scale(p,sc),Scale=1.,Detail=det,Roughness=r);n.name='W4';return n.outputs[0]
    a=n4((2.6,2.0,1),3,.55);b=n4((13,9,1),4,.62);e=n4((38,27,1),4,.68);gust=M('MULTIPLY',g('Attribute',_set={'attribute_name':'gu'}).outputs['Fac'],g.ramp(g.noise(p,1/6.,5,.6),.25,.75,.6,1.35))
    near=M('EXPONENT',M('MULTIPLY',L,-1/48.));h=M('MULTIPLY',M('ADD',M('MULTIPLY',a,.020),M('ADD',M('MULTIPLY',b,.0135),M('MULTIPLY',e,.0062))),M('MULTIPLY',gust,near))
    # slope that the mesh cannot carry at this distance: half of it as a wider lobe, half as glints that live for a frame or two
    un=g('Attribute',_set={'attribute_name':'un'}).outputs['Fac'];un=M('MULTIPLY',M('ADD',un,M('MULTIPLY',M('MULTIPLY',M('SUBTRACT',1.,near),.006),M('MULTIPLY',gust,gust))),1.)
    ro=M('ADD',.012,M('POWER',M('MULTIPLY',un,.09),.25))
    w=g('TexCoord').outputs['Window'];q=g('TexNoise',_set={'noise_dimensions':'4D'},Vector=g.scale(w,(600.,560.,0)),Scale=1.,Detail=1.,Roughness=.6);q.name='GL';v=g('VectorMath',_set={'operation':'SUBTRACT'});g.put(v.inputs[0],q.outputs[1]);v.inputs[1].default_value=(.5,.5,.5)
    k=g('VectorMath',_set={'operation':'SCALE'});g.put(k.inputs[0],v.outputs[0]);cr=g.ramp(L,CRISP[0],CRISP[0]*4.,.25,1.) if CRISP[0] else 1.;g.put(k.inputs['Scale'],M('MULTIPLY',M('SQRT',M('MULTIPLY',un,.45)),M('MULTIPLY',7.2,cr)));f=g('VectorMath',_set={'operation':'MULTIPLY'});g.put(f.inputs[0],k.outputs[0]);f.inputs[1].default_value=(1,1,0)
    ad=g('VectorMath',_set={'operation':'ADD'});g.put(ad.inputs[0],g.bump(h,1.,1.));g.put(ad.inputs[1],f.outputs[0]);nn=g('VectorMath',_set={'operation':'NORMALIZE'});g.put(nn.inputs[0],ad.outputs[0])
    s=g('BsdfPrincipled',Base_Color=(.010,.036,.034),Roughness=ro,IOR=1.333,Normal=nn.outputs[0]);return g.done(s)

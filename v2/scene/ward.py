"""ward.py - why no two houses of an old ward are alike: each family chose its own windows, patched its own leaks, built its own lean-to; and the rain writes under every sill.
Used by the roof shot only (roof.py): Ward is the building kit with these habits."""
from bai import *
import bai
from scipy.spatial import cKDTree
def m_drip():
    """what runs off a sill or a leaking eave: soot and rust drawn down in threads, dark at the top, gone within a metre or two"""
    g=NT('k_drip');M=g.math;P=g('NewGeometry').outputs['Position'];v=g('SeparateXYZ',Vector=g('TexCoord').outputs['UV']).outputs[1];th=g.ramp(g.noise(g.scale(P,(13.,13.,.55)),1.,6,.72),.44,.70);fi=g.ramp(g.noise(g.scale(P,(46.,46.,.9)),1.,3,.6),.42,.70);ln=g.ramp(M('ADD',v,M('MULTIPLY',M('SUBTRACT',g.noise(g.scale(P,(5.,5.,.05)),1.,3,.7),.5),1.5)),1.,.15)
    a=M('MULTIPLY',M('MULTIPLY',M('ADD',M('MULTIPLY',th,.60),M('MULTIPLY',fi,.28)),ln),M('MULTIPLY',g.ramp(v,0.,.04),.80),clamp=True);b=g('BsdfDiffuse',Color=g.mix(g.noise(P,.9,3),(.040,.037,.032),(.085,.060,.036)));t=g('BsdfTransparent');m=g('MixShader');g.put(m.inputs[0],a);g.put(m.inputs[1],t);g.put(m.inputs[2],b);return g.done(m)
def hazed():
    """stains stand in the same air as the wall behind them: the haze goes onto the stain, not onto the clear part of the film that carries it"""
    G=next(n.node_tree for m in bpy.data.materials if m.use_nodes for n in m.node_tree.nodes if n.name=='air' and n.type=='GROUP')
    for m in bpy.data.materials:
        if m.name.startswith('k_drip') and m.use_nodes and 'air' not in [n.name for n in m.node_tree.nodes]:
            t=m.node_tree;x=next(n for n in t.nodes if n.type=='MIX_SHADER');f=x.inputs[2].links[0].from_socket;n=t.nodes.new('ShaderNodeGroup');n.node_tree=G;n.name='air';t.links.new(f,n.inputs[0]);t.links.new(n.outputs[0],x.inputs[2])
MORE=dict(drip=m_drip,mortd=lambda:scan('k_mortd','concrete_moss',1.1,sat=.55,val=.30,bump=1.5),oldw=lambda:m_wood('k_oldw',(.62,.56,.48),v=1.25),gwood=lambda:m_wood('k_gwood',(.20,.36,.30)),ywood=lambda:m_wood('k_ywood',(.62,.44,.25)),alu=lambda:m_plain_('k_alu',(.36,.37,.37),.42))
class Ward(Kit):
    style=0;plain=False;sr=np.random.default_rng(61)
    def family(s):
        """the next house belongs to somebody else"""
        q=s.sr;s.style=int(q.choice(6,p=[.20,.25,.15,.11,.19,.10]));s.plain=s.style in(2,4) or q.random()<.12;s.bay=float(q.uniform(2.3,4.6));s.pitr=tuple(np.sort(q.uniform(18.5,31.,2)));s.pitr=(s.pitr[0],min(s.pitr[1],s.pitr[0]+1.));s.hsm=float(q.choice([.30,.55,1.0,1.5]));return .86*float(q.uniform(.83,1.16))
    def box(s,m,s0,s1,n0,n1,z0,z1):
        if s.plain and m=='brown' and abs(s1-s0)>.15 and abs(n1-n0)>.2: m='cem'               # posts and beams plastered over
        Kit.box(s,m,s0,s1,n0,n1,z0,z1)
        if m=='drip': w,u=s.B[m][0][-1],s.B[m][1][-1];u[:,1]=(max(z0,z1)-(w[:,2]-s.org))/abs(z1-z0)
    def sash(s,m,a,b,n,z0,z1,k=2,f=.05,bar=0):
        s.box('pane',a,b,n+.05,n+.07,z0,z1);[s.box(m,x-f/2,x+f/2,n-.01,n+.05,z0,z1) for x in np.linspace(a+f/2,b-f/2,k+1)];[s.box(m,a,b,n-.01,n+.05,z-f/2,z+f/2) for z in(z0+f/2,z1-f/2)]
        for j in range(bar): z=z0+(z1-z0)*(j+1)/(bar+1);s.box(m,a,b,n+.005,n+.04,z-.014,z+.014)
    def lattice(s,m,s0,s1,n,z0,z1,cas=2,fr=.055):
        q=s.sr;k=s.style;w,h=s1-s0,z1-z0;wall=lambda a,b,c,d:s.box('plaster',a,b,n-.038,n+.13,c,d) if b-a>.01 and d-c>.01 else None
        if q.random()<.14: k=int(q.integers(0,6))
        a,b,c,d=s0,s1,z0,z1
        if k in(1,5):                                                                        # casements of bare wood, or painted green once; smaller than the bay
            a,b=s0+w*q.uniform(.04,.30),s1-w*q.uniform(.04,.30);d=z1-h*q.uniform(0,.22);wall(s0,a,z0,z1);wall(b,s1,z0,z1);wall(a,b,d,z1);s.sash(('oldw','gwood') [k==5] if q.random()<.8 else 'ywood',a,b,n,c,d,int(q.choice([2,2,3])),.055,int(q.integers(0,4)))
        elif k==2: s.sash('alu',a,b,n,c,d,int(q.choice([2,2,3])),.042,0);q.random()<.4 and [s.box('black',x-.007,x+.007,n-.07,n-.056,c,d) for x in np.arange(a+.1,b,.13)]
        elif k==3:                                                                           # boarded shutters, one leaf ajar perhaps
            j=max(3,int(w/.17));e=w/j;s.box('black',a,b,n+.06,n+.08,c,d);o=q.integers(0,j) if q.random()<.5 else -9;[s.box('oldw',a+i*e+.006,a+(i+1)*e-.006,n+q.uniform(.0,.012),n+.045,c+q.uniform(0,.02),d-q.uniform(0,.03)) for i in range(j) if i not in(o,o+1)];[s.box('oldw',a,b,n-.02,n+.01,z-.045,z+.045) for z in(c+h*.18,d-h*.18)]
        elif k==4:                                                                           # wall, with one small window where it was needed
            if q.random()<.38: wall(s0,s1,z0,z1);return
            a=s0+w*q.uniform(.15,.5);b=min(a+q.uniform(.5,.95),s1);c=z0+h*q.uniform(.05,.3);d=min(c+q.uniform(.55,.95),z1);wall(s0,a,z0,z1);wall(b,s1,z0,z1);wall(a,b,z0,c);wall(a,b,d,z1);s.sash(['oldw','brown','alu'][int(q.integers(0,3))],a,b,n,c,d,2,.045,int(q.integers(0,3)))
        else: Kit.lattice(s,m,s0,s1,n,z0,z1,cas,fr)
        s.box('kerb',a-.07,b+.07,n-.11,n-.03,c-.06,c)
        if q.random()<.8: s.box('drip',a-.12,b+.12,n-.047,n-.042,c-.06-q.uniform(.45,.95),c-.06)
def stains(K,seed=5):
    """under the eaves where a tile leaks, down the corners and the gables"""
    q=np.random.default_rng(seed)
    for (s0,s1,n0,n1,H,rz,sg,org),fr in K.tinf:
        K.sg=1;K.fr=fr.copy();K.org=org;EX[:]=fr;EN[:]=[-fr[1],fr[0]];L,D=s1-s0,n1-n0
        for _ in range(int(q.poisson(.9))): w=q.uniform(.3,1.5);a=q.uniform(s0,max(s0+.1,s1-w));K.box('drip',a,a+w,n1+.002,n1+.007,H-q.uniform(.9,2.6),H-.04)
        for e,d in((s0,-1),(s1,1)):
            for _ in range(int(q.poisson(.8))): w=q.uniform(.25,1.3);a=q.uniform(n0,max(n0+.1,n1-w));K.box('drip',e+d*.002,e+d*.007,a,a+w,H-q.uniform(.8,2.8),H+.02)
def sheds(K,rects,A,dp,dn,frame,seed=17):
    """lean-tos: a kitchen, a pigsty, a place for the motorbike; tiled with what was left over, or roofed with sheets"""
    q=np.random.default_rng(seed);o,U,L,W=rects;V=np.stack([-U[:,1],U[:,0]],1);SH=[];ct=0
    for (s0,s1,n0,n1,H,rz,sg,org),fr in list(K.tinf):
        ce=np.array([(s0+s1)/2*fr[0]-(n0+n1)/2*fr[1],(s0+s1)/2*fr[1]+(n0+n1)/2*fr[0]]);al,of=(ce-A)@dp,(ce-A)@dn
        if not(-10<al<260 and abs(of)<95) or q.random()<.30: continue
        fn=np.array([-fr[1],fr[0]]);own=np.hypot(*(o-ce).T)<.6
        for side in q.permutation(4)[:3]:
            if side<2: u,lo,hi,face=fr,s0,s1,(n0,n1)[side];v=fn*(-1,1)[side]
            else: u,lo,hi,face=fn,n0,n1,(s0,s1)[side-2];v=fr*(-1,1)[side-2]
            le=min((hi-lo)*q.uniform(.35,.95),6.5);a=q.uniform(lo,hi-le);dep=q.uniform(1.3,2.7);base=u*0+(fn if side<2 else fr)*face;g=np.array([base+u*(a+le*i)+v*(dep*j+.15) for i in(0,.5,1) for j in(.05,.5,1.12)]);hit=False
            for p in g:
                e=p-o;hit|=bool(((np.abs((e*U).sum(1))<L/2+.1)&(np.abs((e*V).sum(1))<W/2+.1)&~own).any())
            if hit or le<1.8: continue
            f2=u if side<2 else np.array([v[1],-v[0]]);frame(f2);K.fr=np.array(f2,float).copy();K.sg=1;K.org=org;y0=float((base+v*0)@EN);sgn=1. if float(v@EN)>0 else -1.;xs=sorted((float((base+u*a)@EX),float((base+u*(a+le))@EX)));K.alias=dict(plaster=['plaster2','mud','cem','ash','plaster'][int(q.integers(0,5))]);zh=min(H-q.uniform(.35,1.1),q.uniform(2.5,3.4));zl=zh-dep*q.uniform(.24,.45);y1=y0+sgn*dep;wl=['plaster','plaster','brick','oldw'][int(q.integers(0,4))]
            if zl<1.5: continue
            K.box(wl,xs[0],xs[1],y1-sgn*.12,y1,-.5,zl-.06);[K.box(wl,x-.06,x+.06,y0,y1,-.5,zl-.06) for x in(xs[0]+.06,xs[1]-.06)];[K.beam if False else K.box('oldw',x-.04,x+.04,y0,y1+sgn*.2,zl-.16,zl-.06) for x in np.linspace(xs[0]+.1,xs[1]-.1,4)]
            dx=q.uniform(.1,.5)*(xs[1]-xs[0]);K.box('black',xs[0]+dx,xs[0]+dx+.8,y1,y1+sgn*.006,0,min(1.9,zl-.25))
            if q.random()<.60:
                t0=len(K.tiles);K.sagk=float(q.uniform(.01,.09));K.slope(xs[0]-.15,xs[1]+.15,y1+sgn*.28,zl,y0+sgn*.03,zh,0.);K.age.update({k:(float(q.beta(1.1,1.1)),float(q.beta(1.,1.2))) for k in range(t0,len(K.tiles))})
            else: SH.append([(*(EX*x+EN*y),z+org) for x,y,z in((xs[0]-.15,y1+sgn*.3,zl+.03),(xs[1]+.15,y1+sgn*.3,zl+.03),(xs[1]+.15,y0,zh+.03),(xs[0]-.15,y0,zh+.03))])
            ct+=1;break
    K.alias={};print('lean-tos',ct,'under sheets',len(SH));return [np.array(p) for p in SH]
def sheets(K,planes,A,dp,dn,seed=23):
    """corrugated sheets laid over leaks one by one: each another year's, overlapping, askew, held down by bricks; a few roofs are covered with them altogether.  They lie on the tiles that are really there"""
    q=np.random.default_rng(seed);P=np.concatenate([t[0] for t in K.tiles if len(t[0])]);T=cKDTree(P[:,:2]);V,F,C=[],[],[];BV,BF=[],[];nv=bv=0;pal=[(.15,.17,.19),(.19,.11,.07),(.25,.25,.24),(.085,.13,.19),(.20,.185,.16),(.30,.30,.28),(.16,.085,.05)]
    def sheet(o,ux,uy,w,l,col):
        nonlocal nv
        m,k=max(8,int(w/.028)),7;a,b=np.meshgrid(np.linspace(0,w,m),np.linspace(0,l,k));N=np.cross(ux,uy);N*=np.sign(N[2]);wv=.0125*np.sin(a*2*np.pi/.126)+.012*np.sin(a*2.3+b*1.1+o[0]*3)-.02*((b/l-.5)**2)*q.uniform(-1,2);p=o+a[...,None]*ux+b[...,None]*uy+wv[...,None]*N;i=nv+np.arange(k*m).reshape(k,m);f=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4);V.append(p.reshape(-1,3));F.append(f);C.append(np.tile(np.array(col)*q.uniform(.7,1.15),(len(f),1)));nv+=k*m
    def brick(p,ux,uy):
        nonlocal bv
        t=q.random()*3.1;c,s=math.cos(t),math.sin(t);a,b=(ux*c+uy*s)*.12,(uy*c-ux*s)*.056;N=np.cross(ux,uy);N*=np.sign(N[2]);z=N*.055;c8=[p+i*a+j*b+k*z for k in(0,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))];BV.extend(c8);BF.extend([tuple(bv+x for x in f) for f in((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(3,2,1,0))]);bv+=8
    def lay(c0,c1,c2,c3,n,rows,own):
        """n sheets side by side from eave (c0,c1) to ridge (c3,c2)"""
        L=np.linalg.norm(c1-c0);H=np.linalg.norm(c3-c0);ux=(c1-c0)/L;uy=(c3-c0)/H;N=np.cross(ux,uy);N*=np.sign(N[2]);base=pal[int(q.integers(0,7))]
        for r_ in range(rows):
            for i in range(n):
                w=L/n*1.10;l=H/rows*q.uniform(.96,1.10);t=q.normal(0,.014);x=ux*math.cos(t)+uy*math.sin(t);y=uy*math.cos(t)-ux*math.sin(t);p=c0+ux*(L/n*i)+uy*(H/rows*r_*.98+q.normal(0,.05))+N*(.012*((i+r_)%2)+.004)
                if own:
                    g=np.array([p+x*w*a+y*l*b for a in(0,.5,1) for b in(0,.5,1)]);d,j=T.query(g[:,:2],k=4);z=P[j][:,:,2].max(1);ok=d[:,0]<.35
                    if ok.sum()<6: continue
                    M_=np.c_[g[:,:2]-g[0,:2],np.ones(9)][ok];s_=np.linalg.lstsq(M_,z[ok],rcond=None)[0];up=float(np.clip((z[ok]-M_@s_).max(),0,.05));h=lambda p_:float(s_@np.r_[p_[:2]-g[0,:2],1.])+up+.035;q0,q1,q2=[np.r_[v_[:2],h(v_)+.012*((i+r_)%2)] for v_ in(p,p+x*w,p+y*l)];x=(q1-q0)/np.linalg.norm(q1-q0);y=(q2-q0)/np.linalg.norm(q2-q0);p=q0
                sheet(p,x,y,w,l,base if q.random()<.6 else pal[int(q.integers(0,7))])
                for _ in range(int(q.poisson(.9))): brick(p+x*w*q.uniform(.15,.85)+y*l*q.uniform(.1,.9)+np.array([0,0,.02]),x,y)
    for p in planes: lay(*p,max(1,round(np.linalg.norm(p[1]-p[0])/.82)),1 if np.linalg.norm(p[3]-p[0])<2.4 else 2,False)
    ct=0
    for (s0,s1,n0,n1,H,rz,sg,org),fr in K.tinf:
        u=q.random();mid=(n0+n1)/2;L=s1-s0;W3=lambda s,n,z:np.array([s*fr[0]-n*fr[1],s*fr[1]+n*fr[0],z+org])
        if u>.19 or L<4: continue
        side=q.random()<.5;ne=(n0-.45) if side else (n1+.45);ze=H-.45*(rz-H)/max(mid-n0,.1);c=W3((s0+s1)/2,mid,0)[:2]-A;ct+=1
        if u<.030 and not(abs(c@dn)<16): a0,a1,t0,t1=s0-.3,s1+.3,0.,.97;n_,rw=max(3,round((a1-a0)/.84)),2
        else: w=min(L*.8,.82*int(q.integers(1,5)));a0=s0+q.uniform(0,L-w);a1=a0+w;t0=q.uniform(0,.5);t1=min(.97,t0+q.uniform(.3,.55));n_,rw=max(1,round(w/.82)),1
        e=lambda s,t:W3(s,ne+(mid-ne)*t,ze+(rz-ze)*t);lay(e(a0,t0),e(a1,t0),e(a1,t1),e(a0,t1),n_,rw,True)
    g=NT('tin2');c=g('VertexColor',_set={'layer_name':'Col'}).outputs[0];p=g('NewGeometry').outputs['Position'];ru=g.ramp(M_:=g.noise(p,1.6,8,.72),.47,.66);c=g.mix(ru,c,g.mix(g.noise(p,9.,4),(.085,.040,.020),(.17,.090,.050)));c=g.mix(g.ramp(g.noise(p,3.7,7,.7),.50,.72,0,.6),c,(.055,.053,.045));mesh('tin2',np.concatenate(V),np.concatenate(F),g.done(g('BsdfPrincipled',Base_Color=c,Metallic=g.mix(ru,(.20,)*3,(0,0,0)),Roughness=.66)),col=np.concatenate(C),smooth=True)
    if BV: mesh('holdbrick',np.array(BV),np.array(BF),m_plain_('holdb',(.16,.095,.065),.95))
    print('sheeted roofs',ct,'sheets',len(V),'bricks',len(BV)//8)
def eaveslines(K,A,dp,dn,seed=29,n=34):
    """washing under the eaves, out of the dew: (x,y,z,angle,length) for washing()"""
    q=np.random.default_rng(seed);S=[]
    for (s0,s1,n0,n1,H,rz,sg,org),fr in K.tinf:
        L=s1-s0;c=np.array([(s0+s1)/2*fr[0]-(n0+n1)/2*fr[1],(s0+s1)/2*fr[1]+(n0+n1)/2*fr[0]])-A
        if L<5 or abs(c@dn)>60 or not 8<c@dp<250 or len(S)>=n or q.random()<.55: continue
        ny=(n0-.42,n1+.42)[int(-((-fr[1],fr[0])@dp)<0)] if q.random()<.25 else ((n0-.42) if (np.array([-fr[1],fr[0]])@dp)>0 else (n1+.42));l=min(L*.7,q.uniform(2.,4.6));s=q.uniform(s0+l/2+.3,s1-l/2-.3);S.append((s*fr[0]-ny*fr[1],s*fr[1]+ny*fr[0],org+H-.55-(0 if H<4.2 else q.choice([0.,2.3])),math.atan2(fr[1],fr[0]),l))
    print('lines under the eaves',len(S));return S

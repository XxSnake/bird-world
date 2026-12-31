"""cypress.py - old temple cypresses seen from across the water: not a cone of cards but some fourteen hundred upswept plumes, each a feather of tiny scales; gaps where snow broke them, a split top, brown plumes low down"""
from lib import *
from trees2 import cards,assemble,limb
def cypress(name,H,R,seed,mats,m=2300,per=170,leaf=.078,base=(.034,.050,.024)):
    r=np.random.default_rng(seed);TV,TF=[],[];v,f=limb((0,0,-.4),(r.normal(0,.2),r.normal(0,.2),H*.93),.014*H,.002*H,r,9);TV.append(v);TF.append(f);nb=len(v)
    t=(np.arange(m)+r.random(m))/m;t=t**1.12;z=H*(.035+.885*t);a=np.arange(m)*2.399963+r.normal(0,.35,m);pr=1.45*np.clip(t+.015,0,1)**.28*np.clip(1.02-t,0,1)**(.72+.16*(seed%3));pr=np.maximum(pr,.07)
    fl=1+.24*np.sin(2*a+z*.9+seed)+.17*np.sin(5*a-z*2.1)+.20*np.sin(a*3+z*3.7+seed*2);gap=(np.sin(a*2+z*1.7+seed*3)+np.sin(a*3-z*2.9)+r.normal(0,.4,m))>1.45;keep=~(gap&(t<.85)&(r.random(m)<.85));z,a,pr,fl,t=[q[keep] for q in(z,a,pr,fl,t)];m=len(z)
    side=.30*np.cos(a-seed*1.3)*np.sin(np.pi*np.clip(t*1.6,0,1));rr=R*pr*(fl+side)*r.uniform(.78,1.18,m);L=H*r.uniform(.045,.105,m)*(1-.35*t);e=np.stack([np.cos(a),np.sin(a)],1);S=np.c_[e*(rr*.42)[:,None],z-L*.35];E=np.c_[e*rr[:,None]*r.uniform(.96,1.10,(m,1)),z+L];bend=np.stack([.030*H*np.sin(t*2.4+seed)*t,.022*H*np.sin(t*3.1+2*seed)*t],1);tw=(seed==51)*(t>.72)*(np.cos(a*1.+seed)>0)*(t-.72)*H*.16;S[:,:2]+=bend;E[:,:2]+=bend;S[:,0]+=tw;E[:,0]+=tw
    for i in range(0,m,14): v,f=limb((0,0,max(z[i]-.10*H,.3)),S[i]*.4+E[i]*.6,.0016*H,.0006*H,r,5);TV.append(v);TF.append(f+nb);nb+=len(v)
    s=r.random((m,per))**.8;w=(.045+.135*np.sin(np.clip(s*1.05,0,1)*np.pi)**.8)*(R/1.7)*r.uniform(.7,1.3,(m,1));d=r.normal(size=(m,per,3));d/=np.linalg.norm(d,axis=2,keepdims=True);P=S[:,None]*(1-s[...,None])+E[:,None]*s[...,None]+d*w[...,None]*r.random((m,per,1))**.8;P[...,2]+=.10*L[:,None]*np.sin(s*np.pi);N=d+np.c_[e,np.full(m,.5)][:,None]*.8
    col=np.array(base)*r.lognormal(0,.20,(m,1))*np.where(r.random((m,1))<.07*(1-t[:,None])+.015,np.array([2.6,1.5,1.15]),1.)*np.stack([r.normal(1,.08,m),np.ones(m),r.normal(1,.12,m)],1);C=(col[:,None]*(.62+.62*s[...,None])*r.uniform(.75,1.25,(m,per,1))).reshape(-1,3);P=P.reshape(-1,3);N=N.reshape(-1,3);n=len(P)
    V,F=cards(P,N,r.normal(leaf,leaf*.3,n).clip(.02),.40,r);ob=assemble(name,V,F,C,TV,TF,mats);print(name,n);return ob
def renew():
    """every cypress already standing gets the new growth"""
    import npine
    for i,(h,rr,k) in enumerate(((14.,1.35,51),(16.,1.55,57),(11.5,1.45,64))):
        o=next((o for o in bpy.data.objects if o.type=='MESH' and o.data.name.split('.')[0]==f'cyp{i}'),None)
        if o is None: continue
        q=cypress(f'cyf{i}',h,rr,k,list(o.data.materials));npine.swap(f'cyp{i}',q.data);bpy.data.objects.remove(q)
if __name__=='__main__':
    import sys,trees2
    from basin import *
    reset();sky('syferfontein_18d_clear_puresky',234);E=[trees2.m_spray('evergreen'),trees2.m_bark()]
    g=NT('gr');mesh('g',[(-300,-300,0),(300,-300,0),(300,300,0),(-300,300,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.09,.085,.05),Roughness=.9)))
    for i,(h,rr,k) in enumerate(((14.,1.35,51),(16.,1.55,57),(11.5,1.45,64))): q=cypress(f'cyf{i}',h,rr,k,E);q.location=(2,(i-1)*8.,0)
    camera((38,0,1.7),(0,0,7.),50);output(sys.argv[1],1280,720,24);bpy.ops.render.render(write_still=True)

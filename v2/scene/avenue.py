"""avenue.py - perched in a ginkgo over Yu'er Road: a lit spray of leaves at arm's length, the street's life moving as soft light behind it, the Cangshan gate beyond;
a gust, and the bird goes up through the gold"""
from street import *
import close
from close import Hero,Fall,Flutter,P3,ease
def avenue_shot():
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d));sky('syferfontein_18d_clear_puresky',E_('LA',226));f.basin();o=bpy.data.objects['in'];v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);k=corridor(v[:,0],v[:,1],-14,410,33.)|corridor(v[:,0],v[:,1],-165,-10,8.4);v[k,2]-=1.6;o.data.vertices.foreach_set('co',v.ravel());o.data.update();bpy.context.scene.cycles.diffuse_bounces=5;bpy.context.scene.cycles.max_bounces=10
    S0,M0,H0=E_('CS',116),E_('CM',1.2),E_('CH',3.9)
    import people;people.WINTER[0]=True;people.COATS[0]=1.;people.ROOM[0]=True
    import ascent,westgate,street as st_,polish;westgate.NOCORNER[0]=True;st_.LOOSE[0]=1.;st_.FULL[:]=[(2.399,.97,.62),(4.31,.90,.20)];st_.LEAN[0]=.10;ascent.NOTCH[0]=16;__import__('bai').Kit.smooth_eaves=True;after=ascent.true_gate(o);SK_=ascent.same_street() if E_('SAME',1) else (lambda s,n:False);Q=os.environ.get('QUICK');K,P=None,[]
    if not Q:
        buildings(0,0,3000,skip=lambda x,y:corridor(x,y,-34,345,20.)|corridor(x,y,-86,20,60.)|corridor(x,y,-170,-30,12.));trees(-300,0,2200,skip=lambda x,y:corridor(x,y,-40,345,19.)|corridor(x,y,-86,20,47.)|corridor(x,y,-170,-30,8.));forest((-5600,-3300,-180,3300),1/75.,skip=lambda x,y:np.abs((np.arctan2(y-W2(128,0)[1],x-W2(128,0)[0])-(AX+np.pi)+np.pi)%(2*np.pi)-np.pi)>.5)
        K,P=build(s1=215.,tree_to=190.,gk=5,tskip=lambda s,n:SK_(s,n) or (n>0 and S0-E_('TR',17)<s<S0+7) or (n<0 and 94.5<s<102.5));after(K);E_('SAME',1) and ascent.street_life()
    for i in range(0 if E_('SAME',1) else 5):                                                                       # every tree of the row at its own point of autumn
        for m in {m for o in bpy.data.objects if o.name.startswith(f'gn{i}_lv') and o.type=='MESH' for m in o.data.materials if m}:
            if m.get('own'): continue
            m['own']=1;g=NT.__new__(NT);g.t=m.node_tree;M_=g.math;R_=g('ObjectInfo').outputs['Random'];f_=lambda k:M_('FRACT',M_('MULTIPLY',R_,k))
            for n in list(g.t.nodes):
                if n.type in('BSDF_PRINCIPLED','BSDF_TRANSLUCENT'):
                    c=n.inputs['Base Color' if n.type=='BSDF_PRINCIPLED' else 'Color']
                    if c.is_linked: src=c.links[0].from_socket;g.put(c,g.mix(g.ramp(f_(7.3),.55,1.,0.,.55),g.mix(1.,src,g.mix(f_(3.1),(.72,.62,.60),(1.08,1.06,1.)),'MULTIPLY'),g.mix(1.,src,(.52,.92,.55),'MULTIPLY')))
    far=[]
    for q in P:                                                                              # the crowd keeps its distance from the lens
        s_=max(float(np.dot(q.path(q.speed*t_)[0] if q.path else q.at,EX)) for t_ in(0.,2.6,5.2))
        if s_<S0-E_('PD',15): far.append(q);continue
        [bpy.data.objects.remove(x[1]) for x in getattr(q,'acc',None) or []];bpy.data.objects.remove(q.o)
    P=far;print('crowd',len(P));polish.wires();polish.boles();polish.paint();polish.onetree();polish.sober();polish.parties(P,EX,EN);polish.company(P,EX,EN)
    for q in P:                                                                              # nobody needs a parasol in December
        for x in q.acc:
            if x[0]=='parasol': bpy.data.objects.remove(x[1])
        q.acc=[x for x in q.acc if x[0]!='parasol']
    a_,e_=math.radians(SUN['az']),math.radians(SUN['el']);sn=np.array([math.sin(a_)*math.cos(e_),math.cos(a_)*math.cos(e_),math.sin(e_)]);n1=f.noise1;C=P3(S0,M0,H0);T_=P3(E_('TS',62),E_('TM',-4.2),E_('TH',3.0));fw=T_-C;fw/=np.linalg.norm(fw);rt=np.cross(fw,[0,0,1.]);rt/=np.linalg.norm(rt);up=np.cross(rt,fw);SC=E_('SC',.60);A=lambda d,x,y:C+(fw*d+rt*x+up*y)*SC
    close.ROUND=.22                                                                          # the spray hangs in front of the shaded side of the street, the sun just outside the upper left of the picture
    close.FINE=True;close.CURL=E_('CU',.78);close.TINT=(E_('TI',.30),.05);import litter;litter.VE,litter.RO,litter.LIFE,litter.EDGE=E_('VE',1.9),E_('RO',.18),E_('LF',1.5),E_('ED',.16);close.SWAY=2.2
    H=Hero([(A(2.45,-1.22,.74),A(1.98,-.10,.10),.0070,.92),(A(2.5,-1.30,.22),A(2.10,-.44,-.17),.0060,.88),(A(2.3,-.46,.82),A(2.05,.10,.30),.0055,.85),
            (A(3.6,-1.95,.95),A(3.2,-.62,.62),.009,.75),(A(4.4,-2.4,-.1),A(3.9,-1.25,-.36),.010,.7),
            (A(1.00,-.70,-.32),A(.82,-.40,-.25),.0050,.8)],seed=11)            # one more very close to the eye: a large soft shape at the edge
    # the long version (DL seconds more on the branch): the first gust dies away, a second and stronger one comes before the bird goes
    DL=E_('DL',6.4);from scipy.interpolate import PchipInterpolator;VG=PchipInterpolator((4.,4.5,6.2,7.3,8.3,9.6,11.2,14.),(6.9,6.3,1.1,.8,8.6,7.2,5.5,5.));IG=VG.antiderivative()
    def gust(t):
        if DL and t>4.: return .4*4+6.5*.65+float(IG(min(t,14.))-IG(4.)),float(VG(min(t,14.)))
        u=min(max((t-2.7)/1.3,0),1);return .4*t+6.5*(1.3*(u**3-.5*u**4)+max(t-4.0,0)),.4+6.5*u*u*(3-2*u)
    def shed(p):
        s_=p[:,0]*EX[0]+p[:,1]*EX[1];n_=p[:,0]*EN[0]+p[:,1]*EN[1];h_=p[:,2]-gs(s_);puff=np.clip(.5+.9*np.sin(s_*.31+1.7*np.sin(s_*.11))*np.sin(s_*.17+n_*.5+h_*.35),.05,1);return np.clip(.12+np.exp(-((np.abs(n_)-4.8)/1.9)**2),0,1)*puff*np.where(h_>8.,np.exp(-(h_-8.)/1.2),1.)*(h_>-.2)
    q=np.array([W2(a_,b_) for a_ in(70.,S0+3) for b_ in(-7.,8.)]);z0=float(gs(np.array([70.,S0])).min());fall=Fall((*q.min(0),z0-.2),(*q.max(0),z0+12.),int(E_('NF',210)),wind=EX,gust=gust,dens=shed,size=.034);close.thin([f'gn{i}_lv' for i in range(5)],E_('KP',.50));__import__('ascent').spurs([f'gn{i}_lv' for i in range(5)],size=.70);flu=Flutter([f'gn{i}_lv' for i in range(5)]);apply(vis=E_('LV',15000),H=E_('LH',900),gain=E_('LG',.8),glow=E_('LW',.5))
    # a perch, two hops along the twig, a look back into the wind; then up
    hop=lambda t,a,h=.035:h*max(0.,1-((t-a-.09)/.09)**2);go=lambda t:max(t-4.35-DL,0.);lk=lambda t:DL and ease(t,4.62,4.80)*(1-ease(t,7.02,7.18))
    def cam(t):
        x=-.05+.11*ease(t,1.35,1.53)+.09*ease(t,2.42,2.58)-(.10*ease(t,8.72,8.90) if DL else 0.);u=go(t);b=.006*math.sin(t*2*math.pi*1.7)*math.exp(-3*((t-1.6)%1.));return C+rt*(x+.010*n1(t,1,.7))+up*(hop(t,1.35)+hop(t,2.42)+(hop(t,8.72) if DL else 0.)+.010*n1(t,2,.6)+b-.05*ease(t,4.12+DL,4.35+DL)*(1-min(1.,u*5)))+fw*(8.5*u*u)+np.array([0,0,1.])*(6.*u*u)+rt*(1.3*u*u)
    def look(t):
        j=.45*(ease(t,1.36,1.50)-ease(t,2.42,2.56))-.35*ease(t,2.75,2.95)+(.95*lk(t)+.40*ease(t,5.72,5.86)*(1-ease(t,7.02,7.18))+.42*ease(t,7.5,7.66)-.5*ease(t,8.70,8.86)+.25*ease(t,9.62,9.76) if DL else 0.);u=go(t);k=ease(t,4.28+DL,5.0+DL);d=(fw*(1-k)+(sn+np.array([0,0,.05]))*k)*10+rt*(j+.22*n1(t,5,.55))+up*(.16*n1(t,6,.6)+.25*ease(t,2.42,2.56)+4.*k*(1-k)-(.62*lk(t)-.30*ease(t,7.5,7.66)+.20*ease(t,8.70,8.86)-.32*ease(t,9.62,9.76) if DL else 0.));return cam(t)+d
    foc=lambda t:1/((1-lf(t))/(SC*(2.06+.03*n1(t,8,.6)-.03*ease(t,1.35,1.53)-.05*ease(t,8.72,8.90)*(DL>0)))+lf(t)/E_('FS',6.5))+8*ease(t,4.4+DL,4.9+DL);lf=lambda t:(ease(t,4.86,5.30)*(1-ease(t,7.24,7.60))-.10*ease(t,5.30,5.42)*(1-ease(t,5.5,5.74)) if DL else 0.)
    def upd(t): g=gust(t)[1]/6.9;H.update(t,.9+1.5*g+.5*n1(t,9,.3));[p.update(t,PZ) for p in P];fall.update(t);flu.update(t,.8+1.2*g)
    return f.Shot(cam,look,E_('LN',50),lambda t:.035+.05*(ease(t,1.36,1.5)-ease(t,2.42,2.56))-.04*ease(t,2.75,2.95)+(.05*lk(t)-.04*ease(t,8.70,8.86) if DL else 0.)+.012*n1(t,7,.5)-.20*ease(t,4.3+DL,5.+DL),upd,dof=(foc,E_('FN',1.7)),dur=5.3,shut=.42,ring=(.024,.0145))

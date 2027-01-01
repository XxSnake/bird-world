"""mere.py - the lake, long version (14 s): low over the ripples, along the drowned trees, a flock of black-headed gulls crossing the sun's road, then up with them. Low mist lies along the far shore and a broken belt of cloud on Cangshan (tools/mist.py)"""
import film as f
from film import *
from glint import Sparks
from scipy.interpolate import PchipInterpolator,CubicSpline
def mere_shot():
    E_=lambda k,d:float(os.environ.get(k,d));sky('syferfontein_18d_clear_puresky',234);GULLY[0]=True;WALLD[0]=E_('WD',1.);RAG[0]=1.;SPOTS[0]=1.;basin();buildings(2300,1500,4300,skip=lambda x,y:bil(lakesd,x,y,10.)<60);trees(1500,1500,3900);shore(3900,2300,1700);forest((-4200,-2500,-300,4500),1/170.)
    S=np.array([5200.,3400.]);az=math.radians(247);d=np.array([math.sin(az),math.cos(az)]);n=np.array([-d[1],d[0]])
    # seconds, metres along, metres to the left, height over the water
    K=np.array([(-1,-11.5,7.4,2.3),(0,0,6,1.75),(2,22.5,2.2,1.2),(4,44.5,-4.6,1.25),(6,64,-10,1.95),(8,81.5,-11.6,3.1),(10,97.5,-9,4.9),(12,112.5,-5,7.2),(14,126.5,-2,9.1),(15.5,137,-1,9.9)],float);C_=CubicSpline(K[:,0],K[:,1:])
    # where the head turns: degrees to the left of the course, degrees up
    HD=np.array([(-1,-1,-3.2),(0,0,-3.),(1.6,2,-4.2),(2.9,1,-3.6),(3.5,-13,-1.8),(5.3,-15,-.6),(5.8,-12,.4),(6.6,-9,.6),(7.1,2,1.4),(8.6,8,1.6),(9.0,13,1.2),(10.6,14.5,.8),(11.6,7,.6),(13.2,4,.2),(15.5,3.5,.1)],float);H_=PchipInterpolator(HD[:,0],HD[:,1:])
    bob=lambda t:.10*abs(math.sin(math.pi*t/.92))*(1-.5*smooth(t,8,12))
    def cam(t): s,m,h=C_(t);q=S+d*(s+.2*noise1(t,2,.7))+n*(m+.35*noise1(t,3,.45));return (q[0],q[1],LAKE+max(.75,h+bob(t)+.12*noise1(t,4,.7)))
    def look(t): y,p=H_(t);a=math.atan2(d[1],d[0])+math.radians(y+.7*noise1(t,5,.6));e=math.radians(p+.5*noise1(t,6,.6)+1.2*(bob(t)-.06));return np.array(cam(t))+30*np.array([math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)])
    from air import plants;rr=np.random.default_rng(6);q=np.array([(76,-27,5.2),(84,-30,8.5),(96,-31,7.5),(103,-36,9.5),(108,-29.5,6.),(119,-41,11.),(127,-37,8.),(131,-46,9.),(146,-52,10.5),(150,-44,6.5),(171,-61,9.),(188,-70,11.),(66,-33,6.4),(214,-88,10.),(236,-81,8.)]);W_=S+q[:,:1]*d+q[:,1:2]*n
    for j,nm in enumerate(('bare0','skel1')): o=plants([nm])[nm];H=max(v_[2] for v_ in o.bound_box);k=np.arange(len(q))%3==(2 if j else 0);k=k if j else ~(np.arange(len(q))%3==2);instances(o,np.c_[W_[k],np.full(k.sum(),LAKE-.35)],rr.random(k.sum())*6.28,q[k,2]/H,'drowned'+nm,.07,rr)
    m=4200;a_=rr.random(m);px=S+np.outer(58+185*a_,d)+np.outer(-25.5-52*a_+rr.normal(0,1.8,m)*(1+1.2*np.sin(a_*19)),n);h_=rr.uniform(.35,1.5,m)*(.4+.6*(np.sin(a_*31)+1)/2);t_=rr.random(m)*6.28;ln=rr.normal(0,.25,(m,2))*h_[:,None];w_=np.stack([np.cos(t_),np.sin(t_)],1)*.009;V_=np.stack([np.c_[px-w_,np.full(m,LAKE-.3)],np.c_[px+w_,np.full(m,LAKE-.3)],np.c_[px+ln+w_*.3,LAKE+h_],np.c_[px+ln-w_*.3,LAKE+h_]],1).reshape(-1,3);g=NT('sedge');mesh('sedge',V_,np.arange(4*m).reshape(-1,4),g.done(g('BsdfPrincipled',Base_Color=(.20,.15,.07),Roughness=.8)))
    ha=math.atan2(d[1],d[0]);sea=Sea(heading=ha,half=50,na=1150,calm=((*(S+d*108-n*33),ha-.30,62,19,.16),(*(S+d*150-n*52),ha-.30,60,20,.2),(*(S+d*230+n*46),ha+.5,90,40,.74)),con=(.80,.24,.46,1.45),slick=.34)      # lanes of smoother water, but none so smooth that it cuts the sun's road in two
    r=np.random.default_rng(14)
    # the flock: from behind the trees across the sun's road; two that keep the bird company; a few far ones
    N=30;import birds;G,v0=birds.flock(N,4,'gull');nf=21
    fl=np.stack([r.normal(0,8.5,nf),r.normal(0,11.,nf),np.abs(r.normal(0,1.6,nf)),r.normal(0,.5,nf),r.normal(0,.6,nf)],1);far=np.stack([r.uniform(190,420,N-nf-2),r.uniform(-120,90,N-nf-2),r.gamma(1.6,2.2,N-nf-2)+1.,r.normal(0,2.,N-nf-2),r.normal(0,2.4,N-nf-2)],1)
    def path(i,t):
        w=lambda k,a,f_: a*noise1(t,k+7*i,f_)
        if i<nf: a,b,c,ra,rb=fl[i];u=t-8.6;s=C_(9.)[0]+40+a+(5.6+ra)*u+w(20,1.2,.35);m_=-1+b+(9.4+rb)*u+w(21,1.3,.35);h=2.6+c+.42*max(u+2,0)+w(22,.45,.5)
        elif i<nf+2: k=i-nf;q_=C_(min(t,15.4));s=q_[0]+(16.5,23.)[k]+(1.2*(t-11)*(t>8))+w(23,.8,.4);m_=q_[1]+(6.2,-4.4)[k]+(-.9,.5)[k]*(t-11)+w(24,.7,.4);h=q_[2]+(.9,2.2)[k]+w(25,.35,.5)+max(0.,9.2-t)*(1.6,2.)[k]
        else: a,b,c,ra,rb=far[i-nf-2];s=a+ra*(t-6);m_=b+rb*(t-6);h=c+w(26,.6,.4)
        q=S+d*s+n*m_;return (q[0],q[1],LAKE+max(.6,h))
    def upd(t): sea.update(cam(t),t);birds.flap(G,v0,t,path)
    apply(vis=E_('LV',28000),H=E_('LH',460),gain=E_('LG',.8),glow=E_('LW',.5))
    town=dict(org=[-7600.,-6000.,16000.],thick=5.,soft=12.,billow=10.,sigma=.0012,sunk=.35,skyk=.7,even=1.35,foot=1.3,plumes=0,base=.00002,near=None,far=15500.,steps=150,belt=[470.,58.,.0026,330.],wind=[2.6,1.])
    sh=Shot(cam,look,32,lambda t:.05*noise1(t,7,.45)+.10*math.sin(math.pi*smooth(t,2.6,6.2))-.09*math.sin(math.pi*smooth(t,6.4,9.8)),upd,dur=14,shut=.11,fog=dict(vis=28000.,town=town));sh.glint=Sparks(sea,(S,d,n));return sh

"""mist.py - out of a cloud on the flank of Cangshan: the basin lies under morning fog, the old town in a clearing, Erhai and the far shore beyond. The fog itself is marched through in tools/fog.py; here only clear air, land, forest, town and water"""
from basin import *
from air import apply
from landmarks import three
def spots(box,dens,seed,keep):
    """tree sites over a box, only where the lens looks"""
    r=np.random.default_rng(seed);n=int((box[2]-box[0])*(box[3]-box[1])*dens);x=r.uniform(box[0],box[2],n);y=r.uniform(box[1],box[3],n);k=keep(x,y);return x[k],y[k],r
def mist_shot():
    import film as f
    E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK');sky(os.environ.get('SK','hilly_terrain_01_puresky'),E_('LA',106));I=(-9000,-7000,15400,9000);m=m_ground();terrain(m,I,20 if not Q else 40,'in');terrain(m,(X0+40,Y1-45900,X0+33900,Y1-60),80,'out',hole=(I[0]+200,I[1]+200,I[2]-200,I[3]-200));lake(E_('LK',.20));n1=f.noise1
    p0=np.array([E_('CX',-5950),E_('CY',250)]);z0=float(ground(p0[:1],p0[1:])[0]);hd=math.radians(E_('HD',84));d=np.array([math.sin(hd),math.cos(hd)]);lt=np.array([-d[1],d[0]]);CZ=E_('CZ',1500);print('ground under camera',z0,'camera',CZ)
    prog=lambda t:15.*t+.5*t*t if t<7.1 else 15*7.1+.5*7.1**2+22.1*(t-7.1);cam=lambda t:(*(p0+d*prog(t)+lt*(5*f.smooth(t,1.5,6.)+1.6*n1(t,2,.35))),CZ+3.6*t+9*f.smooth(t,.3,2.0)+1.2*n1(t,3,.5)+(0. if t<7.1 else -2.2*(t-7.1)*f.smooth(t,7.1,9.)+7.*math.sin(math.pi*f.smooth(t,9.2,12.6))))
    # the long version: a look down to the old town in its clearing, then up the lake along the light, and into the next cloud. seconds, degrees to the right, slope
    from scipy.interpolate import PchipInterpolator;LK=PchipInterpolator((7.1,7.35,7.75,9.3,9.55,10.0,11.6,12.2,15.),np.array([(0,0),(0,0),(3.2,-.085),(4.0,-.080),(3.6,-.074),(-8.5,.010),(-10.5,.022),(-7.,.030),(-6.,.030)]))
    def look(t): c=cam(t);y_,s_=LK(min(max(t,7.1),15.));a=hd+math.radians(E_('PA',7)*(f.smooth(t,1.8,6.2)-.5)+.5*n1(t,5,.4)+y_);e=E_('PE',-.155)+.02*f.smooth(t,.5,3.)+.007*n1(t,6,.5)+s_;return (c[0]+100*math.sin(a),c[1]+100*math.cos(a),c[2]+100*e)
    if not Q:
        buildings(1300,0,5200);trees(600,0,3000);three();c0=np.array(cam(3.)[:2]);see=lambda x,y,m_=.80:np.abs((np.arctan2(x-c0[0]+d[0]*400,y-c0[1]+d[1]*400)-hd+np.pi)%(2*np.pi)-np.pi)<m_
        # mid slopes are closed forest: Yunnan pine and fir below, thinner toward screes and gullies
        def closed(x,y): z=ground(x,y);gx=ground(x+25,y)-ground(x-25,y);gy=ground(x,y+25)-ground(x,y-25);s=np.hypot(gx,gy)/50;g=np.sin(x/83+2*np.sin(y/119))+np.sin(y/71+1.6*np.sin(x/140));return see(x,y)&(z>75)&(z<1650)&(s<1.05)&(g+1.6*np.random.default_rng(1).random(len(x))>-1.0)
        for (bx,de,sd) in(((-6000,-2600,-4300,3200),1/26.,5),((-4300,-3400,-2300,3900),1/38.,6)):
            x,y,r=spots(bx,de,sd,closed);hh=r.lognormal(2.25,.30,len(x)).clip(4,19)*np.where(np.sin(x/47)*np.sin(y/53)>.72,.55,1.);print('forest',len(x));plant(x,y,hh,dict(pine0=.22,pine1=.22,ever0=.13,ever1=.10,cyp0=.12,cyp2=.12,rust0=.05,ever3=.04) if bx[0]>-5000 else dict(pine0=.20,pine1=.20,cyp0=.22,cyp1=.10,cyp2=.20,rust0=.04,ever0=.04),sd,f'wood{sd}')
    apply(vis=E_('LV',52000),H=E_('LH',1500),gain=E_('LG',.85),glow=E_('LW',.35))
    up=np.array([0,0,1.]);D3=np.r_[d,0];L3=np.r_[lt,0];at=lambda t,a,b,c:np.array(cam(t))+D3*a+L3*b+up*c
    bl=[[*at(.0,2,1,1),40.,.075,*(-D3*4)],[*at(.95,8,-13,-7),17.,.040,*(-D3*4)],[*at(1.6,14,12,-11),15.,.030,*(-D3*4)],[*at(2.5,22,-17,-13),15.,.020,*(-D3*4)],[*at(3.9,30,20,-16),17.,.014,*(-D3*4)],*[[*(at(t_,a_,b_,c_)+D3*4*t_),r_,q_,*(-D3*4)] for t_,a_,b_,c_,r_,q_ in((9.0,0,-17,-15,12.,.013),(10.5,0,18,-14,13.,.014),(11.5,0,-12,-14,12.,.018),(14.2,0,0,-10,40.,-.110))]]      # met at second t_, the wind taken into account; the last one swallows the bird
    return f.Shot(cam,look,E_('LN',30),lambda t:.05*n1(t,7,.4)-.035*f.smooth(t,1.6,3.2)+.02+(0. if t<7.1 else -.075*math.sin(math.pi*f.smooth(t,9.4,12.4))),dur=7.5,shut=.10,fog=dict(vis=E_('LV',52000),blobs=[[float(x) for x in b] for b in bl]))

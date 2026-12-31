"""tower.py - the three towers of Chongsheng Temple at sunrise, seen out of a Yunnan pine on the slope above them: the bird opens its eyes on needles it is far too close to,
finds the towers behind them, leans out to see past, while crows wheel round the tallest. Same surveyed towers, footprints, roads and ground as film.pagoda_shot; longer lens, sun closer to the towers, fields instead of thickets."""
import film as f
from film import *
def ease(t,a,b): return f.smooth(t,a,b)
def tower_shot():
    import trees2;trees2.GLOW[0]=.6;E_=lambda k,d:float(os.environ.get(k,d));Q=os.environ.get('QUICK')
    sky('table_mountain_2_puresky',E_('LA',110.));basin();lake(.24);import basin as bs;bs.WALL=E_('PW',1.35);z=three()
    C=np.array([-954.,1247.]);h=math.radians(E_('AZ',97.));u=np.array([math.sin(h),math.cos(h)]);v=np.array([math.cos(h),-math.sin(h)]);EY=C-E_('DS',330.)*u;H0=gz(*EY);EZ=H0+E_('EH',34.)
    T0=np.r_[C+v*E_('OX',42.),z+E_('OZ',34.)];C0=np.r_[EY,EZ];fw=(T0-C0)/np.linalg.norm(T0-C0);rt=np.cross(fw,[0,0,1.]);rt/=np.linalg.norm(rt);up=np.cross(rt,fw);LN=E_('LN',62.);W=36./LN
    print('eye',C0.round(1),'tower foot',round(z,1),'pitch',round(math.degrees(math.asin(fw[2])),2))
    if not Q:
        buildings(1700,300,4300);roads(-200,1100,2000);solar(1400,200,900);rng=np.random.default_rng(3);PP,keep=precinct()
        see=lambda x,y:~((np.abs((np.stack([x,y],-1)-EY)@v)<6+.30*((np.stack([x,y],-1)-EY)@u))&((np.stack([x,y],-1)-EY)@u>-10)&((np.stack([x,y],-1)-EY)@u<70))      # nothing right in front of the eye but the pine it sits in
        n=30000;x,y=rng.uniform(-1560,-520,n),rng.uniform(800,1800,n);k=keep(x,y,rng.random(n))&(np.hypot(x+954,y-1247)>17)&(np.hypot(x+1017,y-1274)>9)&(np.hypot(x+984,y-1186)>9)&(bil(ndv,x,y,10.)>.24)&(np.sin(x/17+2*np.sin(y/31))+np.sin(y/13)+rng.normal(0,.6,n)>E_('GT',.1))&see(x,y);x,y=x[k],y[k];kk=[];cells=set()
        for i,(a,b) in enumerate(zip(x,y)):
            q=(int(a//4.2),int(b//4.2))
            if q not in cells: cells.add(q);kk.append(i)
        x,y=x[kk],y[kk];print('temple trees',len(x));zone=np.sin(x/61+2*np.sin(y/83))+np.sin(y/47)
        plant(x,y,np.clip(rng.lognormal(2.05,.46,len(x))*(1+.25*zone),2.5,24),dict(ever0=.13,ever1=.15,ever2=.10,ever3=.10,ever4=.10,ever5=.10,cyp0=.08,cyp1=.09,cyp2=.05,pine0=.05,euc0=.03,euc1=.02,gold0=.02,gold1=.02,rust0=.02),5,'temple',tilt=.09)
        n=22000;xs,ys=rng.uniform(-1560,-520,n),rng.uniform(800,1800,n);k=keep(xs,ys,np.ones(n))&(bil(ndv,xs,ys,10.)>.24)&see(xs,ys);plant(xs[k],ys[k],rng.lognormal(.75,.42,k.sum()).clip(.7,5),dict(ever2=.4,ever5=.35,ever3=.15,rust0=.10),6,'under')
        # winter fields are green to a satellite too: crops stay crops, trees stand along banks, in yards and in a few groves
        TD=E_('TD',.16);field=lambda x,y:np.random.default_rng(5).random(len(x))>TD*np.clip(1.+2.2*(np.sin(x/83+2*np.sin(y/131))+np.sin(y/71+1.7*np.sin(x/157))),.10,6.)
        trees(700,600,3000,skip=field,mix=dict(ever0=.20,ever1=.17,ever2=.18,ever3=.18,ever4=.06,cyp0=.02,cyp1=.03,pine0=.02,euc0=.05,gold0=.04,rust0=.05),hm=1.80)
        nq=360;xq,yq=rng.uniform(-1010,-560,nq),rng.uniform(820,1130,nq);kq=np.sin(xq/23+2*np.sin(yq/37))+np.sin(yq/19)+rng.normal(0,.5,nq)>.1;plant(xq[kq],yq[kq],rng.lognormal(1.9,.40,kq.sum()).clip(3,14),dict(ever0=.2,ever1=.2,ever4=.2,ever5=.12,cyp1=.10,rust0=.05,gold0=.06,euc0=.07),16,'village');forest((9000,-6500,15500,3500),1/900.)
        LM=Lamps((-700,0,1500,2400))
    # the pine: tufts far out of focus round the edge of the picture. P(x,y,d): frame widths right / up of the centre, metres away
    P=lambda x,y,d:C0+fw*d+(rt*x+up*y)*W*d;from near import Pine
    SH=[];rp=np.random.default_rng(int(E_('PS',9)))
    for x0,y0,x1,y1,d,rad,n in((-.74,.56,-.37,.215,1.30,.0085,4),(-.36,.70,-.235,.36,1.62,.0060,3),(.80,-.50,.44,-.225,.98,.0095,4),(.34,-.78,.225,-.315,1.35,.0070,3),(-.80,-.46,-.415,-.255,1.55,.0080,4),(-.20,-.80,-.085,-.335,1.25,.0065,3),(.86,.30,.55,.13,1.90,.0075,3)):
        SH.append((P(x0,y0,d),P(x1,y1,d),rad))                                            # a leading shoot and the side shoots of its whorl
        for k in range(n-1): t=rp.uniform(.30,.62);q=P(x0+(x1-x0)*t,y0+(y1-y0)*t,d);e=rp.normal(0,.085,3)+(P(x1,y1,d)-P(x0,y0,d))*(1.02-t)*.8;SH.append((q,q+e,rad*.62))
    pine=Pine(SH,seed=int(E_('PS',9)),drops=E_('DR',.07))
    f.GULLFLIP=False;B,bv=gulls(int(E_('NB',34)),11);g=NT('crow');dk=g.done(g('BsdfPrincipled',Base_Color=(.018,.018,.022),Roughness=.55))
    for q in B: q[0].data.materials.clear();q[0].data.materials.append(dk)
    rb=np.random.default_rng(21);SC=rb.uniform(1.15,1.45,len(B));R_=rb.uniform(16,52,len(B));A_=rb.normal(0,1.1,len(B));Z_=rb.normal(0,9.,len(B));sp=rb.uniform(8.5,12.,len(B));P_=rb.random(len(B))*6.28
    def path(i,t):
        if i%11==5: k=i//11;return (*(C0+fw*(95+26*k)+rt*((-.12+.17*k)*W*(95+26*k)+(7.5+k)*(t-1.4)*(1 if k%2 else -1))+up*((.17-.055*k)*W*(95+26*k)+1.2*math.sin(1.3*t+k)))[:3],)      # three pass nearer to the eye
        a=A_[i]+1.9+(1 if i%7 else -1)*sp[i]*t/R_[i];c=C+v*(17+6*math.sin(P_[i]))-u*10;return (*(c+(v*math.cos(a)+u*math.sin(a))*R_[i]),z+66+Z_[i]+3.*math.sin(.5*t*sp[i]/9+P_[i]))
    apply(vis=E_('PV',6800),H=E_('PH',165.),gain=E_('PG',.64),patch=E_('PP',.55),glow=E_('GL',0.));n1=f.noise1
    if not Q:
        from roof import smoke;smoke([(a,b,float(ground(np.array([a]),np.array([b]))[0])+5.,c,tuple(EY)) for a,b,c in((-905.,1040.,1.3),(-760.,1010.,1.7),(-560.,1180.,2.0),(-420.,1330.,2.4),(-330.,1050.,2.2),(-60.,1420.,3.0),(120.,1190.,3.2),(420.,1010.,3.6))],wind=(-.5,.7))
    # the bird sits; only its head and the twig under it move
    DT=.44;E=lambda t,a,b:ease(t-DT,a,b)
    def cam(t): l=E(t,1.10,1.32);return C0+rt*(.012*n1(t,1,.8)+.085*l-.012*E(t,1.34,1.54))+up*(.006*n1(t,2,1.1)+.022*l-.010*math.exp(-((t-DT-1.39)/.07)**2)+.007*math.sin(9.2*t+.6)*math.exp(-.9*t))+fw*(.03*l)
    def look(t): l=E(t,1.10,1.30);a=math.radians(.9*(1-E(t,.58,.74))-1.1*l+.35*E(t,1.34,1.52)+.22*n1(t,5,.7));p=math.radians(-1.6*(1-E(t,.56,.73))+.5*l+.20*n1(t,6,.8));return cam(t)+(fw*math.cos(a)+rt*math.sin(a)+up*math.sin(p))*300.
    dio=lambda t:.80*(1-E(t,.56,.80))+.085*E(t,.80,.88)*(1-E(t,.92,1.06))+.0032                                                   # focus in dioptres: from the needles to the towers, a small slip back on the way
    def upd(t):
        if os.environ.get('DBG'): print('birds',[tuple(np.round(((np.array(path(i,t))-C0)@rt/((np.array(path(i,t))-C0)@fw)/W,(np.array(path(i,t))-C0)@up/((np.array(path(i,t))-C0)@fw)/W),2)) for i in range(5)],[b[0].dimensions[:] for b in B[:1]],flush=True)
        pine.update(t,.9+.8*E(t,1.2,1.3));flap(B,bv,t,path);[setattr(q[0],'scale',(SC[i],)*3) for i,q in enumerate(B)]
        if not Q: [p.update(t,lambda x,y:float(ground(np.atleast_1d(float(x)),np.atleast_1d(float(y)))[0])+.17) for p in PP];LM.update(t,cam(t))
    return Shot(cam,look,LN,lambda t:.012*n1(t,7,.5)-.028*E(t,1.10,1.32),upd,dof=(lambda t:1/dio(t),E_('FN',3.6)),dur=3.,shut=.4,ring=(.024,E_('RR',.0150)))

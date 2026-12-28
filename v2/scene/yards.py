"""yards.py - no house in this valley stands alone on bare ground: garden walls round the plots, cars and stacks of things along them, fruit trees and vegetables behind them"""
from lib import *;import shapely,pickle,basin;from basin import ground
def yards(ok,box=(-330.,190.,360.),share=.62,seed=91,W2=None,EX=None,EN=None,cars=None):
    """ok(x,y): may something stand here; box in street metres s0,s1,|n|"""
    r=np.random.default_rng(seed);g=shapely.from_wkb(np.load(R+'geo/b_wkb.npy',allow_pickle=True));c=shapely.get_coordinates(shapely.centroid(g));s,n=c@EX,c@EN;A=shapely.area(g);k=np.where((s>box[0])&(s<box[1])&(np.abs(n)<box[2])&(A>38)&(A<1500))[0];T=shapely.STRtree(g);rd=[shapely.LineString(p).buffer(w/2+.9) for kd,w,p in pickle.load(open(R+'geo/roads.pkl','rb')) if len(p)>1 and (np.abs((p@EX)-(box[0]+box[1])/2)<300).any() and (np.abs(p@EN)<box[2]+40).any()];TR=shapely.STRtree(rd)
    P0,P1,IN=[],[],[]
    for i in k:
        if r.random()>share: continue
        q=shapely.get_coordinates(shapely.minimum_rotated_rectangle(g[i]))[:4]
        if len(q)<4: continue
        e=q[1]-q[0];f=q[3]-q[0];le,lf=np.linalg.norm(e),np.linalg.norm(f)
        if min(le,lf)<2: continue
        e/=le;f/=lf;m=q.mean(0);a0,a1,b0,b1=[(r.uniform(3.,10.) if r.random()<.7 else r.uniform(.8,1.6)) for _ in range(4)];C=[m+e*(-le/2-a0)+f*(-lf/2-b0),m+e*(le/2+a1)+f*(-lf/2-b0),m+e*(le/2+a1)+f*(lf/2+b1),m+e*(-le/2-a0)+f*(lf/2+b1)];gate=r.integers(0,4)
        for j in range(4):
            u,v=C[j],C[(j+1)%4];L=np.linalg.norm(v-u);h=max(1,int(L/2.4));t=np.linspace(0,1,h+1);p=u+(v-u)*t[:,None];z=(p[:-1]+p[1:])/2;keep=np.ones(h,bool)
            if j==gate: keep[h//2]=False
            P0.append(p[:-1][keep]);P1.append(p[1:][keep]);IN.append(np.repeat((m-(u+v)/2)[None],keep.sum(),0))
    P0,P1,IN=np.concatenate(P0),np.concatenate(P1),np.concatenate(IN);IN/=np.linalg.norm(IN,axis=1,keepdims=True)+1e-9;M=(P0+P1)/2;seg=shapely.linestrings(np.stack([P0,P1],1));bad=np.zeros(len(M),bool);bad[np.unique(T.query(seg,predicate='dwithin',distance=.35)[0])]=True;bad[np.unique(TR.query(seg,predicate='intersects')[0])]=True;bad|=~ok(M[:,0],M[:,1]);P0,P1,IN,M=[q[~bad] for q in(P0,P1,IN,M)]
    # a wall that would run into its neighbour's plot stops there
    _,first=np.unique(np.round(M/1.6).astype(int),axis=0,return_index=True);first=np.sort(first);P0,P1,IN,M=[q[first] for q in(P0,P1,IN,M)];n_=len(M);d=(P1-P0)/np.linalg.norm(P1-P0,axis=1,keepdims=True);o=np.stack([-d[:,1],d[:,0]],1);w=.13;blk=np.random.default_rng(seed+1).uniform(0,1,997)[(np.round(M[:,0]/14)*31+np.round(M[:,1]/14)*17).astype(int)%997];h=1.55+.95*blk+.0*M[:,0];z0,z1=ground(P0[:,0],P0[:,1]),ground(P1[:,0],P1[:,1]);V=[]
    for sg,cap in((1,0),(-1,0)):
        a,b=P0+o*w*sg,P1+o*w*sg;V.append(np.stack([np.c_[a,z0-.4],np.c_[b,z1-.4],np.c_[b,z1+h],np.c_[a,z0+h]],1)[:,::sg])
    e=.10;top=[np.stack([np.c_[P0+o*(w+e)*sg,z0+h-.02],np.c_[P1+o*(w+e)*sg,z1+h-.02],np.c_[P1,z1+h+.16],np.c_[P0,z0+h+.16]],1)[:,::sg] for sg in(1,-1)];Q=np.concatenate(V);C_=np.array([(.40,.385,.35),(.30,.27,.22),(.21,.175,.135),(.34,.335,.32)])[(blk*3.99).astype(int)]*r.uniform(.85,1.12,(n_,1));Tq=np.concatenate(top);g_=NT('yardwall');P=g_('NewGeometry').outputs['Position'];c_=g_('VertexColor',_set={'layer_name':'Col'}).outputs[0];c_=g_.mix(1.,c_,g_.mix(g_.ramp(g_.noise(P,.9,7,.7),.32,.66),(.58,.56,.53),(1.16,1.14,1.10)),'MULTIPLY');mt=g_.done(g_('BsdfPrincipled',Base_Color=c_,Roughness=.93))
    A_=np.concatenate([Q,Tq]);mesh('yardwalls',A_.reshape(-1,3),np.arange(len(A_)*4).reshape(-1,4),mt,col=np.concatenate([C_,C_,np.tile((.085,.082,.078),(2*n_,1))]));print('yard walls',n_)
    # what stands along them: green inside, a car or a van here and there
    j=np.where(r.random(n_)<.62)[0];p=M[j]+IN[j]*r.uniform(.7,3.2,(len(j),1))+r.normal(0,.5,(len(j),2));q=np.where(r.random(len(j))<.24,r.uniform(3.2,6.2,len(j)),r.lognormal(.2,.38,len(j)).clip(.6,2.8));hit=np.zeros(len(j),bool);hit[np.unique(T.query(shapely.points(p),predicate='dwithin',distance=.6)[0])]=True;hit|=~ok(p[:,0],p[:,1]);p,q=p[~hit],q[~hit];basin.plant(p[:,0],p[:,1],q,dict(ever0=.26,ever1=.22,ever3=.22,rust0=.12,gold0=.08,ever2=.10),seed,'yrd2',tilt=.08)
    if cars:
        V_=cars();wt=np.array([x[1] for x in V_]);j=np.where(r.random(n_)<.11)[0];p=M[j]+IN[j]*r.uniform(1.3,1.8,(len(j),1));hit=np.zeros(len(j),bool);hit[np.unique(T.query(shapely.points(p),predicate='dwithin',distance=2.5)[0])]=True;hit|=~ok(p[:,0],p[:,1]);j,p=j[~hit],p[~hit];y=np.arctan2(d[j,1],d[j,0])+np.where(r.random(len(j))<.5,0,np.pi)+r.normal(0,.06,len(j));w_=r.choice(len(V_),len(j),p=wt/wt.sum());z=ground(p[:,0],p[:,1])+.06;print('parked in yards',len(j))
        for a,(ob,_,_) in enumerate(V_):
            k_=w_==a
            if k_.any(): instances(ob.copy() if ob.parent is None else ob,np.c_[p[k_],z[k_]],y[k_],np.ones(k_.sum()),f'ycars{a}')

"""t_coat.py - look at people in winter coats close up"""
import sys,time;sys.path.insert(0,'/home/user/bird-world/v2/code/crest');from air import *;import people;from people import *
people.WINTER[0]=True;people.COATS[0]=1.
reset();sky('kloofendal_48d_partly_cloudy_puresky',20,tilt=9);g=NT('gr');mesh('g',[(-80,-80,0),(80,-80,0),(80,80,0),(-80,80,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.16,.15,.14),Roughness=.9)));P=[]
N=['Female_Adult_01','Male_Adult_04','Female_Adult_08','Male_Adult_10','Female_Adult_11','Male_Adult_02','Female_Adult_05','Male_Child_01','Female_Adult_15','Male_Adult_14','Female_Child_01','Business_Female_02','Male_Adult_07','Female_Adult_12','Gardener_Male_01','Female_Adult_04','Male_Adult_05','Female_Adult_07']
C=['walk_stroll_01','walk_neutral_01','walk_stroll_02','walk_neutral_02','idle_look_around_01','take_picture']
for i,n in enumerate(N):
    x='f' if 'Female' in n else 'm';c=f'{x}_{C[i%6]}';row=i//9;P.append(Person(n,c,500+i,at=(-5.2+1.3*(i%9)+.4*row,-1.2+2.4*row),yaw=-math.pi/2+(.9*((i%3)-1)) if row==0 else math.pi/2+.5*((i%3)-1),phase=i*.4))
[dress(q,700+i) for i,q in enumerate(P)]
for q in P:
    if q.walk: b=q.at;yw=q.yaw;q.path=(lambda b,yw:lambda s:(b,yw))(b,yw)
T=time.time();[q.update(1.) for q in P];print('update',round(time.time()-T,2),'s')
camera((0,-11.5,3.4),(0,0,.9),36);output(R+'test/coat.exr',1600,700,32);bpy.ops.render.render(write_still=True)

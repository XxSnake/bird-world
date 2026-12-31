import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from air import *;import people as pp;from people import *
s=reset();sky('autumn_field_puresky',200);g=NT('gr');mesh('g',[(-80,-80,0),(80,-80,0),(80,80,0),(-80,80,0)],[(0,1,2,3)],g.done(g('BsdfPrincipled',Base_Color=(.20,.19,.18),Roughness=.9)));P=[];i=0
for k,n in enumerate(ALL):
    sx='f' if 'Female' in n else 'm';cl=['walk_neutral_01','walk_stroll_01','cell_phone_textmessage','take_picture','gestic_talk_relaxed_01','idle_look_around_01'][k%6];x=(k%12)*1.0-5.5;y=(k//12)*1.8;P.append(Person(n,f'{sx}_{cl}',k+1,at=(x,y),yaw=-1.57+.5*math.sin(k*2.1),path=line((x,y),(x+.2,y-5)) if 'walk' in cl else None,h=1.22 if 'Child' in n else None))
    if P[-1].walk: print(n,'speed',round(P[-1].speed,2),P[-1].dir.round(2))
[dress(p,40+i) for i,p in enumerate(P)]
for p in P: p.update(.4)
camera((0,-9.5,1.7),(0,2,.85),36);output(R+'test/people.exr',1280,520,40);bpy.ops.render.render(write_still=True)

"""outside.py - who is outside the gate while the bird comes through it? The flight is built in two scenes (before and after the arch); both must show the same people out there.
Runs the casting of the second scene with nothing but the people in it and writes those it keeps outside to scene/outside.json, which the first scene then uses. Usage: outside.py [codefolder]"""
import sys,os,json,types;C=sys.argv[1] if len(sys.argv)>1 else 'code/fin';os.chdir('/home/user/bird-world/v2/'+C);sys.path.insert(0,'.');sys.argv=['x']
import numpy as np,math,re,bpy,people,street
from scipy.interpolate import PchipInterpolator,CubicSpline
import film as f,close
from bai import AX,EX,EN,W2,gs
street.GATE['real']=True;people.WINTER[0]=True;people.COATS[0]=1.;people.ROOM[0]=True;real=people.Person;ln0=people.line
def line(a,b,wob=.12,seed=0): g=ln0(a,b,wob,seed);h=lambda s:g(s);h.a=[[float(x) for x in a],[float(x) for x in b],float(wob),int(seed)];return h
class P_:
    def __init__(s,n,c,seed,**k):
        q=real(n,c,seed,**k);s.n,s.clip,s.seed,s.k=n,c,seed,k;s.speed,s.path,s.at,s.walk,s.bai,s.stoop=q.speed,q.path,q.at,q.walk,q.bai,q.stoop;s.acc=[];s.o=None
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
def dress(q,sd): q.dr=sd;return q
src=open('street.py').read().split('\n');i0=next(i for i,l in enumerate(src) if l=='    if people:');i1=next(i for i in range(i0,len(src)) if "print('people',len(P))" in src[i]);body='\n'.join(l[4:] for l in src[i0:i1+1])
ns={**vars(street),'Person':P_,'line':line,'dress':dress,'people':True,'P':[],'RL':True,'gk':5}
exec('def go(people,P,RL,gk):\n'+'\n'.join('    '+l for l in body.split('\n'))+'\n    return P',ns);P=ns['go'](True,[],True,5)
a=open('ascent.py').read().split('\n');g=lambda t,k=0:next(i for i,l in enumerate(a) if i>=k and l.startswith(t));k0=g('    KEY=np.array');k1=g("    print('too close'");txt='\n'.join(a[k0:k1+1])
class S: data=types.SimpleNamespace(objects=types.SimpleNamespace(remove=lambda o:0))
import ascent
n2={**vars(ascent),'bpy':S,'np':np,'math':math,'re':re,'P':P,'n1':f.noise1,'line':line,'part':3,'E_':lambda k,d:float(d),'CubicSpline':CubicSpline,'PchipInterpolator':PchipInterpolator,'ease':close.ease}
exec('def go(P,part,E_,n1):\n'+txt+'\n    return keep,cam',n2);keep,cam=n2['go'](P,3,n2['E_'],f.noise1)
R=[]
for q in keep:
    T=np.arange(-14.,9.,.5);Z=np.array([q.path(q.speed*t)[0] if q.path else q.at for t in T]);s_,m_=Z@EX,Z@EN
    if s_[-1]<-13: R.append(dict(n=q.n,clip=q.clip,seed=q.seed,dress=q.dr,line=q.path.a if q.path else None,k={x:(v if isinstance(v,(str,type(None))) else np.asarray(v).tolist()) for x,v in q.k.items() if x!='path'}));print(q.n,q.clip,q.seed,'s %.1f..%.1f..%.1f n %.1f..%.1f'%(s_[0],s_[28],s_[-1],m_[28],m_[-1]))
json.dump(R,open('outside.json','w'),indent=0);print(len(P),'cast',len(keep),'kept',len(R),'outside')

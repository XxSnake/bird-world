import sys,time;sys.path.insert(0,'.');import film,bpy
from lib import reset
rss=lambda:int(next(l for l in open('/proc/self/status') if l.startswith('VmRSS')).split()[1])//1024
last=[0,'']
def h(s,*a):
    q=str(s).split('|')[-1].strip()[:70];
    if time.time()-last[0]>2.5 or q[:9]!=last[1][:9]: print(round(time.time()-T),rss(),str(s)[:160],flush=True);last[:]=[time.time(),q]
T=time.time();reset();S=film.SHOTS[sys.argv[1]]();print('built',rss());bpy.app.handlers.render_stats.append(h);W,H,N=map(int,sys.argv[3].split('x'));import os;os.system('rm -rf /tmp/mm');S.run([int(sys.argv[2])],'/tmp/mm',W,H,N)

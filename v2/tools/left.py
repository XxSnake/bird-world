"""left.py - what the farm still has to render, and how long that should take at the pace of the last 40 frames"""
import os,re
R=os.path.dirname(os.path.abspath(__file__))+'/../';n=0
for l in open(R+'film/queue.txt'):
    q=l.split()
    if len(q)>=4 and l[0]!='#': m=sum(not os.path.exists(f'{R}film/{q[0]}/{f:04d}.exr') for f in range(int(q[1]),int(q[2])+1));n+=m;print(q[0],m,end='  ')
s=[float(x) for x in re.findall(r'^frame \d+ ([\d.]+)',open(R+'film/farm.log').read(),re.M)][-40:];print(f'\nleft {n}, last frames {sum(s)/len(s):.0f} s each')

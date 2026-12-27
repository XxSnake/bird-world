"""diffflight.py old.csv new.csv - which film frames does a change of flight touch?"""
import csv,sys,numpy as np
L=lambda f:np.array(list(csv.reader(open(f)))[1:],float)
a,b=L(sys.argv[1]),L(sys.argv[2]);d=np.abs(a-b)[:,2:].max(1);j=np.where(d>2e-5)[0]
for k in np.split(j,np.where(np.diff(j)>6)[0]+1):
    if len(k): print('frames',int(a[k[0],0]*24)-1,int(a[k[-1],0]*24)+2,'max change %.3f'%d[k].max())

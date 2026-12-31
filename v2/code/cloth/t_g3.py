import sys;sys.path.insert(0,'/home/user/bird-world/v2/code/cloth');from basin import *
reset();o=oglb('f3fa16',l=.92);v=np.empty(len(o.data.vertices)*3,'f4');o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3);s=np.abs(v[:,0]);b=s<.06
H,ye,ze=np.histogram2d(v[b,1],v[b,2],bins=[16,14]);print('y',ye.round(2));print('z',ze.round(3));
for j in range(13,-1,-1): print('%.3f'%ze[j],' '.join('%6d'%q for q in H[:,j]))
print('wing z by s',[(round(a,2),round(float(np.median(v[(s>=a)&(s<a+.04),2])),3)) for a in np.arange(0,.46,.04)])

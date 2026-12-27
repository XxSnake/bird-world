"""scan.py framedir [step] - completeness and pops: every frame present, right size, finite; then looks for single frames unlike both neighbours."""
import sys,os,numpy as np,cv2
from multiprocessing import Pool
D=sys.argv[1];S=int(sys.argv[2]) if len(sys.argv)>2 else 1;N=2592;cv2.setNumThreads(1)
def rd(f):
    p=f'{D}/{f:05d}.rgb16f'
    if not os.path.exists(p): return f,'missing',None
    r=open(p,'rb').read();w,h=np.frombuffer(r[:8],'i4')
    if (w,h)!=(1280,720) or len(r)!=8+w*h*6: return f,'bad size',None
    c=np.frombuffer(r,'f2',offset=8).reshape(h,w,3).astype('f4')
    if not np.isfinite(c).all(): return f,'not finite',None
    s=cv2.resize(np.log2(1+np.maximum(c,0)*16)/5,(160,90),interpolation=cv2.INTER_AREA);return f,'',s.astype('f2')
if __name__=='__main__':
    fs=list(range(0,N,S))
    with Pool(4) as P: R=P.map(rd,fs,chunksize=16)
    bad=[(f,w) for f,w,_ in R if w];print('frames',len(fs),'bad',len(bad),bad[:20])
    I=[None if s is None else s.astype('f4') for _,_,s in R];n=len(I)
    out=[]
    for i in range(n):      # the film loops, so neighbours wrap round
        a,b,c=I[i-1],I[i],I[(i+1)%n]
        if a is None or b is None or c is None: continue
        ab,bc,ac=np.abs(a-b).mean(),np.abs(b-c).mean(),np.abs(a-c).mean()
        out.append((min(ab,bc)/(ac+.004),fs[i],ab,bc,ac,abs(b.mean()-(a.mean()+c.mean())/2)))
    out.sort(reverse=True);print('odd one out (ratio >1 means a frame differs from both neighbours more than they differ from each other)')
    for r,f,ab,bc,ac,l in out[:8]: print('  f %d t %.2f ratio %.2f  prev %.4f next %.4f across %.4f'%(f,f/24,r,ab,bc,ac))
    l=sorted(out,key=lambda q:-q[5])[:5];print('biggest brightness blips',[(q[1],round(float(q[5]),4)) for q in l])
    s=[q for q in out if q[1]==0]
    if s: print('loop seam: last->first %.4f, first->second %.4f'%(s[0][2],s[0][3]))

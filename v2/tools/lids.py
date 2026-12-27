"""lids.py - when the bird's eyelids close and open, in frames of the cut. An event is [starts closing, closed, starts opening, open], relative to the first frame of the shot it names ("end": relative to the last frame)"""
import numpy as np
def events(J):
    S=J['shots'];T=[0]
    for s in S: T.append(T[-1]+s['b']-s['a']+1)
    at={s['id']:T[i] for i,s in enumerate(S)};at['end']=T[-1]-1;return [[at[e[0]]+q for q in e[1:]] for e in J.get('blinks',[])]
def lid(ev,k):
    k=np.asarray(k,float);g=np.ones_like(k);s=lambda u:(lambda c:c*c*(3-2*c))(np.clip(u,0,1))
    for a,b,c,d in ev: g=np.minimum(g,np.maximum(1-s((k-a)/max(b-a,1e-6)),s((k-c)/max(d-c,1e-6))))
    return g

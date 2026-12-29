"""tally.py - the numbers of the making-of, all of them counted in the scene that is rendered (scene/census.py wrote down every object of it and how often it is set up). python3 making/tally.py prints them"""
import json,re,os,numpy as np
C_='/home/user/bird-world/v2/making/census/'
SHRUB=('hdg','hdh','hwh','hwm','hws','lwn','lwo','potg')                                      # the same tree models set small: hedges, pots, undergrowth. They are not counted as trees
def read(shot='rise'):
    J=json.load(open(C_+shot+'.json'));Z=np.load(C_+shot+'.npz');O=[r for r in J['objects'] if r[6]!='FACES' and not r[7]];P={k:Z[k] for k in Z.files};N={};W={}
    q=lambda rx:[r for r in O if re.match(rx,r[0])]
    T=[k for k in P if re.match(r'.*_(ever|pine|cyp|gold|rust|euc|near)\d*_\d+$',k) and k.split('_')[0] not in SHRUB];G=[k for k in P if re.match(r'tr\d+$',k)]
    W['trees']=np.concatenate([P[k] for k in T+G]);N['trees']=len(W['trees']);N['shrubs']=sum(len(P[k]) for k in P if k.split('_')[0] in SHRUB)
    W['ginkgo']=np.concatenate([P[k] for k in G]);N['ginkgo']=len(W['ginkgo']);L=J.get('leaves') or {};N['leaves']=sum(r[4]*L[r[1]]['islands'][0] for r in q(r'gn\d+_lv') if L.get(r[1]));N['leaves_max']=max([L[r[1]]['islands'][0] for r in q(r'gn\d+_lv') if L.get(r[1])] or [0])
    N['litter']=sum(r[3]//13 for r in q(r'litter(\.|$)'))                                    # thirteen points to a fallen leaf
    pc=lambda r:r[2]//11                                                                    # a patch of roof: eleven faces to every pair of tiles, one hollow one round
    N['tiles']=sum(2*r[4] for r in q(r'tile1'))+sum(2*r[4]*pc(r) for r in q(r'tpatch'));W['tiles']=np.concatenate([P[k] for k in P if re.match(r'tile(s|p)',k)])
    N['near_houses']=J['calls'].get('house',0)+J['calls'].get('flat_house',0);b=[l for l in J['log'] if l.startswith('buildings ')];N['houses']=int(b[0].split()[1])+N['near_houses'];W['houses']=[P[k] for k in('_pitched','_slabs') if k in P] or [np.load(C_+f'../../geo/tex/{f}.npy') for f in('pitched','slabs')];W['near']=P.get('_houses',np.zeros((0,4),'f4'))
    N['heaters']=sum(len(P[k]) for k in P if re.match(r'(heat|solar|sol\d)',k));W['heaters']=np.concatenate([P[k] for k in P if re.match(r'(heat|solar|sol\d)',k)])
    v=np.array([r[8] for r in q(r'(hwcar|lotcar|yecar|fcar)')]);v=v[v[:,2]>-50];W['cars']=np.concatenate([v]+[P[k] for k in P if re.match(r'(ycars|cars)\d',k)]).astype('f4');N['cars']=len(W['cars']);mv={tuple(r[8]) for r in q(r'(hwcar|yecar)')};W['cars']=W['cars'][[tuple(float(x) for x in np.round(c,1)) not in mv for c in np.round(W['cars'].astype('f8'),1)]]      # those that drive are counted, but have no one place to light up
    N['lanterns']=sum(r[4] for r in q('lantern'));N['bricks']=sum(r[3]//12 for r in q(r'gw_(bricks|arch)'));N['people']=len({r[0] for r in q(r'(Female|Male|Business|Gardener|Wood|Medical|Nurse|Police|Construction|Military|Hotel|Chef|Office)\w*_\d+')});N['grass']=sum(len(P[k]) for k in P if re.match(r'(hwgrass|rweed|gweed)',k))
    N['faces']=sum(r[2]*r[4] for r in O);d={r[1]:r[2] for r in O};N['faces_once']=sum(d.values());N['objects']=sum(r[4] for r in O);return N,W
if __name__=='__main__':
    for s in('rise','fly','flya'):
        if os.path.exists(C_+s+'.json'):
            N,W=read(s);print(s);[print(f'  {k:12s} {v:>18,}') for k,v in N.items()]

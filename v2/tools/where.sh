#!/bin/bash
# where.sh shot code f0 f1 - where every pixel of already finished frames lies (one sample, no light), for tools/steady.py -> film/<shot>/pos
cd /home/user/bird-world/v2; s=$1; O=film/${s}_where; mkdir -p $O film/$s/pos; L=$(for f in $(seq $3 $4); do [ -f film/$s/pos/$(printf %04d $f).npz ] || printf "$f,"; done); [ -z "$L" ] && exit 0
( cd code/$2; echo 100 > /proc/self/oom_score_adj; env MALLOC_MMAP_THRESHOLD_=1048576 MALLOC_ARENA_MAX=4 COMPACT=1 BYTECOL=1 GATHER=1 SKY8=1 SPACE=1 ONLYPOS=1 python3 film.py $s $L ../../$O 1600x900x1 2>&1 | grep -E "^frame|Error|line [0-9]" ) &
P=$!; while true; do kill -0 $P 2>/dev/null; live=$?; nice python3 - $O film/$s/pos <<'P'
import sys,os,glob,json,time,numpy as np;sys.path.insert(0,'/home/user/bird-world/v2/tools')
from devel import load,pick
o,q=sys.argv[1:];J=None
for p in sorted(glob.glob(o+'/[0-9][0-9][0-9][0-9].exr')):
    if J is None: J=json.load(open(o+'/space.json'))
    t=int(os.path.basename(p)[:4]);P=np.nan_to_num(np.ascontiguousarray(pick(load(p),'Position','XYZ')[...,:3]).astype('f4'));V=P-np.array(J[str(t)]['loc'],'f4');V[(P==0).all(2)]=0;np.savez_compressed(f'{q}/{t:04d}.npz',q=V.astype('f2'));os.remove(p)
P
[ $live -ne 0 ] && break; sleep 40; done; echo done $(ls film/$s/pos | wc -l)

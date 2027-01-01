#!/bin/bash
# ptest.sh out.jpg [W H N] [VAR=..] - the feet by themselves as the opening sees them, developed
cd /home/user/bird-world/v2/scene; o=$1; shift; timeout 280 nice -n 2 python3 t_perch.py ../film/pt.exr "$@" 2>&1 | grep -E "^[A-Za-z]*Error|line [0-9]"
python3 - "$o" <<'Q'
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools');import cv2,json
from camera import *
K=dict(json.load(open('/home/user/bird-world/v2/looks.json'))['s_street']);[K.pop(q,0) for q in('raw','speck','ev','flare','halo','shade','fill','veil')];K['exp']=.30
d=load('/home/user/bird-world/v2/film/pt.exr');cv2.imwrite(sys.argv[1],shoot(pick(d,'Combined','RGB').astype('f4'),**K))
Q

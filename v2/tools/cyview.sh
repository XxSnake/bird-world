#!/bin/bash
# cyview.sh - a look at the three cypresses by themselves
cd /home/user/bird-world/v2/scene; timeout 280 nice -n 2 python3 cypress.py ../film/cyp_t.exr 2>&1 | grep -E "^cyf|^[A-Za-z]*Error|line [0-9]" | head
python3 - <<'Q'
import sys;sys.path.insert(0,'/home/user/bird-world/v2/tools');import cv2,json
from camera import *
K=dict(json.load(open('/home/user/bird-world/v2/looks.json'))['sip']);[K.pop(q,0) for q in('raw','speck','ev','flare')]
d=load('/home/user/bird-world/v2/film/cyp_t.exr');cv2.imwrite('/tmp/claude-0/s/765087100334/scratchpad/cy.jpg',shoot(pick(d,'Combined','RGB').astype('f4'),**K))
Q

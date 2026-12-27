#!/bin/bash
# round.sh round WxHxSPP frames shot... - render sparse frames of several shots for a blind round, one after another
cd /home/user/bird-world/v2/scene; r=$1; q=$2; f=$3; shift 3; mkdir -p ../round/$r
for s in "$@"; do python3 film.py $s $f ../round/$r/$s $q > ../round/$r/$s.log 2>&1; grep -E "^frame|Error" ../round/$r/$s.log | grep -v CUEW | tail -n 1; done; echo ALLDONE

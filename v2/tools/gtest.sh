#!/bin/bash
# gtest.sh shot first last WxHxSPP [VAR=value..] - a stretch of a shot, few samples a frame, laid together: film/t<shot>
cd /home/user/bird-world/v2; s=$1; o=film/t$s; mkdir -p $o/raw; L=$(seq -s, $2 $3),
(cd scene; echo 200 > /proc/self/oom_score_adj; env MALLOC_MMAP_THRESHOLD_=1048576 MALLOC_ARENA_MAX=4 COMPACT=1 BYTECOL=1 GATHER=1 SPACE=1 "${@:5}" python3 film.py $s $L ../$o/raw $4 2>&1 | grep -E "^frame|Error|line [0-9]")
python3 tools/finish.py t$s $2 $3

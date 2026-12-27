#!/bin/bash
# bg2.sh shot frames WxHxSPP exposure - several test frames of one build, sacrificial and low priority; test/<shot>_<frame>.jpg
echo 1000 > /proc/$$/oom_score_adj; cd /home/user/bird-world/v2/scene; rm -rf ../test/$1; nice -n 8 timeout 1700 python3 film.py $1 $2 ../test/$1 $3 > ../test/$1.log 2>&1; grep -E "^frame|Error|line [0-9]+, in" ../test/$1.log | grep -v CUEW | tail -n 6
for f in ../test/$1/*.exr; do python3 ../tools/camera.py $f ../test/$1_$(basename $f .exr).jpg ${4:-$1}; done

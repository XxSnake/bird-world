#!/bin/bash
# bgx.sh name shot frames WxHxSPP look - like bg2 but very low priority, so it can run beside a render of a small scene
echo 1000 > /proc/$$/oom_score_adj; cd /home/user/bird-world/v2/scene; rm -rf ../test/$1; nice -n 15 timeout 1700 python3 film.py $2 $3 ../test/$1 $4 > ../test/$1.log 2>&1; grep -vE "CUEW|^$" ../test/$1.log | tail -n 14
for f in ../test/$1/*.exr; do [ -e $f ] && python3 ../tools/camera.py $f ../test/$1_$(basename $f .exr).jpg $5; done

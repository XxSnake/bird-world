#!/bin/bash
# studio.sh - the studio renders of the making-of, one small job at a time beside whatever else runs; a job that is killed for lack of memory starts again where it stopped. Stop: touch making/stop
cd /home/user/bird-world/v2/scene; echo 1000 > /proc/self/oom_score_adj; L=../making/studio.log
while pgrep -f making/m01.py >/dev/null; do sleep 5; done
job(){ d=$1;n=$2;shift 2; for k in $(seq 1 40); do [ -e ../making/stop ] && exit; [ $(ls ../making/r/$d 2>/dev/null | grep -c exr) -ge $n ] && break; nice -n 14 "$@" 2>&1 | grep -E "^frame|^dims|Error|line [0-9]+" >> $L; sleep 20; done; echo "$(date +%T) $d $(ls ../making/r/$d | grep -c exr)/$n" >> $L; }
rm -rf ../making/r/m03a ../making/r/m03b
job m03b 110 python3 ../making/m03.py b 0-109 1280x720x24 ../making/r/m03b
job m03a 178 python3 ../making/m03.py a 0-177 1280x720x24 ../making/r/m03a
job m05 240 python3 ../making/m05.py 0-239 1280x720x24 ../making/r/m05
echo STUDIODONE >> $L

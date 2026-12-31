#!/bin/bash
# studio.sh - the studio renders of the making-of, a dozen frames at a time, only while no large scene (flya, fly, rise) is being rendered: both together do not fit in the memory. Stop: touch making/stop
cd /home/user/bird-world/v2/scene; echo 1000 > /proc/self/oom_score_adj; L=../making/studio.log
# ST=2: every other frame only, c03.py draws the ones between
big(){ pgrep -f "film.py (flya|fly|rise|perch|leaf|street|coda|feet) " >/dev/null && return 0; [ $(awk '/MemAvailable/{print int($2/1024)}' /proc/meminfo) -lt 4200 ]; }
job(){ d=$1;n=$2;s=$3;shift 3; for k in $(seq 1 400); do
  [ -e ../making/stop ] && exit; while big; do sleep 20; done
  F=$(python3 -I -c "
import os
m=[f for f in range($n) if (f%$ST==0 or f==$n-1) and not os.path.exists('../making/r/$d/%04d.exr'%f)][:24];print(','.join(map(str,m))+',' if m else '')")
  [ -z "$F" ] && break; nice -n 14 python3 ../making/$s $* $F 1280x720x24 ../making/r/$d 2>&1 | grep -E "^frame|Error|line [0-9]+" | grep -v WARN >> $L; sleep 3; done; echo "$(date +%T) $d done" >> $L; }
ST=1
job m03b 110 m03.py b
job m03a 178 m03.py a
ST=1
job m05 240 m05.py
ST=2
job m04 240 m04.py
echo STUDIODONE >> $L

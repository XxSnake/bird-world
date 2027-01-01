#!/bin/bash
# scout.sh "shot:f1,f2:WxHxSPP" ... - a few frames of shots that have not been rendered yet, drawn from the live scene code into film/s_<shot>; the farm and the studio wait meanwhile
cd /home/user/bird-world/v2; touch film/hold making/stop; pkill -f making/m05.py; pkill -f 'film.py [a-z]* [0-9]'; while [ -e film/busy ]; do sleep 2; done
export COMPACT=1 BYTECOL=1 MALLOC_MMAP_THRESHOLD_=1048576 MALLOC_ARENA_MAX=4
for j in "$@"; do IFS=: read s f r e <<< "$j"; t=${s#*%}; s=${s%%%*}; [ -n "$KEEP" ] || rm -rf film/s_$t; echo "$(date -u +%H:%M:%S) $s" >> film/scout.log
  (cd scene; echo 100 > /proc/self/oom_score_adj; env $e python3 film.py $s $f ../film/s_$t $r 2>&1 | grep -E "^frame|^terrace|^up on|Error|line [0-9]|Killed" >> ../film/scout.log)
  if [ -e film/s_$t/fog.json ]; then (cd film; if grep -q '"town"' s_$t/fog.json; then python3 ../tools/settle.py s_$t/*.exr; else python3 ../tools/fogbake.py s_$t/*.exr; fi) >> film/scout.log 2>&1; fi
done
rm -f film/hold making/stop; pgrep -f tools/studio.sh >/dev/null || { (nohup setsid bash tools/studio.sh >/dev/null 2>&1 &); sleep 1; echo 15 > /proc/$(pgrep -f tools/studio.sh | head -n 1)/autogroup; }; echo "$(date -u +%H:%M:%S) scout done" >> film/scout.log

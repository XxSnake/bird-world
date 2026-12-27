#!/bin/bash
# resume.sh - after a restart: clear stale marks, finish half-done bookkeeping (pack, fog), start the farm again if it is not running
cd /home/user/bird-world/v2; pgrep -f "tools/farm.sh" >/dev/null && { echo "farm already running"; exit; }
rm -f film/busy film/hold film/stop
cd film; ls */*.exr | xargs -r -n 1 -P 1 -I{} sh -c 'test $(stat -c %s {}) -gt 12000000 && echo {}' | xargs -r python3 ../tools/pack.py
[ -e crest/fog.json ] && for f in crest/*.exr; do b=$(basename $f .exr); ls crest/fog_${b}_*.npy >/dev/null 2>&1 || echo $f; done | xargs -r python3 ../tools/fogbake.py
cd ..; setsid nohup ./tools/farm.sh > film/farm.out 2>&1 < /dev/null & disown; echo started

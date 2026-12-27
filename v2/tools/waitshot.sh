#!/bin/bash
# waitshot.sh shot [minutes] - returns when no frame of the shot is missing and it is packed (farm idle or on another shot), or after so many minutes.
cd /home/user/bird-world/v2; t=$((SECONDS+${2:-115}*60))
while [ $SECONDS -lt $t ]; do
  n=$(python3 tools/left.py | grep -oE "\b$1 [0-9]+" | awk '{print $2}')
  if [ "$n" = 0 ] && ! pgrep -f "film.py $1 " >/dev/null && ! pgrep -f "pack.py $1/" >/dev/null; then echo "$1 done $(date +%H:%M)"; python3 tools/left.py; exit 0; fi
  if ! pgrep -f farm.sh >/dev/null; then echo "FARM NOT RUNNING"; exit 1; fi
  sleep 30
done
echo "time up, $1 has $n left"; python3 tools/left.py; tail -3 film/farm.log
